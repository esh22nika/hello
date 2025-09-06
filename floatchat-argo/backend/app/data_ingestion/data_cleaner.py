# # =====================================================================================
# # FILE: backend/app/data_ingestion/data_cleaner.py  
# # PURPOSE: Quality control and data formatting
# # =====================================================================================

# import logging
# import numpy as np
# import pandas as pd
# from typing import List, Dict, Any, Tuple, Optional
# from ..models.argo_models import ArgoProfile, ArgoMeasurement, QualityFlag

# logger = logging.getLogger(__name__)

# class DataCleaner:
#     """Quality control and cleaning for ARGO data"""
    
#     def __init__(self):
#         self.qc_thresholds = {
#             'temperature': {'min': -2.5, 'max': 40.0, 'gradient_max': 5.0},
#             'salinity': {'min': 30.0, 'max': 42.0, 'gradient_max': 2.0},
#             'pressure': {'min': -5.0, 'max': 11000.0},
#             'oxygen': {'min': 0.0, 'max': 600.0},
#             'ph': {'min': 6.0, 'max': 9.0}
#         }
        
#     async def clean_profile(self, profile: ArgoProfile) -> ArgoProfile:
#         """Apply quality control to ARGO profile"""
#         logger.info(f"Cleaning profile {profile.float_id} cycle {profile.cycle_number}")
        
#         # Clean measurements
#         cleaned_measurements = []
#         for measurement in profile.measurements:
#             cleaned_measurement = self._clean_measurement(measurement)
#             if cleaned_measurement:
#                 cleaned_measurements.append(cleaned_measurement)
        
#         # Update profile
#         profile.measurements = sorted(cleaned_measurements, key=lambda x: x.depth)
#         profile.n_levels = len(cleaned_measurements)
#         profile.max_depth = max([m.depth for m in cleaned_measurements], default=0)
        
#         # Calculate derived properties
#         profile.thermocline_depth = self._calculate_thermocline_depth(cleaned_measurements)
#         profile.mld_depth = self._calculate_mixed_layer_depth(cleaned_measurements)
        
#         logger.info(f"Profile cleaned: {len(cleaned_measurements)} valid measurements")
#         return profile
    
#     def _clean_measurement(self, measurement: ArgoMeasurement) -> Optional[ArgoMeasurement]:
#         """Clean individual measurement"""
#         # Check for missing depth
#         if measurement.depth is None or np.isnan(measurement.depth):
#             return None
        
#         # Validate each parameter
#         for param, value in [
#             ('temperature', measurement.temperature),
#             ('salinity', measurement.salinity),
#             ('pressure', measurement.pressure),
#             ('oxygen', measurement.oxygen),
#             ('ph', measurement.ph)
#         ]:
#             if value is not None and not np.isnan(value):
#                 if param in self.qc_thresholds:
#                     thresholds = self.qc_thresholds[param]
#                     if value < thresholds['min'] or value > thresholds['max']:
#                         logger.warning(f"Parameter {param} out of range: {value}")
#                         setattr(measurement, param, None)
        
#         return measurement
    
#     def _calculate_thermocline_depth(self, measurements: List[ArgoMeasurement]) -> Optional[float]:
#         """Calculate thermocline depth (max temperature gradient)"""
#         try:
#             temps = [m.temperature for m in measurements if m.temperature is not None]
#             depths = [m.depth for m in measurements if m.temperature is not None]
            
#             if len(temps) < 3:
#                 return None
            
#             # Calculate temperature gradients
#             gradients = np.abs(np.gradient(temps, depths))
#             max_gradient_idx = np.argmax(gradients)
            
#             return depths[max_gradient_idx]
            
#         except Exception as e:
#             logger.warning(f"Thermocline calculation failed: {e}")
#             return None
    
#     def _calculate_mixed_layer_depth(self, measurements: List[ArgoMeasurement]) -> Optional[float]:
#         """Calculate mixed layer depth (temperature criterion)"""
#         try:
#             surface_temp = None
#             for m in measurements:
#                 if m.temperature is not None and m.depth <= 10:
#                     surface_temp = m.temperature
#                     break
            
#             if surface_temp is None:
#                 return None
            
#             # Find depth where temperature differs by 0.2°C from surface
#             for m in measurements:
#                 if (m.temperature is not None and 
#                     abs(m.temperature - surface_temp) > 0.2):
#                     return m.depth
            
#             return None
            
#         except Exception as e:
#             logger.warning(f"Mixed layer depth calculation failed: {e}")
#             return None