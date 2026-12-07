# Upstream `NCA Assistant v2.0.0`: paper diff, CDISC ADNCA, and validation notes

This repository is **MIT-licensed** and does **not** vendor GPL-3.0 source code. For validated R-based non-compartmental analysis (NCA) and bioequivalence (BE) execution, install upstream [`Robterheine/ncaassistant`](https://github.com/Robterheine/ncaassistant) (`v2.0.0`, GPL-3.0-or-later) separately and link your local checkout using [`scripts/r_nca_bridge_example.R`](../scripts/r_nca_bridge_example.R).

## 1. Source manuscript vs upstream `v2.0.0` release

- **Manuscript (CC BY 4.0):** Rob ter Heine, *The AAPS Journal* 2026;28:163 ([doi:10.1208/s12248-026-01316-w](https://doi.org/10.1208/s12248-026-01316-w); received 15 Apr 2026, accepted 10 Sep 2026, published 28 Sep 2026).
- **Upstream repository (GPL-3.0-or-later):** `https://github.com/Robterheine/ncaassistant` (tag `v2.0.0`, commit `f5ad4ad`, released 6 Dec 2026).
- **Public hosted demo (synthetic/training data only — never upload real or pseudonymized subject data):** `https://robterheine.shinyapps.io/NCAassistant`.

| Aspect | Published paper (Sep 2026) | Upstream `v2.0.0` (Dec 2026) |
|---|---|---|
| Base R & `NonCompart` | R 4.5.3, `NonCompart 0.7.1`, `shiny 1.13.0` | `renv.lock` R 4.6.0, `NonCompart 0.8.0` (`R ≥ 4.1.0`) |
| Architecture | 6 Shiny modules | 6 Shiny modules + Shiny-free `R/pipeline.R` (2,192 lines) |
| Scaled BE analysis | Planning only *(note paper discrepancy: p. 6 mentions replicate reference-scaling, while pp. 3 and 10 note BE testing used fixed limits with pooled variance)* | **EMA ABEL & FDA RSABE** in `R/be_scaled.R` (`ilat`/`dlat` Appendix G contrasts); FDA NTID remains planning-only |
| Partial AUC (`pAUC`) | Not formally supported | Full `pAUC`, interval `Cmax`/`Tmax`, pivotal/supportive BE tags, plot shading |
| IV infusion BE | Unsupported | Supported in NCA and BE (`iv_infusion` + duration) |
| Additional NCA modes | Single-dose parent | Steady-state (`AUCτ`, `Cavg`, `Cmin`, `Cτ`, fluctuation, swing), metabolite mode, Smith (2000) dose proportionality, per-kg dosing |
| BLQ & data interlocks | 6 basic rules | 6 positional per-profile rules + `>30` safety interlocks (mixed units, decimal-comma collisions, PII checks, `>ULOQ`, reason-logged exclusions) |
| CDISC support | None | ADNCA importer (`R/adnca_import.R`), standalone converter, SDTM CT `2026-03-27` `PPTESTCD` |
| GxP controlled mode | None | Optional `NCA_GXP_DIR` (`shinymanager` RBAC, hash-chained SQLite audit trail, electronic review signatures) |
| Validation suite | 57 URS; 181 auto + 32 manual tests | **96 URS; 671 auto + 82 manual tests** (ICH Q9 / GAMP 5 Cat 5) |

## 2. CDISC ADNCA conversion rules

- Accepts CSV or XLSX (convert SAS `.xpt` first via `haven::read_xpt()`).
- Time basis chosen explicitly: `NRRLT` (nominal), `ARRLT` (actual relative to last dose), or `MRRLT` (modified relative to last dose).
- Prefers actual treatment/sequence (`TRTA` / `TRTSEQA`) over planned (`TRTP` / `TRTSEQP`).
- Filters to observation rows (`EVID = 0` when present) and `ANL01FL = "Y"`.
- Permits verbatim copies (`DTYPE = "COPY"`); rejects imputed `DTYPE` rows and mixed-unit profiles.
- Emits a conversion log with source SHA-256 hash and exact row filter counts.

## 3. Three-way SHA-256 Analysis Record

Upstream `v2.0.0` exports a self-contained ZIP archive containing:
- `results.xlsx`, `app_results_reference.csv` (and `app_be_reference.csv` for BE)
- `analysis_settings.json` (complete parameters, package versions, exclusions, `pAUC` definitions)
- Standalone pipeline scripts (`nca_pipeline.R`, `be_analysis.R`, `be_scaled.R`, `designs.R`, `utils.R`)
- `reproduce_analysis.R` + `reproduction_check.txt` (`<1e-6` rel diff = `MATCH`, `<1e-3` = `CLOSE`, else `DIFFERENT`)
- `data_integrity.txt` (SHA-256 manifest of raw data, settings, results, and code)
- `analysis_summary.html` + raw input file snapshot.

## 4. Compatibility note on `NonCompart 0.8.5` (tested 7 Dec 2026)

When running `Rscript validation/validation.R` inside an unmodified `v2.0.0` checkout (`56/56` `release_manifest.csv` SHA-256 hashes verified) on **R 4.4.2 (`arm64`)** with `NonCompart 0.8.5`, `PowerTOST 1.5-7`, `nlme 3.1-166`, `replicateBE 1.1.3`, `PKNCA 0.12.1`, and `ncar 0.7.3`, the suite produced **668 PASS / 3 FAIL / 0 ERROR** (`82` manual tests `SKIP`, `96/96` URS covered). All three failures stem from version differences outside `pipeline.R` math:

1. **`IQ-REL-02` (`SUPPORTIVE`):** Package versions differ from `renv.lock` (targets R 4.6.0 / `NonCompart 0.8.0`).
2. **`REL-33` (`CRITICAL` — test assumption):** `pipeline.R` matches manual `lm()` `CLSTP` (`0.869389` at `24 h`) to `3.33e-16`; the test fails only because `NonCompart 0.8.5` fixed the old `0.8.0` `CLSTP` bug that the test expected.
3. **`REV4-02` (`CRITICAL` — direct harness call):** `run_nca()` itself handles steady-state via `.nc_ss_shim()` (`REV4-03`–`REV4-08` pass), while line 3008 of `validation.R` invokes `NonCompart::sNCA(..., SS = TRUE)` without `tau`, which `0.8.5` rejects.

If a formal audit requires `REL-33` and `REV4-02` to pass on an unmodified `v2.0.0` harness, pin `NonCompart 0.8.0` from the CRAN Archive:

```r
install.packages(
  "https://cran.r-project.org/src/contrib/Archive/NonCompart/NonCompart_0.8.0.tar.gz",
  repos = NULL, type = "source"
)
```
