# Nightfall Intel

A privacy-conscious public-information research platform built with React, Vite and FastAPI.

## Features
- Public web search through the Brave Search API (requires your own API key).
- Consent-based username research: searches public web results for a username the operator is authorized to research. No account login, scraping of private profiles, or identity inference.
- Image metadata inspection using Pillow. The image is processed in memory and not retained.
- Domain intelligence: DNS records, RDAP registration data, TLS certificate details and HTTP security headers.
- Privacy exposure checks: Have I Been Pwned **domain search only**. This requires a verified domain and an API key; it does not search arbitrary people's email addresses or reveal passwords.
- Exportable JSON research reports with source URLs and timestamps.

## Architecture
- `frontend/`: React + Vite single-page application.
- `backend/`: FastAPI API.
- `backend/app/services/`: integrations and analysis logic.

## Run locally

### Backend
Python 3.11+ recommended.

```bash
cd backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend
In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open the Vite URL printed in the terminal (usually http://localhost:5173).

## API keys
- `BRAVE_SEARCH_API_KEY`: optional. Enables real web search and username web research.
- `HIBP_API_KEY`: optional. Enables verified-domain breach exposure checks only.
- `HIBP_USER_AGENT`: contact string required by HIBP API policy.

Do not commit `.env` files or API keys. Configure secrets in your hosting provider.

## Deployment

### Backend on Render
1. Push this repository to GitHub.
2. Create a Render **Web Service** using the repository.
3. Set the root directory to `backend`.
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables:
   - `BRAVE_SEARCH_API_KEY` (optional)
   - `HIBP_API_KEY` (optional)
   - `HIBP_USER_AGENT` (optional)
   - `FRONTEND_ORIGINS` = your deployed frontend origin, e.g. `https://your-app.vercel.app`
7. Deploy and copy the Render service URL.

### Frontend on Vercel
1. Import the same GitHub repository into Vercel.
2. Set Root Directory to `frontend`.
3. Framework preset: Vite.
4. Add `VITE_API_BASE_URL` = your Render backend URL, without a trailing slash.
5. Deploy.

### Streamlit Cloud note
Streamlit Community Cloud does not natively host this React + FastAPI architecture. It can host a separate Streamlit Python app, but that would be a different frontend. Use Vercel + Render for this requested stack.

## Safety and operating limits
- Do not use this application to identify a person from a face, track a private person, access private accounts, or obtain leaked credentials.
- Username search is limited to public search-engine results and should only be used with the subject's consent or other lawful authorization.
- HIBP integration is restricted to domain-level searches for domains you own or are authorized to administer. It never returns passwords.
- Domain intelligence is informational, not a security certification.
- Respect source terms, rate limits, privacy laws and robots/access policies.
