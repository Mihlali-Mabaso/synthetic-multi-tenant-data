import hashlib
import numpy as np
import pandas as pd

SA_PROVINCES = ["GP", "KZN", "WC", "EC", "LP", "MP", "NW", "FS", "NC"]
PROVINCE_WEIGHTS = [0.33, 0.15, 0.14, 0.07, 0.07, 0.07, 0.06, 0.06, 0.05]

AGE_BANDS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
INCOME_DECILES = [f"D{i}" for i in range(1, 11)]
PRODUCT_TYPES_SB = ["PERSONAL_LOAN", "HOME_LOAN", "VEHICLE_FIN", "CREDIT_CARD"]


def make_segment_key(product_type: str, income_band: str, region: str) -> str:
    """product_type|income_band|region — Mpho's order."""
    return hashlib.sha256(f"{product_type}|{income_band}|{region}".encode()).hexdigest()[:16]


def make_linkage_key(region: str, age_band: str, income_band: str, salt: str = "sacar") -> str:
    """Salted hash of region|age_band|income_band."""
    return hashlib.sha256(f"{salt}|{region}|{age_band}|{income_band}".encode()).hexdigest()[:16]


def make_common_block(n_rows: int, tenant_id: str, rng: np.random.Generator) -> pd.DataFrame:
    """C-columns for one tenant. Caller sets region/product_type per tenant."""
    if tenant_id == "SB":
        regions = rng.choice(SA_PROVINCES, size=n_rows, p=PROVINCE_WEIGHTS)
        region_buckets = ["SOUTHERN"] * n_rows
        age_weights = [0.08, 0.22, 0.28, 0.22, 0.14, 0.06]
    elif tenant_id == "SANTAM":
        raise ValueError("Santam rows are built from SB rows; do not call this directly.")
    else:  # ELEVING
        regions = None  # set by Eleving generator from market_country
        region_buckets = None
        age_weights = [0.15, 0.35, 0.25, 0.15, 0.08, 0.02]

    age_bands = rng.choice(AGE_BANDS, size=n_rows, p=age_weights)
    income_bands = rng.choice(INCOME_DECILES, size=n_rows)

    df = pd.DataFrame({
        "record_id": [f"{tenant_id}-{i:07d}" for i in range(n_rows)],
        "tenant_id": tenant_id,
        "region": regions,
        "region_bucket": region_buckets,
        "age_band": age_bands,
        "income_band": income_bands,
        "obs_month": pd.Timestamp("2026-06-01"),
        "exposure_months": rng.choice(range(1, 13), size=n_rows,
                                      p=[0.01]*11 + [0.89]),
        "product_tenor_months": None,   # set per tenant
        "vintage_cohort": None,         # derived after obs_month
        "data_source_system": {"SB": "CORE_BANKING",
                               "ELEVING": "LOS"}[tenant_id],
    })
    return df