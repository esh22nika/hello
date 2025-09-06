# FILE: backend/app/models/export_models.py
# PURPOSE: Data export format schemas
# =====================================================================================

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Union
from enum import Enum

class ExportFormat(str, Enum):
    """Supported export formats"""
    ASCII = "ascii"
    NETCDF = "netcdf"
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"

class ExportRequest(BaseModel):
    """Data export request"""
    format: ExportFormat
    filename: Optional[str] = None
    
    # Data selection
    float_ids: Optional[List[str]] = None
    region: Optional[GeographicRegion] = None
    parameters: Optional[List[Parameter]] = None
    date_range: Optional[List[datetime]] = None
    depth_range: Optional[List[float]] = None
    
    # Format-specific options
    include_metadata: bool = Field(default=True)
    include_qc_flags: bool = Field(default=True)
    decimal_places: int = Field(default=3, ge=1, le=6)
    delimiter: str = Field(default=",")
    
    # Compression
    compress: bool = Field(default=False)
    compression_type: Optional[str] = Field(default="gzip")

class ExportResult(BaseModel):
    """Export operation result"""
    success: bool
    format: ExportFormat
    filepath: Optional[str] = None
    filesize: int = Field(default=0)
    profile_count: int = Field(default=0)
    measurement_count: int = Field(default=0)
    download_url: Optional[str] = None
    checksum: Optional[str] = None
    export_time: float = Field(default=0.0)
    error_message: Optional[str] = None