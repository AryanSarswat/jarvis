"""Calorie tracking tools — Nutritionix API."""

import os
from datetime import datetime, timezone

import httpx

from agents.base import Tool

_daily_log: list[dict] = []


class LogFoodTool(Tool):
    name = "log_food"
    description = "Log a food item with nutritional info"
    parameters = {
        "type": "object",
        "properties": {"description": {"type": "string", "description": "Food description (e.g., '2 eggs and toast')"}},
        "required": ["description"],
    }

    def execute(self, description: str, **kwargs) -> dict:
        app_id = os.getenv("NUTRITIONIX_APP_ID", "")
        api_key = os.getenv("NUTRITIONIX_API_KEY", "")

        if app_id and api_key:
            resp = httpx.post(
                "https://trackapi.nutritionix.com/v2/natural/nutrients",
                json={"query": description},
                headers={"x-app-id": app_id, "x-app-key": api_key},
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                foods = data.get("foods", [])
                total_cal = sum(f.get("nf_calories", 0) for f in foods)
                entry = {
                    "description": description,
                    "calories": total_cal,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "details": [{"name": f["food_name"], "calories": f["nf_calories"]} for f in foods],
                }
                _daily_log.append(entry)
                return {"logged": entry}

        # Fallback without API
        entry = {"description": description, "calories": "unknown", "timestamp": datetime.now(timezone.utc).isoformat()}
        _daily_log.append(entry)
        return {"logged": entry, "note": "Nutritionix API not configured, calories not calculated"}


class GetDailySummaryTool(Tool):
    name = "get_daily_summary"
    description = "Get today's calorie summary"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        today_entries = [e for e in _daily_log if e["timestamp"].startswith(today)]
        total = sum(e["calories"] for e in today_entries if isinstance(e["calories"], (int, float)))
        return {"date": today, "entries": today_entries, "total_calories": total}


class SearchFoodTool(Tool):
    name = "search_food"
    description = "Search for food nutritional information"
    parameters = {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Food to search for"}},
        "required": ["query"],
    }

    def execute(self, query: str, **kwargs) -> dict:
        app_id = os.getenv("NUTRITIONIX_APP_ID", "")
        api_key = os.getenv("NUTRITIONIX_API_KEY", "")
        if not app_id or not api_key:
            return {"error": "Nutritionix API not configured", "query": query}
        resp = httpx.get(
            "https://trackapi.nutritionix.com/v2/search/instant",
            params={"query": query},
            headers={"x-app-id": app_id, "x-app-key": api_key},
            timeout=10,
        )
        if resp.status_code != 200:
            return {"error": f"API error: {resp.status_code}"}
        data = resp.json()
        results = [{"name": f["food_name"], "serving": f.get("serving_unit", "")} for f in data.get("common", [])[:5]]
        return {"query": query, "results": results}


TOOLS = [LogFoodTool(), GetDailySummaryTool(), SearchFoodTool()]


if __name__ == "__main__":
    print("=== Log Food ===")
    print(LogFoodTool().execute(description="2 eggs and toast"))
    print("\n=== Daily Summary ===")
    print(GetDailySummaryTool().execute())
    print("\n=== Search Food ===")
    print(SearchFoodTool().execute(query="apple"))
