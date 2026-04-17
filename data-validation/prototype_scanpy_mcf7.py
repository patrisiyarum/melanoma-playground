"""
prototype_scanpy_mcf7.py

End-to-end prototype of the "all perturbations on MCF7, projected into 2D"
feature using scanpy. Builds an AnnData where each MCF7 trt_cp signature is
an "obs" and the 978 landmark genes are "var". Runs PCA -> cosine-neighbors
-> UMAP -> Leiden, then extracts per-cluster marker genes and top drugs.

Uses Phase 2 data only (12.7k MCF7 sigs) since Phase 1 is still downloading.

Outputs:
  - scanpy_mcf7_phase2.h5ad (cached AnnData)
  - scanpy_mcf7_phase2_umap.png (UMAP colored by Leiden cluster)
  - stdout: cluster sizes, top drugs per cluster, top marker genes per cluster
"""

from __future__ import annotations

import time
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc
from cmapPy.pandasGEXpress.parse_gctx import parse

DATA_DIR = Path(__file__).parent / "lincs_data"
OUT_DIR = Path(__file__).parent / "scanpy_out"
OUT_DIR.mkdir(exist_ok=True)

SIG_INFO = DATA_DIR / "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz"
GENE_INFO = DATA_DIR / "GSE70138_Broad_LINCS_gene_info_2017-03-06.txt.gz"
GCTX = DATA_DIR / "GSE70138_Broad_LINCS_Level5_COMPZ_n118050x12328_2017-03-06.gctx"

H5AD = OUT_DIR / "scanpy_mcf7_phase2.h5ad"
UMAP_PNG = OUT_DIR / "scanpy_mcf7_phase2_umap.png"

sc.settings.verbosity = 2
sc.settings.figdir = str(OUT_DIR)


def tic() -> float:
    return time.time()


def toc(t0: float, label: str) -> None:
    print(f"  [{label}] {time.time() - t0:.1f}s")


def build_anndata() -> ad.AnnData:
    print("=" * 72)
    print("Building AnnData for MCF7 trt_cp signatures (Phase 2)")
    print("=" * 72)

    t0 = tic()
    sig_df = pd.read_csv(SIG_INFO, sep="\t", compression="gzip", low_memory=False)
    gene_df = pd.read_csv(GENE_INFO, sep="\t", compression="gzip", low_memory=False)
    toc(t0, "metadata load")

    mcf7 = sig_df[(sig_df["cell_id"] == "MCF7") & (sig_df["pert_type"] == "trt_cp")].copy()
    print(f"  MCF7 trt_cp signatures: {len(mcf7):,} across {mcf7['pert_iname'].nunique():,} unique compounds")

    landmarks = gene_df[gene_df["pr_is_lm"] == 1].copy()
    print(f"  Landmark genes: {len(landmarks):,}")

    t0 = tic()
    cids = mcf7["sig_id"].tolist()
    rids = landmarks["pr_gene_id"].astype(str).tolist()
    gctx = parse(str(GCTX), cid=cids, rid=rids)
    toc(t0, "parse gctx subset")

    data = gctx.data_df  # rows = pr_gene_id, cols = sig_id
    print(f"  Loaded matrix: {data.shape[0]:,} genes x {data.shape[1]:,} sigs")

    # AnnData: obs = signatures (transpose so rows are sigs), var = genes
    X = data.T.values.astype(np.float32)
    obs = mcf7.set_index("sig_id").loc[data.columns]
    var = landmarks.set_index("pr_gene_id").loc[data.index.astype(int)]
    var.index = var.index.astype(str)

    adata = ad.AnnData(X=X, obs=obs, var=var)
    print(f"  AnnData: {adata.shape} (obs=sigs, var=landmark genes)")
    return adata


def run_pipeline(adata: ad.AnnData) -> ad.AnnData:
    print("\n" + "=" * 72)
    print("Running scanpy pipeline (PCA -> cosine neighbors -> UMAP -> Leiden)")
    print("=" * 72)

    t0 = tic()
    sc.pp.pca(adata, n_comps=50, use_highly_variable=False)
    toc(t0, "PCA (50 comps, all 978 genes)")

    t0 = tic()
    sc.pp.neighbors(adata, n_neighbors=15, metric="cosine", use_rep="X_pca")
    toc(t0, "cosine neighbors")

    t0 = tic()
    sc.tl.umap(adata, min_dist=0.3)
    toc(t0, "UMAP")

    t0 = tic()
    sc.tl.leiden(adata, resolution=1.0, flavor="igraph", n_iterations=2, directed=False)
    toc(t0, "Leiden")
    print(f"  Clusters found: {adata.obs['leiden'].nunique()}")

    return adata


def cluster_report(adata: ad.AnnData, top_drugs: int = 8) -> None:
    print("\n" + "=" * 72)
    print("CLUSTER SIZES AND TOP DRUGS PER CLUSTER")
    print("=" * 72)

    sizes = adata.obs["leiden"].value_counts().sort_index()
    for cluster_id, n in sizes.items():
        sub = adata.obs[adata.obs["leiden"] == cluster_id]
        top_cpds = sub["pert_iname"].value_counts().head(top_drugs)
        print(f"\n  Cluster {cluster_id}: {n:,} signatures, {sub['pert_iname'].nunique():,} unique cpds")
        for cpd, k in top_cpds.items():
            print(f"    {cpd:>28}  x{k}")


def marker_gene_report(adata: ad.AnnData, top_genes: int = 10) -> None:
    print("\n" + "=" * 72)
    print("TOP MARKER GENES PER CLUSTER (rank_genes_groups, t-test)")
    print("=" * 72)

    t0 = tic()
    sc.tl.rank_genes_groups(adata, groupby="leiden", method="t-test")
    toc(t0, "rank_genes_groups")

    # Resolve gene_id -> symbol
    symbol = adata.var["pr_gene_symbol"].to_dict()

    clusters = adata.obs["leiden"].cat.categories if hasattr(adata.obs["leiden"], "cat") else sorted(adata.obs["leiden"].unique())
    for c in clusters:
        names = adata.uns["rank_genes_groups"]["names"][c][:top_genes]
        scores = adata.uns["rank_genes_groups"]["scores"][c][:top_genes]
        syms = [f"{symbol.get(n, n)}({s:+.1f})" for n, s in zip(names, scores)]
        print(f"  Cluster {c:>2}: {', '.join(syms)}")


def plot_umap(adata: ad.AnnData) -> None:
    print("\n" + "=" * 72)
    print("Plotting UMAP")
    print("=" * 72)
    sc.pl.umap(
        adata,
        color="leiden",
        legend_loc="on data",
        legend_fontsize=7,
        save="_scanpy_mcf7_phase2_leiden.png",
        show=False,
    )
    # scanpy prepends 'umap' to the savename in figdir
    print(f"  Saved to {OUT_DIR}/")


def main() -> None:
    if H5AD.exists():
        print(f"Loading cached AnnData from {H5AD}")
        adata = ad.read_h5ad(H5AD)
    else:
        adata = build_anndata()
        adata = run_pipeline(adata)
        adata.write_h5ad(H5AD)
        print(f"\nCached to {H5AD} ({H5AD.stat().st_size / 1e6:.1f} MB)")

    cluster_report(adata, top_drugs=8)
    marker_gene_report(adata, top_genes=10)
    plot_umap(adata)


if __name__ == "__main__":
    main()
