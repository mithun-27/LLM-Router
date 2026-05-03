from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class RequestLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    query: str
    response: str
    model_used: str
    complexity: str
    latency: float
    tokens: int
    cost: float
    timestamp: datetime = Field(default_factory=datetime.now)

class ModelMetrics(SQLModel, table=True):
    model_name: str = Field(primary_key=True)
    total_calls: int = 0
    avg_latency: float = 0.0
    total_cost: float = 0.0
