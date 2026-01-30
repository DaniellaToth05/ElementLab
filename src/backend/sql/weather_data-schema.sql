CREATE TABLE weather_data (
    longitude_x         NUMERIC,
    latitude_y          NUMERIC,
    station_name        TEXT,
    climate_id          TEXT,
    date_time           DATE,
    year                INTEGER,
    month               INTEGER,
    day                 INTEGER,
    max_temp_c          NUMERIC,
    min_temp_c          NUMERIC,
    mean_temp_c         NUMERIC,
    heat_deg_days_c     NUMERIC,
    cool_deg_days_c     NUMERIC,
    total_rain_mm       NUMERIC,
    total_snow_cm       NUMERIC,
    total_precip_mm     NUMERIC,
    snow_on_grnd_cm     NUMERIC
);