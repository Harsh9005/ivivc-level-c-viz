#!/usr/bin/env python3
# qc-data: ntid_anno2025_swr_pass.csv
# qc-data: ntid_mina2025_criteria.csv
"""Figure J: NTID 175 FDA 4-way ANDA outcomes by swR bin (Anno 2025) & ICH M13C benchmark (Mina 2025)."""

import csv
import os
import sys
import numpy as np
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _ivivc_style as st


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    ar = load_rows(os.path.join(data_dir, "ntid_anno2025_swr_pass.csv"))
    mr = load_rows(os.path.join(data_dir, "ntid_mina2025_criteria.csv"))

    fig = st.new_figure(183, 108)
    gs = fig.add_gridspec(1, 2, width_ratios=[0.96, 1.15], left=0.075, right=0.960,
                          bottom=0.20, top=0.73, wspace=0.60)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_m = fig.add_subplot(gs[0, 1])

    # Panel a: Anno 2025 pass rate (%) by swR bin
    st.clean_axes(ax_a, y_grid=True)
    x = np.arange(len(ar))
    cmax = np.array([float(r["cmax_pass_pct"]) for r in ar])
    auct = np.array([float(r["auct_pass_pct"]) for r in ar])
    auci = np.array([float(r["aucinf_pass_pct"]) for r in ar])

    ax_a.plot(x, cmax, color=st.ORANGE, linestyle="-", marker="o", markersize=5.0,
              linewidth=1.50, markeredgecolor="#FFFFFF", markeredgewidth=0.5, label="Cmax", zorder=4)
    ax_a.plot(x, auct, color=st.COBALT, linestyle="--", marker="s", markersize=4.4,
              linewidth=1.40, markeredgecolor="#FFFFFF", markeredgewidth=0.5, label="AUCt", zorder=3)
    ax_a.plot(x, auci, color=st.PURPLE, linestyle="-.", marker="^", markersize=4.4,
              linewidth=1.35, markeredgecolor="#FFFFFF", markeredgewidth=0.5, label="AUC(0–∞)", zorder=3)

    ax_a.annotate(
        "33.3% pass\n(66.7% fail)",
        xy=(0, 33.3), xytext=(0.95, 42.0),
        fontsize=7.0, fontweight="bold", color=st.TXT_ORANGE,
        ha="left", va="center",
        arrowprops=dict(arrowstyle="->", color=st.ORANGE, lw=0.9),
    )
    ax_a.text(0.97, 0.08, "175 studies:\n155 pass (89%)\n20 fail (11%)",
              transform=ax_a.transAxes, fontsize=7.0, color=st.MUTED,
              ha="right", va="bottom",
              bbox=dict(boxstyle="round,pad=0.28", facecolor="#F8FAFC", edgecolor=st.LIGHT_GRAY, lw=0.6))

    x_ticks_lbl = ["≤0.05", "0.05–\n0.10", "0.10–\n0.20", "0.20–\n0.30", "0.30–\n0.40", ">0.40"]
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(x_ticks_lbl, fontsize=7.0)
    ax_a.set_xlim(-0.35, 5.35)
    ax_a.set_ylim(20, 108)
    ax_a.set_yticks([20, 40, 60, 80, 100])
    ax_a.set_xlabel("Reference within-subject SD, swR bin")
    ax_a.set_ylabel("Parameter passing rate (%)")
    ax_a.set_title("FDA ANDA pass rate (Anno 2025)", loc="left", pad=5)
    ha, la = ax_a.get_legend_handles_labels()
    fig.legend(ha, la, loc="upper left", bbox_to_anchor=(0.068, 0.905),
               ncol=3, frameon=False, fontsize=7.0, handlelength=1.4, columnspacing=0.8)
    st.panel_badge(ax_a, "a", dx=-0.18, dy=1.06)

    # Panel b: Mina 2025 overall study pass rates (0-100% bar honoring VA-01)
    st.clean_axes(ax_m, x_grid=True, y_grid=False)
    ym = np.arange(len(mr))[::-1]
    vals = np.array([float(r["study_pass_pct"]) for r in mr])
    gmap = {
        "Recommended": st.ORANGE,
        "Regulatory": st.COBALT,
        "Candidate": st.SKY,
    }
    cols = [gmap[r["group"]] for r in mr]
    ax_m.barh(ym, vals, height=0.50, color=cols, edgecolor="#FFFFFF", linewidth=0.45, zorder=3)
    for yi, v, r in zip(ym, vals, mr):
        tcol = st.TXT_ORANGE if r["group"] == "Recommended" else st.INK
        ax_m.text(v + 1.4, yi, f"{v:.1f}%", va="center", ha="left",
                  fontsize=7.0, fontweight="bold" if r["group"] == "Recommended" else "normal",
                  color=tcol)

    short_c = {
        "Alt. FDA 4 (cap 90–111.11%)": "Alt. FDA 4 (90–111% cap)",
        "FDA current (k = 1.05361)": "FDA current (k = 1.05)",
        "Alt. FDA 7 (cap, no WSV)": "Alt. FDA 7 (no WSV)",
        "Alt. FDA 6 (Alt. 4 + PEC)": "Alt. FDA 6 (+PEC)",
        "Alt. FDA 8 (Alt. 5 + PEC)": "Alt. FDA 8 (+PEC)",
    }
    ax_m.set_yticks(ym)
    ax_m.set_yticklabels([short_c.get(r["criterion"], r["criterion"]) for r in mr], fontsize=7.0)
    ax_m.set_xlim(0, 120)
    ax_m.set_xticks([0, 20, 40, 60, 80, 100])
    ax_m.set_ylim(-0.6, len(mr) - 0.35)
    ax_m.set_xlabel("Overall study pass rate (%)")
    ax_m.set_title("ICH M13C benchmark (Mina 2025)", loc="left", pad=5)
    st.panel_badge(ax_m, "b", dx=-0.16, dy=1.06)

    leg_m = [
        Patch(facecolor=st.ORANGE, label="M13C rec. (Alt. 5)"),
        Patch(facecolor=st.COBALT, label="Current agency"),
        Patch(facecolor=st.SKY, label="Candidate"),
    ]
    fig.legend(handles=leg_m, loc="upper right", bbox_to_anchor=(0.96, 0.905),
               ncol=3, frameon=False, fontsize=7.0, columnspacing=0.9)

    fig.suptitle(
        "Low reference variability penalizes NTID Cmax under uncapped FDA scaling in 175 ANDAs",
        x=0.055, y=0.958, ha="left", fontsize=9.0, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Sources: Anim Anno et al., AAPS J 2025;27:42 (175 4-way studies); Mina et al., Pharm Res 2025;42:2469–2483 (Alt. 5/8: 173 studies, α = 0.0338).",
        x=0.055, y=0.018,
    )
    st.save_outputs(fig, os.path.join(out_dir, "fig_J_ntid_anda_m13c"))


if __name__ == "__main__":
    main()
