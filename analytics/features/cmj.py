"""
CMJ Feature Engineering
Nhiệm vụ: Pivot CMJ long table → wide (best, mean, CV per date).
Chỉ tính features trên các trials đã được Validation đánh dấu hợp lệ.
"""
import pandas as pd


def build_cmj_features(df_cmj: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates per date: cmj_best, cmj_mean, cmj_std, cmj_cv.
    cmj_cv = SD / Mean = intra-session consistency (thấp hơn = nhất quán hơn).
    """
    if df_cmj.empty:
        return pd.DataFrame()

    # Lọc chỉ những trials hợp lệ (nếu validation đã chạy)
    if "cmj_valid" in df_cmj.columns:
        df_valid = df_cmj[df_cmj["cmj_valid"]].copy()
    else:
        df_valid = df_cmj.copy()

    if df_valid.empty:
        return pd.DataFrame()

    # Aggregate per date
    cmj_agg = (
        df_valid.groupby("date")
        .agg(
            cmj_best=("height_cm", "max"),
            cmj_mean=("height_cm", "mean"),
        )
        .reset_index()
    )

    # Intra-session coefficient of variation
    cmj_std = (
        df_valid.groupby("date")["height_cm"]
        .std(ddof=0)
        .rename("cmj_std")
    )
    cmj_agg = cmj_agg.join(cmj_std, on="date")
    cmj_agg["cmj_cv"] = (cmj_agg["cmj_std"] / cmj_agg["cmj_mean"]).where(
        cmj_agg["cmj_mean"] > 0
    )

    return cmj_agg