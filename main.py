import os
import asyncio
import secrets
import pytz
from datetime import datetime, date
from typing import Optional, List

import numpy as np
import pandas as pd
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict
from supabase import create_client

from analytics.config import ANALYTICS_VERSION
from analytics.validation import validate_facts
from analytics.features import build_all_features
from analytics.derived import compute_load_metrics
from analytics.statistics import compute_all_statistics
from analytics.comparisons import compute_comparisons

app = FastAPI(title="BBall DSS API", version=ANALYTICS_VERSION)

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"],
)
SECRET = os.environ["WEBHOOK_SECRET"].strip()
TZ     = pytz.timezone("Asia/Ho_Chi_Minh")


# ─── Auth ──────────────────────────────────────────────────────────────────
def auth(key: str):
    if not secrets.compare_digest(key.strip(), SECRET):
        raise HTTPException(status_code=401, detail="Unauthorized")


# ─── Schemas ───────────────────────────────────────────────────────────────
class MorningPayload(BaseModel):
    date_iso:         str
    rmssd:            Optional[float] = None
    sleep_total_hrs:  Optional[float] = None
    body_weight_kg:   Optional[float] = None
    sleep_quality:    Optional[int]   = None
    muscle_soreness:  Optional[int]   = None
    stress_level:     Optional[int]   = None
    motivation_level: Optional[int]   = None
    model_config = ConfigDict(populate_by_name=True)


class CmjTrial(BaseModel):
    date_iso:       str
    trial_number:   int
    height_cm:      float
    flight_time_ms: Optional[float] = None
    velocity_mps:   Optional[float] = None
    rsi_mod:        Optional[float] = None


class SessionPayload(BaseModel):
    date_iso:     str
    domain:       str
    duration_min: int
    srpe:         int
    shot_quality: Optional[int] = None
    note:         Optional[str] = None
    model_config = ConfigDict(populate_by_name=True)


# ─── Date Validation Helper ────────────────────────────────────────────────
def parse_date(date_iso: str) -> str:
    try:
        return datetime.fromisoformat(date_iso).date().isoformat()
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid date: {date_iso}. Use YYYY-MM-DD.",
        )


# ─── Ingestion Endpoints ───────────────────────────────────────────────────
@app.post("/morning-log")
async def morning_log(payload: MorningPayload, x_api_key: str = Header(...)):
    auth(x_api_key)
    date_str = parse_date(payload.date_iso)
    data = {
        k: v
        for k, v in payload.model_dump().items()
        if k != "date_iso" and v is not None
    }
    await asyncio.to_thread(
        lambda: supabase.table("daily_readiness")
                        .upsert({"date": date_str, **data}, on_conflict="date")
                        .execute()
    )
    return {"status": "ok", "date": date_str, "fields": list(data.keys())}


@app.post("/cmj-log")
async def cmj_log(trials: List[CmjTrial], x_api_key: str = Header(...)):
    auth(x_api_key)
    rows = []
    for t in trials:
        date_str = parse_date(t.date_iso)
        row = {
            "date":         date_str,
            "trial_number": t.trial_number,
            "height_cm":    t.height_cm,
        }
        if t.flight_time_ms: row["flight_time_ms"] = t.flight_time_ms
        if t.velocity_mps:   row["velocity_mps"]   = t.velocity_mps
        if t.rsi_mod:        row["rsi_mod"]         = t.rsi_mod
        rows.append(row)
    await asyncio.to_thread(
        lambda: supabase.table("cmj_tests")
                        .upsert(rows, on_conflict="date,trial_number")
                        .execute()
    )
    return {"status": "ok", "trials_written": len(rows)}


@app.post("/session-log")
async def session_log(payload: SessionPayload, x_api_key: str = Header(...)):
    auth(x_api_key)
    date_str = parse_date(payload.date_iso)
    data = {
        k: v
        for k, v in payload.model_dump().items()
        if k != "date_iso" and v is not None
    }
    await asyncio.to_thread(
        lambda: supabase.table("training_sessions")
                        .insert({"date": date_str, **data})
                        .execute()
    )
    load = payload.duration_min * payload.srpe
    return {"status": "ok", "load_au": load}


# ─── Analytics Endpoint ────────────────────────────────────────────────────
@app.get("/dashboard-data")
async def dashboard_data(x_api_key: str = Header(...)):
    auth(x_api_key)

    # Fetch raw facts in parallel
    r, c, s = await asyncio.gather(
        asyncio.to_thread(
            lambda: supabase.table("daily_readiness")
                            .select("*").order("date").execute()
        ),
        asyncio.to_thread(
            lambda: supabase.table("cmj_tests")
                            .select("*").order("date,trial_number").execute()
        ),
        asyncio.to_thread(
            lambda: supabase.table("training_sessions")
                            .select("*").order("date").execute()
        ),
    )

    df_r = pd.DataFrame(r.data)
    df_c = pd.DataFrame(c.data)
    df_s = pd.DataFrame(s.data)

    if df_r.empty:
        return {
            "meta": {
                "engine_version": ANALYTICS_VERSION,
                "generated_at":   datetime.now(TZ).isoformat(),
                "timezone":       "Asia/Ho_Chi_Minh",
                "records_count":  0,
            },
            "timeseries": [],
            "latest":     {},
        }

    # Parse dates
    for df in [df_r, df_c, df_s]:
        if not df.empty and "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])

    # ── Analytics Pipeline v3.2 (5 layers, 1 direction) ──────────────────
    # [1] Validation — gắn cờ, không xóa
    df_r = validate_facts(df_r, "readiness")
    df_c = validate_facts(df_c, "cmj")

    # [2] Features — long → wide, composites
    df = build_all_features(df_r, df_c, df_s)

    # [3] Derived — ACWR, Monotony, Strain (không cần baselines)
    df = compute_load_metrics(df)

    # [4] Statistics — Baselines, Z-scores, Percentiles
    df = compute_all_statistics(df)

    # [5] Comparisons — Delta % (phụ thuộc baselines từ [4])
    df = compute_comparisons(df)

    # Serialize: NaN → None cho JSON
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    records    = df.replace({np.nan: None}).to_dict(orient="records")

    return {
        "meta": {
            "engine_version": ANALYTICS_VERSION,
            "generated_at":   datetime.now(TZ).isoformat(),
            "timezone":       "Asia/Ho_Chi_Minh",
            "records_count":  len(records),
        },
        "timeseries": records,
        "latest":     records[-1] if records else {},
    }


# ─── Health Check ──────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {
        "status":         "ok",
        "engine_version": ANALYTICS_VERSION,
        "date":           date.today().isoformat(),
        "timezone":       "Asia/Ho_Chi_Minh",
    }