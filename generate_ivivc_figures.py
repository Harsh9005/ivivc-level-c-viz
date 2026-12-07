#!/usr/bin/env python3
"""Master entry point to reproduce all 12 figures in ivivc-level-c-viz.

Builds Panels A–F (synthetic PLGA microsphere depot Level C IVIVC with day-7
partial AUC decomposition), Figures G–K (empirical NCA/BE/pAUC regulatory
evidence from published literature tables), and Figure L (pure-vector
integrated workflow schematic).

Usage:
    python generate_ivivc_figures.py                  # generate all 12 figures
    python generate_ivivc_figures.py --only core      # Panels A–F only
    python generate_ivivc_figures.py --only empirical # Figures G–K only
    python generate_ivivc_figures.py --only schematic # Figure L only
    python generate_ivivc_figures.py --rebuild-data   # regenerate CSV tables first
"""

import argparse
import importlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
FIG_DIR = os.path.join(ROOT, "figures")

CORE_MODULES = [
    "panel_A_invitro_release",
    "panel_B_pk_profiles",
    "panel_C_ivivc_correlations",
    "panel_D_slope_heatmap",
    "panel_E_f1f2_analysis",
    "panel_F_summary_dashboard",
]

EMPIRICAL_MODULES = [
    "fig_G_fda_pauc_psgs",
    "fig_H_pauc_case_studies",
    "fig_I_hvd_scaling_tie",
    "fig_J_ntid_anda_m13c",
    "fig_K_hvd_sample_size",
]


def main():
    parser = argparse.ArgumentParser(description="Generate ivivc-level-c-viz publication figures.")
    parser.add_argument(
        "--only",
        choices=["all", "core", "empirical", "schematic"],
        default="all",
        help="Subset of figures to generate (default: all).",
    )
    parser.add_argument(
        "--rebuild-data",
        action="store_true",
        help="Regenerate pre-computed CSV tables in data/ before plotting.",
    )
    parser.add_argument(
        "--out-dir",
        default=FIG_DIR,
        help="Output directory for PNG, PDF, and SVG figures (default: figures/).",
    )
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    if args.rebuild_data:
        builder = os.path.join(SCRIPTS_DIR, "build_datasets.py")
        subprocess.run([sys.executable, builder, DATA_DIR], check=True)

    if SCRIPTS_DIR not in sys.path:
        sys.path.insert(0, SCRIPTS_DIR)

    targets = []
    if args.only in ("all", "core"):
        targets.extend(CORE_MODULES)
    if args.only in ("all", "empirical"):
        targets.extend(EMPIRICAL_MODULES)

    for mod_name in targets:
        mod = importlib.import_module(mod_name)
        mod.main(data_dir=DATA_DIR, out_dir=args.out_dir)
        print(f"[OK] {mod_name} -> {args.out_dir}")

    if args.only in ("all", "schematic"):
        mod_l = importlib.import_module("fig_L_ivivc_nca_be_workflow")
        try:
            mod_l.main(out_dir=args.out_dir)
            print(f"[OK] fig_L_ivivc_nca_be_workflow -> {args.out_dir}")
        except FileNotFoundError as exc:
            print(
                f"[WARN] Skipped raster/PDF conversion for fig_L ({exc}); "
                "install librsvg (rsvg-convert) and Inkscape to rebuild PDF/PNG from SVG.",
                file=sys.stderr,
            )


if __name__ == "__main__":
    main()
