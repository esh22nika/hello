# """
# Data parsers for ARGO NetCDF files and INCOIS portal content.

# Tech Stack:
# - netCDF4: NetCDF file parsing for ARGO data
# - xarray: N-dimensional labeled arrays and datasets
# - argopy: Specialized ARGO data access library
# - pdfminer.six: PDF text extraction
# - beautifulsoup4: HTML parsing for INCOIS portal
# - numpy: Numerical operations for oceanographic calculations

# Purpose: Parse various data formats from ARGO sources into standardized
# Python dictionaries for database storage and RAG processing.
# """

# import asyncio
# import logging
# import re
# from datetime import datetime
# from typing import List, Dict, Any, Optional, Tuple, Union
# from pathlib import Path
# import hashlib

# import netCDF4 as nc
# import xarray as xr
# import numpy as np
# import pandas as pd
# from pdfminer.high_level import extract_text
# from pdfminer.layout import LAParams
# from bs4 import BeautifulSoup
# import requests
# from argopy import DataFetcher as ArgoDataFetcher

# from app.config import settings

# logger = logging.getLogger(__name__)

# class NetCDFParser:
#     """
#     Parser for ARGO NetCDF profile files.
#     Handles Core, BGC, and Deep ARGO float data formats.
#     """
    
#     def __init__(self):
#         self.quality_flags = {
#             0: "no_qc",
#             1: "good", 
#             2: "probably_good",
#             3: "probably_bad", 
#             4: "bad",
#             5: "changed",
#             8: "estimated",
#             9: "missing"
#         }
        
#         self.parameter_mapping = {
#             'TEMP': 'temperature',
#             'PSAL': 'salinity', 
#             'PRES': 'pressure',
#             'DOXY': 'oxygen',
#             'PH_IN_SITU_TOTAL': 'ph',
#             'NITRATE': 'nitrate',
#             'CHLA': 'chlorophyll',
#             'BBP700': 'backscatter'
#         }
    
#     async def parse_profile_file(self, file_path: Union[str, Path]) -> List[Dict[str, Any]]:
#         """
#         Parse a single NetCDF profile file.
        
#         Args:
#             file_path: Path to NetCDF file
            
#         Returns:
#             List of profile dictionaries (one per profile in file)
#         """
        
#         try:
#             file_path = Path(file_path)
#             logger.info(f"Parsing NetCDF file: {file_path}")
            
#             with nc.Dataset(file_path, 'r') as dataset:
#                 profiles = await self._extract_profiles_from_dataset(dataset, file_path)
            
#             logger.info(f"Extracted {len(profiles)} profiles from {file_path}")
#             return profiles
            
#         except Exception as e:
#             logger.error(f"Failed to parse {file_path}: {e}")
#             return []
    
#     async def _extract_profiles_from_dataset(
#         self, 
#         dataset: nc.Dataset, 
#         file_path: Path
#     ) -> List[Dict[str, Any]]:
#         """Extract all profiles from NetCDF dataset."""
        
#         profiles = []
        
#         # Get dimensions
#         n_prof = dataset.dimensions.get('N_PROF')
#         n_levels = dataset.dimensions.get('N_LEVELS')
        
#         if not n_prof or not n_levels:
#             logger.warning(f"Missing required dimensions in {file_path}")
#             return []
        
#         n_profiles = len(n_prof)
#         max_levels = len(n_levels)
        
#         logger.debug(f"Processing {n_profiles} profiles with max {max_levels} levels")
        
#         for prof_idx in range(n_profiles):
#             try:
#                 profile = await self._extract_single_profile(
#                     dataset, prof_idx, max_levels, file_path
#                 )
#                 if profile:
#                     profiles.append(profile)
#             except Exception as e:
#                 logger.warning(f"Failed to extract profile {prof_idx}: {e}")
#                 continue
        
#         return profiles
    
#     async def _extract_single_profile(
#         self,
#         dataset: nc.Dataset,
#         prof_idx: int,
#         max_levels: int,
#         file_path: Path
#     ) -> Optional[Dict[str, Any]]:
#         """Extract a single profile from the dataset."""
        
#         try:
#             # Extract basic metadata
#             platform_number = self._extract_variable(dataset, 'PLATFORM_NUMBER', prof_idx)
#             cycle_number = self._extract_variable(dataset, 'CYCLE_NUMBER', prof_idx)
            
#             if not platform_number or cycle_number is None:
#                 logger.warning(f"Missing platform number or cycle for profile {prof_idx}")
#                 return None
            
#             # Clean platform number (remove padding)
#             if isinstance(platform_number, np.ndarray):
#                 platform_number = ''.join(chr(c) for c in platform_number if c != 0).strip()
#             else:
#                 platform_number = str(platform_number).strip()
            
#             # Extract coordinates
#             longitude = self._extract_variable(dataset, 'LONGITUDE', prof_idx)
#             latitude = self._extract_variable(dataset, 'LATITUDE', prof_idx)
            
#             if longitude is None or latitude is None:
#                 logger.warning(f"Missing coordinates for profile {prof_idx}")
#                 return None
            
#             # Extract and convert date
#             juld = self._extract_variable(dataset, 'JULD', prof_idx)
#             if juld is None or np.ma.is_masked(juld):
#                 logger.warning(f"Missing date for profile {prof_idx}")
#                 return None
            
#             try:
#                 # Convert JULD to datetime
#                 juld_units = getattr(dataset.variables.get('JULD'), 'units', 'days since 1950-01-01T00:00:00Z')
#                 profile_date = nc.num2date(juld, juld_units, only_use_cftime_datetimes=False)
#                 if isinstance(profile_date, np.ndarray):
#                     profile_date = profile_date.item()
#             except Exception as e:
#                 logger.warning(f"Date conversion failed for profile {prof_idx}: {e}")
#                 return None
            
#             # Extract measurements
#             measurements = await self._extract_measurements(dataset, prof_idx, max_levels)
            
#             if not measurements:
#                 logger.warning(f"No valid measurements for profile {prof_idx}")
#                 return None
            
#             # Classify region based on coordinates
#             region = self._classify_region(float(longitude), float(latitude))
            
#             # Extract metadata
#             metadata = await self._extract_metadata(dataset, prof_idx)
            
#             # Calculate derived statistics
#             derived_stats = self._calculate_derived_stats(measurements)
            
#             # Generate profile ID
#             profile_id = f"{platform_number}_{int(cycle_number):03d}"
            
#             # Create profile data structure
#             profile_data = {
#                 'float_id': platform_number,
#                 'profile_id': profile_id,
#                 'cycle_number': int(cycle_number),
#                 'date': profile_date,
#                 'coordinates': {
#                     'type': 'Point',
#                     'coordinates': [float(longitude), float(latitude)]
#                 },
#                 'region': region,
#                 'measurements': measurements,
#                 'metadata': metadata,
#                 'derived_stats': derived_stats,
#                 'source_file': str(file_path),
#                 'processed_at': datetime.utcnow()
#             }
            
#             # Generate RAG summary
#             profile_data['rag_summary'] = self._generate_rag_summary(profile_data)
            
#             return profile_data
            
#         except Exception as e:
#             logger.error(f"Error extracting profile {prof_idx}: {e}")
#             return None
    
#     def _extract_variable(
#         self, 
#         dataset: nc.Dataset, 
#         var_name: str, 
#         prof_idx: int = None
#     ) -> Any:
#         """Safely extract variable from NetCDF dataset."""
        
#         try:
#             if var_name not in dataset.variables:
#                 return None
            
#             var = dataset.variables[var_name]
            
#             if prof_idx is not None:
#                 if len(var.shape) > 0 and var.shape[0] > prof_idx:
#                     value = var[prof_idx]
#                 else:
#                     return None
#             else:
#                 value = var[:]
            
#             # Handle masked arrays
#             if np.ma.is_masked(value):
#                 if np.ma.is_masked(value) and value.mask.all():
#                     return None
#                 value = value.filled(np.nan)
            
#             # Handle byte strings
#             if hasattr(value, 'dtype') and 'S' in str(value.dtype):
#                 if isinstance(value, np.ndarray):
#                     return ''.join(chr(c) for c in value if c != 0).strip()
#                 else:
#                     return str(value).strip()
            
#             return value
            
#         except Exception as e:
#             logger.debug(f"Could not extract {var_name}: {e}")
#             return None
    
#     async def _extract_measurements(
#         self,
#         dataset: nc.Dataset,
#         prof_idx: int,
#         max_levels: int
#     ) -> List[Dict[str, Any]]:
#         """Extract measurement data for all depth levels."""
        
#         measurements = []
        
#         # Get pressure/depth data
#         pres = self._extract_variable(dataset, 'PRES', prof_idx)
#         if pres is None:
#             return []
        
#         # Ensure pres is array-like
#         if not isinstance(pres, np.ndarray):
#             pres = np.array([pres])
        
#         for level_idx in range(min(len(pres), max_levels)):
#             try:
#                 depth_value = pres[level_idx] if level_idx < len(pres) else np.nan
                
#                 # Skip invalid depth values
#                 if np.isnan(depth_value) or depth_value < 0:
#                     continue
                
#                 measurement = {
#                     'depth': float(depth_value),
#                     'pressure': float(depth_value)  # ARGO pressure ≈ depth in meters
#                 }
                
#                 # Extract all available parameters
#                 for nc_param, standard_param in self.parameter_mapping.items():
#                     param_value = None
#                     param_qc = None
                    
#                     # Get parameter value
#                     if nc_param in dataset.variables:
#                         param_data = self._extract_variable(dataset, nc_param, prof_idx)
#                         if param_data is not None and isinstance(param_data, np.ndarray):
#                             if level_idx < len(param_data):
#                                 param_value = param_data[level_idx]
#                                 if not np.isnan(param_value):
#                                     measurement[standard_param] = float(param_value)
                    
#                     # Get quality control flag
#                     qc_var_name = f"{nc_param}_QC"
#                     if qc_var_name in dataset.variables:
#                         qc_data = self._extract_variable(dataset, qc_var_name, prof_idx)
#                         if qc_data is not None and isinstance(qc_data, np.ndarray):
#                             if level_idx < len(qc_data):
#                                 param_qc = qc_data[level_idx]
#                                 if not pd.isna(param_qc):
#                                     if 'qc_flags' not in measurement:
#                                         measurement['qc_flags'] = {}
#                                     measurement['qc_flags'][standard_param] = int(param_qc)
                
#                 # Only add measurement if it has at least one parameter besides depth
#                 if len(measurement) > 2:  # More than just depth and pressure
#                     measurements.append(measurement)
                    
#             except Exception as e:
#                 logger.debug(f"Error extracting level {level_idx}: {e}")
#                 continue
        
#         # Sort by depth
#         measurements.sort(key=lambda x: x['depth'])
#         return measurements
    
#     async def _extract_metadata(self, dataset: nc.Dataset, prof_idx: int) -> Dict[str, Any]:
#         """Extract profile metadata."""
        
#         metadata = {
#             'platform_type': 'ARGO_FLOAT',
#             'float_type': 'core'  # Default, will be updated based on available parameters
#         }
        
#         # Data center
#         data_centre = self._extract_variable(dataset, 'DATA_CENTRE', prof_idx)
#         if data_centre:
#             metadata['data_center'] = data_centre
        
#         # PI name
#         pi_name = self._extract_variable(dataset, 'PI_NAME', prof_idx)
#         if pi_name:
#             metadata['pi_name'] = pi_name
        
#         # Project name
#         project_name = self._extract_variable(dataset, 'PROJECT_NAME', prof_idx)
#         if project_name:
#             metadata['project_name'] = project_name
        
#         # WMO instrument type
#         wmo_inst_type = self._extract_variable(dataset, 'WMO_INST_TYPE', prof_idx)
#         if wmo_inst_type:
#             metadata['wmo_inst_type'] = str(wmo_inst_type)
        
#         # Determine float type based on available parameters
#         available_params = []
#         for nc_param in self.parameter_mapping.keys():
#             if nc_param in dataset.variables:
#                 available_params.append(self.parameter_mapping[nc_param])
        
#         metadata['sensors'] = available_params
        
#         # Classify float type
#         if 'oxygen' in available_params or 'ph' in available_params or 'nitrate' in available_params:
#             metadata['float_type'] = 'bgc'
#         elif any(param in dataset.variables for param in ['PRES_DEEP', 'TEMP_DEEP']):
#             metadata['float_type'] = 'deep'
        
#         return metadata
    
#     def _classify_region(self, longitude: float, latitude: float) -> str:
#         """Classify ocean region based on coordinates."""
        
#         # Indian Ocean regions
#         if 20 <= longitude <= 100:
#             if 10 <= latitude <= 30:
#                 if longitude <= 77:
#                     return "Arabian Sea"
#                 else:
#                     return "Bay of Bengal"
#             elif -40 <= latitude <= 10:
#                 return "Indian Ocean"
#             elif latitude < -40:
#                 return "Southern Ocean"
        
#         # Atlantic Ocean
#         elif -80 <= longitude <= 20:
#             if latitude > 0:
#                 return "North Atlantic"
#             else:
#                 return "South Atlantic"
        
#         # Pacific Ocean  
#         elif longitude > 100 or longitude < -80:
#             if latitude > 0:
#                 return "North Pacific"
#             else:
#                 return "South Pacific"
        
#         return "Unknown Ocean"
    
#     def _calculate_derived_stats(self, measurements: List[Dict[str, Any]]) -> Dict[str, Any]:
#         """Calculate derived statistics from measurements."""
        
#         stats = {}
        
#         if not measurements:
#             return stats
        
#         # Basic depth statistics
#         depths = [m['depth'] for m in measurements]
#         stats['max_depth'] = max(depths)
#         stats['min_depth'] = min(depths)
#         stats['depth_levels'] = len(depths)
        
#         # Parameter statistics
#         for param in ['temperature', 'salinity', 'oxygen']:
#             values = [m[param] for m in measurements if param in m and not np.isnan(m[param])]
            
#             if values:
#                 stats[f'{param}_mean'] = np.mean(values)
#                 stats[f'{param}_min'] = np.min(values)
#                 stats[f'{param}_max'] = np.max(values)
#                 stats[f'{param}_std'] = np.std(values)
                
#                 # Surface value (shallowest measurement)
#                 if param in measurements[0]:
#                     stats[f'{param}_surface'] = measurements[0][param]
        
#         # Calculate mixed layer depth (simplified)
#         if 'temperature' in [m for m in measurements[0].keys() if m in measurements[0]]:
#             stats['thermocline_depth'] = self._estimate_thermocline_depth(measurements)
        
#         return stats
    
#     def _estimate_thermocline_depth(self, measurements: List[Dict[str, Any]]) -> Optional[float]:
#         """Estimate thermocline depth using temperature gradient."""
        
#         try:
#             temps = []
#             depths = []
            
#             for m in measurements:
#                 if 'temperature' in m and not np.isnan(m['temperature']):
#                     temps.append(m['temperature'])
#                     depths.append(m['depth'])
            
#             if len(temps) < 3:
#                 return None
            
#             # Calculate temperature gradients
#             gradients = []
#             gradient_depths = []
            
#             for i in range(1, len(temps)):
#                 dt = temps[i-1] - temps[i]
#                 dz = depths[i] - depths[i-1]
#                 if dz > 0:
#                     gradient = dt / dz
#                     gradients.append(gradient)
#                     gradient_depths.append((depths[i-1] + depths[i]) / 2)
            
#             if not gradients:
#                 return None
            
#             # Find maximum gradient (thermocline)
#             max_gradient_idx = np.argmax(gradients)
#             return float(gradient_depths[max_gradient_idx])
            
#         except Exception:
#             return None
    
#     def _generate_rag_summary(self, profile_data: Dict[str, Any]) -> str:
#         """Generate human-readable summary for RAG retrieval."""
        
#         float_id = profile_data['float_id']
#         cycle = profile_data['cycle_number']
#         date_str = profile_data['date'].strftime('%Y-%m-%d')
#         region = profile_data['region']
        
#         measurements = profile_data['measurements']
#         stats = profile_data.get('derived_stats', {})
        
#         summary = f"Float {float_id} cycle {cycle:03d} ({date_str}) in {region}: "
        
#         # Add parameter information
#         param_info = []
        
#         if 'temperature_surface' in stats and 'temperature_mean' in stats:
#             param_info.append(f"surface temp {stats['temperature_surface']:.1f}°C, mean temp {stats['temperature_mean']:.1f}°C")
        
#         if 'salinity_mean' in stats:
#             param_info.append(f"salinity mean {stats['salinity_mean']:.1f} PSU")
        
#         if 'oxygen_mean' in stats:
#             param_info.append(f"oxygen mean {stats['oxygen_mean']:.1f} μmol/kg")
        
#         if param_info:
#             summary += "; ".join(param_info) + ". "
        
#         summary += f"{len(measurements)} measured levels"
        
#         if 'max_depth' in stats:
#             summary += f", max depth {stats['max_depth']:.0f}m"
        
#         return summary

# class ArgoDataFetcher:
#     """
#     Wrapper around argopy library for programmatic ARGO data access.
#     Provides unified interface for fetching data from ARGO servers.
#     """
    
#     def __init__(self):
#         self.parser = NetCDFParser()
    
#     async def fetch_profiles_by_region(
#         self,
#         bbox: Tuple[float, float, float, float],
#         date_range: Tuple[str, str],
#         limit: int = 100
#     ) -> List[Dict[str, Any]]:
#         """
#         Fetch profiles by geographic bounding box and date range.
        
#         Args:
#             bbox: (west, east, south, north) bounding box
#             date_range: (start_date, end_date) in 'YYYY-MM-DD' format
#             limit: Maximum number of profiles to fetch
            
#         Returns:
#             List of parsed profile dictionaries
#         """
        
#         try:
#             # Use argopy to fetch data
#             fetcher = ArgoDataFetcher()
#             ds = fetcher.region(bbox).load()
            
#             # Convert to our internal format
#             profiles = await self._convert_argopy_dataset(ds)
#             return profiles[:limit]
            
#         except Exception as e:
#             logger.error(f"Failed to fetch regional data: {e}")
#             return []
    
#     async def fetch_float_profiles(self, float_id: str) -> List[Dict[str, Any]]:
#         """Fetch all profiles for a specific float."""
        
#         try:
#             fetcher = ArgoDataFetcher()
#             ds = fetcher.float(int(float_id)).load()
            
#             profiles = await self._convert_argopy_dataset(ds)
#             return profiles
            
#         except Exception as e:
#             logger.error(f"Failed to fetch float {float_id} data: {e}")
#             return []
    
#     async def _convert_argopy_dataset(self, ds) -> List[Dict[str, Any]]:
#         """Convert argopy xarray dataset to our profile format."""
        
#         # This would need to be implemented based on argopy's data structure
#         # For now, return empty list
#         logger.warning("Argopy dataset conversion not implemented yet")
#         return []

# class INCOISPortalParser:
#     """
#     Parser for INCOIS Ocean Observation Network portal content.
#     Handles HTML pages, PDF documents, and CSV data files.
#     """
    
#     def __init__(self):
#         self.base_url = "https://incois.gov.in"
#         self.session = requests.Session()
#         self.session.headers.update({
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
#         })
    
#     async def parse_deployment_reports(self, urls: List[str]) -> List[Dict[str, Any]]:
#         """Parse INCOIS deployment report PDFs."""
        
#         parsed_documents = []
        
#         for url in urls:
#             try:
#                 doc_data = await self.parse_pdf_document(url)
#                 if doc_data:
#                     parsed_documents.append(doc_data)
#             except Exception as e:
#                 logger.warning(f"Failed to parse {url}: {e}")
#                 continue
        
#         return parsed_documents
    
#     async def parse_pdf_document(self, url: str) -> Optional[Dict[str, Any]]:
#         """Parse a single PDF document."""
        
#         try:
#             # Download PDF
#             response = self.session.get(url, timeout=30)
#             response.raise_for_status()
            
#             # Extract text from PDF
#             laparams = LAParams(
#                 line_margin=0.5,
#                 word_margin=0.1,
#                 char_margin=2.0,
#                 boxes_flow=0.5,
#                 detect_vertical=False
#             )
            
#             text_content = extract_text(
#                 response.content,
#                 laparams=laparams,
#                 maxpages=50
#             )
            
#             if not text_content.strip():
#                 logger.warning(f"No text extracted from {url}")
#                 return None
            
#             # Parse document metadata
#             metadata = await self._extract_pdf_metadata(text_content, url)
            
#             # Clean and structure text
#             cleaned_text = self._clean_pdf_text(text_content)
            
#             doc_data = {
#                 'content': cleaned_text,
#                 'source_url': url,
#                 'doc_type': 'pdf_report',
#                 'metadata': metadata,
#                 'extracted_at': datetime.utcnow(),
#                 'content_hash': hashlib.md5(cleaned_text.encode()).hexdigest()
#             }
            
#             return doc_data
            
#         except Exception as e:
#             logger.error(f"PDF parsing failed for {url}: {e}")
#             return None
    
#     async def _extract_pdf_metadata(self, text: str, url: str) -> Dict[str, Any]:
#         """Extract metadata from PDF text content."""
        
#         metadata = {
#             'source_url': url,
#             'doc_type': 'incois_report'
#         }
        
#         # Extract float IDs mentioned in document
#         float_pattern = r'\b\d{7}\b'
#         float_ids = list(set(re.findall(float_pattern, text)))
#         if float_ids:
#             metadata['mentioned_floats'] = float_ids
        
#         # Extract regions mentioned
#         regions = []
#         region_patterns = [
#             r'arabian sea', r'bay of bengal', r'indian ocean',
#             r'lakshadweep', r'andaman', r'equatorial'
#         ]
        
#         text_lower = text.lower()
#         for pattern in region_patterns:
#             if re.search(pattern, text_lower):
#                 regions.append(pattern.replace(r'\\b', '').replace('r\'', '').strip())
        
#         if regions:
#             metadata['regions'] = list(set(regions))
        
#         # Extract parameters mentioned
#         parameters = []
#         param_patterns = [
#             r'temperature', r'salinity', r'oxygen', r'ph\b', r'nitrate', r'chlorophyll'
#         ]
        
#         for pattern in param_patterns:
#             if re.search(pattern, text_lower):
#                 parameters.append(pattern.replace(r'\\b', '').replace('r\'', '').strip())
        
#         if parameters:
#             metadata['parameters'] = list(set(parameters))
        
#         # Extract dates
#         date_pattern = r'\b(20\d{2})\b'
#         years = list(set(re.findall(date_pattern, text)))
#         if years:
#             metadata['years_mentioned'] = [int(year) for year in years]
        
#         return metadata
    
#     def _clean_pdf_text(self, text: str) -> str:
#         """Clean and normalize PDF extracted text."""
        
#         # Remove excessive whitespace
#         text = re.sub(r'\s+', ' ', text)
        
#         # Remove page headers/footers patterns
#         text = re.sub(r'Page \d+', '', text)
#         text = re.sub(r'\d+\s*INCOIS', '', text)
        
#         # Fix common OCR errors
#         text = text.replace('°C', '°C')
#         text = text.replace('µmol/kg', 'μmol/kg')
        
#         # Remove extra newlines and spaces
#         lines = [line.strip() for line in text.split('\n') if line.strip()]
#         text = ' '.join(lines)
        
#         return text.strip()
    
#     async def parse_status_tables(self, page_url: str) -> List[Dict[str, Any]]:
#         """Parse HTML status tables from INCOIS portal."""
        
#         try:
#             response = self.session.get(page_url, timeout=30)
#             response.raise_for_status()
            
#             soup = BeautifulSoup(response.content, 'html.parser')
            
#             # Find all tables
#             tables = soup.find_all('table')
#             parsed_data = []
            
#             for table in tables:
#                 table_data = await self._parse_html_table(table, page_url)
#                 if table_data:
#                     parsed_data.extend(table_data)
            
#             return parsed_data
            
#         except Exception as e:
#             logger.error(f"Failed to parse status tables from {page_url}: {e}")
#             return []
    
#     async def _parse_html_table(self, table, source_url: str) -> List[Dict[str, Any]]:
#         """Parse individual HTML table."""
        
#         try:
#             # Extract headers
#             header_row = table.find('tr')
#             if not header_row:
#                 return []
            
#             headers = [th.get_text().strip() for th in header_row.find_all(['th', 'td'])]
#             if not headers:
#                 return []
            
#             # Extract data rows
#             rows = table.find_all('tr')[1:]  # Skip header row
#             table_data = []
            
#             for row in rows:
#                 cells = [td.get_text().strip() for td in row.find_all(['td', 'th'])]
                
#                 if len(cells) == len(headers):
#                     row_data = dict(zip(headers, cells))
                    
#                     # Add metadata
#                     row_data['source_url'] = source_url
#                     row_data['extracted_at'] = datetime.utcnow()
#                     row_data['content_type'] = 'html_table'
                    
#                     table_data.append(row_data)
            
#             return table_data
            
#         except Exception as e:
#             logger.warning(f"Failed to parse HTML table: {e}")
#             return []