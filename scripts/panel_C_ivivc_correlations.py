#!/usr/bin/env python3
# qc-data: synthetic_level_c_params.csv
# qc-data: synthetic_level_c_lines.csv
"""Panel C: Four mechanistic Level C IVIVC linear regressions (non-negative clamping)."""

import csv
import os
import sys
import numpy as np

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
    params = load_rows(os.path.join(data_dir, "synthetic_level_c_params.csv"))
    lines = load_rows(os.path.join(data_dir, "synthetic_level_c_lines.csv"))

    fig = st.new_figure(180, 128)
    gs = fig.add_gridspec(2, 2, left=0.095, right=0.960, bottom=0.140, top=0.845,
                          wspace=0.29, hspace=0.52)

    specs = [
        ("a", "de_pct", "auc_norm_h", "Dissolution efficiency, DE (%)", "Normalized AUC (h)",
         "DE vs total normalized AUC", (71.2, 79.0), (0, 880),
         {"Formulation A": (0, -16), "Formulation B": (-28, -16), "Formulation C": (22, 6)},
         (0.95, 0.92), "right"),
        ("b", "mdt_h", "mrt_h", "Mean dissolution time, MDT (h)", "Mean residence, MRT (h)",
         "MDT vs MRT (positive slope +)", (156, 210), (190, 445),
         {"Formulation A": (24, -6), "Formulation B": (-28, 14), "Formulation C": (-25, 0)},
         (0.05, 0.90), "left"),
        ("c", "rel_24h", "tmax_h", "24 h burst release (%)", "Time to peak, Tmax (h)",
         "24 h burst release vs Tmax", (7.0, 28.0), (-6, 98),
         {"Formulation A": (-16, 15), "Formulation B": (-18, -14), "Formulation C": (24, -4)},
         (0.95, 0.90), "right"),
        ("d", "rel_7d", "auc_7_35d_h", "Day-7 cumulative release (%)", "Plateau pAUC(7–35 d) (h)",
         "Day-7 release vs plateau pAUC", (20.5, 56.5), (0, 680),
         {"Formulation A": (-14, 15), "Formulation B": (-28, -16), "Formulation C": (24, 4)},
         (0.95, 0.90), "right"),
    ]

    f_style = {
        "Formulation A": ("A", st.ORANGE, st.TXT_ORANGE, "o"),
        "Formulation B": ("B", st.COBALT, st.COBALT, "s"),
        "Formulation C": ("C", st.PURPLE, st.TXT_PURPLE, "^"),
    }

    for idx, (letter, xk, yk, xl, yl, title, xlim, ylim, offsets, stat_xy, stat_ha) in enumerate(specs):
        ax = fig.add_subplot(gs[idx // 2, idx % 2])
        st.clean_axes(ax, x_grid=True, y_grid=True)

        sub = [r for r in lines if r["x_key"] == xk and r["y_key"] == yk]
        xg = np.array([float(r["x_val"]) for r in sub])
        yg = np.array([float(r["y_fit"]) for r in sub])
        ylo = np.array([float(r["y_lo_1se"]) for r in sub])
        yhi = np.array([float(r["y_hi_1se"]) for r in sub])
        r2 = float(sub[0]["r2"])
        sl = float(sub[0]["slope"])
        pv = float(sub[0]["p_value"])

        ax.fill_between(xg, ylo, yhi, color=st.GRAY, alpha=0.10, linewidth=0, zorder=1)
        ax.plot(xg, yg, color=st.SPINE, linestyle="--", linewidth=1.20, zorder=2)

        for r in params:
            fn = r["formulation"]
            tag, col, tcol, mk = f_style[fn]
            xv, yv = float(r[xk]), float(r[yk])
            ax.scatter([xv], [yv], color=col, marker=mk, s=58,
                       edgecolors="#FFFFFF", linewidths=0.6, zorder=4)
            ox, oy = offsets[fn]
            ax.annotate(
                f"Form. {tag}",
                xy=(xv, yv), xytext=(ox, oy), textcoords="offset points",
                fontsize=7.2, fontweight="bold", color=tcol,
                ha="center", va="center", zorder=5,
            )

        sign = "+" if sl > 0 else "−"
        va_stat = "top" if stat_xy[1] > 0.5 else "bottom"
        ax.text(
            stat_xy[0], stat_xy[1],
            f"R² = {r2:.2f}\nslope = {sign}{abs(sl):.2f}\np = {pv:.3f}",
            transform=ax.transAxes, fontsize=7.2, color=st.INK,
            ha=stat_ha, va=va_stat,
            bbox=dict(boxstyle="round,pad=0.30", facecolor="#F8FAFC", edgecolor=st.LIGHT_GRAY, linewidth=0.6),
            zorder=5,
        )

        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        ax.set_title(title, loc="left", pad=5)
        st.panel_badge(ax, letter, dx=-0.16, dy=1.08)

    fig.suptitle(
        "Dissolution kinetics predict total exposure, residence time, Tmax, and plateau pAUC",
        x=0.095, y=0.955, ha="left", fontsize=9.2, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Synthetic data (3 PLGA formulations; df = 1). Dashed line: OLS fit; band: ±1 SE clamped ≥ 0.",
        x=0.095, y=0.018,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_C_ivivc_correlations"))


if __name__ == "__main__":
    main()
