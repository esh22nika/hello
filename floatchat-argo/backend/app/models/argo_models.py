# =====================================================================================
# FILE: backend/app/models/argo_models.py
# PURPOSE: ARGO profile data structures
# =====================================================================================

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
from enum import Enum

class QualityFlag(str, Enum):
    """ARGO quality control flags"""
    GOOD = "1"
    PROBABLY_GOOD = "2"
    PROBABLY_BAD = "3"
    BAD = "4"
    CHANGED = "5"
    NOT_USED = "6"
    NOT_USED_2 = "7"
    ESTIMATED = "8"
    MISSING = "9"

class ArgoMeasurement(BaseModel):
    """Individual measurement from ARGO float"""
    depth: float = Field(..., ge=0, description="Depth in meters")
    pressure: Optional[float] = Field(None, ge=0, description="Pressure in dbar")
    temperature: Optional[float] = Field(None, ge=-2.5, le=40, description="Temperature in Celsius")
    salinity: Optional[float] = Field(None, ge=0, le=42, description="Salinity in PSU")
    oxygen: Optional[float] = Field(None, ge=0, description="Dissolved oxygen in μmol/kg")
    ph: Optional[float] = Field(None, ge=6, le=9, description="pH value")
    nitrate: Optional[float] = Field(None, ge=0, description="Nitrate in μmol/kg")
    chlorophyll: Optional[float] = Field(None, ge=0, description="Chlorophyll in mg/m³")
    
    # Quality control flags
    temp_qc: Optional[QualityFlag] = None
    sal_qc: Optional[QualityFlag] = None
    oxygen_qc: Optional[QualityFlag] = None
    ph_qc: Optional[QualityFlag] = None

class ArgoProfile(BaseModel):
    """Complete ARGO profile with measurements and metadata"""
    float_id: str = Field(..., description="ARGO float identifier")
    cycle_number: int = Field(..., ge=1, description="Profile cycle number")
    
    # Geographic and temporal data
    latitude: float = Field(..., ge=-90, le=90, description="Latitude in decimal degrees")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees")
    date: datetime = Field(..., description="Profile date and time")
    
    # Platform information
    platform_number: str = Field(..., description="Platform identifier")
    project_name: Optional[str] = Field(None, description="Project name")
    pi_name: Optional[str] = Field(None, description="Principal investigator")
    
    # Profile metadata
    ocean_region: Optional[str] = Field(None, description="Ocean region classification")
    institution: Optional[str] = Field(None, description="Responsible institution")
    data_mode: Optional[str] = Field(None, description="Data mode (R/A/D)")
    
    # Measurements
    measurements: List[ArgoMeasurement] = Field(default_factory=list)
    
    # Quality control
    position_qc: Optional[QualityFlag] = None
    time_qc: Optional[QualityFlag] = None
    profile_qc: Optional[QualityFlag] = None
    
    # Derived statistics
    max_depth: Optional[float] = None
    n_levels: Optional[int] = None
    thermocline_depth: Optional[float] = None
    mld_depth: Optional[float] = None  # Mixed layer depth

class ArgoFloat(BaseModel):
    """ARGO float metadata and deployment information"""
    float_id: str = Field(..., description="Float identifier")
    wmo_id: str = Field(..., description="WMO identifier")
    platform_type: str = Field(..., description="Platform type")
    
    # Deployment information
    deployment_date: datetime = Field(..., description="Deployment date")
    deployment_latitude: float = Field(..., ge=-90, le=90)
    deployment_longitude: float = Field(..., ge=-180, le=180)
    deployment_institution: str = Field(..., description="Deploying institution")
    
    # Technical specifications
    sensor_types: List[str] = Field(default_factory=list)
    transmission_system: Optional[str] = None
    positioning_system: Optional[str] = None
    
    # Status
    status: str = Field(default="active", description="Float status")
    last_location: Optional[Dict[str, float]] = None
    last_transmission: Optional[datetime] = None
    
    # Associated profiles
    profile_count: int = Field(default=0, ge=0)
    profiles: List[ArgoProfile] = Field(default_factory=list)
