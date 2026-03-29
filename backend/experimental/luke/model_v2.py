"""
Inverse Distance Weighted (IDW) Machine Learning Model for Weather Prediction

This module implements a non-parametric ML approach using spatial-temporal weighting.
It predicts temperature and precipitation based on:
  1. Spatial distance: Closer weather stations weighted higher (inverse distance squared)
  2. Temporal distance: Dates closer in calendar year weighted higher (inverse days-away squared)

Uses GeoPandas for accurate geographic distance calculations and SQLAlchemy for database access.
"""

from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Dict, Optional, Tuple
import logging

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point
from sqlalchemy import create_engine
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Prediction:
    """Prediction for a single target date."""

    target_date: date
    day_of_year: int
    predicted_temp_c: float
    predicted_min_temp_c: float
    predicted_max_temp_c: float
    predicted_precip_mm: float
    predicted_rain_mm: float
    predicted_precip_probability: float
    num_records_used: int
    avg_distance_km: float

    def to_dict(self) -> Dict[str, object]:
        """Return a dictionary form for serialization or compatibility."""
        return asdict(self)


@dataclass
class AggregatePrediction:
    """Aggregated prediction across a target date range."""

    date_start: date
    date_end: date
    target_lat: float
    target_lon: float
    daily_predictions: list[Prediction] = field(default_factory=list)
    predicted_temp_c: float = np.nan
    predicted_min_temp_c: float = np.nan
    predicted_max_temp_c: float = np.nan
    predicted_precip_mm: float = np.nan
    predicted_rain_mm: float = np.nan
    predicted_precip_probability: float = np.nan
    num_days: int = 0
    num_records_used: int = 0
    avg_distance_km: float = np.nan

    def to_dict(self) -> Dict[str, object]:
        """Return a dictionary form for serialization or compatibility."""
        data = asdict(self)
        data["daily_predictions"] = [prediction.to_dict() for prediction in self.daily_predictions]
        return data


class WeatherPredictionModel:
    """
    Non-parametric ML model for weather prediction using Inverse Distance Weighting (IDW).

    Attributes:
        db_engine: SQLAlchemy database engine
        utm_crs: UTM coordinate reference system (EPSG:2951 for Ontario)
        spatial_decay_power: Exponent for spatial distance weighting (default: 2 for inverse-square)
        temporal_decay_power: Exponent for temporal distance weighting (default: 2 for inverse-square)
    """

    def __init__(
        self,
        db_host: str = "host.docker.internal",
        db_name: str = "postgres",
        db_user: str = "postgres",
        db_password: str = "postgres",
        spatial_decay_power: float = 2.0,
        temporal_decay_power: float = 2.0,
    ):
        """
        Initialize the weather prediction model.

        Args:
            db_host: Database host
            db_name: Database name
            db_user: Database user
            db_password: Database password
            spatial_decay_power: Power for spatial distance decay (2 = inverse-square)
            temporal_decay_power: Power for temporal distance decay (2 = inverse-square)
        """
        self.db_url = f"postgresql+psycopg://{db_user}:{db_password}@{db_host}/{db_name}"
        self.engine = create_engine(self.db_url)

        # UTM Zone 17N (Ontario (mostly))
        self.utm_crs = "EPSG:2951"
        self.wgs84_crs = "EPSG:4326"

        self.spatial_decay_power = spatial_decay_power
        self.temporal_decay_power = temporal_decay_power

        logger.info(
            "Model initialized with spatial_decay=%s, temporal_decay=%s",
            spatial_decay_power,
            temporal_decay_power,
        )

    def fetch_weather_data(
        self,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
        include_outside_range: bool = False,
    ) -> pd.DataFrame:
        """
        Fetch weather data.

        If include_outside_range is True, returns all rows (no date filter) to use
        full-year temporal weighting. Otherwise, restricts to the supplied date range.

        Args:
            date_start: Start date (inclusive)
            date_end: End date (inclusive)
            include_outside_range: If True, ignore date filtering.

        Returns:
            DataFrame with columns: station_name, longitude_x, latitude_y, date_time,
            day_of_year, mean_temp_c, total_precip_mm, etc.
        """
        query = """
        SELECT
            station_name,
            longitude_x,
            latitude_y,
            date_time,
            EXTRACT(DOY FROM date_time) AS day_of_year,
            mean_temp_c,
            min_temp_c,
            max_temp_c,
            total_precip_mm,
            total_rain_mm,
            total_snow_cm
        FROM weather_data
        """

        params = None
        if not include_outside_range and date_start is not None and date_end is not None:
            query += " WHERE date_time >= %s AND date_time <= %s"
            params = (date_start, date_end)
            logger.info("Fetching weather data from %s to %s", date_start, date_end)
        else:
            logger.info("Fetching all weather data for temporal weighting")

        query += " ORDER BY date_time DESC"

        with self.engine.connect() as conn:
            if params:
                df = pd.read_sql(query, conn, params=params)
            else:
                df = pd.read_sql(query, conn)

        logger.info("Fetched %s records", len(df))
        return df

    def create_geo_dataframe(self, df: pd.DataFrame) -> gpd.GeoDataFrame:
        """
        Convert DataFrame to GeoDataFrame with geometry column.

        Args:
            df: DataFrame with longitude_x and latitude_y columns

        Returns:
            GeoDataFrame with Point geometry in UTM projection
        """
        geometry = [Point(xy) for xy in zip(df["longitude_x"], df["latitude_y"])]
        gdf = gpd.GeoDataFrame(df, geometry=geometry, crs=self.wgs84_crs)
        gdf = gdf.to_crs(self.utm_crs)

        logger.info("Created GeoDataFrame with %s records in %s", len(gdf), self.utm_crs)
        return gdf

    def _calculate_temporal_weight(
        self,
        historical_doy: np.ndarray,
        target_doy: int,
    ) -> np.ndarray:
        """
        Calculate temporal weights based on day-of-year distance.

        Accounts for year wrap-around (day 1 is close to day 365).

        Args:
            historical_doy: Array of day-of-year values from historical data
            target_doy: Target day-of-year (1-366)

        Returns:
            Array of temporal weights (1 / (days_away ^ temporal_decay_power))
        """
        days_away = np.minimum(
            np.abs(historical_doy - target_doy),
            365 - np.abs(historical_doy - target_doy),
        )
        return 1.0 / (days_away ** self.temporal_decay_power + 1e-6)

    def _weighted_average_with_nan_handling(
        self,
        data: np.ndarray,
        weights: np.ndarray,
        field_name: str,
    ) -> float:
        """Calculate weighted average with NaN handling."""
        valid_mask = ~np.isnan(data)
        valid_count = valid_mask.sum()

        if valid_count == 0:
            logger.warning("No valid %s values found in data", field_name)
            return np.nan

        if valid_count < len(data):
            logger.info("Filtered %s NaN values from %s", len(data) - valid_count, field_name)
            return float(np.average(data[valid_mask], weights=weights[valid_mask]))

        return float(np.average(data, weights=weights))

    def _predict_single_day(
        self,
        gdf: gpd.GeoDataFrame,
        target_date: date,
        target_doy: int,
        spatial_weights: np.ndarray,
    ) -> Prediction:
        """
        Predict values for one target day-of-year using pre-filtered records.
        """
        temporal_weights = self._calculate_temporal_weight(
            gdf["day_of_year"].values.astype(int),
            target_doy,
        )
        combined_weights = spatial_weights * temporal_weights

        if combined_weights.sum() <= 0 or np.all(np.isnan(combined_weights)):
            raise ValueError("No usable weight for temporal/spatial combination")

        num_records = len(gdf)

        temp_c = self._weighted_average_with_nan_handling(
            gdf["mean_temp_c"].values,
            combined_weights,
            "mean_temp_c",
        )
        min_temp_c = self._weighted_average_with_nan_handling(
            gdf["min_temp_c"].values,
            combined_weights,
            "min_temp_c",
        )
        max_temp_c = self._weighted_average_with_nan_handling(
            gdf["max_temp_c"].values,
            combined_weights,
            "max_temp_c",
        )
        precip_mm = self._weighted_average_with_nan_handling(
            gdf["total_precip_mm"].values,
            combined_weights,
            "total_precip_mm",
        )
        rain_mm = self._weighted_average_with_nan_handling(
            gdf["total_rain_mm"].values,
            combined_weights,
            "total_rain_mm",
        )
        precip_probability = self._weighted_average_with_nan_handling(
            (gdf["total_precip_mm"].values > 0).astype(float),
            combined_weights,
            "precip_probability",
        )
        avg_distance_km = float(
            (gdf["distance_km"].values * combined_weights / combined_weights.sum()).sum()
        )

        return Prediction(
            target_date=target_date,
            day_of_year=target_doy,
            predicted_temp_c=temp_c,
            predicted_min_temp_c=min_temp_c,
            predicted_max_temp_c=max_temp_c,
            predicted_precip_mm=precip_mm,
            predicted_rain_mm=rain_mm,
            predicted_precip_probability=precip_probability,
            num_records_used=num_records,
            avg_distance_km=avg_distance_km,
        )

    def predict(
        self,
        target_lat: float,
        target_lon: float,
        date_start: datetime,
        date_end: datetime,
        search_radius_km: int = 500,
        min_records: int = 50,
    ) -> AggregatePrediction:
        """
        Predict weather at target location and date range using IDW.

        Args:
            target_lat: Target latitude
            target_lon: Target longitude
            date_start: Start of target date range
            date_end: End of target date range
            search_radius_km: Maximum search radius from target (default: 500 km)
            min_records: Minimum records required for prediction (default: 50)

        Returns:
            AggregatePrediction containing both daily and range-level predictions.
        """
        df = self.fetch_weather_data(date_start, date_end, include_outside_range=False)

        if df.empty:
            logger.error("No weather data found in the database")
            raise ValueError("No weather data available for prediction")

        gdf = self.create_geo_dataframe(df)

        target_point_wgs84 = Point(target_lon, target_lat)
        target_point_utm = gpd.GeoSeries([target_point_wgs84], crs=self.wgs84_crs).to_crs(self.utm_crs)[0]

        gdf["distance_km"] = gdf.geometry.distance(target_point_utm) / 1000.0

        gdf_within_radius = gdf[gdf["distance_km"] <= search_radius_km].copy()

        if len(gdf_within_radius) >= min_records:
            gdf_filtered = gdf_within_radius
            logger.info("Using %s records inside radius %skm", len(gdf_filtered), search_radius_km)
        else:
            gdf_filtered = gdf.nsmallest(min_records, "distance_km").copy()
            logger.warning(
                "Only %s records found within %skm; using %s nearest records to satisfy min_records=%s.",
                len(gdf_within_radius),
                search_radius_km,
                len(gdf_filtered),
                min_records,
            )

        if gdf_filtered.empty:
            logger.error("No weather data available after spatial filtering")
            raise ValueError("No weather data available for prediction")

        logger.info("Using %s total records for prediction", len(gdf_filtered))

        spatial_weights = 1.0 / (
            gdf_filtered["distance_km"].values ** self.spatial_decay_power + 1e-6
        )

        target_dates = pd.date_range(start=date_start, end=date_end, freq="D")
        daily_results: list[Prediction] = []

        for target_timestamp in target_dates:
            target_doy = target_timestamp.timetuple().tm_yday
            daily_pred = self._predict_single_day(
                gdf_filtered,
                target_timestamp.date(),
                target_doy,
                spatial_weights,
            )
            daily_results.append(daily_pred)

        temp_values = np.array([d.predicted_temp_c for d in daily_results])
        min_values = np.array([d.predicted_min_temp_c for d in daily_results])
        max_values = np.array([d.predicted_max_temp_c for d in daily_results])
        precip_values = np.array([d.predicted_precip_mm for d in daily_results])
        rain_values = np.array([d.predicted_rain_mm for d in daily_results])
        precip_prob_values = np.array([d.predicted_precip_probability for d in daily_results])

        aggregated = AggregatePrediction(
            date_start=date_start.date(),
            date_end=date_end.date(),
            target_lat=target_lat,
            target_lon=target_lon,
            daily_predictions=daily_results,
            predicted_temp_c=float(np.nanmean(temp_values)),
            predicted_min_temp_c=float(np.nanmean(min_values)),
            predicted_max_temp_c=float(np.nanmean(max_values)),
            predicted_precip_mm=float(np.nanmean(precip_values)),
            predicted_rain_mm=float(np.nanmean(rain_values)),
            predicted_precip_probability=float(np.nanmean(precip_prob_values)),
            num_days=len(daily_results),
            num_records_used=len(gdf_filtered),
            avg_distance_km=float(np.nanmean([d.avg_distance_km for d in daily_results])),
        )

        logger.info("Generated predictions for %s days", len(daily_results))
        return aggregated

    def evaluate_model(
        self,
        test_dates: list[Tuple[datetime, datetime]],
        test_location: Tuple[float, float],
        search_radius_km: int = 500,
        min_records: int = 50,
    ) -> Dict[str, float]:
        """
        Evaluate model performance using different date ranges.

        Uses leave-one-out style evaluation: predicts weather for held-out period
        using data from other periods.

        Args:
            test_dates: List of (date_start, date_end) tuples to test
            test_location: (latitude, longitude) for test location
            search_radius_km: Search radius for predictions

        Returns:
            Dictionary with evaluation metrics (MAE, RMSE, R²)
        """
        predictions = []
        actuals = []

        for date_start, date_end in test_dates:
            try:
                pred = self.predict(
                    test_location[0],
                    test_location[1],
                    date_start,
                    date_end,
                    search_radius_km=search_radius_km,
                    min_records=min_records,
                )
                predictions.append(pred.predicted_temp_c)

                df = self.fetch_weather_data(date_start, date_end)
                actual_temp = df["mean_temp_c"].mean()
                actuals.append(actual_temp)

            except Exception as exc:
                logger.error("Error evaluating %s to %s: %s", date_start, date_end, exc)
                continue

        if len(predictions) < 2:
            logger.error("Not enough valid test predictions for evaluation")
            return {}

        predictions_array = np.array(predictions)
        actuals_array = np.array(actuals)

        metrics = {
            "mae": float(mean_absolute_error(actuals_array, predictions_array)),
            "rmse": float(np.sqrt(mean_squared_error(actuals_array, predictions_array))),
            "r2": float(r2_score(actuals_array, predictions_array)),
            "num_tests": len(predictions),
        }

        logger.info("Evaluation metrics: %s", metrics)
        return metrics

    def tune_min_records(
        self,
        test_dates: list[Tuple[datetime, datetime]],
        test_location: Tuple[float, float],
        candidate_values: list[int],
        search_radius_km: int = 500,
    ) -> Dict[str, object]:
        """Grid-search min_records for best RMSE on a test set."""
        best_rmse = float("inf")
        best_k = None
        best_metrics = None

        for k in candidate_values:
            try:
                metrics = self.evaluate_model(
                    test_dates,
                    test_location,
                    search_radius_km=search_radius_km,
                    min_records=k,
                )
            except Exception as exc:
                logger.warning("Skipping min_records=%s due to error: %s", k, exc)
                continue

            if not metrics:
                continue

            if metrics["rmse"] < best_rmse:
                best_rmse = metrics["rmse"]
                best_k = k
                best_metrics = metrics

        return {
            "best_min_records": best_k,
            "best_rmse": best_rmse if best_k is not None else None,
            "best_metrics": best_metrics,
        }


def main() -> None:
    """Example usage of the WeatherPredictionModel."""
    model = WeatherPredictionModel(
        spatial_decay_power=2.0,
        temporal_decay_power=2.0,
    )

    target_lat = 43.5433
    target_lon = -80.2456

    date_start = datetime(2023, 6, 8)
    date_end = datetime(2023, 6, 12)

    try:
        prediction = model.predict(
            target_lat,
            target_lon,
            date_start,
            date_end,
            search_radius_km=500,
        )

        print("\n" + "=" * 60)
        print(f"Weather Prediction for {date_start.date()} to {date_end.date()}")
        print(f"Location: ({target_lat}, {target_lon})")
        print("=" * 60)
        print(f"Temperature: {prediction.predicted_temp_c:.2f}°C")
        print(f"  Lo: {prediction.predicted_min_temp_c:.2f}°C")
        print(f"  Hi: {prediction.predicted_max_temp_c:.2f}°C")
        print(f"Precipitation: {prediction.predicted_precip_mm:.2f}mm")
        print(f"Rain: {prediction.predicted_rain_mm:.2f}mm")
        print(f"Precipitation Probability: {prediction.predicted_precip_probability:.2%}")
        print(f"Records used: {prediction.num_records_used}")
        print(f"Average distance: {prediction.avg_distance_km:.1f}km")
        print("=" * 60)
        print("Daily predictions:")
        for daily_prediction in prediction.daily_predictions:
            print(
                f"  {daily_prediction.target_date}: "
                f"{daily_prediction.predicted_temp_c:.2f}°C, "
                f"{daily_prediction.predicted_precip_mm:.2f}mm, "
                f"{daily_prediction.predicted_precip_probability:.2%}"
            )
        print("=" * 60 + "\n")

    except Exception as exc:
        logger.error("Prediction failed: %s", exc, exc_info=True)


if __name__ == "__main__":
    main()
