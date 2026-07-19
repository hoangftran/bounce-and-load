"""
Layer 5: Comparisons
Nhiệm vụ: Tính Delta và Deviation phụ thuộc vào rolling baselines từ Statistics layer.
Layer này phải chạy SAU analytics.statistics — không thể đảo thứ tự.

Ví dụ dependency:
  cmj_delta_7d  phụ thuộc  cmj_baseline_7d  (từ statistics/baselines.py)
  hrv_delta_30d phụ thuộc  hrv_baseline_30d (từ statistics/baselines.py)

Positive delta = above baseline, Negative delta = below baseline.
Không chứa thresholds hay interpretation.
"""
import pandas as pd


def compute_comparisons(df: pd.DataFrame) -> pd.DataFrame:
    """Tính tất cả chỉ số so sánh sau khi baselines đã được tính."""
    if df.empty:
        return df

    # CMJ Delta vs 7-day Baseline
    if "cmj_best" in df.columns and "cmj_baseline_7d" in df.columns:
        df["cmj_delta_7d"] = (
            (df["cmj_best"] - df["cmj_baseline_7d"])
            / df["cmj_baseline_7d"]
        ).where(df["cmj_baseline_7d"] > 0)

    # HRV Delta vs 30-day Baseline
    if "rmssd" in df.columns and "hrv_baseline_30d" in df.columns:
        df["hrv_delta_30d"] = (
            (df["rmssd"] - df["hrv_baseline_30d"])
            / df["hrv_baseline_30d"]
        ).where(df["hrv_baseline_30d"] > 0)

    # Subjective Delta vs 14-day Baseline
    if "subjective_score" in df.columns and "subj_baseline_14d" in df.columns:
        df["subj_delta_14d"] = (
            (df["subjective_score"] - df["subj_baseline_14d"])
            / df["subj_baseline_14d"]
        ).where(df["subj_baseline_14d"] > 0)

    return df