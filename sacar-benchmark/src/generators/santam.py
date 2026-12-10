import numpy as np
import pandas as pd
from src.schema import SANTAM_COLS

PENETRATION = {"HOME_LOAN": 0.30, "VEHICLE_FIN": 0.20,
               "PERSONAL_LOAN": 0.15, "CREDIT_CARD": 0.15}
COVER_BY_PRODUCT = {"HOME_LOAN": "CREDIT_SHORTFALL",
                    "VEHICLE_FIN": "CREDIT_SHORTFALL",
                    "PERSONAL_LOAN": "CREDIT_LIFE",
                    "CREDIT_CARD": "CREDIT_LIFE"}


def generate(n_rows: int, seed: int, sb: pd.DataFrame) -> pd.DataFrame:
    """
    Rows are constructed BY SAMPLING SB ROWS. Every identity field
    (region, region_bucket, age_band, income_band, segment_key, linkage_key,
    obs_month, product_type, vintage_cohort, product_tenor_months) is COPIED
    from the linked SB row — not generated.
    """
    rng = np.random.default_rng(seed)

    # 1. Draw linked SB rows with the agreed penetration weights
    sb = sb.copy()
    sb["_w"] = sb["product_type"].map(PENETRATION).fillna(0.15)
    probs = sb["_w"].values / sb["_w"].sum()
    linked = sb.sample(n=n_rows, replace=True, weights=probs,
                       random_state=seed).reset_index(drop=True)

    # 2. Copy every segment/identity field directly from the linked row
    df = pd.DataFrame({
        "record_id": [f"SN-{i:07d}" for i in range(n_rows)],
        "tenant_id": "SANTAM",
        "region": linked["region"].values,               # copy
        "region_bucket": linked["region_bucket"].values, # copy (SOUTHERN)
        "age_band": linked["age_band"].values,           # copy
        "income_band": linked["income_band"].values,     # copy
        "product_type": linked["product_type"].values,   # copy
        "segment_key": linked["segment_key"].values,     # copy
        "linkage_key": linked["linkage_key"].values,     # copy
        "obs_month": linked["obs_month"].values,         # copy
        "exposure_months": linked["exposure_months"].values,
        "account_status": linked["account_status"].values,
        "days_past_due": linked["days_past_due"].values,
        "product_tenor_months": linked["product_tenor_months"].values,
        "vintage_cohort": linked["vintage_cohort"].values,
        "data_source_system": "CLAIMS_ADMIN",
        "linked_account_id": linked["record_id"].values,  # FK to SB
        "cover_type": linked["product_type"].map(COVER_BY_PRODUCT).values,
    })

    # 3. Now generate Santam-specific columns
    df["sum_insured_zar"] = (linked["current_balance_zar"] * 0.95).astype(int)
    premium_rate = {"HOME_LOAN": 0.010, "VEHICLE_FIN": 0.020,
                    "PERSONAL_LOAN": 0.025, "CREDIT_CARD": 0.025}
    df["premium_zar"] = (df["sum_insured_zar"] *
                         df["product_type"].map(premium_rate)).astype(int)

    # Claim frequency with D1-D3 uplift
    freq = 0.08 + np.where(df["income_band"].isin(["D1", "D2", "D3"]), 0.03, 0)
    df["claim_notified_flag"] = rng.random(n_rows) < freq

    df["claim_notified_date"] = np.where(
        df["claim_notified_flag"], pd.Timestamp("2026-03-01"), pd.NaT)

    

    # Loss ratio: segment-level target 0.58 mean, D1-D3 +0.06
    lr = np.where(df["income_band"].isin(["D1", "D2", "D3"]), 0.64, 0.58)
    earned_premium = df["premium_zar"] * df["exposure_months"] / 12
    df["claims_incurred_zar"] = (earned_premium * lr).astype(int)

    # Split into paid / outstanding / IBNR with the agreed proportions
        # Split into paid / outstanding / IBNR with the agreed proportions
    df["net_claims_paid_after_recoveries_zar"] = (df["claims_incurred_zar"] * 0.62).astype(int)
    df["claims_outstanding_zar"] = (df["claims_incurred_zar"] * 0.28).astype(int)
    # Force IBNR to be the exact remainder so the accounting identity holds
    df["ibnr_zar"] = (df["claims_incurred_zar"] 
                      - df["net_claims_paid_after_recoveries_zar"] 
                      - df["claims_outstanding_zar"])
    df["loss_ratio"] = np.where(earned_premium > 0,
                                 df["claims_incurred_zar"] / earned_premium, 0.0)
    df["expense_ratio"] = 0.18
    df["commission_ratio"] = 0.12

    df["reinsurance_recovery_zar"] = 0
    df["claim_development_month"] = np.where(df["claim_notified_flag"],
                                              rng.integers(0, 36, size=n_rows), None)
    df["underwriting_year"] = 2024
    df["declined_flag"] = rng.random(n_rows) < 0.045
    df["exclusion_reason"] = np.where(
        df["declined_flag"],
        rng.choice(["LAPSE", "NON_DISCLOSURE", "EXCLUDED_EVENT"],
                   size=n_rows), None)
    df["policy_lapse_flag"] = rng.random(n_rows) < 0.10

    return df[SANTAM_COLS]