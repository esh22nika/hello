# frontend/components/visualizations.py
"""
Visualization components for ARGO data display.
Handles charts, maps, and data presentation.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import folium
from streamlit_folium import folium_static
import pandas as pd
from typing import List, Dict, Any, Optional

class ARGOVisualizations:
    """ARGO data visualization components"""
    
    @staticmethod
    def temperature_depth_profile(profile_data: Dict[str, Any]) -> Optional[go.Figure]:
        """Create temperature vs depth profile"""
        if not profile_data or 'measurements' not in profile_data:
            return None
        
        measurements = profile_data['measurements']
        data = [(m.get('depth', 0), m.get('temperature')) 
                for m in measurements 
                if m.get('temperature') is not None]
        
        if not data:
            return None
        
        depths, temps = zip(*data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=temps,
            y=depths,
            mode='lines+markers',
            name=f"Float {profile_data.get('float_id', 'Unknown')}",
            line=dict(width=3, color='#FF6B6B'),
            marker=dict(size=6, color='#4ECDC4')
        ))
        
        fig.update_layout(
            title=f"Temperature Profile - Float {profile_data.get('float_id', 'Unknown')}",
            xaxis_title="Temperature (°C)",
            yaxis_title="Depth (m)",
            yaxis=dict(autorange='reversed'),
            height=500,
            template="plotly_white",
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def salinity_depth_profile(profile_data: Dict[str, Any]) -> Optional[go.Figure]:
        """Create salinity vs depth profile"""
        if not profile_data or 'measurements' not in profile_data:
            return None
        
        measurements = profile_data['measurements']
        data = [(m.get('depth', 0), m.get('salinity')) 
                for m in measurements 
                if m.get('salinity') is not None]
        
        if not data:
            return None
        
        depths, salinity = zip(*data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=salinity,
            y=depths,
            mode='lines+markers',
            name=f"Float {profile_data.get('float_id', 'Unknown')}",
            line=dict(width=3, color='#45B7D1'),
            marker=dict(size=6, color='#96CEB4')
        ))
        
        fig.update_layout(
            title=f"Salinity Profile - Float {profile_data.get('float_id', 'Unknown')}",
            xaxis_title="Salinity (PSU)",
            yaxis_title="Depth (m)",
            yaxis=dict(autorange='reversed'),
            height=500,
            template="plotly_white",
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def geographic_map(profiles: List[Dict[str, Any]], center_lat: float = 15.0, center_lon: float = 75.0) -> folium.Map:
        """Create geographic map with float locations"""
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=5,
            tiles='OpenStreetMap'
        )
        
        # Add regional boundaries
        regions = {
            'Arabian Sea': {'bounds': [[10, 50], [25, 75]], 'color': 'blue'},
            'Bay of Bengal': {'bounds': [[5, 75], [22, 100]], 'color': 'green'}
        }
        
        for region_name, region_info in regions.items():
            folium.Rectangle(
                bounds=region_info['bounds'],
                color=region_info['color'],
                fill=False,
                weight=2,
                popup=region_name
            ).add_to(m)
        
        # Add float markers
        for profile in profiles:
            coords = profile.get('coordinates', {})
            if coords and 'coordinates' in coords:
                lon, lat = coords['coordinates']
                float_id = profile.get('float_id', 'Unknown')
                region = profile.get('region', 'Unknown')
                
                # Color code by region
                color = 'blue' if 'Arabian' in region else 'green' if 'Bengal' in region else 'red'
                
                folium.Marker(
                    location=[lat, lon],
                    popup=f"""
                    <div style="min-width: 150px;">
                        <b>Float {float_id}</b><br>
                        Region: {region}<br>
                        Coordinates: {lat:.2f}, {lon:.2f}
                    </div>
                    """,
                    tooltip=f"Float {float_id}",
                    icon=folium.Icon(color=color, icon='tint', prefix='fa')
                ).add_to(m)
        
        return m
    
    @staticmethod
    def time_series_chart(data: List[Dict[str, Any]], parameter: str = 'temperature') -> Optional[go.Figure]:
        """Create time series chart for a parameter"""
        if not data:
            return None
        
        df = pd.DataFrame(data)
        if 'date' not in df.columns or parameter not in df.columns:
            return None
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df[parameter],
            mode='lines+markers',
            name=parameter.title(),
            line=dict(width=3)
        ))
        
        fig.update_layout(
            title=f"{parameter.title()} Time Series",
            xaxis_title="Date",
            yaxis_title=f"{parameter.title()}",
            height=400,
            template="plotly_white"
        )
        
        return fig
    
    @staticmethod
    def comparison_chart(data1: List[Dict], data2: List[Dict], 
                        labels: List[str], parameter: str = 'temperature') -> Optional[go.Figure]:
        """Create comparison chart between two datasets"""
        if not data1 or not data2:
            return None
        
        fig = go.Figure()
        
        # Add first dataset
        depths1 = [d.get('depth', 0) for d in data1 if d.get(parameter)]
        values1 = [d.get(parameter) for d in data1 if d.get(parameter)]
        
        if depths1 and values1:
            fig.add_trace(go.Scatter(
                x=values1,
                y=depths1,
                mode='lines+markers',
                name=labels[0],
                line=dict(width=3)
            ))
        
        # Add second dataset
        depths2 = [d.get('depth', 0) for d in data2 if d.get(parameter)]
        values2 = [d.get(parameter) for d in data2 if d.get(parameter)]
        
        if depths2 and values2:
            fig.add_trace(go.Scatter(
                x=values2,
                y=depths2,
                mode='lines+markers',
                name=labels[1],
                line=dict(width=3)
            ))
        
        fig.update_layout(
            title=f"{parameter.title()} Comparison: {' vs '.join(labels)}",
            xaxis_title=f"{parameter.title()}",
            yaxis_title="Depth (m)",
            yaxis=dict(autorange='reversed'),
            height=500,
            template="plotly_white"
        )
        
        return fig