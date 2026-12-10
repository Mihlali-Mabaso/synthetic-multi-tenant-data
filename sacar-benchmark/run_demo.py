import os
import subprocess
import time
import sys

def clear_old_files():
    files = ["ground_truth.json", "federated_results.json", "joint_test_results.json"]
    for f in files:
        if os.path.exists(f):
            os.remove(f)

def run_step(title, command):
    print(f"\n{'='*50}")
    print(f"STEP: {title}")
    print(f"{'='*50}")
    time.sleep(1)
    subprocess.run(command, shell=True)

def main():
    print("Starting SACAIR 2026 Demo Runner...")
    clear_old_files()

    # 1. Baseline
    run_step("1. Computing Centralised Baseline (Ground Truth)", "python baseline.py")
    
    # 2. Federated Training
    print(f"\n{'='*50}")
    print("STEP: 2. Federated Aggregation with DP (Simulating 3 Tenants)")
    print(f"{'='*50}")
    
    print("-> Starting Server in background...")
    # We use CREATE_NO_WINDOW on Windows to prevent weird console hangs
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    server_process = subprocess.Popen("python server.py", shell=True, creationflags=creationflags)
    
    time.sleep(3) # Give server extra time to boot on Windows
    
    print("-> Starting Standard Bank Client...")
    sb_process = subprocess.Popen("python client.py SB", shell=True)
    
    print("-> Starting Santam Client...")
    santam_process = subprocess.Popen("python client.py SANTAM", shell=True)
    
    print("-> Starting Eleving Client...")
    eleving_process = subprocess.Popen("python client.py ELEVING", shell=True)
    
    # Wait for clients to finish their work
    sb_process.wait()
    santam_process.wait()
    eleving_process.wait()
    
    # Force kill the server if it hasn't exited yet
    server_process.terminate()
    print("-> Federated aggregation complete.")

    # 3. Join Test
    run_step("3. Executing Join Test (Attacking the outputs)", "python joint_test.py")

    # 4. Summary
    print(f"\n{'='*50}")
    print("DEMO COMPLETE.")
    print(f"{'='*50}")
    print("The story: Baseline reveals exact data. DP protects it. The Join Test fails on the DP output.")

if __name__ == "__main__":
    main()