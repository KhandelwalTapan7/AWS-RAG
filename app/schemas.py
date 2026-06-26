from typing import List, Optional
from pydantic import BaseModel, Field


class IngestResponse(BaseModel):
    status: str
    num_chunks: int
    chunk_size: int
    chunk_overlap: int


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User's natural language question")
    top_k: Optional[int] = Field(None, description="Override default top-k retrieval count")


class SourceChunk(BaseModel):
    chunk_id: int
    text: str
    score: float


class AskResponse(BaseModel):
    query: str
    answer: str
    found_in_context: bool
    sources: List[SourceChunk]
    latency_ms: float


class MostFrequentQuestion(BaseModel):
    query: str
    count: int


class AnalyticsResponse(BaseModel):
    total_queries: int
    most_frequent_questions: List[MostFrequentQuestion]
    no_answer_queries: List[str]
    no_answer_count: int
    average_latency_ms: float
