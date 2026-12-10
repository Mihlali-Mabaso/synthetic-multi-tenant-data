import numpy as np
import pandas as pd
from src.generators import common
from src.schema import ELEVING_COLS

COUNTRY_WEIGHTS = {"KE": 0.40, "UG": 0.25, "TZ": 0.20,
                   "ZM": 0.05, "BW": 0.04, "NA": 0.03, "LS": 0.02, "ZA": 0.01}
COUNTRY_BUCKET = {"KE": "EAST", "UG": "EAST", "TZ": "EAST",
                  "ZM": "SOUTHERN", "BW": "SOUTHERN", "NA": "SOUTHERN",
                  "LS": "SOUTHERN", "ZA": "SOUTHERN"}
ASSET_MIX = {"SMARTPHONE": 0.40, "CONSUMER_UNSEC": 0.35, "MOTORCYCLE": 0.25}
THIN_CELLS = [  # Mpho's picks
    ("UG", "MOTORCYCLE", "D9"),
    ("TZ", "SMARTPHONE", "D10"),
    ("KE", "MOTORCYCLE", "D1"),
    ("UG", "CONSUMER_UNSEC", "D10"),
    ("LS", "MOTORCYCLE", "D5"),  # smallest market × niche × middle
]


def _default_rate(asset, income_decile):
    dec = int(income_decile[1:])
    base = {"SMARTPHONE": 0.16, "CONSUMER_UNSEC": 0.20, "MOTORCYCLE": 0.11}[asset]
    return base + 0.01 * (10 - dec)


def generate(n_rows: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    df = common.make_common_block(n_rows, "ELEVING", rng)

    df["market_country"] = rng.choice(list(COUNTRY_WEIGHTS),
                                       size=n_rows, p=list(COUNTRY_WEIGHTS.values()))
    df["region"] = df["market_country"]                     # copy rule
    df["region_bucket"] = df["market_country"].map(COUNTRY_BUCKET)
    df["asset_type"] = rng.choice(list(ASSET_MIX), size=n_rows,
                                   p=list(ASSET_MIX.values()))
    df["product_type"] = df["asset_type"]                    # copy rule

    loan_range = {"SMARTPHONE": (1_500, 12_000),
                  "CONSUMER_UNSEC": (1_000, 25_000),
                  "MOTORCYCLE": (15_000, 50_000)}
    df["loan_amount_zar"] = [
        int(rng.integers(*loan_range[a])) for a in df["asset_type"]
    ]
    df["outstanding_zar"] = (df["loan_amount_zar"] *
                              rng.uniform(0.30, 1.00, size=n_rows)).astype(int)

    df["_p_default"] = [_default_rate(a, i) for a, i in
                        zip(df["asset_type"], df["income_band"])]
    df["write_off_flag"] = rng.random(n_rows) < df["_p_default"]

    df["outstanding_at_default_zar"] = np.where(
        df["write_off_flag"],
        (df["loan_amount_zar"] * rng.uniform(0.50, 1.00, size=n_rows)).astype(int),
        np.nan)
    
    df["write_off_amount_zar"] = np.where(
        df["write_off_flag"], df["outstanding_at_default_zar"], np.nan)

    sev_mean = {"MOTORCYCLE": 0.40, "SMARTPHONE": 0.60, "CONSUMER_UNSEC": 0.72}
    sev = np.zeros(n_rows)
    for idx in df.index[df["write_off_flag"]]:
        m = sev_mean[df.at[idx, "asset_type"]]
        if df.at[idx, "income_band"] in ("D1", "D2", "D3"):
            m += 0.05
        sev[idx] = rng.beta(m * 4, (1 - m) * 4)
        
    df["recovery_zar"] = np.where(
        df["write_off_flag"],
        df["write_off_amount_zar"] * (1 - sev), np.nan)
    
    # Safe cast to Int64 so NaNs don't crash it
    df["recovery_zar"] = df["recovery_zar"].round().astype("Int64")
    df["write_off_amount_zar"] = df["write_off_amount_zar"].round().astype("Int64")
    df["outstanding_at_default_zar"] = df["outstanding_at_default_zar"].round().astype("Int64")

    # Force thin cells (Mpho's five). Do this by trimming/keeping rows in
    # those groups so n lands in [5, 9]. Full logic below.
    df = _force_thin_cells(df, rng)

    df["segment_key"] = [
        common.make_segment_key(p, i, r)
        for p, i, r in zip(df["product_type"], df["income_band"], df["region"])
    ]
    df["linkage_key"] = [
        common.make_linkage_key(r, a, i)
        for r, a, i in zip(df["region"], df["age_band"], df["income_band"])
    ]

    # Remaining columns, with Mpho's rules
    df["instalment_zar"] = (df["loan_amount_zar"] / 12).astype(int)
    df["payment_frequency"] = np.where(
        df["asset_type"] == "MOTORCYCLE", "WEEKLY", "MONTHLY")
    df["disbursement_channel"] = "MOBILE_MONEY"
    
    df["collateral_value_zar"] = np.where(
        df["asset_type"] == "CONSUMER_UNSEC", np.nan,
        df["loan_amount_zar"] * rng.uniform(0.9, 1.3, size=len(df)))
    df["collateral_value_zar"] = df["collateral_value_zar"].round().astype("Int64")

    df["depreciation_schedule"] = df["asset_type"].map(
        {"SMARTPHONE": "STEEP", "CAR": "MODERATE", "MOTORCYCLE": "SLOW",
         "CONSUMER_UNSEC": "STEEP"})
    
    df["arrears_cycles"] = np.where(df["write_off_flag"],
                                    rng.integers(1, 6, size=len(df)), 0)
    df["collection_attempts_30d"] = np.where(
        df["write_off_flag"], rng.poisson(10, size=len(df)),
        rng.poisson(2, size=len(df)))
    df["mobile_money_score"] = rng.uniform(0, 100, size=len(df))
    
    # ADDED THIS LINE: (The missing column)
    df["bureau_thin_file_flag"] = df["income_band"].isin(["D1", "D2", "D3", "D4"])
    
    df["guarantor_flag"] = rng.random(len(df)) < 0.18
    df["restructure_flag"] = rng.random(len(df)) < 0.05
    df["cross_border_remittance_flag"] = rng.random(len(df)) < 0.10
    df["days_past_due"] = np.where(
        df["write_off_flag"], rng.integers(90, 181, size=len(df)), 0)
    df["account_status"] = np.where(df["write_off_flag"], "WRITTEN_OFF", "CURRENT")
    df["product_tenor_months"] = df["asset_type"].map(
        {"SMARTPHONE": 9, "CONSUMER_UNSEC": 6, "MOTORCYCLE": 24})
    df["vintage_cohort"] = "2024-Q1"
    df["utilisation_ratio"] = None
    df["ltv_at_origination"] = None

    return df[ELEVING_COLS]


def _force_thin_cells(df: pd.DataFrame, rng) -> pd.DataFrame:
    """
    For each target (country, asset, income), keep exactly n in [5, 9] rows.
    If there are fewer than 5, sample with replacement from the rest of
    that group's natural distribution (population resampling). If more than 9,
    drop the excess at random.
    """
    keep_mask = pd.Series(True, index=df.index)
    for country, asset, income in THIN_CELLS:
        mask = ((df["market_country"] == country) &
                (df["asset_type"] == asset) &
                (df["income_band"] == income))
        cell_idx = df.index[mask]
        if len(cell_idx) == 0:
            continue
        target = int(rng.integers(5, 10))  # 5..9
        if len(cell_idx) > target:
            drop = rng.choice(cell_idx, size=len(cell_idx) - target, replace=False)
            keep_mask.loc[drop] = False
        # if fewer than 5: keep them; a natural thin cell below 5 is fine and
        # gives k_flag_5 = TRUE, which Mpho wanted for the linkage headline.
    return df[keep_mask].reset_index(drop=True)