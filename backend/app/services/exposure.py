import httpx
from app.config import settings

async def domain_exposure(domain: str):
    if not settings.hibp_api_key:
        return {"configured": False, "message": "HIBP_API_KEY is not configured.",
                "results": [], "scope": "Verified-domain exposure monitoring only."}
    if not settings.hibp_user_agent:
        return {"configured": False, "message": "HIBP_USER_AGENT is required.", "results": []}
    url = f"https://haveibeenpwned.com/api/v3/breacheddomain/{domain}"
    headers = {
        "hibp-api-key": settings.hibp_api_key,
        "user-agent": settings.hibp_user_agent
    }
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, headers=headers)
    if response.status_code == 404:
        return {"configured": True, "results": [], "message": "No exposed accounts were returned for this verified domain."}
    if response.status_code == 403:
        return {"configured": True, "results": [], "message": "Domain verification or API authorization is required."}
    response.raise_for_status()
    # HIBP's domain endpoint may return account identifiers. Never return them to the UI.
    data = response.json()
    summary = {}
    for account, breaches in data.items():
        for breach in breaches:
            key = breach.get("Name", "Unknown breach")
            summary[key] = summary.get(key, 0) + 1
    return {
        "configured": True,
        "results": [{"breach": name, "affected_account_count": count}
                    for name, count in sorted(summary.items())],
        "notice": "Account identifiers and passwords are deliberately not exposed."
    }
