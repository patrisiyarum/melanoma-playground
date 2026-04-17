# Data Validation Step

Before building a single component of the app, we validate that LINCS L1000 actually has the data we plan to use. If it does, we proceed. If it doesn't, we re-plan.

This takes about an hour and will save weeks of wrong-path work.

## What's in this folder

- `targets.py` — curated lists of melanoma cell lines, drugs, and ground-truth pairs
- `check_coverage.py` — queries CLUE to see which (cell, drug) pairs have data
- `validate_hallmark.py` — fetches the vemurafenib/A375 signature and checks whether MAPK genes are suppressed as expected

## Setup

```bash
# 1. Register at https://clue.io/register (free, academic use)
# 2. Get your API key from clue.io/developer-resources
# 3. Export it
export CLUE_API_KEY=your_key_here

# 4. Install deps
pip install requests pandas tabulate
```

## Run

```bash
# Coverage check: which (cell, drug) pairs exist?
python check_coverage.py

# Moment of truth: does vemurafenib on A375 produce expected MAPK suppression?
python validate_hallmark.py
```

## What good looks like

**`check_coverage.py` passing:** A table where A375, SK-MEL-28, and MEWO have green cells for vemurafenib, trametinib, and DMSO. Other cell lines and drugs can have gaps — that's fine, we'll trim the curated list based on real coverage.

**`validate_hallmark.py` passing:** At least 4 of `{DUSP6, SPRY2, SPRY4, ETV4, ETV5, FOS, DUSP4, DUSP5}` show up in the top 50 downregulated genes for vemurafenib on A375. This is the "we're not crazy, this approach works" signal.

## What to do if things fail

**If `check_coverage.py` shows MEWO has no vemurafenib data:** that's probably fine, MEWO is less common in LINCS than A375. Check if *any* BRAF-WT line has vemurafenib data. If yes, swap MEWO for that line as the negative control.

**If `check_coverage.py` shows A375 has no vemurafenib data:** something is broken. A375 + vemurafenib is the single most-profiled melanoma pair in LINCS. Likely causes: API key not activated, name-matching bug, CLUE endpoint changed. Investigate before moving on.

**If `validate_hallmark.py` returns down-genes but none are MAPK genes:** the signature you selected may be low-quality. Check the TAS score in `hallmark_report.json`. Try a different signature (different dose/time). If no vemurafenib signature on A375 shows MAPK suppression, either the field names in CLUE have changed or you picked the wrong signature level.

**If nothing works:** fall back plan is to download the GEO files directly (`GSE92742` for Phase 1, `GSE70138` for Phase 2). Slower, bigger, but doesn't depend on the CLUE API. The `cmapPy` Python package handles the GCTx file format.

## Decision point

After running both scripts, answer three questions:

1. Do we have coverage for at least 3 BRAF-mutant lines × 3 MAPK inhibitors? (If no, the scope is too ambitious; trim cell lines.)
2. Does the hallmark validation pass? (If no, the entire LINCS-lookup strategy needs rethinking.)
3. Is MEWO (or a BRAF-WT substitute) covered for at least one BRAF inhibitor? (If no, we can't build the Known Biology Check negative-control panel.)

If all three are yes, proceed to Phase 2 (data layer). If any is no, update SPEC.md with the scope change before moving on.
