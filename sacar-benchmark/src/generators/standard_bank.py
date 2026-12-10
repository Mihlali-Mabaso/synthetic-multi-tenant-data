import numpy as np
import pandas as pd
from src.generators import common
from src.schema import SB_COLS


def _default_rate(product_type, income_decile):
    """Mpho's gradient. Base at D10 ~2%, +1.2-1.5 pp/decile unsecured, etc."""
    dec = int(income_decile[1:])
    step = {"PERSONAL_LOAN": 1.35, "CREDIT_CARD": 1.35,
            "VEHICLE_FIN": 0.85, "HOME_LOAN": 0.40}[product_type]
    return 0.02 + step * (10 - dec) / 100


def _severity_mean(product_type, income_band):
    base = {"HOME_LOAN": 0.175, "VEHICLE_FIN": 0.375,
            "PERSONAL_LOAN": 0.65, "CREDIT_CARD": 0.775}[product_type]
    if income_band in ("D1", "D2", "D3"):
        base += 0.05
    return base


def _draw_severity(mean, n, rng, kappa=4.0):
    """Beta with given mean and concentration kappa (Mpho's choice)."""
    a = mean * kappa
    b = (1 - mean) * kappa
    return rng.beta(a, b, size=n)


def generate(n_rows: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    df = common.make_common_block(n_rows, "SB", rng)

    # Product mix — Mpho's implied mix: home 30%, vehicle 25%, personal 30%, card 15%
    df["product_type"] = rng.choice(
        ["PERSONAL_LOAN", "HOME_LOAN", "VEHICLE_FIN", "CREDIT_CARD"],
        size=n_rows, p=[0.30, 0.30, 0.25, 0.15])

    # Limits and tenor per product (Mpho's ranges)
    def limit_for(row):
        p = row["product_type"]
        if p == "PERSONAL_LOAN":
            return int(rng.lognormal(mean=np.log(40_000), sigma=0.7))
        if p == "HOME_LOAN":
            return int(rng.lognormal(mean=np.log(1_200_000), sigma=0.6))
        if p == "VEHICLE_FIN":
            return int(rng.lognormal(mean=np.log(350_000), sigma=0.6))
        return int(rng.lognormal(mean=np.log(50_000), sigma=0.6))

    df["credit_limit_zar"] = df.apply(limit_for, axis=1)
    df["secured_flag"] = df["product_type"].isin(["HOME_LOAN", "VEHICLE_FIN"])

    tenor = {"PERSONAL_LOAN": (12, 72), "HOME_LOAN": (180, 360),
             "VEHICLE_FIN": (36, 72), "CREDIT_CARD": (None, None)}
    df["product_tenor_months"] = [
        None if tenor[p][0] is None else int(rng.integers(*tenor[p]))
        for p in df["product_type"]
    ]

    # Default flag with product×income gradient
    df["_p_default"] = [
        _default_rate(p, i) for p, i in zip(df["product_type"], df["income_band"])
    ]
    df["_is_defaulted"] = rng.random(n_rows) < df["_p_default"]
    # 55% of defaults become WRITTEN_OFF (Mpho: 50-60%)
    df["_is_written_off"] = df["_is_defaulted"] & (rng.random(n_rows) < 0.55)

    # Status and DPD
    def status(row):
        if row["_is_written_off"]:
            return "WRITTEN_OFF"
        if row["_is_defaulted"]:
            return "DEFAULTED"
        return "CURRENT"
    df["account_status"] = df.apply(status, axis=1)
    df["days_past_due"] = np.where(
        df["account_status"] == "CURRENT", 0,
        rng.integers(90, 361, size=n_rows))

    # Balances
    util = rng.beta(2.0, 3.6, size=n_rows)  # mean ~0.35
    df["current_balance_zar"] = np.where(
        df["account_status"] == "WRITTEN_OFF", 0,
        (df["credit_limit_zar"] * util).astype(int))
    df["balance_at_default_zar"] = np.where(
        df["_is_defaulted"],
        (df["credit_limit_zar"] * rng.uniform(0.60, 1.00, size=n_rows)).astype(int),
        None)

    # Severity on written-off rows only — Beta(κ=4), mean per product×income
    sev = np.zeros(n_rows)
    for idx in df.index[df["_is_written_off"]]:
        m = _severity_mean(df.at[idx, "product_type"], df.at[idx, "income_band"])
        sev[idx] = _draw_severity(m, 1, rng)[0]
        df["written_off_zar"] = np.where(
        df["_is_written_off"], df["balance_at_default_zar"], np.nan)
    df["recovery_zar"] = np.where(
        df["_is_written_off"], df["written_off_zar"] * (1 - sev), np.nan)
       
    
    df["recovery_zar"] = df["recovery_zar"].round().astype("Int64")
    # Keys
    df["segment_key"] = [
        common.make_segment_key(p, i, r)
        for p, i, r in zip(df["product_type"], df["income_band"], df["region"])
    ]
    df["linkage_key"] = [
        common.make_linkage_key(r, a, i)
        for r, a, i in zip(df["region"], df["age_band"], df["income_band"])
    ]

    # Stub columns filled with plausible defaults where Mpho has not fixed a value
    df["instalment_zar"] = (df["current_balance_zar"] / 24).astype(int)
    df["overdue_balance_zar"] = 0
    df["months_in_arrears"] = 0
    df["utilisation_ratio"] = (df["current_balance_zar"] /
                               df["credit_limit_zar"].replace(0, 1)).clip(0, 1.5)
    df["ltv_at_origination"] = np.where(df["secured_flag"],
                                         rng.uniform(0.60, 1.00, size=n_rows), None)
    df["dti_ratio"] = rng.uniform(0.10, 0.60, size=n_rows)
    df["bureau_enquiries_3m"] = rng.poisson(1.2, size=n_rows)
    df["delinquency_migration"] = "STABLE"
    df["restructure_count"] = 0
    df["cure_count_12m"] = 0
    df["term_remaining_months"] = df["product_tenor_months"]
    df["interest_rate_pct"] = 15.0
    df["nca_affordability_assessed"] = True
    df["vintage_cohort"] = "2024-Q1"

    return df[SB_COLS]