from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.models import SearchRequest, UsernameRequest, DomainRequest, ExposureRequest
from app.services.search import public_search
from app.services.domain import domain_report
from app.services.exposure import domain_exposure
from app.services.image_meta import inspect_image

app = FastAPI(title="Nightfall Intel API", version="1.0.0",
              description="Privacy-conscious public-information research API")

origins = [x.strip() for x in settings.frontend_origins.split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware, allow_origins=origins, allow_credentials=False,
    allow_methods=["GET", "POST"], allow_headers=["Content-Type"]
)

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "Nightfall Intel", "version": "1.0.0"}

@app.post("/api/search")
async def search(request: SearchRequest):
    try:
        result = await public_search(request.query, request.count)
        return {"checked_at": datetime.now(timezone.utc).isoformat(), **result}
    except Exception as exc:
        raise HTTPException(502, f"Search provider error: {type(exc).__name__}")

@app.post("/api/username")
async def username_search(request: UsernameRequest):
    if not request.consent_confirmed:
        raise HTTPException(400, "Confirm you have authorization to research this username.")
    query = f'"{request.username}"'
    try:
        result = await public_search(query, request.count)
        return {
            "username": request.username,
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "notice": "Results are public search-engine matches, not proof of account ownership or identity.",
            **result
        }
    except Exception as exc:
        raise HTTPException(502, f"Search provider error: {type(exc).__name__}")

@app.post("/api/domain")
async def domain(request: DomainRequest):
    try:
        return await domain_report(request.domain)
    except Exception as exc:
        raise HTTPException(502, f"Domain analysis failed: {type(exc).__name__}")

@app.post("/api/exposure")
async def exposure(request: ExposureRequest):
    if not request.authorization_confirmed:
        raise HTTPException(400, "Confirm that you own or administer this domain.")
    try:
        return {"domain": request.domain, **await domain_exposure(request.domain)}
    except Exception as exc:
        raise HTTPException(502, f"Exposure provider error: {type(exc).__name__}")

@app.post("/api/image-metadata")
async def image_metadata(file: UploadFile = File(...)):
    content_type = file.content_type or ""
    if not content_type.startswith("image/"):
        raise HTTPException(415, "Upload an image file.")
    data = await file.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Image exceeds 8 MB.")
    try:
        return inspect_image(data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    finally:
        await file.close()
