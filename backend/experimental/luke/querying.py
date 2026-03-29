from sqlalchemy import create_engine, text
from datetime import datetime, timedelta
import math

# Connection (using your existing psycopg setup)
engine = create_engine("postgresql+psycopg://postgres:postgres@database/postgres")

def get_weather_predictions(target_lat, target_lon, date_start, date_end, search_radius_km=500):
    """
    Fetch all weather data for weighted averaging prediction.
    
    date_start, date_end: datetime objects for the target date range
    search_radius_km: How far to search for stations (default 500km)
    """
    
    # Calculate day-of-year range for historical matching
    target_doy_start = date_start.timetuple().tm_yday
    target_doy_end = date_end.timetuple().tm_yday
    
    query = text("""
        SELECT 
            station_name,
            longitude_x,
            latitude_y,
            date_time,
            EXTRACT(DOY FROM date_time) as day_of_year,
            mean_temp_c,
            min_temp_c,
            max_temp_c,
            total_precip_mm,
            total_rain_mm,
            total_snow_cm
        FROM weather_data
        WHERE 
            -- Spatial filter: stations within radius (approximate, using lat/lon box)
            latitude_y BETWEEN :lat_min AND :lat_max
            AND longitude_x BETWEEN :lon_min AND :lon_max
            -- Temporal filter: dates within ±X days of target day-of-year
            AND (EXTRACT(DOY FROM date_time) BETWEEN :doy_start AND :doy_end
                 OR EXTRACT(DOY FROM date_time) >= :doy_start  -- handles year wrap
                 OR EXTRACT(DOY FROM date_time) <= :doy_end)
        ORDER BY date_time DESC
    """)
    
    # Approximate lat/lon bounding box (1 degree ≈ 111 km)
    lat_offset = search_radius_km / 111.0
    lon_offset = search_radius_km / (111.0 * math.cos(math.radians(target_lat)))
    
    params = {
        "lat_min": target_lat - lat_offset,
        "lat_max": target_lat + lat_offset,
        "lon_min": target_lon - lon_offset,
        "lon_max": target_lon + lon_offset,
        "doy_start": target_doy_start,
        "doy_end": target_doy_end,
    }
    
    with engine.connect() as conn:
        results = conn.execute(query, params).fetchall()
    
    return results