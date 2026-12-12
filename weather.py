import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city):
    if not API_KEY:
        return {"error": "API key not found. Check your .env file."}

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=10
        )

        if response.status_code == 404:
            return {"error": "City not found. Try another city."}

        if response.status_code == 401:
            return {"error": "Invalid API key or key not activated."}

        response.raise_for_status()

        data = response.json()

        return {
            "city": data.get("name"),
            "country": data.get("sys", {}).get("country"),
            "temperature": data.get("main", {}).get("temp"),
            "feels_like": data.get("main", {}).get("feels_like"),
            "humidity": data.get("main", {}).get("humidity"),
            "description": data.get("weather", [{}])[0].get("description"),
            "wind_speed": data.get("wind", {}).get("speed"),
            "pressure": data.get("main", {}).get("pressure"),
            "visibility": data.get("visibility", 0) / 1000
        }

    except requests.exceptions.RequestException:
        return {"error": "Network error. Check your internet connection."}

def get_forecast(city):
    if not API_KEY:
        return {"error": "API key not found."}

    forecast_url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            forecast_url,
            params=params,
            timeout=10
        )

        if response.status_code == 404:
            return {"error": "City not found."}

        if response.status_code == 401:
            return {"error": "Invalid API key."}

        response.raise_for_status()

        data = response.json()

        return {
            "city": data["city"]["name"],
            "forecast": data["list"]
        }

    except requests.exceptions.RequestException:
        return {"error": "Unable to fetch forecast."}