import os
import random

import numpy as np
import pandas as pd


def seed_everything(seed: int) -> None:
    """Seed Python, NumPy and pandas so both machines produce identical data."""
    random.seed(seed)
    np.random.seed(seed)


def write_csv(df: pd.DataFrame, path: str, index: bool = False) -> None:
    """
    Write a DataFrame to CSV.

    - If `path` ends with `.csv`, write the file directly.
    - Otherwise treat `path` as a directory and write `<basename>.csv` inside it.
      The filename is derived from the directory name so that
      `data/tenant_sb/` -> `data/tenant_sb/tenant_sb.csv`.
    - Creates parent directories if they do not exist.
    """
    if path.endswith(".csv"):
        out_path = path
    else:
        os.makedirs(path, exist_ok=True)
        name = os.path.basename(os.path.normpath(path))
        out_path = os.path.join(path, f"{name}.csv")

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    df.to_csv(out_path, index=index)