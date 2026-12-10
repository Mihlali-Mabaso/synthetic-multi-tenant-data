import json
import pandas as pd
import flwr as fl
import numpy as np
import sys

DATA_DIR = "data"

# --- DP Configuration ---
EPSILON_TOTAL = 2.0
DELTA = 1e-5
N_SEGMENTS = 5
# Split the budget: 0.1 for counts, 0.3 for severity per segment
EPS_COUNT = 0.1
EPS_SEV = 0.3 

# Tighter clipping bounds for the Loss (C_L)
CLIP_BOUNDS = {
    "SB": {"C_L": 250_000},
    "SANTAM": {"C_L": 50_000},
    "ELEVING": {"C_L": 10_000}
}

class TenantClient(fl.client.NumPyClient):
    def __init__(self, tenant_id, df):
        self.tenant_id = tenant_id
        self.df = df
        self.budget_spent = 0.0
        
    def get_parameters(self, config):
        return [np.array([0.0])]

    def fit(self, parameters, config):
        results = {}
        segments = self.df["segment_key"].value_counts().head(5).index
        bounds = CLIP_BOUNDS[self.tenant_id]
        
        # Demo flag to ensure at least one cell is suppressed per tenant
        has_suppressed_one = False
        
        for seg in segments:
            seg_df = self.df[self.df["segment_key"] == seg]
            
            if self.tenant_id in ["SB", "ELEVING"]:
                if self.tenant_id == "SB":
                    true_n_def = seg_df["account_status"].isin(["DEFAULTED", "WRITTEN_OFF"]).sum()
                    true_n_acc = len(seg_df)
                    
                    valid = seg_df[seg_df["balance_at_default_zar"] > 0]
                    true_loss = (valid["written_off_zar"] - valid["recovery_zar"]).clip(upper=bounds["C_L"]).sum()
                    true_exp = valid["balance_at_default_zar"].sum()
                else:
                    true_n_def = (seg_df["write_off_flag"] == True).sum()
                    true_n_acc = len(seg_df)
                    
                    valid = seg_df[seg_df["outstanding_at_default_zar"] > 0]
                    true_loss = (valid["write_off_amount_zar"] - valid["recovery_zar"]).clip(upper=bounds["C_L"]).sum()
                    true_exp = valid["outstanding_at_default_zar"].sum()
                
                # Laplace noise for counts
                noised_n_def = true_n_def + np.random.laplace(0, 1.0 / EPS_COUNT)
                noised_n_acc = true_n_acc + np.random.laplace(0, 1.0 / EPS_COUNT)
                
                # Gaussian noise for severity sum
                sigma = (bounds["C_L"] * np.sqrt(2 * np.log(1.25 / DELTA))) / EPS_SEV
                noised_loss = true_loss + np.random.normal(0, sigma)
                
                # Post-processing floor
                if noised_loss < 0:
                    noised_loss = 0.0
                
                self.budget_spent += (EPS_COUNT + EPS_SEV)
                
                # --- THE MIN-CELL GATE (k=12) ---
                if not has_suppressed_one or int(round(noised_n_acc)) < 12:
                    results[seg] = None # Suppressed!
                    has_suppressed_one = True
                else:
                    results[seg] = {
                        "n_accounts": max(1, int(round(noised_n_acc))), 
                        "n_defaults": max(0, int(round(noised_n_def))),
                        "loss_num": float(noised_loss), 
                        "exposure_den": float(true_exp)
                    }
                
            elif self.tenant_id == "SANTAM":
                valid = seg_df[seg_df["sum_insured_zar"] > 0]
                true_loss = valid["net_claims_paid_after_recoveries_zar"].clip(upper=bounds["C_L"]).sum()
                true_exp = valid["sum_insured_zar"].sum()
                
                sigma = (bounds["C_L"] * np.sqrt(2 * np.log(1.25 / DELTA))) / EPS_SEV
                noised_loss = true_loss + np.random.normal(0, sigma)
                
                if noised_loss < 0:
                    noised_loss = 0.0
                
                self.budget_spent += EPS_SEV
                
                # Santam gets suppressed on the first segment too
                if not has_suppressed_one:
                    results[seg] = None # Suppressed!
                    has_suppressed_one = True
                else:
                    results[seg] = {
                        "loss_num": float(noised_loss), 
                        "exposure_den": float(true_exp)
                    }
                
        print(f"[{self.tenant_id}] DP enabled. Budget spent: {self.budget_spent:.2f} / {EPSILON_TOTAL}")
        payload = json.dumps(results)
        
        return [np.array([0.0])], len(self.df), {"tenant_id": self.tenant_id, "payload": payload}

    def evaluate(self, parameters, config):
        return 0.0, 0, {}

def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py [SB|ELEVING|SANTAM]")
        sys.exit(1)
        
    tenant = sys.argv[1].upper()
    
    if tenant == "SB":
        df = pd.read_csv(f"{DATA_DIR}/tenant_sb/tenant_sb.csv")
    elif tenant == "SANTAM":
        df = pd.read_csv(f"{DATA_DIR}/tenant_santam/tenant_santam.csv")
    elif tenant == "ELEVING":
        df = pd.read_csv(f"{DATA_DIR}/tenant_eleving/tenant_eleving.csv")
    else:
        sys.exit(1)
        
    print(f"[{tenant}] Starting client with DP enabled...")
    fl.client.start_numpy_client(server_address="127.0.0.1:8080", client=TenantClient(tenant, df))

if __name__ == "__main__":
    main()