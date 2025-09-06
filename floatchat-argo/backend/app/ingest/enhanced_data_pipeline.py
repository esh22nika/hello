# backend/app/ingest/enhanced_data_pipeline.py
"""
Enhanced Data Ingestion Pipeline for SIH 2025 - Official Dataset Integration
Handles both ARGO Global FTP and INCOIS Portal data sources
"""

import asyncio
import ftplib
import logging
import aiohttp
import aiofiles
import netCDF4
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import re
import json
from concurrent.futures import ThreadPoolExecutor
import motor.motor_asyncio

logger = logging.getLogger(__name__)

class EnhancedArgoDataPipeline:
    """Complete data ingestion pipeline for SIH 2025 competition"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.mongodb_client = motor.motor_asyncio.AsyncIOMotorClient(config["MONGODB_URL"])
        self.db = self.mongodb_client.floatchat
        
        # Data storage paths
        self.data_dir = Path("data")
        self.netcdf_dir = self.data_dir / "netcdf"
        self.index_dir = self.data_dir / "indexes"
        
        # Create directories
        self.netcdf_dir.mkdir(parents=True, exist_ok=True)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        # Indian Ocean geographical bounds
        self.indian_ocean_bounds = {
            "lat_min": -60, "lat_max": 30,
            "lon_min": 20, "lon_max": 120
        }
        
        # Processing statistics
        self.processing_stats = {
            "argo_profiles_processed": 0,
            "incois_pages_scraped": 0,
            "netcdf_files_downloaded": 0,
            "errors_encountered": 0,
            "start_time": None,
            "end_time": None
        }
    
    async def run_complete_ingestion(self, max_profiles: int = 3000) -> Dict[str, Any]:
        """Run complete data ingestion for both datasets"""
        self.processing_stats["start_time"] = datetime.utcnow()
        
        try:
            logger.info("Starting Enhanced Data Ingestion Pipeline for SIH 2025")
            
            # Phase 1: Download and process ARGO Global FTP data
            logger.info("Phase 1: Processing ARGO Global FTP Repository")
            argo_results = await self._process_argo_global_data(max_profiles)
            
            # Phase 2: Scrape and process INCOIS portal
            logger.info("Phase 2: Processing INCOIS Portal Data")
            incois_results = await self._process_incois_data()
            
            # Phase 3: Data validation and quality checks
            logger.info("Phase 3: Data Validation and Quality Control")
            validation_results = await self._validate_ingested_data()
            
            self.processing_stats["end_time"] = datetime.utcnow()
            processing_time = (self.processing_stats["end_time"] - self.processing_stats["start_time"]).total_seconds()
            
            final_results = {
                "argo_profiles": argo_results,
                "incois_documents": incois_results,
                "validation": validation_results,
                "processing_time_seconds": processing_time,
                "statistics": self.processing_stats
            }
            
            logger.info(f"Data Ingestion Complete: {final_results}")
            return final_results
            
        except Exception as e:
            logger.error(f"Data ingestion pipeline failed: {e}")
            raise
    
    async def _process_argo_global_data(self, max_profiles: int) -> Dict[str, Any]:
        """Process ARGO Global FTP data with Indian Ocean focus"""
        
        # Step 1: Download global profile index
        logger.info("Downloading ARGO global profile index...")
        index_df = await self._download_argo_index()
        
        # Step 2: Filter for Indian Ocean profiles
        indian_ocean_profiles = self._filter_indian_ocean_profiles(index_df)
        
        # Step 3: Select recent profiles for processing
        recent_profiles = self._select_recent_profiles(indian_ocean_profiles, max_profiles)
        
        # Step 4: Download and process NetCDF files
        logger.info(f"Processing {len(recent_profiles)} ARGO profiles...")
        processed_profiles = await self._download_and_process_profiles(recent_profiles)
        
        return {
            "total_global_profiles": len(index_df),
            "indian_ocean_profiles": len(indian_ocean_profiles),
            "profiles_processed": len(processed_profiles),
            "profiles_stored": processed_profiles
        }
    
    async def _download_argo_index(self) -> pd.DataFrame:
        """Download ar_index_global_prof.txt from ARGO FTP server"""
        
        def download_index_sync():
            """Synchronous FTP download"""
            try:
                # Connect to ARGO FTP server
                ftp = ftplib.FTP("ftp.ifremer.fr")
                ftp.login()  # Anonymous login
                ftp.cwd("/ifremer/argo")
                
                # Download index file
                index_file = self.index_dir / "ar_index_global_prof.txt"
                with open(index_file, "wb") as f:
                    ftp.retrbinary("RETR ar_index_global_prof.txt", f.write)
                
                ftp.quit()
                
                # Parse CSV file (skip comment lines starting with #)
                df = pd.read_csv(index_file, comment='#')
                
                # Convert date column
                if 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date'], format='%Y%m%d%H%M%S', errors='coerce')
                
                logger.info(f"Downloaded global index with {len(df)} profiles")
                return df
                
            except Exception as e:
                logger.error(f"Failed to download ARGO index: {e}")
                raise
        
        # Run in thread pool to avoid blocking event loop
        with ThreadPoolExecutor(max_workers=1) as executor:
            loop = asyncio.get_event_loop()
            index_df = await loop.run_in_executor(executor, download_index_sync)
        
        return index_df
    
    def _filter_indian_ocean_profiles(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter profiles for Indian Ocean region"""
        bounds = self.indian_ocean_bounds
        
        # Apply geographical filters
        indian_ocean_mask = (
            (df['latitude'] >= bounds["lat_min"]) & 
            (df['latitude'] <= bounds["lat_max"]) &
            (df['longitude'] >= bounds["lon_min"]) & 
            (df['longitude'] <= bounds["lon_max"])
        )
        
        filtered_df = df[indian_ocean_mask].copy()
        
        logger.info(f"Filtered {len(filtered_df)} Indian Ocean profiles from {len(df)} total")
        return filtered_df
    
    def _select_recent_profiles(self, df: pd.DataFrame, max_profiles: int) -> pd.DataFrame:
        """Select most recent profiles for processing"""
        
        # Sort by date (most recent first)
        if 'date' in df.columns:
            df_sorted = df.sort_values('date', ascending=False, na_last=True)
        else:
            # If no date column, take random sample
            df_sorted = df.sample(n=min(max_profiles, len(df)))
        
        # Select top profiles
        selected_profiles = df_sorted.head(max_profiles)
        
        logger.info(f"Selected {len(selected_profiles)} recent profiles for processing")
        return selected_profiles
    
    async def _download_and_process_profiles(self, profiles_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Download NetCDF files and process in parallel"""
        processed_profiles = []
        
        # Process in smaller batches to avoid overwhelming the FTP server
        batch_size = 20
        
        for i in range(0, len(profiles_df), batch_size):
            batch_df = profiles_df.iloc[i:i+batch_size]
            
            # Create tasks for parallel processing
            tasks = []
            for _, profile_row in batch_df.iterrows():
                task = self._download_and_parse_single_profile(profile_row)
                tasks.append(task)
            
            # Execute batch
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Collect successful results
            for result in batch_results:
                if isinstance(result, dict) and result.get('success'):
                    processed_profiles.append(result['data'])
                    self.processing_stats["argo_profiles_processed"] += 1
                elif isinstance(result, Exception):
                    self.processing_stats["errors_encountered"] += 1
                    logger.warning(f"Profile processing error: {result}")
            
            logger.info(f"Processed batch {i//batch_size + 1}, total profiles: {len(processed_profiles)}")
            
            # Small delay between batches to be respectful to FTP server
            await asyncio.sleep(1)
        
        return processed_profiles
    
    async def _download_and_parse_single_profile(self, profile_row: pd.Series) -> Dict[str, Any]:
        """Download and parse a single NetCDF profile"""
        
        def download_and_parse_sync():
            """Synchronous download and parsing"""
            try:
                file_path = profile_row.get('file', '')
                if not file_path:
                    return {"success": False, "error": "No file path"}
                
                # Connect to FTP and download
                ftp = ftplib.FTP("ftp.ifremer.fr")
                ftp.login()
                
                # Local file path
                local_filename = Path(file_path).name
                local_path = self.netcdf_dir / local_filename
                
                # Download file
                with open(local_path, "wb") as f:
                    ftp.retrbinary(f"RETR {file_path}", f.write)
                
                ftp.quit()
                self.processing_stats["netcdf_files_downloaded"] += 1
                
                # Parse NetCDF file
                profile_data = self._parse_netcdf_file(local_path, profile_row)
                
                # Clean up file after processing (optional - comment out to keep files)
                # local_path.unlink()
                
                return {"success": True, "data": profile_data}
                
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        # Run in thread pool
        with ThreadPoolExecutor(max_workers=1) as executor:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(executor, download_and_parse_sync)
        
        return result
    
    def _parse_netcdf_file(self, file_path: Path, index_row: pd.Series) -> Dict[str, Any]:
        """Parse NetCDF file and extract comprehensive data"""
        
        try:
            dataset = netCDF4.Dataset(file_path, 'r')
            
            # Extract basic metadata
            profile_data = {
                "profile_id": f"{int(dataset.variables['PLATFORM_NUMBER'][0]):07d}_{int(dataset.variables['CYCLE_NUMBER'][0]):03d}",
                "float_id": f"{int(dataset.variables['PLATFORM_NUMBER'][0]):07d}",
                "cycle_number": int(dataset.variables['CYCLE_NUMBER'][0]),
                "date": netCDF4.num2date(dataset.variables['JULD'][0], dataset.variables['JULD'].units),
                "coordinates": {
                    "type": "Point",
                    "coordinates": [
                        float(dataset.variables['LONGITUDE'][0]), 
                        float(dataset.variables['LATITUDE'][0])
                    ]
                },
                "measurements": [],
                "available_parameters": [],
                "metadata": {
                    "source_file": str(file_path),
                    "dac": index_row.get('dac', 'unknown'),
                    "ocean": index_row.get('ocean', 'unknown'),
                    "profiler_type": index_row.get('profiler_type', 'unknown'),
                    "institution": index_row.get('institution', 'unknown'),
                    "processing_date": datetime.utcnow()
                }
            }
            
            # Classify region
            lat, lon = profile_data["coordinates"]["coordinates"][1], profile_data["coordinates"]["coordinates"][0]
            profile_data["region"] = self._classify_indian_ocean_region(lat, lon)
            
            # Extract measurement data
            pres = dataset.variables.get('PRES')
            temp = dataset.variables.get('TEMP')
            psal = dataset.variables.get('PSAL')
            
            # Track available parameters
            if pres is not None:
                profile_data["available_parameters"].append("pressure")
            if temp is not None:
                profile_data["available_parameters"].append("temperature")
            if psal is not None:
                profile_data["available_parameters"].append("salinity")
            
            # Check for BGC parameters
            bgc_params = ['DOXY', 'CHLA', 'BBP', 'PH_IN_SITU_TOTAL', 'NITRATE']
            for param in bgc_params:
                if dataset.variables.get(param) is not None:
                    profile_data["available_parameters"].append(param.lower())
                    profile_data["metadata"]["float_type"] = "bgc"
            
            # Extract depth profile measurements
            if pres is not None:
                n_levels = len(pres[0])
                
                for i in range(n_levels):
                    if not np.ma.is_masked(pres[0][i]) and pres[0][i] > 0:
                        measurement = {
                            "depth": float(pres[0][i]),
                            "pressure": float(pres[0][i])
                        }
                        
                        # Add temperature
                        if temp is not None and not np.ma.is_masked(temp[0][i]):
                            measurement["temperature"] = float(temp[0][i])
                        
                        # Add salinity
                        if psal is not None and not np.ma.is_masked(psal[0][i]):
                            measurement["salinity"] = float(psal[0][i])
                        
                        # Add BGC parameters
                        for param in bgc_params:
                            var = dataset.variables.get(param)
                            if var is not None and not np.ma.is_masked(var[0][i]):
                                measurement[param.lower()] = float(var[0][i])
                        
                        profile_data["measurements"].append(measurement)
            
            # Calculate profile statistics
            if profile_data["measurements"]:
                measurements = profile_data["measurements"]
                
                # Temperature statistics
                temps = [m.get("temperature") for m in measurements if m.get("temperature") is not None]
                if temps:
                    profile_data["temperature_stats"] = {
                        "mean": float(np.mean(temps)),
                        "min": float(np.min(temps)),
                        "max": float(np.max(temps)),
                        "std": float(np.std(temps))
                    }
                
                # Salinity statistics
                sals = [m.get("salinity") for m in measurements if m.get("salinity") is not None]
                if sals:
                    profile_data["salinity_stats"] = {
                        "mean": float(np.mean(sals)),
                        "min": float(np.min(sals)),
                        "max": float(np.max(sals)),
                        "std": float(np.std(sals))
                    }
                
                # Profile characteristics
                depths = [m["depth"] for m in measurements]
                profile_data["profile_stats"] = {
                    "max_depth": float(np.max(depths)),
                    "min_depth": float(np.min(depths)),
                    "n_levels": len(measurements)
                }
            
            dataset.close()
            return profile_data
            
        except Exception as e:
            logger.error(f"Failed to parse NetCDF {file_path}: {e}")
            raise
    
    def _classify_indian_ocean_region(self, lat: float, lon: float) -> str:
        """Classify location into Indian Ocean sub-regions"""
        
        # Arabian Sea
        if 5 <= lat <= 25 and 50 <= lon <= 78:
            return "Arabian Sea"
        
        # Bay of Bengal  
        elif 5 <= lat <= 22 and 78 <= lon <= 100:
            return "Bay of Bengal"
        
        # Equatorial Indian Ocean
        elif -5 <= lat <= 5 and 50 <= lon <= 100:
            return "Equatorial Indian Ocean"
        
        # Southern Indian Ocean
        elif lat < -5 and 20 <= lon <= 120:
            return "Southern Indian Ocean"
        
        # Northern Indian Ocean (default)
        elif lat >= 0:
            return "Northern Indian Ocean"
        
        else:
            return "Indian Ocean"
    
    async def _process_incois_data(self) -> Dict[str, Any]:
        """Scrape and process INCOIS portal data"""
        
        incois_urls = [
            "https://incois.gov.in/OON/index.jsp",
            "https://incois.gov.in/OON/argo_data.jsp",
            "https://incois.gov.in/OON/float_status.jsp",
            "https://incois.gov.in/OON/deployment.jsp"
        ]
        
        processed_documents = []
        
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            for url in incois_urls:
                try:
                    logger.info(f"Scraping INCOIS page: {url}")
                    doc_data = await self._scrape_incois_page(session, url)
                    
                    if doc_data:
                        # Store in MongoDB
                        result = await self.db.incois_data.insert_one(doc_data)
                        doc_data['_id'] = result.inserted_id
                        
                        processed_documents.append(doc_data)
                        self.processing_stats["incois_pages_scraped"] += 1
                    
                except Exception as e:
                    logger.warning(f"Failed to process INCOIS URL {url}: {e}")
                    self.processing_stats["errors_encountered"] += 1
                    continue
        
        return {
            "pages_scraped": len(processed_documents),
            "documents_stored": len(processed_documents)
        }
    
    async def _scrape_incois_page(self, session: aiohttp.ClientSession, url: str) -> Optional[Dict[str, Any]]:
        """Scrape individual INCOIS page with enhanced parsing"""
        
        try:
            async with session.get(url) as response:
                if response.status != 200:
                    logger.warning(f"HTTP {response.status} for {url}")
                    return None
                
                html_content = await response.text()
                
                # Parse with BeautifulSoup for better extraction
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Extract text content
                text_content = soup.get_text()
                
                # Clean up whitespace
                lines = (line.strip() for line in text_content.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                
                # Filter for oceanographic content
                oceanographic_keywords = [
                    'argo', 'float', 'temperature', 'salinity', 'ocean', 'arabian sea', 
                    'bay of bengal', 'deployment', 'profile', 'incois', 'indian ocean'
                ]
                
                text_lower = text.lower()
                if not any(keyword in text_lower for keyword in oceanographic_keywords):
                    logger.info(f"No relevant content found in {url}")
                    return None
                
                # Extract tables if present
                tables = []
                for table in soup.find_all('table'):
                    table_data = []
                    for row in table.find_all('tr'):
                        row_data = [cell.get_text().strip() for cell in row.find_all(['td', 'th'])]
                        if row_data:
                            table_data.append(row_data)
                    if table_data:
                        tables.append(table_data)
                
                document_data = {
                    "url": url,
                    "title": soup.title.string if soup.title else "Unknown",
                    "content": text,
                    "tables": tables,
                    "scraped_at": datetime.utcnow(),
                    "metadata": {
                        "source": "incois_portal",
                        "organization": "INCOIS",
                        "country": "India",
                        "content_length": len(text),
                        "table_count": len(tables)
                    }
                }
                
                return document_data
                
        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            return None
    
    async def _validate_ingested_data(self) -> Dict[str, Any]:
        """Validate ingested data quality and completeness"""
        
        validation_results = {}
        
        try:
            # Validate ARGO profiles
            argo_count = await self.db.argo_profiles.count_documents({})
            validation_results["argo_profiles_count"] = argo_count
            
            # Check regional distribution
            regional_pipeline = [
                {"$group": {"_id": "$region", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}
            ]
            
            regional_counts = {}
            async for result in self.db.argo_profiles.aggregate(regional_pipeline):
                regional_counts[result["_id"]] = result["count"]
            validation_results["regional_distribution"] = regional_counts
            
            # Check parameter availability
            param_pipeline = [
                {"$unwind": "$available_parameters"},
                {"$group": {"_id": "$available_parameters", "count": {"$sum": 1}}}
            ]
            
            param_counts = {}
            async for result in self.db.argo_profiles.aggregate(param_pipeline):
                param_counts[result["_id"]] = result["count"]
            validation_results["parameter_availability"] = param_counts
            
            # Validate INCOIS documents
            incois_count = await self.db.incois_data.count_documents({})
            validation_results["incois_documents_count"] = incois_count
            
            # Check data quality indicators
            profiles_with_measurements = await self.db.argo_profiles.count_documents({
                "measurements": {"$exists": True, "$not": {"$size": 0}}
            })
            validation_results["profiles_with_measurements"] = profiles_with_measurements
            
            # Date range validation
            date_pipeline = [
                {"$group": {
                    "_id": None,
                    "earliest": {"$min": "$date"},
                    "latest": {"$max": "$date"},
                    "count": {"$sum": 1}
                }}
            ]
            
            async for result in self.db.argo_profiles.aggregate(date_pipeline):
                validation_results["date_range"] = {
                    "earliest": result["earliest"],
                    "latest": result["latest"],
                    "total_profiles": result["count"]
                }
            
            # Data quality score
            quality_score = 0
            if argo_count > 0:
                quality_score += 0.3
            if profiles_with_measurements / max(argo_count, 1) > 0.8:
                quality_score += 0.2
            if len(regional_counts) >= 3:
                quality_score += 0.2
            if len(param_counts) >= 2:
                quality_score += 0.15
            if incois_count > 0:
                quality_score += 0.15
            
            validation_results["quality_score"] = quality_score
            validation_results["validation_status"] = "PASS" if quality_score >= 0.7 else "NEEDS_IMPROVEMENT"
            
        except Exception as e:
            logger.error(f"Data validation failed: {e}")
            validation_results["error"] = str(e)
            validation_results["validation_status"] = "FAILED"
        
        return validation_results
    
    async def store_profile(self, profile_data: Dict[str, Any]) -> bool:
        """Store individual profile in MongoDB"""
        try:
            # Check for duplicates
            existing = await self.db.argo_profiles.find_one({
                "profile_id": profile_data["profile_id"]
            })
            
            if existing:
                logger.debug(f"Profile {profile_data['profile_id']} already exists, skipping")
                return False
            
            # Insert profile
            await self.db.argo_profiles.insert_one(profile_data)
            return True
            
        except Exception as e:
            logger.error(f"Failed to store profile {profile_data.get('profile_id')}: {e}")
            return False