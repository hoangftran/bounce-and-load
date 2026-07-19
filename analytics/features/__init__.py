"""
Orchestrator cho Feature Engineering layer.
Gọi từng sub-module theo thứ tự và merge kết quả lại.
"""
import pandas as pd
from .readiness import build_readiness_features
from .cmj import build_cmj_features
from .training import build_training_features


def build_all_features(
    df_readiness: pd.DataFrame,
    df_cmj:       pd.DataFrame,
    df_sessions:  pd.DataFrame,
) -> pd.DataFrame:
    """
    Merge tất cả feature sub-modules thành daily feature table.
    daily_readiness làm anchor — các bảng khác join vào theo date.
    """
    if df_readiness.empty:
        return pd.DataFrame()

    # Readiness là anchor của daily feature table
    df = build_readiness_features(df_readiness)

    # CMJ features (optional — chỉ merge nếu có data)
    if not df_cmj.empty:
        cmj_features = build_cmj_features(df_cmj)
        if not cmj_features.empty:
            df = pd.merge(df, cmj_features, on="date", how="left")

    # Training load features (optional)
    if not df_sessions.empty:
        load_features = build_training_features(df_sessions)
        if not load_features.empty:
            df = pd.merge(df, load_features, on="date", how="left")

    # Rest days không có session → load = 0, không phải NaN
    if "session_load" not in df.columns:
        df["session_load"] = 0
    df["session_load"] = df["session_load"].fillna(0)

    return df