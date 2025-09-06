# # frontend/utils/plotting.py
# """
# Plotting utilities and chart configurations for ARGO data visualization.
# """

# import plotly.graph_objects as go
# import plotly.express as px
# import pandas as pd
# import numpy as np
# from typing import List, Dict, Any, Optional, Tuple

# # Color schemes for different chart types
# COLORS = {
#     'primary': '#667eea',
#     'secondary': '#764ba2',
#     'accent': '#f093fb',
#     'temperature': '#FF6B6B',
#     'salinity': '#4ECDC4',
#     'oxygen': '#45B7D1',
#     'depth': '#96CEB4',
#     'quality_good': '#2ECC71',
#     'quality_bad': '#E74C3C',
#     'quality_suspect': '#F39C12'
# }

# class PlotlyThemes:
#     """Custom Plotly themes for ARGO visualizations"""
    
#     @staticmethod
#     def get_base_layout():
#         """Get base layout configuration"""
#         return {
#             "template": "plotly_white",
#             "font": {"family": "Arial, sans-serif", "size": 12},
#             "title": {"font": {"size": 16, "color": "#2C3E50"}},
#             "margin": {"l": 60, "r": 60, "t": 60, "b": 60},
#             "hovermode": "closest"
#         }
    
#     @staticmethod
#     def get_depth_profile_layout(title: str, xaxis_title: str):
#         """Get layout for depth profile charts"""
#         layout = PlotlyThemes.get_base_layout()
#         layout.update({
#             "title": title,
#             "xaxis": {"title": xaxis_title, "showgrid": True},
#             "yaxis": {
#                 "title": "Depth (m)",
#                 "autorange": "reversed",
#                 "showgrid": True
#             },
#             "height": 500
#         })
#         return layout

# class ARGOPlotter:
#     """Specialized plotting functions for ARGO data"""
    
#     @staticmethod
#     def create_temperature_depth_profile(measurements: List[Dict], 
#                                        float_id: str = "Unknown") -> go.Figure:
#         """Create temperature vs depth profile with quality control indicators"""
        
#         # Extract data
#         depths = []
#         temperatures = []
#         qc_flags = []
        
#         for measurement in measurements:
#             if measurement.get('temperature') is not None:
#                 depths.append(measurement.get('depth', 0))
#                 temperatures.append(measurement['temperature'])
#                 qc_flags.append(measurement.get('qc_flags', {}).get('temperature', 1))
        
#         if not depths:
#             return go.Figure().add_annotation(
#                 text="No temperature data available",
#                 xref="paper", yref="paper",
#                 x=0.5, y=0.5, showarrow=False
#             )
        
#         fig = go.Figure()
        
#         # Add main temperature profile
#         fig.add_trace(go.Scatter(
#             x=temperatures,
#             y=depths,
#             mode='lines+markers',
#             name=f'Float {float_id}',
#             line=dict(width=3, color=COLORS['temperature']),
#             marker=dict(
#                 size=6,
#                 color=[COLORS['quality_good'] if qc == 1 
#                       else COLORS['quality_suspect'] if qc == 3 
#                       else COLORS['quality_bad'] 
#                       for qc in qc_flags],
#                 line=dict(width=1, color='white')
#             ),
#             hovertemplate='<b>Depth:</b> %{y:.1f} m<br>' +
#                          '<b>Temperature:</b> %{x:.2f} °C<br>' +
#                          '<extra></extra>'
#         ))
        
#         # Update layout
#         fig.update_layout(
#             **PlotlyThemes.get_depth_profile_layout(
#                 f"Temperature Profile - Float {float_id}",
#                 "Temperature (°C)"
#             )
#         )
        
#         return fig
    
#     @staticmethod
#     def create_salinity_depth_profile(measurements: List[Dict], 
#                                     float_id: str = "Unknown") -> go.Figure:
#         """Create salinity vs depth profile"""
        
#         depths = []
#         salinities = []
        
#         for measurement in measurements:
#             if measurement.get('salinity') is not None:
#                 depths.append(measurement.get('depth', 0))
#                 salinities.append(measurement['salinity'])
        
#         if not depths:
#             return go.Figure().add_annotation(
#                 text="No salinity data available",
#                 xref="paper", yref="paper",
#                 x=0.5, y=0.5, showarrow=False
#             )
        
#         fig = go.Figure()
#         fig.add_trace(go.Scatter(
#             x=salinities,
#             y=depths,
#             mode='lines+markers',
#             name=f'Float {float_id}',
#             line=dict(width=3, color=COLORS['salinity']),
#             marker=dict(size=6, color=COLORS['salinity'], line=dict(width=1, color='white')),
#             hovertemplate='<b>Depth:</b> %{y:.1f} m<br>' +
#                          '<b>Salinity:</b> %{x:.2f} PSU<br>' +
#                          '<extra></extra>'
#         ))
        
#         fig.update_layout(
#             **PlotlyThemes.get_depth_profile_layout(
#                 f"Salinity Profile - Float {float_id}",
#                 "Salinity (PSU)"
#             )
#         )
        
#         return fig
    
#     @staticmethod
#     def create_ts_diagram(measurements: List[Dict], float_id: str = "Unknown") -> go.Figure:
#         """Create Temperature-Salinity diagram"""
        
#         temperatures = []
#         salinities = []
#         depths = []
        
#         for measurement in measurements:
#             temp = measurement.get('temperature')
#             sal = measurement.get('salinity')
#             depth = measurement.get('depth', 0)
            
#             if temp is not None and sal is not None:
#                 temperatures.append(temp)
#                 salinities.append(sal)
#                 depths.append(depth)
        
#         if not temperatures:
#             return go.Figure().add_annotation(
#                 text="No T-S data available",
#                 xref="paper", yref="paper",
#                 x=0.5, y=0.5, showarrow=False
#             )
        
#         fig = go.Figure()
#         fig.add_trace(go.Scatter(
#             x=salinities,
#             y=temperatures,
#             mode='markers+lines',
#             name=f'Float {float_id}',
#             marker=dict(
#                 size=8,
#                 color=depths,
#                 colorscale='Viridis_r',
#                 showscale=True,
#                 colorbar=dict(title="Depth (m)"),
#                 line=dict(width=1, color='white')
#             ),
#             hovertemplate='<b>Salinity:</b> %{x:.2f} PSU<br>' +
#                          '<b>Temperature:</b> %{y:.2f} °C<br>' +
#                          '<b>Depth:</b> %{marker.color:.1f} m<br>' +
#                          '<extra></extra>'
#         ))
        
#         fig.update_layout(
#             title=f"Temperature-Salinity Diagram - Float {float_id}",
#             xaxis_title="Salinity (PSU)",
#             yaxis_title="Temperature (°C)",
#             **PlotlyThemes.get_base_layout()
#         )
        
#         return fig
    
#     @staticmethod
#     def create_comparison_chart(data1: List[Dict], data2: List[Dict],
#                               labels: List[str], parameter: str = 'temperature') -> go.Figure:
#         """Create comparison chart between two profiles"""
        
#         fig = go.Figure()
#         colors = [COLORS['temperature'], COLORS['salinity']]
        
#         for i, (data, label) in enumerate(zip([data1, data2], labels)):
#             depths = []
#             values = []
            
#             for measurement in data:
#                 if measurement.get(parameter) is not None:
#                     depths.append(measurement.get('depth', 0))
#                     values.append(measurement[parameter])
            
#             if depths and values:
#                 fig.add_trace(go.Scatter(
#                     x=values,
#                     y=depths,
#                     mode='lines+markers',
#                     name=label,
#                     line=dict(width=3, color=colors[i % len(colors)]),
#                     marker=dict(size=6, line=dict(width=1, color='white'))
#                 ))
        
#         unit = "°C" if parameter == 'temperature' else "PSU" if parameter == 'salinity' else ""
        
#         fig.update_layout(
#             **PlotlyThemes.get_depth_profile_layout(
#                 f"{parameter.title()} Comparison: {' vs '.join(labels)}",
#                 f"{parameter.title()} ({unit})"
#             )
#         )
        
#         return fig
    
#     @staticmethod
#     def create_time_series_chart(profiles: List[Dict], parameter: str = 'temperature',
#                                depth_filter: float = None) -> go.Figure:
#         """Create time series chart for a parameter at specific depth"""
        
#         dates = []
#         values = []
#         float_ids = []
        
#         for profile in profiles:
#             date = profile.get('date')
#             float_id = profile.get('float_id', 'Unknown')
#             measurements = profile.get('measurements', [])
            
#             if date and measurements:
#                 # Find measurement closest to depth_filter or surface if not specified
#                 target_depth = depth_filter or 0
#                 best_measurement = min(
#                     [m for m in measurements if m.get(parameter) is not None],
#                     key=lambda x: abs(x.get('depth', 0) - target_depth),
#                     default=None
#                 )
                
#                 if best_measurement and best_measurement.get(parameter) is not None:
#                     dates.append(date)
#                     values.append(best_measurement[parameter])
#                     float_ids.append(float_id)
        
#         if not dates:
#             return go.Figure().add_annotation(
#                 text=f"No {parameter} time series data available",
#                 xref="paper", yref="paper",
#                 x=0.5, y=0.5, showarrow=False
#             )
        
#         # Sort by date
#         sorted_data = sorted(zip(dates, values, float_ids))
#         dates, values, float_ids = zip(*sorted_data)
        
#         fig = go.Figure()
#         fig.add_trace(go.Scatter(
#             x=dates,
#             y=values,
#             mode='lines+markers',
#             name=f'{parameter.title()} at {depth_filter or "surface"}m',
#             line=dict(width=3, color=COLORS.get(parameter, COLORS['primary'])),
#             marker=dict(size=8, line=dict(width=1, color='white')),
#             hovertemplate='<b>Date:</b> %{x}<br>' +
#                          f'<b>{parameter.title()}:</b> %{{y:.2f}}<br>' +
#                          '<extra></extra>'
#         ))
        
#         unit = "°C" if parameter == 'temperature' else "PSU" if parameter == 'salinity' else ""
#         depth_str = f" at {depth_filter}m depth" if depth_filter else " (Surface)"
        
#         fig.update_layout(
#             title=f"{parameter.title()} Time Series{depth_str}",
#             xaxis_title="Date",
#             yaxis_title=f"{parameter.title()} ({unit})",
#             **PlotlyThemes.get_base_layout(),
#             height=400
#         )
        
#         return fig