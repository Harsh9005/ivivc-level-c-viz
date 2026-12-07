# Level C IVIVC, Partial AUC & Regulatory Bioequivalence Visualization Framework

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-green.svg)](https://python.org)
[![Matplotlib](https://img.shields.io/badge/Figures-PNG%20%7C%20PDF%20%7C%20SVG-blue.svg)](figures/)

> **Reproducible, colour-blind-safe publication figures and regulatory reference playbooks connecting biodegradable PLGA depot Level C IVIVC (synthetic data) with partial AUC (`pAUC`), non-compartmental analysis (`NCA Assistant v2.0.0`), cross-agency bioequivalence scaling, NTID outcomes, and adaptive replicate sample sizing (25-article published corpus).**

**Data provenance notice:** Panels **A–F** plot **synthetic** data generated from Weibull dissolution and bi-exponential PK models for methodological demonstration. Figures **G–K** plot **verbatim published numbers** from peer-reviewed articles (linked via official DOIs in [`docs/literature-bibliography.md`](docs/literature-bibliography.md)). Figure **L** is an original pure-vector architecture schematic. **No copyrighted third-party PDFs or GPL-3.0 upstream source files are committed in this MIT repository.**

---

## Highlights & what is new (Dec 2026 refresh)

- **12 publication-ready figures (`PNG` 300 DPI + live-text TrueType `PDF` + ARIA-tagged `SVG`):** All built with an audited CMYK-safe and colour-vision-deficiency-safe `pharma_nanomedicine` palette (`#C65128`, `#00578F`, `#4D2052`, `#5BA4CF`, `#E2A857`, `#7B8086`, `#2B2F38` on `#FFFFFF`; `CIEDE2000 ≥ 10` across protanopia, deuteranopia, and tritanopia; zero Type 3 bitmap fonts; exact print widths `180–183 mm`; all text `≥ 7.0 pt`).
- **Six legacy visual defects fixed in Panels A–F:** Eliminated the left-clipped workflow box in Panel F, removed unphysical negative `AUC_norm` extrapolation (`−400`) and label overlap in Panel C, fixed Panel E's duplicate red legend swatches and red-green bars, added colorbar and `(+)`/`(−)` slope signs to a rescaled `cividis` heatmap in Panel D, replaced Material defaults with TrueType fonts (`pdf.fonttype = 42`), and aligned every README statistic verbatim with `data/*.csv`.
- **Day-7 depot `pAUC` decomposition:** Extends the synthetic PLGA microsphere PK demonstration to isolate week-1 burst `AUC(0–7 d)` vs sustained plateau `AUC(7–35 d)` — mirroring the US FDA `AUC(7 d–t)` precedent for GnRH biodegradable depots (`Hopefl et al. 2025`).
- **Five empirical NCA / BE / `pAUC` evidence figures (Figs G–K) + vector workflow schematic (Fig. L):** Covering all 18 US FDA `pAUC` Product-Specific Guidances (`2020–2024`), multiphasic `pAUC` failure and power case studies, cross-agency HVD scaling curves and Type I error inflation (`CVwR = 30%`), 175 FDA 4-way NTID ANDA studies and ICH M13C benchmarks, and replicate / two-stage Pocock GSD sample-size efficiency.
- **MIT-clean bridge to `NCA Assistant v2.0.0`:** Structured documentation in [`docs/`](docs/) plus a standalone R companion script ([`scripts/r_nca_bridge_example.R`](scripts/r_nca_bridge_example.R)) linking to upstream [`Robterheine/ncaassistant`](https://github.com/Robterheine/ncaassistant) (`v2.0.0`, GPL-3.0-or-later; ter Heine, *The AAPS Journal* 2026;28:163, [doi:10.1208/s12248-026-01316-w](https://doi.org/10.1208/s12248-026-01316-w)).

---

## End-to-end architecture

![Figure L — Integrated depot workflow](figures/fig_L_ivivc_nca_be_workflow.png)

---

## Part 1 — Synthetic PLGA depot Level C IVIVC (Panels A–F)

Hypothetical intramuscular **PLGA microsphere depot** with three polymer molecular weights (`A` low, `B` medium, `C` high) and an immediate-release solution control. Every metric below matches [`data/synthetic_level_c_params.csv`](data/synthetic_level_c_params.csv) verbatim:

| Property | Formulation A (low MW) | Formulation B (med MW) | Formulation C (high MW) |
|:---|:---:|:---:|:---:|
| Degradation rate | Fast | Moderate | Slow |
| 24 h burst release (%) | `24.5%` | `14.1%` | `10.4%` |
| 30-day cumulative release (%) | `77.4%` | `53.8%` | `43.2%` |
| Mean dissolution time, MDT (h) | `166.6 h` | `189.6 h` | `199.1 h` |
| Dissolution efficiency, DE (%) | `77.4%` | `74.2%` | `72.8%` |
| In vivo `Tmax` (h) | `4.0 h` | `24.0 h` | `72.0 h` |
| Mean residence time, MRT (h) | `245.4 h` | `323.2 h` | `387.1 h` |
| Normalized total `AUC` (h) | `285.7 h` | `457.4 h` | `682.2 h` |
| Burst `pAUC(0–7 d)` share | `128.0 h` (`44.8%`) | `147.1 h` (`32.2%`) | `159.7 h` (`23.4%`) |
| Plateau `pAUC(7–35 d)` share | `157.7 h` (`55.2%`) | `310.3 h` (`67.8%`) | `522.5 h` (`76.6%`) |

*(Note: an earlier README version rounded 30-day release for B and C to `~61%` and `~49%`; exact Weibull model outputs are `53.8%` and `43.2%`.)*

### Panel A — In vitro dissolution profiles (30-day + 24 h burst zoom)
![Panel A](figures/panel_A_invitro_release.png)

### Panel B — Normalized in vivo PK profiles & day-7 partial AUC split
![Panel B](figures/panel_B_pk_profiles.png)

### Panel C — Mechanistic Level C IVIVC regressions (`±1 SE`, clamped `≥ 0`)
With `n = 3` formulations (`df = 1`), regression `R²` spans `0.77–0.97` without trivial two-point degeneracy (`R² = 1.00`). Bands depict `±1 SE` clamped at zero (non-negative physical bound):
![Panel C](figures/panel_C_ivivc_correlations.png)

### Panel D — Extended `8 × 5` Level C correlation matrix (`cividis`, slope signs)
Adds burst `pAUC(0–7 d)` and plateau `pAUC(7–35 d)` beside `AUC_norm`, `MRT`, and `Tmax`. `MDT` is the sole parameter exhibiting positive slope `(+)` across all five PK responses:
![Panel D](figures/panel_D_slope_heatmap.png)

### Panel E — FDA / EMA `f1` difference & `f2` similarity factors
`B vs C` reaches `f2 = 57.8` (borderline similar, `≥ 50`), while `A vs B` (`39.5`), `A vs C` (`31.8`), and all depot-vs-solution controls (`f2 = 8.6–15.6`) are cleanly discriminated:
![Panel E](figures/panel_E_f1f2_analysis.png)

### Panel F — Unified summary dashboard
![Panel F](figures/panel_F_summary_dashboard.png)

---

## Part 2 — Empirical NCA, `pAUC` & regulatory BE figures (Figures G–K)

All values come directly from published tables documented in [`docs/evidence-synthesis.md`](docs/evidence-synthesis.md) and [`data/README.md`](data/README.md).

### Figure G — All 18 US FDA `pAUC` Product-Specific Guidances (2020–2024)
Long-acting injectables make up **50% (`9/18`)** of recent FDA `pAUC` guidances (`Hopefl et al., Clin Pharmacol Ther 2025`):
![Figure G](figures/fig_G_fda_pauc_psgs.png)

### Figure H — Multiphasic `pAUC` sensitivity & study power case studies
Trimodal CTx-1301 vs bimodal d-MPH XR passes conventional `Cmax`, `AUClast`, and `AUC(0–∞)` yet fails early/late `pAUC` 90% CIs (`Straughn et al. 2026`). In buprenorphine 7-day TDS (`Davanço et al. 2024`), early `AUC(0–84 h)` carries the highest within-subject CV (`21.08%`, power `84.37%`) versus `Cmax` (`14.59%`, `99.98%`):
![Figure H](figures/fig_H_pauc_case_studies.png)

### Figure I — Cross-agency HVD reference-scaling limits & Type I error at `CVwR = 30%`
Compares EMA/WHO ABEL (`k = 0.760`, cap `69.84–143.19%` at `50%`), Health Canada ABEL (cap `66.7–150.0%` at `57.4%`), and uncapped US FDA RSABE implied limits (`k = 0.892`) alongside empirical maximum Type I error (`2×2×4`, `1,000,000` simulations; `Schütz et al. 2022` Supplement Table 4):
![Figure I](figures/fig_I_hvd_scaling_tie.png)

### Figure J — NTID 175 FDA ANDA outcomes & ICH M13C criteria benchmark
Across 175 4-way full-replicate FDA ANDA studies (`Anim Anno et al. 2025`), `Cmax` pass rate drops to **`33.3%`** (`66.7%` failure) at `s_wR ≤ 0.05`. Panel b compares 11 regulatory and proposed ICH M13C criteria (`Mina et al. 2025`), highlighting recommended **Alt. FDA 5** (`90.17%` pass):
![Figure J](figures/fig_J_ntid_anda_m13c.png)

### Figure K — Replicate HVD sample sizing & two-stage Pocock GSD efficiency
Full `2×2×4` replicate designs cut required sample size by roughly **30%** relative to `2×3×3` partial replicates across `CV = 30–80%` (`Tóthfalusi & Endrenyi 2012`), and direct Monte Carlo Pocock GSD avoids the `1.114` inflation-factor overpowering (`Wen et al. 2024`):
![Figure K](figures/fig_K_hvd_sample_size.png)

---

## Documentation (`docs/`)

| Guide | Contents |
|---|---|
| [`docs/evidence-synthesis.md`](docs/evidence-synthesis.md) | Quantitative synthesis across the 25-article corpus: FDA/EMA/HC/WHO/PMDA threshold matrix, all 18 FDA `pAUC` PSGs, NTID 175-study summary, HVD Type I error, adaptive two-stage bounds, and DDI caveats |
| [`docs/blq-lz-and-nca-rules.md`](docs/blq-lz-and-nca-rules.md) | Positional BLQ `rule1`–`rule6`, linear-up/log-down trapezoids, adjusted `R²` `λz` selection, quality flags, routes, steady-state, metabolite mode, and CDISC `PPTESTCD` codes |
| [`docs/be-designs-and-regulatory-rules.md`](docs/be-designs-and-regulatory-rules.md) | 6 study designs, Method A/B, FDA Appendix C caveat, ABE / EMA ABEL / FDA RSABE, automated ICH M13A checks, and LAI/liposome `pAUC` practice |
| [`docs/nca-assistant-v2-guide.md`](docs/nca-assistant-v2-guide.md) | Sep 2026 manuscript vs upstream `v2.0.0` diff, CDISC ADNCA rules, 3-way SHA-256 Analysis Records, and `NonCompart 0.8.5` validation note (`668 PASS / 3 FAIL / 0 ERROR`) |
| [`docs/literature-bibliography.md`](docs/literature-bibliography.md) | Official `https://doi.org/...` bibliography for the 25 primary verified articles and 10 optional paywalled further-reading DOIs (zero PDFs bundled) |

---

## Quick start

```bash
git clone https://github.com/Harsh9005/ivivc-level-c-viz.git
cd ivivc-level-c-viz
pip install -r requirements.txt

# Regenerate all 12 figures (PNG, PDF, SVG) from pre-computed data/*.csv
python generate_ivivc_figures.py

# Optional: rebuild CSV tables from scratch before plotting
python generate_ivivc_figures.py --rebuild-data

# Optional: generate a subset (core | empirical | schematic)
python generate_ivivc_figures.py --only core
```

*Note: rebuilding `fig_L` PDF/PNG from SVG uses `rsvg-convert` (and `inkscape` for TrueType font embedding); pre-built SVG, PDF, and PNG outputs are already included under `figures/`.*

### Optional R companion bridge

```bash
# Runs trapezoidal pAUC verification (+ PowerTOST sizing if installed)
Rscript scripts/r_nca_bridge_example.R

# Link a separate external checkout of Robterheine/ncaassistant v2.0.0 (GPL-3.0)
git clone --depth 1 --branch v2.0.0 https://github.com/Robterheine/ncaassistant.git ../ncaassistant
Rscript scripts/r_nca_bridge_example.R --nca-dir ../ncaassistant
```

---

## Repository structure

```text
ivivc-level-c-viz/
├── generate_ivivc_figures.py        # Master runner for all 12 figures
├── requirements.txt                 # matplotlib, numpy, scipy
├── data/                            # 18 pre-computed CSV tables + data/README.md
├── docs/                            # 5 regulatory, NCA, BE & literature reference guides
├── scripts/
│   ├── _ivivc_style.py              # Locked pharma_nanomedicine palette & print theme
│   ├── build_datasets.py            # Deterministic builder for all CSV tables
│   ├── panel_A..F_*.py              # Modular scripts for synthetic depot IVIVC
│   ├── fig_G..K_*.py                # Modular scripts for empirical regulatory figures
│   ├── fig_L_ivivc_nca_be_workflow.py # Pure-vector SVG/PDF/PNG workflow generator
│   └── r_nca_bridge_example.R       # MIT standalone R companion & PowerTOST check
├── figures/                         # 36 exported assets (12 × PNG, PDF, SVG)
├── LICENSE                          # MIT License
└── README.md
```

---

## Quality verification & AI-use disclosure

- **Automated figure QC:** All 11 data figures (`panel_A`–`panel_F`, `fig_G`–`fig_K`) passed automated overlap, clipping, and verbatim `# qc-data:` CSV fidelity checks (`figure_qc.py`), hand-recorded greyscale (`F22`), WCAG contrast (`F23`), and typography consistency (`F24`) checks. All 12 figures passed TrueType PDF embedding (`0` Type 3 bitmap fonts, exact mm page sizes, smallest text `≥ 7.0 pt`), protanopia/deuteranopia/tritanopia colour-blind simulation, SVG hygiene, and strict micro-geometry audits (`0` hard fails).
- **AI-use disclosure:** Figures `panel_A`–`panel_F` and `fig_G`–`fig_L` were generated from pre-computed CSV tables and vector code scripts written with generative AI assistance (Antigravity / Gemini, December 2026) using Matplotlib, `figure-pipeline v7.0.0`, and Inkscape `1.4.3` (no AI-generated raster images).

---

## Citation & licensing

- **This repository** is licensed under the **MIT License** ([LICENSE](LICENSE)).
- **Upstream `NCA Assistant v2.0.0`** ([`Robterheine/ncaassistant`](https://github.com/Robterheine/ncaassistant)) is licensed separately under **GPL-3.0-or-later** and is referenced externally without copying GPL source files here. Cite ter Heine R (2026), *The AAPS Journal* 28:163, [doi:10.1208/s12248-026-01316-w](https://doi.org/10.1208/s12248-026-01316-w) when using NCA Assistant.

```bibtex
@software{modh2026ivivc,
  author = {Modh, Harshvardhan},
  title  = {Level C IVIVC, Partial AUC, and Regulatory Bioequivalence Visualization Framework},
  year   = {2026},
  url    = {https://github.com/Harsh9005/ivivc-level-c-viz},
  note   = {MIT-licensed visualization suite combining synthetic depot IVIVC with published NCA/BE reference tables}
}
```

---

<p align="center">
  <i>Maintained by Harshvardhan Modh, Ph.D. — originally initiated at the National University of Singapore</i>
</p>
