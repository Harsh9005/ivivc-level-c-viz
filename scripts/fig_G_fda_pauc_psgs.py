#!/usr/bin/env python3
# qc-data: fda_pauc_category_counts.csv
# qc-data: fda_pauc_spans_logplot.csv
"""Figure G: All 18 US FDA Product-Specific Guidances incorporating partial AUC (Hopefl 2025)."""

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
    cats = load_rows(os.path.join(data_dir, "fda_pauc_category_counts.csv"))
    spans = load_rows(os.path.join(data_dir, "fda_pauc_spans_logplot.csv"))

    fig = st.new_figure(183, 122)
    gs = fig.add_gridspec(1, 2, width_ratios=[0.74, 1.46], left=0.145, right=0.968,
                          bottom=0.14, top=0.76, wspace=0.72)
    ax_cat = fig.add_subplot(gs[0, 0])
    ax_span = fig.add_subplot(gs[0, 1])

    # Panel a: Horizontal stacked bar by dosage form (exact counts, total = 18)
    st.clean_axes(ax_cat, x_grid=True, y_grid=False)
    yc = np.arange(len(cats))[::-1]
    piv = np.array([float(r["pivotal_only"]) for r in cats])
    both = np.array([float(r["pivotal_and_supportive"]) for r in cats])
    sup = np.array([float(r["supportive_only"]) for r in cats])
    tot = np.array([float(r["total"]) for r in cats])

    ax_cat.barh(yc, piv, height=0.58, color=st.COBALT, edgecolor="#FFFFFF", linewidth=0.5,
                label="Pivotal only (7)", zorder=3)
    ax_cat.barh(yc, both, left=piv, height=0.58, color=st.PURPLE, edgecolor="#FFFFFF", linewidth=0.5,
                label="Pivotal + supportive (3)", zorder=3)
    ax_cat.barh(yc, sup, left=piv + both, height=0.58, color=st.SAND, edgecolor="#FFFFFF", linewidth=0.5,
                label="Supportive only (8)", zorder=3)
    for yi, t in zip(yc, tot):
        pct = int(round(100.0 * t / 18.0))
        ax_cat.text(t + 0.25, yi, f"{int(t)} ({pct}%)", va="center", ha="left",
                    fontsize=7.0, fontweight="bold", color=st.INK)

    ax_cat.set_yticks(yc)
    ax_cat.set_yticklabels([r["category"] for r in cats], fontsize=7.2)
    ax_cat.set_xlim(0, 11.6)
    ax_cat.set_xticks([0, 2, 4, 6, 8, 10])
    ax_cat.set_xlabel("Number of FDA PSGs")
    ax_cat.set_title("Distribution by dosage form", loc="left", pad=6)
    st.panel_badge(ax_cat, "a", dx=-0.46, dy=1.06)

    # Panel b: Unique-span pAUC time windows on log-hours axis (covering all 18 FDA PSGs)
    display_rows = [
        (r["label"], float(r["start_h_plot"]), float(r["end_h"]), r["role"], r["open_ended"] == "yes")
        for r in spans
    ]
    role_col = {
        "Pivotal": st.COBALT,
        "Pivotal + Supportive": st.PURPLE,
        "Supportive": st.SAND,
    }
    st.clean_axes(ax_span, x_grid=True, y_grid=False)
    ys = np.arange(len(display_rows))[::-1]
    for yi, (lbl, left_x, e_h, role, open_t) in zip(ys, display_rows):
        col = role_col[role]
        ax_span.plot([left_x, e_h], [yi, yi], color=col, linewidth=4.6, solid_capstyle="butt", zorder=3)
        ax_span.scatter([left_x], [yi], color=col, s=16, zorder=4)
        mk = ">" if open_t else "o"
        ax_span.scatter([e_h], [yi], color=col, marker=mk, s=26 if open_t else 16, zorder=4)

    ax_span.set_xscale("log")
    ax_span.set_xlim(0.04, 8000)
    ticks = [0.05, 0.5, 4, 24, 168, 672, 4320]
    tlbls = ["0*", "30 m", "4 h", "1 d", "7 d", "28 d", "180 d"]
    ax_span.set_xticks(ticks)
    ax_span.set_xticklabels(tlbls, fontsize=7.0)
    short_names = {
        "Leuprolide mesylate 42 mg": "Leuprolide mesyl. 42 mg",
        "Afamelanotide implant 16 mg": "Afamelanotide 16 mg",
        "Testosterone pellet 75 mg": "Testosterone 75 mg",
        "Goserelin implant 10.8 mg": "Goserelin 10.8 mg",
        "Goserelin implant 3.6 mg": "Goserelin 3.6 mg",
        "Leuprolide SC 22.5/30 mg": "Leuprolide 22.5/30 mg",
        "Naloxone/oxycodone ER": "Nalox./oxycodone ER",
        "Exenatide SC ER (2 NDAs)": "Exenatide ER (2 NDAs)",
        "Budesonide DR cap 4 mg": "Budesonide DR 4 mg",
    }
    ax_span.set_yticks(ys)
    ax_span.set_yticklabels([short_names.get(r[0], r[0]) for r in display_rows], fontsize=7.0)
    ax_span.axvline(168.0, color=st.ORANGE, linestyle="--", linewidth=0.80, zorder=1)
    ax_span.text(195.0, 0.0, "Day 7\nGnRH cutoff", fontsize=7.0, color=st.TXT_ORANGE,
                 va="bottom", ha="left")
    ax_span.set_ylim(-0.7, len(display_rows) - 0.3)
    ax_span.set_xlabel("pAUC window (log scale; > = to tlast)")
    ax_span.set_title("Log-time pAUC windows (18 PSGs)", loc="left", pad=6)
    st.panel_badge(ax_span, "b", dx=-0.14, dy=1.06)

    handles = [
        Patch(facecolor=st.COBALT, label="Pivotal only (7)"),
        Patch(facecolor=st.PURPLE, label="Pivotal + supportive (3)"),
        Patch(facecolor=st.SAND, label="Supportive only (8)"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.145, 0.905),
               ncol=3, frameon=False, fontsize=7.2)

    fig.suptitle(
        "Long-acting injectables account for half of recent US FDA pAUC product-specific guidances",
        x=0.04, y=0.958, ha="left", fontsize=9.0, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Source: Hopefl et al., Clin Pharmacol Ther 2025;117:1185–1193 (18 FDA PSGs). *0* anchored at 3 min; combines loxapine + 4 nasal PSGs.",
        x=0.04, y=0.018,
    )
    st.save_outputs(fig, os.path.join(out_dir, "fig_G_fda_pauc_psgs"))


if __name__ == "__main__":
    main()
