"""News tools — NewsAPI."""

import os

import httpx

from agents.base import Tool


class GetHeadlinesTool(Tool):
    name = "get_headlines"
    description = "Get top news headlines"
    parameters = {
        "type": "object",
        "properties": {
            "country": {"type": "string", "description": "Country code", "default": "us"},
            "count": {"type": "integer", "description": "Number of headlines", "default": 5},
        },
        "required": [],
    }

    def execute(self, country: str = "us", count: int = 5, **kwargs) -> dict:
        api_key = os.getenv("NEWSAPI_KEY", "")
        if not api_key:
            return {"error": "NewsAPI key not configured"}
        resp = httpx.get(
            "https://newsapi.org/v2/top-headlines",
            params={"country": country, "pageSize": count, "apiKey": api_key},
            timeout=10,
        )
        if resp.status_code != 200:
            return {"error": f"NewsAPI error: {resp.status_code}"}
        data = resp.json()
        articles = [
            {"title": a["title"], "source": a["source"]["name"], "description": (a.get("description") or "")[:150]}
            for a in data.get("articles", [])[:count]
        ]
        return {"headlines": articles}


class SearchNewsTool(Tool):
    name = "search_news"
    description = "Search news articles by keyword"
    parameters = {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Search query"}},
        "required": ["query"],
    }

    def execute(self, query: str, **kwargs) -> dict:
        api_key = os.getenv("NEWSAPI_KEY", "")
        if not api_key:
            return {"error": "NewsAPI key not configured"}
        resp = httpx.get(
            "https://newsapi.org/v2/everything",
            params={"q": query, "pageSize": 5, "sortBy": "publishedAt", "apiKey": api_key},
            timeout=10,
        )
        if resp.status_code != 200:
            return {"error": f"NewsAPI error: {resp.status_code}"}
        data = resp.json()
        articles = [
            {"title": a["title"], "source": a["source"]["name"], "published": a.get("publishedAt", "")}
            for a in data.get("articles", [])[:5]
        ]
        return {"query": query, "articles": articles}


TOOLS = [GetHeadlinesTool(), SearchNewsTool()]


if __name__ == "__main__":
    print("=== Headlines ===")
    print(GetHeadlinesTool().execute())
    print("\n=== Search News ===")
    print(SearchNewsTool().execute(query="AI"))
