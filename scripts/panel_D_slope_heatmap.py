#!/usr/bin/env python3
# qc-data: synthetic_ivivc_matrix.csv
"""Panel D: Full 8x5 Level C R² correlation heatmap with explicit slope direction glyphs."""

import csv
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import _ivivc_style as st


def main(data_dir=None, out_dir=None):
    data_dir = data_dir or HERE
    out_dir = out_dir or HERE
    with open(os.path.join(data_dir, "synthetic_ivivc_matrix.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    iv_order = ["%Rel 1 h", "%Rel 6 h", "%Rel 24 h", "%Rel 72 h",
                "%Rel 7 d", "%Rel 14 d", "MDT (h)", "DE (%)"]
    pk_order = ["AUC_norm (h)", "pAUC 0–7 d (h)", "pAUC 7–35 d (h)", "MRT (h)", "Tmax (h)"]
    pk_disp = ["Total\nAUC_norm", "Burst\npAUC(0–7 d)", "Plateau\npAUC(7–35 d)", "MRT\n(h)", "Tmax\n(h)"]

    r2 = np.zeros((len(iv_order), len(pk_order)))
    dirs = [[""] * len(pk_order) for _ in iv_order]
    lookup = {(r["iv_label"], r["pk_label"]): r for r in rows}
    for i, iv in enumerate(iv_order):
        for j, pk in enumerate(pk_order):
            rec = lookup[(iv, pk)]
            r2[i, j] = float(rec["r2"])
            dirs[i][j] = "(+)" if rec["direction"] == "positive" else "(−)"

    fig = st.new_figure(180, 92)
    ax = fig.add_axes([0.16, 0.19, 0.67, 0.63])
    cax = fig.add_axes([0.855, 0.19, 0.025, 0.63])

    vmin, vmax = 0.65, 1.00
    im = ax.imshow(r2, cmap="cividis", aspect="auto", vmin=vmin, vmax=vmax)
    ax.grid(False)

    # Subtle white grid dividers between cells
    for x in np.arange(-0.5, len(pk_order), 1.0):
        ax.axvline(x, color="#FFFFFF", linewidth=1.1)
    for y in np.arange(-0.5, len(iv_order), 1.0):
        ax.axhline(y, color="#FFFFFF", linewidth=1.1)

    for i in range(len(iv_order)):
        for j in range(len(pk_order)):
            val = r2[i, j]
            arrow = dirs[i][j]
            # Perceptual contrast switch on cividis
            txt_col = "#FFFFFF" if val < 0.85 else "#14181F"
            ax.text(j, i, f"{val:.2f} {arrow}", ha="center", va="center",
                    fontsize=7.3, fontweight="bold", color=txt_col)

    ax.set_xticks(np.arange(len(pk_order)))
    ax.set_xticklabels(pk_disp, fontsize=7.5)
    ax.set_yticks(np.arange(len(iv_order)))
    ax.set_yticklabels(iv_order, fontsize=7.5)
    ax.tick_params(length=0, pad=5)
    for sp in ax.spines.values():
        sp.set_visible(False)

    ax.set_xlabel("In vivo PK parameter (normalized synthetic curves)", labelpad=6)
    ax.set_ylabel("In vitro dissolution parameter", labelpad=6)

    cb = fig.colorbar(im, cax=cax)
    cb.set_label("Coefficient of determination (R²)", fontsize=7.6, labelpad=6)
    cb.set_ticks([0.65, 0.72, 0.79, 0.86, 0.93, 1.00])
    cb.ax.tick_params(labelsize=7.0, width=0.6, length=2.5)
    cb.outline.set_linewidth(0.6)
    cb.outline.set_edgecolor(st.SPINE)

    fig.suptitle(
        "Extended 8×5 Level C matrix reveals positive MDT slopes and strong pAUC alignment",
        x=0.16, y=0.94, ha="left", fontsize=9.1, fontweight="bold", color=st.INK,
    )
    fig.text(
        0.16, 0.875,
        "Perceptual cividis scale rescaled to observed range (0.65–1.00). Sign indicates OLS slope direction: (+) positive, (−) negative.",
        fontsize=7.2, color=st.MUTED, ha="left",
    )
    st.add_source_footer(
        fig,
        "Synthetic data (3 PLGA formulations, 40 parameter pairs). Adding burst and plateau pAUC extends the original 8×3 screening matrix.",
        x=0.16, y=0.025,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_D_slope_heatmap"))


if __name__ == "__main__":
    main()
