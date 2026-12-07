# Data directory catalog (`data/`)

All figure scripts read directly from pre-computed CSV tables in this folder (`# qc-data:` provenance contract). Tables are split strictly into **synthetic depot demonstration data** and **verbatim published empirical tables**.

## Synthetic PLGA microsphere depot tables (Panels A–F)

| File | Rows | Provenance | Used by |
|---|---:|---|---|
| `synthetic_invitro_release.csv` | 20 | Weibull burst model (`0.5–720 h`) with pre-computed `±SD` bounds | Panel A, Panel F |
| `synthetic_pk_profiles.csv` | 15 | Bi-exponential `C/Cmax`-normalized PK (`0.5–840 h`) with `±SEM` bounds | Panel B, Panel F |
| `synthetic_pk_pauc_summary.csv` | 3 | Trapezoidal burst `AUC(0–7 d)` and plateau `AUC(7–35 d)` shares | Panel B |
| `synthetic_level_c_params.csv` | 3 | Extracted in vitro (`%Rel`, `MDT`, `DE`) and in vivo (`AUC`, `pAUC`, `MRT`, `Tmax`) parameters | Panel C, Panel F |
| `synthetic_level_c_lines.csv` | 100 | OLS regression fits clamped at `≥ 0` with `±1 SE` envelopes (`df = 1`) | Panel C, Panel F |
| `synthetic_ivivc_matrix.csv` | 40 | Full `8 × 5` Level C correlation table (`R²`, `r`, slope, intercept, `p`, sign) | Panel D, Panel F |
| `synthetic_f1f2_similarity.csv` | 6 | FDA/EMA `f1` difference and `f2` similarity factors across paired profiles | Panel E, Panel F |

## Published empirical & regulatory tables (Figures G–K)

| File | Rows | Source citation & DOI | Used by |
|---|---:|---|---|
| `fda_pauc_psgs_hopefl2025.csv` | 18 | Hopefl et al., *Clin Pharmacol Ther* 2025 ([10.1002/cpt.3561](https://doi.org/10.1002/cpt.3561)) | Reference table |
| `fda_pauc_category_counts.csv` | 6 | Aggregated dosage-form counts of the 18 FDA PSGs (`Hopefl 2025`) | Fig. G |
| `fda_pauc_spans_logplot.csv` | 13 | Unique log-time `pAUC` spans across the 18 FDA PSGs (`0` anchored at `0.05 h`) | Fig. G |
| `pauc_straughn2026.csv` | 16 | Straughn et al., *CNS Drugs* 2026 ([10.1007/s40263-026-01319-3](https://doi.org/10.1007/s40263-026-01319-3)) | Fig. H |
| `pauc_davanco2024.csv` | 5 | Davanço et al., *Pharmaceutics* 2024 ([10.3390/pharmaceutics16101249](https://doi.org/10.3390/pharmaceutics16101249)) | Fig. H |
| `hvd_scaling_curves.csv` | 14 | Regulatory scaling equations (`Davit 2012/2013`; EMA/HC/FDA/ABE limits) | Fig. I |
| `hvd_tie_schutz2022.csv` | 11 | Schütz et al., *JPPS* 2022 Suppl. Table 4 ([10.18433/jpps32892](https://doi.org/10.18433/jpps32892))* | Fig. I |
| `ntid_anno2025_swr_pass.csv` | 6 | Anim Anno et al., *AAPS J* 2025 ([10.1208/s12248-025-01020-1](https://doi.org/10.1208/s12248-025-01020-1)) | Fig. J |
| `ntid_mina2025_criteria.csv` | 11 | Mina et al., *Pharm Res* 2025 ([10.1007/s11095-025-03957-6](https://doi.org/10.1007/s11095-025-03957-6)) | Fig. J |
| `hvd_samplesize_tothfalusi2012.csv` | 11 | Tóthfalusi & Endrenyi, *JPPS* 2012 Tables A1–A4 ([10.18433/j3z88f](https://doi.org/10.18433/j3z88f)) | Fig. K |
| `gsd_wen2024.csv` | 6 | Wen et al., *J Probab Stat* 2024 ([10.1155/2024/5636591](https://doi.org/10.1155/2024/5636591)) | Fig. K |

*\*Extracted from `Schütz 2022` Supplementary Material (`pp. 296-4s–296-5s`); main article text was not part of the local extract.*

Rebuild all CSVs deterministically from the repository root with:

```bash
python scripts/build_datasets.py data
```
