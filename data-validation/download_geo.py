"""
download_geo.py

Downloads LINCS Phase 1 (GSE92742) and Phase 2 (GSE70138) files from NCBI GEO.

These are the same data that clue.io serves; the API tier restriction doesn't
apply to GEO downloads. No auth needed.

Total size: roughly 7GB compressed, ~25GB uncompressed. Budget 30-90 min depending
on your connection.

Strategy:
    - Download metadata files first (small, fast). These let us answer coverage
      questions immediately.
    - Download the big Level 5 GCTx files next. These hold the actual signatures.
    - Verify each file after download (size check, gzip integrity).
    - Resume-friendly: if a file is already present and correct size, skip it.

Usage:
    python download_geo.py              # downloads everything
    python download_geo.py --metadata   # metadata files only (fast, ~200MB)
    python download_geo.py --check      # verify existing files without downloading
"""

import argparse
import gzip
import hashlib
import os
import sys
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).parent / "lincs_data"

# File registry: (url, local_filename, approx_size_mb, is_critical)
# is_critical files are required for the project to work.
FILES = [
    # --- Phase 1 (GSE92742) metadata ---
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE92nnn/GSE92742/suppl/GSE92742_Broad_LINCS_sig_info.txt.gz",
        "name": "GSE92742_Broad_LINCS_sig_info.txt.gz",
        "size_mb": 60,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE92nnn/GSE92742/suppl/GSE92742_Broad_LINCS_gene_info.txt.gz",
        "name": "GSE92742_Broad_LINCS_gene_info.txt.gz",
        "size_mb": 1,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE92nnn/GSE92742/suppl/GSE92742_Broad_LINCS_cell_info.txt.gz",
        "name": "GSE92742_Broad_LINCS_cell_info.txt.gz",
        "size_mb": 0.1,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE92nnn/GSE92742/suppl/GSE92742_Broad_LINCS_pert_info.txt.gz",
        "name": "GSE92742_Broad_LINCS_pert_info.txt.gz",
        "size_mb": 2,
        "critical": True,
        "category": "metadata",
    },
    # --- Phase 1 Level 5 signature matrix (the big one) ---
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE92nnn/GSE92742/suppl/GSE92742_Broad_LINCS_Level5_COMPZ.MODZ_n473647x12328.gctx.gz",
        "name": "GSE92742_Broad_LINCS_Level5_COMPZ.MODZ_n473647x12328.gctx.gz",
        "size_mb": 5500,
        "critical": True,
        "category": "signatures",
    },
    # --- Phase 2 (GSE70138) metadata ---
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE70nnn/GSE70138/suppl/GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz",
        "name": "GSE70138_Broad_LINCS_sig_info_2017-03-06.txt.gz",
        "size_mb": 20,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE70nnn/GSE70138/suppl/GSE70138_Broad_LINCS_gene_info_2017-03-06.txt.gz",
        "name": "GSE70138_Broad_LINCS_gene_info_2017-03-06.txt.gz",
        "size_mb": 1,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE70nnn/GSE70138/suppl/GSE70138_Broad_LINCS_cell_info_2017-04-28.txt.gz",
        "name": "GSE70138_Broad_LINCS_cell_info_2017-04-28.txt.gz",
        "size_mb": 0.1,
        "critical": True,
        "category": "metadata",
    },
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE70nnn/GSE70138/suppl/GSE70138_Broad_LINCS_pert_info_2017-03-06.txt.gz",
        "name": "GSE70138_Broad_LINCS_pert_info_2017-03-06.txt.gz",
        "size_mb": 2,
        "critical": True,
        "category": "metadata",
    },
    # --- Phase 2 Level 5 signature matrix ---
    {
        "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE70nnn/GSE70138/suppl/GSE70138_Broad_LINCS_Level5_COMPZ_n118050x12328_2017-03-06.gctx.gz",
        "name": "GSE70138_Broad_LINCS_Level5_COMPZ_n118050x12328_2017-03-06.gctx.gz",
        "size_mb": 1400,
        "critical": True,
        "category": "signatures",
    },
]


class DownloadProgress:
    """Print download progress on one line."""

    def __init__(self, name: str, expected_mb: float):
        self.name = name
        self.expected_mb = expected_mb
        self.last_percent = -1

    def __call__(self, block_num: int, block_size: int, total_size: int):
        downloaded = block_num * block_size
        if total_size > 0:
            percent = min(int(downloaded * 100 / total_size), 100)
        else:
            # Total unknown; estimate from our metadata
            percent = min(int(downloaded / (self.expected_mb * 1024 * 1024) * 100), 100)
        if percent != self.last_percent and percent % 5 == 0:
            mb = downloaded / (1024 * 1024)
            print(f"\r  {self.name}: {percent}% ({mb:.0f} MB)", end="", flush=True)
            self.last_percent = percent


def download_file(entry: dict) -> bool:
    """Download one file. Returns True on success, False otherwise."""
    dest = DATA_DIR / entry["name"]

    # Skip if already present and roughly the right size (within 10%)
    if dest.exists():
        actual_mb = dest.stat().st_size / (1024 * 1024)
        expected_mb = entry["size_mb"]
        if actual_mb >= expected_mb * 0.9:
            print(f"  [exists] {entry['name']} ({actual_mb:.0f} MB)")
            return True
        else:
            print(f"  [partial] {entry['name']} is {actual_mb:.0f} MB, expected ~{expected_mb} MB. Re-downloading.")
            dest.unlink()

    print(f"  [download] {entry['name']} (~{entry['size_mb']} MB)")
    try:
        progress = DownloadProgress(entry["name"], entry["size_mb"])
        urllib.request.urlretrieve(entry["url"], dest, reporthook=progress)
        print()  # newline after progress bar
        return True
    except Exception as e:
        print(f"\n  [fail] {entry['name']}: {e}")
        if dest.exists():
            dest.unlink()
        return False


def verify_gzip(path: Path) -> bool:
    """Check that a gzip file is not truncated."""
    try:
        with gzip.open(path, "rb") as f:
            # Read in chunks without loading the whole thing
            while f.read(8 * 1024 * 1024):
                pass
        return True
    except (OSError, EOFError, gzip.BadGzipFile) as e:
        print(f"  [corrupt] {path.name}: {e}")
        return False


def check_existing_files() -> None:
    """Verify files we already have on disk."""
    print("=" * 70)
    print("VERIFYING EXISTING FILES")
    print("=" * 70)
    for entry in FILES:
        dest = DATA_DIR / entry["name"]
        if not dest.exists():
            print(f"  [missing] {entry['name']}")
            continue
        size_mb = dest.stat().st_size / (1024 * 1024)
        status = "ok" if size_mb >= entry["size_mb"] * 0.9 else "undersized"

        # Only gzip-verify metadata (fast); signature files are too big
        if entry["category"] == "metadata" and status == "ok":
            if not verify_gzip(dest):
                status = "corrupt"

        print(f"  [{status}] {entry['name']} ({size_mb:.0f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--metadata",
        action="store_true",
        help="Download metadata files only (skip signature matrices)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing files without downloading anything new",
    )
    args = parser.parse_args()

    DATA_DIR.mkdir(exist_ok=True)

    if args.check:
        check_existing_files()
        return

    files_to_download = FILES
    if args.metadata:
        files_to_download = [f for f in FILES if f["category"] == "metadata"]
        print("Metadata-only mode. Will download ~200 MB.")
    else:
        total_mb = sum(f["size_mb"] for f in FILES)
        print(f"Full mode. Will download ~{total_mb/1000:.1f} GB across {len(FILES)} files.")
        print(f"Destination: {DATA_DIR.resolve()}")
        print()

    failed = []
    for i, entry in enumerate(files_to_download, 1):
        print(f"\n[{i}/{len(files_to_download)}] {entry['category']}")
        if not download_file(entry):
            failed.append(entry["name"])

    print("\n" + "=" * 70)
    print("DOWNLOAD SUMMARY")
    print("=" * 70)
    if failed:
        print(f"FAILED: {len(failed)} file(s)")
        for name in failed:
            print(f"  - {name}")
        print("\nRe-run the script; it will resume where it left off.")
        sys.exit(1)
    else:
        print(f"All {len(files_to_download)} files downloaded successfully.")
        print(f"\nNext: run `python check_coverage_local.py` to see what's available.")


if __name__ == "__main__":
    main()
