from typing import Union, List
from model_v3 import run_prediction_request
from datetime import datetime

from fastapi import FastAPI, HttpException
from sqlalchemy import create_engine,text

app = FastAPI()
db_url = "postgresql+psycopg://postgres:postgres@localhost:5432/postgres"
engine = create_engine(db_url,echo=True)



# SAMPLE: http://localhost:8000/historical?startDate=2025-11-11&endDate=2025-12-12&tLat=43.54&tLon=-80.25&limit=125   
@app.get("/historical")
def get_historical(
    startDate: str,
    endDate: str,
    tLat: float,
    tLon: float,
    limit: int = 100): # limit defaults to 100 here, but that's just a placeholder for whatever you want to put in JS.
    

    with engine.begin() as conn:
        # Creates a table with the names of stations, when they last sent data, and their coordinates.
        conn.execute(text("CREATE TABLE IF NOT EXISTS station_locations AS SELECT DISTINCT ON (station_name) longitude_x, latitude_y, station_name, date_time FROM weather_data ORDER BY station_name,date_time DESC;"))

        # Selects by name the closest(ish) station to the target coordinates - cannot give exact distance, only the magnitude is relevant
        result = conn.execute(text("""SELECT station_name,
            (longitude_x - :tLong)*(longitude_x - :tLong) + (latitude_y - :tLat)*(latitude_y - :tLat) AS distance
            FROM station_locations
            WHERE date_time >= :startRange
            ORDER BY distance
            LIMIT 1;"""), 
            {"tLong": tLon,"tLat": tLat, "startRange":startDate})
        # Selects station based on parameters.
        results = ( conn.execute(text("""SELECT station_name,date_time, min_temp_c, max_temp_c, total_precip_mm FROM weather_data 
            WHERE station_name = :station
            AND date_time BETWEEN :startRange AND :endRange LIMIT :limit"""), 
            {"station": result.one().station_name,"startRange":startDate,"endRange":endDate,"limit":limit}))
        table = results.mappings().all()
        return table #returns as JSON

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

    agg_pred_dict = agg_prediction.to_dict

    prediction_results = {
        aggregate_prediction: agg_pred_dict
        daily_predictions: agg_pred_dict["daily_predictions"]
    }

    return prediction_results

def validate_prediction_request(target_lat, atrget_lon, date_start, date_end):

    if not target_lat:
        raise HttpException(status_code = 400, detail = "missing target latitude")
    if not target_lon:
        raise HttpException(status_code = 400, detail = "missing target longitude")
    if not date_start:
        raise HttpException(status_code = 400, detail = "missing start date")
    if not date_end:
        raise HttpException(status_code = 400, detail = "missing end date")