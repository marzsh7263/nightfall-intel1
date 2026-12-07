import httpx
from app.config import settings

BRAVE_URL = "https://api.search.brave.com/res/v1/web/search"

async def public_search(query: str, count: int = 10):
    if not settings.brave_search_api_key:
        return {
            "configured": False,
            "message": "Add BRAVE_SEARCH_API_KEY to backend environment to enable live public web search.",
            "results": []
        }
    headers = {"Accept": "application/json", "X-Subscription-Token": settings.brave_search_api_key}
    params = {"q": query, "count": count, "safesearch": "moderate"}
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        response = await client.get(BRAVE_URL, headers=headers, params=params)
        response.raise_for_status()
        payload = response.json()
    results = []
    for item in payload.get("web", {}).get("results", []):
        results.append({
            "title": item.get("title", "Untitled"),
            "url": item.get("url"),
            "description": item.get("description", ""),
            "source": "Brave Search"
        })
    return {"configured": True, "results": results}
