# # backend/app/ingest/argo_global_crawler.py
# """
# Enhanced ARGO Global Data Repository Crawler for SIH 2025
# Targets: ftp.ifremer.fr/ifremer/argo (Global) + INCOIS Indian Ocean Network
# """

# import asyncio
# import ftplib
# import logging
# from pathlib import Path
# from typing import List, Dict, Any, Optional
# import pandas as pd
# import requests
# from datetime import datetime, timedelta
# import netCDF4 as nc
# import numpy as np

# logger = logging.getLogger(__name__)

# class ArgoGlobalCrawler:
#     """Official ARGO Global Data Repository Crawler"""
    
#     def __init__(self):
#         self.ftp_host = "ftp.ifremer.fr"
#         self.base_path = "/ifremer/argo"
#         self.incois_base = "https://incois.gov.in/OON"
        
#         # Target Indian Ocean region for SIH competition
#         self.target_bounds = {
#             'lat_min': -40, 'lat_max': 30,
#             'lon_min': 30, 'lon_max': 120
#         }
    
#     async def crawl_global_index(self) -> pd.DataFrame:
#         """Download and parse ar_index_global_prof.txt from official ARGO FTP"""
#         try:
#             ftp = ftplib.FTP(self.ftp_host)
#             ftp.login()
#             ftp.cwd(self.base_path)
            
#             # Download global profile index
#             index_path = "ar_index_global_prof.txt"
#             local_file = Path("data/raw/ar_index_global_prof.txt")
#             local_file.parent.mkdir(parents=True, exist_ok=True)
            
#             with open(local_file, 'wb') as f:
#                 ftp.retrbinary(f'RETR {index_path}', f.write)
            
#             ftp.quit()
            
#             # Parse index file (skip first 8 comment lines)
#             df = pd.read_csv(local_file, skiprows=8, sep=',')
            
#             # Filter for Indian Ocean region
#             indian_ocean_mask = (
#                 (df['latitude'] >= self.target_bounds['lat_min']) &
#                 (df['latitude'] <= self.target_bounds['lat_max']) &
#                 (df['longitude'] >= self.target_bounds['lon_min']) &
#                 (df['longitude'] <= self.target_bounds['lon_max'])
#             )
            
#             indian_ocean_profiles = df[indian_ocean_mask].copy()
#             logger.info(f"Found {len(indian_ocean_profiles)} ARGO profiles in Indian Ocean")
            
#             return indian_ocean_profiles
            
#         except Exception as e:
#             logger.error(f"Error accessing ARGO Global FTP: {e}")
#             return pd.DataFrame()
    
#     async def download_netcdf_profiles(self, profile_list: List[str], max_files: int = 500) -> List[Path]:
#         """Download NetCDF profile files from official ARGO repository"""
#         downloaded_files = []
        
#         try:
#             ftp = ftplib.FTP(self.ftp_host)
#             ftp.login()
            
#             for i, file_path in enumerate(profile_list[:max_files]):
#                 try:
#                     remote_path = f"{self.base_path}/{file_path}"
#                     local_path = Path(f"data/raw/argo_ftp/{Path(file_path).name}")
#                     local_path.parent.mkdir(parents=True, exist_ok=True)
                    
#                     ftp.cwd("/")  # Reset to root
                    
#                     with open(local_path, 'wb') as f:
#                         ftp.retrbinary(f'RETR {remote_path}', f.write)
                    
#                     # Validate NetCDF file
#                     if self._validate_netcdf(local_path):
#                         downloaded_files.append(local_path)
#                         logger.info(f"Downloaded {i+1}/{max_files}: {local_path.name}")
#                     else:
#                         local_path.unlink(missing_ok=True)
                        
#                 except Exception as e:
#                     logger.warning(f"Failed to download {file_path}: {e}")
#                     continue
            
#             ftp.quit()
            
#         except Exception as e:
#             logger.error(f"FTP connection error: {e}")
        
#         return downloaded_files
    
#     def _validate_netcdf(self, file_path: Path) -> bool:
#         """Validate NetCDF file has required ARGO variables"""
#         try:
#             with nc.Dataset(file_path, 'r') as ds:
#                 required_vars = ['PRES', 'TEMP', 'PSAL', 'JULD', 'LATITUDE', 'LONGITUDE']
#                 return all(var in ds.variables for var in required_vars)
#         except:
#             return False

# class INCOISPortalCrawler:
#     """Official INCOIS Indian Ocean Network Crawler"""
    
#     def __init__(self):
#         self.base_url = "https://incois.gov.in/OON"
#         self.session = requests.Session()
#         self.session.headers.update({
#             'User-Agent': 'SIH2025-FloatChat-Bot/1.0'
#         })
    
#     async def crawl_indian_float_data(self) -> List[Dict[str, Any]]:
#         """Scrape INCOIS portal for Indian ARGO float information"""
#         float_data = []
        
#         try:
#             # Main ARGO page
#             response = self.session.get(f"{self.base_url}/index.jsp", timeout=30)
#             if response.status_code != 200:
#                 logger.error(f"Cannot access INCOIS portal: {response.status_code}")
#                 return []
            
#             # Look for data products and deployment info
#             data_links = self._extract_data_links(response.text)
            
#             for link in data_links:
#                 try:
#                     data_response = self.session.get(link, timeout=30)
#                     if data_response.status_code == 200:
#                         float_info = self._parse_float_page(data_response.text, link)
#                         float_data.extend(float_info)
#                 except Exception as e:
#                     logger.warning(f"Error parsing {link}: {e}")
                    
#         except Exception as e:
#             logger.error(f"Error crawling INCOIS portal: {e}")
        
#         return float_data
    
#     def _extract_data_links(self, html_content: str) -> List[str]:
#         """Extract relevant data links from INCOIS portal"""
#         from bs4 import BeautifulSoup
        
#         soup = BeautifulSoup(html_content, 'html.parser')
#         links = []
        
#         # Look for ARGO-related links
#         for a in soup.find_all('a', href=True):
#             href = a['href']
#             text = a.get_text().lower()
            
#             if any(keyword in text for keyword in ['argo', 'float', 'profile', 'data']):
#                 if href.startswith('http'):
#                     links.append(href)
#                 else:
#                     links.append(f"{self.base_url}/{href.lstrip('/')}")
        
#         return links
    
#     def _parse_float_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
#         """Parse individual float data pages"""
#         from bs4 import BeautifulSoup
        
#         soup = BeautifulSoup(html_content, 'html.parser')
#         float_data = []
        
#         # Extract tables with float information
#         tables = soup.find_all('table')
#         for table in tables:
#             rows = table.find_all('tr')
#             for row in rows[1:]:  # Skip header
#                 cells = [td.get_text().strip() for td in row.find_all(['td', 'th'])]
#                 if len(cells) >= 4:  # Minimum expected columns
#                     float_info = {
#                         'source_url': url,
#                         'extracted_at': datetime.utcnow(),
#                         'data_type': 'incois_portal',
#                         'raw_data': cells
#                     }
#                     float_data.append(float_info)
        
#         return float_data

# # backend/app/ingest/enhanced_parser.py
# """
# Enhanced NetCDF Parser for Official ARGO Data with Full Variable Support
# """

# import netCDF4 as nc
# import numpy as np
# import pandas as pd
# from datetime import datetime
# from typing import Dict, Any, List, Optional
# import logging

# logger = logging.getLogger(__name__)

# class EnhancedArgoParser:
#     """Enhanced parser for official ARGO NetCDF files with BGC support"""
    
#     def __init__(self):
#         # Complete ARGO variable mapping
#         self.core_variables = {
#             'PRES': 'pressure',
#             'TEMP': 'temperature', 
#             'PSAL': 'salinity'
#         }
        
#         self.bgc_variables = {
#             'DOXY': 'oxygen',
#             'DOXY2': 'oxygen_2',
#             'CHLA': 'chlorophyll_a',
#             'BBP700': 'backscatter_700',
#             'PH_IN_SITU_TOTAL': 'ph_total',
#             'NITRATE': 'nitrate',
#             'BISULFIDE': 'bisulfide',
#             'TURBIDITY': 'turbidity'
#         }
        
#         self.deep_variables = {
#             'PRES_DEEP': 'pressure_deep',
#             'TEMP_DEEP': 'temperature_deep',
#             'PSAL_DEEP': 'salinity_deep'
#         }
        
#         self.quality_flags = {
#             0: 'no_qc',
#             1: 'good',
#             2: 'probably_good', 
#             3: 'probably_bad',
#             4: 'bad',
#             5: 'changed',
#             8: 'estimated',
#             9: 'missing'
#         }
    
#     async def parse_official_profile(self, file_path: str) -> Dict[str, Any]:
#         """Parse official ARGO NetCDF file with complete variable extraction"""
#         try:
#             with nc.Dataset(file_path, 'r') as dataset:
#                 profile = await self._extract_complete_profile(dataset, file_path)
#                 return profile
#         except Exception as e:
#             logger.error(f"Failed to parse {file_path}: {e}")
#             return {}
    
#     async def _extract_complete_profile(self, dataset: nc.Dataset, file_path: str) -> Dict[str, Any]:
#         """Extract all available data from ARGO profile"""
        
#         # Basic metadata
#         platform_number = self._safe_extract(dataset, 'PLATFORM_NUMBER', 0)
#         cycle_number = self._safe_extract(dataset, 'CYCLE_NUMBER', 0)
        
#         if not platform_number:
#             return {}
        
#         # Clean platform number
#         if hasattr(platform_number, '__iter__') and not isinstance(platform_number, str):
#             platform_number = ''.join(chr(c) for c in platform_number if c != 0).strip()
#         else:
#             platform_number = str(platform_number).strip()
        
#         # Position and time
#         longitude = float(self._safe_extract(dataset, 'LONGITUDE', 0))
#         latitude = float(self._safe_extract(dataset, 'LATITUDE', 0))
#         juld = self._safe_extract(dataset, 'JULD', 0)
        
#         # Convert JULD to datetime
#         try:
#             juld_units = getattr(dataset.variables.get('JULD'), 'units', 'days since 1950-01-01T00:00:00Z')
#             profile_date = nc.num2date(juld, juld_units, only_use_cftime_datetimes=False)
#             if hasattr(profile_date, 'item'):
#                 profile_date = profile_date.item()
#         except:
#             profile_date = datetime.utcnow()
        
#         # Determine float type and available parameters
#         float_type, available_params = self._classify_float_type(dataset)
        
#         # Extract measurements
#         measurements = await self._extract_all_measurements(dataset)
        
#         # Calculate derived statistics
#         derived_stats = self._calculate_comprehensive_stats(measurements)
        
#         # Generate enhanced RAG summary
#         rag_summary = self._generate_enhanced_summary(
#             platform_number, cycle_number, profile_date, 
#             latitude, longitude, measurements, derived_stats, float_type
#         )
        
#         profile_data = {
#             'float_id': platform_number,
#             'profile_id': f"{platform_number}_{int(cycle_number):03d}",
#             'cycle_number': int(cycle_number),
#             'date': profile_date,
#             'coordinates': {
#                 'type': 'Point',
#                 'coordinates': [longitude, latitude]
#             },
#             'region': self._classify_indian_ocean_region(longitude, latitude),
#             'float_type': float_type,
#             'available_parameters': available_params,
#             'measurements': measurements,
#             'derived_stats': derived_stats,
#             'data_quality': self._assess_data_quality(dataset, measurements),
#             'source_file': file_path,
#             'processed_at': datetime.utcnow(),
#             'rag_summary': rag_summary
#         }
        
#         return profile_data
    
#     def _classify_float_type(self, dataset: nc.Dataset) -> tuple:
#         """Classify float type based on available variables"""
#         available_vars = list(dataset.variables.keys())
#         available_params = []
        
#         # Core parameters
#         for nc_var, param in self.core_variables.items():
#             if nc_var in available_vars:
#                 available_params.append(param)
        
#         # BGC parameters
#         bgc_count = 0
#         for nc_var, param in self.bgc_variables.items():
#             if nc_var in available_vars:
#                 available_params.append(param)
#                 bgc_count += 1
        
#         # Deep parameters
#         deep_count = 0
#         for nc_var, param in self.deep_variables.items():
#             if nc_var in available_vars:
#                 available_params.append(param)
#                 deep_count += 1
        
#         # Classify float type
#         if bgc_count >= 2:
#             float_type = 'bgc'
#         elif deep_count >= 1:
#             float_type = 'deep'
#         else:
#             float_type = 'core'
        
#         return float_type, available_params
    
#     async def _extract_all_measurements(self, dataset: nc.Dataset) -> List[Dict[str, Any]]:
#         """Extract all measurement data with quality control"""
#         measurements = []
        
#         # Get pressure data (required)
#         pres_data = self._safe_extract_array(dataset, 'PRES')
#         if pres_data is None:
#             return measurements
        
#         n_levels = len(pres_data)
        
#         for i in range(n_levels):
#             if np.ma.is_masked(pres_data[i]) or np.isnan(pres_data[i]) or pres_data[i] < 0:
#                 continue
                
#             measurement = {
#                 'depth': float(pres_data[i]),
#                 'pressure': float(pres_data[i])
#             }
            
#             # Add all available core parameters
#             for nc_var, param_name in self.core_variables.items():
#                 if nc_var == 'PRES':  # Already handled
#                     continue
                    
#                 value = self._extract_measurement_value(dataset, nc_var, i)
#                 qc_flag = self._extract_qc_flag(dataset, f"{nc_var}_QC", i)
                
#                 if value is not None:
#                     measurement[param_name] = float(value)
#                     if qc_flag is not None:
#                         if 'qc_flags' not in measurement:
#                             measurement['qc_flags'] = {}
#                         measurement['qc_flags'][param_name] = int(qc_flag)
            
#             # Add BGC parameters
#             for nc_var, param_name in self.bgc_variables.items():
#                 value = self._extract_measurement_value(dataset, nc_var, i)
#                 qc_flag = self._extract_qc_flag(dataset, f"{nc_var}_QC", i)
                
#                 if value is not None:
#                     measurement[param_name] = float(value)
#                     if qc_flag is not None:
#                         if 'qc_flags' not in measurement:
#                             measurement['qc_flags'] = {}
#                         measurement['qc_flags'][param_name] = int(qc_flag)
            
#             # Only add measurement if it has data beyond just depth
#             if len(measurement) > 2:
#                 measurements.append(measurement)
        
#         # Sort by depth
#         measurements.sort(key=lambda x: x['depth'])
#         return measurements
    
#     def _classify_indian_ocean_region(self, lon: float, lat: float) -> str:
#         """Classify Indian Ocean regions for SIH competition"""
#         if 50 <= lon <= 77 and 8 <= lat <= 25:
#             return "Arabian Sea"
#         elif 77 <= lon <= 95 and 5 <= lat <= 22:
#             return "Bay of Bengal"  
#         elif 30 <= lon <= 100 and -40 <= lat <= 5:
#             return "Southern Indian Ocean"
#         elif 30 <= lon <= 120 and 5 <= lat <= 30:
#             return "Northern Indian Ocean"
#         else:
#             return "Indian Ocean"
    
#     def _generate_enhanced_summary(self, float_id: str, cycle: int, date: datetime,
#                                  lat: float, lon: float, measurements: List[Dict],
#                                  stats: Dict, float_type: str) -> str:
#         """Generate comprehensive RAG summary for LLM"""
        
#         summary_parts = []
        
#         # Basic identification
#         summary_parts.append(f"ARGO Float {float_id} cycle {cycle:03d}")
#         summary_parts.append(f"Date: {date.strftime('%Y-%m-%d')}")
#         summary_parts.append(f"Location: {lat:.2f}°N, {lon:.2f}°E")
#         summary_parts.append(f"Region: {self._classify_indian_ocean_region(lon, lat)}")
#         summary_parts.append(f"Float type: {float_type.upper()}")
        
#         # Measurement summary
#         if measurements:
#             summary_parts.append(f"Measurements: {len(measurements)} depth levels")
#             summary_parts.append(f"Maximum depth: {stats.get('max_depth', 0):.0f}m")
        
#         # Parameter-specific summaries
#         if 'temperature_surface' in stats:
#             summary_parts.append(f"Surface temperature: {stats['temperature_surface']:.1f}°C")
#         if 'temperature_mean' in stats:
#             summary_parts.append(f"Mean temperature: {stats['temperature_mean']:.1f}°C")
#         if 'salinity_surface' in stats:
#             summary_parts.append(f"Surface salinity: {stats['salinity_surface']:.1f} PSU")
#         if 'salinity_mean' in stats:
#             summary_parts.append(f"Mean salinity: {stats['salinity_mean']:.1f} PSU")
        
#         # BGC parameters
#         bgc_params = []
#         for measurement in measurements[:5]:  # Check first few measurements
#             for param in ['oxygen', 'chlorophyll_a', 'ph_total', 'nitrate']:
#                 if param in measurement and param not in bgc_params:
#                     bgc_params.append(param)
        
#         if bgc_params:
#             summary_parts.append(f"BGC parameters: {', '.join(bgc_params)}")
        
#         # Quality assessment
#         good_measurements = sum(1 for m in measurements if not any(
#             qc > 2 for qc in m.get('qc_flags', {}).values()
#         ))
#         if good_measurements > 0:
#             summary_parts.append(f"Good quality data: {good_measurements} levels")
        
#         return ". ".join(summary_parts) + "."
    
#     def _safe_extract(self, dataset: nc.Dataset, var_name: str, index: int = None) -> Any:
#         """Safely extract variable from dataset"""
#         try:
#             if var_name not in dataset.variables:
#                 return None
#             var = dataset.variables[var_name]
#             if index is not None:
#                 value = var[index] if len(var.shape) > 0 else var[:]
#             else:
#                 value = var[:]
            
#             if np.ma.is_masked(value) and np.ma.is_masked(value).all():
#                 return None
#             if np.ma.is_masked(value):
#                 value = value.filled(np.nan)
            
#             return value
#         except:
#             return None
    
#     def _safe_extract_array(self, dataset: nc.Dataset, var_name: str) -> Optional[np.ndarray]:
#         """Safely extract array variable"""
#         try:
#             if var_name not in dataset.variables:
#                 return None
#             return dataset.variables[var_name][:]
#         except:
#             return None
    
#     def _extract_measurement_value(self, dataset: nc.Dataset, var_name: str, index: int) -> Optional[float]:
#         """Extract measurement value at specific depth index"""
#         try:
#             if var_name not in dataset.variables:
#                 return None
#             var_data = dataset.variables[var_name][:]
#             if index >= len(var_data):
#                 return None
#             value = var_data[index]
#             if np.ma.is_masked(value) or np.isnan(value):
#                 return None
#             return float(value)
#         except:
#             return None
    
#     def _extract_qc_flag(self, dataset: nc.Dataset, qc_var_name: str, index: int) -> Optional[int]:
#         """Extract quality control flag"""
#         try:
#             if qc_var_name not in dataset.variables:
#                 return None
#             qc_data = dataset.variables[qc_var_name][:]
#             if index >= len(qc_data):
#                 return None
#             qc_value = qc_data[index]
#             if np.ma.is_masked(qc_value) or np.isnan(qc_value):
#                 return None
#             return int(qc_value)
#         except:
#             return None
    
#     def _calculate_comprehensive_stats(self, measurements: List[Dict]) -> Dict[str, Any]:
#         """Calculate comprehensive statistics from measurements"""
#         if not measurements:
#             return {}
        
#         stats = {}
        
#         # Basic depth statistics
#         depths = [m['depth'] for m in measurements]
#         stats['max_depth'] = max(depths)
#         stats['min_depth'] = min(depths)
#         stats['depth_levels'] = len(depths)
        
#         # Calculate stats for all available parameters
#         for param in ['temperature', 'salinity', 'oxygen', 'chlorophyll_a', 'ph_total', 'nitrate']:
#             values = [m[param] for m in measurements if param in m and not np.isnan(m[param])]
            
#             if values:
#                 stats[f'{param}_mean'] = np.mean(values)
#                 stats[f'{param}_min'] = np.min(values)
#                 stats[f'{param}_max'] = np.max(values)
#                 stats[f'{param}_std'] = np.std(values)
                
#                 # Surface value (shallowest measurement with this parameter)
#                 surface_measurement = next((m for m in measurements if param in m), None)
#                 if surface_measurement:
#                     stats[f'{param}_surface'] = surface_measurement[param]
        
#         return stats
    
#     def _assess_data_quality(self, dataset: nc.Dataset, measurements: List[Dict]) -> Dict[str, Any]:
#         """Assess overall data quality"""
#         total_measurements = len(measurements)
#         if total_measurements == 0:
#             return {'overall_quality': 'no_data'}
        
#         # Count quality flags
#         quality_counts = {flag: 0 for flag in self.quality_flags.values()}
        
#         for measurement in measurements:
#             qc_flags = measurement.get('qc_flags', {})
#             for param, qc_flag in qc_flags.items():
#                 if qc_flag in self.quality_flags:
#                     quality_counts[self.quality_flags[qc_flag]] += 1
        
#         good_count = quality_counts.get('good', 0) + quality_counts.get('probably_good', 0)
#         bad_count = quality_counts.get('bad', 0) + quality_counts.get('probably_bad', 0)
        
#         quality_percentage = (good_count / max(sum(quality_counts.values()), 1)) * 100
        
#         return {
#             'total_measurements': total_measurements,
#             'quality_percentage': quality_percentage,
#             'good_measurements': good_count,
#             'bad_measurements': bad_count,
#             'quality_distribution': quality_counts,
#             'overall_quality': 'good' if quality_percentage > 80 else 'fair' if quality_percentage > 60 else 'poor'
#         }