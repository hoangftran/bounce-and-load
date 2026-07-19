"""
Percentile Rank Computations
Nhiệm vụ: Tính vị trí của giá trị hôm nay trong phân phối lịch sử.
Nguyên tắc: so sánh hôm nay với [window] ngày TRƯỚC ĐÓ (không bao gồm hôm nay).
Nhất quán với shift(1) của z-score và baselines.
"""
import pandas as pd
from scipy.stats import percentileofscore


def rolling_percentile_shifted(
    series: pd.Series,
    window: int,
    min_periods: int,
) -> pd.Series:
    """
    Tính percentile rank của giá trị hôm nay so với [window] ngày trước đó.
    Kết quả: 0.0 → thấp nhất lịch sử, 1.0 → cao nhất lịch sử.
    Trả về NaN khi chưa đủ min_periods ngày lịch sử.
    """
    result = pd.Series(index=series.index, dtype=float)

    for i in range(len(series)):
        current_val = series.iloc[i]
        if pd.isna(current_val):
            continue

        # Lịch sử: [window] ngày trước i, không bao gồm i
        start_idx = max(0, i - window)
        history   = series.iloc[start_idx:i].dropna()

        if len(history) >= min_periods:
            result.iloc[i] = percentileofscore(history, current_val) / 100.0

    return result