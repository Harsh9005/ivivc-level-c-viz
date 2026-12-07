⚠ literature-tool-override

# Evidence synthesis from the 25-article NCA & BE corpus

Searched on 2026-12-07

Every threshold, constant, sample size, and case-study statistic below was verified offline against the 25-article literature corpus listed in [`docs/literature-bibliography.md`](literature-bibliography.md). Third-party copyrighted PDFs are **not** included in this MIT repository; every entry links to its official `https://doi.org/...` record.

> **Partial-source disclosures:**
> - **Hummel et al. (2009)** ([doi:10.1002/pst.326](https://doi.org/10.1002/pst.326)): verified from Abstract + 67 References only (body text behind publisher paywall).
> - **Schütz, Labes & Wolfsegger (2022)** ([doi:10.18433/jpps32892](https://doi.org/10.18433/jpps32892)): verified from Supplementary Material (`pp. 296-1s–296-7s`, Tables 3–4 and R code; main text `pp. 285–296` omitted from local extract).

---

## 1. Cross-agency IR bioequivalence & DDI matrix

Compiled from Davit et al. (2013), Morais & Lobato (2010), Davit et al. (2012), Fernandes et al. (2024), and Prueksaritanont et al. (2013).

| Domain | US FDA | EU EMA | Health Canada | WHO | Japan (PMDA) |
|---|---|---|---|---|---|
| **Standard ABE 90% CI** | `80.00–125.00%` (`AUC0–t`, `AUC0–∞`, `Cmax`) | `80.00–125.00%` (`AUC0–t`, `Cmax`) | `80.0–125.0%` (`AUC0–t` CI; `Cmax` PE only) | `80.00–125.00%` (`AUC0–t`, `Cmax`) | `80.00–125.00%` (`AUC0–t`, `Cmax`) |
| **HVD scaling analyte & switch** | `AUC`, `Cmax`, `pAUC`; `s_wR ≥ 0.294`, `σ_w0 = 0.25`, `k = 0.892` (`0.893` in Tóthfalusi 2012) | `Cmax` only; `CVwR > 30%`, `k = 0.760` | `AUC0–t`; `CVwR > 30%`, `k = 0.76` | `Cmax` (PQP: `AUC`); `k = 0.76` | No scaling (steady-state / isotope / 2nd rule) |
| **HVD cap & PE constraint** | Uncapped; GMR `80–125%` | Cap **`69.84–143.19%`** at `CVwR ≥ 50%`; GMR `80–125%` | Cap **`66.7–150.0%`** at `CVwR = 57.4%` | Cap **`69.84–143.19%`** at `CVwR ≥ 50%` | `n ≥ 20`, PE `90.00–111.11%` + dissolution |
| **Min `n` & `AUC` truncation** | `n ≥ 12` (`n ≥ 24` RSABE); `≤ 72 h` | `n ≥ 12`; `72 h` | `n ≥ 12`; `72 h` | `n ≥ 12`; `72 h` | No pilot rule; `72 h` |
| **IR fed / fasting** | Both (`800–1,000 kcal`, `50%` fat, 30 min pre-dose) | Per SmPC (`800–1,000 kcal`, `50%` fat) | Per label (both for NTI / solid disp.) | Per label (local diet) | Fasted (`700 kcal`, `≤ 20%` lipid if fed) |
| **Complex IR (nano, microemulsions)** | Product-specific (`pAUC` when relevant) | Fast + fed (10 IPRP agencies incl. Singapore HSA) | Fast + fed | Fast + fed | Fast + fed (+ PPI/achlorhydric if basic pH diff.) |
| **Two-stage interim CI** | Adaptive / group-sequential | `94.12%` CI (`α = 0.0294`) | `α = 0.0294` / adaptive | `94.12%` CI / futility | Add-on `≥ 50%` initial `n` |

- **DDI modeling caveat (`Prueksaritanont 2013`):** Static `80–125%` `AUCR` cutoffs produced up to `90%` false positives, and P-gp `IC50` varied `18–796`-fold. CYP3A4 turnover `kdeg` differed by context (`0.03 h⁻¹` diltiazem TDI, `0.008 h⁻¹` rifampin de-induction, `0.019 h⁻¹` day-7 aprepitant), flipping PBPK predictions for mixed modulators (pioglitazone/midazolam predicted `1.87` vs observed `0.74`).
- **Missing `72 h` sample (`Fernandes 2024`):** US/ZA retain last measurable `t`, AU extrapolates/interpolates, and CA/WHO drop from `AUC0–72 h`. Outlier exclusion is banned except Health Canada (`|studentized residual| > 3`, outside overall range, `≤ 5%` of subjects or `1` if `n ≤ 20`).

---

## 2. All 18 US FDA `pAUC` Product-Specific Guidances (`Hopefl 2025`)

Covering Aug 2020–Aug 2024 ([doi:10.1002/cpt.3561](https://doi.org/10.1002/cpt.3561)): `9` LAIs (`50%`), `4` nasal sprays (`22%`), `2` ER tablets (`11%`), `1` inhalation powder (`6%`), `1` DR capsule (`6%`), `1` transdermal system (`6%`) — `7` pivotal-only, `3` pivotal + supportive, `8` supportive-only (`t` = `Tlast`). Machine-readable table: [`data/fda_pauc_psgs_hopefl2025.csv`](../data/fda_pauc_psgs_hopefl2025.csv); figure: [`fig_G_fda_pauc_psgs.png`](../figures/fig_G_fda_pauc_psgs.png).

| # | Category | Product (NDA) | Pivotal `pAUC` | Supportive `pAUC` | Interval |
|---:|---|---|---|---|---|
| 1 | Inhalation powder | Loxapine inhaled `10 mg` (`022549`) | `AUC0–30 min` *(primary)* | `AUC0–10 min`, `AUC30 min–2 h` | `≤1×/24 h` |
| 2–5 | Nasal spray (4 PSGs) | Naloxone (`212045`, `208969`, `217722`) & nalmefene (`217470`) | – | `AUC0–4`, `0–10`, `10–30 min` | `q2–5 min` |
| 6 | Oral ER tablet | Amphetamine/d-AMP ER (`210526`) | `AUC0–4 h`, `AUC4 h–t` | – | QD |
| 7 | Transdermal | d-AMP TDS `4.5–18 mg/9 h` (`215401`) | `AUC2–9 h` | – | `9 h/24 h` |
| 8 | LAI depot (GnRH) | Leuprolide acetate SC `22.5` & `30 mg` (`021379`, `021488`) | `AUC7 d–t` | – | q3mo |
| 9 | LAI depot (GnRH) | Leuprolide acetate SC `45 mg` (`021731`, `213150`) | `AUC7 d–t` | – | q6mo |
| 10–11 | LAI microsphere (2 PSGs) | Exenatide SC ER `2 mg` (`022200`, `209210`) | – | `AUCwk 4–t` | QW |
| 12 | LAI implant (GnRH) | Goserelin implant `3.6 mg` (`019726`) | `AUC7 d–t` | – | q28d |
| 13 | LAI implant (GnRH) | Goserelin implant `10.8 mg` (`020578`) | `AUC7 d–t` | – | q12wk |
| 14 | LAI implant | Afamelanotide implant `16 mg` (`210797`) | `AUC0–96 h` | `AUC0–14 d` | q2mo |
| 15 | LAI depot (GnRH) | Leuprolide mesylate SC `42 mg` (`211488`) | `AUC7 d–t` | – | q6mo |
| 16 | LAI pellet | Testosterone pellet `75 mg` (`080911`) | – | `AUC60–90 d` | ~q3mo |
| 17 | Oral DR capsule | Budesonide DR `4 mg` (`215935`) | Fast: `AUC4 h–t` | Fast `0–4 h`; Fed `0–4`, `4 h–t` | QD |
| 18 | Oral ER (ADF) | Naloxone/oxycodone ER `20` & `40 mg` (`205777`) | – | `AUC0–3 h`, `AUC0–4 h` | q12h |

- **Empirical multiphasic failure (`Straughn 2026`, [`data/pauc_straughn2026.csv`](../data/pauc_straughn2026.csv)):** Trimodal CTx-1301 vs bimodal d-MPH XR (`N = 45`, 4×4 Williams crossover) passed `0.80–1.25` on `Cmax`, `AUClast`, and `AUC0–∞` at both doses, yet failed 90% CIs on low-dose `AUC0–3 h` (`0.80 [0.74–0.86]`), `AUC9–12 h` (`1.36 [1.25–1.49]` high; `1.31 [1.20–1.44]` low), and `AUC12–16 h` (`1.66 [1.49–1.86]` high; `1.88 [1.68–2.11]` low).
- **Power-limiting `pAUC` (`Davanço 2024`, [`data/pauc_davanco2024.csv`](../data/pauc_davanco2024.csv)):** Buprenorphine 7-day TDS (`n = 52` completers, `τ = 168 h`, 29-day washout, Potvin B `α = 2.94%`): early `AUC0–84 h` showed `CVws = 21.08%` (power `84.37%`) versus `Cmax` (`14.59%`, `99.98%`) and `AUC0–t` (`14.80%`, `99.99%`).

---

## 3. Narrow therapeutic index drugs (NTID) & ICH M13C

Machine-readable tables: [`data/ntid_anno2025_swr_pass.csv`](../data/ntid_anno2025_swr_pass.csv) & [`data/ntid_mina2025_criteria.csv`](../data/ntid_mina2025_criteria.csv); figure: [`fig_J_ntid_anda_m13c.png`](../figures/fig_J_ntid_anda_m13c.png).

- **175 FDA 4-way full-replicate ANDA studies (`Anno 2025`, 2013–2022, 93 ANDAs):** `155` passed (`89%`), `20` failed (`11%`: `16.7%` IR vs `5.9%` ER). Of 20 failures, `90%` failed RSABE alone, `5%` WSV (`σ_wT/σ_wR ≤ 2.5`) alone, and `5%` both; `~90%` involved `Cmax`. Only ER/MR products failed WSV. At `s_wR ≤ 0.05`, `Cmax` passing dropped to **`33.3%`** (`66.7%` failure).
- **Five-agency divergence (`Lee 2025`, status Mar 2025; ICH M13C Step 4 scheduled Feb 2029):** Across **38** union substances, only **2 (`cyclosporine` and `tacrolimus`)** carry NTI status across all five agencies (US FDA, EU EMA, JP PMDA, Health Canada, KR MFDS). Designations are product- and indication-specific (everolimus `≤ 1 mg` transplant is NTI; `2–10 mg` oncology uses standard 2-way BE).
- **ICH M13C benchmark (`Mina 2025`):** Overall study pass rates across 175 studies: EMA `78.29%`, Health Canada `80.00%`, FDA current (`k = 1.05361`) `88.57%`, PMDA `99.43%`. Recommended candidate **Alt. FDA 5** (`90.17%` on 173 α-adjusted studies) introduces a **`90.00–111.11%` lower cap at `σ_wR ≤ 0.10`**, `α = 0.0338`, no point-estimate constraint, and retains upper 90% CI `σ_wT/σ_wR ≤ 2.500` on `AUCt` and `Cmax`.
- **EU partial-replicate proposal (`Paixão 2022`):** `2×3×3` NLIVR (`WSCV ≤ 13.93%` → `90.00–111.11%`; `13.93–30%` → `exp(±0.760·s_wR)`; `> 30%` → `80.00–125.00%`), keeping max Type I error `< 7%` near `13.93%`.

---

## 4. HVD Type I error, sample sizing, and adaptive two-stage designs

Machine-readable tables: [`data/hvd_tie_schutz2022.csv`](../data/hvd_tie_schutz2022.csv), [`data/hvd_samplesize_tothfalusi2012.csv`](../data/hvd_samplesize_tothfalusi2012.csv), [`data/gsd_wen2024.csv`](../data/gsd_wen2024.csv); figures: [`fig_I_hvd_scaling_tie.png`](../figures/fig_I_hvd_scaling_tie.png) and [`fig_K_hvd_sample_size.png`](../figures/fig_K_hvd_sample_size.png).

- **Empirical Type I error at `CVwR = 30%` (`Schütz 2022` Supplement Table 4, `2×2×4`, `1,000,000` sims, `n = 24–144`):** `ABE = 5.00%`; `EMA ABEL = 8.04–8.43%`; `HC ABEL = 8.41–8.57%`; `GCC ABEL = 14.93–26.89%`; `FDA RSABE implied = 13.35–25.51%`; `FDA RSABE desired risk (CVwR = 25.4%) = 6.63% (n = 24) → 5.08% (n = 144)`. At `n = 24`, the 95% `χ²` CI for true `CVwR = 30%` spans **`23.0–43.4%`**.
- **Replicate efficiency (`Tóthfalusi & Endrenyi 2012`):** `2×2×4` uses `~30%` fewer subjects than `2×3×3` (at `CV = 40%`, `GMR = 1.10`, `80%` power: EMA `28` vs `42`; FDA `22` [floor `24`] vs `31`).
- **Two-stage Pocock GSD (`Wen 2024`, FDA RSABE, `t = 0.5`):** `α1 = 0.03101`, `α2 = 0.02972`. Direct Monte Carlo simulation cuts average sample size (`ASN`) to `40–90%` of single-stage `N` without the `1.114` inflation-factor overpowering (`93–96%`). Caution: Type I error approaches `~10%` near true `CV ≈ 29%`.
- **Inverse-normal adaptive TOST (`Loingeville 2025`):** Equal weights (`w1 = w2 = 0.5`) give `α1 = α2 = 0.0304` (`93.92%` CI). Sparse sampling risk: with `10` draws (`0.25–24 h`), discarding profiles with `AUC_%extrap > 20%` removed a median **`42%`** of profiles (IQR `33.3–50%`); collect `12–18` draws (`≥ 3` post-peak) and keep `N ≥ 12` (Type I error hit `0.088` at `N = 8`).
- **Binding futility guardrail (`Østerdal 2024`):** Maintain `α0 ≤ 0.5` to prevent inverted overall confidence intervals (`l > u` seen at `α0 = 1`), and bound expansion to `N2 / N1 < 4`. Higher `(Cmax, AUC)` correlation lowers Stage-2 `n2` (`43.4` at `r = 0.80` → `28.2` at `r = 1.0`).

---

## 5. Foundational NCA and software verification notes

- **TOST (`Schuirmann 1987`):** Two one-sided tests at `α = 0.05` match the 90% CI inside `[θ1, θ2]` and preserve nominal `α` (the legacy Power Approach inflated Type I error to `0.0605–0.1188` across `ν = 10–100`, asymptote `0.20`).
- **`NonCompart` (`Kim 2018`):** Matches Phoenix WinNonlin to 4 decimals on `Theoph` Subject 8 (`320 mg`, linear-up/linear-down: `CMAX = 7.5600 mg/L`, `TMAX = 2.02 h`, `LAMZHL = 8.5100 h`, `AUCLST = 88.5600`, `AUCIFO = 103.9067`, `CLFO = 3.0797 L/h`, `VZFO = 37.8105 L`, `IntAUC(0.5, 11) = 58.26022`).
- **Parallel BE benchmarks (`Fuglsang 2015`):** Eleven consensus datasets (`P1–P11`). Note Table I prints a typo `11.89` for `P9` PE (true value `111.89`, Table II).
- **CDISC & Shiny ecosystem (`Chen 2024`; `Kumar 2026`):** `PmWebSpec` pairs numeric/character flags (`FLGREAS`/`FLGREASC`) for ADaM eCTD packages; `Kumar 2026` demonstrates an `nlmixr2`/`mrgsolve` Shiny PBPK app for 11 pediatric mAbs (`%PE < 35%` validated against `Monolix 2024R1`).
