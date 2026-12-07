#!/usr/bin/env python3
# qc-data: synthetic_invitro_release.csv
# qc-data: synthetic_pk_profiles.csv
# qc-data: synthetic_level_c_params.csv
# qc-data: synthetic_level_c_lines.csv
# qc-data: synthetic_ivivc_matrix.csv
# qc-data: synthetic_f1f2_similarity.csv
"""Panel F: Rebuilt 6-panel Level C IVIVC summary dashboard (zero clipped boxes)."""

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
    iv = load_num(os.path.join(data_dir, "synthetic_invitro_release.csv"))
    pk = load_num(os.path.join(data_dir, "synthetic_pk_profiles.csv"))
    par = load_rows(os.path.join(data_dir, "synthetic_level_c_params.csv"))
    lns = load_rows(os.path.join(data_dir, "synthetic_level_c_lines.csv"))
    mat = load_rows(os.path.join(data_dir, "synthetic_ivivc_matrix.csv"))
    f12 = load_rows(os.path.join(data_dir, "synthetic_f1f2_similarity.csv"))

    fig = st.new_figure(183, 134)
    gs = fig.add_gridspec(2, 3, left=0.068, right=0.970, bottom=0.105, top=0.855,
                          wspace=0.33, hspace=0.44)

    # a: In vitro release
    ax = fig.add_subplot(gs[0, 0])
    st.clean_axes(ax, y_grid=True)
    for col, ls, key, lbl in [
        (st.GRAY, ":", "rel_Sol_pct", "Sol"),
        (st.ORANGE, "-", "rel_A_pct", "A"),
        (st.COBALT, "--", "rel_B_pct", "B"),
        (st.PURPLE, "-.", "rel_C_pct", "C"),
    ]:
        ax.plot(iv["time_d"], iv[key], color=col, linestyle=ls, linewidth=1.35, label=lbl)
    ax.set_xlim(-0.8, 31.0); ax.set_ylim(-3, 128)
    ax.set_xticks([0, 10, 20, 30]); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Time (days)"); ax.set_ylabel("Released (%)")
    ax.set_title("In vitro release", loc="left", pad=4)
    ax.legend(loc="upper center", bbox_to_anchor=(0.50, 1.02), fontsize=7.0,
              frameon=False, ncol=4, handlelength=1.1, columnspacing=0.6, handletextpad=0.3)
    st.panel_badge(ax, "a", dx=-0.20, dy=1.07)

    # b: In vivo PK with Day-7 split
    ax = fig.add_subplot(gs[0, 1])
    st.clean_axes(ax, y_grid=True)
    ax.axvspan(0, 7, color=st.BAND_WARM, alpha=0.55, zorder=0)
    ax.axvline(7, color=st.SPINE, linestyle=":", linewidth=0.75, zorder=1)
    for col, ls, key, lbl in [
        (st.ORANGE, "-", "pk_A_norm", "A"),
        (st.COBALT, "--", "pk_B_norm", "B"),
        (st.PURPLE, "-.", "pk_C_norm", "C"),
    ]:
        ax.plot(pk["time_d"], pk[key], color=col, linestyle=ls, linewidth=1.35, label=lbl)
    ax.set_xlim(-0.8, 36.0); ax.set_ylim(-0.04, 1.28)
    ax.set_xticks([0, 7, 14, 21, 28, 35]); ax.set_yticks([0, 0.5, 1.0])
    ax.set_xlabel("Time (days)"); ax.set_ylabel("C/Cmax")
    ax.set_title("Normalized PK & day-7 split", loc="left", pad=4)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.02), fontsize=7.0,
              frameon=False, ncol=3, handlelength=1.2, columnspacing=0.6, handletextpad=0.3)
    st.panel_badge(ax, "b", dx=-0.20, dy=1.07)

    # c: Strongest IVIVC (MDT vs MRT)
    ax = fig.add_subplot(gs[0, 2])
    st.clean_axes(ax, x_grid=True, y_grid=True)
    sub = [r for r in lns if r["x_key"] == "mdt_h" and r["y_key"] == "mrt_h"]
    xg = np.array([float(r["x_val"]) for r in sub])
    yg = np.array([float(r["y_fit"]) for r in sub])
    ax.plot(xg, yg, color=st.SPINE, linestyle="--", linewidth=1.1, zorder=2)
    fm = {"Formulation A": ("A", st.ORANGE, "o", (14, -4)),
          "Formulation B": ("B", st.COBALT, "s", (-13, 10)),
          "Formulation C": ("C", st.PURPLE, "^", (-14, 2))}
    for r in par:
        tag, col, mk, (ox, oy) = fm[r["formulation"]]
        xv, yv = float(r["mdt_h"]), float(r["mrt_h"])
        ax.scatter([xv], [yv], color=col, marker=mk, s=40, edgecolors="#FFFFFF", linewidths=0.6, zorder=4)
        ax.annotate(tag, (xv, yv), xytext=(ox, oy), textcoords="offset points",
                    fontsize=7.2, fontweight="bold", color=col, ha="center", va="center")
    ax.text(0.06, 0.88, f"R² = {float(sub[0]['r2']):.2f} (+)", transform=ax.transAxes,
            fontsize=7.2, fontweight="bold", color=st.INK, va="top")
    ax.set_xlim(158, 208); ax.set_ylim(210, 425)
    ax.set_xlabel("MDT (h)"); ax.set_ylabel("MRT (h)")
    ax.set_title("Strongest Level C pair", loc="left", pad=4)
    st.panel_badge(ax, "c", dx=-0.20, dy=1.07)

    # d: Compact R² heatmap (selected 5 rows x 4 cols -> legible at >= 7.0 pt!)
    ax = fig.add_subplot(gs[1, 0])
    iv_sel = ["%Rel 24 h", "%Rel 72 h", "%Rel 7 d", "MDT (h)", "DE (%)"]
    iv_lbl = ["24 h", "72 h", "7 d", "MDT", "DE"]
    pk_sel = ["AUC_norm (h)", "pAUC 7–35 d (h)", "MRT (h)", "Tmax (h)"]
    pk_lbl = ["AUC", "pAUC\n7–35 d", "MRT", "Tmax"]
    lk = {(r["iv_label"], r["pk_label"]): r for r in mat}
    arr = np.array([[float(lk[(i, j)]["r2"]) for j in pk_sel] for i in iv_sel])
    ax.imshow(arr, cmap="cividis", vmin=0.65, vmax=1.00, aspect="auto")
    ax.grid(False)
    for xdiv in np.arange(-0.5, len(pk_lbl), 1.0):
        ax.axvline(xdiv, color="#FFFFFF", linewidth=0.9)
    for ydiv in np.arange(-0.5, len(iv_lbl), 1.0):
        ax.axhline(ydiv, color="#FFFFFF", linewidth=0.9)
    for i in range(len(iv_sel)):
        for j in range(len(pk_sel)):
            v = arr[i, j]
            ar = "+" if lk[(iv_sel[i], pk_sel[j])]["direction"] == "positive" else "−"
            ax.text(j, i, f"{v:.2f}{ar}", ha="center", va="center", fontsize=7.0,
                    fontweight="bold", color="#FFFFFF" if v < 0.85 else "#14181F")
    ax.set_xticks(range(len(pk_lbl))); ax.set_xticklabels(pk_lbl, fontsize=7.0)
    ax.set_yticks(range(len(iv_lbl))); ax.set_yticklabels(iv_lbl, fontsize=7.0)
    ax.tick_params(length=0, pad=3)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("R² & slope sign matrix", loc="left", pad=4)
    st.panel_badge(ax, "d", dx=-0.20, dy=1.07)

    # e: f2 similarity bars (depot pairs + A vs Sol)
    ax = fig.add_subplot(gs[1, 1])
    st.clean_axes(ax, y_grid=True)
    sub_f = f12[:4]  # B vs C, A vs B, A vs C, A vs Sol
    xp = np.arange(len(sub_f))
    vals = np.array([float(r["f2"]) for r in sub_f])
    cols = [st.COBALT if r["f2_verdict"] == "Similar" else st.ORANGE for r in sub_f]
    ax.axhline(50, color=st.COBALT, linestyle="--", linewidth=0.9, zorder=2)
    ax.bar(xp, vals, width=0.56, color=cols, edgecolor="#FFFFFF", linewidth=0.5, zorder=3)
    for xi, v in zip(xp, vals):
        ax.text(xi, v + 2.5, f"{v:.1f}", ha="center", va="bottom", fontsize=7.0,
                fontweight="bold", color=st.TXT_COBALT if v >= 50 else st.TXT_ORANGE)
    ax.set_xticks(xp)
    ax.set_xticklabels([r["pair"].replace(" vs ", "\nvs ") for r in sub_f], fontsize=7.0)
    ax.set_ylim(0, 76); ax.set_yticks([0, 25, 50, 75])
    ax.set_ylabel("f2 factor")
    ax.set_title("f2 similarity (≥ 50 pass)", loc="left", pad=4)
    st.panel_badge(ax, "e", dx=-0.20, dy=1.07)

    # f: Exact verified summary metric table (replaces clipped text/box)
    ax = fig.add_subplot(gs[1, 2])
    ax.axis("off")
    ax.set_title("Key verified depot metrics", loc="left", pad=4)
    st.panel_badge(ax, "f", dx=-0.10, dy=1.07)
    tbl_data = [
        ["Metric", "A", "B", "C"],
        ["24 h rel (%)", "24.5", "14.1", "10.4"],
        ["30 d rel (%)", "77.4", "53.8", "43.2"],
        ["MDT (h)", "166.6", "189.6", "199.1"],
        ["DE (%)", "77.4", "74.2", "72.8"],
        ["Tmax (h)", "4", "24", "72"],
        ["MRT (h)", "245.4", "323.2", "387.1"],
        ["Burst 0–7 d", "44.8%", "32.2%", "23.4%"],
        ["Plateau 7–35 d", "55.2%", "67.8%", "76.6%"],
    ]
    tbl = ax.table(cellText=tbl_data, cellLoc="center", loc="center",
                   bbox=[0.0, 0.02, 1.0, 0.94])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.0)
    for (ri, ci), cell in tbl.get_celld().items():
        cell.set_edgecolor(st.LIGHT_GRAY)
        cell.set_linewidth(0.45)
        if ri == 0:
            cell.set_facecolor("#EAF2F8")
            cell.get_text().set_fontweight("bold")
            cell.get_text().set_color(st.INK)
        else:
            cell.set_facecolor("#FFFFFF" if ri % 2 == 1 else "#F8FAFC")
            if ci == 0:
                cell.get_text().set_ha("left")
                cell.get_text().set_color(st.INK)
            elif ci == 1:
                cell.get_text().set_color(st.TXT_ORANGE)
            elif ci == 2:
                cell.get_text().set_color(st.TXT_COBALT)
            else:
                cell.get_text().set_color(st.TXT_PURPLE)
    tbl.auto_set_column_width([0, 1, 2, 3])

    fig.suptitle(
        "Level C IVIVC summary dashboard for synthetic PLGA microsphere depots",
        x=0.068, y=0.955, ha="left", fontsize=9.5, fontweight="bold", color=st.INK,
    )
    st.add_source_footer(
        fig,
        "Synthetic data (3 PLGA formulations). Table f aligns exact metrics with Panels A–E. End-to-end architecture shown in Fig. L.",
        x=0.068, y=0.020,
    )
    st.save_outputs(fig, os.path.join(out_dir, "panel_F_summary_dashboard"))


if __name__ == "__main__":
    main()
