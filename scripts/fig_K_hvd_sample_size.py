#!/usr/bin/env python3
# qc-data: hvd_samplesize_tothfalusi2012.csv
# qc-data: gsd_wen2024.csv
"""Figure K: HVD replicate sample sizes (Tothfalusi 2012) & two-stage Pocock GSD savings (Wen 2024)."""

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
    td = load_num(os.path.join(data_dir, "hvd_samplesize_tothfalusi2012.csv"))
    wr = load_rows(os.path.join(data_dir, "gsd_wen2024.csv"))

    fig = st.new_figure(183, 86)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.15], left=0.075, right=0.965,
                          bottom=0.20, top=0.71, wspace=0.33)
    ax_s = fig.add_subplot(gs[0, 0])
    ax_g = fig.add_subplot(gs[0, 1])

    # Panel a: Tothfalusi 2012 Tables A1-A4 (80% power, GMR = 1.10)
    st.clean_axes(ax_s, x_grid=True, y_grid=True)
    cv = td["cv_pct"]
    ax_s.axhline(24, color=st.GRAY, linestyle=":", linewidth=0.9, zorder=1)
    ax_s.axvline(50, color=st.LIGHT_GRAY, linestyle="--", linewidth=0.8, zorder=1)

    for key, col, ls, mk, lbl in [
        ("ema_2x3x3_p80", st.COBALT, "-", "s", "EMA 2×3×3 (3-period)"),
        ("ema_2x2x4_p80", st.SKY, "--", "s", "EMA 2×2×4 (4-period)"),
        ("fda_2x3x3_p80", st.ORANGE, "-", "o", "FDA 2×3×3 (3-period)"),
        ("fda_2x2x4_p80", st.PURPLE, "--", "o", "FDA 2×2×4 (4-period)"),
    ]:
        ax_s.plot(cv, td[key], color=col, linestyle=ls, marker=mk, markersize=3.8,
                  linewidth=1.45, markerfacecolor=col, markeredgecolor="#FFFFFF",
                  markeredgewidth=0.4, label=lbl, zorder=3)

    ax_s.text(31.0, 17.5, "FDA N ≥ 24 floor", fontsize=7.0, color=st.TXT_GRAY, va="center", ha="left")
    ax_s.text(51.5, 69.5, "EMA 50% cap", fontsize=7.0, color=st.MUTED, va="top", ha="left")
    hs, ls_lbl = ax_s.get_legend_handles_labels()
    fig.legend(hs, ls_lbl, loc="upper left", bbox_to_anchor=(0.068, 0.908),
               ncol=2, frameon=False, fontsize=7.0, handlelength=1.4, columnspacing=0.9)
    ax_s.set_xlim(28, 82)
    ax_s.set_ylim(12, 76)
    ax_s.set_xticks([30, 40, 50, 60, 70, 80])
    ax_s.set_xlabel("Within-subject CV, CVw (%)")
    ax_s.set_ylabel("Sample size, N (80% power)")
    ax_s.set_title("Replicate HVD sizing at GMR = 1.10", loc="left", pad=5)
    st.panel_badge(ax_s, "a", dx=-0.16, dy=1.09)

    # Panel b: Wen 2024 two-stage Pocock GSD (2x3x3, 90% power): Direct ASN vs Direct Nmax vs IF 1.114 Nmax
    st.clean_axes(ax_g, y_grid=True)
    xg = np.arange(len(wr))
    bw = 0.25
    d_asn = np.array([float(r["direct_asn"]) for r in wr])
    d_nmax = np.array([float(r["direct_nmax"]) for r in wr])
    if_nmax = np.array([float(r["if_nmax"]) for r in wr])

    ax_g.bar(xg - bw, d_asn, width=bw, color=st.COBALT, edgecolor="#FFFFFF", lw=0.4,
             label="Direct GSD: ASN", zorder=3)
    ax_g.bar(xg, d_nmax, width=bw, color=st.SKY, edgecolor="#FFFFFF", lw=0.4,
             label="Direct GSD: Nmax", zorder=3)
    ax_g.bar(xg + bw, if_nmax, width=bw, color=st.ORANGE, edgecolor="#FFFFFF", lw=0.4,
             label="Inflation 1.114: Nmax", zorder=3)

    for i in range(len(wr)):
        ax_g.text(xg[i] - bw, d_asn[i] + 3.0, f"{d_asn[i]:.0f}", ha="center", va="bottom",
                  fontsize=7.0, color=st.TXT_COBALT, fontweight="bold")
        ax_g.text(xg[i] + bw, if_nmax[i] + 3.0, f"{if_nmax[i]:.0f}", ha="center", va="bottom",
                  fontsize=7.0, color=st.TXT_ORANGE)

    x_lbls = [
        "CV 30%\n1.00", "CV 30%\n1.10", "CV 50%\n1.00",
        "CV 50%\n1.10", "CV 50%\n0.85", "CV 80%\n1.10",
    ]
    ax_g.set_xticks(xg)
    ax_g.set_xticklabels(x_lbls, fontsize=7.0)
    ax_g.set_ylim(0, 192)
    ax_g.set_yticks([0, 40, 80, 120, 160])
    ax_g.set_xlabel("True CVw and GMR scenario")
    ax_g.set_ylabel("Subjects (Nmax or expected ASN)")
    ax_g.set_title("Two-stage Pocock GSD (FDA RSABE, 90%)", loc="left", pad=5)
    hg, lg = ax_g.get_legend_handles_labels()
    fig.legend(hg, lg, loc="upper right", bbox_to_anchor=(0.965, 0.908),
               ncol=2, frameon=False, fontsize=7.0, columnspacing=0.9)
    st.panel_badge(ax_g, "b", dx=-0.16, dy=1.06)

    fig.suptitle(
        "Full 2×2×4 replicates cut HVD sample size ~30% and direct Pocock GSD curbs Nmax inflation",
        x=0.075, y=0.958, ha="left", fontsize=9.0, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Sources: Tothfalusi & Endrenyi, JPPS 2012;15:73–84 (Tables A1–A4); Wen et al., J Probab Stat 2024:5636591 (2×3×3, α1 = 0.03101).",
        x=0.075, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "fig_K_hvd_sample_size"))


if __name__ == "__main__":
    main()
