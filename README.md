# Level C IVIVC Visualization Framework

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-green.svg)](https://python.org)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Figures-blue.svg)](https://matplotlib.org)

> **Publication-quality visualizations demonstrating Level C In Vitro–In Vivo Correlation (IVIVC) methodology for biodegradable depot formulations, using entirely synthetic data.**

**Disclaimer:** All data shown is synthetic/hypothetical, generated from pharmacokinetic and dissolution mathematical models for methodological demonstration purposes only. No real experimental data is included.

---

## What is IVIVC?

In Vitro–In Vivo Correlation (IVIVC) establishes a predictive mathematical relationship between an in vitro property of a dosage form (typically dissolution rate) and a relevant in vivo response (typically plasma drug concentration or bioavailability).

| Level | Definition | Correlation Type | Regulatory Value |
|:---:|:---|:---|:---|
| **A** | Point-to-point relationship between in vitro dissolution and in vivo absorption | Time-course mapping | Highest — enables biowaiver |
| **B** | Statistical moment comparison (e.g., MDT vs MRT) | Summary parameter | Limited — single metric |
| **C** | Single-point correlation between one dissolution parameter and one PK parameter | Individual parameter pairs | Useful for formulation screening |

**Level C** (demonstrated here) correlates individual dissolution parameters (e.g., % released at 24h, dissolution efficiency) with individual PK parameters (e.g., AUC, MRT, Tmax). While it cannot predict the entire plasma profile, it provides mechanistic insight into how formulation variables drive pharmacokinetic outcomes.

---

## Scenario

**Hypothetical PLGA microsphere depot** delivering a model compound via intramuscular injection. Three formulations differ in polymer molecular weight:

| Property | Formulation A | Formulation B | Formulation C |
|:---|:---:|:---:|:---:|
| PLGA MW | Low | Medium | High |
| Degradation rate | Fast | Moderate | Slow |
| Burst release (24h) | ~24% | ~14% | ~10% |
| 30-day release | ~78% | ~61% | ~49% |
| In vivo Tmax | 4 h | 24 h | 72 h |
| MRT | 245 h | 323 h | 387 h |

---

## Figure Gallery

### Panel A — In Vitro Dissolution Profiles

Four formulations tested under biorelevant conditions. The three PLGA depots (A, B, C) show controlled release over 30 days, while the solution control confirms complete release within hours — validating method discriminatory power.

![Panel A](figures/panel_A_invitro_release.png)

### Panel B — Normalized In Vivo PK Profiles

C/Cmax-normalized pharmacokinetic profiles over 35 days. Higher MW PLGA produces delayed Tmax and more sustained plasma levels, consistent with slower polymer degradation and extended drug release.

![Panel B](figures/panel_B_pk_profiles.png)

### Panel C — Level C IVIVC Scatter Plots

Four mechanistically meaningful correlations selected from the full 8×3 matrix:

1. **DE vs AUC** (R² = 0.90) — Overall dissolution efficiency predicts systemic exposure
2. **MDT vs MRT** (R² = 0.97) — Mean dissolution time directly tracks in vivo residence (positive slope)
3. **%Released 24h vs Tmax** (R² = 0.77) — Burst phase magnitude drives time to peak
4. **%Released 72h vs AUC** (R² = 0.90) — Extended release predicts total exposure

![Panel C](figures/panel_C_ivivc_correlations.png)

### Panel D — Correlation R² Heatmap

Full 8×3 matrix mapping all dissolution parameters against all PK parameters. Key observations:

- **MRT** shows the strongest correlations across all in vitro parameters (R² > 0.95)
- **MDT** is the only parameter with a **positive slope** (↑), reflecting the mechanistic link between dissolution time and residence time
- **Tmax** shows weakest but still meaningful correlations (R² = 0.75–0.80)

![Panel D](figures/panel_D_slope_heatmap.png)

### Panel E — f1/f2 Dissolution Similarity Analysis

FDA/EMA regulatory framework for comparing dissolution profiles:

- **B vs C**: f2 = 57.8 (SIMILAR) — borderline case reflecting close polymer compositions
- **A vs C**: f2 = 31.8 (DIFFERENT) — clear differentiation between extreme formulations
- **All vs Solution**: f2 < 16 (DIFFERENT) — confirms the dissolution method discriminates depots from immediate release

![Panel E](figures/panel_E_f1f2_analysis.png)

### Panel F — Summary Dashboard

Composite overview incorporating all panels with an IVIVC workflow diagram showing the analytical pipeline from dissolution testing through parameter extraction, correlation, and PK prediction.

![Panel F](figures/panel_F_summary_dashboard.png)

---

## Statistical Considerations

### Why n ≥ 3 Formulations Matters

With only **n = 2** formulations, any Level C correlation yields R² = 1.00 trivially (two points always define a perfect line). The scientific value in a 2-formulation case is limited to slope direction and magnitude.

With **n = 3** formulations (as demonstrated here), R² values range from 0.77 to 0.97, providing genuine statistical power to distinguish strong from weak correlations. The confidence intervals and p-values become meaningful, enabling principled selection of the most predictive in vitro parameters.

### Slope Direction as Mechanistic Indicator

| Slope Direction | Interpretation | Example |
|:---:|:---|:---|
| **Negative (↓)** | Faster/higher release → shorter exposure or faster peak | %Released vs AUC |
| **Positive (↑)** | Longer dissolution → longer residence | MDT vs MRT |

### f1/f2 Regulatory Framework

| Factor | Formula | Criteria | Interpretation |
|:---:|:---|:---:|:---|
| **f1** (Difference) | Σ\|Rt - Tt\| / ΣRt × 100 | 0–15 → Similar | f1 = 0: identical profiles |
| **f2** (Similarity) | 50 × log₁₀{[1 + (1/n)Σ(Rt-Tt)²]⁻⁰·⁵ × 100} | 50–100 → Similar | f2 = 100: identical; f2 = 50: 10% average difference |

---

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation & Figure Generation

```bash
# Clone the repository
git clone https://github.com/Harsh9005/ivivc-level-c-viz.git
cd ivivc-level-c-viz

# Install dependencies
pip install -r requirements.txt

# Generate all figures
python generate_ivivc_figures.py
```

All figures are saved to `figures/` as both PNG (300 DPI) and PDF (vector).

---

## Project Structure

```
ivivc-level-c-viz/
├── generate_ivivc_figures.py    # Main script (~700 lines, self-contained)
├── figures/                     # Generated output
│   ├── panel_A_invitro_release.png/pdf
│   ├── panel_B_pk_profiles.png/pdf
│   ├── panel_C_ivivc_correlations.png/pdf
│   ├── panel_D_slope_heatmap.png/pdf
│   ├── panel_E_f1f2_analysis.png/pdf
│   └── panel_F_summary_dashboard.png/pdf
├── requirements.txt             # matplotlib, numpy, scipy, seaborn
├── LICENSE                      # MIT
└── README.md                    # This file
```

---

## How It Works

The entire visualization is **programmatically generated** from mathematical models — no external data files required.

| Component | Method |
|:---|:---|
| In vitro release | Weibull model with burst term: `F(t) = burst + Fmax(1 - e^{-(t/τ)^β})` |
| In vivo PK | Bi-exponential absorption-elimination: `C(t) = A₁e^{-α₁t}(1-e^{-ka·t}) + A₂e^{-α₂t}` |
| Derived parameters | MDT (weighted mean dissolution time), DE (AUC / max AUC), MRT (AUMC / AUC) |
| Level C correlation | scipy.stats.linregress with R², slope, p-value, 95% confidence bands |
| f1/f2 factors | FDA/EMA standard formulas applied to paired dissolution profiles |
| Visualization | matplotlib with publication-quality styling (Arial, 300 DPI, vector PDF) |

---

## Regulatory Context

Level C IVIVC is described in the [FDA Guidance for Industry: Extended Release Oral Dosage Forms (1997)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/extended-release-oral-dosage-forms-development-evaluation-and-application-vitroin-in-vivo-correlations) and the [EMA Guideline on Quality of Oral Modified Release Products (2014)](https://www.ema.europa.eu/en/documents/scientific-guideline/guideline-quality-oral-modified-release-products_en.pdf).

While Level A correlations are most valued for regulatory biowaiver applications, Level C correlations play an important role in:
- **Formulation screening** during early development
- **Process understanding** — linking critical quality attributes to clinical outcomes
- **Setting clinically relevant dissolution specifications**

---

## Citation

If you use this visualization framework in your work:

```bibtex
@software{modh2025ivivc,
  author = {Modh, Harshvardhan},
  title = {Level C IVIVC Visualization Framework},
  year = {2025},
  url = {https://github.com/Harsh9005/ivivc-level-c-viz},
  note = {Synthetic data for methodological demonstration}
}
```

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <i>Developed at the National University of Singapore, Department of Pharmacy and Pharmaceutical Sciences</i>
</p>
