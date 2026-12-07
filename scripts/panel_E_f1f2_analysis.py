#!/usr/bin/env python3
# qc-data: synthetic_f1f2_similarity.csv
"""Panel E: FDA and EMA f1 difference and f2 similarity factors (CVD-safe)."""

import csv
import os
import sys
import numpy as np
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _ivivc_style as st


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    with open(os.path.join(data_dir, "synthetic_f1f2_similarity.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    pairs = [r["pair"] for r in rows]
    f1 = np.array([float(r["f1"]) for r in rows])
    f2 = np.array([float(r["f2"]) for r in rows])
    f1_v = [r["f1_verdict"] for r in rows]
    f2_v = [r["f2_verdict"] for r in rows]
    y = np.arange(len(pairs))[::-1]

    fig = st.new_figure(180, 78)
    gs = fig.add_gridspec(1, 2, left=0.115, right=0.965, bottom=0.20, top=0.735, wspace=0.28)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    # Panel a: f1 difference factor (similar <= 15)
    st.clean_axes(ax1, x_grid=True, y_grid=False)
    ax1.axvspan(0, 15, color=st.BAND_COOL, alpha=0.80, zorder=0)
    ax1.axvline(15, color=st.COBALT, linestyle="--", linewidth=0.95, zorder=2)
    c1 = [st.COBALT if v == "Similar" else st.ORANGE for v in f1_v]
    ax1.barh(y, f1, height=0.56, color=c1, edgecolor="#FFFFFF", linewidth=0.5, zorder=3)
    for yi, val, v in zip(y, f1, f1_v):
        tcol = st.TXT_COBALT if v == "Similar" else st.TXT_ORANGE
        ax1.text(val + 6, yi, f"{val:.1f}", va="center", ha="left",
                 fontsize=7.0, fontweight="bold", color=tcol)
    ax1.text(19, 5.42, "f1 ≤ 15 (similar)", fontsize=7.0, color=st.TXT_COBALT, va="bottom", ha="left")
    ax1.set_yticks(y)
    ax1.set_yticklabels(pairs, fontsize=7.4)
    ax1.set_xlim(0, 365)
    ax1.set_ylim(-0.6, 5.85)
    ax1.set_xlabel("Difference factor, f1 (%)")
    ax1.set_title("f1 difference factor (all pairs > 15)", loc="left", pad=5)
    st.panel_badge(ax1, "a", dx=-0.22, dy=1.06)

    # Panel b: f2 similarity factor (similar >= 50)
    st.clean_axes(ax2, x_grid=True, y_grid=False)
    ax2.axvspan(50, 100, color=st.BAND_COOL, alpha=0.80, zorder=0)
    ax2.axvline(50, color=st.COBALT, linestyle="--", linewidth=0.95, zorder=2)
    c2 = [st.COBALT if v == "Similar" else st.ORANGE for v in f2_v]
    ax2.barh(y, f2, height=0.56, color=c2, edgecolor="#FFFFFF", linewidth=0.5, zorder=3)
    for yi, val, v in zip(y, f2, f2_v):
        tcol = st.TXT_COBALT if v == "Similar" else st.TXT_ORANGE
        tag = " (similar)" if v == "Similar" else ""
        ax2.text(val + 1.8, yi, f"{val:.1f}{tag}", va="center", ha="left",
                 fontsize=7.0, fontweight="bold", color=tcol)
    ax2.text(51.5, 0.05, "f2 ≥ 50\n(similar zone)", fontsize=7.0, color=st.TXT_COBALT, va="center", ha="left")
    ax2.set_yticks(y)
    ax2.set_yticklabels(pairs, fontsize=7.4)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.6, 5.85)
    ax2.set_xlabel("Similarity factor, f2")
    ax2.set_title("f2 similarity factor (B vs C passes ≥ 50)", loc="left", pad=5)
    st.panel_badge(ax2, "b", dx=-0.20, dy=1.06)

    # Shared CVD-safe legend
    handles = [
        Patch(facecolor=st.COBALT, label="Meets similarity threshold"),
        Patch(facecolor=st.ORANGE, label="Dissimilar (discriminated)"),
    ]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.965, 0.915),
               ncol=2, frameon=False, fontsize=7.2)

    fig.suptitle(
        "FDA and EMA f1/f2 factors isolate B vs C borderline similarity and method discrimination",
        x=0.115, y=0.955, ha="left", fontsize=9.0, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Synthetic data (20 paired dissolution time points). Regulatory criteria: f1 = 0–15 and f2 = 50–100 indicate curve similarity (FDA 1997; EMA 2014).",
        x=0.115, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_E_f1f2_analysis"))


if __name__ == "__main__":
    main()
