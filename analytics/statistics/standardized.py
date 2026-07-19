"""
Z-Score Computations
Nhiệm vụ: Chuẩn hóa giá trị hôm nay so với rolling baseline lịch sử.
Dùng shift(1) nhất quán với baselines.py.
"""
import pandas as pd
from ..config import HRV_BASELINE_WINDOW, CMJ_BASELINE_WINDOW


def rolling_zscore(series: pd.Series, window: int, min_periods: int) -> pd.Series:
    """
    Z-score = (today - historical_mean) / historical_std
    Dùng shift(1) để exclude giá trị hôm nay khỏi baseline (no data leakage).
    """
    baseline = series.shift(1).rolling(window, min_periods=min_periods).mean()
    std      = series.shift(1).rolling(window, min_periods=min_periods).std()
    return ((series - baseline) / std).where(std > 0)


def compute_zscores(df: pd.DataFrame) -> pd.DataFrame:
    """Compute rolling z-scores cho HRV, CMJ, Subjective Score."""
    if df.empty:
        return df

    if "rmssd" in df.columns:
        df["hrv_zscore"] = rolling_zscore(
            df["rmssd"],
            window=HRV_BASELINE_WINDOW,
            min_periods=max(HRV_BASELINE_WINDOW // 2, 7),
        )

    if "cmj_best" in df.columns:
        df["cmj_zscore"] = rolling_zscore(
            df["cmj_best"],
            window=CMJ_BASELINE_WINDOW,
            min_periods=3,
        )

    if "subjective_score" in df.columns:
        df["subj_zscore"] = rolling_zscore(
            df["subjective_score"],
            window=14,
            min_periods=7,
        )

    return df