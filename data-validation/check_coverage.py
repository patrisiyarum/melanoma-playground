"""
check_coverage.py

Queries the CLUE API (clue.io) to find out whether LINCS L1000 has signatures
for every (cell_line, drug) pair we care about.

Prerequisites:
    1. Register a free account at https://clue.io/register
    2. Go to clue.io/developer-resources to get your API key
    3. Export it: `export CLUE_API_KEY=xxxxxxxxxxxxx`
    4. Install deps: `pip install requests pandas tabulate`
    5. Run: `python check_coverage.py`

What this does:
    For each cell line in targets.py, asks CLUE: "what compounds have been
    profiled on this cell line in LINCS L1000?" Then checks our drug list
    against that.

What you should see if LINCS coverage is good:
    A375 + Vemurafenib: FOUND
    A375 + Trametinib:  FOUND
    A375 + DMSO:        FOUND
    MEWO + Vemurafenib: FOUND (this is the critical negative control)
    ...

What to do if coverage is bad:
    - If A375 + Vemurafenib is missing, something is wrong with the query.
      That pair definitely exists in LINCS.
    - If rare cell lines like CHL-1 are missing, drop them from the curated
      list and move on.
    - If none of the MEK inhibitors are there for SK-MEL-2, reconsider
      including NRAS-mutant lines in v1.

Output:
    A coverage table printed to stdout, and a JSON file at
    ./coverage_report.json with the raw findings.
"""

import json
import os
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

import requests
from tabulate import tabulate

from targets import CELL_LINES, DRUGS, GROUND_TRUTH_PAIRS, normalize_name

CLUE_BASE_URL = "https://api.clue.io/api"
API_KEY = os.environ.get("CLUE_API_KEY")

if not API_KEY:
    print("ERROR: Set CLUE_API_KEY environment variable. Get a key at clue.io.")
    sys.exit(1)

HEADERS = {"user_key": API_KEY}
OUTPUT_PATH = Path(__file__).parent / "coverage_report.json"


def query_clue(endpoint: str, filter_dict: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Query the CLUE API with a Loopback-style filter.

    CLUE expects the filter JSON to be URL-encoded as a single 'filter' query param.
    Passing it via requests' params= sometimes double-encodes or mangles the JSON,
    so we build the URL manually.
    """
    filter_json = json.dumps(filter_dict)
    encoded = urllib.parse.quote(filter_json)
    url = f"{CLUE_BASE_URL}/{endpoint}?filter={encoded}"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    if resp.status_code != 200:
        print(f"  ! HTTP {resp.status_code}: {resp.text[:200]}")
        resp.raise_for_status()
    return resp.json()


def find_signatures_for_cell_line(cell_search_names: list[str]) -> list[dict[str, Any]]:
    """Return all compound signatures on a given cell line."""
    for name in cell_search_names:
        filter_dict = {
            "where": {
                "cell_iname": name,
                "pert_type": "trt_cp",
            },
            "fields": ["sig_id", "pert_iname", "pert_id", "cell_iname", "pert_idose", "pert_itime"],
            "limit": 10000,
        }
        try:
            results = query_clue("sigs", filter_dict)
            print(f"  Query with cell_iname={name!r}: {len(results)} results")
            if results:
                return results
        except requests.HTTPError as e:
            print(f"  ! HTTP error querying {name}: {e}")
            continue
    return []


def check_drug_coverage(
    signatures: list[dict[str, Any]],
    drug_search_names: list[str],
) -> list[dict[str, Any]]:
    """Return all signatures matching any of the search names for this drug."""
    normalized_targets = {normalize_name(n) for n in drug_search_names}
    matches = []
    for sig in signatures:
        pert_name = sig.get("pert_iname", "")
        if normalize_name(pert_name) in normalized_targets:
            matches.append(sig)
    return matches


def build_coverage_report() -> dict[str, Any]:
    """Walk every cell line, fetch signatures, check every drug."""
    report: dict[str, Any] = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "cell_lines": {},
        "ground_truth_status": [],
    }

    for cell in CELL_LINES:
        print(f"\nQuerying {cell['display']} ({cell['driver']})...")
        sigs = find_signatures_for_cell_line(cell["search_names"])
        print(f"  {len(sigs)} total compound signatures found")

        drug_coverage = {}
        for drug in DRUGS:
            matches = check_drug_coverage(sigs, drug["search_names"])
            drug_coverage[drug["display"]] = {
                "found": len(matches) > 0,
                "n_signatures": len(matches),
                "doses": sorted({m.get("pert_idose", "") for m in matches}),
                "times": sorted({m.get("pert_itime", "") for m in matches}),
                "priority": drug["priority"],
                "mechanism": drug["mechanism"],
            }

        report["cell_lines"][cell["display"]] = {
            "driver": cell["driver"],
            "total_signatures": len(sigs),
            "drug_coverage": drug_coverage,
        }
        time.sleep(0.5)  # be polite to the API

    # Check each ground-truth pair
    print("\n\nGround-truth pair check...")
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


def print_summary(report: dict[str, Any]) -> None:
    """Pretty-print the coverage report."""
    print("\n" + "=" * 70)
    print("COVERAGE SUMMARY")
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
                priority = cov["priority"]
                row.append("-" if priority == "low" else "MISS")
        rows.append(row)
    print(tabulate(rows, headers=header, tablefmt="github"))

    print("\n" + "=" * 70)
    print("GROUND-TRUTH PAIR STATUS")
    print("=" * 70)
    gt_rows = []
    for gt in report["ground_truth_status"]:
        status = "FOUND" if gt["found_in_lincs"] else "MISSING"
        gt_rows.append([
            gt["cell_line"],
            gt["drug"],
            gt["priority"],
            status,
            gt["n_signatures"],
        ])
    print(tabulate(
        gt_rows,
        headers=["Cell", "Drug", "Priority", "Status", "N signatures"],
        tablefmt="github",
    ))

    # Decision guide
    print("\n" + "=" * 70)
    print("DECISION GUIDE")
    print("=" * 70)
    critical_missing = [
        gt for gt in report["ground_truth_status"]
        if gt["priority"] == "critical" and not gt["found_in_lincs"]
    ]
    if not critical_missing:
        print("All critical ground-truth pairs found. LINCS plan is viable. Proceed.")
    else:
        print("WARNING: Critical ground-truth pairs missing from LINCS:")
        for m in critical_missing:
            print(f"  - {m['cell_line']} + {m['drug']}")
        print("\nThis may indicate: (1) name-matching bugs in targets.py,")
        print("(2) LINCS genuinely lacks coverage, or (3) API query issues.")
        print("Investigate before proceeding to Phase 2.")


def main() -> None:
    report = build_coverage_report()
    with open(OUTPUT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print_summary(report)
    print(f"\nFull report written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
