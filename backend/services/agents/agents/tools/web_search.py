"""Web search tools — Tavily API."""

import os

import httpx

from agents.base import Tool


class SearchWebTool(Tool):
    name = "search_web"
    description = "Search the web for information"
    parameters = {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Search query"}},
        "required": ["query"],
    }

    def execute(self, query: str, **kwargs) -> dict:
        api_key = os.getenv("TAVILY_API_KEY", "")
        if not api_key:
            return {"error": "Tavily API key not configured", "query": query}
        resp = httpx.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": 5},
            timeout=15,
        )
        if resp.status_code != 200:
            return {"error": f"Search API error: {resp.status_code}"}
        data = resp.json()
        results = [
            {"title": r["title"], "url": r["url"], "content": r["content"][:200]} for r in data.get("results", [])
        ]
        return {"query": query, "results": results}


class ScrapeUrlTool(Tool):
    name = "scrape_url"
    description = "Fetch content from a URL"
    parameters = {
        "type": "object",
        "properties": {"url": {"type": "string", "description": "URL to fetch"}},
        "required": ["url"],
    }

    def execute(self, url: str, **kwargs) -> dict:
        try:
            resp = httpx.get(url, timeout=10, follow_redirects=True)
            text = resp.text[:2000]
            return {"url": url, "content": text, "status": resp.status_code}
        except Exception as e:
            return {"url": url, "error": str(e)}


TOOLS = [SearchWebTool(), ScrapeUrlTool()]


if __name__ == "__main__":
    print("=== Web Search ===")
    print(SearchWebTool().execute(query="Python programming"))
    print("\n=== Scrape URL ===")
    print(ScrapeUrlTool().execute(url="https://httpbin.org/get"))
