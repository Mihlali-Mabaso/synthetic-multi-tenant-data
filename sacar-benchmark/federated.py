import json
import numpy as np
import pandas as pd
import flwr as fl

DATA_DIR = "data"
OUT_FILE = "federated_results.json"

# Define the segments we are evaluating
# (To keep the Flower simulation fast, we'll evaluate the top 5 segments by data volume)
def get_top_segments():
    df = pd.concat([
        pd.read_csv(f"{DATA_DIR}/tenant_sb/tenant_sb.csv", usecols=["segment_key"]),
        pd.read_csv(f"{DATA_DIR}/tenant_eleving/tenant_eleving.csv", usecols=["segment_key"])
    ])
    return list(df["segment_key"].value_counts().head(5).index)

SEGMENTS = get_top_segments()

# 1. Define the Flower Client
class TenantClient(fl.client.NumPyClient):
    def __init__(self, tenant_id, df):
        self.tenant_id = tenant_id
        self.df = df
        
    def get_parameters(self, config):
        return []

    def fit(self, parameters, config):
        """Each tenant computes its local stats and sends them to the server."""
        results = {}
        
        for seg in SEGMENTS:
            seg_df = self.df[self.df["segment_key"] == seg]
            
            if self.tenant_id in ["SB", "ELEVING"]:
                # Default Rate Stats
                is_default = False
                if self.tenant_id == "SB":
                    is_default = seg_df["account_status"].isin(["DEFAULTED", "WRITTEN_OFF"]).sum()
                else:
                    is_default = (seg_df["write_off_flag"] == True).sum()
                
                # Severity Stats
                if self.tenant_id == "SB":
                    valid_sev = seg_df[seg_df["balance_at_default_zar"] > 0]
                    loss = (valid_sev["written_off_zar"] - valid_sev["recovery_zar"]).sum()
                    exposure = valid_sev["balance_at_default_zar"].sum()
                else:
                    valid_sev = seg_df[seg_df["outstanding_at_default_zar"] > 0]
                    loss = (valid_sev["write_off_amount_zar"] - valid_sev["recovery_zar"]).sum()
                    exposure = valid_sev["outstanding_at_default_zar"].sum()
                
                results[seg] = {
                    "n_accounts": len(seg_df),
                    "n_defaults": int(is_default),
                    "loss_num": float(loss),
                    "exposure_den": float(exposure)
                }
                
            elif self.tenant_id == "SANTAM":
                # Santam does NOT have default rates, only severity
                valid_sn = seg_df[seg_df["sum_insured_zar"] > 0]
                loss = valid_sn["net_claims_paid_after_recoveries_zar"].sum()
                exposure = valid_sn["sum_insured_zar"].sum()
                
                results[seg] = {
                    "loss_num": float(loss),
                    "exposure_den": float(exposure)
                }
                
        # Return the local sums as a JSON string (that's our "model parameter")
        return [json.dumps(results).encode('utf-8')], len(self.df), {}

    def evaluate(self, parameters, config):
        return 0.0, 0, {}

# 2. Define the custom Strategy to aggregate the stats
class StatsStrategy(fl.server.strategy.FedAvg):
    def aggregate_fit(self, server_round, results, failures):
        # results contains the JSON strings sent by the clients
        aggregated = {"SB": {}, "ELEVING": {}, "SANTAM": {}}
        
        for client_proxy, fit_res in results:
            tenant_id = client_proxy.cid  # we passed tenant name as cid
            client_data = json.loads(fit_res.parameters.tensors[0].decode('utf-8'))
            
            aggregated[tenant_id] = client_data
            
        # Now we compute the final ratios per tenant per segment
        final_output = {}
        for seg in SEGMENTS:
            final_output[seg] = {}
            
            # Combine SB & Eleving for their respective stats
            # (Wait, we keep them separate per Mpho's rule)
            for t in ["SB", "ELEVING", "SANTAM"]:
                t_data = aggregated[t].get(seg, {})
                if not t_data: continue
                
                loss = t_data.get("loss_num", 0)
                exp = t_data.get("exposure_den", 0)
                sev = loss / exp if exp > 0 else None
                
                # Default rate (only SB & Eleving)
                dr = None
                if "n_accounts" in t_data and t_data["n_accounts"] > 0:
                    dr = t_data["n_defaults"] / t_data["n_accounts"]
                    
                final_output[seg][t] = {
                    "severity": round(sev, 4) if sev is not None else None,
                    "default_rate": round(dr, 4) if dr is not None else None,
                    "n_accounts": t_data.get("n_accounts", 0)
                }
                
        with open(OUT_FILE, "w") as f:
            json.dump(final_output, f, indent=4)
            
        print(f"\n[Server] Aggregation complete. Results saved to {OUT_FILE}")
        return None, {}

def main():
    print("Loading tenant data locally...")
    sb = pd.read_csv(f"{DATA_DIR}/tenant_sb/tenant_sb.csv")
    eleving = pd.read_csv(f"{DATA_DIR}/tenant_eleving/tenant_eleving.csv")
    santam = pd.read_csv(f"{DATA_DIR}/tenant_santam/tenant_santam.csv")

    # In Flower simulation, we define a function that returns a client
    def client_fn(cid: str) -> fl.client.Client:
        if cid == "SB":
            return TenantClient("SB", sb).to_client()
        elif cid == "ELEVING":
            return TenantClient("ELEVING", eleving).to_client()
        elif cid == "SANTAM":
            return TenantClient("SANTAM", santam).to_client()
            
    # Run the simulation
    fl.simulation.start_simulation(
        client_fn=client_fn,
        num_clients=3,
        config=fl.server.ServerConfig(num_rounds=1),
        strategy=StatsStrategy(),
        client_resources={"num_cpus": 1},
    )

if __name__ == "__main__":
    main()