
import logging
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from .netcdf_processor import NetCDFProcessor
from .data_cleaner import DataCleaner
from ..database.mongodb_client import MongoDBClient
from ..models.argo_models import ArgoProfile

logger = logging.getLogger(__name__)

class BatchProcessor:
    """Process multiple ARGO files in parallel"""
    
    def __init__(self, mongodb_client: MongoDBClient, max_workers: int = None):
        self.mongodb_client = mongodb_client
        self.netcdf_processor = NetCDFProcessor()
        self.data_cleaner = DataCleaner()
        self.max_workers = max_workers or min(mp.cpu_count(), 8)
        
    async def process_directory(self, directory: Path, file_pattern: str = "*.nc") -> Dict[str, Any]:
        """Process all NetCDF files in directory"""
        logger.info(f"Starting batch processing of {directory}")
        
        # Find all NetCDF files
        nc_files = list(directory.glob(file_pattern))
        logger.info(f"Found {len(nc_files)} NetCDF files to process")
        
        if not nc_files:
            return {"processed": 0, "failed": 0, "profiles": []}
        
        # Process files in batches
        batch_size = min(50, len(nc_files))
        results = {"processed": 0, "failed": 0, "profiles": []}
        
        for i in range(0, len(nc_files), batch_size):
            batch_files = nc_files[i:i + batch_size]
            batch_results = await self._process_batch(batch_files)
            
            results["processed"] += batch_results["processed"]
            results["failed"] += batch_results["failed"]
            results["profiles"].extend(batch_results["profiles"])
            
            # Store profiles in database
            if batch_results["profiles"]:
                await self._store_profiles(batch_results["profiles"])
            
            logger.info(f"Processed batch {i//batch_size + 1}: "
                       f"{batch_results['processed']} success, "
                       f"{batch_results['failed']} failed")
        
        logger.info(f"Batch processing complete: {results['processed']} processed, "
                   f"{results['failed']} failed")
        return results
    
    async def _process_batch(self, files: List[Path]) -> Dict[str, Any]:
        """Process a batch of files concurrently"""
        tasks = [self._process_single_file(file) for file in files]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        processed = 0
        failed = 0
        profiles = []
        
        for result in results:
            if isinstance(result, Exception):
                failed += 1
                logger.error(f"File processing exception: {result}")
            elif result is None:
                failed += 1
            else:
                processed += 1
                profiles.append(result)
        
        return {"processed": processed, "failed": failed, "profiles": profiles}
    
    async def _process_single_file(self, file_path: Path) -> Optional[ArgoProfile]:
        """Process single file"""
        try:
            # Process NetCDF file
            profile = await self.netcdf_processor.process_profile_file(file_path)
            if not profile:
                return None
            
            # Clean and validate
            cleaned_profile = await self.data_cleaner.clean_profile(profile)
            return cleaned_profile
            
        except Exception as e:
            logger.error(f"Single file processing failed for {file_path}: {e}")
            return None
    
    async def _store_profiles(self, profiles: List[ArgoProfile]):
        """Store processed profiles in database"""
        try:
            await self.mongodb_client.insert_profiles(profiles)
            logger.info(f"Stored {len(profiles)} profiles in database")
        except Exception as e:
            logger.error(f"Database storage failed: {e}")

# =====================================================================================
# FILE: backend/app/components/plotly_charts.py
# PURPOSE: Scientific visualization charts
# =====================================================================================

import logging
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from ..models.argo_models import ArgoProfile

logger = logging.getLogger(__name__)

class PlotlyCharts:
    """Generate scientific visualizations using Plotly"""
    
    def __init__(self, figure_width_cm: float = 8.0, figure_height_cm: float = 7.0, dpi: int = 150):
        self.width_px = int(figure_width_cm * dpi / 2.54)
        self.height_px = int(figure_height_cm * dpi / 2.54)
        
    def create_temperature_depth_profile(self, profiles: List[ArgoProfile], title: str = None) -> go.Figure:
        """Create temperature-depth profile chart"""
        logger.info(f"Creating temperature-depth chart for {len(profiles)} profiles")
        
        fig = go.Figure()
        colors = px.colors.qualitative.Set3
        
        for i, profile in enumerate(profiles[:10]):  # Limit to 10 profiles
            if not profile.measurements:
                continue
                
            depths = [m.depth for m in profile.measurements if m.temperature is not None]
            temps = [m.temperature for m in profile.measurements if m.temperature is not None]
            
            if not depths or not temps:
                continue
                
            fig.add_trace(go.Scatter(
                x=temps,
                y=depths,
                mode='lines+markers',
                name=f"Float {profile.float_id}",
                line=dict(color=colors[i % len(colors)], width=2),
                marker=dict(size=3),
                hovertemplate='<b>Float %{fullData.name}</b><br>' +
                             'Temperature: %{x:.2f}°C<br>' +
                             'Depth: %{y:.0f}m<br>' +
                             '<extra></extra>'
            ))
        
        fig.update_layout(
            title=title or "Temperature-Depth Profiles",
            xaxis_title="Temperature (°C)",
            yaxis_title="Depth (m)",
            yaxis=dict(autorange='reversed'),
            width=self.width_px,
            height=self.height_px,
            showlegend=True
        )
        
        return fig
    
    def create_ts_diagram(self, profiles: List[ArgoProfile]) -> go.Figure:
        """Create Temperature-Salinity diagram"""
        logger.info(f"Creating T-S diagram for {len(profiles)} profiles")
        
        fig = go.Figure()
        
        for i, profile in enumerate(profiles[:5]):
            if not profile.measurements:
                continue
                
            temps = []
            sals = []
            depths = []
            
            for m in profile.measurements:
                if m.temperature is not None and m.salinity is not None:
                    temps.append(m.temperature)
                    sals.append(m.salinity)
                    depths.append(m.depth)
            
            if not temps or not sals:
                continue
                
            fig.add_trace(go.Scatter(
                x=sals,
                y=temps,
                mode='markers+lines',
                name=f"Float {profile.float_id}",
                marker=dict(
                    size=4,
                    color=depths,
                    colorscale='Viridis',
                    showscale=True if i == 0 else False,
                    colorbar