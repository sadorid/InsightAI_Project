from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import pandas as pd
import io, os
from .storage import add_dataset, get_dataset, get_meta, list_datasets
from .analytics import profile, dashboard, answer_question
from .schemas import AskRequest

app = FastAPI(title="InsightAI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health(): return {"status": "ok", "service": "InsightAI API"}

@app.post("/api/demo")
def demo():
    data = {
      "Order ID": [f"ORD-{i:03d}" for i in range(1, 13)],
      "Date": pd.date_range("2026-01-01", periods=12, freq="MS").strftime("%Y-%m-%d").tolist(),
      "Product": ["Laptop", "Phone", "Tablet", "Laptop", "Phone", "Headphones", "Tablet", "Laptop", "Phone", "Headphones", "Tablet", "Laptop"],
      "Category": ["Electronics"]*12,
      "Customer": ["Asha", "Ravi", "Meera", "Kabir", "Asha", "Dev", "Meera", "Ravi", "Kabir", "Asha", "Dev", "Meera"],
      "Revenue": [75000, 42000, 28000, 81000, 46000, 9000, 30000, 79000, 44000, 11000, 32000, 85000],
      "Profit": [9000, 6000, 4000, 10500, 6500, 1800, 4200, 9800, 6200, 2100, 4500, 11000],
      "Expenses": [5000, 3000, 2000, 5500, 3200, 700, 2100, 5300, 3100, 800, 2200, 5600]
    }
    df = pd.DataFrame(data)
    did = add_dataset(df, "InsightAI Retail Demo (Synthetic)", "synthetic_demo")
    return {"dataset": get_meta(did), "profile": profile(df), "dashboard": dashboard(df)}

@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    name = file.filename or "dataset"
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if ext not in {"csv", "xlsx", "xls"}: raise HTTPException(400, "Supported tabular formats: CSV, XLSX, XLS")
    content = await file.read()
    max_mb = int(os.getenv("MAX_UPLOAD_MB", "20"))
    if len(content) > max_mb * 1024 * 1024: raise HTTPException(413, f"File exceeds {max_mb} MB limit")
    try:
        df = pd.read_csv(io.BytesIO(content)) if ext == "csv" else pd.read_excel(io.BytesIO(content))
        if df.empty or len(df.columns) == 0: raise ValueError("The file contains no tabular data")
        df.columns = [str(c).strip() for c in df.columns]
        did = add_dataset(df, name)
        return {"dataset": get_meta(did), "profile": profile(df), "dashboard": dashboard(df)}
    except Exception as e: raise HTTPException(400, f"Could not process file: {e}")

@app.get("/api/datasets")
def datasets(): return list_datasets()

@app.get("/api/datasets/{dataset_id}")
def dataset_detail(dataset_id: str):
    try:
        df = get_dataset(dataset_id)
        return {"dataset": get_meta(dataset_id), "profile": profile(df), "dashboard": dashboard(df),
                "preview": df.head(100).where(pd.notna(df), None).to_dict(orient="records")}
    except KeyError: raise HTTPException(404, "Dataset not found")

@app.post("/api/ask")
def ask(req: AskRequest):
    if not req.dataset_id: raise HTTPException(400, "Select a dataset first")
    try: df = get_dataset(req.dataset_id)
    except KeyError: raise HTTPException(404, "Dataset not found")
    answer, evidence = answer_question(df, req.question)
    return {"answer": answer, "evidence": evidence, "mode": "basic_analytics"}

@app.get("/api/datasets/{dataset_id}/cleaned.csv")
def cleaned_csv(dataset_id: str):
    try: df = get_dataset(dataset_id).drop_duplicates().copy()
    except KeyError: raise HTTPException(404, "Dataset not found")
    buf = io.StringIO(); df.to_csv(buf, index=False)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
      headers={"Content-Disposition": 'attachment; filename="insightai-cleaned.csv"'})
