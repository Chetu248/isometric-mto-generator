# Isometric Drawing → Automated Material Take Off Generator

A full-stack application that turns an isometric piping drawing (PNG, JPG, or PDF) into a structured, validated **Material Take Off (MTO)** using Gemini Vision — with a guaranteed, clearly-labelled **mock mode** when no API key is configured, so the app is always demoable and never crashes.

```
Frontend (Next.js 15)  →  FastAPI Backend  →  Gemini Vision (or Mock)  →  Validated MTO  →  CSV Export
```

---

## Table of Contents

- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Setup](#setup)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
- [Pipeline Explanation](#pipeline-explanation)
- [Mock Mode](#mock-mode)
- [Project Structure](#project-structure)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)

---

## Architecture

```
┌─────────────┐      multipart/form-data      ┌──────────────────────┐
│  Frontend   │ ─────────────────────────────▶ │   POST /api/extract  │
│  (Next.js)  │                                 │   (FastAPI router)   │
└─────────────┘                                 └──────────┬────────────┘
      ▲                                                     │
      │                                          1. file_service
      │                                             — validate upload, save to local storage
      │                                          2. pdf_service (if PDF)
      │                                             — render first page to PNG (PyMuPDF)
      │                                          3. gemini_service
      │                                             — call Gemini Vision, or fall back to
      │                                               mock_service on any failure/no key
      │                                          4. Pydantic validation (app/models)
      │                                          5. postprocess_service
      │                                             — normalize units/categories,
      │                                               derive gaskets/bolt sets,
      │                                               compute summary totals
      │                                          6. csv_service — cache CSV export
      │                                                     │
      └──────────────── JSON (ExtractResponse) ◀────────────┘
              │
              ▼
   Drawing Preview (left) + Summary Cards (right) + MTO Table (below)
              │
              ▼
   [Export CSV]  →  GET /api/export/csv?file_id=...
```

Every stage is wrapped so failures degrade gracefully — a corrupt PDF, a missing API key, a malformed Gemini response, or an unparseable row never crashes the endpoint. Worst case, the pipeline falls back to mock mode and returns a complete, clearly-labelled result.

---

## Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js 15 (App Router) + TypeScript + TailwindCSS | Modern, fast to build, strong typing across the stack |
| Backend | FastAPI + Pydantic | Async, auto-generated Swagger docs, native validation |
| AI | Gemini Vision (`gemini-2.0-flash`, via `google-genai`) | Native multimodal image input, structured JSON output |
| PDF handling | PyMuPDF | No external system dependency (unlike `pdf2image`/poppler) |
| Storage | Local filesystem + browser `localStorage` | No database required per spec |

---

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18.18+ (Next.js 15 requirement)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # optional — see Environment Variables below
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`. Interactive API docs (Swagger) at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install

cp .env.local.example .env.local   # optional, defaults to localhost:8000
npm run dev
```

Frontend runs at `http://localhost:3000`.

### Running without any setup

The app works immediately with **zero configuration**: skip the `.env` files entirely. The backend will run in mock mode automatically, and the frontend will point at `localhost:8000` by default.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | *(unset)* | Google Gemini API key. Unset, empty, or a placeholder value forces mock mode. |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model used for extraction. |
| `GEMINI_TIMEOUT_SECONDS` | `45` | Max time to wait for a Gemini response before falling back to mock mode. |
| `MAX_UPLOAD_SIZE_MB` | `20` | Maximum accepted upload size. |

### Frontend (`frontend/.env.local`)

| Variable | Default | Description |
|---|---|---|
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000` | Base URL of the FastAPI backend. |

---

## API Reference

Full interactive documentation is auto-generated by FastAPI at `/docs` (Swagger) and `/redoc`.

### `POST /api/extract`
Accepts a PNG, JPG, or PDF isometric drawing (`multipart/form-data`, field name `file`). Returns a structured `ExtractResponse` with drawing metadata, MTO items, and a summary — or a structured `ErrorResponse` on failure (never a raw traceback).

### `GET /api/export/csv?file_id=<uuid>`
Downloads the CSV generated during a prior `POST /api/extract` call, identified by the `file_id` returned in that response.

### `GET /api/health`
Returns `{ status, gemini_configured, version }` — used by the frontend header to show live backend/Gemini connectivity status.

---

## Pipeline Explanation

1. **Validate Upload** (`file_service`) — checks extension, soft-checks MIME type, enforces size limit, saves to local storage under a UUID filename.
2. **PDF → Image** (`pdf_service`) — if the upload is a PDF, the first page is rendered to PNG at 200 DPI via PyMuPDF. A corrupt/unreadable PDF degrades to mock mode rather than failing the request.
3. **Gemini Vision** (`gemini_service`) — if a real API key is configured, the image is sent to Gemini with a dedicated extraction prompt (`prompts/extraction_prompt.py`) requesting structured JSON only. Any failure (auth, network, timeout, malformed response) falls back to the mock generator.
4. **Pydantic Validation** (`app/models`) — the raw JSON (from Gemini or mock) is parsed into typed models. Malformed individual fields are repaired with safe defaults rather than rejecting the whole response.
5. **Post-Processing** (`postprocess_service`) — normalizes units (mm/cm/ft → metres), normalizes NPS strings (`DN150` → `6"`), normalizes category wording, and applies the derivation rule: **if flanges exist but gaskets/bolt sets were not explicitly extracted, 1 gasket + 1 bolt set are derived per flange pair.** Computes the six summary totals.
6. **CSV Generation** (`csv_service`) — the final MTO is flattened to CSV and cached to local storage, keyed by `file_id`, ready for instant download via the export endpoint.

---

## Mock Mode

The application is designed to **always work**, even with zero configuration:

- If `GEMINI_API_KEY` is unset, empty, or a placeholder, the backend automatically returns a realistic, clearly-labelled mock MTO instead of calling Gemini.
- If Gemini *is* configured but the call fails for any reason (bad key, network issue, quota exhaustion, malformed response), the backend catches the failure and falls back to mock mode transparently, recording the reason as a warning in the response.
- The frontend always shows an explicit **"Mock Mode"** banner and status pill whenever `mode: "mock"` is returned, so the distinction from a real extraction is never ambiguous.
- Mock data is seeded by `file_id`, so it's deterministic per upload but varies naturally across different uploads — useful for demos.

---

## Project Structure

```
backend/
  app/
    main.py                  # FastAPI app, CORS, global exception handler
    config.py                # Settings, env vars, mock-mode detection
    routers/                 # health.py, extract.py, export.py
    services/                # file, pdf, gemini, mock, postprocess, csv
    models/                  # Pydantic schemas (the API contract)
    prompts/                 # extraction_prompt.py (isolated Gemini prompt)
    utils/                   # file, JSON-repair, unit normalization helpers
  requirements.txt
  .env.example

frontend/
  src/
    app/                     # page.tsx, layout.tsx, globals.css
    components/
      upload/                # DropzoneUploader
      states/                # Empty, Loading, Error, Success states
      preview/                # DrawingPreview
      summary/                # SummaryCards, SummaryCard
      mto/                    # MTOTable, MTOTableRow, ConfidenceBadge, CsvExportButton
      layout/                 # Header, MockModeBanner
    hooks/
      useExtract.ts           # Core upload/extraction state machine
    lib/
      api.ts                  # Backend API client
      types.ts                 # TypeScript types mirroring Pydantic models
      formatters.ts             # Display formatting helpers
  tailwind.config.ts
  package.json
  .env.local.example
```

---

## Design Decisions & Trade-offs

This project prioritizes a reliable end-to-end extraction pipeline over maximizing raw extraction accuracy.

### Why Gemini Vision?

Instead of building a custom OCR + computer vision pipeline, I chose Gemini Vision because piping isometrics contain a mixture of engineering symbols, structured tables, annotations, dimensions and free-form text. A multimodal LLM can reason about these heterogeneous elements simultaneously while returning structured JSON.

### Why Pydantic Validation?

LLM responses are not guaranteed to be perfectly structured. Every extraction is validated against typed Pydantic models before being returned to the frontend. Invalid or missing fields are repaired with safe defaults where possible instead of rejecting the entire extraction.

### Why Mock Mode?

The assignment requires the application to run without API credentials. Therefore, the backend automatically falls back to a deterministic mock generator whenever Gemini is unavailable. This guarantees that evaluators can run the complete application without configuring external services.

### Why Local Storage Instead of a Database?

Since the assessment processes only one uploaded drawing at a time, introducing a database would increase project complexity without improving functionality. Local storage keeps the architecture simple while satisfying the assignment requirements.

### Extraction Accuracy

The current pipeline relies primarily on Gemini Vision's understanding of engineering drawings. It performs well on clean digital isometric drawings with readable title blocks and standard symbols.

Known challenging cases include:

- Dense drawings with overlapping annotations
- Low-resolution scans
- Rotated or skewed drawings
- Hand-drawn isometrics
- Vendor-specific symbols

With additional development time, I would combine OCR, computer vision symbol detection and engineering rule-based validation to improve extraction reliability.

## Limitations

- **Single-page PDFs only** — only the first page of a multi-page PDF is processed.
- **Gasket/bolt-set derivation is an approximation** — it assumes every 2 flanges form 1 bolted joint (`floor(flange_count / 2)`), not a true joint-by-joint read of the drawing.
- **No persistence beyond local storage** — uploads and CSV exports live on the server's local filesystem, not a database; they will not survive a server restart or scale across multiple instances.
- **Confidence scores are model-estimated**, not independently verified against drawing standards or engineering codes.
- **No authentication** — this is a single-user demo/assignment build, not a multi-tenant production system.
- **Mock data is illustrative, not extracted** — mock mode returns a realistic but fixed 6" line template; it does not analyze the actual uploaded drawing content in any way.

## Future Improvements

- Multi-page PDF support (processing every page as a separate isometric).
- A real database (Postgres) for persistent history and multi-user support.
- Confidence-aware human review workflow — let users correct low-confidence rows and feed corrections back for prompt refinement.
- Batch upload and processing of multiple drawings at once.
- Direct comparison against a piping class/spec library to validate extracted material specs.
- Authentication and per-project drawing history.
