INSERT INTO weather_data (
    longitude_x,
    latitude_y,
    station_name,
    climate_id,
    date_time,
    year,
    month,
    day,
    max_temp_c,
    min_temp_c,
    mean_temp_c,
    heat_deg_days_c,
    cool_deg_days_c,
    total_rain_mm,
    total_snow_cm,
    total_precip_mm,
    snow_on_grnd_cm
)
SELECT
    longitude_x,
    latitude_y,
    TRIM(station_name),
    TRIM(climate_id),
    date_time,
    year,
    month,
    day,
    NULLIF(TRIM(max_temp_c), '')::NUMERIC,
    NULLIF(TRIM(min_temp_c), '')::NUMERIC,
    NULLIF(TRIM(mean_temp_c), '')::NUMERIC,
    NULLIF(TRIM(heat_deg_days_c), '')::NUMERIC,
    NULLIF(TRIM(cool_deg_days_c), '')::NUMERIC,
    NULLIF(TRIM(total_rain_mm), '')::NUMERIC,
    NULLIF(TRIM(total_snow_cm), '')::NUMERIC,
    NULLIF(TRIM(total_precip_mm), '')::NUMERIC,
    NULLIF(TRIM(snow_on_grnd_cm), '')::NUMERIC
FROM weather_staging
WHERE
    (NULLIF(TRIM(mean_temp_c), '') IS NOT NULL OR
    NULLIF(TRIM(max_temp_c), '') IS NOT NULL OR
    NULLIF(TRIM(min_temp_c), '') IS NOT NULL) AND
    NULLIF(TRIM(total_rain_mm), '') IS NOT NULL;