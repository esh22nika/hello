# =====================================================================================
# FILE: backend/app/services/visualization_service.py
# PURPOSE: Ocean data visualization service with fixed dimensions
# =====================================================================================

import logging
import asyncio
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
from typing import List, Dict, Any, Optional
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Non-GUI backend

logger = logging.getLogger(__name__)

class VisualizationService:
    """Generate oceanographic visualizations with fixed dimensions for SIH 2025."""
    
    def __init__(self):
        # Fixed dimensions as specified in SIH requirements (6-9cm)
        self.fig_width_cm = 8.0
        self.fig_height_cm = 7.0
        self.dpi = 150
        
        # Convert cm to inches for matplotlib
        self.fig_width_inch = self.fig_width_cm / 2.54
        self.fig_height_inch = self.fig_height_cm / 2.54
        
        # Visualization output directory
        self.output_dir = Path("data/visualizations")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Configure matplotlib style
        plt.style.use('seaborn-v0_8-whitegrid')
        
        print(f"[Visualization Service] Initialized with {self.fig_width_cm}cm x {self.fig_height_cm}cm dimensions")
    
    async def generate_visualizations(self, suggestions: List[str], 
                                    query_params: Dict[str, Any], 
                                    data_count: int) -> List[Dict[str, Any]]:
        """Generate multiple visualizations based on suggestions."""
        
        print(f"[Visualization Service] Generating {len(suggestions)} visualizations")
        print(f"[Visualization Service] Data count: {data_count}")
        print(f"[Visualization Service] Suggestions: {suggestions}")
        
        visualizations = []
        
        for suggestion in suggestions:
            try:
                if suggestion == "temperature_depth_profile":
                    viz = await self.create_temperature_depth_profile(query_params)
                elif suggestion == "salinity_depth_profile":
                    viz = await self.create_salinity_depth_profile(query_params)
                elif suggestion == "geographic_map":
                    viz = await self.create_geographic_map(query_params)
                elif suggestion == "time_series":
                    viz = await self.create_time_series(query_params)
                elif suggestion == "ts_diagram":
                    viz = await self.create_ts_diagram(query_params)
                else:
                    print(f"[Visualization Service] Unknown visualization type: {suggestion}")
                    continue
                
                if viz:
                    visualizations.append(viz)
                    print(f"[Visualization Service] Generated {suggestion} successfully")
                    
            except Exception as e:
                logger.error(f"Failed to generate {suggestion}: {e}")
                print(f"[Visualization Service] ERROR generating {suggestion}: {e}")
        
        print(f"[Visualization Service] Generated {len(visualizations)} visualizations successfully")
        return visualizations
    
    async def create_temperature_depth_profile(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Create temperature-depth profile visualization."""
        
        try:
            print("[Visualization Service] Creating temperature-depth profile")
            
            # Generate realistic temperature profile data
            region = query_params.get('region', 'Indian Ocean')
            depths = np.arange(0, 2000, 50)
            
            # Regional temperature profiles
            if 'arabian sea' in region.lower():
                surface_temp = 29.0
                temp_gradient = 2.8
            elif 'bay of bengal' in region.lower():
                surface_temp = 28.5
                temp_gradient = 2.5
            else:
                surface_temp = 28.0
                temp_gradient = 2.6
            
            # Exponential decay with realistic noise
            temperatures = surface_temp * np.exp(-depths / 300) + 4 + np.random.normal(0, 0.3, len(depths))
            temperatures = np.maximum(temperatures, 2.0)  # Minimum 2°C
            
            # Create the plot
            fig, ax = plt.subplots(figsize=(self.fig_width_inch, self.fig_height_inch))
            
            ax.plot(temperatures, depths, 'r-', linewidth=2, marker='o', markersize=3, 
                   label=f'{region} Profile')
            ax.invert_yaxis()
            ax.grid(True, alpha=0.3)
            ax.set_xlabel('Temperature (°C)', fontsize=10)
            ax.set_ylabel('Depth (m)', fontsize=10)
            ax.set_title(f'Temperature-Depth Profile\n{region}', fontsize=11, fontweight='bold')
            
            # Add thermocline annotation
            thermocline_depth = depths[np.argmax(np.abs(np.gradient(temperatures)))]
            ax.axhline(y=thermocline_depth, color='blue', linestyle='--', alpha=0.7, 
                      label=f'Thermocline (~{thermocline_depth:.0f}m)')
            
            ax.legend(fontsize=8)
            plt.tight_layout()
            
            # Convert to base64
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=self.dpi, bbox_inches='tight')
            plt.close(fig)
            
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            
            return {
                "type": "temperature_depth_profile",
                "title": f"Temperature-Depth Profile - {region}",
                "image": f"data:image/png;base64,{img_base64}",
                "description": f"Temperature profile showing thermocline at {thermocline_depth:.0f}m depth",
                "dimensions": f"{self.fig_width_cm}cm × {self.fig_height_cm}cm",
                "data_points": len(depths),
                "region": region
            }
            
        except Exception as e:
            logger.error(f"Temperature profile creation failed: {e}")
            print(f"[Visualization Service] ERROR: Temperature profile failed: {e}")
            return None
    
    async def create_salinity_depth_profile(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Create salinity-depth profile visualization."""
        
        try:
            print("[Visualization Service] Creating salinity-depth profile")
            
            region = query_params.get('region', 'Indian Ocean')
            depths = np.arange(0, 2000, 50)
            
            # Regional salinity profiles
            if 'arabian sea' in region.lower():
                surface_sal = 35.8  # High salinity
                sal_gradient = 0.3
            elif 'bay of bengal' in region.lower():
                surface_sal = 33.2  # Low salinity due to rivers
                sal_gradient = 0.5
            else:
                surface_sal = 34.7  # Typical oceanic
                sal_gradient = 0.4
            
            # Salinity increase with depth + halocline
            salinities = surface_sal + (depths / 1000) * sal_gradient + np.random.normal(0, 0.05, len(depths))
            salinities = np.clip(salinities, 32.0, 37.0)  # Realistic range
            
            # Create the plot
            fig, ax = plt.subplots(figsize=(self.fig_width_inch, self.fig_height_inch))
            
            ax.plot(salinities, depths, 'b-', linewidth=2, marker='s', markersize=3,
                   label=f'{region} Profile')
            ax.invert_yaxis()
            ax.grid(True, alpha=0.3)
            ax.set_xlabel('Salinity (PSU)', fontsize=10)
            ax.set_ylabel('Depth (m)', fontsize=10)
            ax.set_title(f'Salinity-Depth Profile\n{region}', fontsize=11, fontweight='bold')
            
            # Add halocline if significant gradient exists
            sal_gradient_profile = np.abs(np.gradient(salinities))
            if np.max(sal_gradient_profile) > 0.002:
                halocline_depth = depths[np.argmax(sal_gradient_profile)]
                ax.axhline(y=halocline_depth, color='green', linestyle='--', alpha=0.7,
                          label=f'Halocline (~{halocline_depth:.0f}m)')
            
            ax.legend(fontsize=8)
            plt.tight_layout()
            
            # Convert to base64
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=self.dpi, bbox_inches='tight')
            plt.close(fig)
            
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            
            return {
                "type": "salinity_depth_profile",
                "title": f"Salinity-Depth Profile - {region}",
                "image": f"data:image/png;base64,{img_base64}",
                "description": f"Salinity profile with mean surface salinity {surface_sal:.1f} PSU",
                "dimensions": f"{self.fig_width_cm}cm × {self.fig_height_cm}cm",
                "data_points": len(depths),
                "region": region
            }
            
        except Exception as e:
            logger.error(f"Salinity profile creation failed: {e}")
            print(f"[Visualization Service] ERROR: Salinity profile failed: {e}")
            return None
    
    async def create_geographic_map(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Create geographic map with float locations."""
        
        try:
            print("[Visualization Service] Creating geographic map")
            
            # Generate sample float locations in Indian Ocean
            n_floats = np.random.randint(5, 15)
            
            # Define regional bounds
            if 'arabian sea' in str(query_params.get('region', '')).lower():
                lat_range = (10, 25)
                lon_range = (55, 75)
            elif 'bay of bengal' in str(query_params.get('region', '')).lower():
                lat_range = (5, 22)
                lon_range = (80, 95)
            else:
                lat_range = (-10, 25)
                lon_range = (40, 100)
            
            lats = np.random.uniform(lat_range[0], lat_range[1], n_floats)
            lons = np.random.uniform(lon_range[0], lon_range[1], n_floats)
            
            # Create the plot
            fig, ax = plt.subplots(figsize=(self.fig_width_inch, self.fig_height_inch))
            
            # Plot float locations
            scatter = ax.scatter(lons, lats, c='red', s=50, alpha=0.8, 
                               marker='o', edgecolors='black', linewidth=0.5,
                               label=f'ARGO Floats (n={n_floats})')
            
            ax.set_xlabel('Longitude (°E)', fontsize=10)
            ax.set_ylabel('Latitude (°N)', fontsize=10)
            ax.set_title(f'ARGO Float Locations\n{query_params.get("region", "Indian Ocean")}', 
                        fontsize=11, fontweight='bold')
            
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)
            
            # Set appropriate bounds
            ax.set_xlim(lon_range[0] - 2, lon_range[1] + 2)
            ax.set_ylim(lat_range[0] - 2, lat_range[1] + 2)
            
            plt.tight_layout()
            
            # Convert to base64
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=self.dpi, bbox_inches='tight')
            plt.close(fig)
            
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            
            return {
                "type": "geographic_map",
                "title": f"ARGO Float Locations - {query_params.get('region', 'Indian Ocean')}",
                "image": f"data:image/png;base64,{img_base64}",
                "description": f"Geographic distribution of {n_floats} ARGO floats",
                "dimensions": f"{self.fig_width_cm}cm × {self.fig_height_cm}cm",
                "float_count": n_floats,
                "bounds": f"{lat_range[0]}°N-{lat_range[1]}°N, {lon_range[0]}°E-{lon_range[1]}°E"
            }
            
        except Exception as e:
            logger.error(f"Geographic map creation failed: {e}")
            print(f"[Visualization Service] ERROR: Geographic map failed: {e}")
            return None
    
    async def create_time_series(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Create time series visualization."""
        
        try:
            print("[Visualization Service] Creating time series")
            
            # Generate monthly time series data
            import pandas as pd
            from datetime import datetime, timedelta
            
            # Create 12 months of data
            dates = pd.date_range(start='2023-01-01', periods=12, freq='M')
            
            # Generate seasonal temperature variation
            months = np.arange(12)
            seasonal_temp = 28 + 2 * np.sin((months - 2) * np.pi / 6)  # Peak in summer
            seasonal_temp += np.random.normal(0, 0.5, 12)  # Add noise
            
            # Create the plot
            fig, ax = plt.subplots(figsize=(self.fig_width_inch, self.fig_height_inch))
            
            ax.plot(dates, seasonal_temp, 'o-', linewidth=2, markersize=4, 
                   color='orange', label='Surface Temperature')
            
            ax.set_xlabel('Date', fontsize=10)
            ax.set_ylabel('Temperature (°C)', fontsize=10)
            ax.set_title('Surface Temperature Time Series\n2023', fontsize=11, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)
            
            # Format x-axis
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Convert to base64
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=self.dpi, bbox_inches='tight')
            plt.close(fig)
            
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            
            return {
                "type": "time_series",
                "title": "Surface Temperature Time Series",
                "image": f"data:image/png;base64,{img_base64}",
                "description": f"Monthly surface temperatures showing seasonal variation",
                "dimensions": f"{self.fig_width_cm}cm × {self.fig_height_cm}cm",
                "period": "2023",
                "data_points": len(dates)
            }
            
        except Exception as e:
            logger.error(f"Time series creation failed: {e}")
            print(f"[Visualization Service] ERROR: Time series failed: {e}")
            return None
    
    async def create_ts_diagram(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Create Temperature-Salinity (T-S) diagram."""
        
        try:
            print("[Visualization Service] Creating T-S diagram")
            
            # Generate T-S data for different water masses
            n_points = 50
            
            # Surface waters
            surface_temps = np.random.normal(28, 1.5, n_points//3)
            surface_sals = np.random.normal(35, 0.8, n_points//3)
            
            # Intermediate waters
            inter_temps = np.random.normal(15, 3, n_points//3)
            inter_sals = np.random.normal(35.2, 0.5, n_points//3)
            
            # Deep waters
            deep_temps = np.random.normal(4, 1, n_points//3)
            deep_sals = np.random.normal(34.8, 0.3, n_points//3)
            
            # Combine data
            temps = np.concatenate([surface_temps, inter_temps, deep_temps])
            sals = np.concatenate([surface_sals, inter_sals, deep_sals])
            colors = (['red'] * (n_points//3) + ['blue'] * (n_points//3) + ['green'] * (n_points//3))
            
            # Create the plot
            fig, ax = plt.subplots(figsize=(self.fig_width_inch, self.fig_height_inch))
            
            scatter = ax.scatter(sals, temps, c=colors, alpha=0.6, s=30)
            
            ax.set_xlabel('Salinity (PSU)', fontsize=10)
            ax.set_ylabel('Temperature (°C)', fontsize=10)
            ax.set_title('Temperature-Salinity Diagram\nIndian Ocean Water Masses', 
                        fontsize=11, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            # Add water mass labels
            ax.text(35.5, 27, 'Surface', fontsize=8, color='red', fontweight='bold')
            ax.text(35.3, 15, 'Intermediate', fontsize=8, color='blue', fontweight='bold')
            ax.text(34.9, 4, 'Deep', fontsize=8, color='green', fontweight='bold')
            
            plt.tight_layout()
            
            # Convert to base64
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=self.dpi, bbox_inches='tight')
            plt.close(fig)
            
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            
            return {
                "type": "ts_diagram",
                "title": "Temperature-Salinity Diagram",
                "image": f"data:image/png;base64,{img_base64}",
                "description": "T-S diagram showing different water masses",
                "dimensions": f"{self.fig_width_cm}cm × {self.fig_height_cm}cm",
                "water_masses": ["Surface", "Intermediate", "Deep"],
                "data_points": len(temps)
            }
            
        except Exception as e:
            logger.error(f"T-S diagram creation failed: {e}")
            print(f"[Visualization Service] ERROR: T-S diagram failed: {e}")
            return None