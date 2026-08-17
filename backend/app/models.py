"""
Pydantic Schemas for DocuMind AI Enterprise RAG Engine.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class DocumentMetadata(BaseModel):
    id: str
    filename: str
    title: str
    file_type: str
    total_chunks: int
    char_count: int
    uploaded_at: str
    tags: List[str] = []


class DocumentChunk(BaseModel):
    chunk_id: str
    doc_id: str
    doc_title: str
    chunk_index: int
    section_header: str
    content: str
    char_length: int


class Citation(BaseModel):
    doc_id: str
    doc_title: str
    section_header: str
    snippet: str
    relevance_score: float = Field(..., ge=0.0, le=1.0)


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Natural language question or query.")
    top_k: int = Field(default=4, ge=1, le=10, description="Number of context chunks to retrieve.")
    search_mode: str = Field(default="hybrid", description="Retrieval strategy: hybrid, semantic, or keyword.")
    include_citations: bool = Field(default=True, description="Whether to include granular citations.")


class QueryResponse(BaseModel):
    query: str
    answer: str
    confidence_score: float
    retrieval_mode: str
    latency_ms: float
    tokens_estimated: int
    citations: List[Citation]
    retrieved_chunk_count: int


class SystemAnalytics(BaseModel):
    total_documents: int
    total_chunks: int
    total_queries: int
    average_latency_ms: float
    average_confidence: float
    uptime_status: str
    version: str
