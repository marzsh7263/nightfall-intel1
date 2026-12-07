import asyncio, socket, ssl
from datetime import datetime, timezone
import httpx
import dns.resolver

async def dns_lookup(domain: str):
    def resolve():
        output = {}
        for record in ("A", "AAAA", "MX", "NS", "TXT"):
            try:
                answers = dns.resolver.resolve(domain, record, lifetime=4)
                output[record] = [str(x) for x in answers][:20]
            except Exception:
                output[record] = []
        return output
    return await asyncio.to_thread(resolve)

async def rdap_lookup(domain: str):
    url = f"https://rdap.org/domain/{domain}"
    try:
        async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
            response = await client.get(url, headers={"Accept": "application/rdap+json"})
            if response.status_code == 404:
                return {"available": False, "message": "No RDAP record returned"}
            response.raise_for_status()
            data = response.json()
        events = [{"action": e.get("eventAction"), "date": e.get("eventDate")}
                  for e in data.get("events", [])]
        return {
            "available": True,
            "handle": data.get("handle"),
            "status": data.get("status", []),
            "events": events,
            "nameservers": [n.get("ldhName") for n in data.get("nameservers", [])],
            "source": url
        }
    except Exception as exc:
        return {"available": False, "message": f"RDAP lookup unavailable: {type(exc).__name__}"}

async def tls_lookup(domain: str):
    def inspect():
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as secure:
                cert = secure.getpeercert()
                return {
                    "valid": True,
                    "subject": cert.get("subject"),
                    "issuer": cert.get("issuer"),
                    "not_after": cert.get("notAfter"),
                    "tls_version": secure.version()
                }
    try:
        return await asyncio.to_thread(inspect)
    except Exception as exc:
        return {"valid": False, "message": f"TLS inspection unavailable: {type(exc).__name__}"}

async def header_lookup(domain: str):
    url = f"https://{domain}"
    wanted = ["strict-transport-security", "content-security-policy",
              "x-content-type-options", "referrer-policy",
              "permissions-policy", "x-frame-options"]
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            response = await client.get(url, headers={"User-Agent": "NightfallIntel/1.0"})
        headers = {k: response.headers.get(k) for k in wanted}
        return {"status_code": response.status_code, "final_url": str(response.url),
                "security_headers": headers}
    except Exception as exc:
        return {"message": f"Header inspection unavailable: {type(exc).__name__}"}

async def domain_report(domain: str):
    dns, rdap, tls, headers = await asyncio.gather(
        dns_lookup(domain), rdap_lookup(domain), tls_lookup(domain), header_lookup(domain)
    )
    return {
        "domain": domain,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "dns": dns, "rdap": rdap, "tls": tls, "http": headers,
        "notice": "Informational checks only; not a penetration test or security certification."
    }
