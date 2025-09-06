# FILE: backend/app/models/mcp_models.py
# PURPOSE: Model Context Protocol schemas
# =====================================================================================

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Union
from enum import Enum

class QueryIntent(str, Enum):
    """Query intent classification"""
    SEARCH = "search"
    COMPARE = "compare"
    ANALYZE = "analyze" 
    VISUALIZE = "visualize"
    EXPORT = "export"
    STATUS = "status"
    UNKNOWN = "unknown"

class GeographicRegion(str, Enum):
    """Ocean regions for ARGO data"""
    ARABIAN_SEA = "arabian_sea"
    BAY_OF_BENGAL = "bay_of_bengal"
    INDIAN_OCEAN = "indian_ocean"
    SOUTHERN_OCEAN = "southern_ocean"
    GLOBAL = "global"

class Parameter(str, Enum):
    """Oceanographic parameters"""
    TEMPERATURE = "temperature"
    SALINITY = "salinity"
    OXYGEN = "oxygen"
    PH = "ph"
    PRESSURE = "pressure"
    NITRATE = "nitrate"
    CHLOROPHYLL = "chlorophyll"

class MCPQueryParams(BaseModel):
    """Extracted parameters from natural language query"""
    intent: QueryIntent = QueryIntent.UNKNOWN
    parameters: List[Parameter] = Field(default_factory=list)
    regions: List[GeographicRegion] = Field(default_factory=list)
    
    # Temporal filters
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    year: Optional[int] = None
    season: Optional[str] = None
    
    # Spatial filters
    latitude_range: Optional[List[float]] = None
    longitude_range: Optional[List[float]] = None
    depth_range: Optional[List[float]] = None
    
    # Float filters
    float_ids: Optional[List[str]] = None
    institution: Optional[str] = None
    project: Optional[str] = None
    
    # Analysis options
    comparison_type: Optional[str] = None
    aggregation: Optional[str] = None
    visualization_type: Optional[str] = None
    export_format: Optional[str] = None

class MCPResponse(BaseModel):
    """Model Context Protocol response"""
    success: bool = Field(default=True)
    query_params: MCPQueryParams
    database_query: Dict[str, Any] = Field(default_factory=dict)
    context_retrieved: List[Dict[str, Any]] = Field(default_factory=list)
    response_text: str = ""
    visualization_suggestions: List[str] = Field(default_factory=list)
    export_options: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    processing_time: float = Field(default=0.0)
    error_message: Optional[str] = None
