#!/usr/bin/env python3
# qc-data: pauc_straughn2026.csv
# qc-data: pauc_davanco2024.csv
"""Figure H: Empirical pAUC case studies (Straughn 2026 forest plot; Davanço 2024 TDS CV/power)."""

import csv
import os
import sys
import numpy as np
from matplotlib.lines import Line2D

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
    sr = load_rows(os.path.join(data_dir, "pauc_straughn2026.csv"))
    dr = load_rows(os.path.join(data_dir, "pauc_davanco2024.csv"))

    fig = st.new_figure(183, 90)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0], left=0.105, right=0.965,
                          bottom=0.18, top=0.735, wspace=0.34)
    ax_f = fig.add_subplot(gs[0, 0])
    ax_d = fig.add_subplot(gs[0, 1])

    # Panel a: Straughn 2026 forest plot (CTx-1301 trimodal vs d-MPH XR bimodal, N = 45)
    st.clean_axes(ax_f, x_grid=True, y_grid=False)
    ax_f.axvspan(0.80, 1.25, color=st.BAND_COOL, alpha=0.85, zorder=0)
    ax_f.axvline(0.80, color=st.COBALT, linestyle="--", linewidth=0.80, zorder=1)
    ax_f.axvline(1.00, color=st.GRAY, linestyle=":", linewidth=0.70, zorder=1)
    ax_f.axvline(1.25, color=st.COBALT, linestyle="--", linewidth=0.80, zorder=1)

    metrics = ["Cmax", "AUClast", "AUC0–∞", "AUC0–3 h", "AUC3–6 h", "AUC6–9 h", "AUC9–12 h", "AUC12–16 h"]
    ym = np.arange(len(metrics))[::-1]
    # Horizontal separator between conventional metrics and partial AUCs
    ax_f.axhline(4.5, color=st.LIGHT_GRAY, linestyle="-", linewidth=0.85, zorder=1)

    high = {r["metric"]: r for r in sr if r["dose_arm"].startswith("High")}
    low = {r["metric"]: r for r in sr if r["dose_arm"].startswith("Low")}

    for yi, m in zip(ym, metrics):
        for arm_dict, dy, col, mk in [
            (high, +0.17, st.COBALT, "o"),
            (low, -0.17, st.ORANGE, "s"),
        ]:
            rec = arm_dict[m]
            g = float(rec["gmr"])
            lo = float(rec["ci_low"])
            hi = float(rec["ci_high"])
            fail = rec["be_status"] == "Fail"
            ax_f.plot([lo, hi], [yi + dy, yi + dy], color=col, linewidth=1.45, zorder=3)
            ax_f.scatter([g], [yi + dy], color=col if not fail else "#FFFFFF",
                         edgecolors=col, linewidths=1.2, marker=mk, s=30, zorder=4)

    ax_f.text(1.025, 7.85, "BE 0.80–1.25", fontsize=7.0, color=st.TXT_COBALT,
              ha="center", va="bottom", fontweight="bold",
              bbox=dict(boxstyle="square,pad=0.15", facecolor=st.BAND_COOL, edgecolor="none"))
    ax_f.text(2.14, 6.0, "Conventional\n(all pass)", fontsize=7.0, color=st.MUTED,
              ha="right", va="center")
    ax_f.text(2.14, 1.0, "Late pAUCs fail\n90% CI", fontsize=7.0, color=st.TXT_ORANGE,
              ha="right", va="center", fontweight="bold")

    ax_f.set_yticks(ym)
    ax_f.set_yticklabels(metrics, fontsize=7.2)
    ax_f.set_xlim(0.65, 2.22)
    ax_f.set_ylim(-0.6, 8.65)
    ax_f.set_xlabel("Geometric mean ratio and 90% CI (test / reference)")
    ax_f.set_title("Trimodal vs bimodal d-MPH (Straughn 2026)", loc="left", pad=5)
    st.panel_badge(ax_f, "a", dx=-0.22, dy=1.06)

    leg_h = [
        Line2D([0], [0], color=st.COBALT, marker="o", markersize=4.5, lw=1.4, label="High dose (50 vs 40 mg)"),
        Line2D([0], [0], color=st.ORANGE, marker="s", markersize=4.5, lw=1.4, label="Low dose (6.25 vs 5 mg)"),
        Line2D([0], [0], color=st.INK, marker="o", mfc="#FFFFFF", mew=1.2, markersize=4.5, lw=0, label="Open = fails 0.80–1.25"),
    ]
    fig.legend(handles=leg_h, loc="upper left", bbox_to_anchor=(0.08, 0.910),
               ncol=3, frameon=False, fontsize=7.0)

    # Panel b: Davanço 2024 buprenorphine 7-day TDS within-subject CV (%) + Stage-1 power labels
    st.clean_axes(ax_d, x_grid=True, y_grid=False)
    yd = np.arange(len(dr))[::-1]
    cvs = np.array([float(r["cvws_pct"]) for r in dr])
    pwrs = [float(r["power_pct"]) for r in dr]
    cols = [st.ORANGE if r["metric"] == "AUC0–84 h" else st.COBALT for r in dr]

    ax_d.barh(yd, cvs, height=0.56, color=cols, edgecolor="#FFFFFF", linewidth=0.5, zorder=3)
    for yi, cv, pw, r in zip(yd, cvs, pwrs, dr):
        tcol = st.TXT_ORANGE if r["metric"] == "AUC0–84 h" else st.TXT_COBALT
        p_str = "100.0%" if pw >= 99.999 else f"{pw:.2f}%"
        ax_d.text(cv + 0.5, yi, f"{cv:.2f}% (pwr {p_str})", va="center", ha="left",
                  fontsize=7.0, fontweight="bold", color=tcol)

    ax_d.set_yticks(yd)
    ax_d.set_yticklabels([r["metric"] for r in dr], fontsize=7.2)
    ax_d.set_xlim(0, 35.5)
    ax_d.set_ylim(-0.6, 4.7)
    ax_d.set_xlabel("Within-subject CV, CVws (%)")
    ax_d.set_title("Buprenorphine 7-day TDS (Davanço 2024)", loc="left", pad=5)
    st.panel_badge(ax_d, "b", dx=-0.24, dy=1.06)

    fig.suptitle(
        "Partial AUCs detect multiphasic BE failures and govern study power in sustained delivery",
        x=0.055, y=0.955, ha="left", fontsize=9.1, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Sources: Straughn et al., CNS Drugs 2026;40:1409–1419 (N = 45; 4×4 Williams); Davanço et al., Pharmaceutics 2024;16:1249 (52 completers; τ/2 = 84 h).",
        x=0.055, y=0.024,
    )
    st.save_outputs(fig, os.path.join(out_dir, "fig_H_pauc_case_studies"))


if __name__ == "__main__":
    main()
