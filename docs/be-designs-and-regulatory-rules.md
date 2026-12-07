# Bioequivalence designs, reference scaling, and partial AUC

Structured reference covering study designs, statistical models, EMA ABEL, FDA RSABE, ICH M13A checks, and partial AUC (`pAUC`) rules for long-acting injectables (LAIs), liposomes, and modified-release (MR) dosage forms, aligned with upstream [`Robterheine/ncaassistant v2.0.0`](https://github.com/Robterheine/ncaassistant) (GPL-3.0-or-later) and companion CRAN packages `PowerTOST` and `replicateBE`.

## 1. Study designs

| Design code | Label | `PowerTOST` code | Model family | Planning (`PowerTOST`) | BE testing (`v2.0.0`) | Issues verdict? |
|---|---|---|---|---|---|---|
| `2x2x2` | 2×2 standard crossover (`TR \| RT`) | `2x2` | Crossover ANOVA | ABE | Standard ABE | Yes |
| `2x2x3` | 2×2×3 full replicate (`TRT \| RTR`) | `2x2x3` | Crossover ANOVA | ABE, ABEL | Standard ABE, EMA ABEL | Yes |
| `2x3x3` | 2×3×3 partial replicate (`TRR \| RTR \| RRT`) | `2x3x3` | Crossover ANOVA | ABE, ABEL, RSABE (`CVwR` only) | Standard ABE, EMA ABEL, FDA RSABE | Yes |
| `2x2x4` | 2×2×4 full replicate (`TRTR \| RTRT` or 4-seq) | `2x2x4` | Crossover ANOVA | ABE, ABEL, RSABE, NTID | Standard ABE, EMA ABEL, FDA RSABE | Yes |
| `parallel` | Parallel groups (1 period/subject) | `parallel` | One-way / ANCOVA | ABE (total CV) | Standard ABE (+ covariates & Welch sensitivity) | Yes |
| `paired` | Fixed-order single sequence (`TR` only) | `paired` | Paired log-scale | *(not allowed)* | Ratio + CI only (period confounded) | **No** |

> **Design refusal interlock:** Upstream `v2.0.0` rejects runs when period count, sequence count, or duplicate treatment orders across sequence labels (multi-group study, ICH M13A §2.2.3.5) mismatch the selected design.

## 2. Statistical models and rounding

- **Fixed effects (EMA Method A, default):** `ln(PK) = Sequence + Subject(Sequence) + Period + Treatment` using Type III sums of squares `SS(Sequence | Period, Treatment)` for unbalanced crossovers.
- **Mixed effects (EMA Method B):** `nlme::lme` with fixed `Sequence + Period + Treatment` and random intercept `~ 1 | Subject` (single pooled residual variance; inner–outer degrees of freedom).
  - **FDA Appendix C caveat:** For replicate designs, `nlme::lme(~ 1 | Subject)` differs from FDA Appendix C mixed models specifying separate `s²_wT`, `s²_wR`, subject-by-formulation interaction `σ²_D`, and Satterthwaite degrees of freedom. For pivotal FDA filings where `s_wR < 0.294` (unscaled fallback), verify with SAS `PROC MIXED` or an Appendix C implementation.
- **Rounding:** 90% CI bounds and acceptance limits round to 2 decimals via **round-half-up** (SAS convention: `125.005 → 125.01`; Health Canada uses 1 decimal).
- **`Tmax`:** Discrete endpoint carrying no parametric BE verdict; summarize by median, range, Hodges–Lehmann shift, and Wilcoxon test when rapid onset is evaluated.
- **Parallel studies:** Benchmarked against the 11 consensus datasets of Fuglsang et al. (2015, [doi:10.1208/s12248-014-9704-6](https://doi.org/10.1208/s12248-014-9704-6)); inspect Welch unequal-variance 90% CIs alongside pooled ANOVA without relying on preliminary variance tests.

## 3. Average vs reference-scaled bioequivalence

See [`fig_I_hvd_scaling_tie.png`](../figures/fig_I_hvd_scaling_tie.png) and [`data/hvd_scaling_curves.csv`](../data/hvd_scaling_curves.csv).

| Approach | Regulatory target | Scaling trigger | Acceptance limits | Point-estimate constraint | Notes |
|---|---|---|---|---|---|
| **Standard ABE** | FDA / EMA / ICH M13A | None | Fixed `80.00–125.00%` | Only if widened past `80–125%` | Two One-Sided Tests (Schuirmann 1987, [doi:10.1007/bf01068419](https://doi.org/10.1007/bf01068419)) |
| **EMA ABEL** | EMA / WHO (`Cmax`) | `CVwR > 30%` (`s_wR > 0.29356`) | `exp(±0.760 · s_wR)`, capped `69.84–143.19%` at `CVwR ≥ 50%` | GMR `80.00–125.00%` | Cross-check against `replicateBE::method.A()` |
| **Health Canada ABEL** | Health Canada (`AUC0–t`) | `CVwR > 30%` | `exp(±0.760 · s_wR)`, capped `66.7–150.0%` at `CVwR = 57.4%` | GMR `80.0–125.0%` | `Cmax` uses point estimate `80.0–125.0%` |
| **FDA RSABE** | US FDA HVD (Appendix G) | `s_wR ≥ 0.294` (`CVwR ≥ 30.05%`) | Upper 95% CI bound of `(μT−μR)² − θ·σ²_wR ≤ 0`, `θ = (ln 1.25 / 0.25)²` | GMR `80.00–125.00%` | Mixed per-parameter: `s_wR < 0.294` falls back to unscaled ABE |
| **FDA NTID** | US FDA narrow therapeutic index | Scaled to `s_wR` (`k = 1.05361`) | Capped at `80.00–125.00%` (`s_wR ≥ 0.2142`) + ABE + `σ_wT/σ_wR` upper 90% CI `≤ 2.5` | None (see ICH M13C) | **Planning only** in `NCA Assistant v2.0.0` (`2x2x4`) |

## 4. Automated ICH M13A diagnostic checks

- Pre-dose concentration `> 5%` of `Cmax` (carryover flag).
- Evaluable sample size `< 12` subjects (ICH M13A §2.2.3.1 minimum; FDA RSABE mandates `n ≥ 24`).
- `AUC0–t / AUC0–∞ < 80%` (sparse sampling or short terminal sampling window).
- Zero-concentration periods (retained as missing for auditability) or exposure `< 5%` of reference geometric mean AUC.
- Sensitivity check comparing results before and after documented exclusions.

## 5. Partial AUC (`pAUC`) guidance for depots, liposomes, and MR formulations

See [`fig_G_fda_pauc_psgs.png`](../figures/fig_G_fda_pauc_psgs.png), [`fig_H_pauc_case_studies.png`](../figures/fig_H_pauc_case_studies.png), and [`panel_B_pk_profiles.png`](../figures/panel_B_pk_profiles.png).

- **Interpolation without extrapolation:** Off-grid cutoff times use linear interpolation during ascending concentration and log-linear interpolation during descending concentration; cutoffs past `Tlast` return `NA`.
- **BLQ dominance flagging:** Windows dominated by BLQ-imputed points distort log-scale GMR without hitting zero and should be flagged separately; zero-valued `pAUC` windows yield no parametric BE verdict.
- **Biodegradable PLGA depots / ISFIs / implants:** Separate the initial week-1 burst window (e.g., `AUC0–7 d`) from the sustained erosion plateau (`AUC7 d–t`), mirroring FDA product-specific guidances for leuprolide acetate (`NDA 021379/021488/021731/213150`), leuprolide mesylate (`NDA 211488`), and goserelin implants (`NDA 019726/020578`).
- **Liposomal and nanoparticle drug products:** Analyze encapsulated (liposome-associated) and unencapsulated (free) analytes separately (separate columns or CDISC `PARAMCD`). For liposomal amphotericin B (`PSG_050740`), FDA requires Q1/Q2 (`±5%`), in vitro PBE (`≥ 3` lots), and no `pAUC`, whereas EMA requires `AUC0–10 h` and `AUC10 h–tlast` on liposomal drug.
- **Power sizing:** Size multiphasic and transdermal trials on the **highest-CV pivotal `pAUC`** (`Davanço 2024`: `AUC0–84 h` `CVws = 21.08%`, power `84.37%` vs `Cmax` `14.59%`, power `99.98%`).

## 6. Sample-size planning CV inputs (`PowerTOST`)

See [`fig_K_hvd_sample_size.png`](../figures/fig_K_hvd_sample_size.png) and [`data/hvd_samplesize_tothfalusi2012.csv`](../data/hvd_samplesize_tothfalusi2012.csv).

- `2x2` crossover (ABE): intra-subject CV from log-scale ANOVA MSE (`sqrt(exp(MSE) − 1)`).
- `parallel` (ABE): total CV combining inter- and intra-subject variance.
- Replicate `abel` / `rsabe` / `ntid`: supply both `CVwT` and `CVwR` when known (`CVwT > CVwR` sharply increases `N`). For HVDs, plan at **`GMR = 1.10`** (`0.90`); for non-HVDs, **`GMR = 1.05`** (`0.95`). Full `2×2×4` replicates require roughly **30% fewer subjects** than `2×3×3` partial replicates (`Tothfalusi & Endrenyi 2012`).
