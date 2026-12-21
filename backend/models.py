from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class SourceChunk(BaseModel):
    chunk_id: str
    subject: str
    source: str
    page: int
    unit: Optional[str] = None
    topic: Optional[str] = None
    text: str
    score: float = 0.0
    relevance_label: str = "Moderate"


class SearchRequest(BaseModel):
    subject: str = Field(..., description="Selected academic subject")
    question: str = Field(..., min_length=1, description="Student's natural-language question")
    top_k: Optional[int] = Field(default=5, ge=1, le=20, description="Number of chunks to retrieve")
    force_search: Optional[bool] = Field(default=False, description="Search anyway despite mismatch warning")


class SearchResponse(BaseModel):
    subject: str
    question: str
    answer: str
    sources: List[SourceChunk] = []
    relevance: str = "Moderate"  # "High", "Moderate", "Low", "None"
    relevance_score: float = 0.0
    subject_match: bool = True
    suggested_subject: Optional[str] = None
    mismatch_warning: Optional[str] = None
    retrieval_mode: str = "subject_constrained"
    execution_time_ms: float = 0.0


class SubjectStats(BaseModel):
    subject: str
    display_name: str
    doc_count: int
    chunk_count: int
    documents: List[str]


class SubjectsResponse(BaseModel):
    subjects: List[SubjectStats]
    total_documents: int
    total_chunks: int


class UploadResponse(BaseModel):
    success: bool
    filename: str
    subject: str
    chunks_added: int
    message: str


class BenchmarkItem(BaseModel):
    query: str
    selected_subject: str
    true_subject: str
    category: str  # e.g., "in_domain", "cross_domain", "semantic_paraphrase"
    filtered_precision_at_k: float
    unfiltered_precision_at_k: float
    filtered_top_subject: str
    unfiltered_top_subject: str
    subject_filtering_effective: bool


class EvaluationResponse(BaseModel):
    metrics: Dict[str, Any]
    benchmarks: List[BenchmarkItem]
    conclusion: str
