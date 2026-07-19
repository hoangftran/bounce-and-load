"""
Training Feature Engineering
Nhiệm vụ: Tính session_load = duration_min × sRPE và aggregate theo ngày.
Không chứa rolling windows — đó là nhiệm vụ của Derived layer.
"""
import pandas as pd


def build_training_features(df_sessions: pd.DataFrame) -> pd.DataFrame:
    """
    Tính daily session load (tổng nếu có nhiều session trong ngày).
    session_load (AU) = duration_min × sRPE (Foster's method).
    """
    if df_sessions.empty:
        return pd.DataFrame()

    df = df_sessions.copy()
    df["session_load"] = df["duration_min"] * df["srpe"]

    load_daily = (
        df.groupby("date")["session_load"]
        .sum()
        .reset_index()
    )

    return load_daily