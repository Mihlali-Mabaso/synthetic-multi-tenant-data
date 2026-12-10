# Reproducibility
SEED = 42

# Paths
DATA_DIR = "data"

# Privacy parameters (locked in Decision Sheet, Items 3 & 6)
EPSILON_TOTAL = 2.0
DELTA = 1e-5
K_GATE = 10
K_GATE_THRESHOLD = 12
K_FLAG_AT_RISK = 5

# Generation parameters
N_REGISTRY_OVERLAP_PER_THIN_CELL = 2
PRODUCT_HINT_NULL_RATE = 0.30
REGISTRY_BAND_NOISE_RATE = 0.125

# Row counts (used in make_data.py)
N_SB = 50_000
N_SANTAM = 20_000
N_ELEVING = 10_000
N_REGISTRY = 30_000