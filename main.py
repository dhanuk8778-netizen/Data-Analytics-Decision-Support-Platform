from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import io

from .services.data_processor import process_csv
from .models.schemas import DashboardResponse

app = FastAPI(title="Customer Intelligence Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Serve frontend static files ──────────────────────────────
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/api/upload", response_model=DashboardResponse)
async def upload_file(file: UploadFile = File(...)):
    # Validate file extension
    filename = file.filename or ""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are accepted.")

    # Read with size limit
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds 10 MB limit.")

    try:
        if ext == ".csv":
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
    except Exception:
        raise HTTPException(status_code=400, detail="Failed to parse file. Ensure it is a valid CSV or Excel file.")

    required_columns = {
        "customer_name", "customer_phone", "date", "time",
        "order_id", "order_items", "order_value", "total_bill",
        "order_channel", "category", "food_cost",
    }
    df_cols = {c.strip().lower().replace(" ", "_") for c in df.columns}
    missing = required_columns - df_cols
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {', '.join(sorted(missing))}",
        )

    try:
        result = process_csv(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing data: {str(e)}")

    return result


@app.get("/health")
async def health():
    return {"status": "ok"}


# ── Serve frontend ───────────────────────────────────────────
# Static assets (css/, js/) served under their own paths
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Return index.html for any non-API route (SPA catch-all)."""
    return FileResponse(FRONTEND_DIR / "index.html")
