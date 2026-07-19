"""
Readiness Feature Engineering
Nhiệm vụ: Tính Subjective Composite Score từ 4 thang điểm riêng lẻ.
Không chứa rolling windows hay thresholds.
"""
import pandas as pd


def build_readiness_features(df_readiness: pd.DataFrame) -> pd.DataFrame:
    """
    Tính subjective_score (4–20 range) từ các thành phần.
    Chỉ assign score khi tất cả 4 thành phần đều có giá trị (không partial sum).
    """
    if df_readiness.empty:
        return pd.DataFrame()

    df = df_readiness.copy().sort_values("date")

    # Subjective Composite Score: 4 items × max 5 = 20 tổng
    subj_cols = ["sleep_quality", "muscle_soreness", "stress_level", "motivation_level"]
    existing  = [c for c in subj_cols if c in df.columns]
    if existing:
        df["subjective_score"] = (
            df[existing].sum(axis=1)
            .where(df[existing].notna().all(axis=1))
        )

    return df