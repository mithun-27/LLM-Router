from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List
import uvicorn

from backend.database import engine, create_db_and_tables, get_session
from backend.models import RequestLog, ModelMetrics
from backend.services.router_logic import QueryClassifier, RoutingEngine
from backend.services.llm_connectors import OpenRouterConnector, OllamaConnector

app = FastAPI(title="Smart LLM Router")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post("/route")
async def route_query(query_data: dict, session: Session = Depends(get_session)):
    query = query_data.get("query")
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    # 1. Classify
    complexity = QueryClassifier.classify(query)
    
    # 2. Get Route Configuration
    route = RoutingEngine.get_route(complexity)
    model_name = route["model"]
    provider = route["provider"]
    
    # 3. Call Model via appropriate connector
    try:
        if provider == "ollama":
            result = OllamaConnector.generate_response(model_name, query)
        else:
            result = OpenRouterConnector.generate_response(model_name, query)
    except Exception as e:
        import traceback
        print(f"--- ROUTING ERROR ---")
        print(f"Provider: {provider}, Model: {model_name}")
        print(f"Error: {str(e)}")
        traceback.print_exc()
        
        # Global Fallback: try Ollama qwen2.5:3b as a last resort
        try:
            print(f"Falling back to local model qwen2.5:3b")
            result = OllamaConnector.generate_response("qwen2.5:3b", query)
        except Exception as fallback_error:
            print(f"Fallback also failed: {str(fallback_error)}")
            raise HTTPException(status_code=500, detail=f"All models failed: {str(fallback_error)}")


    # 4. Log Request
    log = RequestLog(
        query=query,
        response=result["response"],
        model_used=result["model"],
        complexity=complexity,
        latency=result["latency"],
        tokens=result["tokens"],
        cost=result["cost"]
    )
    session.add(log)
    
    # 5. Update Metrics
    metrics = session.get(ModelMetrics, result["model"])
    if not metrics:
        metrics = ModelMetrics(model_name=result["model"])
        session.add(metrics)
    
    metrics.total_calls += 1
    metrics.total_cost += result["cost"]
    metrics.avg_latency = (metrics.avg_latency * (metrics.total_calls - 1) + result["latency"]) / metrics.total_calls
    
    session.commit()
    session.refresh(log)
    
    return log

@app.get("/logs", response_model=List[RequestLog])
async def get_logs(session: Session = Depends(get_session)):
    return session.exec(select(RequestLog).order_by(RequestLog.timestamp.desc())).all()

@app.get("/metrics")
async def get_metrics(session: Session = Depends(get_session)):
    return session.exec(select(ModelMetrics)).all()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
