"""
Rolling Baseline Computations
Nhiệm vụ: Tính rolling mean baselines cho các metrics cốt lõi.
Tất cả baselines dùng shift(1) để exclude giá trị hôm nay (unbiased estimation).
Baselines này được dùng bởi:
  - standardized.py (để tính z-score)
  - comparisons.py (để tính delta %)
"""
import pandas as pd
from ..config import HRV_BASELINE_WINDOW, CMJ_BASELINE_WINDOW


def compute_baselines(df: pd.DataFrame) -> pd.DataFrame:
    """Rolling mean baselines, tất cả dùng shift(1)."""
    if df.empty:
        return df

    # HRV 30-day baseline (cần ít nhất 14 ngày để có ý nghĩa)
    if "rmssd" in df.columns:
        df["hrv_baseline_30d"] = (
            df["rmssd"]
            .shift(1)
            .rolling(HRV_BASELINE_WINDOW, min_periods=14)
            .mean()
        )

    # CMJ 7-day baseline (cần ít nhất 3 ngày đo)
    if "cmj_best" in df.columns:
        df["cmj_baseline_7d"] = (
            df["cmj_best"]
            .shift(1)
            .rolling(CMJ_BASELINE_WINDOW, min_periods=3)
            .mean()
        )

    # Subjective 14-day baseline
    if "subjective_score" in df.columns:
        df["subj_baseline_14d"] = (
            df["subjective_score"]
            .shift(1)
            .rolling(14, min_periods=7)
            .mean()
        )

    return df