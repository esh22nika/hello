# =====================================================================================
# FILE: backend/app/utils/data_export.py
# PURPOSE: Multiple format data export system
# =====================================================================================

import logging
import asyncio
import json
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional
import netCDF4 as nc
import numpy as np
from datetime import datetime
import io

logger = logging.getLogger(__name__)

class DataExporter:
    """Export ARGO data in multiple formats."""
    
    def __init__(self):
        self.export_dir = Path("data/exports")
        self.export_dir.mkdir(parents=True, exist_ok=True)
    
    async def export_profiles(self, profiles: List[Dict[str, Any]], 
                            format_type: str, 
                            filename: Optional[str] = None) -> Dict[str, Any]:
        """Export profiles in specified format."""
        
        if not profiles:
            return {'error': 'No profiles to export'}
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"argo_export_{timestamp}"
        
        try:
            if format_type.lower() == 'netcdf':
                return await self._export_netcdf(profiles, filename)
            elif format_type.lower() == 'ascii':
                return await self._export_ascii(profiles, filename)
            elif format_type.lower() == 'json':
                return await self._export_json(profiles, filename)
            elif format_type.lower() == 'csv':
                return await self._export_csv(profiles, filename)
            else:
                return {'error': f'Unsupported format: {format_type}'}
                
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return {'error': str(e)}
    
    async def _export_netcdf(self, profiles: List[Dict[str, Any]], filename: str) -> Dict[str, Any]:
        """Export profiles to NetCDF format."""
        filepath = self.export_dir / f"{filename}.nc"
        
        try:
            with nc.Dataset(filepath, 'w', format='NETCDF4') as ncfile:
                # Create dimensions
                ncfile.createDimension('profile', len(profiles))
                max_levels = max(len(p.get('measurements', [])) for p in profiles)
                ncfile.createDimension('level', max_levels)
                
                # Create variables
                float_ids = ncfile.createVariable('float_id', 'S10', ('profile',))
                latitudes = ncfile.createVariable('latitude', 'f4', ('profile',))
                longitudes = ncfile.createVariable('longitude', 'f4', ('profile',))
                depths = ncfile.createVariable('depth', 'f4', ('profile', 'level'))
                temperatures = ncfile.createVariable('temperature', 'f4', ('profile', 'level'))
                salinities = ncfile.createVariable('salinity', 'f4', ('profile', 'level'))
                
                # Fill variables
                for i, profile in enumerate(profiles):
                    float_ids[i] = profile.get('float_id', 'unknown')
                    coords = profile.get('coordinates', {}).get('coordinates', [0, 0])
                    longitudes[i] = coords[0]
                    latitudes[i] = coords[1]
                    
                    measurements = profile.get('measurements', [])
                    for j, measurement in enumerate(measurements):
                        if j < max_levels:
                            depths[i, j] = measurement.get('depth', np.nan)
                            temperatures[i, j] = measurement.get('temperature', np.nan)
                            salinities[i, j] = measurement.get('salinity', np.nan)
                
                # Add global attributes
                ncfile.title = "ARGO Float Profiles Export"
                ncfile.institution = "FloatChat ARGO System"
                ncfile.created = datetime.now().isoformat()
            
            return {
                'success': True,
                'format': 'netcdf',
                'filepath': str(filepath),
                'filesize': filepath.stat().st_size,
                'profile_count': len(profiles)
            }
            
        except Exception as e:
            logger.error(f"NetCDF export failed: {e}")
            return {'error': str(e)}
    
    async def _export_ascii(self, profiles: List[Dict[str, Any]], filename: str) -> Dict[str, Any]:
        """Export profiles to ASCII format."""
        filepath = self.export_dir / f"{filename}.txt"
        
        try:
            with open(filepath, 'w') as f:
                f.write("# ARGO Float Profiles - ASCII Export\n")
                f.write(f"# Export Date: {datetime.now().isoformat()}\n")
                f.write(f"# Total Profiles: {len(profiles)}\n")
                f.write("#\n")
                f.write("# Format: FLOAT_ID, LATITUDE, LONGITUDE, DEPTH(m), TEMPERATURE(°C), SALINITY(PSU)\n")
                f.write("#\n")
                
                for profile in profiles:
                    float_id = profile.get('float_id', 'unknown')
                    coords = profile.get('coordinates', {}).get('coordinates', [0, 0])
                    lon, lat = coords
                    
                    measurements = profile.get('measurements', [])
                    for measurement in measurements:
                        depth = measurement.get('depth', 0)
                        temp = measurement.get('temperature', 'NaN')
                        sal = measurement.get('salinity', 'NaN')
                        
                        f.write(f"{float_id}, {lat:.4f}, {lon:.4f}, {depth:.1f}, {temp}, {sal}\n")
            
            return {
                'success': True,
                'format': 'ascii',
                'filepath': str(filepath),
                'filesize': filepath.stat().st_size,
                'profile_count': len(profiles)
            }
            
        except Exception as e:
            logger.error(f"ASCII export failed: {e}")
            return {'error': str(e)}
    
    async def _export_json(self, profiles: List[Dict[str, Any]], filename: str) -> Dict[str, Any]:
        """Export profiles to JSON format."""
        filepath = self.export_dir / f"{filename}.json"
        
        try:
            export_data = {
                'metadata': {
                    'export_date': datetime.now().isoformat(),
                    'profile_count': len(profiles),
                    'format': 'json'
                },
                'profiles': profiles
            }
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            return {
                'success': True,
                'format': 'json',
                'filepath': str(filepath),
                'filesize': filepath.stat().st_size,
                'profile_count': len(profiles)
            }
            
        except Exception as e:
            logger.error(f"JSON export failed: {e}")
            return {'error': str(e)}
    
    async def _export_csv(self, profiles: List[Dict[str, Any]], filename: str) -> Dict[str, Any]:
        """Export profiles to CSV format."""
        filepath = self.export_dir / f"{filename}.csv"
        
        try:
            with open(filepath, 'w', newline='') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow([
                    'float_id', 'cycle_number', 'date', 'latitude', 'longitude', 
                    'region', 'depth', 'temperature', 'salinity', 'oxygen', 'ph'
                ])
                
                # Write data
                for profile in profiles:
                    float_id = profile.get('float_id', 'unknown')
                    cycle_number = profile.get('cycle_number', 0)
                    date = profile.get('date', '')
                    coords = profile.get('coordinates', {}).get('coordinates', [0, 0])
                    lon, lat = coords
                    region = profile.get('region', 'unknown')
                    
                    measurements = profile.get('measurements', [])
                    for measurement in measurements:
                        writer.writerow([
                            float_id,
                            cycle_number,
                            date,
                            f"{lat:.4f}",
                            f"{lon:.4f}",
                            region,
                            measurement.get('depth', ''),
                            measurement.get('temperature', ''),
                            measurement.get('salinity', ''),
                            measurement.get('oxygen', ''),
                            measurement.get('ph', '')
                        ])
            
            return {
                'success': True,
                'format': 'csv',
                'filepath': str(filepath),
                'filesize': filepath.stat().st_size,
                'profile_count': len(profiles)
            }
            
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            return {'error': str(e)}