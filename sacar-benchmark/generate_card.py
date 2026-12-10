"""Print the SACAIR cross-institution benchmark card.

Run from the project directory: python generate_card.py
Optionally pass --ground-truth, --federated-results, and --data-dir.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

TENANTS = ("SB", "SANTAM", "ELEVING")
CSV_PATHS = {
    "SB": "tenant_sb/tenant_sb.csv",
    "SANTAM": "tenant_santam/tenant_santam.csv",
    "ELEVING": "tenant_eleving/tenant_eleving.csv",
}


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def count_csv_records(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return sum(1 for _ in csv.DictReader(stream))


def is_suppressed(cell: Any) -> bool:
    if cell is None:
        return True
    if isinstance(cell, str):
        return cell.strip().upper() == "SUPPRESSED"
    if isinstance(cell, dict):
        status = cell.get("status")
        return isinstance(status, str) and status.strip().upper() == "SUPPRESSED"
    return False


def get_cells(results: dict[str, Any]) -> list[tuple[str, str, Any]]:
    cells: list[tuple[str, str, Any]] = []
    for tenant in TENANTS:
        tenant_data = results.get(tenant, {})
        if not isinstance(tenant_data, dict):
            continue
        for segment, payload in tenant_data.items():
            if isinstance(payload, dict) and isinstance(payload.get("segments"), dict):
                cells.extend((tenant, str(key), value) for key, value in payload["segments"].items())
            else:
                cells.append((tenant, str(segment), payload))
    return cells


def build_card(ground_truth: dict[str, Any], results: dict[str, Any], data_dir: Path) -> str:
    cells = get_cells(results)
    total_cells = len(cells)
    suppressed = sum(is_suppressed(payload) for _, _, payload in cells)
    share = 100.0 * suppressed / total_cells if total_cells else None

    record_counts: dict[str, int | None] = {}
    for tenant, relative_path in CSV_PATHS.items():
        path = data_dir / relative_path
        record_counts[tenant] = count_csv_records(path) if path.exists() else None
    total_records = sum(record_counts.values()) if all(v is not None for v in record_counts.values()) else None

    # Tenant keys are hashed separately, so report aligned segment slots per tenant.
    tenant_cell_counts = {tenant: sum(1 for name, _, _ in cells if name == tenant) for tenant in TENANTS}
    segment_count = max(tenant_cell_counts.values(), default=0)
    if not segment_count:
        baseline = ground_truth.get("default_rate_band", {})
        segment_count = max((len(baseline.get(tenant, {})) for tenant in ("SB", "ELEVING")), default=0)
    coverage = f"{segment_count} segments across 3 tenants ({total_cells} tenant-segment cells)"
    count_text = lambda value: f"{value:,}" if value is not None else "unavailable"
    suppression = f"{share:.1f}% ({suppressed}/{total_cells} cells)" if share is not None else "unavailable (no DP cells found)"

    content = [
        "CROSS-INSTITUTION LOSS-SEVERITY NORM & DEFAULT-RATE BAND",
        f"Coverage: {coverage}; {count_text(total_records)} records across SB, Santam, Eleving.",
        f"SB {count_text(record_counts['SB'])}  |  Santam {count_text(record_counts['SANTAM'])}  |  Eleving {count_text(record_counts['ELEVING'])}",
        "Privacy: epsilon=2.0 total (Laplace counts; Gaussian severity); delta=1e-5.",
        "Gate: k=10; suppress when noised count <12.",
        f"Suppression share in federated_results.json: {suppression}",
        "WHY IT MATTERS",
        "Bank, insurer and lender risk teams can compare segment loss severity and",
        "default patterns to guide underwriting and portfolio decisions.",
    ]
    width = max(len(line) for line in content)
    border = "+" + "-" * (width + 2) + "+"
    lines = [border]
    for index, line in enumerate(content):
        if index in (1, 6):
            lines.append(border)
        lines.append("| " + line.ljust(width) + " |")
    lines.append(border)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the SACAIR benchmark card.")
    parser.add_argument("--ground-truth", type=Path, default=Path("ground_truth.json"))
    parser.add_argument("--federated-results", type=Path, default=Path("federated_results.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    print(build_card(read_json(args.ground_truth), read_json(args.federated_results), args.data_dir))


if __name__ == "__main__":
    main()




