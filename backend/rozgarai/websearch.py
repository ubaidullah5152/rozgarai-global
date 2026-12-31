"""Live web search through Tavily. Standard library only."""
import json
import os
from urllib import request, error

def web_search(query: str) -> dict:
    key = os.getenv("TAVILY_API_KEY", "")
    if not key:
        return {"error": "TAVILY_API_KEY is not set in .env"}
    req = request.Request(
        "https://api.tavily.com/search",
        data=json.dumps({"query": query[:300], "max_results": 5, "search_depth": "basic"}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with request.urlopen(req, timeout=30) as res:
            data = json.load(res)
    except error.HTTPError as exc:
        return {"error": f"Tavily returned {exc.code}. Check the key and your credits."}
    except (error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"error": f"Could not reach Tavily: {exc}"}
    return {"results": [{"title": r.get("title"), "url": r.get("url"), "text": (r.get("content") or "")[:500]}
                        for r in data.get("results", [])]}
