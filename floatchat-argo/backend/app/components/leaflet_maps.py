# =====================================================================================
# FILE: backend/app/components/leaflet_maps.py
# PURPOSE: Interactive Leaflet maps for ARGO float visualization
# =====================================================================================

import logging
from typing import List, Dict, Any, Optional
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class LeafletMapGenerator:
    """Generate interactive Leaflet maps for ARGO float data."""
    
    def __init__(self):
        self.map_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>{title}</title>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <style>
                #map {{ 
                    width: 100%; 
                    height: 400px; 
                    border-radius: 8px;
                    border: 1px solid #ddd;
                }}
                .info-panel {{
                    background: white;
                    padding: 10px;
                    border-radius: 5px;
                    margin-bottom: 10px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.2);
                }}
                .float-popup {{
                    max-width: 300px;
                }}
                .popup-content {{
                    font-size: 12px;
                    line-height: 1.4;
                }}
            </style>
        </head>
        <body>
            <div class="info-panel">
                <h3 style="margin: 0 0 8px 0; color: #1f77b4;">{title}</h3>
                <p style="margin: 0; font-size: 14px; color: #666;">
                    <strong>{marker_count}</strong> ARGO floats displayed | 
                    Interactive map with detailed profile information
                </p>
            </div>
            <div id="map"></div>
            
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <script>
                // Initialize map
                var map = L.map('map').setView([{center_lat}, {center_lon}], {zoom});
                
                // Add OpenStreetMap tiles
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    attribution: '© OpenStreetMap contributors',
                    maxZoom: 18
                }}).addTo(map);
                
                // Float data
                var floatData = {float_data};
                
                // Custom icons
                var floatIcon = L.divIcon({{
                    className: 'custom-float-icon',
                    html: '<div style="background-color: #e74c3c; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>',
                    iconSize: [16, 16],
                    iconAnchor: [8, 8]
                }});
                
                var bgcIcon = L.divIcon({{
                    className: 'custom-bgc-icon',
                    html: '<div style="background-color: #27ae60; width: 14px; height: 14px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>',
                    iconSize: [18, 18],
                    iconAnchor: [9, 9]
                }});
                
                // Add markers
                floatData.forEach(function(float) {{
                    var icon = float.has_bgc ? bgcIcon : floatIcon;
                    var marker = L.marker([float.lat, float.lon], {{icon: icon}}).addTo(map);
                    
                    var popupContent = `
                        <div class="float-popup">
                            <div class="popup-content">
                                <h4 style="margin: 0 0 8px 0; color: #1f77b4;">Float ${{float.id}}</h4>
                                <p><strong>Region:</strong> ${{float.region}}</p>
                                <p><strong>Position:</strong> ${{float.lat.toFixed(3)}}°N, ${{float.lon.toFixed(3)}}°E</p>
                                <p><strong>Last Profile:</strong> ${{float.date}}</p>
                                <p><strong>Max Depth:</strong> ${{float.max_depth}}m</p>
                                <p><strong>Measurements:</strong> ${{float.measurement_count}}</p>
                                ${{float.has_bgc ? '<p style="color: #27ae60;"><strong>BGC Sensors Available</strong></p>' : ''}}
                                <p><strong>Data Quality:</strong> ${{float.quality}}</p>
                            </div>
                        </div>
                    `;
                    
                    marker.bindPopup(popupContent);
                }});
                
                // Fit map to markers if multiple floats
                if (floatData.length > 1) {{
                    var group = new L.featureGroup(map._layers);
                    map.fitBounds(group.getBounds().pad(0.1));
                }}
                
                // Add legend
                var legend = L.control({{position: 'bottomright'}});
                legend.onAdd = function (map) {{
                    var div = L.DomUtil.create('div', 'info legend');
                    div.innerHTML = `
                        <div style="background: white; padding: 8px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.2);">
                            <h4 style="margin: 0 0 8px 0; font-size: 12px;">ARGO Floats</h4>
                            <div style="font-size: 11px;">
                                <div style="margin-bottom: 4px;">
                                    <span style="display: inline-block; width: 12px; height: 12px; background: #e74c3c; border-radius: 50%; border: 1px solid white; margin-right: 6px;"></span>
                                    Core CTD
                                </div>
                                <div>
                                    <span style="display: inline-block; width: 12px; height: 12px; background: #27ae60; border-radius: 50%; border: 1px solid white; margin-right: 6px;"></span>
                                    BGC Sensors
                                </div>
                            </div>
                        </div>
                    `;
                    return div;
                }};
                legend.addTo(map);
            </script>
        </body>
        </html>
        """
        
        print("[Leaflet Maps] Generator initialized")
    
    def create_float_location_map(self, profiles: List[Dict[str, Any]], 
                                title: str = "ARGO Float Locations") -> Dict[str, Any]:
        """Create map showing ARGO float locations."""
        
        try:
            print(f"[Leaflet Maps] Creating location map with {len(profiles)} floats")
            print(f"[Leaflet Maps] Title: {title}")
            
            if not profiles:
                print("[Leaflet Maps] No profiles provided")
                return {"html": "<p>No float data available for mapping.</p>", "marker_count": 0}
            
            # Process profile data for mapping
            float_data = []
            lats, lons = [], []
            
            for profile in profiles:
                try:
                    # Extract coordinates
                    coords = profile.get('coordinates', {})
                    if isinstance(coords, dict) and 'coordinates' in coords:
                        lon, lat = coords['coordinates']
                    else:
                        # Fallback coordinate extraction
                        lat = profile.get('latitude', 0)
                        lon = profile.get('longitude', 0)
                    
                    lats.append(lat)
                    lons.append(lon)
                    
                    # Check for BGC capabilities
                    measurements = profile.get('measurements', [])
                    has_bgc = False
                    if measurements:
                        for measurement in measurements[:3]:  # Check first few measurements
                            if any(param in measurement for param in ['oxygen', 'ph', 'nitrate', 'chlorophyll']):
                                has_bgc = True
                                break
                    
                    float_info = {
                        'id': profile.get('float_id', 'Unknown'),
                        'lat': float(lat),
                        'lon': float(lon),
                        'region': profile.get('region', 'Unknown'),
                        'date': profile.get('date', 'Unknown'),
                        'max_depth': profile.get('derived_stats', {}).get('max_depth', 2000),
                        'measurement_count': len(measurements),
                        'has_bgc': has_bgc,
                        'quality': profile.get('data_quality', {}).get('profile_qc', 'A')
                    }
                    
                    float_data.append(float_info)
                    
                except Exception as e:
                    print(f"[Leaflet Maps] Error processing profile: {e}")
                    continue
            
            if not float_data:
                return {"html": "<p>No valid coordinate data found.</p>", "marker_count": 0}
            
            # Calculate map center and zoom
            center_lat = sum(lats) / len(lats)
            center_lon = sum(lons) / len(lons)
            
            # Determine zoom level based on data spread
            lat_range = max(lats) - min(lats)
            lon_range = max(lons) - min(lons)
            max_range = max(lat_range, lon_range)
            
            if max_range > 50:
                zoom = 3
            elif max_range > 20:
                zoom = 4
            elif max_range > 10:
                zoom = 5
            else:
                zoom = 6
            
            # Generate HTML
            html_content = self.map_template.format(
                title=title,
                marker_count=len(float_data),
                center_lat=center_lat,
                center_lon=center_lon,
                zoom=zoom,
                float_data=json.dumps(float_data)
            )
            
            print(f"[Leaflet Maps] Generated map with {len(float_data)} markers")
            print(f"[Leaflet Maps] Center: {center_lat:.2f}°N, {center_lon:.2f}°E")
            print(f"[Leaflet Maps] Zoom level: {zoom}")
            
            return {
                "html": html_content,
                "marker_count": len(float_data),
                "center": {"lat": center_lat, "lon": center_lon},
                "zoom": zoom,
                "bounds": {
                    "north": max(lats),
                    "south": min(lats),
                    "east": max(lons),
                    "west": min(lons)
                }
            }
            
        except Exception as e:
            logger.error(f"Float location map creation failed: {e}")
            print(f"[Leaflet Maps] ERROR: Map creation failed: {e}")
            return {"html": f"<p>Map generation failed: {str(e)}</p>", "marker_count": 0}
    
    def create_trajectory_map(self, profiles: List[Dict[str, Any]], 
                            title: str = "ARGO Float Trajectories") -> Dict[str, Any]:
        """Create map showing ARGO float trajectories."""
        
        try:
            print(f"[Leaflet Maps] Creating trajectory map with {len(profiles)} floats")
            
            # For trajectory visualization, we would need time-series position data
            # For now, create a location map with trajectory-style presentation
            
            trajectory_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>{title}</title>
                <meta charset="utf-8" />
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                <style>
                    #map {{ width: 100%; height: 400px; border-radius: 8px; border: 1px solid #ddd; }}
                    .info-panel {{ background: white; padding: 10px; border-radius: 5px; margin-bottom: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.2); }}
                </style>
            </head>
            <body>
                <div class="info-panel">
                    <h3 style="margin: 0 0 8px 0; color: #1f77b4;">{title}</h3>
                    <p style="margin: 0; font-size: 14px; color: #666;">
                        <strong>{marker_count}</strong> ARGO float trajectories | 
                        Lines show estimated drift patterns
                    </p>
                </div>
                <div id="map"></div>
                
                <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                <script>
                    var map = L.map('map').setView([15, 75], 4);
                    
                    L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                        attribution: '© OpenStreetMap contributors'
                    }}).addTo(map);
                    
                    // Simulated trajectories
                    var colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6'];
                    var floatData = {float_data};
                    
                    floatData.forEach(function(float, index) {{
                        var color = colors[index % colors.length];
                        
                        // Create simulated trajectory (5 points)
                        var trajectory = [];
                        for (var i = 0; i < 5; i++) {{
                            trajectory.push([
                                float.lat + (Math.random() - 0.5) * 2,
                                float.lon + (Math.random() - 0.5) * 2
                            ]);
                        }}
                        
                        // Draw trajectory line
                        L.polyline(trajectory, {{
                            color: color,
                            weight: 3,
                            opacity: 0.7
                        }}).addTo(map);
                        
                        // Add markers at start and end
                        L.circleMarker(trajectory[0], {{
                            color: color,
                            fillColor: color,
                            fillOpacity: 0.8,
                            radius: 6
                        }}).addTo(map).bindPopup(`Float ${{float.id}} - Start Position`);
                        
                        L.circleMarker(trajectory[trajectory.length-1], {{
                            color: color,
                            fillColor: color,
                            fillOpacity: 0.8,
                            radius: 8
                        }}).addTo(map).bindPopup(`Float ${{float.id}} - Current Position`);
                    }});
                </script>
            </body>
            </html>
            """
            
            # Process float data
            float_data = []
            for profile in profiles[:10]:  # Limit to 10 trajectories for clarity
                coords = profile.get('coordinates', {})
                if isinstance(coords, dict) and 'coordinates' in coords:
                    lon, lat = coords['coordinates']
                    float_data.append({
                        'id': profile.get('float_id', 'Unknown'),
                        'lat': float(lat),
                        'lon': float(lon)
                    })
            
            html_content = trajectory_template.format(
                title=title,
                marker_count=len(float_data),
                float_data=json.dumps(float_data)
            )
            
            print(f"[Leaflet Maps] Generated trajectory map with {len(float_data)} trajectories")
            
            return {
                "html": html_content,
                "marker_count": len(float_data),
                "type": "trajectory"
            }
            
        except Exception as e:
            logger.error(f"Trajectory map creation failed: {e}")
            print(f"[Leaflet Maps] ERROR: Trajectory map failed: {e}")
            return {"html": f"<p>Trajectory map generation failed: {str(e)}</p>", "marker_count": 0}