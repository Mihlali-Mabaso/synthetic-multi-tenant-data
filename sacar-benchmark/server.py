import json
import flwr as fl
import numpy as np
import sys

OUT_FILE = "federated_results.json"

class StatsStrategy(fl.server.strategy.FedAvg):
    def aggregate_fit(self, server_round, results, failures):
        aggregated = {"SB": {}, "ELEVING": {}, "SANTAM": {}}
        
        for client_proxy, fit_res in results:
            tenant_id = str(fit_res.metrics["tenant_id"])
            payload_str = fit_res.metrics["payload"]
            client_data = json.loads(payload_str)
            aggregated[tenant_id] = client_data
            
        final_output = {}
        for t in ["SB", "ELEVING", "SANTAM"]:
            t_data = aggregated.get(t, {})
            final_output[t] = {}
            for seg, data in t_data.items():
                # If the client sent None (suppressed by min-cell gate), keep it as None
                if data is None:
                    final_output[t][seg] = None
                    continue
                    
                loss = data.get("loss_num", 0)
                exp = data.get("exposure_den", 0)
                sev = loss / exp if exp > 0 else None
                
                dr = None
                if "n_accounts" in data and data["n_accounts"] > 0:
                    dr = data["n_defaults"] / data["n_accounts"]
                    
                final_output[t][seg] = {
                    "severity": round(sev, 4) if sev is not None else None,
                    "default_rate": round(dr, 4) if dr is not None else None,
                    "n_accounts": data.get("n_accounts", 0)
                }
                
        with open(OUT_FILE, "w") as f:
            json.dump(final_output, f, indent=4)
            
        print(f"\n[Server] Aggregation complete. Results saved to {OUT_FILE}\n")
        return None, {}

    def aggregate_evaluate(self, server_round, results, failures):
        return None, {}

    def evaluate(self, *args, **kwargs):
        return None

def main():
    print("[Server] Starting gRPC server on port 8080...")
    fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(
            num_rounds=1,
            round_timeout=15.0  # Timeout after 15 seconds so it doesn't hang forever
        ),
        strategy=StatsStrategy(
            min_fit_clients=3,
            min_available_clients=3,
            min_evaluate_clients=0,
            fraction_evaluate=0.0,
        ),
    )
    print("[Server] Shutdown complete.")
    sys.exit(0)

if __name__ == "__main__":
    main()