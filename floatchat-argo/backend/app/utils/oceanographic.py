# =====================================================================================
# FILE: backend/app/utils/oceanographic.py
# PURPOSE: Domain-specific oceanographic calculations and utilities
# =====================================================================================

import numpy as np
from typing import Dict, List, Any, Tuple, Optional
import math

def classify_region(lat: float, lon: float) -> str:
    """Classify oceanographic region based on coordinates."""
    
    # Arabian Sea
    if 50 <= lon <= 80 and 8 <= lat <= 30:
        return "Arabian Sea"
    
    # Bay of Bengal
    elif 80 <= lon <= 100 and 5 <= lat <= 25:
        return "Bay of Bengal"
    
    # Southern Indian Ocean
    elif 20 <= lon <= 120 and -50 <= lat <= -10:
        return "Southern Indian Ocean"
    
    # General Indian Ocean
    elif 20 <= lon <= 120 and -30 <= lat <= 30:
        return "Indian Ocean"
    
    else:
        return "Unknown Region"

def calculate_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in kilometers."""
    
    R = 6371  # Earth's radius in km
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def extract_coordinates(text: str) -> Optional[Tuple[float, float]]:
    """Extract latitude and longitude from text."""
    import re
    
    # Pattern for coordinates like "15.5N, 68.2E" or "15°30'N, 68°15'E"
    coord_pattern = r'(\d+(?:\.\d+)?)[°\s]*([NS])[,\s]+(\d+(?:\.\d+)?)[°\s]*([EW])'
    match = re.search(coord_pattern, text, re.IGNORECASE)
    
    if match:
        lat = float(match.group(1))
        if match.group(2).upper() == 'S':
            lat = -lat
            
        lon = float(match.group(3))
        if match.group(4).upper() == 'W':
            lon = -lon
            
        return lat, lon
    
    return None

def calculate_thermocline_depth(temperatures: List[float], depths: List[float]) -> Optional[float]:
    """Calculate thermocline depth from temperature profile."""
    
    if len(temperatures) < 5 or len(depths) != len(temperatures):
        return None
    
    # Calculate temperature gradient
    gradients = []
    for i in range(1, len(temperatures)):
        dt = temperatures[i] - temperatures[i-1]
        dz = depths[i] - depths[i-1]
        if dz > 0:
            gradients.append(abs(dt/dz))
        else:
            gradients.append(0)
    
    if not gradients:
        return None
    
    # Find depth with maximum gradient (thermocline)
    max_gradient_idx = gradients.index(max(gradients))
    return depths[max_gradient_idx + 1]

def detect_oxygen_minimum_zone(oxygen_values: List[float], depths: List[float], 
                              threshold: float = 50.0) -> List[Tuple[float, float]]:
    """Detect oxygen minimum zones."""
    
    omz_zones = []
    in_omz = False
    omz_start = None
    
    for i, (oxygen, depth) in enumerate(zip(oxygen_values, depths)):
        if oxygen is not None and oxygen < threshold:
            if not in_omz:
                in_omz = True
                omz_start = depth
        else:
            if in_omz:
                omz_zones.append((omz_start, depth))
                in_omz = False
                omz_start = None
    
    # Close any open OMZ at the end
    if in_omz and omz_start is not None:
        omz_zones.append((omz_start, depths[-1]))
    
    return omz_zones

def calculate_mixed_layer_depth(temperatures: List[float], depths: List[float], 
                               criterion: float = 0.2) -> Optional[float]:
    """Calculate mixed layer depth based on temperature criterion."""
    
    if len(temperatures) < 3 or len(depths) != len(temperatures):
        return None
    
    surface_temp = temperatures[0]
    
    for i, (temp, depth) in enumerate(zip(temperatures, depths)):
        if abs(temp - surface_temp) > criterion:
            return depth
    
    return None

def classify_water_mass(temperature: float, salinity: float, depth: float, region: str) -> str:
    """Classify water mass based on T-S characteristics."""
    
    if depth < 200:
        if region == "Arabian Sea":
            if temperature > 25 and salinity > 35.5:
                return "Arabian Sea Surface Water"
        elif region == "Bay of Bengal":
            if temperature > 25 and salinity < 34.5:
                return "Bay of Bengal Surface Water"
        return "Surface Water"
    
    elif 200 <= depth < 1000:
        if salinity > 35.0 and temperature < 20:
            return "Arabian Sea Water"
        elif salinity < 34.8 and temperature < 15:
            return "Bay of Bengal Water" 
        return "Intermediate Water"
    
    elif 1000 <= depth < 3000:
        if temperature < 10 and salinity < 34.7:
            return "Indian Deep Water"
        return "Deep Water"
    
    else:
        if temperature < 4 and salinity < 34.7:
            return "Antarctic Bottom Water"
        return "Bottom Water"

def calculate_density(temperature: float, salinity: float, pressure: float = 0) -> float:
    """Calculate seawater density using simplified equation of state."""
    
    # Simplified UNESCO equation of state for seawater
    # This is a basic approximation - production systems should use more accurate formulas
    
    T = temperature
    S = salinity
    P = pressure
    
    # Pure water density at atmospheric pressure
    rho_w = (999.842594 + 6.793952e-2 * T - 9.095290e-3 * T**2 + 
             1.001685e-4 * T**3 - 1.120083e-6 * T**4 + 6.536332e-9 * T**5)
    
    # Salinity effects
    A = (8.24493e-1 - 4.0899e-3 * T + 7.6438e-5 * T**2 - 
         8.2467e-7 * T**3 + 5.3875e-9 * T**4)
    
    B = (-5.72466e-3 + 1.0227e-4 * T - 1.6546e-6 * T**2)
    
    C = 4.8314e-4
    
    # Density with salinity
    rho = rho_w + A * S + B * S**(3/2) + C * S**2
    
    # Pressure correction (simplified)
    if P > 0:
        rho = rho * (1 + P / 22000)  # Very rough approximation
    
    return rho