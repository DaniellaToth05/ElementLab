"""
Use `run_prediction_request()` for an endpoint.
It provides a tuple containing AggregatePrediction (aggregates all predictions) and a list of Prediction(s) for each day in the range.
"""

from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Dict, Optional, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

from weather_query_v3 import WeatherDataRepositoryV3

EPSILON = 1e-6
YEAR_DAYS = 365.0

@dataclass
class Prediction:
    """Weather prediction for a single day."""

    target_date: date
    day_of_year: int
    pred_temp: float
    pred_min_temp: float
    pred_max_temp: float
    pred_precip_prob: float
    pred_rain_prob: float
    pred_snow_prob: float
    num_neighbours_used: int
    avg_distance_km: float

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass
class AggregatePrediction:
    """Aggregated prediction across a range of dates."""

    date_start: date
    date_end: date
    target_lat: float
    target_lon: float
    daily_predictions: list[Prediction] = field(default_factory=list)
    pred_temp: float = np.nan
    pred_min_temp: float = np.nan
    pred_max_temp: float = np.nan
    pred_precip_prob: float = np.nan
    pred_rain_prob: float = np.nan
    pred_snow_prob: float = np.nan
    range_precip_prob: float = np.nan
    range_rain_prob: float = np.nan
    range_snow_prob: float = np.nan
    num_days: int = 0
    num_neighbours_used: int = 0
    avg_distance_km: float = np.nan

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["daily_predictions"] = [prediction.to_dict() for prediction in self.daily_predictions]
        return data


def inverse_distance_squared(weights_distances: np.ndarray) -> np.ndarray:
    """Inverse-square weighting for k-nearest-neighbour distances."""
    distances = np.asarray(weights_distances, dtype=float)
    return 1.0 / (distances ** 2 + EPSILON)


def aggregate_range_probability(daily_probabilities: np.ndarray) -> float:
    """Calculate chance of at least one precipitation-type event occurring across date range."""
    probabilities = np.clip(np.asarray(daily_probabilities, dtype=float), 0.0, 1.0)
    return float(1.0 - np.prod(1.0 - probabilities))


class WeatherPredictionModelV3:
    """
    Weather prediction model using distance and temporally weighted k-nearest neighbours.
    """

    def __init__(
        self,
        db_host: str = "host.docker.internal",
        db_name: str = "postgres",
        db_user: str = "postgres",
        db_password: str = "postgres",
        n_neighbours: int = 400,
        day_scale_km: float = 15.0,
        spatial_crs: str = "EPSG:2951",
        max_training_rows: int = 250000,
        day_bucket_count: int = 24,
        spatial_bucket_degrees: float = 1.0,
    ):
        self.repository = WeatherDataRepositoryV3(
            db_host=db_host,
            db_name=db_name,
            db_user=db_user,
            db_password=db_password,
        )

        self.wgs84_crs = "EPSG:4326"
        self.spatial_crs = spatial_crs
        self.n_neighbours = n_neighbours
        self.day_scale_km = day_scale_km
        self.seasonal_radius_km = self.day_scale_km * YEAR_DAYS / (2.0 * np.pi)
        self.max_training_rows = max_training_rows
        self.day_bucket_count = day_bucket_count
        self.spatial_bucket_degrees = spatial_bucket_degrees

        self.temperature_model = KNeighborsRegressor(
            n_neighbors=self.n_neighbours,
            weights=inverse_distance_squared,
            algorithm="ball_tree",
        )
        self.precipitation_model = KNeighborsClassifier(
            n_neighbors=self.n_neighbours,
            weights=inverse_distance_squared,
            algorithm="ball_tree",
        )
        self.rain_model = KNeighborsClassifier(
            n_neighbors=self.n_neighbours,
            weights=inverse_distance_squared,
            algorithm="ball_tree",
        )
        self.snow_model = KNeighborsClassifier(
            n_neighbors=self.n_neighbours,
            weights=inverse_distance_squared,
            algorithm="ball_tree",
        )

        self._is_fitted = False
        self._training_spatial_xy_km: Optional[np.ndarray] = None

    def fetch_weather_data(self) -> pd.DataFrame:
        """Fetch sample of weather rows for training."""
        return self.repository.fetch_training_sample(
            max_training_rows=self.max_training_rows,
            day_bucket_count=self.day_bucket_count,
            spatial_bucket_degrees=self.spatial_bucket_degrees,
        )

    def _project_points_to_km(self, longitude: pd.Series, latitude: pd.Series) -> np.ndarray:
        """Project lon/lat to planar kilometer coordinates for Ontario distance math (uses Ontario projection)."""
        geometry = [Point(xy) for xy in zip(longitude, latitude)]
        gdf = gpd.GeoDataFrame(geometry=geometry, crs=self.wgs84_crs).to_crs(self.spatial_crs)
        x_km = gdf.geometry.x.to_numpy() / 1000.0
        y_km = gdf.geometry.y.to_numpy() / 1000.0
        return np.column_stack([x_km, y_km])

    def _day_of_year_to_cyclical_km(self, day_of_year: np.ndarray) -> np.ndarray:
        """Day of year calculation wraps back around at the halfway point in the year compared to selected date."""
        theta = 2.0 * np.pi * (day_of_year.astype(float) - 1.0) / YEAR_DAYS
        seasonal_x = self.seasonal_radius_km * np.cos(theta)
        seasonal_y = self.seasonal_radius_km * np.sin(theta)
        return np.column_stack([seasonal_x, seasonal_y])

    def _build_feature_matrix(self, df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """Build feature matrix from distance and temporal features."""
        spatial_xy_km = self._project_points_to_km(df["longitude_x"], df["latitude_y"])
        seasonal_xy_km = self._day_of_year_to_cyclical_km(df["day_of_year"].to_numpy(dtype=float))
        features = np.hstack([spatial_xy_km, seasonal_xy_km])
        return features, spatial_xy_km

    def _prepare_training_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Drop rows that are outside valid range."""
        required_columns = [
            "longitude_x",
            "latitude_y",
            "day_of_year",
            "mean_temp_c",
            "min_temp_c",
            "max_temp_c",
            "total_precip_mm",
            "total_rain_mm",
            "total_snow_cm",
        ]
        training_df = df.dropna(subset=required_columns).copy()
        training_df["day_of_year"] = training_df["day_of_year"].astype(int)
        return training_df

    def fit(self, df: Optional[pd.DataFrame] = None) -> None:
        """Train the model on weather data."""
        if df is None:
            df = self.fetch_weather_data()

        training_df = self._prepare_training_dataframe(df)
        if training_df.empty:
            raise ValueError("No suitable training data for this selection.")

        features, spatial_xy_km = self._build_feature_matrix(training_df)

        temp_targets = training_df[["mean_temp_c", "min_temp_c", "max_temp_c"]].to_numpy(dtype=float)
        precip_target = (training_df["total_precip_mm"].to_numpy(dtype=float) > 0.0).astype(int)
        rain_target = (training_df["total_rain_mm"].to_numpy(dtype=float) > 0.0).astype(int)
        snow_target = (training_df["total_snow_cm"].to_numpy(dtype=float) > 0.0).astype(int)

        self.temperature_model.fit(features, temp_targets)
        self.precipitation_model.fit(features, precip_target)
        self.rain_model.fit(features, rain_target)
        self.snow_model.fit(features, snow_target)

        self._training_spatial_xy_km = spatial_xy_km
        self._is_fitted = True

    def _build_query_features(self, target_lat: float, target_lon: float, target_day: int) -> np.ndarray:
        """Build one row for prediction."""
        query_df = pd.DataFrame(
            {
                "longitude_x": [target_lon],
                "latitude_y": [target_lat],
                "day_of_year": [target_day],
            }
        )
        features, _ = self._build_feature_matrix(query_df)
        return features

    def _predict_probability(self, model: KNeighborsClassifier, features: np.ndarray) -> float:
        """Generic probability prediction."""
        probabilities = np.asarray(model.predict_proba(features), dtype=float)
        positive_index = int(np.where(model.classes_ == 1)[0][0])
        return float(probabilities[0][positive_index])

    def _neighbour_summary(self, features: np.ndarray) -> tuple[int, float]:
        """Get summary of neighbours used in prediction."""
        if self._training_spatial_xy_km is None:
            raise ValueError("Training spatial coordinates are unavailable")

        _, indices = self.temperature_model.kneighbors(features, return_distance=True)
        neighbour_indices = indices[0]
        neighbour_points = self._training_spatial_xy_km[neighbour_indices]
        query_point = features[0, :2]
        spatial_distances = np.sqrt(((neighbour_points - query_point) ** 2).sum(axis=1))
        return len(neighbour_indices), float(np.mean(spatial_distances))

    def _predict_single_day(self, target_date: date, target_lat: float, target_lon: float) -> Prediction:
        """Predict temperature range and precipitation probabilities for one day."""

        target_day = target_date.timetuple().tm_yday
        features = self._build_query_features(target_lat, target_lon, target_day)

        temp_prediction = self.temperature_model.predict(features)[0]
        precip_probability = self._predict_probability(self.precipitation_model, features)
        rain_probability = self._predict_probability(self.rain_model, features)
        snow_probability = self._predict_probability(self.snow_model, features)
        num_neighbours_used, avg_distance_km = self._neighbour_summary(features)

        return Prediction(
            target_date=target_date,
            day_of_year=target_day,
            pred_temp=float(temp_prediction[0]),
            pred_min_temp=float(temp_prediction[1]),
            pred_max_temp=float(temp_prediction[2]),
            pred_precip_prob=precip_probability,
            pred_rain_prob=rain_probability,
            pred_snow_prob=snow_probability,
            num_neighbours_used=num_neighbours_used,
            avg_distance_km=avg_distance_km,
        )

    def predict(
        self,
        target_lat: float,
        target_lon: float,
        date_start: datetime,
        date_end: datetime,
    ) -> AggregatePrediction:
        """Predict weather for a date range and return aggregate prediction and daily predictions."""

        target_dates = pd.date_range(start=date_start, end=date_end, freq="D")
        daily_predictions = [
            self._predict_single_day(target_timestamp.date(), target_lat, target_lon)
            for target_timestamp in target_dates
        ]

        pred_temp = np.array([prediction.pred_temp for prediction in daily_predictions], dtype=float)
        predicted_min = np.array([prediction.pred_min_temp for prediction in daily_predictions], dtype=float)
        predicted_max = np.array([prediction.pred_max_temp for prediction in daily_predictions], dtype=float)
        precip_prob = np.array([prediction.pred_precip_prob for prediction in daily_predictions], dtype=float)
        rain_prob = np.array([prediction.pred_rain_prob for prediction in daily_predictions], dtype=float)
        snow_prob = np.array([prediction.pred_snow_prob for prediction in daily_predictions], dtype=float)
        avg_distances = np.array([prediction.avg_distance_km for prediction in daily_predictions], dtype=float)

        return AggregatePrediction(
            date_start=date_start.date(),
            date_end=date_end.date(),
            target_lat=target_lat,
            target_lon=target_lon,
            daily_predictions=daily_predictions,
            pred_temp=float(np.mean(pred_temp)),
            pred_min_temp=float(np.mean(predicted_min)),
            pred_max_temp=float(np.mean(predicted_max)),
            pred_precip_prob=float(np.mean(precip_prob)),
            pred_rain_prob=float(np.mean(rain_prob)),
            pred_snow_prob=float(np.mean(snow_prob)),
            range_precip_prob=aggregate_range_probability(precip_prob),
            range_rain_prob=aggregate_range_probability(rain_prob),
            range_snow_prob=aggregate_range_probability(snow_prob),
            num_days=len(daily_predictions),
            num_neighbours_used=daily_predictions[0].num_neighbours_used,
            avg_distance_km=float(np.mean(avg_distances)),
        )

    def predict_for_inputs(
        self,
        target_lat: float,
        target_lon: float,
        date_start: datetime,
        date_end: datetime,
    ) -> Tuple[AggregatePrediction, list[Prediction]]:
        """Train if needed, then return both the aggregate prediction and daily predictions."""
        if not self._is_fitted:
            self.fit()

        aggregate_prediction = self.predict(
            target_lat=target_lat,
            target_lon=target_lon,
            date_start=date_start,
            date_end=date_end,
        )
        return aggregate_prediction, aggregate_prediction.daily_predictions


def run_prediction_request(
    target_lat: float,
    target_lon: float,
    date_start: datetime,
    date_end: datetime,
    db_host: str = "host.docker.internal",
    db_name: str = "postgres",
    db_user: str = "postgres",
    db_password: str = "postgres",
    n_neighbours: int = 400,
    day_scale_km: float = 15.0,
    max_training_rows: int = 250000,
    day_bucket_count: int = 24,
    spatial_bucket_degrees: float = 1.0,
) -> Tuple[AggregatePrediction, list[Prediction]]:
    """Endpoint for running weather predictions."""
    model = WeatherPredictionModelV3(
        db_host=db_host,
        db_name=db_name,
        db_user=db_user,
        db_password=db_password,
        n_neighbours=n_neighbours,
        day_scale_km=day_scale_km,
        max_training_rows=max_training_rows,
        day_bucket_count=day_bucket_count,
        spatial_bucket_degrees=spatial_bucket_degrees,
    )
    return model.predict_for_inputs(
        target_lat=target_lat,
        target_lon=target_lon,
        date_start=date_start,
        date_end=date_end,
    )

