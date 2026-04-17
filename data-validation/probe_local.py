"""
probe_local.py

Follow-up probes against the downloaded metadata. Answers three questions:

1. How is DMSO encoded? (pert_iname, pert_type, how many A375 signatures?)
2. Which melanoma-adjacent cell lines have vemurafenib data?
   (We need a BRAF-WT line as negative control; MEWO doesn't have it.)
3. For each of our curated cell lines, what's the closest actual match?

Run after check_coverage_local.py. Read-only; doesn't modify targets.py.
"""

import sys
from pathlib import Path

import pandas as pd
from tabulate import tabulate

from targets import CELL_LINES, normalize_name

DATA_DIR = Path(__file__).parent / "lincs_data"
SIG_INFO_FILES = [
    ("Phase1", DATA_DIR / "GSE92742_Broad_LINCS_sig_info.txt.gz"),
    ("Phase2", DATA_DIR / "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz"),
]

# Known melanoma cell lines in published literature. We'll check which ones
# LINCS actually has, regardless of mutation status, so we can pick a
# BRAF-WT negative control that exists.
KNOWN_MELANOMA_LINES = [
    # BRAF V600E mutant
    "A375", "SK-MEL-28", "SK-MEL-5", "COLO829", "MALME-3M", "UACC-62", "UACC-257",
    "A2058", "SK-MEL-24", "HS-294T", "HT-144", "RPMI-7951", "WM-115", "WM-266-4",
    # NRAS mutant
    "SK-MEL-2", "SK-MEL-30", "MEL-JUSO", "IPC-298", "MEL-HO",
    # BRAF/NRAS wild-type (the candidate negative controls)
    "MEWO", "CHL-1", "C32", "IGR-37", "IGR-39",
    # Others / less characterized
    "LOX-IMVI", "M14", "SK-MEL-3", "G-361",
]


def load_all_sig_info() -> pd.DataFrame:
    dfs = []
    for phase, path in SIG_INFO_FILES:
        if not path.exists():
            print(f"Missing: {path.name}")
            sys.exit(1)
        df = pd.read_csv(path, sep="\t", compression="gzip", low_memory=False)
        df["phase"] = phase
        dfs.append(df)
    combined = pd.concat(dfs, ignore_index=True)
    # Unify column names between phases
    if "cell_iname" not in combined.columns and "cell_id" in combined.columns:
        combined["cell_iname"] = combined["cell_id"]
    return combined


def probe_dmso(sig_df: pd.DataFrame) -> None:
    print("=" * 70)
    print("PROBE 1: How is DMSO stored in LINCS?")
    print("=" * 70)

    # Search pert_iname containing DMSO (case-insensitive)
    dmso_mask = sig_df["pert_iname"].fillna("").str.upper().str.contains("DMSO")
    dmso_rows = sig_df[dmso_mask]
    print(f"\nSignatures with 'DMSO' in pert_iname: {len(dmso_rows):,}")

    if len(dmso_rows):
        # What pert_types does DMSO appear under?
        pert_types = dmso_rows["pert_type"].value_counts()
        print(f"pert_type distribution: {dict(pert_types)}")

        # Exact pert_iname values containing DMSO
        inames = dmso_rows["pert_iname"].value_counts().head(10)
        print("Exact pert_iname values (top 10):")
        for name, count in inames.items():
            print(f"  {name!r}: {count:,}")

        # A375 specifically
        a375_dmso = dmso_rows[dmso_rows["cell_iname"] == "A375"]
        print(f"\nA375 DMSO signatures: {len(a375_dmso):,}")

    # Also look at vehicle controls more broadly
    if "pert_type" in sig_df.columns:
        controls = sig_df[sig_df["pert_type"].isin(["ctl_vehicle", "ctl_vector", "ctl_untrt"])]
        print(f"\nTotal control-type signatures: {len(controls):,}")
        ctrl_types = controls["pert_type"].value_counts()
        print(f"Control pert_type distribution: {dict(ctrl_types)}")


def probe_braf_wt_negative_control(sig_df: pd.DataFrame) -> None:
    print("\n" + "=" * 70)
    print("PROBE 2: Which melanoma lines have vemurafenib data?")
    print("=" * 70)
    print("Goal: find a BRAF-WT melanoma line with vemurafenib signatures,")
    print("to replace MEWO as the negative control.\n")

    # All vemurafenib signatures
    vem_mask = sig_df["pert_iname"].fillna("").str.lower().isin({"vemurafenib", "plx4032"})
    vem_rows = sig_df[vem_mask]
    print(f"Total vemurafenib signatures: {len(vem_rows):,}")

    # Count per cell line, filtered to known melanoma lines
    melanoma_norm = {normalize_name(c) for c in KNOWN_MELANOMA_LINES}
    vem_rows = vem_rows.copy()
    vem_rows["cell_norm"] = vem_rows["cell_iname"].fillna("").apply(normalize_name)
    melanoma_vem = vem_rows[vem_rows["cell_norm"].isin(melanoma_norm)]

    counts = melanoma_vem.groupby("cell_iname").size().sort_values(ascending=False)
    print("\nVemurafenib signatures per melanoma cell line:")
    for cell, n in counts.items():
        print(f"  {cell}: {n}")

    if len(counts) == 0:
        print("  (None. Check naming; try a broader pert_iname match.)")


def probe_closest_cell_matches(sig_df: pd.DataFrame) -> None:
    print("\n" + "=" * 70)
    print("PROBE 3: Curated cell lines vs LINCS naming")
    print("=" * 70)

    all_cells_in_lincs = sig_df["cell_iname"].dropna().unique()
    cells_norm = {c: normalize_name(c) for c in all_cells_in_lincs}

    rows = []
    for cell in CELL_LINES:
        target_norms = {normalize_name(n) for n in cell["search_names"]}
        # Exact matches (after normalization)
        exact = [c for c, n in cells_norm.items() if n in target_norms]
        # Proper substring (not prefix-only, to avoid SK-MEL-2 / SK-MEL-28 confusion)
        # Only flag as "similar" if one is strictly contained AND at least 2 chars longer
        similar = []
        for c, n in cells_norm.items():
            if c in exact:
                continue
            for t in target_norms:
                if len(n) >= len(t) + 2 and t in n:
                    similar.append(c)
                    break
                if len(t) >= len(n) + 2 and n in t:
                    similar.append(c)
                    break
        rows.append([cell["display"], cell["driver"], exact or "-", similar[:3] or "-"])

    print(tabulate(
        rows,
        headers=["Curated", "Driver", "Exact match in LINCS", "Similar names"],
        tablefmt="github",
    ))


def main() -> None:
    print("Loading sig_info...")
    sig_df = load_all_sig_info()
    print(f"Loaded {len(sig_df):,} signatures total.\n")

    probe_dmso(sig_df)
    probe_braf_wt_negative_control(sig_df)
    probe_closest_cell_matches(sig_df)


if __name__ == "__main__":
    main()
