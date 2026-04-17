Build a web app UI for a drug perturbation explorer, a tool for researchers to 
see how a drug changes gene expression in cancer cells.

## The core workflow
A user picks a cancer cell line, picks a drug, and sees which genes went up or 
down when that drug was applied to those cells. They can run a second 
perturbation side-by-side to compare. They can also explore a "landscape" view 
that shows all drugs tested on a cell line as points in 2D space, clustered by 
similarity of effect.

## Layout

Single-page app, desktop-first, clean scientific tool aesthetic. Think Linear 
or Stripe dashboard, not Bootstrap. White or very light background, generous 
whitespace, sans-serif typography (Inter or similar).

Three main regions top to bottom:

**1. Header bar (thin, 60px)**
- Left: tool name "Perturbation Explorer" with a small molecule icon
- Center: nothing
- Right: "Share" button, "About" link, "Examples" dropdown

**2. Control panel (under header, 120px tall, full width)**
A horizontal strip with the perturbation controls. Two columns side by side, 
separated by a subtle vertical divider in the middle:

Left column (Perturbation A):
- Label "Perturbation A" in small caps, muted color
- A cell line selector: searchable dropdown, default value "MCF7 (breast cancer, 
  ER+)" with a small info icon next to it
- A perturbation type toggle: "Drug" or "Gene knockout" (segmented control)
- A drug/gene selector: searchable dropdown, default "Tamoxifen" with a small 
  "10 μM, 24h" dose/time tag to the right of the name
- A "dose/time" advanced expander underneath (collapsed by default)

Right column (Perturbation B):
- Same controls, but with a faded "+ Add comparison" placeholder state when empty
- When populated, mirrors Perturbation A's layout

**3. Results area (everything below, full width, scrollable)**
Split into tabs at the top: "Volcano" (active by default), "Top Genes", 
"Pathways", "Drug Landscape", "Known Biology Check".

When a user has only Perturbation A selected, results show full-width.
When both A and B are selected, results split 50/50 side by side with a 
subtle divider (except the Drug Landscape tab, which always spans full width).

### Volcano tab (primary view)
A large interactive scatter plot taking most of the space:
- X-axis labeled "log2 fold change" from -6 to +6
- Y-axis labeled "-log10 p-value" from 0 to 12
- Dots colored by significance: gray for non-significant, red for upregulated, 
  blue for downregulated
- Highlight a handful of labeled "hero" genes with visible name labels (e.g., 
  ESR1, TFF1, PGR, GREB1 for the tamoxifen/MCF7 demo)
- Hover state on a dot: tooltip showing gene symbol, fold change, p-value
- Below the plot, a small legend and a "Download plot" button
- Left sidebar of the plot area: small summary stats card showing "Total genes: 
  12,328 | Significantly up: 243 | Significantly down: 187"

### Top Genes tab
Two clean tables side by side, "Top 20 Upregulated" and "Top 20 Downregulated". 
Columns: gene symbol, log2 fold change, p-value, short functional description. 
Gene symbols are clickable.

### Pathways tab
A horizontal bar chart showing enriched pathways from MSigDB Hallmark sets. 
Pathway names on the left (e.g., "Estrogen Response Early", "MYC Targets V1"), 
bars colored by direction (red for activated, blue for suppressed). Bar length 
is the enrichment score. Sort by significance descending.

### Drug Landscape tab (always full-width)
A large 2D scatter plot showing every drug tested on the selected cell line, 
projected via UMAP so that drugs with similar transcriptomic effects cluster 
together.

- Each dot is one drug signature. For a cell line like MCF7, there will be 
  1000+ dots.
- Dots are colored by mechanism class when known (kinase inhibitors in one 
  color, chemotherapy in another, epigenetic drugs in another, hormone 
  therapies in another, unknown mechanism in gray). Include a small legend.
- The currently-selected drug in Perturbation A is highlighted with a thick 
  ring and a label showing its name.
- If Perturbation B is set, that drug is also highlighted in a different 
  accent color, with a faint line connecting A and B to visually show how 
  similar or different their effects are.
- Hover state on a dot: tooltip showing drug name, mechanism, dose, time.
- Click state on a dot: loads that drug into Perturbation A (or B if holding 
  shift), and the volcano/top-genes tabs update.
- Left sidebar: a small panel showing "Clusters identified" with 4-6 named 
  clusters (e.g., "MAPK pathway suppression", "ER stress response", 
  "Proteasome inhibition", "Cell cycle arrest"). Clicking a cluster name 
  zooms and highlights that region of the plot.
- Below the plot: a subtle caption explaining "Drugs near each other on this 
  map produce similar gene expression responses in [cell line]."

### Known Biology Check tab
The most important tab for trust. A cleanly-designed card grid showing:
- "Expected behavior for Tamoxifen on MCF7"
- Short paragraph: "Tamoxifen blocks the estrogen receptor in ER+ breast cancer 
  cells. We expect suppression of ESR1 targets: TFF1, PGR, GREB1, MYC."
- A checklist of expected genes, each with a green check or red X based on 
  whether it actually showed up in the results
- Citation links to the underlying papers

## Default state (what the user sees when the app loads)

Pre-populate with the hero demo:
- Perturbation A: MCF7 + Tamoxifen, 10 μM, 24h
- Perturbation B: empty, showing the "+ Add comparison" state
- Volcano plot tab active, showing the expected tamoxifen response with ESR1 
  targets labeled in the top-left (suppressed) quadrant

## Example gallery

An "Examples" dropdown in the header with 4-5 pre-built demos:
- "Tamoxifen on MCF7" (the default)
- "Trichostatin A on MCF7" (HDAC inhibitor, epigenetic story)
- "Tamoxifen vs Fulvestrant on MCF7" (two ER-targeting drugs side by side)
- "Tamoxifen on MCF7 vs PC3" (ER+ breast vs ER-negative prostate, should 
  differ dramatically)
- "Explore the MCF7 drug landscape" (jumps straight to the Drug Landscape tab)

## Design principles
- Clean and scientific, not playful. This is a research tool.
- Lots of whitespace. Don't cram.
- One clear primary action per screen state.
- The volcano plot is the hero for the single-drug experience; the landscape 
  view is the hero for the exploratory experience.
- Accessibility: visible focus states, sufficient color contrast, colorblind-safe 
  palette (don't rely on red/green alone, use shapes or labels).
- No dark mode needed for v1.

## Explicit non-goals
- No login / signup flow
- No user accounts or saved workspaces
- No navigation sidebar — this is one tool, not a suite
- No marketing landing page — this IS the app
- No mobile layout needed

Start with the default state (MCF7 + Tamoxifen loaded, Volcano tab active). 
Make it feel like a real tool researchers would actually use.