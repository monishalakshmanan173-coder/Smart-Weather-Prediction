import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


def get_api_key():
    # First check local .env file
    api_key = os.getenv("OPENWEATHER_KEY")

    if api_key:
        return api_key

    # Then check Streamlit Cloud Secrets
    try:
        import streamlit as st
        api_key = st.secrets.get("OPENWEATHER_KEY")
        if api_key:
            return api_key
    except Exception:
        pass

    return None


def get_weather(city):
    api_key = get_api_key()

    if not api_key:
        return {"error": "API key not found. Check Streamlit Secrets."}

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    try:
        response = requests.get(
            BASE_URL,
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
    api_key = get_api_key()

    if not api_key:
        return {"error": "API key not found. Check Streamlit Secrets."}

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    try:
        response = requests.get(
            FORECAST_URL,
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