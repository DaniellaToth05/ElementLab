from typing import Union, List
from model_v3 import run_prediction_request
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine,text

app = FastAPI()
db_url = "postgresql+psycopg://postgres:postgres@localhost:5432/postgres"
engine = create_engine(db_url,echo=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4173", "http://localhost:5173", "http://127.0.0.1:4173", "http://127.0.0.1:5173"],  # your frontend's origin
    allow_methods=["GET"],
    allow_headers=["*"],
)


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


# SAMPLE: http://127.0.0.1:8000/predict-weather/?target_lat=43.5433&target_lon=-80.2456&date_start=2026-05-01&date_end=2026-06-01
@app.get("/predict-weather/")
def predict_weather(
    target_lat: float, 
    target_lon: float, 
    date_start: datetime, 
    date_end: datetime
):
    print("Starting ML request...")

    (agg_prediction, _) = run_prediction_request(
        target_lat = target_lat, 
        target_lon = target_lon, 
        date_start = date_start, 
        date_end = date_end
    )

    return agg_prediction

@app.get("/map-data/")
def get_map_data(
    date: str
):
    print("get")

    with engine.begin() as conn:
        results = conn.execute(text("""
            SELECT longitude_x,latitude_y,max_temp_c,min_temp_c,mean_temp_c,total_precip_mm,station_name FROM weather_data
            WHERE date_time = :date
            """),
            {"date": date}
        )

        return results.mappings().all()
        