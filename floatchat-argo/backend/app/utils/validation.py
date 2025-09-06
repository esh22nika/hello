# =====================================================================================
# FILE: backend/app/utils/validators.py  
# PURPOSE: Input validation for oceanographic data
# =====================================================================================

import re
from typing import Dict, Any, List, Optional, Union
from datetime import datetime

def validate_coordinates(lat: float, lon: float) -> Dict[str, Any]:
    """Validate latitude and longitude coordinates."""
    
    errors = []
    
    if not isinstance(lat, (int, float)):
        errors.append("Latitude must be a number")
    elif not -90 <= lat <= 90:
        errors.append("Latitude must be between -90 and 90 degrees")
    
    if not isinstance(lon, (int, float)):
        errors.append("Longitude must be a number")  
    elif not -180 <= lon <= 180:
        errors.append("Longitude must be between -180 and 180 degrees")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "region": classify_region(lat, lon) if len(errors) == 0 else None
    }

def validate_measurement(measurement: Dict[str, Any]) -> Dict[str, Any]:
    """Validate individual measurement data."""
    
    errors = []
    warnings = []
    
    # Check required fields
    if "depth" not in measurement:
        errors.append("Depth is required")
    elif not isinstance(measurement["depth"], (int, float)):
        errors.append("Depth must be a number")
    elif measurement["depth"] < 0:
        errors.append("Depth cannot be negative")
    elif measurement["depth"] > 6000:
        warnings.append("Depth > 6000m is unusual for ARGO floats")
    
    # Validate temperature
    if "temperature" in measurement:
        temp = measurement["temperature"]
        if temp is not None:
            if not isinstance(temp, (int, float)):
                errors.append("Temperature must be a number")
            elif not -2 <= temp <= 40:
                warnings.append(f"Temperature {temp}°C is outside typical oceanic range")
    
    # Validate salinity
    if "salinity" in measurement:
        sal = measurement["salinity"]
        if sal is not None:
            if not isinstance(sal, (int, float)):
                errors.append("Salinity must be a number")
            elif not 30 <= sal <= 40:
                warnings.append(f"Salinity {sal} PSU is outside typical oceanic range")
    
    # Validate oxygen
    if "oxygen" in measurement:
        oxy = measurement["oxygen"]
        if oxy is not None:
            if not isinstance(oxy, (int, float)):
                errors.append("Oxygen must be a number")
            elif oxy < 0:
                errors.append("Oxygen cannot be negative")
            elif oxy > 500:
                warnings.append(f"Oxygen {oxy} μmol/kg is unusually high")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }

def validate_query_parameters(params: Dict[str, Any]) -> Dict[str, Any]:
    """Validate user query parameters."""
    
    errors = []
    warnings = []
    
    # Validate coordinates if present
    if "coordinates" in params:
        coords = params["coordinates"]
        if isinstance(coords, dict) and "lat" in coords and "lon" in coords:
            coord_validation = validate_coordinates(coords["lat"], coords["lon"])
            if not coord_validation["valid"]:
                errors.extend(coord_validation["errors"])
        else:
            errors.append("Invalid coordinate format")
    
    # Validate date range
    if "year" in params:
        year = params["year"]
        if not isinstance(year, int):
            errors.append("Year must be an integer")
        elif not 1995 <= year <= datetime.now().year:
            warnings.append(f"Year {year} is outside ARGO program timeline")
    
    # Validate depth range
    if "depth_range" in params:
        depth_range = params["depth_range"]
        if isinstance(depth_range, dict):
            min_depth = depth_range.get("min", 0)
            max_depth = depth_range.get("max", 0)
            
            if not isinstance(min_depth, (int, float)) or not isinstance(max_depth, (int, float)):
                errors.append("Depth range values must be numbers")
            elif min_depth < 0 or max_depth < 0:
                errors.append("Depth cannot be negative")
            elif min_depth >= max_depth:
                errors.append("Minimum depth must be less than maximum depth")
        else:
            errors.append("Invalid depth range format")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }

def sanitize_float_id(float_id: str) -> Optional[str]:
    """Sanitize and validate ARGO float ID."""
    
    if not isinstance(float_id, str):
        return None
    
    # Remove whitespace and convert to string
    clean_id = str(float_id).strip()
    
    # ARGO float IDs are typically 7-digit numbers
    if re.match(r'^\d{7}, clean_id):
        return clean_id
    
    # Try to extract digits from mixed input
    digits_only = re.sub(r'\D', '', clean_id)
    if len(digits_only) == 7:
        return digits_only
    
    return None
