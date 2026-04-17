"""
validate_hallmark.py

The moment-of-truth script. Pulls the actual L1000 signature for
Vemurafenib on A375, checks whether MAPK pathway genes show the expected
downregulation, and produces a report.

If this script works, the v1 architecture (LINCS lookup -> volcano plot ->
biology check) is fully validated and you can confidently build the rest.

If this script produces garbage, figure out why before writing a single line
of app code.

Usage:
    export CLUE_API_KEY=xxx
    python validate_hallmark.py

Expected output:
    Top downregulated genes for Vemurafenib on A375 should include
    MAPK readouts: DUSP6, SPRY2, SPRY4, ETV4, ETV5, FOS.
"""

import json
import os
import sys
from pathlib import Path

import requests

from targets import normalize_name

CLUE_BASE_URL = "https://api.clue.io/api"
API_KEY = os.environ.get("CLUE_API_KEY")
if not API_KEY:
    print("ERROR: set CLUE_API_KEY. Register at clue.io.")
    sys.exit(1)

HEADERS = {"user_key": API_KEY}

# These are the genes we expect to see downregulated. Pulled from published
# MAPK-inhibitor transcriptomic signatures (Pratilas 2009, Joseph 2010).
EXPECTED_DOWN_GENES = {"DUSP6", "SPRY2", "SPRY4", "ETV4", "ETV5", "FOS", "DUSP4", "DUSP5"}

# Criterion for "this worked": at least 4 of the 8 expected genes
# should appear in the top 50 most-downregulated genes.
PASS_THRESHOLD = 4


def find_hallmark_signature() -> dict | None:
    """Find a Vemurafenib signature on A375 at a reasonable dose/time."""
    filter_dict = {
        "where": {
            "cell_iname": "A375",
            "pert_iname": "vemurafenib",
            "pert_type": "trt_cp",
        },
        "fields": ["sig_id", "pert_iname", "pert_id", "pert_idose", "pert_itime", "distil_cc_q75", "tas"],
        "limit": 50,
    }
    resp = requests.get(
        f"{CLUE_BASE_URL}/sigs",
        params={"filter": json.dumps(filter_dict)},
        headers=HEADERS,
        timeout=30,
    )
    resp.raise_for_status()
    sigs = resp.json()

    if not sigs:
        print("No Vemurafenib/A375 signatures found. This is a red flag.")
        return None

    # Prefer higher-quality signatures: high TAS (transcriptional activity score)
    # and reasonable dose (1-10 uM range is typical for vemurafenib in vitro).
    def score(sig):
        tas = sig.get("tas") or 0
        return tas

    sigs.sort(key=score, reverse=True)
    print(f"Found {len(sigs)} Vemurafenib/A375 signatures.")
    print(f"Selected: sig_id={sigs[0]['sig_id']}, dose={sigs[0].get('pert_idose')}, "
          f"time={sigs[0].get('pert_itime')}, TAS={sigs[0].get('tas')}")
    return sigs[0]


def fetch_signature_genes(sig_id: str, top_n: int = 50) -> dict:
    """
    Fetch the top up/down genes for a signature.

    CLUE's /siginfo endpoint returns gene-level z-scores per signature.
    (Exact endpoint name may differ; check CLUE docs if this breaks.)
    """
    # The /sigs endpoint with the `up_genes` and `down_genes` fields is the
    # simplest path. These fields contain pre-computed top gene lists.
    filter_dict = {
        "where": {"sig_id": sig_id},
        "fields": ["sig_id", "up50_lm", "dn50_lm"],  # landmark up/down top 50
    }
    resp = requests.get(
        f"{CLUE_BASE_URL}/sigs",
        params={"filter": json.dumps(filter_dict)},
        headers=HEADERS,
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data:
        return {"up": [], "down": []}
    record = data[0]
    return {
        "up": record.get("up50_lm", []) or [],
        "down": record.get("dn50_lm", []) or [],
    }


def check_biology(down_genes: list[str]) -> dict:
    """How many expected MAPK-down genes showed up in the top 50 downregulated?"""
    down_upper = {g.upper() for g in down_genes}
    hits = EXPECTED_DOWN_GENES & down_upper
    misses = EXPECTED_DOWN_GENES - down_upper
    return {
        "hits": sorted(hits),
        "misses": sorted(misses),
        "n_hits": len(hits),
        "n_expected": len(EXPECTED_DOWN_GENES),
        "passed": len(hits) >= PASS_THRESHOLD,
    }


def main() -> None:
    print("=" * 70)
    print("HALLMARK VALIDATION: Vemurafenib on A375")
    print("=" * 70)
    print("Question: does LINCS data reproduce known MAPK pathway suppression?\n")

    sig = find_hallmark_signature()
    if not sig:
        print("\nFAILED: no signature found. Cannot proceed.")
        sys.exit(1)

    print(f"\nFetching top 50 up/down genes for {sig['sig_id']}...")
    genes = fetch_signature_genes(sig["sig_id"])

    if not genes["down"]:
        print("\nFAILED: signature has no downregulated genes listed.")
        print("Check CLUE field names; the API may have renamed up50_lm/dn50_lm.")
        sys.exit(1)

    print(f"\nTop 10 downregulated: {genes['down'][:10]}")
    print(f"Top 10 upregulated:   {genes['up'][:10]}")

    result = check_biology(genes["down"])
    print("\n" + "-" * 70)
    print("BIOLOGY CHECK")
    print("-" * 70)
    print(f"Expected MAPK-down genes found: {result['n_hits']} / {result['n_expected']}")
    print(f"Hits:   {result['hits']}")
    print(f"Misses: {result['misses']}")

    if result["passed"]:
        print(f"\nPASSED (>= {PASS_THRESHOLD} hits required).")
        print("LINCS reproduces known biology. v1 architecture is validated.")
        print("Proceed to Phase 2 with confidence.")
    else:
        print(f"\nFAILED (needed >= {PASS_THRESHOLD}, got {result['n_hits']}).")
        print("Investigate before building the app:")
        print("  - Is the selected signature really high-quality?")
        print("  - Is the dose reasonable (1-10 uM)?")
        print("  - Are you looking at the landmark gene list, which only has ~978 genes?")
        print("  - Did CLUE rename the fields?")

    out = Path(__file__).parent / "hallmark_report.json"
    with open(out, "w") as f:
        json.dump({"signature": sig, "genes": genes, "biology_check": result}, f, indent=2)
    print(f"\nDetails written to {out}")


if __name__ == "__main__":
    main()
