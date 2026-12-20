"""Generate sleek animated obsidian SVG Bento cards (replaces plain Markdown tables)."""

from __future__ import annotations

import html
import textwrap
from pathlib import Path

from config import FLAGSHIP_HIGHLIGHTS, GITHUB_USERNAME, LANG_COLORS, THEME
from fetch_data import load_profile_data

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def _wrap_lines(text: str, width: int = 28, max_lines: int = 3) -> list[str]:
    lines = textwrap.wrap(text.strip(), width=width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip("., ") + "…"
    return lines


def generate_featured_repos() -> Path:
    data = load_profile_data()
    repos = data.get("featured_repos", [])[:4]

    card_w = 232
    card_h = 186
    gap = 18
    start_x = 58
    start_y = 114

    cards_svg: list[str] = []
    for idx, repo in enumerate(repos):
        cx = start_x + idx * (card_w + gap)
        cy = start_y
        lang = repo.get("language", "Code")
        color = LANG_COLORS.get(lang, repo.get("color", THEME["accent_cyan"]))
        stars_txt = f"{repo['stars']}"
        delay = round(0.12 + idx * 0.14, 2)
        lines = _wrap_lines(repo.get("description", ""), width=26, max_lines=3)
        desc_tspans = "".join(
            f'<tspan x="{cx + 20}" dy="{18 if i > 0 else 0}">{html.escape(ln)}</tspan>'
            for i, ln in enumerate(lines)
        )

        cards_svg.append(
            f"""
    <g class="card-in" style="animation-delay:{delay}s">
      <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="12" fill="{THEME['bg_card_elevated']}" stroke="{THEME['border']}" stroke-width="1.2" />
      <!-- Animated top accent bar -->
      <rect x="{cx + 16}" y="{cy}" width="{card_w - 32}" height="2.4" rx="1.2" fill="{color}" fill-opacity="0.88" class="bar-glow" />
      <!-- Index & Live Dot -->
      <text x="{cx + 20}" y="{cy + 28}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" letter-spacing="1.6" fill="{THEME['text_muted']}">0{idx + 1} // REPO</text>
      <circle cx="{cx + card_w - 22}" cy="{cy + 24}" r="3.2" fill="{color}">
        <animate attributeName="opacity" values="0.35;1;0.35" dur="{2.6 + idx * 0.5:.1f}s" repeatCount="indefinite" />
      </circle>
      <!-- Repo Title -->
      <text x="{cx + 20}" y="{cy + 58}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="15.5" font-weight="700" fill="{THEME['text_primary']}">{html.escape(repo['name'])}</text>
      <!-- Description -->
      <text x="{cx + 20}" y="{cy + 84}" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="12.5" fill="{THEME['text_secondary']}">{desc_tspans}</text>
      <!-- Footer Divider -->
      <line x1="{cx + 18}" y1="{cy + card_h - 40}" x2="{cx + card_w - 18}" y2="{cy + card_h - 40}" stroke="{THEME['border']}" stroke-width="0.9" />
      <!-- Language Pill -->
      <circle cx="{cx + 25}" cy="{cy + card_h - 20}" r="4.2" fill="{color}" />
      <text x="{cx + 36}" y="{cy + card_h - 16}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="500" fill="{THEME['text_secondary']}">{html.escape(lang)}</text>
      <!-- Star Pill -->
      <text x="{cx + card_w - 20}" y="{cy + card_h - 16}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" fill="{THEME['accent_amber']}">&#9733; {stars_txt}</text>
    </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 338" width="100%" height="100%" role="img" aria-label="Featured Repositories">
  <defs>
    <clipPath id="fr-clip">
      <rect x="1" y="1" width="1098" height="336" rx="18" />
    </clipPath>
    <style>
      @keyframes cardIn {{
        0% {{ opacity: 0; transform: translateY(12px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes barPulse {{
        0%, 100% {{ opacity: 0.55; }}
        50% {{ opacity: 1; }}
      }}
      .card-in {{
        opacity: 0;
        animation: cardIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .bar-glow {{
        animation: barPulse 3.4s ease-in-out infinite;
      }}
    </style>
  </defs>

  <g clip-path="url(#fr-clip)">
    <rect x="0" y="0" width="1100" height="338" fill="{THEME['bg_card']}" />
    <text x="58" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">FEATURED REPOSITORIES</text>
    <text x="58" y="84" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="25" font-weight="600" fill="{THEME['text_primary']}">Selected public builds</text>
    <text x="1040" y="48" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="1.2" fill="#465066">live · @{html.escape(data['login'])}</text>
    {"".join(cards_svg)}
  </g>
  <rect x="1" y="1" width="1098" height="336" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""
    out = ASSETS_DIR / "featured-repos.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {out}")
    return out


def generate_flagship_highlights() -> Path:
    accents = [
        THEME["accent_coral"],
        THEME["accent_cyan"],
        THEME["accent_amber"],
        "#4b9eff",
    ]
    card_w = 482
    card_h = 122
    gap_x = 18
    gap_y = 16
    start_x = 58
    start_y = 112

    cards_svg: list[str] = []
    for idx, item in enumerate(FLAGSHIP_HIGHLIGHTS[:4]):
        col = idx % 2
        row = idx // 2
        cx = start_x + col * (card_w + gap_x)
        cy = start_y + row * (card_h + gap_y)
        accent = accents[idx % len(accents)]
        delay = round(0.14 + idx * 0.14, 2)
        lines = _wrap_lines(item["summary"], width=56, max_lines=2)
        summary_tspans = "".join(
            f'<tspan x="{cx + 26}" dy="{18 if i > 0 else 0}">{html.escape(ln)}</tspan>'
            for i, ln in enumerate(lines)
        )
        badge_w = max(130, len(item["badge"]) * 6.8 + 20)
        status_txt = "LIVE DEMO" if item.get("demo") else "SOURCE"

        cards_svg.append(
            f"""
    <g class="fg-in" style="animation-delay:{delay}s">
      <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="12" fill="{THEME['bg_card_elevated']}" stroke="{THEME['border']}" stroke-width="1.2" />
      <!-- Left Vertical Glow Accent -->
      <rect x="{cx}" y="{cy + 16}" width="3.5" height="{card_h - 32}" rx="1.8" fill="{accent}" fill-opacity="0.9">
        <animate attributeName="opacity" values="0.5;1;0.5" dur="{3.2 + idx * 0.4:.1f}s" repeatCount="indefinite" />
      </rect>
      <!-- Title & Badge -->
      <text x="{cx + 26}" y="{cy + 36}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="16.5" font-weight="700" fill="{THEME['text_primary']}">{html.escape(item['name'])}</text>
      <rect x="{cx + card_w - 22 - badge_w:.1f}" y="{cy + 18}" width="{badge_w:.1f}" height="24" rx="12" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.45" stroke-width="0.9" />
      <text x="{cx + card_w - 22 - badge_w / 2:.1f}" y="{cy + 33.5}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10" font-weight="600" fill="{accent}">{html.escape(item['badge'])}</text>
      <!-- Summary -->
      <text x="{cx + 26}" y="{cy + 66}" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="12.8" fill="{THEME['text_secondary']}">{summary_tspans}</text>
      <!-- Micro status footer -->
      <text x="{cx + 26}" y="{cy + card_h - 14}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10" letter-spacing="1.4" fill="{THEME['text_muted']}">{GITHUB_USERNAME}/{html.escape(item['repo'])}  ·  {status_txt}</text>
    </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 404" width="100%" height="100%" role="img" aria-label="Flagship Highlights">
  <defs>
    <clipPath id="fg-clip">
      <rect x="1" y="1" width="1098" height="402" rx="18" />
    </clipPath>
    <style>
      @keyframes fgIn {{
        0% {{ opacity: 0; transform: translateX(-8px); }}
        100% {{ opacity: 1; transform: translateX(0); }}
      }}
      .fg-in {{
        opacity: 0;
        animation: fgIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
    </style>
  </defs>

  <g clip-path="url(#fg-clip)">
    <rect x="0" y="0" width="1100" height="404" fill="{THEME['bg_card']}" />
    <text x="58" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">FLAGSHIP HIGHLIGHTS</text>
    <text x="58" y="84" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="25" font-weight="600" fill="{THEME['text_primary']}">Products &amp; award-winning builds</text>
    {"".join(cards_svg)}
  </g>
  <rect x="1" y="1" width="1098" height="402" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""
    out = ASSETS_DIR / "flagship-highlights.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {out}")
    return out


def generate_telemetry_languages() -> Path:
    data = load_profile_data()
    stats = data["stats"]
    langs = data.get("top_languages", [])[:6]
    total_pct = sum(l["percent"] for l in langs) or 100.0

    # Animated segmented horizontal bar
    bar_x = 58
    bar_y = 114
    bar_w = 984
    bar_h = 16
    segments: list[str] = []
    legend: list[str] = []
    cursor_x = float(bar_x)

    for idx, lang in enumerate(langs):
        name = lang["name"]
        pct = lang["percent"]
        seg_w = max(8.0, (pct / total_pct) * bar_w)
        if idx == len(langs) - 1:
            seg_w = (bar_x + bar_w) - cursor_x
        color = LANG_COLORS.get(name, lang.get("color", THEME["accent_cyan"]))
        delay = round(0.15 + idx * 0.12, 2)

        segments.append(
            f'<rect x="{cursor_x:.1f}" y="{bar_y}" width="0" height="{bar_h}" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{max(0.0, seg_w - 2):.1f}" dur="0.75s" begin="{delay}s" fill="freeze" />'
            f"</rect>"
        )
        cursor_x += seg_w

        lx = bar_x + idx * 164
        legend.append(
            f"""
    <g class="tel-in" style="animation-delay:{delay + 0.15:.2f}s">
      <circle cx="{lx + 6}" cy="160" r="4.5" fill="{color}" />
      <text x="{lx + 18}" y="164" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12.5" font-weight="600" fill="{THEME['text_primary']}">{html.escape(name)}</text>
      <text x="{lx + 18}" y="182" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" fill="{THEME['text_muted']}">{pct:.1f}%</text>
    </g>"""
        )

    # Bottom 4 stat tiles
    tiles = [
        ("ANNUAL CONTRIBUTIONS", str(stats["contributions"]), THEME["accent_coral"]),
        ("COMMITS", str(stats["commits"]), THEME["accent_cyan"]),
        ("PULL REQUESTS", str(stats["prs"]), THEME["accent_amber"]),
        ("ISSUES OPENED", str(stats["issues"]), "#4b9eff"),
    ]
    tile_w = 232
    tile_gap = 18
    tiles_svg: list[str] = []
    for idx, (label, val, accent) in enumerate(tiles):
        tx = bar_x + idx * (tile_w + tile_gap)
        ty = 212
        delay = round(0.45 + idx * 0.1, 2)
        tiles_svg.append(
            f"""
    <g class="tel-in" style="animation-delay:{delay}s">
      <rect x="{tx}" y="{ty}" width="{tile_w}" height="82" rx="10" fill="{THEME['bg_card_elevated']}" stroke="{THEME['border']}" stroke-width="1" />
      <text x="{tx + 20}" y="{ty + 28}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10" letter-spacing="1.8" fill="{THEME['text_muted']}">{label}</text>
      <text x="{tx + 20}" y="{ty + 62}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="28" font-weight="700" fill="{accent}">{val}</text>
    </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 356" width="100%" height="100%" role="img" aria-label="Live Telemetry and Languages">
  <defs>
    <clipPath id="tel-clip">
      <rect x="1" y="1" width="1098" height="354" rx="18" />
    </clipPath>
    <clipPath id="bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8" />
    </clipPath>
    <style>
      @keyframes telIn {{
        0% {{ opacity: 0; transform: translateY(8px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      .tel-in {{
        opacity: 0;
        animation: telIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
    </style>
  </defs>

  <g clip-path="url(#tel-clip)">
    <rect x="0" y="0" width="1100" height="356" fill="{THEME['bg_card']}" />
    <text x="58" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">LIVE TELEMETRY &amp; LANGUAGES</text>
    <text x="58" y="84" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="25" font-weight="600" fill="{THEME['text_primary']}">Engineering footprint</text>

    <!-- Animated Segmented Language Bar -->
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8" fill="#141926" />
    <g clip-path="url(#bar-clip)">
      {"".join(segments)}
    </g>

    <!-- Language Legend -->
    {"".join(legend)}

    <!-- Stat Tiles -->
    {"".join(tiles_svg)}

    <!-- Focus Strip -->
    <text x="58" y="328" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" fill="{THEME['text_muted']}">FOCUS  //  Climate Smart Agriculture · Offline-First Mobile (NFC) · Fashion Tech · AI for emerging markets</text>
  </g>
  <rect x="1" y="1" width="1098" height="354" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""
    out = ASSETS_DIR / "telemetry-languages.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {out}")
    return out


def generate_all() -> list[Path]:
    return [
        generate_featured_repos(),
        generate_flagship_highlights(),
        generate_telemetry_languages(),
    ]


if __name__ == "__main__":
    generate_all()
