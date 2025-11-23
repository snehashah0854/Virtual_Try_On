# Virtual Try-On AI — Technical Breakdown

## High-Level Architecture

This project implements a conditional image-generation pipeline that takes a product image (URL) and a user's photo, preprocesses both, and produces a try-on result.

Pipeline:

```
[User Input (URL + Photo)] -> [Scraper] -> [Segmentation/Preprocessing] -> [Generative Model] -> [Output]
```

See `Architecture.md` for a Mermaid flowchart representation of the system.

### Embedded Architecture

Below is the same Mermaid flowchart embedded for quick reference:

```mermaid
graph TD
	User[User] -->|Uploads Photo| UI[Streamlit UI]
	User -->|Pastes Link| UI

	UI -->|URL| Scraper[Web Scraper Module]
	Scraper -->|Extracts| ClothImg[Cloth Image]

	UI -->|Photo| UserImg[User Image]

	subgraph "Preprocessing Engine"
		UserImg -->|Removes Background| Seg1[rembg / U-2 Net]
		ClothImg -->|Removes Background| Seg2[rembg / U-2 Net]
		Seg1 --> CleanUser[Clean User Tensor]
		Seg2 --> CleanCloth[Clean Cloth Tensor]
	end

	subgraph "Generative Core"
		CleanUser --> Gemini[Gemini 2.5 / VTON Model]
		CleanCloth --> Gemini
		Prompt["Prompt: 'Person wearing this cloth...'"] --> Gemini
	end

	Gemini -->|Generates| Final[Final Try-On Image]
	Final --> UI
```

## Technical Challenges & Solutions (Interview Talking Points)

- **Challenge A — Wild Data (Web Scraping):**
	- **Problem:** Many e-commerce sites rely on client-side JavaScript; a simple HTTP GET may not reveal product images or structured data.
	- **Solution:** Use `requests` + `BeautifulSoup` for static pages; add headless-browser scraping (e.g., Playwright) for dynamic sites as needed.

- **Challenge B — Signal-to-Noise Ratio (Preprocessing):**
	- **Problem:** User photos with cluttered backgrounds cause the model to blend clothing with the scene rather than focusing on the person.
	- **Solution:** Use semantic segmentation to remove backgrounds (we use `rembg`, which wraps U-2-Net) to create a clean input tensor for the generative model.

- **Challenge C — Identity & Texture Preservation:**
	- **Problem:** Off-the-shelf generative models may "hallucinate" apparel that only approximates the product texture or shape.
	- **Solution:** Use image-conditioned generation (image-to-image / reference-guided prompts). Provide the product image as a constraint and use stronger reconstruction/objective guidance to preserve texture and shape.

## Tech Stack

- **Language:** `Python 3.9+`
- **Backend:** `FastAPI` — modern, async-first Python web framework; faster than Flask, built-in OpenAPI/Swagger UI for automatic docs, and great for wrapping AI services.
- **Frontend:** `React` (TypeScript) + `Vite` — industry-standard SPA stack; TypeScript provides type safety and Vite offers a super-fast dev experience.
- **Design Pattern:** Service-Repository (Simplified) — separate API routes (controllers) from business logic (services) and data access (repositories). This keeps AI logic testable and routes thin.
- **Computer Vision:** `rembg` (U-2-Net) for background removal, `Pillow` for image I/O and manipulation
- **Generative AI:** Google Gemini API (multimodal/image-conditioned models) or a VTON-specific model
- **Scraping:** `requests`, `beautifulsoup4` (upgrade to Playwright/Selenium for JS-heavy sites)

## Files

- `Architecture.md` — system diagram (Mermaid) and flowchart
- `Readme.md` — this document

## Quickstart (Windows PowerShell)

This quickstart covers both the backend (FastAPI) and frontend (React + Vite).

1) Create and activate a Python virtual environment (backend)

```powershell
python -m venv .venv
; .\.venv\Scripts\Activate.ps1
```

2) Install backend dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
# Recommended backend extras:
# pip install fastapi uvicorn[standard] httpx
```

3) Start the FastAPI backend (example)

```powershell
# from project root
uvicorn backend.main:app --reload --port 8000
```

4) Frontend (React + Vite) — scaffold and run

```powershell
# from project root (or a frontend folder)
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm run dev
```

Notes:
- Replace `backend.main:app` with your actual FastAPI app import path.
- If you need Playwright for JS-heavy scraping, run `playwright install` after installing packages.
- The FastAPI app will expose interactive docs at `http://localhost:8000/docs` (Swagger UI).

## Design Pattern: Service-Repository (Simplified)

- **Why:** Separates responsibilities — routes/controllers handle HTTP concerns, services contain AI/business logic (async calls to models, preprocessing), and repositories handle persistence (e.g., image store, caches).
- **Benefits:** Easier testing (mock services/repositories), clearer boundaries for async model calls, and cleaner route handlers.

Example structure (Python):

```
backend/
	main.py        # FastAPI app, route registration
	routes/
		v1/
			tryon.py   # thin controllers (call services)
	services/
		tryon_service.py  # business logic (scraping, preprocessing, AI calls)
	repositories/
		storage.py   # image persistence, caching
```

## Reproducibility

- A `requirements.txt` is included for core dependencies; consider adding a `pyproject.toml` or `conda` environment for deployment-specific setups.

---

If you want, I can also:
- add a minimal `app.py` Streamlit prototype, or
- add a `pyproject.toml` / `requirements-dev.txt` with testing and linting tools.
---

If you'd like, I can also add a `requirements.txt` or convert this README into a one-page README + quickstart with install/run commands.