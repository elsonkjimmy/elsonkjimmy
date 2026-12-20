"""Dot-matrix / halftone pixel-hatch glyph renderer for animated SVG display titles."""

from __future__ import annotations

# Compact 5x7 bitmap font covering uppercase letters, lowercase accents, digits, and parens.
GLYPHS_5X7: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def render_dot_matrix_text(
    text: str,
    x_start: float,
    y_start: float,
    cell: float = 5.4,
    gap: float = 1.6,
    letter_spacing: float = 7.0,
    fill_color: str = "#eef2f7",
    accent_color: str = "#00d8d6",
    stagger_base: float = 0.0,
    stagger_step: float = 0.045,
) -> str:
    """Render text as a crisp 2x2 stippled dot-matrix SVG group with staggered boot reveal."""
    parts: list[str] = []
    cursor_x = x_start
    step_x = cell + gap
    step_y = cell + gap

    for idx, ch in enumerate(text.upper()):
        glyph = GLYPHS_5X7.get(ch, GLYPHS_5X7[" "])
        cols = len(glyph[0])
        delay = round(stagger_base + idx * stagger_step, 3)

        dots: list[str] = []
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit != "1":
                    continue
                gx = cursor_x + c * step_x
                gy = y_start + r * step_y
                # Crisp outline frame + tiny inner stipple dots to recreate the architectural dot-matrix look
                dots.append(
                    f'<rect x="{gx:.1f}" y="{gy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                    f'rx="0.9" fill="{fill_color}" fill-opacity="0.14" stroke="{fill_color}" '
                    f'stroke-opacity="0.52" stroke-width="0.65" />'
                )
                dot_color = accent_color if (r == 0 and c % 2 == 0) else fill_color
                dots.append(
                    f'<circle cx="{gx + cell * 0.5:.1f}" cy="{gy + cell * 0.5:.1f}" '
                    f'r="{cell * 0.21:.2f}" fill="{dot_color}" fill-opacity="0.92" />'
                )

        if dots:
            parts.append(
                f'<g class="glyph-reveal" style="animation-delay:{delay}s">'
                + "".join(dots)
                + "</g>"
            )

        cursor_x += cols * step_x + letter_spacing

    return "\n    ".join(parts)
