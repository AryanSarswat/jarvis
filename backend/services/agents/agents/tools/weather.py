"""Weather tools — OpenWeatherMap API."""

import os

import httpx

from agents.base import Tool


class GetCurrentWeatherTool(Tool):
    name = "get_current_weather"
    description = "Get current weather conditions for a location"
    parameters = {
        "type": "object",
        "properties": {"location": {"type": "string", "description": "City name"}},
        "required": ["location"],
    }

    def execute(self, location: str = "New York", **kwargs) -> dict:
        api_key = os.getenv("OPENWEATHERMAP_API_KEY", "")
        if not api_key:
            return {"error": "OpenWeatherMap API key not configured", "location": location, "temperature": "N/A"}
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": location, "appid": api_key, "units": "imperial"}
        resp = httpx.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return {"error": f"API error: {resp.status_code}", "location": location}
        data = resp.json()
        return {
            "location": data.get("name", location),
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
        }


class GetForecastTool(Tool):
    name = "get_forecast"
    description = "Get weather forecast for a location"
    parameters = {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "City name"},
            "days": {"type": "integer", "description": "Number of days", "default": 3},
        },
        "required": ["location"],
    }

    def execute(self, location: str = "New York", days: int = 3, **kwargs) -> dict:
        api_key = os.getenv("OPENWEATHERMAP_API_KEY", "")
        if not api_key:
            return {"error": "OpenWeatherMap API key not configured", "location": location}
        url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {"q": location, "appid": api_key, "units": "imperial", "cnt": days * 8}
        resp = httpx.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return {"error": f"API error: {resp.status_code}"}
        data = resp.json()
        forecasts = []
        for item in data.get("list", [])[: days * 2]:
            forecasts.append(
                {
                    "datetime": item["dt_txt"],
                    "temp": item["main"]["temp"],
                    "description": item["weather"][0]["description"],
                }
            )
        return {"location": location, "forecasts": forecasts}


TOOLS = [GetCurrentWeatherTool(), GetForecastTool()]


if __name__ == "__main__":
    print("=== Current Weather (NYC) ===")
    print(GetCurrentWeatherTool().execute(location="New York"))
    print("\n=== Forecast (NYC, 2 days) ===")
    print(GetForecastTool().execute(location="New York", days=2))
