import numpy as np

def assert_santam_identity(santam):
    # claims_incurred = paid + Δoutstanding + ΔIBNR (delta is 0 in a cross-section)
    lhs = santam["claims_incurred_zar"]
    rhs = (santam["net_claims_paid_after_recoveries_zar"] + santam["claims_outstanding_zar"] + santam["ibnr_zar"])
    assert (lhs == rhs).all(), "Santam accounting identity fails"


def assert_severity_tolerance_per_segment(df, sev_col, denom_col,
                                          product_col, table_means, kappa=4.0):
    """tol(n) = max(0.03, 2*sd/sqrt(n)); sd = sqrt(m(1-m)/(kappa+1))."""
    for product, m in table_means.items():
        sub = df[(df[product_col] == product) & df[sev_col].notna()]
        for income in sub["income_band"].unique():
            inc = sub[sub["income_band"] == income]
            n = len(inc)
            if n == 0:
                continue
            target = m + (0.05 if income in ("D1", "D2", "D3") else 0)
            sd = np.sqrt(target * (1 - target) / (kappa + 1))
            tol = max(0.03, 2 * sd / np.sqrt(n))
            real = (inc[sev_col] / inc[denom_col]).mean()
            assert abs(real - target) <= tol, \
                f"{product}/{income}: mean {real:.3f}, target {target:.3f}, tol {tol:.3f}"


def assert_pooled_severity(df, sev_col, denom_col, product_col, table_means):
    """Strict ±3 pp only when n >= 200 per product."""
    for product, m in table_means.items():
        sub = df[(df[product_col] == product) & df[sev_col].notna()]
        if len(sub) < 200:
            continue
        real = (sub[sev_col] / sub[denom_col]).mean()
        assert abs(real - m) <= 0.03, \
            f"{product} pooled: mean {real:.3f}, table {m:.3f}"


def assert_linkage_cells_below_5(df, min_cells=3):
    counts = df.groupby("linkage_key").size()
    assert (counts < 5).sum() >= min_cells, \
        f"Only {(counts < 5).sum()} linkage cells under 5; need {min_cells}"