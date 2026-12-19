# InsightAI
**Turn Your Business Data Into Intelligent Decisions.**

A full-stack academic/business-intelligence project with a React + TypeScript frontend and FastAPI + Pandas backend.

## Features
- Upload CSV, XLSX and XLS datasets with validation.
- Synthetic retail demo dataset.
- Dataset profiling, missing-value and duplicate checks.
- KPI dashboard and data explorer.
- Natural-language-style deterministic analytics assistant (no fabricated calculations).
- Automatic chart-ready analytics data.
- Data cleaning preview and cleaned CSV export.
- Basic revenue forecasting when sufficient dated data exists.
- Configurable external AI provider placeholder (backend-only; basic analytics works without an API key).

## Project structure
```text
InsightAI/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── analytics.py
│   │   ├── storage.py
│   │   └── schemas.py
│   ├── tests/
│   │   └── test_analytics.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── .gitignore
└── README.md
```

## Run locally

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
API: http://localhost:8000  
API docs: http://localhost:8000/docs

### 2. Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

## Notes
- Uploaded files are stored under `backend/data/uploads/` and processed as tabular datasets.
- PDF/DOCX/TXT document chat and OCR are not implemented in this starter; the UI and architecture can be extended.
- AI chat uses deterministic, dataset-grounded calculations. Configure a provider only after implementing and validating the provider adapter.
- Forecasting is a simple linear trend baseline, not a guarantee. It is disabled when there is insufficient dated data.
- Demo data is synthetic and clearly identified as such.
