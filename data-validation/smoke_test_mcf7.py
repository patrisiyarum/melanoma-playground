"""
smoke_test_mcf7.py

End-to-end smoke test for the MCF7 hero pair. Verifies the pipeline works:
sig_info selection -> GCTx column-subset parse -> landmark gene annotation ->
biological sanity check.

What it should show if everything is wired up right:
  - Estradiol signatures in MCF7 have TFF1, PGR, GREB1 UP (canonical ER targets)
  - Fulvestrant signatures in MCF7 have those genes near zero or DOWN
  - DMSO control signature is noise around 0
  - Cosine similarity: estradiol-vs-estradiol > 0, estradiol-vs-fulvestrant < 0

Read-only.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from cmapPy.pandasGEXpress.parse_gctx import parse

DATA_DIR = Path(__file__).parent / "lincs_data"

SIG_INFO_P2 = DATA_DIR / "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz"
GENE_INFO_P2 = DATA_DIR / "GSE70138_Broad_LINCS_gene_info_2017-03-06.txt.gz"
GCTX_P2 = DATA_DIR / "GSE70138_Broad_LINCS_Level5_COMPZ_n118050x12328_2017-03-06.gctx"

# Canonical ER target genes — should go UP on estradiol, near 0/DOWN on fulvestrant
ER_TARGETS = ["TFF1", "PGR", "GREB1", "PDZK1"]


def pick_signatures(sig_df: pd.DataFrame) -> pd.DataFrame:
    """Pick up to 3 MCF7 signatures for each of: estradiol, fulvestrant, DMSO."""
    cell = "MCF7"
    picks = []
    for drug, ptype in [
        ("estradiol", "trt_cp"),
        ("fulvestrant", "trt_cp"),
        ("DMSO", "ctl_vehicle"),
    ]:
        sub = sig_df[
            (sig_df["cell_id"] == cell)
            & (sig_df["pert_iname"].str.lower() == drug.lower())
            & (sig_df["pert_type"] == ptype)
        ].head(3)
        picks.append(sub)
    return pd.concat(picks, ignore_index=True)


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))


def main() -> None:
    if not GCTX_P2.exists():
        raise SystemExit(f"Missing {GCTX_P2.name}. Finish the download first.")

    print("=" * 72)
    print("Loading sig_info (Phase 2)")
    print("=" * 72)
    sig_df = pd.read_csv(SIG_INFO_P2, sep="\t", compression="gzip", low_memory=False)
    if "cell_id" not in sig_df.columns and "cell_iname" in sig_df.columns:
        sig_df["cell_id"] = sig_df["cell_iname"]
    print(f"Phase 2 sig_info rows: {len(sig_df):,}")

    print("\nLoading gene_info (Phase 2)")
    gene_df = pd.read_csv(GENE_INFO_P2, sep="\t", compression="gzip", low_memory=False)
    print(f"Phase 2 gene_info rows: {len(gene_df):,}")
    print(f"Columns: {list(gene_df.columns)}")

    # Landmark genes only (pr_is_lm == 1)
    if "pr_is_lm" in gene_df.columns:
        landmarks = gene_df[gene_df["pr_is_lm"] == 1].copy()
        print(f"Landmark genes (pr_is_lm=1): {len(landmarks):,}")
    else:
        landmarks = gene_df.copy()
        print("(No pr_is_lm column; using all genes)")

    picks = pick_signatures(sig_df)
    print(f"\nPicked {len(picks)} signatures for smoke test:")
    for _, r in picks.iterrows():
        print(f"  {r['sig_id']}  {r['pert_iname']:>14}  {r['pert_type']:>12}  dose={r.get('pert_idose','?')}  time={r.get('pert_itime','?')}")

    cids = picks["sig_id"].tolist()
    print(f"\nLoading {len(cids)} columns from GCTx (this should be fast — column subset)...")
    gctx = parse(str(GCTX_P2), cid=cids)
    data = gctx.data_df  # rows = genes (pr_gene_id), cols = sig_id
    print(f"Loaded matrix: {data.shape[0]:,} genes x {data.shape[1]} signatures")

    # Annotate rows with gene symbols
    gene_id_col = "pr_gene_id" if "pr_gene_id" in gene_df.columns else gene_df.columns[0]
    symbol_col = "pr_gene_symbol" if "pr_gene_symbol" in gene_df.columns else None
    gene_map = dict(zip(gene_df[gene_id_col].astype(str), gene_df[symbol_col] if symbol_col else gene_df[gene_id_col]))
    data.index = data.index.astype(str).map(gene_map)

    # Restrict to landmark genes for the readout
    lm_symbols = set(landmarks[symbol_col].astype(str)) if symbol_col else set(data.index)
    data_lm = data[data.index.isin(lm_symbols)]
    print(f"Landmark-gene matrix: {data_lm.shape[0]:,} x {data_lm.shape[1]}")

    print("\n" + "=" * 72)
    print("ER TARGET GENE Z-SCORES (expect: estradiol UP, fulvestrant DOWN/~0, DMSO ~0)")
    print("=" * 72)
    target_rows = data.reindex(ER_TARGETS)
    annotated = picks.set_index("sig_id").loc[cids, ["pert_iname", "pert_type", "pert_idose", "pert_itime"]]
    # Transpose: cols=sig_id -> rows for pretty printing with drug labels
    tbl = target_rows.T.join(annotated)
    print(tbl.to_string())

    print("\n" + "=" * 72)
    print("TOP 10 UP / DOWN LANDMARK GENES for the first estradiol signature")
    print("=" * 72)
    est_ids = picks.loc[picks["pert_iname"].str.lower() == "estradiol", "sig_id"].tolist()
    if est_ids:
        sig = data_lm[est_ids[0]].dropna().sort_values()
        print(f"\nSignature: {est_ids[0]}")
        print("\nTop 10 DOWN (most negative z-score):")
        print(sig.head(10).to_string())
        print("\nTop 10 UP (most positive z-score):")
        print(sig.tail(10)[::-1].to_string())

    print("\n" + "=" * 72)
    print("COSINE SIMILARITY on landmark-gene signatures")
    print("=" * 72)
    print("(Expect: estradiol-vs-estradiol > 0, estradiol-vs-fulvestrant < 0)")
    sid_by_drug = {d: picks.loc[picks["pert_iname"].str.lower() == d, "sig_id"].tolist() for d in ["estradiol", "fulvestrant", "dmso"]}
    pairs = [
        ("estradiol[0] vs estradiol[1]", sid_by_drug["estradiol"][:2]),
        ("estradiol[0] vs fulvestrant[0]", [sid_by_drug["estradiol"][0], sid_by_drug["fulvestrant"][0]]),
        ("estradiol[0] vs dmso[0]", [sid_by_drug["estradiol"][0], sid_by_drug["dmso"][0]]),
        ("fulvestrant[0] vs fulvestrant[1]", sid_by_drug["fulvestrant"][:2]),
    ]
    for label, ids in pairs:
        if len(ids) < 2:
            print(f"  {label}: skipped (missing sigs)")
            continue
        v1 = data_lm[ids[0]].dropna().values
        v2 = data_lm[ids[1]].dropna().values
        n = min(len(v1), len(v2))
        print(f"  {label}: cosine = {cosine(v1[:n], v2[:n]):+.3f}")

    print("\nSmoke test done.")


if __name__ == "__main__":
    main()
