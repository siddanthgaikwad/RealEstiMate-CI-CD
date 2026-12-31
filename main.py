import logging
import math
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="RealEstiMate")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def _load_model():
    """Load this repository's own model files.

    joblib.load of a .pkl executes pickle code: only ever load the model
    files committed with this project, never an untrusted pickle.
    Returns (model, model_columns); both None if loading fails, so the app
    still starts and can report the failure instead of crashing at import.
    """
    try:
        model = joblib.load(BASE_DIR / "decision_tree_model.pkl")
        model_columns = joblib.load(BASE_DIR / "model_columns.pkl")
    except Exception:
        logger.exception("Failed to load prediction model files")
        return None, None
    return model, model_columns


model, model_columns = _load_model()


@app.get("/health")
async def health():
    if model is None or model_columns is None:
        return JSONResponse(
            status_code=503,
            content={"success": False, "status": "degraded", "model_loaded": False},
        )
    return {"success": True, "status": "ok", "model_loaded": True}


@app.get("/", response_class=HTMLResponse)
async def form_get(request: Request):
    return templates.TemplateResponse(request, "form.html", {"prediction": None, "error": None})


@app.post("/predict", response_class=HTMLResponse)
async def predict(
    request: Request,
    POSTED_BY: Literal["Owner", "Dealer", "Builder"] = Form(...),
    UNDER_CONSTRUCTION: int = Form(..., ge=0, le=1),
    RERA: int = Form(..., ge=0, le=1),
    BHK_NO: int = Form(..., ge=1, le=20),
    BHK_OR_RK: Literal["BHK", "RK"] = Form(...),
    SQUARE_FT: float = Form(..., gt=0, le=100000),
    READY_TO_MOVE: int = Form(..., ge=0, le=1),
    RESALE: int = Form(..., ge=0, le=1),
    LONGITUDE: float = Form(..., ge=-180, le=180),
    LATITUDE: float = Form(..., ge=-90, le=90),
):
    if model is None or model_columns is None:
        return templates.TemplateResponse(
            request,
            "form.html",
            {
                "prediction": None,
                "error": "The prediction model is currently unavailable. Please try again later.",
            },
            status_code=503,
        )
    try:
        input_df = pd.DataFrame([{
            "POSTED_BY": POSTED_BY,
            "UNDER_CONSTRUCTION": UNDER_CONSTRUCTION,
            "RERA": RERA,
            "BHK_NO.": BHK_NO,
            "BHK_OR_RK": BHK_OR_RK,
            "SQUARE_FT": SQUARE_FT,
            "READY_TO_MOVE": READY_TO_MOVE,
            "RESALE": RESALE,
            "LONGITUDE": LONGITUDE,
            "LATITUDE": LATITUDE,
        }])
        # Do not use drop_first=True on a single row: it would drop the only
        # POSTED_BY/BHK_OR_RK dummy column and silently ignore those inputs.
        input_df = pd.get_dummies(input_df, drop_first=False)
        input_df = input_df.reindex(columns=model_columns, fill_value=0)
        prediction = float(model.predict(input_df)[0])
        if not math.isfinite(prediction):
            raise ValueError("Model returned a non-finite prediction")
    except Exception:
        logger.exception("Prediction failed")
        return templates.TemplateResponse(
            request,
            "form.html",
            {
                "prediction": None,
                "error": "Could not generate an estimate for those details. Please check the inputs and try again.",
            },
            status_code=500,
        )
    return templates.TemplateResponse(request, "form.html", {
        "prediction": f"Estimated Price: ₹{prediction:,.2f} Lakhs",
        "error": None,
    })
