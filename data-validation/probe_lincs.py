"""
probe_lincs.py

Discovery script. Before we can fix check_coverage.py, we need to see what
the API actually returns. This script asks three questions:

1. Does A375 have ANY signatures at all (no pert filter)?
2. If yes, what do the first few look like? What fields are populated?
3. Can we find vemurafenib by substring match on pert_iname?

Run: python probe_lincs.py
"""

import json
import os
import sys
import urllib.parse
from collections import Counter

import requests

CLUE_BASE_URL = "https://api.clue.io/api"
API_KEY = os.environ.get("CLUE_API_KEY")
if not API_KEY:
    print("Set CLUE_API_KEY first.")
    sys.exit(1)

HEADERS = {"user_key": API_KEY}


def query(endpoint: str, filter_dict: dict) -> list:
    """Manual URL-encoded query."""
    encoded = urllib.parse.quote(json.dumps(filter_dict))
    url = f"{CLUE_BASE_URL}/{endpoint}?filter={encoded}"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    if resp.status_code != 200:
        print(f"  HTTP {resp.status_code}: {resp.text[:200]}")
        return []
    return resp.json()


def probe_1_any_signatures():
    """Does A375 have ANY signatures, regardless of pert_type?"""
    print("=" * 70)
    print("PROBE 1: Any signatures for A375 (no other filters)")
    print("=" * 70)

    result = query("sigs", {"where": {"cell_iname": "A375"}, "limit": 5})
    print(f"Found {len(result)} signatures (capped at 5)")
    if result:
        print("\nFirst signature's full record:")
        print(json.dumps(result[0], indent=2))
    return result


def probe_2_field_values(sample: list):
    """What are common values for key fields?"""
    if not sample:
        return
    print("\n" + "=" * 70)
    print("PROBE 2: Pull 200 A375 signatures, see what fields look like")
    print("=" * 70)

    result = query("sigs", {"where": {"cell_iname": "A375"}, "limit": 200})
    print(f"Got {len(result)} signatures to examine")

    if not result:
        return

    # What keys exist?
    all_keys = set()
    for sig in result:
        all_keys.update(sig.keys())
    print(f"\nAvailable fields: {sorted(all_keys)}")

    # pert_type distribution
    pert_types = Counter(s.get("pert_type") for s in result)
    print(f"\npert_type values: {dict(pert_types)}")

    # Sample pert_iname values
    iname_samples = [s.get("pert_iname") for s in result[:20]]
    print(f"\nFirst 20 pert_iname values: {iname_samples}")

    # Is there anything vemurafenib-like?
    vem_matches = [
        s.get("pert_iname") for s in result
        if s.get("pert_iname") and "vem" in s.get("pert_iname", "").lower()
    ]
    print(f"\npert_iname values containing 'vem': {vem_matches[:10] or 'NONE'}")

    # BRAF inhibitor-ish?
    braf_matches = [
        s.get("pert_iname") for s in result
        if s.get("pert_iname") and any(
            k in s.get("pert_iname", "").lower()
            for k in ["braf", "plx", "rg7", "gsk2118"]
        )
    ]
    print(f"pert_iname values suggesting BRAF inhibitors: {braf_matches[:10] or 'NONE'}")


def probe_3_search_compound():
    """Search the /perts endpoint for vemurafenib directly."""
    print("\n" + "=" * 70)
    print("PROBE 3: Does the /perts endpoint know about vemurafenib?")
    print("=" * 70)

    # Try the perts endpoint (compound metadata, not signatures)
    for name in ["vemurafenib", "Vemurafenib", "VEMURAFENIB", "PLX4032", "plx4032"]:
        result = query("perts", {"where": {"pert_iname": name}, "limit": 3})
        print(f"  pert_iname={name!r}: {len(result)} matches")
        if result:
            print(f"    First match: {json.dumps(result[0], indent=2)[:400]}")
            break

    # Try a regex/like search
    print("\nTrying substring search on perts...")
    result = query("perts", {
        "where": {"pert_iname": {"like": "%vemurafenib%", "options": "i"}},
        "limit": 5,
    })
    print(f"  like '%vemurafenib%': {len(result)} matches")
    if result:
        for r in result[:3]:
            print(f"    pert_iname={r.get('pert_iname')}, pert_id={r.get('pert_id')}")


def probe_4_alternate_endpoints():
    """Maybe /sigs is restricted. Try other signature-ish endpoints."""
    print("\n" + "=" * 70)
    print("PROBE 4: What endpoints return data at all?")
    print("=" * 70)

    for endpoint in ["cells", "perts", "sigs", "genes", "profiles"]:
        result = query(endpoint, {"limit": 1})
        status = f"{len(result)} records" if result else "empty or error"
        print(f"  /{endpoint}: {status}")


def main():
    sample = probe_1_any_signatures()
    probe_2_field_values(sample)
    probe_3_search_compound()
    probe_4_alternate_endpoints()

    print("\n" + "=" * 70)
    print("INTERPRETATION GUIDE")
    print("=" * 70)
    print("""
If Probe 1 returned 0 signatures:
    Your API key tier likely doesn't include /sigs. CLUE has a free tier
    that covers metadata (/cells, /perts) but requires subscription for
    signature data. Check clue.io/subscribe or your account tier.

If Probe 1 returned data but vemurafenib isn't in A375's pert_iname values:
    Naming is different than expected. Probe 3 should reveal the canonical
    name. Update targets.py search_names accordingly.

If Probe 3 finds vemurafenib in /perts but Probe 1 had no matching signatures:
    The compound is catalogued but no signatures for it on A375 are accessible
    to your account, OR we need to filter by pert_id (BRD-xxx) not pert_iname.

If Probe 4 shows /sigs returning empty but other endpoints work:
    Confirms tier issue. Pivot to GEO download route.
""")


if __name__ == "__main__":
    main()
