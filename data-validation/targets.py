"""
Curated lists of melanoma cell lines and drugs we want to validate against LINCS.

Edit these lists as your scope evolves. Keep them short for v1. The validation
scripts in this folder will check which (cell_line, drug) pairs have data.

Notes on cell lines:
    LINCS uses varied naming. "SK-MEL-28" may appear as "SKMEL28" or
    "skmel28" in the API. The check_coverage script handles case and
    punctuation normalization.

Notes on drugs:
    LINCS identifies compounds by pert_id (BRD-xxxxxxx) or pert_iname
    (human-readable name). We search by pert_iname. If a drug appears under
    a synonym (e.g. "PLX4032" for vemurafenib), add both.
"""

# Melanoma cell lines grouped by driver mutation.
# Each entry: display_name, LINCS search names to try, mutation context.
CELL_LINES = [
    # BRAF V600E mutant, the core of MAPK-inhibitor studies
    {"display": "A375",       "search_names": ["A375"],              "driver": "BRAF V600E", "notes": "Most-used melanoma line in LINCS. Guaranteed coverage."},
    {"display": "SK-MEL-28",  "search_names": ["SKMEL28", "SK-MEL-28"], "driver": "BRAF V600E", "notes": "Classic BRAF V600E line."},
    {"display": "SK-MEL-5",   "search_names": ["SKMEL5", "SK-MEL-5"],   "driver": "BRAF V600E", "notes": None},
    {"display": "COLO829",    "search_names": ["COLO829"],           "driver": "BRAF V600E", "notes": None},
    {"display": "MALME-3M",   "search_names": ["MALME3M", "MALME-3M"],"driver": "BRAF V600E", "notes": None},

    # NRAS mutant
    {"display": "SK-MEL-2",   "search_names": ["SKMEL2", "SK-MEL-2"], "driver": "NRAS Q61R",  "notes": "Good contrast to BRAF lines."},
    {"display": "MEL-JUSO",   "search_names": ["MELJUSO", "MEL-JUSO"],"driver": "NRAS Q61L",  "notes": None},
    {"display": "IPC-298",    "search_names": ["IPC298", "IPC-298"],  "driver": "NRAS Q61L",  "notes": None},

    # BRAF/NRAS wild-type (useful as negative controls for BRAF inhibitors)
    {"display": "MEWO",       "search_names": ["MEWO"],              "driver": "WT",         "notes": "Good negative control for BRAF-inhibitor studies."},
    {"display": "CHL-1",      "search_names": ["CHL1", "CHL-1"],     "driver": "WT",         "notes": None},
]

# Drugs grouped by mechanism. Include common synonyms.
DRUGS = [
    # BRAF inhibitors
    {"display": "Vemurafenib",  "search_names": ["vemurafenib", "PLX4032"],       "mechanism": "BRAF inhibitor",     "priority": "critical"},
    {"display": "Dabrafenib",   "search_names": ["dabrafenib", "GSK2118436"],     "mechanism": "BRAF inhibitor",     "priority": "critical"},
    {"display": "Encorafenib",  "search_names": ["encorafenib", "LGX818"],        "mechanism": "BRAF inhibitor",     "priority": "high"},

    # MEK inhibitors
    {"display": "Trametinib",   "search_names": ["trametinib", "GSK1120212"],     "mechanism": "MEK inhibitor",      "priority": "critical"},
    {"display": "Cobimetinib",  "search_names": ["cobimetinib", "GDC-0973"],      "mechanism": "MEK inhibitor",      "priority": "high"},
    {"display": "Binimetinib",  "search_names": ["binimetinib", "MEK162"],        "mechanism": "MEK inhibitor",      "priority": "high"},

    # ERK inhibitor
    {"display": "Ulixertinib",  "search_names": ["ulixertinib", "BVD-523"],       "mechanism": "ERK inhibitor",      "priority": "medium"},

    # Chemotherapy (historical melanoma standards)
    {"display": "Dacarbazine",  "search_names": ["dacarbazine", "DTIC"],          "mechanism": "Alkylating agent",   "priority": "medium"},
    {"display": "Temozolomide", "search_names": ["temozolomide"],                 "mechanism": "Alkylating agent",   "priority": "medium"},
    {"display": "Paclitaxel",   "search_names": ["paclitaxel"],                   "mechanism": "Microtubule",        "priority": "low"},

    # Controls
    {"display": "DMSO",         "search_names": ["DMSO"],                         "mechanism": "Vehicle control",    "priority": "critical"},
    {"display": "Staurosporine","search_names": ["staurosporine"],                "mechanism": "Pan-kinase",         "priority": "high"},
]

# Ground-truth panel: (cell_line, drug, expected_behavior)
# These are the pairs the Known Biology Check panel should validate against.
# If LINCS has these pairs AND the data shows the expected behavior, we know
# the pipeline is producing real science.
GROUND_TRUTH_PAIRS = [
    {
        "cell_line": "A375",
        "drug": "Vemurafenib",
        "expected": "MAPK pathway suppression",
        "expected_down_genes": ["DUSP6", "SPRY2", "SPRY4", "ETV4", "ETV5", "FOS"],
        "expected_up_genes": [],
        "citation": "Pratilas et al. 2009, PNAS; Joseph et al. 2010, PNAS",
        "priority": "critical",
    },
    {
        "cell_line": "A375",
        "drug": "Trametinib",
        "expected": "MAPK pathway suppression, similar signature to vemurafenib",
        "expected_down_genes": ["DUSP6", "SPRY2", "SPRY4", "ETV4", "ETV5"],
        "expected_up_genes": [],
        "citation": "Gilmartin et al. 2011, Clin Cancer Res",
        "priority": "critical",
    },
    {
        "cell_line": "SK-MEL-28",
        "drug": "Vemurafenib",
        "expected": "MAPK pathway suppression (another BRAF V600E line)",
        "expected_down_genes": ["DUSP6", "SPRY2", "ETV4", "ETV5"],
        "expected_up_genes": [],
        "citation": "Pratilas et al. 2009, PNAS",
        "priority": "high",
    },
    {
        "cell_line": "MEWO",
        "drug": "Vemurafenib",
        "expected": "Little to no MAPK suppression (BRAF WT, expected resistance)",
        "expected_down_genes": [],
        "expected_up_genes": [],
        "citation": "Joseph et al. 2010, PNAS (non-BRAF-mutant lines unresponsive)",
        "priority": "critical",
        "note": "This is the KEY negative control. If the tool shows strong MAPK suppression here, the pipeline is wrong.",
    },
    {
        "cell_line": "SK-MEL-2",
        "drug": "Trametinib",
        "expected": "Partial MAPK suppression (NRAS-mutant, MEK-dependent)",
        "expected_down_genes": ["DUSP6", "SPRY2"],
        "expected_up_genes": [],
        "citation": "Gilmartin et al. 2011; Solit et al. 2006",
        "priority": "high",
    },
]


def normalize_name(name: str) -> str:
    """Normalize cell line / drug names for fuzzy matching against LINCS metadata."""
    return name.lower().replace("-", "").replace(" ", "").replace("_", "")
