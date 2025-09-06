# FILE: backend/app/models/query_models.py
# PURPOSE: Pydantic models for API requests and responses
# =====================================================================================

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class ChatRequest(BaseModel):
    """Request model for chat queries."""
    query: str = Field(..., min_length=1, max_length=1000, description="User's natural language query")
    user_id: Optional[str] = Field(None, description="User identifier for history tracking")
    mode: Optional[str] = Field("combined", description="Response mode: student, engineer, researcher, combined")
    include_history: bool = Field(True, description="Whether to include conversation history in context")

class VisualizationData(BaseModel):
    """Model for visualization data."""
    type: str = Field(..., description="Type of visualization")
    title: str = Field(..., description="Visualization title")
    image: Optional[str] = Field(None, description="Base64 encoded image data")
    plotly_json: Optional[str] = Field(None, description="Plotly figure JSON")
    description: str = Field(..., description="Description of the visualization")
    dimensions: str = Field(..., description="Visualization dimensions")

class SourceData(BaseModel):
    """Model for data sources."""
    float_id: Optional[str] = None
    region: Optional[str] = None
    date: Optional[datetime] = None
    source_type: str = "argo_profile"

class ChatResponse(BaseModel):
    """Response model for chat queries."""
    response: str = Field(..., description="AI-generated response text")
    sources: List[SourceData] = Field(default=[], description="Data sources used in response")
    visualizations: List[VisualizationData] = Field(default=[], description="Generated visualizations")
    query_parameters: Dict[str, Any] = Field(default={}, description="Extracted query parameters")
    mode: str = Field("combined", description="Response mode used")
    processing_time: float = Field(0.0, description="Query processing time in seconds")

class DataIngestionRequest(BaseModel):
    """Request model for data ingestion."""
    source: str = Field(..., description="Data source: argo_ftp or incois_web")
    max_profiles: int = Field(50, ge=1, le=1000, description="Maximum profiles to ingest")
    force_refresh: bool = Field(False, description="Force refresh of existing data")

class DataStatusResponse(BaseModel):
    """Response model for data status."""
    vector_embeddings: int = Field(..., description="Number of vector embeddings stored")
    argo_profiles: int = Field(..., description="Number of ARGO profiles in database")
    last_updated: datetime = Field(..., description="Last data update timestamp")
    status: str = Field(..., description="System status")
    regions_covered: List[str] = Field(default=[], description="Geographic regions with data")
