"""Database querying functionality for V3 weather model."""

import pandas as pd
from sqlalchemy import create_engine

YEAR_DAYS = 365

class WeatherDataRepositoryV3:
    """Controls database access and SQL sample selection for V3 weather model."""

    def __init__(
        self,
        db_host: str = "host.docker.internal",
        db_name: str = "postgres",
        db_user: str = "postgres",
        db_password: str = "postgres",
    ):
        self.db_url = f"postgresql+psycopg://{db_user}:{db_password}@{db_host}/{db_name}"
        self.engine = create_engine(self.db_url)

    def fetch_training_sample(
        self,
        max_training_rows: int,
        day_bucket_count: int,
        spatial_bucket_degrees: float,
    ) -> pd.DataFrame:
        """Fetch a sample of historical weather rows for training."""

        query = f"""
        WITH base AS (
            SELECT
                station_name,
                longitude_x,
                latitude_y,
                date_time,
                EXTRACT(DOY FROM date_time)::int AS day_of_year,
                mean_temp_c,
                min_temp_c,
                max_temp_c,
                total_precip_mm,
                total_rain_mm,
                total_snow_cm,
                FLOOR(latitude_y / {float(spatial_bucket_degrees)}) AS lat_bucket,
                FLOOR(longitude_x / {float(spatial_bucket_degrees)}) AS lon_bucket,
                FLOOR(((EXTRACT(DOY FROM date_time)::int - 1) * {int(day_bucket_count)}) / {YEAR_DAYS}) AS day_bucket,
                CASE WHEN total_precip_mm > 0 THEN 1 ELSE 0 END AS precip_flag,
                CASE WHEN total_rain_mm > 0 THEN 1 ELSE 0 END AS rain_flag,
                CASE WHEN total_snow_cm > 0 THEN 1 ELSE 0 END AS snow_flag
            FROM weather_data
            WHERE longitude_x IS NOT NULL
              AND latitude_y IS NOT NULL
              AND date_time IS NOT NULL
              AND mean_temp_c IS NOT NULL
              AND min_temp_c IS NOT NULL
              AND max_temp_c IS NOT NULL
              AND total_precip_mm IS NOT NULL
              AND total_rain_mm IS NOT NULL
              AND total_snow_cm IS NOT NULL
        ),
        ranked AS (
            SELECT
                station_name,
                longitude_x,
                latitude_y,
                date_time,
                day_of_year,
                mean_temp_c,
                min_temp_c,
                max_temp_c,
                total_precip_mm,
                total_rain_mm,
                total_snow_cm,
                ROW_NUMBER() OVER (
                    PARTITION BY lat_bucket, lon_bucket, day_bucket, precip_flag, rain_flag, snow_flag
                    ORDER BY RANDOM()
                ) AS stratum_rank,
                COUNT(*) OVER (
                    PARTITION BY lat_bucket, lon_bucket, day_bucket, precip_flag, rain_flag, snow_flag
                ) AS stratum_size,
                COUNT(*) OVER () AS total_rows
            FROM base
        ),
        sampled AS (
            SELECT
                station_name,
                longitude_x,
                latitude_y,
                date_time,
                day_of_year,
                mean_temp_c,
                min_temp_c,
                max_temp_c,
                total_precip_mm,
                total_rain_mm,
                total_snow_cm
            FROM ranked
            WHERE stratum_rank <= GREATEST(
                1,
                CEIL(
                    stratum_size * LEAST(
                        1.0,
                        {int(max_training_rows)}::numeric / NULLIF(total_rows, 0)
                    )
                )
            )
        )
        SELECT
            station_name,
            longitude_x,
            latitude_y,
            date_time,
            day_of_year,
            mean_temp_c,
            min_temp_c,
            max_temp_c,
            total_precip_mm,
            total_rain_mm,
            total_snow_cm
        FROM sampled
        ORDER BY RANDOM()
        LIMIT {int(max_training_rows)}
        """

        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn)

        return df
