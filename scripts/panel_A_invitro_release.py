#!/usr/bin/env python3
# qc-data: synthetic_invitro_release.csv
"""Panel A: Synthetic 30-day in vitro dissolution profiles of PLGA depot formulations."""

import csv
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _ivivc_style as st


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    d = load_csv(os.path.join(data_dir, "synthetic_invitro_release.csv"))

    fig = st.new_figure(180, 78)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0], left=0.075, right=0.885,
                          bottom=0.20, top=0.80, wspace=0.28)
    ax_full = fig.add_subplot(gs[0, 0])
    ax_burst = fig.add_subplot(gs[0, 1])

    series = [
        ("Solution control", d["rel_Sol_pct"], d["lo_Sol_pct"], d["hi_Sol_pct"], st.GRAY, st.TXT_GRAY, ":", "D"),
        ("Formulation A (low MW)", d["rel_A_pct"], d["lo_A_pct"], d["hi_A_pct"], st.ORANGE, st.TXT_ORANGE, "-", "o"),
        ("Formulation B (med MW)", d["rel_B_pct"], d["lo_B_pct"], d["hi_B_pct"], st.COBALT, st.TXT_COBALT, "--", "s"),
        ("Formulation C (high MW)", d["rel_C_pct"], d["lo_C_pct"], d["hi_C_pct"], st.PURPLE, st.TXT_PURPLE, "-.", "^"),
    ]

    # Panel a: full 30-day profile
    st.clean_axes(ax_full, y_grid=True)
    ax_full.axvspan(0, 1.0, color=st.BAND_NEUTRAL, alpha=0.90, zorder=0)
    for label, y, lo, hi, col, tcol, ls, mk in series:
        ax_full.fill_between(d["time_d"], lo, hi, color=col, alpha=0.07, linewidth=0, zorder=1)
        ax_full.plot(d["time_d"], y, color=col, linestyle=ls, marker=mk,
                     markersize=3.2, markevery=3, linewidth=1.45,
                     markerfacecolor=col, markeredgecolor="#FFFFFF", markeredgewidth=0.45,
                     label=label, zorder=3)
    ax_full.text(0.5, 110.5, "24 h burst", fontsize=7.2, color=st.MUTED, ha="left", va="top")
    ax_full.set_xlim(-1.0, 31.2)
    ax_full.set_ylim(-4.5, 114)
    ax_full.set_xticks([0, 5, 10, 15, 20, 25, 30])
    ax_full.set_yticks([0, 20, 40, 60, 80, 100])
    ax_full.set_xlabel("Time (days)")
    ax_full.set_ylabel("Cumulative drug released (%)")
    ax_full.set_title("Full 30-day controlled release", loc="left", pad=5)
    st.panel_badge(ax_full, "a", dx=-0.12, dy=1.05)

    # Panel b: 0-24 h zoomed burst phase
    mask = d["time_h"] <= 24.0
    t_b = d["time_h"][mask]
    st.clean_axes(ax_burst, y_grid=True)
    short_labels = {
        "Solution control": ("Solution (99.8%)", 99.8),
        "Formulation A (low MW)": ("Form. A (24.5%)", 28.0),
        "Formulation B (med MW)": ("Form. B (14.1%)", 16.0),
        "Formulation C (high MW)": ("Form. C (10.4%)", 4.0),
    }
    for label, y, lo, hi, col, tcol, ls, mk in series:
        yb = y[mask]
        ax_burst.fill_between(t_b, lo[mask], hi[mask], color=col, alpha=0.07, linewidth=0, zorder=1)
        ax_burst.plot(t_b, yb, color=col, linestyle=ls, marker=mk,
                      markersize=3.3, linewidth=1.45,
                      markerfacecolor=col, markeredgecolor="#FFFFFF", markeredgewidth=0.45,
                      zorder=3)
        s_txt, y_pos = short_labels[label]
        ax_burst.text(24.9, y_pos, s_txt, color=tcol, fontsize=7.0, fontweight="bold",
                      va="center", ha="left", clip_on=False)

    ax_burst.set_xlim(-0.8, 24.8)
    ax_burst.set_ylim(-4.5, 114)
    ax_burst.set_xticks([0, 4, 8, 12, 16, 20, 24])
    ax_burst.set_yticks([0, 20, 40, 60, 80, 100])
    ax_burst.set_xlabel("Time (hours)")
    ax_burst.set_ylabel("Drug released (%)")
    ax_burst.set_title("Initial 24 h burst window", loc="left", pad=5)
    st.panel_badge(ax_burst, "b", dx=-0.15, dy=1.05)

    # Compact shared top title + 30-day direct end-labels inside legend bar
    fig.suptitle(
        "Higher PLGA molecular weight slows 30-day release and attenuates 24 h burst",
        x=0.075, y=0.955, ha="left", fontsize=9.2, fontweight="bold", color=st.INK,
    )
    ax_full.text(30.3, 104.8, "Sol: 100%", fontsize=7.0, color=st.TXT_GRAY, ha="right", va="bottom")
    ax_full.text(30.3, 81.5, "A: 77.4%", fontsize=7.0, fontweight="bold", color=st.TXT_ORANGE, ha="right", va="bottom")
    ax_full.text(30.3, 59.0, "B: 53.8%", fontsize=7.0, fontweight="bold", color=st.TXT_COBALT, ha="right", va="bottom")
    ax_full.text(30.3, 33.5, "C: 43.2%", fontsize=7.0, fontweight="bold", color=st.TXT_PURPLE, ha="right", va="top")

    st.add_source_footer(
        fig,
        "Synthetic data: Weibull burst model (mean ± SD ribbon; 20 sampling times). Day-30 values shown in panel a; 24 h burst values beside panel b.",
        x=0.075, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_A_invitro_release"))


if __name__ == "__main__":
    main()
