import pandas as pd
from src.schema import DIAGNOSTICS_COLS

def compute(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("segment_key").size().reset_index(name="n")
    out["k_flag_5"] = out["n"] < 5
    out["k_flag_12"] = out["n"] < 12
    return out[DIAGNOSTICS_COLS]