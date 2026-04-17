"""
check_coverage_local.py

Replacement for check_coverage.py that reads downloaded GEO metadata directly
instead of querying an API. No auth, no tier restrictions, no rate limits.

Reads the sig_info.txt files from both LINCS Phase 1 and Phase 2, joins them
into a unified DataFrame, and reports which (cell_line, drug) pairs we have
signatures for.

This only needs the metadata files (~100 MB). You can run this before the full
signature matrices finish downloading, as long as `python download_geo.py --metadata`
has completed.

Usage:
    python check_coverage_local.py
"""

import json
import sys
from pathlib import Path

import pandas as pd
from tabulate import tabulate

from targets import CELL_LINES, DRUGS, GROUND_TRUTH_PAIRS, normalize_name

DATA_DIR = Path(__file__).parent / "lincs_data"

SIG_INFO_FILES = [
    ("Phase1", DATA_DIR / "GSE92742_Broad_LINCS_sig_info.txt.gz"),
    ("Phase2", DATA_DIR / "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz"),
]
OUTPUT_PATH = Path(__file__).parent / "coverage_report_local.json"


def load_sig_info() -> pd.DataFrame:
    """Concatenate sig_info from Phase 1 and Phase 2."""
    dfs = []
    for phase, path in SIG_INFO_FILES:
        if not path.exists():
            print(f"  ! Missing: {path.name}")
            print(f"    Run `python download_geo.py --metadata` first.")
            sys.exit(1)
        print(f"  Loading {phase}: {path.name}")
        df = pd.read_csv(path, sep="\t", compression="gzip", low_memory=False)
        df["phase"] = phase
        dfs.append(df)
    combined = pd.concat(dfs, ignore_index=True)
    print(f"  Total signatures across both phases: {len(combined):,}")
    return combined


def add_normalized_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add normalized cell/pert name columns for fuzzy matching."""
    df = df.copy()
    # Phase 1 uses cell_id; Phase 2 uses cell_iname. Unify.
    if "cell_iname" not in df.columns and "cell_id" in df.columns:
        df["cell_iname"] = df["cell_id"]
    elif "cell_id" not in df.columns:
        df["cell_id"] = df["cell_iname"]
    df["cell_norm"] = df["cell_iname"].fillna("").apply(normalize_name)
    df["pert_norm"] = df["pert_iname"].fillna("").apply(normalize_name)
    return df


def build_coverage_report(sig_df: pd.DataFrame) -> dict:
    """Walk every curated cell line and drug, count matching signatures."""
    report = {"cell_lines": {}, "ground_truth_status": []}

    # Only consider compound signatures
    if "pert_type" in sig_df.columns:
        compounds = sig_df[sig_df["pert_type"] == "trt_cp"].copy()
        print(f"  Compound (trt_cp) signatures: {len(compounds):,}")
    else:
        compounds = sig_df

    for cell in CELL_LINES:
        cell_norms = {normalize_name(n) for n in cell["search_names"]}
        cell_sigs = compounds[compounds["cell_norm"].isin(cell_norms)]

        drug_coverage = {}
        for drug in DRUGS:
            drug_norms = {normalize_name(n) for n in drug["search_names"]}
            matches = cell_sigs[cell_sigs["pert_norm"].isin(drug_norms)]
            doses = (
                sorted(matches["pert_idose"].dropna().unique().tolist())
                if "pert_idose" in matches.columns else []
            )
            times = (
                sorted(matches["pert_itime"].dropna().unique().tolist())
                if "pert_itime" in matches.columns else []
            )
            drug_coverage[drug["display"]] = {
                "found": len(matches) > 0,
                "n_signatures": len(matches),
                "doses": doses,
                "times": times,
                "priority": drug["priority"],
                "mechanism": drug["mechanism"],
            }

        report["cell_lines"][cell["display"]] = {
            "driver": cell["driver"],
            "total_signatures": len(cell_sigs),
            "drug_coverage": drug_coverage,
        }

    # Check ground-truth pairs
    for gt in GROUND_TRUTH_PAIRS:
        coverage = (
            report["cell_lines"]
            .get(gt["cell_line"], {})
            .get("drug_coverage", {})
            .get(gt["drug"], {"found": False, "n_signatures": 0})
        )
        report["ground_truth_status"].append({
            **gt,
            "found_in_lincs": coverage["found"],
            "n_signatures": coverage["n_signatures"],
        })

    return report


def find_nearby_cell_lines(sig_df: pd.DataFrame, display_name: str) -> list[str]:
    """If a curated cell line has no coverage, suggest similar-named ones in LINCS."""
    target = normalize_name(display_name)
    all_cells = sig_df["cell_iname"].dropna().unique()
    nearby = [c for c in all_cells if target in normalize_name(c) or normalize_name(c) in target]
    return sorted(nearby)[:5]


def print_summary(report: dict, sig_df: pd.DataFrame) -> None:
    print("\n" + "=" * 70)
    print("COVERAGE SUMMARY (from local files)")
    print("=" * 70)

    rows = []
    all_drugs = [d["display"] for d in DRUGS]
    header = ["Cell line"] + all_drugs

    for cell_name, cell_data in report["cell_lines"].items():
        row = [cell_name]
        for drug_name in all_drugs:
            cov = cell_data["drug_coverage"][drug_name]
            if cov["found"]:
                row.append(f"Y ({cov['n_signatures']})")
            else:
                row.append("-" if cov["priority"] == "low" else "MISS")
        rows.append(row)
    print(tabulate(rows, headers=header, tablefmt="github"))

    # For cell lines with 0 total signatures, suggest alternatives
    empty_cells = [
        name for name, data in report["cell_lines"].items()
        if data["total_signatures"] == 0
    ]
    if empty_cells:
        print("\nCell lines with 0 signatures in LINCS. Similar names found:")
        for name in empty_cells:
            suggestions = find_nearby_cell_lines(sig_df, name)
            print(f"  {name}: {suggestions if suggestions else '(no close matches)'}")

    print("\n" + "=" * 70)
    print("GROUND-TRUTH PAIR STATUS")
    print("=" * 70)
    gt_rows = [
        [gt["cell_line"], gt["drug"], gt["priority"],
         "FOUND" if gt["found_in_lincs"] else "MISSING", gt["n_signatures"]]
        for gt in report["ground_truth_status"]
    ]
    print(tabulate(
        gt_rows,
        headers=["Cell", "Drug", "Priority", "Status", "N sigs"],
        tablefmt="github",
    ))

    critical_missing = [
        gt for gt in report["ground_truth_status"]
        if gt["priority"] == "critical" and not gt["found_in_lincs"]
    ]
    print("\n" + "=" * 70)
    if not critical_missing:
        print("All critical ground-truth pairs found. Proceed with confidence.")
    else:
        print(f"WARNING: {len(critical_missing)} critical pair(s) missing.")
        for m in critical_missing:
            print(f"  - {m['cell_line']} + {m['drug']}")


def main() -> None:
    print("Loading signature metadata from local files...")
    sig_df = load_sig_info()
    sig_df = add_normalized_columns(sig_df)

    report = build_coverage_report(sig_df)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print_summary(report, sig_df)
    print(f"\nFull report: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
