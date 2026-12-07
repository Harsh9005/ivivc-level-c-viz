#!/usr/bin/env python3
# qc-data: hvd_scaling_curves.csv
# qc-data: hvd_tie_schutz2022.csv
"""Figure I: Cross-agency HVD reference-scaling limits and max empirical Type I error."""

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


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    sc = load_num(os.path.join(data_dir, "hvd_scaling_curves.csv"))
    ti = load_num(os.path.join(data_dir, "hvd_tie_schutz2022.csv"))

    fig = st.new_figure(183, 86)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], left=0.075, right=0.810,
                          bottom=0.19, top=0.715, wspace=0.30)
    ax_lim = fig.add_subplot(gs[0, 0])
    ax_tie = fig.add_subplot(gs[0, 1])

    # Panel a: Upper & lower acceptance limits vs CVwR (%)
    st.clean_axes(ax_lim, x_grid=True, y_grid=True)
    ax_lim.axvline(30.0, color=st.GRAY, linestyle=":", linewidth=0.85, zorder=1)
    cv = sc["cv_wr_pct"]

    for col, ls, hi_k, lo_k, lbl in [
        (st.ORANGE, "-", "fda_implied_high", "fda_implied_low", "US FDA implied (k = 0.892)"),
        (st.PURPLE, "-.", "hc_high", "hc_low", "Health Canada (cap 66.7–150.0%)"),
        (st.COBALT, "--", "ema_high", "ema_low", "EMA / WHO (cap 69.84–143.19%)"),
        (st.GRAY, ":", "abe_high", "abe_low", "Standard ABE (80–125%)"),
    ]:
        ax_lim.plot(cv, sc[hi_k], color=col, linestyle=ls, linewidth=1.45, label=lbl, zorder=3)
        ax_lim.plot(cv, sc[lo_k], color=col, linestyle=ls, linewidth=1.45, zorder=3)

    ax_lim.text(31.2, 174, "HVD switch\nCVwR = 30%", fontsize=7.0, color=st.MUTED, va="top", ha="left")
    ax_lim.text(58.0, 134.0, "EMA 50% cap", fontsize=7.0, color=st.TXT_COBALT, ha="center", va="top")
    handles_lim, labels_lim = ax_lim.get_legend_handles_labels()
    fig.legend(handles_lim, labels_lim, loc="upper left", bbox_to_anchor=(0.068, 0.905),
               ncol=2, frameon=False, fontsize=7.0, handlelength=1.6, columnspacing=1.2)
    ax_lim.set_xlim(14, 71.5)
    ax_lim.set_ylim(45, 184)
    ax_lim.set_yticks([50, 75, 100, 125, 150, 175])
    ax_lim.set_xlabel("Reference within-subject CV, CVwR (%)")
    ax_lim.set_ylabel("BE limits (% of reference)")
    ax_lim.set_title("Widening limits across CVwR", loc="left", pad=5)
    st.panel_badge(ax_lim, "a", dx=-0.16, dy=1.09)

    # Panel b: Schütz 2022 Supplement Table 4 (2x2x4, 1M sims, n = 24-144)
    st.clean_axes(ax_tie, x_grid=True, y_grid=True)
    n = ti["n_subjects"]
    tie_series = [
        ("abel_gcc_pct", st.SAND, ":", "D", "GCC ABEL (26.9%)", 27.1),
        ("rsabe_fda_implied_pct", st.ORANGE, "-", "o", "FDA implied (25.5%)", 24.4),
        ("abel_hc_pct", st.PURPLE, "-.", "^", "HC ABEL (8.6%)", 11.4),
        ("abel_ema_pct", st.COBALT, "--", "s", "EMA ABEL (8.4%)", 8.1),
        ("rsabe_fda_desired_pct", st.SKY, "-", "v", "FDA risk* (5.1%)", 4.8),
        ("abe_pct", st.GRAY, ":", None, "ABE nom. (5.0%)", 1.7),
    ]
    for key, col, ls, mk, txt, y_end in tie_series:
        ax_tie.plot(n, ti[key], color=col, linestyle=ls, marker=mk, markersize=3.2,
                    markevery=2, linewidth=1.40,
                    markerfacecolor=col, markeredgecolor="#FFFFFF", markeredgewidth=0.35,
                    zorder=3)
        tcol = {
            st.SAND: st.TXT_SAND, st.ORANGE: st.TXT_ORANGE, st.PURPLE: st.TXT_PURPLE,
            st.COBALT: st.TXT_COBALT, st.SKY: st.TXT_SKY, st.GRAY: st.TXT_GRAY,
        }[col]
        ax_tie.text(147.0, y_end, txt, fontsize=7.0, fontweight="bold",
                    color=tcol, va="center", ha="left", clip_on=False)

    ax_tie.set_xlim(20, 148)
    ax_tie.set_ylim(0, 30.5)
    ax_tie.set_xticks([24, 48, 72, 96, 120, 144])
    ax_tie.set_yticks([0, 5, 10, 15, 20, 25, 30])
    ax_tie.set_xlabel("Total sample size, N (2×2×4 full replicate)")
    ax_tie.set_ylabel("Max empirical Type I error (%)")
    ax_tie.set_title("Type I error inflation at CVwR = 30%", loc="left", pad=5)
    st.panel_badge(ax_tie, "b", dx=-0.16, dy=1.06)

    fig.suptitle(
        "Cross-agency HVD reference-scaling limits diverge above 30% CVwR and inflate Type I error",
        x=0.075, y=0.955, ha="left", fontsize=9.0, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Sources: Davit et al. 2012/2013; Schütz et al., JPPS 2022;25:285–296 Suppl. Table 4 (1M sims). *FDA risk at CVwR = 25.4%.",
        x=0.075, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "fig_I_hvd_scaling_tie"))


if __name__ == "__main__":
    main()
