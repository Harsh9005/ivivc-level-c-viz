#!/usr/bin/env python3
# qc-data: synthetic_pk_profiles.csv
# qc-data: synthetic_pk_pauc_summary.csv
"""Panel B: Synthetic 35-day normalized PK profiles with burst and plateau pAUC split."""

import csv
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _ivivc_style as st


def load_num(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    d = load_num(os.path.join(data_dir, "synthetic_pk_profiles.csv"))
    ps = load_rows(os.path.join(data_dir, "synthetic_pk_pauc_summary.csv"))

    fig = st.new_figure(180, 78)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.48, 1.0], left=0.075, right=0.965,
                          bottom=0.20, top=0.80, wspace=0.28)
    ax_pk = fig.add_subplot(gs[0, 0])
    ax_bar = fig.add_subplot(gs[0, 1])

    # Panel a: C/Cmax normalized PK over 35 days with Day-7 pAUC split
    st.clean_axes(ax_pk, y_grid=True)
    ax_pk.axvspan(0, 7.0, color=st.BAND_WARM, alpha=0.55, zorder=0)
    ax_pk.axvspan(7.0, 35.0, color=st.BAND_COOL, alpha=0.35, zorder=0)
    ax_pk.axvline(7.0, color=st.SPINE, linestyle=":", linewidth=0.80, zorder=1)

    series = [
        ("Form. A (Tmax 4 h)", d["pk_A_norm"], d["lo_A_norm"], d["hi_A_norm"], st.ORANGE, st.TXT_ORANGE, "-", "o", 0.04),
        ("Form. B (Tmax 24 h)", d["pk_B_norm"], d["lo_B_norm"], d["hi_B_norm"], st.COBALT, st.TXT_COBALT, "--", "s", 0.24),
        ("Form. C (Tmax 72 h)", d["pk_C_norm"], d["lo_C_norm"], d["hi_C_norm"], st.PURPLE, st.TXT_PURPLE, "-.", "^", 0.69),
    ]
    for lbl, y, lo, hi, col, tcol, ls, mk, _ in series:
        ax_pk.fill_between(d["time_d"], lo, hi, color=col, alpha=0.11, linewidth=0, zorder=1)
        ax_pk.plot(d["time_d"], y, color=col, linestyle=ls, marker=mk,
                   markersize=3.4, linewidth=1.45,
                   markerfacecolor=col, markeredgecolor="#FFFFFF", markeredgewidth=0.4,
                   label=lbl, zorder=3)

    ax_pk.text(3.5, 1.24, "Burst\nAUC(0–7 d)", fontsize=7.0, color=st.TXT_ORANGE,
               ha="center", va="top", fontweight="bold")
    ax_pk.text(21.0, 1.24, "Sustained plateau: AUC(7–35 d)", fontsize=7.0, color=st.TXT_COBALT,
               ha="center", va="top", fontweight="bold")

    ax_pk.text(34.5, 0.72, "C (Tmax 72 h)", fontsize=7.0, fontweight="bold", color=st.TXT_PURPLE, ha="right", va="bottom")
    ax_pk.text(34.5, 0.36, "B (Tmax 24 h)", fontsize=7.0, fontweight="bold", color=st.TXT_COBALT, ha="right", va="bottom")
    ax_pk.text(34.5, 0.14, "A (Tmax 4 h)", fontsize=7.0, fontweight="bold", color=st.TXT_ORANGE, ha="right", va="bottom")

    ax_pk.set_xlim(-1.0, 36.2)
    ax_pk.set_ylim(-0.04, 1.28)
    ax_pk.set_xticks([0, 7, 14, 21, 28, 35])
    ax_pk.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax_pk.set_xlabel("Time post-injection (days)")
    ax_pk.set_ylabel("Normalized concentration (C/Cmax)")
    ax_pk.set_title("35-day PK profiles and day-7 pAUC split", loc="left", pad=5)
    st.panel_badge(ax_pk, "a", dx=-0.12, dy=1.05)

    # Panel b: Stacked partial AUC exposure (exact pre-computed values in h)
    st.clean_axes(ax_bar, y_grid=True)
    x = np.arange(len(ps))
    burst = np.array([float(r["auc_0_7d_h"]) for r in ps])
    plat = np.array([float(r["auc_7_35d_h"]) for r in ps])
    b_pct = [r["burst_share_pct"] for r in ps]
    p_pct = [r["plateau_share_pct"] for r in ps]
    tot = np.array([float(r["auc_total_h"]) for r in ps])
    w = 0.54

    ax_bar.bar(x, burst, width=w, color=st.ORANGE, edgecolor="#FFFFFF", linewidth=0.6,
               label="Burst pAUC (0–7 d)", zorder=3)
    ax_bar.bar(x, plat, width=w, bottom=burst, color=st.COBALT, edgecolor="#FFFFFF", linewidth=0.6,
               label="Plateau pAUC (7–35 d)", zorder=3)

    for i in range(len(ps)):
        ax_bar.text(x[i], burst[i] * 0.5, f"{b_pct[i]}%", ha="center", va="center",
                    fontsize=7.0, fontweight="bold", color="#FFFFFF")
        ax_bar.text(x[i], burst[i] + plat[i] * 0.5, f"{p_pct[i]}%", ha="center", va="center",
                    fontsize=7.0, fontweight="bold", color="#FFFFFF")
        ax_bar.text(x[i], tot[i] + 22, f"{tot[i]:.0f} h", ha="center", va="bottom",
                    fontsize=7.0, fontweight="bold", color=st.INK)

    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(["Form. A\n(low MW)", "Form. B\n(med MW)", "Form. C\n(high MW)"])
    ax_bar.set_ylim(0, 810)
    ax_bar.set_yticks([0, 200, 400, 600, 800])
    ax_bar.set_ylabel("Normalized AUC (h)")
    ax_bar.set_title("Depot pAUC exposure decomposition", loc="left", pad=5)
    ax_bar.legend(loc="upper left", fontsize=7.0, frameon=False)
    st.panel_badge(ax_bar, "b", dx=-0.16, dy=1.05)

    fig.suptitle(
        "High-MW PLGA shifts normalized PK exposure from week-1 burst to sustained plateau pAUC",
        x=0.075, y=0.955, ha="left", fontsize=9.1, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Synthetic data: bi-exponential model (mean ± SEM; 15 draws). Day-7 cutoff mirrors FDA GnRH depot AUC(7 d–t) (Hopefl 2025).",
        x=0.075, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_B_pk_profiles"))


if __name__ == "__main__":
    main()
