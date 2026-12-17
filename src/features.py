import numpy as np
import pandas as pd

def add_causal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add implied price (RD$/kWh), log transforms, time index, and YoY growth."""
    out = df.copy()

    # 1. RD$ MM / 1 GHh == 1 RD$ / kWh
    out["implied_price_rd_kwh"] = out["billing_rd_mm"] / out['billing_gwh']

    # Log transform
    out['log_gwh'] = np.log(out['billing_gwh'])
    out['log_rd_mm'] = np.log(out['billing_rd_mm'])
    out['log_price'] = np.log(out['implied_price_rd_kwh'])

    # Integer time index
    sorted_dates = sorted(out['date'].unique())
    time_map = {d: i for i, d in enumerate(sorted_dates)}
    out['t'] = out['date'].map(time_map)

    # Flag for the august 2025 reporting/zone restructure
    out['post_restructure_2025'] = (out['date'] >= "2025-08-1").astype(int)

    # Year-over-year percentage change per zone
    out['yoy_gwh_pct'] = out.groupby("zone")['billing_gwh'].pct_change(12) * 100
    out['yoy_price_pct'] = out.groupby('zone')['implied_price_rd_kwh'].pct_change(12) * 100

    return out