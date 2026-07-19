"""
Layer 3: Derived Load Metrics
Nhiệm vụ: Tính các chỉ số phức hợp từ session_load cần nhiều ngày.
  - ACWR (Uncoupled EWMA)
  - Training Monotony (Foster)
  - Strain = Weekly Load × Monotony
  - Weekly Load (7-day rolling sum)
Không chứa CMJ Delta hay HRV Delta — các chỉ số đó phụ thuộc Statistics baselines.
Không chứa thresholds hay conditional interpretation.
"""
import pandas as pd
import numpy as np
from ..config import (
    ACUTE_EWMA_ALPHA,
    CHRONIC_EWMA_ALPHA,
    CHRONIC_SHIFT_DAYS,
    CHRONIC_MIN_PERIODS,
)


def compute_load_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute ACWR, Monotony, Strain from session_load column."""
    if df.empty:
        return df

    # Reindex để fill rest days với session_load = 0
    # Rest day không phải missing data — đó là ngày nghỉ thực sự
    full_idx = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    df = (
        df.set_index("date")
          .reindex(full_idx)
          .rename_axis("date")
          .reset_index()
    )
    df["session_load"] = df["session_load"].fillna(0)

    # 1. ACWR — EWMA Uncoupled (Loại bỏ coupling bias)
    # Acute (~7d): phản ứng nhanh với spike tải trọng
    df["ewma_acute"] = (
        df["session_load"]
        .ewm(alpha=ACUTE_EWMA_ALPHA, adjust=False)
        .mean()
    )
    # Chronic (~28d): shift 7 ngày để tránh acute ảnh hưởng chronic
    # min_periods=28 → ACWR = NaN trong 35 ngày đầu (không mislead)
    shifted = df["session_load"].shift(CHRONIC_SHIFT_DAYS)
    df["ewma_chronic"] = (
        shifted
        .ewm(alpha=CHRONIC_EWMA_ALPHA, adjust=False, min_periods=CHRONIC_MIN_PERIODS)
        .mean()
    )
    df["acwr"] = (
        (df["ewma_acute"] / df["ewma_chronic"])
        .replace([np.inf, -np.inf], np.nan)
    )

    # 2. Foster's Training Monotony & Strain
    # Monotony = mean_7d / sd_7d (dimensionless)
    # Strain = weekly_load × monotony (dimensioned)
    df["weekly_load"]  = df["session_load"].rolling(7, min_periods=7).sum()
    df["load_mean_7d"] = df["session_load"].rolling(7, min_periods=7).mean()
    df["load_sd_7d"]   = df["session_load"].rolling(7, min_periods=7).std(ddof=0)
    df["monotony"] = np.where(
        df["load_sd_7d"] > 0,
        df["load_mean_7d"] / df["load_sd_7d"],
        np.nan  # Undefined khi sd=0, không assign 0 (sẽ gây mislead Strain)
    )
    df["strain"] = df["weekly_load"] * df["monotony"]

    return df