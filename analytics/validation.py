"""
Layer 1: Data Quality
Nhiệm vụ: Gắn cờ dữ liệu bất thường bằng boolean columns.
Nguyên tắc:
  - KHÔNG bao giờ drop hay modify dữ liệu gốc.
  - Chỉ thêm `_valid` columns để UI layer quyết định cách hiển thị.
  - Thresholds ở đây là physiological plausibility, không phải performance targets.
"""
import pandas as pd


def validate_facts(df: pd.DataFrame, context: str) -> pd.DataFrame:
    """Gắn cờ dữ liệu bất thường. Không drop data, không modify values."""
    if df.empty:
        return df
    df = df.copy()

    if context == "readiness":
        # RMSSD: >250 hoặc <10 gần như chắc chắn là artifact đo sai
        df["rmssd_valid"] = (
            df["rmssd"].between(10, 250) | df["rmssd"].isna()
        )
        # Sleep: không thể > 24h hoặc âm
        df["sleep_valid"] = (
            df["sleep_total_hrs"].between(0, 24) | df["sleep_total_hrs"].isna()
        )
        # Body weight: range hợp lý cho người lớn (25–250 kg)
        df["weight_valid"] = (
            df["body_weight_kg"].between(25, 250) | df["body_weight_kg"].isna()
        )
        # Composite validity flag
        df["readiness_valid"] = (
            df["rmssd_valid"] & df["sleep_valid"] & df["weight_valid"]
        )

    elif context == "cmj":
        # CMJ height: >150 cm là không thể với con người, <10 cm gần như chắc là lỗi
        df["cmj_valid"] = df["height_cm"].between(10, 150)

    return df