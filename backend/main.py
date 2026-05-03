from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from typing import List
import uvicorn
import json
import time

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

    complexity = QueryClassifier.classify(query)
    route = RoutingEngine.get_route(complexity)
    model_name = route["model"]
    provider = route["provider"]
    
    async def event_generator():
        start_time = time.time()
        full_response = ""
        
        try:
            if provider == "ollama":
                stream = OllamaConnector.generate_response_stream(model_name, query)
            else:
                stream = OpenRouterConnector.generate_response_stream(model_name, query)
            
            for chunk in stream:
                full_response += chunk
                yield chunk
            
            latency = time.time() - start_time
            tokens = (len(query) + len(full_response)) // 4
            
            # Mock cost calculation
            if provider == "ollama":
                cost = tokens * 0.00001
            elif "minimax" in model_name:
                cost = tokens * 0.0002
            else:
                cost = tokens * 0.00005

            # Save to DB after stream finishes
            with Session(engine) as db_session:
                log = RequestLog(
                    query=query,
                    response=full_response,
                    model_used=model_name,
                    complexity=complexity,
                    latency=latency,
                    tokens=tokens,
                    cost=cost
                )
                db_session.add(log)
                
                metrics = db_session.get(ModelMetrics, model_name)
                if not metrics:
                    metrics = ModelMetrics(model_name=model_name)
                    db_session.add(metrics)
                metrics.total_calls += 1
                metrics.total_cost += cost
                metrics.avg_latency = (metrics.avg_latency * (metrics.total_calls - 1) + latency) / metrics.total_calls
                
                db_session.commit()
                
        except Exception as e:
            yield f"Error: {str(e)}"

    return StreamingResponse(event_generator(), media_type="text/plain")

@app.get("/logs", response_model=List[RequestLog])
async def get_logs(session: Session = Depends(get_session)):
    return session.exec(select(RequestLog).order_by(RequestLog.timestamp.desc())).all()

@app.get("/metrics")
async def get_metrics(session: Session = Depends(get_session)):
    return session.exec(select(ModelMetrics)).all()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
