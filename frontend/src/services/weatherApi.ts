import axios from 'axios';

export interface Prediction {
  target_date: string;
  day_of_year: number;
  pred_temp: number;
  pred_min_temp: number;
  pred_max_temp: number;
  pred_precip_prob: number;
  pred_rain_prob: number;
  pred_snow_prob: number;
  num_neighbours_used: number;
  avg_distance_km: number;
}

export interface AggregatePrediction {
  date_start: string;
  date_end: string;
  target_lat: number;
  target_lon: number;
  daily_predictions: Prediction[];
  pred_temp: number;
  pred_min_temp: number;
  pred_max_temp: number;
  pred_precip_prob: number;
  pred_rain_prob: number;
  pred_snow_prob: number;
  range_precip_prob: number;
  range_rain_prob: number;
  range_snow_prob: number;
  num_days: number;
  num_neighbours_used: number;
  avg_distance_km: number;
}

export interface WeatherResponse {
  aggregate_prediction: AggregatePrediction;
  daily_predictions: Prediction[];
}

const apiClient = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export const fetchWeather = async (lat: number, lon: number, start: string, end: string): Promise<AggregatePrediction> => {
  const response = await apiClient.get('/predict-weather/', {
    params: {
      target_lat: lat,
      target_lon: lon,
      date_start: start,
      date_end: end,
    }
  });
  return response.data;
};
