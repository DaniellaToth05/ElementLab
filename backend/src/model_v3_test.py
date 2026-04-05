from datetime import datetime

from model_v3 import run_prediction_request

def prompt_float(prompt: str) -> float:
    """Prompt until the user enters a valid float."""
    while True:
        raw_value = input(prompt).strip()
        try:
            return float(raw_value)
        except ValueError:
            print("Please enter a valid number.")


def prompt_date(prompt: str) -> datetime:
    """Prompt until the user enters a valid YYYY-MM-DD date."""
    while True:
        raw_value = input(prompt).strip()
        try:
            return datetime.strptime(raw_value, "%Y-%m-%d")
        except ValueError:
            print("Please enter a date in YYYY-MM-DD format.")


def main() -> None:
    """Collect user input, run the V3 weather model, and print results."""
    print("Weather Prediction Test")
    print("Enter the target location and date range.")

    target_lat = prompt_float("Latitude: ")
    target_lon = prompt_float("Longitude: ")
    date_start = prompt_date("Start date (YYYY-MM-DD): ")
    date_end = prompt_date("End date (YYYY-MM-DD): ")

    if date_end < date_start:
        raise ValueError("End date must be on or after start date.")

    # Example location: Guelph
    # Latitude: 43.5433, Longitude: -80.2456
    aggregate_prediction, daily_predictions = run_prediction_request(
        target_lat=target_lat,
        target_lon=target_lon,
        date_start=date_start,
        date_end=date_end,
    )

    print("\n============================================================")
    print(f"Weather Prediction for {aggregate_prediction.date_start} to {aggregate_prediction.date_end}")
    print(f"Location: ({aggregate_prediction.target_lat}, {aggregate_prediction.target_lon})")
    print("============================================================")
    print(f"Average temperature: {aggregate_prediction.pred_temp:.2f}°C")
    print(
        f"Temperature range: {aggregate_prediction.pred_min_temp:.2f}°C "
        f"to {aggregate_prediction.pred_max_temp:.2f}°C"
    )
    print(f"Average daily chance of precipitation: {aggregate_prediction.pred_precip_prob:.2%}")
    print(f"Average daily chance of rain: {aggregate_prediction.pred_rain_prob:.2%}")
    print(f"Average daily chance of snow: {aggregate_prediction.pred_snow_prob:.2%}")
    print(f"Chance of any precipitation in range: {aggregate_prediction.range_precip_prob:.2%}")
    print(f"Chance of any rain in range: {aggregate_prediction.range_rain_prob:.2%}")
    print(f"Chance of any snow in range: {aggregate_prediction.range_snow_prob:.2%}")
    print(f"Neighbours used: {aggregate_prediction.num_neighbours_used}")
    print(f"Average neighbour distance: {aggregate_prediction.avg_distance_km:.1f}km")
    print("--------------------------------------------------------------")

    for prediction in daily_predictions:
        print(
            f"{prediction.target_date}: "
            f"{prediction.pred_min_temp:.2f}°C to {prediction.pred_max_temp:.2f}°C, "
            f"precip={prediction.pred_precip_prob:.2%}, "
            f"rain={prediction.pred_rain_prob:.2%}, "
            f"snow={prediction.pred_snow_prob:.2%}"
        )

    print("============================================================")


if __name__ == "__main__":
    main()
