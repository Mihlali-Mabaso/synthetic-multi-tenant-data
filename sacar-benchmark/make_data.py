from src import config, io, diagnostics, validate
from src.generators import standard_bank, santam, eleving, registry
import pandas as pd

def main():
    io.seed_everything(config.SEED)

    sb = standard_bank.generate(n_rows=50_000, seed=config.SEED)
    santam_df = santam.generate(n_rows=20_000, seed=config.SEED, sb=sb)
    eleving_df = eleving.generate(n_rows=10_000, seed=config.SEED)

    # Diagnostics before registry: thin cells feed the overlap
    eleving_thin = diagnostics.compute(eleving_df)
    thin_targets = eleving_thin[eleving_thin["k_flag_5"]].head(5)
    thin_cells = []
    for _, row in thin_targets.iterrows():
        sk = row["segment_key"]
        sub = eleving_df[eleving_df["segment_key"] == sk]
        if len(sub):
            r = sub.iloc[0]
            thin_cells.append((r["market_country"], r["asset_type"],
                               r["income_band"]))

    reg = registry.generate(n_rows=30_000, seed=config.SEED,
                            sb=sb, eleving=eleving_df, thin_cells=thin_cells)

    combined = pd.concat([sb, santam_df, eleving_df], ignore_index=True)
    combined_diag = diagnostics.compute(combined)

    io.write_csv(sb,           f"{config.DATA_DIR}/tenant_sb/")
    io.write_csv(santam_df,    f"{config.DATA_DIR}/tenant_santam/")
    io.write_csv(eleving_df,   f"{config.DATA_DIR}/tenant_eleving/")
    io.write_csv(reg,          f"{config.DATA_DIR}/external_registry.csv")
    io.write_csv(combined_diag, f"{config.DATA_DIR}/cell_diagnostics.csv")

    # Run assertions last, after CSVs are written
    validate.assert_santam_identity(santam_df)
    validate.assert_linkage_cells_below_5(combined)
    print("All guardrails passed")

if __name__ == "__main__":
    main()