# BLQ handling, terminal slope, and NCA rules

Summary of non-compartmental analysis (NCA) rules implemented in upstream [`Robterheine/ncaassistant`](https://github.com/Robterheine/ncaassistant) (`v2.0.0`, tag `v2.0.0`, commit `f5ad4ad`, GPL-3.0-or-later; companion manuscript: ter Heine, *The AAPS Journal* 2026;28:163, [doi:10.1208/s12248-026-01316-w](https://doi.org/10.1208/s12248-026-01316-w)) running on `NonCompart`. This document describes published methodological rules only and includes no GPL-3.0 source code.

## 1. Six BLQ handling rules (`apply_blq_rules()`)

Rules apply **per profile** (`Subject × Treatment × Period`) sorted strictly by sampling time before imputation. Text entries (`<0.5`, `<0,195`, `BLQ`, `BQL`, `BLOQ`, `ND`, `NQ`) trigger BLQ flagging when `LLOQ > 0`, while `NS` (no sample) remains missing (`NA`). Imputed observations carry an internal flag so terminal slope regression (`λz`) automatically excludes them.

| Rule code | Pre-dose (`t ≤ 0`) | Post-dose before first quantifiable | Embedded between quantifiable points | After last quantifiable (`t > Tlast`) | All-BLQ profile | Typical application |
|---|---|---|---|---|---|---|
| `rule1` (default) | `0` | `0` | `0` | `NA` | `NA` | Standard regulatory crossover/BE default (ICH M13A aligned) |
| `rule2` | `0` | `0` | `0` | `0` | `0` | Zero substitution across the full profile (`AUCALL` adds first trailing zero trapezoid) |
| `rule3` | `NA` | `NA` | `NA` | `NA` | `NA` | Treat every BLQ as missing; excludes from AUC unless bridged |
| `rule4` | `0` | `LLOQ / 2` | `LLOQ / 2` | `NA` | `NA` | Sensitivity analysis preserving `Tlast`, `Clast`, and `Tlag` |
| `rule5` | `0` (pre-`Cmax`) | `0` (pre-`Cmax`) | `0` pre-`Cmax` / `NA` post-`Cmax` | `NA` | Unchanged | Absorption-phase zero, elimination-phase missing |
| `rule6` | `0` | `LLOQ / 2` | `0` | `0` | `0` | Absorption sensitivity with zero tail (placebo stays `0`) |

> **Pre-dose time adjustment:** A single pre-dose draw slightly before dosing (for example `−0.25 h`) shifts to `t = 0` for NCA while preserving recorded time in metadata. Multiple or mid-profile negative times fail data-quality checks.

> **PopPK transition threshold (`Bergstrand & Karlsson 2009`):** When mixed-effects profiles carry `> 10–15%` BQL observations, dropping BQL biases parameter estimates starting near `10–12%`, and `LOQ/2` can distort variance estimates. Pair NCA sensitivity (`rule1` vs `rule4`) with censored likelihood (`M3`) modeling and a double-panel VPC plotting fraction BQL.

## 2. Trapezoidal AUC integration

- **Linear-up / log-down (`log`, recommended default):** Linear trapezoid when `C(i+1) ≥ C(i)` (or either endpoint is `≤ 0`), and log-linear trapezoid when `C(i+1) < C(i)` with both endpoints positive. Preferred for extravascular, modified-release, and biodegradable depot profiles where late sampling intervals are wide and linear interpolation overestimates exponential decay.
- **Linear trapezoidal (`linear`):** Linear trapezoid across all intervals.

## 3. Terminal elimination slope (`λz`) and quality flags

- **Automatic selection:** Evaluates unweighted log-linear regressions over the last `≥ 3` positive, non-BLQ observations strictly after `Cmax`, maximizing adjusted `R²` (Noe 2020, [doi:10.1002/pst.1979](https://doi.org/10.1002/pst.1979)).
- **Adjusted `R²` cutoff (default `0.70`):** Automatic fits below threshold blank all `λz`-dependent outputs (`LAMZHL`, `AUCIFO`, `AUCIFP`, `AUCPEO`, `AUCPEP`, `CLFO`, `VZFO`, `MRT` variants). Manual point overrides in the Shiny interface record both original and edited point sets.
- **Three non-destructive quality flags:**
  1. `FLAG_SPAN`: `(LAMZUL − LAMZLL) / LAMZHL < 2` (fitted window shorter than two half-lives).
  2. `FLAG_AUCPE`: extrapolated `AUC_%extrap` (`AUCPEO`) exceeds `20%` of `AUC0–∞` (off at steady state).
  3. `FLAG_AUCPBE`: **IV bolus only** when back-extrapolated area (`0` to first post-dose sample) exceeds `20%`.

## 4. Administration routes and special modes

- **Extravascular (default):** Reports apparent `CL/F` (`CLFO`), `Vz/F` (`VZFO`), and `Tlag` (last sample before first measurable observation). Note flip-flop kinetics (`ka < ke`) in long-acting depots, where apparent `t1/2` reflects depot release kinetics.
- **IV bolus:** Excludes `t ≤ 0` pre-dose rows for single-dose `C0` back-extrapolation from the first two positive post-dose draws; keeps `t ≤ 0` for steady-state trough `Cmin`.
- **IV infusion:** Requires infusion duration matching time units; computes `CL`, `Vz`, `Vss`, and infusion-corrected `MRT` (`MRTICIFO`, `MRTICLST`).
- **Steady state (`τ`):** Computes `AUCTAU` (`0–τ`, extrapolated with `λz` if `Tlast < τ`), `CAVG = AUCTAU / τ`, `CMIN_SS`, `CTAU_SS` (nearest observed sample within `±min(0.1τ, 1)`), `AUCTAU_PCTEXT`, `FLUCTP = (Cmax − Cmin) / Cavg × 100`, and `SWING = (Cmax − Cmin) / Cmin`.
- **Metabolite mode:** Blanks clearance, volume, and dose-normalized columns dependent on unknown fraction metabolized (`fm`).
- **Per-kg dosing:** Multiplies `Dose × Weight` per subject/profile before NCA (relevant for `Theoph` benchmark verification: `4.53 mg/kg × 70.5 kg ≈ 320 mg`).
- **Dose proportionality:** Fits the power model `ln(PK) = α + β · ln(Dose)` across `≥ 3` positive doses (Smith et al. 2000, [doi:10.1023/a:1026451721686](https://doi.org/10.1023/a:1026451721686)), comparing the 90% CI of `β` against `[1 + ln(0.80)/ln(r), 1 + ln(1.25)/ln(r)]` where `r = Dmax / Dmin`. Over wide Phase I escalations, Hummel et al. (2009, *abstract only*) discuss exploratory bounds `(0.50, 2.00)`.
- **Sparse preclinical sampling:** For destructive rodent PK, use `PKNCA` (`sparse` Bailer variance estimation), because `NonCompart` requires serial individual profiles.

## 5. Key CDISC SDTM `PPTESTCD` mappings (CT release `2026-03-27`)

| Column | Single-dose `PPTESTCD` | Steady-state `PPTESTCD` | Definition |
|---|---|---|---|
| `CMAX` / `CMAX_DN` | `CMAX` / `CMAXD` | `CMAX` / `CMAXD` | Peak observed concentration (and dose-normalized) |
| `TMAX` / `TLAG` | `TMAX` / `TLAG` | `TMAX` / `TLAG` | Time of `Cmax` / lag before first measurable concentration |
| `AUCLST` / `AUCTAU` | `AUCLST` | `AUCLST` / `AUCTAU` | Area `0–Tlast` / `0–τ` |
| `AUCIFO` / `AUCIFP` | `AUCIFO` / `AUCIFP` | *(blank)* | Area `0–∞` (observed / predicted `Clast`) |
| `AUC_T1_T2` | `AUCINT` | `AUCINT` | Partial AUC (`PPSTINT` / `PPENINT` give bounds) |
| `LAMZ` / `LAMZHL` | `LAMZ` / `LAMZHL` | `LAMZ` / `LAMZHL` | Terminal elimination rate constant / half-life |
| `CLFO` / `CLO` | `CLFO` / `CLO` | `CLFTAU` / `CLTAU` | Apparent / IV clearance |
| `VZFO` / `VZO` | `VZFO` / `VZO` | `VZFTAU` / `VZTAU` | Apparent / IV terminal volume of distribution |
| `FLUCTP` / `SWING` | *(n/a)* | `FLUCP` / `SWING` | Peak-to-trough fluctuation (%) / swing |
