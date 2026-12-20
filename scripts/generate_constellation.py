"""Generate assets/project-constellation.svg — animated constellation of top repositories."""

from __future__ import annotations

import html
from pathlib import Path

from config import LANG_BADGES, LANG_COLORS, THEME
from fetch_data import load_profile_data

OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "project-constellation.svg"

# Constellation layout: central anchor node + 3 orbiting nodes
NODE_POSITIONS = [
    (548, 224, 58, 0.0),   # Center hero node (#1 repo)
    (222, 188, 36, 0.18),  # Left node (#2 repo)
    (832, 152, 36, 0.36),  # Upper-right node (#3 repo)
    (778, 326, 36, 0.54),  # Lower-right node (#4 repo)
]


def _color_for(lang: str, fallback: str) -> str:
    return LANG_COLORS.get(lang, fallback or THEME["accent_cyan"])


def _badge_for(lang: str) -> str:
    return LANG_BADGES.get(lang, lang[:2].upper() if lang else "GH")


def generate() -> Path:
    data = load_profile_data()
    repos = data.get("featured_repos", [])[:4]

    # Twinkling subtle starfield dots
    stars_coords = [
        (92, 130, 1.1), (144, 340, 1.4), (318, 128, 1.0), (412, 378, 1.2),
        (652, 118, 1.0), (968, 132, 1.3), (998, 290, 1.1), (620, 390, 1.2),
        (160, 260, 0.9), (470, 134, 0.9), (710, 268, 0.9), (910, 372, 1.1),
    ]
    starfield = "".join(
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#8b97b0" fill-opacity="0.35">'
        f'<animate attributeName="opacity" values="0.18;0.65;0.18" dur="{3.2 + (i % 4) * 0.9:.1f}s" repeatCount="indefinite" />'
        f"</circle>"
        for i, (sx, sy, sr) in enumerate(stars_coords)
    )

    # Dashed glowing curved connections linking the center node to orbiting satellites
    links: list[str] = []
    if len(repos) >= 2:
        cx, cy, _, _ = NODE_POSITIONS[0]
        for idx in range(1, len(repos)):
            tx, ty, _, _ = NODE_POSITIONS[idx]
            mx = (cx + tx) * 0.5
            my = (cy + ty) * 0.5 - (24 if idx != 3 else -26)
            links.append(
                f'<path d="M {cx} {cy} Q {mx:.1f} {my:.1f} {tx} {ty}" '
                f'fill="none" stroke="#47556f" stroke-opacity="0.55" stroke-width="1.3" '
                f'stroke-dasharray="5 8" class="dash-flow" />'
            )

    halos: list[str] = []
    nodes_svg: list[str] = []
    for idx, repo in enumerate(repos):
        nx, ny, radius, delay = NODE_POSITIONS[idx]
        lang = repo.get("language", "Code")
        color = _color_for(lang, repo.get("color", THEME["accent_cyan"]))
        badge = _badge_for(lang)
        stars_txt = f"{repo['stars']} star" if repo["stars"] == 1 else f"{repo['stars']} stars"
        name = html.escape(repo["name"])

        halos.append(
            f'<radialGradient id="halo-{idx}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="0.24" />'
            f'<stop offset="65%" stop-color="{color}" stop-opacity="0.06" />'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="0" />'
            f"</radialGradient>"
        )

        # Label offset so text stays crisp under every node
        label_y = ny + radius + 34
        sub_y = label_y + 20
        name_size = 18 if idx == 0 else 15.5
        badge_font = 22 if idx == 0 else 15

        nodes_svg.append(
            f"""
    <g class="node-fade" style="animation-delay:{delay:.2f}s">
      <!-- Ambient colored glow -->
      <circle cx="{nx}" cy="{ny}" r="{radius + 54}" fill="url(#halo-{idx})" />

      <!-- Pulsing outer orbital ring -->
      <g class="ring-spin" style="transform-origin:{nx}px {ny}px;animation-duration:{26 + idx * 7}s">
        <circle cx="{nx}" cy="{ny}" r="{radius + 10}" fill="none" stroke="{color}" stroke-opacity="0.32" stroke-width="1" stroke-dasharray="4 7" />
      </g>
      <circle cx="{nx}" cy="{ny}" r="{radius}" fill="{color}" fill-opacity="0.11" stroke="{color}" stroke-opacity="0.72" stroke-width="1.6" />

      <!-- Inner glowing badge square -->
      <rect x="{nx - radius * 0.36:.1f}" y="{ny - radius * 0.36:.1f}" width="{radius * 0.72:.1f}" height="{radius * 0.72:.1f}" rx="{10 if idx == 0 else 7}" fill="{color}" fill-opacity="0.24" stroke="{color}" stroke-opacity="0.88" stroke-width="1.4" />
      <text x="{nx}" y="{ny + badge_font * 0.35:.1f}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="{badge_font}" font-weight="700" fill="{color}">{html.escape(badge)}</text>

      <!-- Repo Name & Meta -->
      <text x="{nx}" y="{label_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="{name_size}" font-weight="600" fill="{THEME['text_primary']}">{name}</text>
      <text x="{nx}" y="{sub_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12" fill="{THEME['text_muted']}">{html.escape(lang)} · {stars_txt}</text>
    </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 456" width="100%" height="100%" role="img" aria-label="Project Constellation — A universe of work">
  <defs>
    {"".join(halos)}
    <clipPath id="constellation-clip">
      <rect x="1" y="1" width="1098" height="454" rx="18" />
    </clipPath>
    <style>
      @keyframes dashFlow {{
        from {{ stroke-dashoffset: 0; }}
        to {{ stroke-dashoffset: -52; }}
      }}
      @keyframes ringSpin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes nodeIn {{
        0% {{ opacity: 0; transform: scale(0.92); }}
        100% {{ opacity: 1; transform: scale(1); }}
      }}
      .dash-flow {{
        animation: dashFlow 4.2s linear infinite;
      }}
      .ring-spin {{
        animation: ringSpin 28s linear infinite;
      }}
      .node-fade {{
        opacity: 0;
        transform-box: fill-box;
        transform-origin: center;
        animation: nodeIn 0.7s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
    </style>
  </defs>

  <g clip-path="url(#constellation-clip)">
    <rect x="0" y="0" width="1100" height="456" fill="{THEME['bg_card']}" />
    {starfield}

    <!-- Header -->
    <text x="62" y="54" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">PROJECT CONSTELLATION</text>
    <text x="62" y="92" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="28" font-weight="600" fill="{THEME['text_primary']}">A universe of work</text>
    <line x1="62" y1="116" x2="1038" y2="116" stroke="{THEME['border']}" stroke-width="1" stroke-dasharray="6 10" />

    <!-- Animated Constellation Links -->
    {"".join(links)}

    <!-- Project Nodes -->
    {"".join(nodes_svg)}

    <!-- Footer Signature -->
    <text x="1038" y="432" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#465066">live repository topology · @{html.escape(data['login'])}</text>
  </g>

  <rect x="1" y="1" width="1098" height="454" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {OUT_PATH}")
    return OUT_PATH


if __name__ == "__main__":
    generate()
