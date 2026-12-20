"""Generate assets/project-launch-sequence.svg — animated chronological timeline (zero overlaps)."""

from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

from config import LANG_BADGES, LANG_COLORS, THEME
from fetch_data import load_profile_data

OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "project-launch-sequence.svg"


def _fmt_date(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%d / %b %Y")
    except ValueError:
        return iso_str[:10]


def _truncate(text: str, limit: int = 34) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def generate() -> Path:
    data = load_profile_data()
    repos = list(data.get("featured_repos", [])[:4])
    # Sort chronologically by pushed_at from first signal to latest motion
    repos.sort(key=lambda r: r.get("pushed_at", ""))

    timeline_y = 248
    x_positions = [165, 415, 675, 925]

    halos: list[str] = []
    nodes_svg: list[str] = []

    for idx, repo in enumerate(repos):
        nx = x_positions[idx]
        lang = repo.get("language", "Code")
        color = LANG_COLORS.get(lang, repo.get("color", THEME["accent_cyan"]))
        badge = LANG_BADGES.get(lang, lang[:2].upper() if lang else "GH")
        stars_txt = f"{repo['stars']} star" if repo["stars"] == 1 else f"{repo['stars']} stars"
        date_txt = _fmt_date(repo.get("pushed_at", ""))
        seq_label = f"{idx + 1:02d} / {date_txt}"
        desc_short = _truncate(repo.get("description", "Public project in motion."), 30)
        name = html.escape(repo["name"])
        delay = round(0.15 + idx * 0.18, 2)

        halos.append(
            f'<radialGradient id="tl-halo-{idx}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="0.34" />'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="0" />'
            f"</radialGradient>"
        )

        # Clean alternating above/below positioning with generous vertical clearance (no text collisions!)
        above = idx % 2 == 0
        if above:
            stem_y1, stem_y2 = timeline_y - 26, timeline_y - 54
            date_y = 148
            name_y = 172
            desc_y = 192
            meta_y = 211
        else:
            stem_y1, stem_y2 = timeline_y + 26, timeline_y + 54
            name_y = 318
            desc_y = 338
            meta_y = 358
            date_y = 378

        nodes_svg.append(
            f"""
    <g class="tl-in" style="animation-delay:{delay}s">
      <!-- Vertical connector stem -->
      <line x1="{nx}" y1="{stem_y1}" x2="{nx}" y2="{stem_y2}" stroke="{color}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="2 4" />

      <!-- Glowing Node -->
      <circle cx="{nx}" cy="{timeline_y}" r="42" fill="url(#tl-halo-{idx})" />
      <g class="tl-spin" style="transform-origin:{nx}px {timeline_y}px">
        <circle cx="{nx}" cy="{timeline_y}" r="24" fill="none" stroke="{color}" stroke-opacity="0.45" stroke-width="1.2" stroke-dasharray="4 6" />
      </g>
      <circle cx="{nx}" cy="{timeline_y}" r="18" fill="{color}" fill-opacity="0.20" stroke="{color}" stroke-width="1.6" />
      <text x="{nx}" y="{timeline_y + 4.5}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="700" fill="{color}">{html.escape(badge)}</text>

      <!-- Well-spaced Text Block -->
      <text x="{nx}" y="{date_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" letter-spacing="0.8" fill="{THEME['text_muted']}">{html.escape(seq_label)}</text>
      <text x="{nx}" y="{name_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="15.5" font-weight="600" fill="{THEME['text_primary']}">{name}</text>
      <text x="{nx}" y="{desc_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" fill="{THEME['text_secondary']}">{html.escape(desc_short)}</text>
      <text x="{nx}" y="{meta_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="500" fill="{color}">{html.escape(lang)} · {stars_txt}</text>
    </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 440" width="100%" height="100%" role="img" aria-label="Project Launch Sequence — Where the work went next">
  <defs>
    {"".join(halos)}
    <clipPath id="tl-clip">
      <rect x="1" y="1" width="1098" height="438" rx="18" />
    </clipPath>
    <style>
      @keyframes tlDash {{
        from {{ stroke-dashoffset: 0; }}
        to {{ stroke-dashoffset: -48; }}
      }}
      @keyframes tlSpin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes tlIn {{
        0% {{ opacity: 0; transform: translateY(8px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      .tl-flow {{
        animation: tlDash 3.6s linear infinite;
      }}
      .tl-spin {{
        animation: tlSpin 22s linear infinite;
      }}
      .tl-in {{
        opacity: 0;
        animation: tlIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
    </style>
  </defs>

  <g clip-path="url(#tl-clip)">
    <rect x="0" y="0" width="1100" height="440" fill="{THEME['bg_card']}" />

    <!-- Header -->
    <text x="62" y="54" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">PROJECT LAUNCH SEQUENCE</text>
    <text x="62" y="92" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="28" font-weight="600" fill="{THEME['text_primary']}">Where the work went next</text>

    <!-- Animated Central Timeline Rail -->
    <line x1="90" y1="{timeline_y}" x2="1010" y2="{timeline_y}" stroke="#2f3a52" stroke-width="2" stroke-dasharray="7 9" class="tl-flow" />

    <!-- Milestone Nodes -->
    {"".join(nodes_svg)}

    <!-- Footer Caption -->
    <text x="62" y="416" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" fill="{THEME['text_muted']}">{len(repos)} featured repositories · follow the line from first signal to latest motion</text>
    <text x="1038" y="416" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#465066">@{html.escape(data['login'])}</text>
  </g>

  <rect x="1" y="1" width="1098" height="438" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {OUT_PATH}")
    return OUT_PATH


if __name__ == "__main__":
    generate()
