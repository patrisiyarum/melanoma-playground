"""
scope_probe.py

Analysis-only probe to scope a cell-line pivot away from melanoma. For each
core LINCS line, report:
  - total trt_cp signatures
  - unique compounds
  - signatures-per-compound (coverage density)
  - unique doses, unique time points
  - coverage of a curated oncology drug panel (kinase inhibitors, chemo,
    epigenetic, hormone, PARP, HSP90, apoptosis modulators)
  - top-replicated compounds (hero-pair candidates)
  - cell_info row (disease / subtype / driver context)

Combines Phase 1 (GSE92742) and Phase 2 (GSE70138) sig_info files. Deduplicates
on sig_id in case of overlap.

Read-only. No writes to any other file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from tabulate import tabulate

DATA_DIR = Path(__file__).parent / "lincs_data"
SIG_INFO_FILES = [
    ("Phase1", DATA_DIR / "GSE92742_Broad_LINCS_sig_info.txt.gz"),
    ("Phase2", DATA_DIR / "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz"),
]
CELL_INFO_FILES = [
    ("Phase1", DATA_DIR / "GSE92742_Broad_LINCS_cell_info.txt.gz"),
    ("Phase2", DATA_DIR / "GSE70138_Broad_LINCS_cell_info_2017-04-28.txt.gz"),
]

TARGET_CELLS = ["MCF7", "A549", "PC3", "HT29", "HEPG2", "VCAP", "HL60"]

# Curated oncology drug panel. Names are lowercased for matching. Each entry
# lists the canonical name plus common aliases/synonyms seen in LINCS.
ONCOLOGY_PANEL: dict[str, list[list[str]]] = {
    "kinase_inhibitors": [
        ["imatinib", "sti-571", "gleevec"],
        ["dasatinib", "bms-354825"],
        ["nilotinib", "amn-107"],
        ["erlotinib", "osi-774", "tarceva"],
        ["gefitinib", "zd-1839", "iressa"],
        ["afatinib", "bibw-2992"],
        ["lapatinib", "gw-572016"],
        ["sunitinib", "su-11248"],
        ["sorafenib", "bay-43-9006"],
        ["pazopanib"],
        ["regorafenib"],
        ["trametinib", "gsk-1120212"],
        ["selumetinib", "azd-6244"],
        ["pd-0325901"],
        ["u-0126", "u0126"],
        ["vemurafenib", "plx-4032", "plx4032"],
        ["dabrafenib", "gsk-2118436"],
        ["everolimus", "rad-001"],
        ["sirolimus", "rapamycin"],
        ["temsirolimus"],
        ["idelalisib", "cal-101"],
        ["alpelisib", "byl-719"],
        ["ly-294002", "ly294002"],
        ["wortmannin"],
        ["mk-2206"],
        ["ibrutinib", "pci-32765"],
        ["ruxolitinib", "inc-424", "inc424"],
        ["crizotinib", "pf-02341066"],
        ["ceritinib", "ldk-378"],
        ["palbociclib", "pd-0332991"],
        ["ribociclib"],
        ["abemaciclib"],
        ["flavopiridol", "alvocidib"],
        ["roscovitine", "seliciclib"],
        ["bortezomib", "ps-341", "velcade"],
        ["carfilzomib", "pr-171"],
        ["mln-4924", "pevonedistat"],
    ],
    "chemo": [
        ["doxorubicin", "adriamycin"],
        ["daunorubicin"],
        ["epirubicin"],
        ["idarubicin"],
        ["paclitaxel", "taxol"],
        ["docetaxel"],
        ["cisplatin"],
        ["carboplatin"],
        ["oxaliplatin"],
        ["etoposide", "vp-16"],
        ["teniposide"],
        ["methotrexate"],
        ["pemetrexed"],
        ["fluorouracil", "5-fluorouracil", "5-fu"],
        ["gemcitabine"],
        ["cytarabine", "ara-c"],
        ["irinotecan", "sn-38"],
        ["topotecan"],
        ["camptothecin"],
        ["vincristine"],
        ["vinblastine"],
        ["vinorelbine"],
        ["mitomycin-c", "mitomycin"],
        ["bleomycin"],
        ["cyclophosphamide"],
        ["ifosfamide"],
    ],
    "epigenetic": [
        ["vorinostat", "saha"],
        ["romidepsin"],
        ["panobinostat", "lbh-589"],
        ["entinostat", "ms-275"],
        ["mocetinostat", "mgcd-0103"],
        ["trichostatin-a", "tsa"],
        ["tubastatin-a"],
        ["apicidin"],
        ["scriptaid"],
        ["decitabine"],
        ["azacitidine", "5-azacytidine"],
        ["gsk-126", "gsk126"],
        ["ezh-2", "tazemetostat"],
        ["jq-1", "jq1"],
        ["i-bet-151", "ibet-151", "gsk-1210151a"],
        ["i-bet-762", "ibet-762"],
    ],
    "hormone": [
        ["tamoxifen"],
        ["4-hydroxytamoxifen", "afimoxifene"],
        ["toremifene"],
        ["raloxifene"],
        ["fulvestrant", "ici-182780", "ici-182,780"],
        ["letrozole"],
        ["anastrozole"],
        ["exemestane"],
        ["bicalutamide"],
        ["enzalutamide", "mdv-3100"],
        ["flutamide"],
        ["nilutamide"],
        ["abiraterone"],
        ["dihydrotestosterone", "dht"],
        ["estradiol", "17-beta-estradiol"],
    ],
    "parp": [
        ["olaparib", "azd-2281"],
        ["rucaparib"],
        ["niraparib"],
        ["talazoparib"],
        ["veliparib"],
    ],
    "hsp90": [
        ["geldanamycin"],
        ["tanespimycin", "17-aag"],
        ["alvespimycin", "17-dmag"],
        ["ganetespib"],
        ["luminespib", "nvp-auy922"],
        ["radicicol"],
    ],
    "apoptosis": [
        ["nutlin-3", "nutlin-3a"],
        ["abt-737"],
        ["navitoclax", "abt-263"],
        ["venetoclax", "abt-199"],
        ["obatoclax"],
    ],
}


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
    if "cell_iname" not in combined.columns and "cell_id" in combined.columns:
        combined["cell_iname"] = combined["cell_id"]
    # Deduplicate by sig_id in case of overlap between phases
    before = len(combined)
    combined = combined.drop_duplicates(subset=["sig_id"])
    dropped = before - len(combined)
    print(f"Loaded {before:,} rows; dropped {dropped:,} duplicate sig_ids; using {len(combined):,}")
    return combined


def load_cell_info() -> pd.DataFrame:
    dfs = []
    for phase, path in CELL_INFO_FILES:
        if not path.exists():
            continue
        df = pd.read_csv(path, sep="\t", compression="gzip", low_memory=False)
        df["phase"] = phase
        dfs.append(df)
    combined = pd.concat(dfs, ignore_index=True)
    # Prefer Phase 1 rows when the same cell_id appears in both
    combined = combined.drop_duplicates(subset=["cell_id"], keep="first")
    return combined


def per_cell_coverage(sig_df: pd.DataFrame) -> pd.DataFrame:
    trt = sig_df[sig_df["pert_type"] == "trt_cp"].copy()
    rows = []
    for cell in TARGET_CELLS:
        sub = trt[trt["cell_iname"] == cell]
        n_sigs = len(sub)
        n_cpds = sub["pert_iname"].nunique()
        density = n_sigs / n_cpds if n_cpds else 0
        # Dose / time: use pert_idose / pert_itime where available
        dose_col = "pert_idose" if "pert_idose" in sub.columns else None
        time_col = "pert_itime" if "pert_itime" in sub.columns else None
        n_doses = sub[dose_col].nunique() if dose_col else None
        n_times = sub[time_col].nunique() if time_col else None
        rows.append({
            "cell": cell,
            "trt_cp_sigs": n_sigs,
            "unique_cpds": n_cpds,
            "sigs_per_cpd": round(density, 2),
            "n_doses": n_doses,
            "n_timepoints": n_times,
        })
    return pd.DataFrame(rows)


def panel_coverage(sig_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """For each cell line and drug class, count how many panel drugs have at
    least one signature. Also return a per-drug hit map for the hero pick."""
    trt = sig_df[sig_df["pert_type"] == "trt_cp"].copy()
    trt["pert_iname_l"] = trt["pert_iname"].fillna("").str.lower()

    rows = []
    drug_hit_map: dict[str, dict[str, int]] = {c: {} for c in TARGET_CELLS}
    for cell in TARGET_CELLS:
        sub = trt[trt["cell_iname"] == cell]
        inames = set(sub["pert_iname_l"].unique())
        row = {"cell": cell}
        for klass, drugs in ONCOLOGY_PANEL.items():
            hits = 0
            total = len(drugs)
            for aliases in drugs:
                alias_set = {a.lower() for a in aliases}
                matched = inames & alias_set
                if matched:
                    hits += 1
                    canonical = aliases[0]
                    n = sub[sub["pert_iname_l"].isin(alias_set)].shape[0]
                    drug_hit_map[cell][canonical] = n
            row[klass] = f"{hits}/{total}"
        rows.append(row)
    return pd.DataFrame(rows), drug_hit_map


def top_replicated_per_cell(sig_df: pd.DataFrame, top_n: int = 10) -> dict:
    trt = sig_df[sig_df["pert_type"] == "trt_cp"]
    out = {}
    for cell in TARGET_CELLS:
        sub = trt[trt["cell_iname"] == cell]
        top = sub["pert_iname"].value_counts().head(top_n)
        out[cell] = top
    return out


def cell_context(cell_df: pd.DataFrame) -> pd.DataFrame:
    want_cols_candidates = [
        "cell_id", "cell_type", "primary_site", "subtype", "sample_type",
        "cell_histology", "cell_lineage", "donor_tumor_phase", "modification",
    ]
    cols = [c for c in want_cols_candidates if c in cell_df.columns]
    sub = cell_df[cell_df["cell_id"].isin(TARGET_CELLS)][cols]
    return sub.sort_values("cell_id").reset_index(drop=True)


def main() -> None:
    print("=" * 72)
    print("LOADING sig_info...")
    print("=" * 72)
    sig_df = load_all_sig_info()
    print()

    print("=" * 72)
    print("PER-CELL COVERAGE (trt_cp only)")
    print("=" * 72)
    cov = per_cell_coverage(sig_df)
    cov = cov.sort_values("trt_cp_sigs", ascending=False)
    print(tabulate(cov, headers="keys", tablefmt="github", showindex=False))
    print()

    print("=" * 72)
    print("ONCOLOGY PANEL COVERAGE (drugs-hit / drugs-in-class)")
    print("=" * 72)
    panel, hit_map = panel_coverage(sig_df)
    panel = panel.set_index("cell").loc[cov["cell"].tolist()].reset_index()
    print(tabulate(panel, headers="keys", tablefmt="github", showindex=False))
    print()

    print("=" * 72)
    print("ONCOLOGY PANEL — SIGNATURE COUNTS PER HIT DRUG")
    print("=" * 72)
    for cell in cov["cell"].tolist():
        hits = hit_map[cell]
        if not hits:
            continue
        print(f"\n{cell} (total unique oncology-panel drugs hit: {len(hits)}):")
        top = sorted(hits.items(), key=lambda kv: -kv[1])[:15]
        for d, n in top:
            print(f"  {d:>22}: {n:>4} sigs")
    print()

    print("=" * 72)
    print("TOP 10 MOST-REPLICATED COMPOUNDS PER CELL (any compound, not just panel)")
    print("=" * 72)
    tops = top_replicated_per_cell(sig_df, top_n=10)
    for cell in cov["cell"].tolist():
        print(f"\n{cell}:")
        for name, n in tops[cell].items():
            print(f"  {name!r:>40}: {n}")
    print()

    print("=" * 72)
    print("CELL_INFO CONTEXT")
    print("=" * 72)
    cell_df = load_cell_info()
    ctx = cell_context(cell_df)
    print(tabulate(ctx, headers="keys", tablefmt="github", showindex=False))
    print()


if __name__ == "__main__":
    main()
