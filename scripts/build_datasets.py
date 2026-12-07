#!/usr/bin/env python3
"""Build all pre-computed CSV datasets (synthetic depot + verbatim corpus tables)."""
import csv
import math
import os
import sys
import numpy as np
from scipy import stats

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

def trapz_compat(y, x):
    if hasattr(np, "trapezoid"):
        return float(np.trapezoid(y, x))
    return float(np.trapz(y, x))

def write_csv(name, headers, rows):
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    print(f"WROTE {name}: {len(rows)} rows")

# ---------------------------------------------------------------------------
# 1. SYNTHETIC PLGA MICROSPHERE DEPOT DATA (matches original repo formulas)
# ---------------------------------------------------------------------------
IV_TIMES_H = np.array([0.5, 1, 2, 4, 6, 8, 12, 24, 48, 72,
                       120, 168, 240, 336, 480, 504, 552, 600, 672, 720], dtype=float)
IV_TIMES_D = IV_TIMES_H / 24.0

def weibull_release(t, fmax, tau, beta, burst_frac=0.0, burst_tau=1.0):
    burst = burst_frac * (1.0 - np.exp(-t / burst_tau))
    main = (fmax - burst_frac) * (1.0 - np.exp(-((t / tau) ** beta)))
    return burst + main

release_A = weibull_release(IV_TIMES_H, fmax=88, tau=300, beta=0.75, burst_frac=15, burst_tau=8)
sd_A = release_A * 0.06 + 0.5
release_B = weibull_release(IV_TIMES_H, fmax=68, tau=420, beta=0.70, burst_frac=7, burst_tau=10)
sd_B = release_B * 0.07 + 0.4
release_C = weibull_release(IV_TIMES_H, fmax=58, tau=500, beta=0.68, burst_frac=4.5, burst_tau=11)
sd_C = release_C * 0.08 + 0.3
release_sol = 100.0 * (1.0 - np.exp(-IV_TIMES_H / 4.0))
sd_sol = release_sol * 0.03 + 0.2

rows_iv = []
for i in range(len(IV_TIMES_H)):
    rows_iv.append([
        f"{IV_TIMES_H[i]:.1f}", f"{IV_TIMES_D[i]:.4f}",
        f"{release_A[i]:.3f}", f"{sd_A[i]:.3f}",
        f"{release_B[i]:.3f}", f"{sd_B[i]:.3f}",
        f"{release_C[i]:.3f}", f"{sd_C[i]:.3f}",
        f"{release_sol[i]:.3f}", f"{sd_sol[i]:.3f}",
    ])
write_csv(
    "synthetic_invitro_release.csv",
    ["time_h", "time_d", "rel_A_pct", "sd_A_pct", "rel_B_pct", "sd_B_pct",
     "rel_C_pct", "sd_C_pct", "rel_Sol_pct", "sd_Sol_pct"],
    rows_iv,
)

# In vivo normalized PK profiles (0 to 35 days = 840 h)
PK_TIMES_H = np.array([0.5, 1, 2, 4, 6, 8, 12, 24, 48, 72, 168, 336, 504, 672, 840], dtype=float)
PK_TIMES_D = PK_TIMES_H / 24.0

pk_A_raw = 0.90 * np.exp(-0.004 * PK_TIMES_H) * (1.0 - np.exp(-1.2 * PK_TIMES_H)) + 0.08 * np.exp(-0.0006 * PK_TIMES_H)
pk_A = pk_A_raw / pk_A_raw.max()
sem_A = pk_A * 0.12 + 0.02

pk_B_raw = 0.60 * np.exp(-0.0025 * PK_TIMES_H) * (1.0 - np.exp(-0.20 * PK_TIMES_H)) + 0.20 * np.exp(-0.0005 * PK_TIMES_H)
pk_B = pk_B_raw / pk_B_raw.max()
sem_B = pk_B * 0.14 + 0.02

pk_C_raw = 0.25 * np.exp(-0.0012 * PK_TIMES_H) * (1.0 - np.exp(-0.06 * PK_TIMES_H)) + 0.35 * np.exp(-0.0003 * PK_TIMES_H)
pk_C = pk_C_raw / pk_C_raw.max()
sem_C = pk_C * 0.15 + 0.02

rows_pk = []
for i in range(len(PK_TIMES_H)):
    rows_pk.append([
        f"{PK_TIMES_H[i]:.1f}", f"{PK_TIMES_D[i]:.4f}",
        f"{pk_A[i]:.4f}", f"{sem_A[i]:.4f}",
        f"{pk_B[i]:.4f}", f"{sem_B[i]:.4f}",
        f"{pk_C[i]:.4f}", f"{sem_C[i]:.4f}",
    ])
write_csv(
    "synthetic_pk_profiles.csv",
    ["time_h", "time_d", "pk_A_norm", "sem_A_norm", "pk_B_norm", "sem_B_norm", "pk_C_norm", "sem_C_norm"],
    rows_pk,
)

# Derived depot parameters including partial AUCs (AUC0-7d burst vs AUC7d-35d sustained)
def calc_mdt(times, rel):
    mid_t = (times[:-1] + times[1:]) / 2.0
    mid_r = np.maximum(np.diff(rel), 0.0)
    return float(np.sum(mid_t * mid_r) / np.sum(mid_r))

def calc_de(times, rel):
    auc = trapz_compat(rel, times)
    return float((auc / (rel[-1] * (times[-1] - times[0]))) * 100.0)

def calc_pauc(times, conc, t1, t2):
    mask = (times >= t1) & (times <= t2)
    ts = list(times[mask])
    cs = list(conc[mask])
    if ts[0] > t1:
        ts.insert(0, t1)
        cs.insert(0, float(np.interp(t1, times, conc)))
    if ts[-1] < t2:
        ts.append(t2)
        cs.append(float(np.interp(t2, times, conc)))
    return trapz_compat(np.array(cs), np.array(ts))

iv_map = {"Formulation A": release_A, "Formulation B": release_B, "Formulation C": release_C}
pk_map = {"Formulation A": pk_A, "Formulation B": pk_B, "Formulation C": pk_C}
mw_map = {"Formulation A": "Low MW", "Formulation B": "Medium MW", "Formulation C": "High MW"}

iv_params, pk_params = {}, {}
rows_params, rows_pauc = [], []
for fn in ["Formulation A", "Formulation B", "Formulation C"]:
    rel = iv_map[fn]
    conc = pk_map[fn]
    ivp = {
        "rel_1h": float(np.interp(1, IV_TIMES_H, rel)),
        "rel_6h": float(np.interp(6, IV_TIMES_H, rel)),
        "rel_24h": float(np.interp(24, IV_TIMES_H, rel)),
        "rel_72h": float(np.interp(72, IV_TIMES_H, rel)),
        "rel_7d": float(np.interp(168, IV_TIMES_H, rel)),
        "rel_14d": float(np.interp(336, IV_TIMES_H, rel)),
        "rel_30d": float(np.interp(720, IV_TIMES_H, rel)),
        "mdt_h": calc_mdt(IV_TIMES_H, rel),
        "de_pct": calc_de(IV_TIMES_H, rel),
    }
    auc_tot = trapz_compat(conc, PK_TIMES_H)
    aumc = trapz_compat(conc * PK_TIMES_H, PK_TIMES_H)
    auc_0_7 = calc_pauc(PK_TIMES_H, conc, 0.5, 168.0)
    auc_7_35 = calc_pauc(PK_TIMES_H, conc, 168.0, 840.0)
    pkp = {
        "auc_norm_h": auc_tot,
        "auc_0_7d_h": auc_0_7,
        "auc_7_35d_h": auc_7_35,
        "pauc_burst_pct": 100.0 * auc_0_7 / auc_tot,
        "pauc_plateau_pct": 100.0 * auc_7_35 / auc_tot,
        "mrt_h": aumc / auc_tot,
        "tmax_h": float(PK_TIMES_H[int(np.argmax(conc))]),
    }
    iv_params[fn] = ivp
    pk_params[fn] = pkp
    rows_params.append([
        fn, mw_map[fn],
        f"{ivp['rel_1h']:.2f}", f"{ivp['rel_6h']:.2f}", f"{ivp['rel_24h']:.2f}",
        f"{ivp['rel_72h']:.2f}", f"{ivp['rel_7d']:.2f}", f"{ivp['rel_14d']:.2f}",
        f"{ivp['rel_30d']:.2f}", f"{ivp['mdt_h']:.2f}", f"{ivp['de_pct']:.2f}",
        f"{pkp['auc_norm_h']:.2f}", f"{pkp['auc_0_7d_h']:.2f}", f"{pkp['auc_7_35d_h']:.2f}",
        f"{pkp['pauc_burst_pct']:.1f}", f"{pkp['pauc_plateau_pct']:.1f}",
        f"{pkp['mrt_h']:.2f}", f"{pkp['tmax_h']:.1f}",
    ])
    rows_pauc.append([
        fn, mw_map[fn], f"{auc_0_7:.2f}", f"{auc_7_35:.2f}", f"{auc_tot:.2f}",
        f"{pkp['pauc_burst_pct']:.1f}", f"{pkp['pauc_plateau_pct']:.1f}",
    ])
    print(f"  {fn}: rel24h={ivp['rel_24h']:.2f}%, rel30d={ivp['rel_30d']:.2f}%, MDT={ivp['mdt_h']:.1f}h, DE={ivp['de_pct']:.2f}%, AUC={auc_tot:.1f}h, AUC0-7d={auc_0_7:.1f}h ({pkp['pauc_burst_pct']:.1f}%), AUC7-35d={auc_7_35:.1f}h ({pkp['pauc_plateau_pct']:.1f}%), MRT={pkp['mrt_h']:.1f}h, Tmax={pkp['tmax_h']:.1f}h")

write_csv(
    "synthetic_level_c_params.csv",
    ["formulation", "plga_mw", "rel_1h", "rel_6h", "rel_24h", "rel_72h", "rel_7d",
     "rel_14d", "rel_30d", "mdt_h", "de_pct", "auc_norm_h", "auc_0_7d_h", "auc_7_35d_h",
     "pauc_burst_pct", "pauc_plateau_pct", "mrt_h", "tmax_h"],
    rows_params,
)
write_csv(
    "synthetic_pk_pauc_summary.csv",
    ["formulation", "plga_mw", "auc_0_7d_h", "auc_7_35d_h", "auc_total_h", "burst_share_pct", "plateau_share_pct"],
    rows_pauc,
)

# Level C correlation matrix (8 in vitro x 5 in vivo, including pAUCs)
iv_defs = [
    ("rel_1h", "%Rel 1 h"), ("rel_6h", "%Rel 6 h"), ("rel_24h", "%Rel 24 h"),
    ("rel_72h", "%Rel 72 h"), ("rel_7d", "%Rel 7 d"), ("rel_14d", "%Rel 14 d"),
    ("mdt_h", "MDT (h)"), ("de_pct", "DE (%)"),
]
pk_defs = [
    ("auc_norm_h", "AUC_norm (h)"),
    ("auc_0_7d_h", "pAUC 0–7 d (h)"),
    ("auc_7_35d_h", "pAUC 7–35 d (h)"),
    ("mrt_h", "MRT (h)"),
    ("tmax_h", "Tmax (h)"),
]
f_order = ["Formulation A", "Formulation B", "Formulation C"]
rows_mat = []
for ivk, ivlbl in iv_defs:
    for pkk, pklbl in pk_defs:
        x = np.array([iv_params[f][ivk] for f in f_order])
        y = np.array([pk_params[f][pkk] for f in f_order])
        sl, ic, r, p, se = stats.linregress(x, y)
        rows_mat.append([
            ivk, ivlbl, pkk, pklbl, f"{r**2:.4f}", f"{r:.4f}", f"{sl:.4f}",
            f"{ic:.4f}", f"{p:.4f}", "positive" if sl > 0 else "negative",
        ])
write_csv(
    "synthetic_ivivc_matrix.csv",
    ["iv_key", "iv_label", "pk_key", "pk_label", "r2", "r", "slope", "intercept", "p_value", "direction"],
    rows_mat,
)

# f1 / f2 similarity table
def calc_f1_f2(ref, test):
    diff = np.abs(ref - test)
    f1 = (diff.sum() / ref.sum()) * 100.0
    n = len(ref)
    f2 = 50.0 * np.log10(((1.0 + (1.0 / n) * np.sum(diff ** 2)) ** (-0.5)) * 100.0)
    return float(f1), float(f2)

rmap = {"A": release_A, "B": release_B, "C": release_C, "Sol": release_sol}
rows_f12 = []
for ref, tst in [("B", "C"), ("A", "B"), ("A", "C"), ("A", "Sol"), ("B", "Sol"), ("C", "Sol")]:
    f1, f2 = calc_f1_f2(rmap[ref], rmap[tst])
    rows_f12.append([
        f"{ref} vs {tst}", ref, tst, f"{f1:.2f}", f"{f2:.2f}",
        "Similar" if f1 <= 15 else "Different",
        "Similar" if f2 >= 50 else "Different",
        "Depot-Depot" if tst != "Sol" else "Depot-Control",
    ])
write_csv(
    "synthetic_f1f2_similarity.csv",
    ["pair", "ref", "test", "f1", "f2", "f1_verdict", "f2_verdict", "group"],
    rows_f12,
)

# ---------------------------------------------------------------------------
# 2. EMPIRICAL: ALL 18 US FDA pAUC PSGs (Hopefl et al., CPT 2025;117:1185-1193)
#    + EMA Liposomal Amphotericin B reference row (clearly tagged EMA)
# ---------------------------------------------------------------------------
# Windows converted to hours ONLY for numeric span plotting; verbatim label preserved!
# For 't' (last measurable time point), span plotted to typical dosing interval (clearly marked open-ended).
psg_rows = [
    # id, agency, product, nda, category, role, rationale, window_label, start_h, end_h, open_ended, interval
    [1, "US FDA", "Loxapine inhaled 10 mg", "022549", "Inhalation powder", "Pivotal + Supportive", "Quick onset", "AUC0–30 min", 0.0, 0.5, "no", "≤1×/24 h"],
    [2, "US FDA", "Naloxone nasal 8 mg", "212045", "Nasal spray", "Supportive", "Quick onset", "AUC0–4, 0–10, 10–30 min", 0.0, 0.5, "no", "q2–3 min"],
    [3, "US FDA", "Naloxone nasal 4 mg", "208969", "Nasal spray", "Supportive", "Quick onset", "AUC0–4, 0–10, 10–30 min", 0.0, 0.5, "no", "q2–3 min"],
    [4, "US FDA", "Nalmefene nasal 2.7 mg", "217470", "Nasal spray", "Supportive", "Quick onset", "AUC0–4, 0–10, 10–30 min", 0.0, 0.5, "no", "q2–5 min"],
    [5, "US FDA", "Naloxone metered 3 mg", "217722", "Nasal spray", "Supportive", "Quick onset", "AUC0–4, 0–10, 10–30 min", 0.0, 0.5, "no", "q2–3 min"],
    [6, "US FDA", "Amphetamine/d-AMP ER tab", "210526", "Oral ER tablet", "Pivotal", "PK/PD", "AUC0–4 h; AUC4 h–t", 0.0, 24.0, "yes", "QD (24 h)"],
    [7, "US FDA", "d-AMP TDS 4.5–18 mg/9 h", "215401", "Transdermal", "Pivotal", "PK/PD", "AUC2–9 h", 2.0, 9.0, "no", "9 h/24 h"],
    [8, "US FDA", "Leuprolide SC 22.5 & 30 mg", "021379/021488", "LAI depot/implant", "Pivotal", "LAI", "AUC7 d–t", 168.0, 2160.0, "yes", "q3mo (90 d)"],
    [9, "US FDA", "Leuprolide SC 45 mg", "021731/213150", "LAI depot/implant", "Pivotal", "LAI", "AUC7 d–t", 168.0, 4320.0, "yes", "q6mo (180 d)"],
    [10, "US FDA", "Exenatide SC ER 2 mg (vial)", "022200", "LAI depot/implant", "Supportive", "LAI", "AUCwk 4–t", 672.0, 1680.0, "yes", "QW (multi-wk)"],
    [11, "US FDA", "Exenatide SC ER 2 mg (BCise)", "209210", "LAI depot/implant", "Supportive", "LAI", "AUCwk 4–t", 672.0, 1680.0, "yes", "QW (multi-wk)"],
    [12, "US FDA", "Goserelin implant 3.6 mg", "019726", "LAI depot/implant", "Pivotal", "LAI", "AUC7 d–t", 168.0, 672.0, "yes", "q28d"],
    [13, "US FDA", "Goserelin implant 10.8 mg", "020578", "LAI depot/implant", "Pivotal", "LAI", "AUC7 d–t", 168.0, 2016.0, "yes", "q12wk (84 d)"],
    [14, "US FDA", "Afamelanotide implant 16 mg", "210797", "LAI depot/implant", "Pivotal + Supportive", "LAI", "AUC0–96 h (piv); 0–14 d", 0.0, 96.0, "no", "q2mo (60 d)"],
    [15, "US FDA", "Leuprolide mesylate SC 42 mg", "211488", "LAI depot/implant", "Pivotal", "LAI", "AUC7 d–t", 168.0, 4320.0, "yes", "q6mo (180 d)"],
    [16, "US FDA", "Testosterone pellet 75 mg", "080911", "LAI depot/implant", "Supportive", "LAI", "AUC60–90 d", 1440.0, 2160.0, "no", "~q3mo (90 d)"],
    [17, "US FDA", "Budesonide DR cap 4 mg", "215935", "Oral DR capsule", "Pivotal + Supportive", "GI local", "Fast AUC4 h–t", 4.0, 24.0, "yes", "QD (24 h)"],
    [18, "US FDA", "Naloxone/oxycodone ER tab", "205777", "Oral ER tablet", "Supportive", "Abuse-deterrent", "AUC0–3 h; AUC0–4 h", 0.0, 4.0, "no", "q12h"],
]
write_csv(
    "fda_pauc_psgs_hopefl2025.csv",
    ["psg_no", "agency", "product", "nda", "category", "role", "rationale",
     "window_label", "start_h", "end_h", "open_ended_t", "dosing_interval"],
    psg_rows,
)

# Pre-aggregated category counts for F30 exact match!
cat_counts = [
    ["LAI depot/implant", 5, 1, 3, 9],
    ["Nasal spray", 0, 0, 4, 4],
    ["Oral ER tablet", 1, 0, 1, 2],
    ["Inhalation powder", 0, 1, 0, 1],
    ["Oral DR capsule", 0, 1, 0, 1],
    ["Transdermal", 1, 0, 0, 1],
]
write_csv(
    "fda_pauc_category_counts.csv",
    ["category", "pivotal_only", "pivotal_and_supportive", "supportive_only", "total"],
    cat_counts,
)

# ---------------------------------------------------------------------------
# 3. EMPIRICAL: pAUC CASE STUDIES (Straughn 2026 & Davanço 2024)
# ---------------------------------------------------------------------------
straughn_rows = [
    # dose_arm, metric, metric_type, gmr, ci_low, ci_high, be_status
    ["High (50 vs 40 mg)", "Cmax", "Conventional", 1.03, 0.95, 1.12, "Pass"],
    ["High (50 vs 40 mg)", "AUClast", "Conventional", 1.17, 1.12, 1.21, "Pass"],
    ["High (50 vs 40 mg)", "AUC0–∞", "Conventional", 1.18, 1.13, 1.22, "Pass"],
    ["High (50 vs 40 mg)", "AUC0–3 h", "Partial AUC", 0.86, 0.80, 0.93, "Pass"],
    ["High (50 vs 40 mg)", "AUC3–6 h", "Partial AUC", 1.01, 0.92, 1.10, "Pass"],
    ["High (50 vs 40 mg)", "AUC6–9 h", "Partial AUC", 1.09, 0.99, 1.19, "Pass"],
    ["High (50 vs 40 mg)", "AUC9–12 h", "Partial AUC", 1.36, 1.25, 1.49, "Fail"],
    ["High (50 vs 40 mg)", "AUC12–16 h", "Partial AUC", 1.66, 1.49, 1.86, "Fail"],
    ["Low (6.25 vs 5 mg)", "Cmax", "Conventional", 0.92, 0.84, 1.00, "Pass"],
    ["Low (6.25 vs 5 mg)", "AUClast", "Conventional", 1.12, 1.07, 1.17, "Pass"],
    ["Low (6.25 vs 5 mg)", "AUC0–∞", "Conventional", 1.13, 1.09, 1.18, "Pass"],
    ["Low (6.25 vs 5 mg)", "AUC0–3 h", "Partial AUC", 0.80, 0.74, 0.86, "Fail"],
    ["Low (6.25 vs 5 mg)", "AUC3–6 h", "Partial AUC", 0.91, 0.83, 1.00, "Pass"],
    ["Low (6.25 vs 5 mg)", "AUC6–9 h", "Partial AUC", 1.00, 0.91, 1.10, "Pass"],
    ["Low (6.25 vs 5 mg)", "AUC9–12 h", "Partial AUC", 1.31, 1.20, 1.44, "Fail"],
    ["Low (6.25 vs 5 mg)", "AUC12–16 h", "Partial AUC", 1.88, 1.68, 2.11, "Fail"],
]
write_csv(
    "pauc_straughn2026.csv",
    ["dose_arm", "metric", "metric_type", "gmr", "ci_low", "ci_high", "be_status"],
    straughn_rows,
)

davanco_rows = [
    # metric, gmr_pct, ci_low_pct, ci_high_pct, cvws_pct, power_pct, role
    ["AUC0–84 h", 110.62, 103.21, 118.57, 21.08, 84.37, "Limiting pAUC"],
    ["AUC84–t", 102.69, 97.39, 108.28, 16.03, 100.00, "Late pAUC"],
    ["AUC0–t", 105.58, 100.54, 110.88, 14.80, 99.99, "Total exposure"],
    ["AUC0–∞", 104.46, 99.45, 109.73, 14.68, 100.00, "Extrapolated"],
    ["Cmax", 106.53, 101.50, 111.80, 14.59, 99.98, "Peak"],
]
write_csv(
    "pauc_davanco2024.csv",
    ["metric", "gmr_pct", "ci_low_pct", "ci_high_pct", "cvws_pct", "power_pct", "role"],
    davanco_rows,
)

# ---------------------------------------------------------------------------
# 4. REGULATORY HVD SCALING CURVES + SCHUTZ 2022 TABLE 4 EMPIRICAL TIE
# ---------------------------------------------------------------------------
cvs = np.array([15, 20, 25, 29.9, 30, 35, 40, 45, 50, 55, 57.4, 60, 65, 70], dtype=float)
scale_rows = []
for cv in cvs:
    swr = math.sqrt(math.log((cv / 100.0) ** 2 + 1.0))
    abe_l, abe_u = 80.0, 125.0
    if cv <= 30.0:
        ema_u = 125.0
        hc_u = 125.0
        fda_u = 125.0 if cv < 30.0 else math.exp((math.log(1.25) / 0.25) * swr) * 100.0
    else:
        ema_swr = min(swr, math.sqrt(math.log(0.50 ** 2 + 1.0)))
        ema_u = math.exp(0.760 * ema_swr) * 100.0
        hc_swr = min(swr, math.sqrt(math.log(0.574 ** 2 + 1.0)))
        hc_u = min(math.exp(0.760 * hc_swr) * 100.0, 150.00)
        fda_u = math.exp((math.log(1.25) / 0.25) * swr) * 100.0
    scale_rows.append([
        f"{cv:.1f}", f"{swr:.4f}",
        f"{abe_l:.2f}", f"{abe_u:.2f}",
        f"{10000.0/ema_u:.2f}", f"{ema_u:.2f}",
        f"{10000.0/hc_u:.2f}", f"{hc_u:.2f}",
        f"{10000.0/fda_u:.2f}", f"{fda_u:.2f}",
    ])
write_csv(
    "hvd_scaling_curves.csv",
    ["cv_wr_pct", "s_wr", "abe_low", "abe_high", "ema_low", "ema_high",
     "hc_low", "hc_high", "fda_implied_low", "fda_implied_high"],
    scale_rows,
)

# Exact verbatim Table 4 from Schütz, Labes & Wolfsegger (2022) Supplement (2x2x4, 10^6 sims)
n_list = [24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144]
tie_abe  = [0.0500]*11
tie_ema  = [0.0804, 0.0819, 0.0823, 0.0827, 0.0831, 0.0836, 0.0834, 0.0839, 0.0838, 0.0843, 0.0840]
tie_hc   = [0.0841, 0.0846, 0.0846, 0.0852, 0.0851, 0.0855, 0.0855, 0.0855, 0.0855, 0.0857, 0.0857]
tie_gcc  = [0.1493, 0.1931, 0.2324, 0.2621, 0.2664, 0.2668, 0.2670, 0.2684, 0.2683, 0.2689, 0.2688]
tie_fda1 = [0.1335, 0.1536, 0.1708, 0.1871, 0.2006, 0.2134, 0.2245, 0.2336, 0.2418, 0.2494, 0.2551]
tie_fda2 = [0.0663, 0.0629, 0.0600, 0.0576, 0.0557, 0.0542, 0.0532, 0.0523, 0.0517, 0.0514, 0.0508]
tie_rows = []
for i, n in enumerate(n_list):
    tie_rows.append([
        n, f"{tie_abe[i]*100:.2f}", f"{tie_ema[i]*100:.2f}", f"{tie_hc[i]*100:.2f}",
        f"{tie_gcc[i]*100:.2f}", f"{tie_fda1[i]*100:.2f}", f"{tie_fda2[i]*100:.2f}",
    ])
write_csv(
    "hvd_tie_schutz2022.csv",
    ["n_subjects", "abe_pct", "abel_ema_pct", "abel_hc_pct", "abel_gcc_pct",
     "rsabe_fda_implied_pct", "rsabe_fda_desired_pct"],
    tie_rows,
)

# ---------------------------------------------------------------------------
# 5. EMPIRICAL: NTID 175 FDA ANDA STUDIES (Anno 2025 & Mina 2025)
# ---------------------------------------------------------------------------
anno_rows = [
    ["≤0.05", 33.3, 100.0, 100.0],
    ["0.05–0.10", 78.6, 73.0, 75.0],
    ["0.10–0.20", 88.0, 91.0, 96.8],
    ["0.20–0.30", 100.0, 96.8, 100.0],
    ["0.30–0.40", 100.0, 100.0, 100.0],
    [">0.40", 100.0, 100.0, 100.0],
]
write_csv(
    "ntid_anno2025_swr_pass.csv",
    ["swr_bin", "cmax_pass_pct", "auct_pass_pct", "aucinf_pass_pct"],
    anno_rows,
)

# Mina 2025 overall study pass rates (verbatim) + SWR bin pass rates (Table II)
mina_rows = [
    ["PMDA (JP)", "Regulatory", 99.43, 100.00, 100.00, 100.00, 98.77],
    ["Alt. FDA 1 (AUCt only)", "Candidate", 95.43, 83.33, 90.77, 99.50, 98.77],
    ["Alt. FDA 7 (cap, no WSV)", "Candidate", 93.14, 100.00, 95.38, 94.00, 98.77],
    ["Alt. FDA 4 (cap 90–111.11%)", "Candidate", 92.00, 83.33, 92.31, 94.00, 98.77],
    ["Paixão 1 (AUCt only)", "Candidate", 90.86, 100.00, 96.92, 94.50, 96.30],
    ["Alt. FDA 5 (M13C rec.)", "Recommended", 90.17, "", 92.06, 92.00, 98.77],
    ["FDA current (k = 1.05361)", "Regulatory", 88.57, 75.00, 86.52, 95.44, 99.09],
    ["Alt. FDA 6 (Alt. 4 + PEC)", "Candidate", 86.29, 83.33, 92.31, 91.50, 88.89],
    ["Alt. FDA 8 (Alt. 5 + PEC)", "Candidate", 84.97, "", 92.06, 90.50, 86.42],
    ["Health Canada (CDD)", "Regulatory", 80.00, 100.00, 96.92, 92.50, 77.78],
    ["EMA (+ASEAN/TGA)", "Regulatory", 78.29, 100.00, 96.92, 92.00, 75.31],
]
write_csv(
    "ntid_mina2025_criteria.csv",
    ["criterion", "group", "study_pass_pct", "bin_le_005", "bin_005_010", "bin_010_020", "bin_gt_020"],
    mina_rows,
)

# ---------------------------------------------------------------------------
# 6. EMPIRICAL: HVD SAMPLE SIZE (Tothfalusi 2012 Tables A1–A4, GMR = 1.10)
#    + Two-stage Pocock GSD (Wen 2024, 90% power, 2x3x3)
# ---------------------------------------------------------------------------
toth_cv = [30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80]
ema3_80 = [45, 45, 42, 37, 37, 40, 44, 50, 56, 62, 68]
ema4_80 = [30, 31, 28, 27, 27, 28, 31, 33, 38, 42, 46]
fda3_80 = [39, 34, 31, 29, 28, 28, 30, 31, 31, 34, 37]
fda4_80 = [27, 24, 22, 21, 21, 21, 21, 22, 23, 24, 25]
ema3_90 = [62, 63, 57, 51, 51, 53, 60, 67, 76, 85, 93]
ema4_90 = [42, 43, 39, 37, 36, 38, 41, 46, 52, 58, 62]
fda3_90 = [55, 47, 43, 40, 40, 42, 50, 53, 61, 68, 75]
fda4_90 = [38, 34, 30, 30, 30, 31, 33, 35, 43, 48, 51]
toth_rows = []
for i, cv in enumerate(toth_cv):
    toth_rows.append([
        cv, ema3_80[i], ema4_80[i], fda3_80[i], fda4_80[i],
        ema3_90[i], ema4_90[i], fda3_90[i], fda4_90[i],
    ])
write_csv(
    "hvd_samplesize_tothfalusi2012.csv",
    ["cv_pct", "ema_2x3x3_p80", "ema_2x2x4_p80", "fda_2x3x3_p80", "fda_2x2x4_p80",
     "ema_2x3x3_p90", "ema_2x2x4_p90", "fda_2x3x3_p90", "fda_2x2x4_p90"],
    toth_rows,
)

# Wen 2024 (2x3x3, 90% power, alpha1=0.03101, alpha2=0.02972, Direct sim vs IF 1.114)
wen_rows = [
    ["CV 30%, GMR 1.00", 30, 1.00, 30, 23.09, 46.07, 36, 25.15, 60.29],
    ["CV 30%, GMR 1.10", 30, 1.10, 66, 43.88, 67.04, 66, 43.90, 66.98],
    ["CV 50%, GMR 1.00", 50, 1.00, 36, 26.02, 55.47, 36, 26.01, 55.49],
    ["CV 50%, GMR 1.10", 50, 1.10, 42, 29.90, 57.64, 48, 32.22, 65.76],
    ["CV 50%, GMR 0.85", 50, 0.85, 108, 67.14, 75.67, 168, 98.22, 83.07],
    ["CV 80%, GMR 1.10", 80, 1.10, 60, 37.81, 73.98, 84, 49.54, 82.06],
]
write_csv(
    "gsd_wen2024.csv",
    ["scenario", "cv_pct", "gmr", "direct_nmax", "direct_asn", "direct_ipr_pct",
     "if_nmax", "if_asn", "if_ipr_pct"],
    wen_rows,
)

print("ALL CSVs BUILT SUCCESSFULLY.")

# ---------------------------------------------------------------------------
# 7. APPEND PRE-COMPUTED RIBBON BOUNDS, CLAMPED OLS LINES & LOG-SPAN TABLE
# ---------------------------------------------------------------------------
def _enrich_outputs(csv_dir):
    # Clipped SD bounds on synthetic_invitro_release.csv
    p_iv = os.path.join(csv_dir, "synthetic_invitro_release.csv")
    rows = list(csv.DictReader(open(p_iv, encoding="utf-8")))
    hdr = list(rows[0].keys()) + [
        "lo_A_pct", "hi_A_pct", "lo_B_pct", "hi_B_pct",
        "lo_C_pct", "hi_C_pct", "lo_Sol_pct", "hi_Sol_pct",
    ]
    out = []
    for r in rows:
        nr = dict(r)
        for k in ["A", "B", "C", "Sol"]:
            yv = float(r[f"rel_{k}_pct"])
            sv = float(r[f"sd_{k}_pct"])
            nr[f"lo_{k}_pct"] = f"{max(0.0, yv - sv):.3f}"
            nr[f"hi_{k}_pct"] = f"{min(104.0, yv + sv):.3f}"
        out.append([nr[h] for h in hdr])
    with open(p_iv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(out)

    # Clipped SEM bounds on synthetic_pk_profiles.csv
    p_pk = os.path.join(csv_dir, "synthetic_pk_profiles.csv")
    rows = list(csv.DictReader(open(p_pk, encoding="utf-8")))
    hdr = list(rows[0].keys()) + [
        "lo_A_norm", "hi_A_norm", "lo_B_norm", "hi_B_norm", "lo_C_norm", "hi_C_norm",
    ]
    out = []
    for r in rows:
        nr = dict(r)
        for k in ["A", "B", "C"]:
            yv = float(r[f"pk_{k}_norm"])
            sv = float(r[f"sem_{k}_norm"])
            nr[f"lo_{k}_norm"] = f"{max(0.0, yv - sv):.4f}"
            nr[f"hi_{k}_norm"] = f"{min(1.18, yv + sv):.4f}"
        out.append([nr[h] for h in hdr])
    with open(p_pk, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(out)

    # Non-negative clamped OLS lines with +-1 SE (df = 1)
    par = list(csv.DictReader(open(os.path.join(csv_dir, "synthetic_level_c_params.csv"), encoding="utf-8")))
    pairs = [
        ("de_pct", "auc_norm_h"),
        ("mdt_h", "mrt_h"),
        ("rel_24h", "tmax_h"),
        ("rel_7d", "auc_7_35d_h"),
    ]
    lrows = []
    for xk, yk in pairs:
        xs = np.array([float(r[xk]) for r in par])
        ys = np.array([float(r[yk]) for r in par])
        sl, ic, rval, pval, _ = stats.linregress(xs, ys)
        xg = np.linspace(min(xs) - 0.08 * (max(xs) - min(xs)),
                         max(xs) + 0.08 * (max(xs) - min(xs)), 25)
        yg = np.maximum(0.0, sl * xg + ic)
        resid = ys - (sl * xs + ic)
        s_err = float(np.sqrt(np.sum(resid ** 2) / max(len(xs) - 2, 1)))
        xm = float(np.mean(xs))
        ssx = float(np.sum((xs - xm) ** 2))
        se_line = s_err * np.sqrt(1.0 / len(xs) + (xg - xm) ** 2 / ssx)
        ylo = np.maximum(0.0, yg - se_line)
        yhi = yg + se_line
        for i in range(len(xg)):
            lrows.append([xk, yk, f"{xg[i]:.4f}", f"{yg[i]:.4f}", f"{ylo[i]:.4f}", f"{yhi[i]:.4f}",
                          f"{rval ** 2:.4f}", f"{sl:.4f}", f"{pval:.4f}"])
    write_csv(
        "synthetic_level_c_lines.csv",
        ["x_key", "y_key", "x_val", "y_fit", "y_lo_1se", "y_hi_1se", "r2", "slope", "p_value"],
        lrows,
    )

    # Unique log-time pAUC spans (0 anchored at 0.05 h = 3 min for log scale)
    span_rows = [
        ["Leuprolide SC 45 mg", 168.0, 168.0, 4320.0, "Pivotal", "yes", 1],
        ["Leuprolide mesylate 42 mg", 168.0, 168.0, 4320.0, "Pivotal", "yes", 1],
        ["Leuprolide SC 22.5/30 mg", 168.0, 168.0, 2160.0, "Pivotal", "yes", 1],
        ["Testosterone pellet 75 mg", 1440.0, 1440.0, 2160.0, "Supportive", "no", 1],
        ["Goserelin implant 10.8 mg", 168.0, 168.0, 2016.0, "Pivotal", "yes", 1],
        ["Exenatide SC ER (2 NDAs)", 672.0, 672.0, 1680.0, "Supportive", "yes", 2],
        ["Goserelin implant 3.6 mg", 168.0, 168.0, 672.0, "Pivotal", "yes", 1],
        ["Afamelanotide implant 16 mg", 0.0, 0.05, 96.0, "Pivotal + Supportive", "no", 1],
        ["Budesonide DR cap 4 mg", 4.0, 4.0, 24.0, "Pivotal + Supportive", "yes", 1],
        ["AMP/d-AMP ER tab", 0.0, 0.05, 24.0, "Pivotal", "yes", 1],
        ["d-AMP TDS (9 h wear)", 2.0, 2.0, 9.0, "Pivotal", "no", 1],
        ["Naloxone/oxycodone ER", 0.0, 0.05, 4.0, "Supportive", "no", 1],
        ["Loxapine inh. / 4 nasal*", 0.0, 0.05, 0.5, "Pivotal + Supportive", "no", 5],
    ]
    write_csv(
        "fda_pauc_spans_logplot.csv",
        ["label", "start_h_true", "start_h_plot", "end_h", "role", "open_ended", "n_psgs"],
        span_rows,
    )

_enrich_outputs(OUT)
