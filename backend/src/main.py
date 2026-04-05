from typing import Union
import backend/experimental/model_v3.py
from datetime import datetime

from fastapi import FastAPI, HttpException

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@app.get("/predict-weather/{target_lat}/{target_lon}/{date_start}/{date_end}")
def predict_weather(
    target_lat: float, 
    target_lon: float, 
    date_start: datetime, 
    date_end: datetime
):

    validate_prediction_request(
        target_lat = target_lat, 
        target_lon = target_lon, 
        date_start = date_start, 
        date_end = date_end
    )

    (agg_prediction, daily_predictions) = run_prediction_request(
        target_lat = target_lat, 
        target_lon = target_lon, 
        date_start = date_start, 
        date_end = date_end
    )

    agg_pred_dict = agg_prediction.to_dict()

    prediction_results = {
        aggregate_prediction: agg_pred_dict,
        daily_predictions: agg_pred_dict["daily_predictions"]
    }

    return prediction_results

def validate_prediction_request(target_lat, target_lon, date_start, date_end):

    if not target_lat:
        raise HttpException(status_code = 400, detail = "missing target latitude")
    if not target_lon:
        raise HttpException(status_code = 400, detail = "missing target longitude")
    if not date_start:
        raise HttpException(status_code = 400, detail = "missing start date")
    if not date_end:
        raise HttpException(status_code = 400, detail = "missing end date")