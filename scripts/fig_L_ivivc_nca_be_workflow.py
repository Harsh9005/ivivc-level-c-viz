#!/usr/bin/env python3
"""Figure L: Pure-vector integrated workflow schematic (IVIVC -> NCA Assistant v2.0.0 -> BE).

PyMuPDF- and Illustrator-safe SVG: zero <marker> tags, zero gradients, zero <pattern>,
explicit closed-path stealth arrowheads, exact matching circular-arc card headers,
and live Arial >= 7.0 pt text. Exports SVG, TrueType PDF, and 300 DPI PNG via rsvg-convert.
"""

import os
import subprocess
import sys

# Physical canvas: 183 x 82 mm  (1 mm = 2.83464567 pt -> 518.74 x 232.44 pt)
MM_TO_PT = 72.0 / 25.4
W_MM, H_MM = 183.0, 82.0
W_PT, H_PT = W_MM * MM_TO_PT, H_MM * MM_TO_PT

# Verified CMYK/CVD-safe pharma_nanomedicine palette
ORANGE = "#C65128"
COBALT = "#00578F"
PURPLE = "#4D2052"
SKY = "#5BA4CF"
GRAY = "#7B8086"
INK = "#2B2F38"
MUTED = "#4A515B"
BG = "#FFFFFF"
SOFT_ORANGE = "#FBECE6"
SOFT_COBALT = "#EAF2F8"
SOFT_PURPLE = "#F3EBF4"
SOFT_SKY = "#ECF5FA"
SOFT_GRAY = "#F2F4F7"
RULE = "#C8D0DA"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def header_arc_path(x, y, w, h, r):
    """Exact top-rounded header bar with matching circular corners (avoids MICRO-01)."""
    return (
        f"M {x:.2f} {y + h:.2f} "
        f"L {x:.2f} {y + r:.2f} "
        f"A {r:.2f} {r:.2f} 0 0 1 {x + r:.2f} {y:.2f} "
        f"L {x + w - r:.2f} {y:.2f} "
        f"A {r:.2f} {r:.2f} 0 0 1 {x + w:.2f} {y + r:.2f} "
        f"L {x + w:.2f} {y + h:.2f} Z"
    )


def stealth_arrow(x1, y1, x2, y2, color="#3A404A", shaft_w=1.25, head_len=6.2, head_hw=3.2):
    """Explicit shaft + closed stealth arrowhead path (zero <marker> elements)."""
    if abs(y2 - y1) < 0.01:
        # Horizontal arrow
        sgn = 1.0 if x2 > x1 else -1.0
        sx2 = x2 - sgn * (head_len - 1.2)
        tip = f"{x2:.2f},{y2:.2f}"
        b1 = f"{x2 - sgn * head_len:.2f},{y2 - head_hw:.2f}"
        notch = f"{x2 - sgn * (head_len - 1.5):.2f},{y2:.2f}"
        b2 = f"{x2 - sgn * head_len:.2f},{y2 + head_hw:.2f}"
        return (
            f'<path d="M {x1:.2f} {y1:.2f} L {sx2:.2f} {y2:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{shaft_w:.2f}" stroke-linecap="butt"/>\n'
            f'<path d="M {tip} L {b1} L {notch} L {b2} Z" fill="{color}" stroke="none"/>'
        )
    # Vertical arrow
    sgn = 1.0 if y2 > y1 else -1.0
    sy2 = y2 - sgn * (head_len - 1.2)
    tip = f"{x2:.2f},{y2:.2f}"
    b1 = f"{x2 - head_hw:.2f},{y2 - sgn * head_len:.2f}"
    notch = f"{x2:.2f},{y2 - sgn * (head_len - 1.5):.2f}"
    b2 = f"{x2 + head_hw:.2f},{y2 - sgn * head_len:.2f}"
    return (
        f'<path d="M {x1:.2f} {y1:.2f} L {x2:.2f} {sy2:.2f}" '
        f'fill="none" stroke="{color}" stroke-width="{shaft_w:.2f}" stroke-linecap="butt"/>\n'
        f'<path d="M {tip} L {b1} L {notch} L {b2} Z" fill="{color}" stroke="none"/>'
    )


def build_svg():
    parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'xml:lang="en" role="img" aria-labelledby="figL-title figL-desc" '
        f'width="{W_MM:.2f}mm" height="{H_MM:.2f}mm" viewBox="0 0 {W_PT:.2f} {H_PT:.2f}">',
        '<title id="figL-title">Integrated biodegradable depot workflow from dissolution to audited BE records</title>',
        '<desc id="figL-desc">Five-stage vector architecture connecting in vitro dissolution and f1/f2 screening, CDISC ADNCA and NCA Assistant v2.0.0 partial AUC extraction, Level C IVIVC modeling, cross-agency bioequivalence and sample-size planning, and reproducible SHA-256 Analysis Records.</desc>',
        f'<rect x="0" y="0" width="{W_PT:.2f}" height="{H_PT:.2f}" fill="{BG}"/>',
        # Main title & subtitle
        f'<text x="14.0" y="20.5" font-family="Arial, Helvetica, sans-serif" font-size="9.4" font-weight="bold" fill="{INK}">'
        f'Integrated depot workflow from in vitro dissolution to audited bioequivalence records</text>',
        f'<text x="14.0" y="31.5" font-family="Arial, Helvetica, sans-serif" font-size="7.2" fill="{MUTED}">'
        f'Bridging Python Level C IVIVC screening (this MIT repo) with upstream R NCA Assistant v2.0.0 (ter Heine 2026, GPL-3.0)</text>',
    ]

    # 5 primary stage cards across 518.74 pt (margin 14 pt each side -> usable 490.74 pt)
    # 5 cards * 86 pt = 430 pt; 4 gaps * 15.18 pt = 60.72 pt
    card_w = 86.0
    gap = 15.18
    x0 = 14.0
    cy = 44.0
    ch = 112.0
    hdr_h = 22.0
    r = 4.5

    stages = [
        ("1  DISSOLUTION", "In vitro release", ORANGE, SOFT_ORANGE, [
            "Weibull + burst model",
            "MDT, DE, %Rel times",
            "FDA / EMA f1 and f2",
            "PLGA A / B / C vs Sol",
        ], "Panels A, E"),
        ("2  ADNCA & NCA", "NCA Assistant v2.0", COBALT, SOFT_COBALT, [
            "CDISC ADNCA data",
            "BLQ rule1–rule6",
            "Adj. R² λz + flags",
            "pAUC (min to mo)",
        ], "R / NonCompart"),
        ("3  LEVEL C IVIVC", "Dissolution–PK map", PURPLE, SOFT_PURPLE, [
            "8×5 OLS matrix (R²)",
            "Slope sign (+ / −)",
            "Burst pAUC (0–7 d)",
            "Plateau (7–35 d)",
        ], "Panels B–D, F"),
        ("4  BE & SIZING", "Regulatory scaling", SKY, SOFT_SKY, [
            "ABE 80–125% (TOST)",
            "EMA ABEL (k=0.760)",
            "FDA RSABE (k=0.892)",
            "NTID plan & 2-stage",
        ], "Figs G–K"),
        ("5  AUDIT RECORD", "3-way verification", GRAY, SOFT_GRAY, [
            "SHA-256 ZIP record",
            "replicateBE check",
            "PKNCA cross-check",
            "GxP script + params",
        ], "96/96 URS"),
    ]

    parts.append('<g id="stage_cards">')
    for i, (step_lbl, sub_lbl, accent, tint, bullets, pill_txt) in enumerate(stages):
        cx = x0 + i * (card_w + gap)
        # Soft card body
        parts.append(
            f'<rect x="{cx:.2f}" y="{cy:.2f}" width="{card_w:.2f}" height="{ch:.2f}" '
            f'rx="{r:.2f}" ry="{r:.2f}" fill="{tint}" stroke="{accent}" stroke-width="0.90"/>'
        )
        # Exact circular-arc top header fill
        parts.append(f'<path d="{header_arc_path(cx, cy, card_w, hdr_h, r)}" fill="{accent}"/>')
        # Header text (white on dark; note SKY needs darker text/header -> use #1D5E86 for header fill!)
        parts.append(
            f'<text x="{cx + card_w / 2:.2f}" y="{cy + 13.8:.2f}" text-anchor="middle" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="7.1" font-weight="bold" fill="#FFFFFF">'
            f'{esc(step_lbl)}</text>'
        )
        # Subheading
        parts.append(
            f'<text x="{cx + card_w / 2:.2f}" y="{cy + 34.5:.2f}" text-anchor="middle" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="7.3" font-weight="bold" fill="{INK}">'
            f'{esc(sub_lbl)}</text>'
        )
        # Divider rule safely inset inside card (avoids MICRO-03 overshoot)
        parts.append(
            f'<line x1="{cx + 8.0:.2f}" y1="{cy + 40.0:.2f}" x2="{cx + card_w - 8.0:.2f}" y2="{cy + 40.0:.2f}" '
            f'stroke="{accent}" stroke-width="0.50" stroke-opacity="0.45"/>'
        )
        # Bullet rows (4 lines, >= 7.0 pt)
        for bi, btxt in enumerate(bullets):
            by = cy + 53.0 + bi * 11.8
            parts.append(
                f'<text x="{cx + 5.8:.2f}" y="{by:.2f}" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="7.0" fill="{INK}">'
                f'· {esc(btxt)}</text>'
            )
        # Bottom inset output tag (inset >= max(rx+2, sw+4) = 6.5 pt -> 8 pt)
        px, py, pw, ph = cx + 8.0, cy + ch - 18.0, card_w - 16.0, 12.0
        parts.append(
            f'<rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" '
            f'rx="2.5" ry="2.5" fill="#FFFFFF" stroke="{accent}" stroke-width="0.60"/>'
        )
        parts.append(
            f'<text x="{px + pw / 2:.2f}" y="{py + 8.4:.2f}" text-anchor="middle" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="7.0" font-weight="bold" fill="{INK}">'
            f'{esc(pill_txt)}</text>'
        )
        # Connecting arrow to next stage
        if i < len(stages) - 1:
            ax1 = cx + card_w + 1.5
            ax2 = cx + card_w + gap - 1.5
            ay = cy + ch * 0.50
            parts.append(stealth_arrow(ax1, ay, ax2, ay, color="#3A404A"))
    parts.append('</g>')

    # Lower companion layer bar spanning exact width of cards (3 aligned tracks)
    ly = 172.0
    lh = 36.0
    tracks = [
        (x0, card_w * 2 + gap, "Python MIT Repo (this repository)", "data/*.csv  ·  scripts/*.py  ·  docs/*.md  ·  synthetic demo", SOFT_ORANGE, ORANGE),
        (x0 + 2 * (card_w + gap), card_w * 2 + gap, "R Companion Ecosystem (linked external)", "NonCompart  ·  PowerTOST  ·  replicateBE  ·  PKNCA", SOFT_COBALT, COBALT),
        (x0 + 4 * (card_w + gap), card_w, "Regulatory Anchors", "ICH M13A / M13C\nFDA · EMA · HC", SOFT_GRAY, GRAY),
    ]
    parts.append('<g id="foundation_layer">')
    for tx, tw, ttitle, tsub, tfill, tstroke in tracks:
        parts.append(
            f'<rect x="{tx:.2f}" y="{ly:.2f}" width="{tw:.2f}" height="{lh:.2f}" '
            f'rx="3.5" ry="3.5" fill="{tfill}" stroke="{tstroke}" stroke-width="0.75"/>'
        )
        parts.append(
            f'<text x="{tx + tw / 2:.2f}" y="{ly + 13.5:.2f}" text-anchor="middle" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="7.2" font-weight="bold" fill="{INK}">'
            f'{esc(ttitle)}</text>'
        )
        lines = tsub.split("\n")
        if len(lines) == 1:
            parts.append(
                f'<text x="{tx + tw / 2:.2f}" y="{ly + 26.5:.2f}" text-anchor="middle" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="7.0" fill="{MUTED}">'
                f'{esc(lines[0])}</text>'
            )
        else:
            parts.append(
                f'<text x="{tx + tw / 2:.2f}" y="{ly + 23.0:.2f}" text-anchor="middle" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="7.0" fill="{MUTED}">'
                f'{esc(lines[0])}</text>'
            )
            parts.append(
                f'<text x="{tx + tw / 2:.2f}" y="{ly + 31.8:.2f}" text-anchor="middle" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="7.0" fill="{MUTED}">'
                f'{esc(lines[1])}</text>'
            )
    # Upward vertical arrows from foundation tracks into stage row
    for ux in [x0 + card_w / 2, x0 + card_w + gap + card_w / 2,
               x0 + 2 * (card_w + gap) + card_w / 2, x0 + 3 * (card_w + gap) + card_w / 2,
               x0 + 4 * (card_w + gap) + card_w / 2]:
        parts.append(stealth_arrow(ux, ly - 1.5, ux, cy + ch + 1.5, color="#5A6370", shaft_w=0.85, head_len=4.8, head_hw=2.5))
    parts.append('</g>')

    # Source footer (>= 7.0 pt)
    parts.append(
        f'<text x="14.0" y="{H_PT - 7.5:.2f}" font-family="Arial, Helvetica, sans-serif" font-size="7.0" fill="{MUTED}">'
        f'Upstream reference: ter Heine, AAPS J 2026;28:163 (doi:10.1208/s12248-026-01316-w); Robterheine/ncaassistant v2.0.0 (GPL-3.0, external link only).</text>'
    )
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


def main(out_dir=None):
    out_dir = out_dir or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    svg_path = os.path.join(out_dir, "fig_L_ivivc_nca_be_workflow.svg")
    pdf_path = os.path.join(out_dir, "fig_L_ivivc_nca_be_workflow.pdf")
    png_path = os.path.join(out_dir, "fig_L_ivivc_nca_be_workflow.png")

    svg_text = build_svg()
    # Use dark WCAG AA >= 4.5:1 header fills behind white text for SKY and GRAY cards
    svg_text = svg_text.replace(f'fill="{SKY}"', 'fill="#1D5E86"')
    svg_text = svg_text.replace(f'fill="{GRAY}"', 'fill="#4E5359"')
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_text)

    # Export PDF via Inkscape (embeds TrueType Arial with zero Type 3 bitmap fonts)
    inkscape_bin = "/usr/local/bin/inkscape"
    if os.path.isfile(inkscape_bin):
        subprocess.run([inkscape_bin, svg_path, "--export-type=pdf", f"--export-filename={pdf_path}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", pdf_path, svg_path], check=True)
    px_w = int(round(W_MM / 25.4 * 300))
    px_h = int(round(H_MM / 25.4 * 300))
    subprocess.run(["rsvg-convert", "-f", "png", "-w", str(px_w), "-h", str(px_h), "-o", png_path, svg_path], check=True)
    print(f"WROTE {svg_path}, {pdf_path}, {png_path} ({px_w}x{px_h} px)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
