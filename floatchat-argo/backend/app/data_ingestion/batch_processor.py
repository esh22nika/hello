
# # =====================================================================================
# # FILE: backend/app/data_ingestion/batch_processor.py
# # PURPOSE: Large-scale data processing
# # =====================================================================================

# import logging
# import asyncio
# from pathlib import Path
# from typing import List, Dict, Any, Optional
# from concurrent.futures import ProcessPoolExecutor
# import multiprocessing as mp
# from .netcdf_processor import NetCDFProcessor
# from .data_cleaner import DataCleaner
# from ..database.mongodb_client import MongoDBClient
# from ..models.argo_models import ArgoProfile

# logger = logging.getLogger(__name__)

# class BatchProcessor:
#     """Process multiple ARGO files in parallel"""
    
#     def __init__(self, mongodb_client: MongoDBClient, max_workers: int = None):
#         self.mongodb_client = mongodb_client
#         self.netcdf_processor = NetCDFProcessor()
#         self.data_cleaner = DataCleaner()
#         self.max_workers = max_workers or min(mp.cpu_count(), 8)
        
#     async def process_directory(self, directory: Path, file_pattern: str = "*.nc") -> Dict[str, Any]:
#         """Process all NetCDF files in directory"""
#         logger.info(f"Starting batch processing of {directory}")
        
#         # Find all NetCDF files
#         nc_files = list(directory.glob(file_pattern))
#         logger.info(f"Found {len(nc_files)} NetCDF files to process")
        
#         if not nc_files:
#             return {"processed": 0, "failed": 0, "profiles": []}
        
#         # Process files in batches
#         batch_size = min(50, len(nc_files))
#         results = {"processed": 0, "failed": 0, "profiles": []}
        
#         for i in range(0, len(nc_files), batch_size):
#             batch_files = nc_files[i:i + batch_size]
#             batch_results = await self._process_batch(batch_files)
            
#             results["processed"] += batch_results["processed"]
#             results["failed"] += batch_results["failed"]
#             results["profiles"].extend(batch_results["profiles"])
            
#             # Store profiles in database
#             if batch_results["profiles"]:
#                 await self._store_profiles(batch_results["profiles"])
            
#             logger.info(f"Processed batch {i//batch_size + 1}: "
#                        f"{batch_results['processed']} success, "
#                        f"{batch_results['failed']} failed")
        
#         logger.info(f"Batch processing complete: {results['processed']} processed, "
#                    f"{results['failed']} failed")
#         return results
    
#     async def _process_batch(self, files: List[Path]) -> Dict[str, Any]:
#         """Process a batch of files concurrently"""
#         tasks = [self._process_single_file(file) for file in files]
#         results = await asyncio.gather(*tasks, return_exceptions=True)
        
#         processed = 0
#         failed = 0
#         profiles = []
        
#         for result in results:
#             if isinstance(result, Exception):
#                 failed += 1
#                 logger.error(f"File processing exception: {result}")
#             elif result is None:
#                 failed += 1
#             else:
#                 processed += 1
#                 profiles.append(result)
        
#         return {"processed": processed, "failed": failed, "profiles": profiles}
    
#     async def _process_single_file(self, file_path: Path) -> Optional[ArgoProfile]:
#         """Process single file"""
#         try:
#             # Process NetCDF file
#             profile = await self.netcdf_processor.process_profile_file(file_path)
#             if not profile:
#                 return None
            
#             # Clean and validate
#             cleaned_profile = await self.data_cleaner.clean_profile(profile)
#             return cleaned_profile
            
#         except Exception as e:
#             logger.error(f"Single file processing failed for {file_path}: {e}")
#             return None
    
#     async def _store_profiles(self, profiles: List[ArgoProfile]):
#         """Store processed profiles in database"""
#         try:
#             await self.mongodb_client.insert_profiles(profiles)
#             logger.info(f"Stored {len(profiles)} profiles in database")
#         except Exception as e:
#             logger.error(f"Database storage failed: {e}")
