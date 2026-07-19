# Single source of truth cho versioning và algorithm parameters.
# Khi thay đổi bất kỳ algorithm nào, bump ANALYTICS_VERSION tại đây.
ANALYTICS_VERSION = "0.1"

# Window sizes — đặt tập trung để A/B test dễ dàng
HRV_BASELINE_WINDOW  = 30   # days
CMJ_BASELINE_WINDOW  = 7    # days
ACUTE_EWMA_ALPHA     = 2/8  # ~7-day EWMA equivalent
CHRONIC_EWMA_ALPHA   = 2/29 # ~28-day EWMA equivalent
CHRONIC_SHIFT_DAYS   = 7    # Uncoupled ACWR: shift chronic 7 ngày
CHRONIC_MIN_PERIODS  = 28   # ACWR = NaN trong 35 ngày đầu (tránh misleading)