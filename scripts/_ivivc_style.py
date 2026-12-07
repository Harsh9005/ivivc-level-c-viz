"""Shared publication-grade Nature-style Matplotlib theme for ivivc-level-c-viz.

Palette derived from figure-pipeline v7.0.0 pharma_nanomedicine domain tokens
and verified offline for CMYK gamut safety (max clip deltaE00 = 4.17, zero
Adams Yellow+K olive trap) and colour-vision deficiency safety (CIEDE2000 >= 10
across normal vision, protanopia, deuteranopia, and tritanopia).
"""

import matplotlib as mpl
import matplotlib.pyplot as plt

MM_TO_IN = 1.0 / 25.4

# Locked CMYK-safe, CVD-safe palette (pharma_nanomedicine)
ORANGE = "#C65128"   # Subject / Formulation A / Primary highlight / Fail accent
COBALT = "#00578F"   # Comparator 1 / Formulation B / EMA / Pass primary
PURPLE = "#4D2052"   # Comparator 2 / Formulation C / Deep series
SKY = "#5BA4CF"      # Secondary cool series (CVD-safe with orange/cobalt/purple/gray)
SAND = "#E2A857"     # Secondary warm series (CVD-safe with orange/cobalt/purple/gray)
GRAY = "#7B8086"     # Control / Solution / Reference / Muted series
LIGHT_GRAY = "#D0D5DC"

# High-contrast direct-label text colours (WCAG AA >= 4.5:1 on #FFFFFF)
TXT_ORANGE = "#9E3B19"
TXT_COBALT = "#004C7D"
TXT_PURPLE = "#4D2052"
TXT_SKY = "#1D5E86"
TXT_SAND = "#7A5212"
TXT_GRAY = "#4E5359"

INK = "#2B2F38"
MUTED = "#4A515B"
SPINE = "#3A404A"
GRID = "#E5E8EC"
BG = "#FFFFFF"
BAND_COOL = "#EAF2F8"
BAND_WARM = "#FBECE6"
BAND_NEUTRAL = "#F2F4F7"


def apply_nature_style():
    """Apply print-scale open-canvas typography and vector font embedding."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 7.5,
        "axes.titlesize": 8.5,
        "axes.titleweight": "bold",
        "axes.titlepad": 6.0,
        "axes.labelsize": 8.0,
        "axes.labelcolor": INK,
        "axes.labelpad": 4.0,
        "axes.edgecolor": SPINE,
        "axes.linewidth": 0.70,
        "axes.facecolor": BG,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.45,
        "grid.linestyle": "-",
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.major.width": 0.65,
        "ytick.major.width": 0.65,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "legend.fontsize": 7.0,
        "legend.frameon": False,
        "legend.borderpad": 0.2,
        "legend.handlelength": 1.8,
        "figure.facecolor": BG,
        "figure.edgecolor": BG,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.facecolor": BG,
        "savefig.edgecolor": BG,
        "savefig.transparent": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "text.color": INK,
        "lines.linewidth": 1.45,
        "lines.markersize": 4.2,
        "patch.linewidth": 0.6,
    })


def new_figure(width_mm, height_mm):
    """Create a figure with exact physical dimensions in millimetres."""
    apply_nature_style()
    return plt.figure(figsize=(width_mm * MM_TO_IN, height_mm * MM_TO_IN), dpi=300)


def panel_badge(ax, letter, dx=-0.11, dy=1.06):
    """Place a Nature-style lowercase bold panel letter outside the axes box."""
    ax.text(
        dx, dy, letter,
        transform=ax.transAxes,
        fontsize=10.0,
        fontweight="bold",
        color=INK,
        va="bottom",
        ha="left",
    )


def clean_axes(ax, x_grid=False, y_grid=True):
    """Enforce open editorial axes with crisp 3-tier stroke hierarchy."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.70)
    ax.spines["bottom"].set_linewidth(0.70)
    ax.spines["left"].set_color(SPINE)
    ax.spines["bottom"].set_color(SPINE)
    ax.grid(False)
    if x_grid and y_grid:
        ax.grid(True, axis="both", color=GRID, linewidth=0.45, zorder=0)
    elif y_grid:
        ax.grid(True, axis="y", color=GRID, linewidth=0.45, zorder=0)
    elif x_grid:
        ax.grid(True, axis="x", color=GRID, linewidth=0.45, zorder=0)
    ax.set_axisbelow(True)


def add_source_footer(fig, text, y=0.015, x=0.02):
    """Place a >= 7.0 pt source and synthetic/empirical provenance footer."""
    fig.text(x, y, text, fontsize=7.0, color=MUTED, ha="left", va="bottom")


def save_outputs(fig, stem_path):
    """Write exact-size 300 DPI PNG, TrueType vector PDF, and live-text SVG."""
    fig.savefig(f"{stem_path}.png", dpi=300)
    fig.savefig(f"{stem_path}.pdf")
    fig.savefig(f"{stem_path}.svg")
    plt.close(fig)
