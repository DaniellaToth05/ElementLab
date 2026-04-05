from pprint import pprint
from typing import Dict

import numpy as np
from sklearn.metrics import accuracy_score, mean_absolute_error, mean_squared_error, r2_score

from model_v3 import WeatherPredictionModelV3

def evaluate_model_v3(evaluation_fraction: float = 0.2) -> Dict[str, float]:
    """Evaluation script for V3 weather model."""
    model = WeatherPredictionModelV3()
    df = model.fetch_weather_data()
    training_df = model._prepare_training_dataframe(df).sort_values("date_time").reset_index(drop=True)
    if len(training_df) < 100:
        raise ValueError("Should have at least 100 rows for evaluation.")

    split_index = int(len(training_df) * (1.0 - evaluation_fraction))
    split_index = max(1, min(split_index, len(training_df) - 1))

    train_df = training_df.iloc[:split_index].copy()
    test_df = training_df.iloc[split_index:].copy()

    model.fit(train_df)

    test_features, _ = model._build_feature_matrix(test_df)
    temp_true = test_df[["mean_temp_c", "min_temp_c", "max_temp_c"]].to_numpy(dtype=float)
    temp_pred = model.temperature_model.predict(test_features)

    precip_true = (test_df["total_precip_mm"].to_numpy(dtype=float) > 0.0).astype(int)
    rain_true = (test_df["total_rain_mm"].to_numpy(dtype=float) > 0.0).astype(int)
    snow_true = (test_df["total_snow_cm"].to_numpy(dtype=float) > 0.0).astype(int)

    precip_pred = model.precipitation_model.predict(test_features)
    rain_pred = model.rain_model.predict(test_features)
    snow_pred = model.snow_model.predict(test_features)

    return {
        "temp_mae": float(mean_absolute_error(temp_true[:, 0], temp_pred[:, 0])),
        "temp_rmse": float(np.sqrt(mean_squared_error(temp_true[:, 0], temp_pred[:, 0]))),
        "temp_r2": float(r2_score(temp_true[:, 0], temp_pred[:, 0])),
        "min_temp_mae": float(mean_absolute_error(temp_true[:, 1], temp_pred[:, 1])),
        "max_temp_mae": float(mean_absolute_error(temp_true[:, 2], temp_pred[:, 2])),
        "precip_accuracy": float(accuracy_score(precip_true, precip_pred)),
        "rain_accuracy": float(accuracy_score(rain_true, rain_pred)),
        "snow_accuracy": float(accuracy_score(snow_true, snow_pred)),
        "num_train_rows": len(train_df),
        "num_test_rows": len(test_df),
    }


if __name__ == "__main__":
    pprint(evaluate_model_v3())
