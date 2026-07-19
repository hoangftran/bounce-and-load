"""
Orchestrator cho Statistics layer.
Thứ tự: baselines trước → z-scores dùng baselines → percentiles độc lập.
"""
import pandas as pd
from .baselines import compute_baselines
from .standardized import compute_zscores
from .rank import rolling_percentile_shifted
from ..config import HRV_BASELINE_WINDOW, CMJ_BASELINE_WINDOW


def compute_all_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline thống kê theo thứ tự phụ thuộc:
    1. Baselines (rolling mean) → cần cho comparisons.py sau này
    2. Z-scores (chuẩn hóa vs baseline)
    3. Percentile ranks (vị trí trong phân phối lịch sử)
    """
    if df.empty:
        return df

    df = compute_baselines(df)     # phải chạy trước
    df = compute_zscores(df)
    df = _compute_percentiles(df)  # private, chỉ gọi từ đây

    return df


def _compute_percentiles(df: pd.DataFrame) -> pd.DataFrame:
    """Compute percentile ranks cho các metrics chính."""
    if "rmssd" in df.columns:
        df["hrv_percentile"] = rolling_percentile_shifted(
            df["rmssd"],
            window=HRV_BASELINE_WINDOW,
            min_periods=max(HRV_BASELINE_WINDOW // 2, 7),
        )
    if "cmj_best" in df.columns:
        df["cmj_percentile"] = rolling_percentile_shifted(
            df["cmj_best"],
            window=CMJ_BASELINE_WINDOW,
            min_periods=3,
        )
    if "subjective_score" in df.columns:
        df["subj_percentile"] = rolling_percentile_shifted(
            df["subjective_score"],
            window=14,
            min_periods=7,
        )
    return df