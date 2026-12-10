import json
import numpy as np
import pandas as pd

DATA_DIR = "data"
OUT_FILE = "ground_truth.json"

def safe_ratio(num, den, precision=4):
    """Avoids ZeroDivisionError and Infinity."""
    if pd.isna(num) or pd.isna(den) or den <= 0:
        return None
    return round(float(num / den), precision)

def compute_default_rate(df):
    """
    Benchmark 1: Segment-level default-rate band.
    Computed ONLY for SB and Eleving, separately. Santam is excluded.
    """
    results = {"SB": {}, "ELEVING": {}}
    
    # Pre-define the default predicate per tenant
    df["is_default"] = False
    df.loc[(df["tenant_id"] == "SB") & (df["account_status"].isin(["DEFAULTED", "WRITTEN_OFF"])), "is_default"] = True
    df.loc[(df["tenant_id"] == "ELEVING") & (df["write_off_flag"] == True), "is_default"] = True

    for tenant in ["SB", "ELEVING"]:
        t_df = df[df["tenant_id"] == tenant]
        for seg in t_df["segment_key"].unique():
            seg_df = t_df[t_df["segment_key"] == seg]
            
            # Denominator is total eligible accounts in this segment
            n_accounts = len(seg_df)
            # Numerator is defaults
            n_defaults = seg_df["is_default"].sum()
            
            results[tenant][seg] = {
                "metric_type": "ratio_of_counts",
                "n_accounts": n_accounts,
                "n_defaults": int(n_defaults),
                "default_rate": safe_ratio(n_defaults, n_accounts)
            }
            
    return results

def compute_severity(df):
    """
    Benchmark 2: Cross-institution loss-severity norm.
    Calculated with tenant-specific formulas.
    """
    results = {"SB": {"segments": {}}, "ELEVING": {"segments": {}}, "SANTAM": {"segments": {}}}

    # 1. Standard Bank
    sb = df[(df["tenant_id"] == "SB") & 
            (df["account_status"].isin(["DEFAULTED", "WRITTEN_OFF"])) &
            (df["balance_at_default_zar"] > 0)].copy()
    sb["loss_num"] = sb["written_off_zar"] - sb["recovery_zar"]
    
    for seg, group in sb.groupby("segment_key"):
        tot_num = group["loss_num"].sum()
        tot_den = group["balance_at_default_zar"].sum()
        results["SB"]["segments"][seg] = {
            "metric_type": "ratio_of_sums",
            "n_eligible": len(group),
            "total_loss": float(tot_num),
            "total_exposure": float(tot_den),
            "severity": safe_ratio(tot_num, tot_den)
        }

    # 2. Eleving
    el = df[(df["tenant_id"] == "ELEVING") & 
            (df["write_off_flag"] == True) & 
            (df["outstanding_at_default_zar"] > 0)].copy()
    el["loss_num"] = el["write_off_amount_zar"] - el["recovery_zar"]
    
    for seg, group in el.groupby("segment_key"):
        tot_num = group["loss_num"].sum()
        tot_den = group["outstanding_at_default_zar"].sum()
        results["ELEVING"]["segments"][seg] = {
            "metric_type": "ratio_of_sums",
            "n_eligible": len(group),
            "total_loss": float(tot_num),
            "total_exposure": float(tot_den),
            "severity": safe_ratio(tot_num, tot_den)
        }

        # 3. Santam (Linked)
    sn = df[df["tenant_id"] == "SANTAM"].copy()
    
    # We need the SB/Eleving record's exposure columns.
    # Pandas will add an '_y' suffix to these because Santam already has them.
    pool = df[df["tenant_id"].isin(["SB", "ELEVING"])][["record_id", "balance_at_default_zar", "outstanding_at_default_zar"]]
    
    sn_linked = sn.merge(pool, left_on="linked_account_id", right_on="record_id", how="inner", suffixes=("_x", "_y"))
    
    # Santam formula: net_claims_paid_after_recoveries / linked_exposure
    # We pull the exposure from the '_y' columns (which belong to SB/Eleving)
    sn_linked["linked_exposure"] = sn_linked["balance_at_default_zar_y"].fillna(sn_linked["outstanding_at_default_zar_y"])
    sn_linked = sn_linked[sn_linked["linked_exposure"] > 0]
    
    for seg, group in sn_linked.groupby("segment_key"):
        tot_num = group["net_claims_paid_after_recoveries_zar"].sum()
        tot_den = group["linked_exposure"].sum()
        results["SANTAM"]["segments"][seg] = {
            "metric_type": "ratio_of_sums",
            "n_eligible": len(group),
            "total_loss": float(tot_num),
            "total_exposure": float(tot_den),
            "severity": safe_ratio(tot_num, tot_den)
        }

    return results

def main():
    print("Loading data...")
    sb = pd.read_csv(f"{DATA_DIR}/tenant_sb/tenant_sb.csv")
    sn = pd.read_csv(f"{DATA_DIR}/tenant_santam/tenant_santam.csv")
    el = pd.read_csv(f"{DATA_DIR}/tenant_eleving/tenant_eleving.csv")
    
    df = pd.concat([sb, sn, el], ignore_index=True)

    print("Computing ground truth...")
    
    ground_truth = {
        "metadata": {
            "description": "Centralised baseline ground truth for SACAIR demo",
            "version": "1.0",
            "segmentation": "region × product_type × income_band"
        },
        "default_rate_band": compute_default_rate(df),
        "loss_severity_norm": compute_severity(df)
    }

    with open(OUT_FILE, "w") as f:
        json.dump(ground_truth, f, indent=4)

    print(f"Baseline computed and saved to {OUT_FILE}")

if __name__ == "__main__":
    main()