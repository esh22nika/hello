# # =====================================================================================
# # FILE: backend/app/data_ingestion/netcdf_processor.py
# # PURPOSE: NetCDF parsing and validation for ARGO data
# # =====================================================================================

# import logging
# import asyncio
# import xarray as xr
# import numpy as np
# from pathlib import Path
# from typing import Dict, List, Optional, Any, Tuple
# from datetime import datetime
# import netCDF4
# from ..models.argo_models import ArgoProfile, ArgoMeasurement, QualityFlag

# logger = logging.getLogger(__name__)

# class NetCDFProcessor:
#     """Process NetCDF files from ARGO floats"""
    
#     def __init__(self):
#         self.supported_variables = {
#             'PRES': 'pressure',
#             'TEMP': 'temperature', 
#             'PSAL': 'salinity',
#             'DOXY': 'oxygen',
#             'PH_IN_SITU_TOTAL': 'ph',
#             'NITRATE': 'nitrate',
#             'CHLA': 'chlorophyll'
#         }
        
#     async def process_profile_file(self, filepath: Path) -> Optional[ArgoProfile]:
#         """Process single ARGO profile NetCDF file"""
#         try:
#             logger.info(f"Processing NetCDF file: {filepath.name}")
            
#             with xr.open_dataset(filepath) as ds:
#                 # Extract metadata
#                 float_id = str(ds.attrs.get('platform_number', ''))
#                 cycle_number = int(ds.attrs.get('cycle_number', 0))
                
#                 # Geographic and temporal data
#                 lat = float(ds['LATITUDE'].values[0])
#                 lon = float(ds['LONGITUDE'].values[0])
                
#                 # Handle date extraction
#                 try:
#                     julian_day = ds['JULD'].values[0]
#                     reference_date = datetime(1950, 1, 1)
#                     profile_date = reference_date + pd.Timedelta(days=float(julian_day))
#                 except Exception as e:
#                     logger.warning(f"Date extraction failed: {e}")
#                     profile_date = datetime.now()
                
#                 # Extract measurements
#                 measurements = self._extract_measurements(ds)
                
#                 # Create profile
#                 profile = ArgoProfile(
#                     float_id=float_id,
#                     cycle_number=cycle_number,
#                     latitude=lat,
#                     longitude=lon,
#                     date=profile_date,
#                     platform_number=float_id,
#                     measurements=measurements,
#                     n_levels=len(measurements),
#                     max_depth=max([m.depth for m in measurements], default=0),
#                     ocean_region=self._classify_region(lat, lon)
#                 )
                
#                 logger.info(f"Processed profile {float_id} cycle {cycle_number} with {len(measurements)} measurements")
#                 return profile
                
#         except Exception as e:
#             logger.error(f"NetCDF processing failed for {filepath}: {e}")
#             return None
    
#     def _extract_measurements(self, ds: xr.Dataset) -> List[ArgoMeasurement]:
#         """Extract measurements from NetCDF dataset"""
#         measurements = []
        
#         try:
#             # Get pressure/depth data
#             pressures = ds['PRES'].values.flatten()
#             depths = self._pressure_to_depth(pressures)
            
#             # Process each measurement level
#             for i, (pressure, depth) in enumerate(zip(pressures, depths)):
#                 if np.isnan(pressure) or np.isnan(depth):
#                     continue
                    
#                 measurement = ArgoMeasurement(depth=float(depth), pressure=float(pressure))
                
#                 # Extract available parameters
#                 for nc_var, attr_name in self.supported_variables.items():
#                     if nc_var in ds.variables:
#                         values = ds[nc_var].values.flatten()
#                         qc_values = ds.get(f'{nc_var}_QC', None)
                        
#                         if i < len(values) and not np.isnan(values[i]):
#                             setattr(measurement, attr_name, float(values[i]))
                            
#                             # Extract QC flag
#                             if qc_values is not None and i < len(qc_values.values.flatten()):
#                                 qc_flag = str(qc_values.values.flatten()[i])
#                                 if hasattr(measurement, f'{attr_name}_qc'):
#                                     setattr(measurement, f'{attr_name}_qc', QualityFlag(qc_flag))
                
#                 measurements.append(measurement)
                
#         except Exception as e:
#             logger.error(f"Measurement extraction failed: {e}")
        
#         return sorted(measurements, key=lambda x: x.depth)
    
#     def _pressure_to_depth(self, pressures: np.ndarray) -> np.ndarray:
#         """Convert pressure to depth using UNESCO formula"""
#         # Simplified conversion: depth ≈ pressure * 1.019716
#         # For more accuracy, full UNESCO algorithm should be implemented
#         return pressures * 1.019716
    
#     def _classify_region(self, lat: float, lon: float) -> str:
#         """Classify ocean region based on coordinates"""
#         if 10 <= lat <= 25 and 50 <= lon <= 80:
#             return "Arabian Sea"
#         elif 5 <= lat <= 22 and 80 <= lon <= 100:
#             return "Bay of Bengal"
#         elif -40 <= lat <= 30 and 20 <= lon <= 120:
#             return "Indian Ocean"
#         else:
#             return "Unknown"