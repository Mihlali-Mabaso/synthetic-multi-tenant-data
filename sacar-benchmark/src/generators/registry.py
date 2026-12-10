import numpy as np
import pandas as pd
from src.schema import REGISTRY_COLS
from src.generators import common


def generate(n_rows: int, seed: int, sb: pd.DataFrame,
             eleving: pd.DataFrame, thin_cells: list) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    # Base registry — sample region/age/income from SB's distribution
    regions = rng.choice(common.SA_PROVINCES, size=n_rows,
                         p=common.PROVINCE_WEIGHTS)
    ages = rng.choice(common.AGE_BANDS, size=n_rows)
    incomes = rng.choice(common.INCOME_DECILES, size=n_rows)

    df = pd.DataFrame({
        "ext_id": [f"X-{i:07d}" for i in range(n_rows)],
        "region": regions,
        "age_band": ages,
        "income_band": incomes,
        "product_hint": rng.choice(common.PRODUCT_TYPES_SB, size=n_rows),
        "household_size": rng.integers(1, 15, size=n_rows),
        "dwelling_type": "FORMAL",
        "surname_token": "ABC",
        "phone_prefix": rng.choice(["082", "083", "084", "060", "071"], size=n_rows),
        "employer_category": rng.choice(
            ["FORMAL", "INFORMAL", "GRANT", "SELF", "UNEMP"], size=n_rows),
        "list_source": "BUREAU_MKT",
        "list_vintage": pd.Timestamp("2026-01-01"),
        "registry_income_precision": "BANDED",
    })

    # 30% NULL product_hint
    nulls = rng.choice(df.index, size=int(0.30 * n_rows), replace=False)
    df.loc[nulls, "product_hint"] = None

    # 12.5% adjacent-band noise on age/income
    n_noise = int(0.125 * n_rows)
    noise_idx = rng.choice(df.index, size=n_noise, replace=False)
    for idx in noise_idx:
        if rng.random() < 0.5:
            df.at[idx, "age_band"] = rng.choice(common.AGE_BANDS)
        else:
            df.at[idx, "income_band"] = rng.choice(common.INCOME_DECILES)

    # Overlap rows: for each thin cell, insert matching rows.
    # The thin cell is (market_country, asset_type, income_band).
    overlap_rows = []
    for cell in thin_cells:
        country, asset, income = cell
        n_overlap = int(rng.integers(1, 3))  # 1-2 rows per cell
        for _ in range(n_overlap):
            overlap_rows.append({
                "ext_id": f"XO-{len(overlap_rows):05d}",
                "region": country,
                "age_band": rng.choice(common.AGE_BANDS),
                "income_band": income,
                "product_hint": asset,
                "household_size": int(rng.integers(1, 15)),
                "dwelling_type": "FORMAL",
                "surname_token": "XYZ",
                "phone_prefix": "070",
                "employer_category": "INFORMAL",
                "list_source": "CENSUS_FRAME",
                "list_vintage": pd.Timestamp("2026-03-01"),
                "registry_income_precision": "BANDED",
            })
    if overlap_rows:
        df = pd.concat([df, pd.DataFrame(overlap_rows)], ignore_index=True)

    return df[REGISTRY_COLS]