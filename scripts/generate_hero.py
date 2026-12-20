"""Generate assets/hero-identity.svg — animated Living Identity hero card."""

from __future__ import annotations

import html
import math
from pathlib import Path

from config import (
    DISPLAY_NAME,
    DISPLAY_SUBNAME,
    GITHUB_USERNAME,
    LOCATION_LABEL,
    THEME,
)
from dot_matrix import render_dot_matrix_text
from fetch_data import load_profile_data

OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "hero-identity.svg"


def _is_land_like(lat_deg: float, lon_deg: float) -> bool:
    """Procedural continent-cluster silhouette (Americas, Europe/Africa, Asia) for the dotted globe."""
    # Africa & Europe (centered prominently)
    if -35 <= lat_deg <= 36 and -18 <= lon_deg <= 50:
        if lat_deg < 4 and abs(lon_deg - 24) < (18 + (lat_deg + 35) * 0.2):
            return True
        if 4 <= lat_deg <= 36 and -16 <= lon_deg <= 34:
            return True
    if 36 <= lat_deg <= 68 and -10 <= lon_deg <= 48:
        return True
    # Americas (western hemisphere edge)
    if -50 <= lat_deg <= 65 and -100 <= lon_deg <= -45:
        if math.sin((lat_deg + 20) * 0.08) + math.cos(lon_deg * 0.06) > 0.25:
            return True
    # Asia & Middle East
    if 8 <= lat_deg <= 68 and 48 <= lon_deg <= 125:
        if math.sin(lat_deg * 0.11) + math.cos(lon_deg * 0.07) > -0.35:
            return True
    return False


def _build_dotted_globe(cx: float, cy: float, radius: float) -> str:
    """Generate an orthographic 3D halftone dotted globe with animated pulsing & orbital rings."""
    dots: list[str] = []
    # Rotate view slightly to center Europe/Africa/Atlantic like the reference
    lon_center = math.radians(15.0)
    lat_tilt = math.radians(14.0)

    for lat_deg in range(-78, 82, 6):
        lat = math.radians(lat_deg)
        # Scale longitude step by cosine so dots stay evenly spaced near poles
        step_lon = max(6, int(round(6.5 / max(0.28, math.cos(lat)))))
        for lon_deg in range(-180, 180, step_lon):
            lon = math.radians(lon_deg) - lon_center
            cos_c = math.sin(lat_tilt) * math.sin(lat) + math.cos(lat_tilt) * math.cos(lat) * math.cos(lon)
            if cos_c < 0.02:
                continue

            px = cx + radius * math.cos(lat) * math.sin(lon)
            py = cy - radius * (
                math.cos(lat_tilt) * math.sin(lat) - math.sin(lat_tilt) * math.cos(lat) * math.cos(lon)
            )
            land = _is_land_like(lat_deg, lon_deg)
            depth = min(1.0, max(0.0, cos_c))

            if land:
                # Dual-tone coral + cyan clustering matching the Living Identity globe
                is_cyan = (lon_deg + lat_deg * 0.6) % 28 < 13 and lat_deg < 40
                color = THEME["accent_cyan"] if is_cyan else THEME["accent_coral"]
                r = 1.15 + depth * 1.15
                opacity = 0.25 + depth * 0.68
                cls = "globe-dot-pulse" if (abs(lat_deg + lon_deg) % 41 == 0) else ""
                attr = f' class="{cls}"' if cls else ""
                dots.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.2f}" '
                    f'fill="{color}" fill-opacity="{opacity:.2f}"{attr} />'
                )
            elif (lat_deg + lon_deg) % 12 == 0:
                # Faint ocean wireframe dot
                dots.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="0.8" '
                    f'fill="#56637f" fill-opacity="{0.08 + depth * 0.18:.2f}" />'
                )

    # Highlight Cameroon hub (~4°N, 12°E) with glowing radar ping
    cam_lat = math.radians(4.0)
    cam_lon = math.radians(12.0) - lon_center
    hub_x = cx + radius * math.cos(cam_lat) * math.sin(cam_lon)
    hub_y = cy - radius * (
        math.cos(lat_tilt) * math.sin(cam_lat) - math.sin(lat_tilt) * math.cos(cam_lat) * math.cos(cam_lon)
    )

    return f"""
    <!-- Outer orbital dashed rings -->
    <g class="orbit-spin-slow" style="transform-origin:{cx}px {cy}px">
      <circle cx="{cx}" cy="{cy}" r="{radius + 26}" fill="none" stroke="{THEME['accent_coral']}" stroke-opacity="0.18" stroke-width="1" stroke-dasharray="4 8" />
    </g>
    <g class="orbit-spin-rev" style="transform-origin:{cx}px {cy}px">
      <circle cx="{cx}" cy="{cy}" r="{radius + 46}" fill="none" stroke="{THEME['accent_cyan']}" stroke-opacity="0.12" stroke-width="1" stroke-dasharray="2 12" />
      <circle cx="{cx + radius + 46}" cy="{cy}" r="2.6" fill="{THEME['accent_cyan']}" fill-opacity="0.85" />
    </g>
    <circle cx="{cx}" cy="{cy}" r="{radius + 2}" fill="none" stroke="#2c354c" stroke-opacity="0.55" stroke-width="1" />
    <ellipse cx="{cx}" cy="{cy}" rx="{radius}" ry="{radius * 0.36:.1f}" fill="none" stroke="#ff5442" stroke-opacity="0.14" stroke-width="1" stroke-dasharray="3 6" />
    <ellipse cx="{cx}" cy="{cy}" rx="{radius * 0.56:.1f}" ry="{radius}" fill="none" stroke="#00d8d6" stroke-opacity="0.10" stroke-width="1" stroke-dasharray="3 7" />

    <!-- Soft glowing core behind sphere -->
    <circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#globe-glow)" />

    <!-- Halftone continent dots -->
    <g class="globe-float">
      {"".join(dots)}
    </g>

    <!-- Active Cameroon beacon ping -->
    <circle cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="3.8" fill="{THEME['accent_coral']}" />
    <circle cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="3.8" fill="none" stroke="{THEME['accent_coral']}" stroke-width="1.5">
      <animate attributeName="r" values="4;22" dur="2.6s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.9;0" dur="2.6s" repeatCount="indefinite" />
    </circle>
    <circle cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="3.8" fill="none" stroke="{THEME['accent_cyan']}" stroke-width="1.2">
      <animate attributeName="r" values="4;30" dur="2.6s" begin="1.1s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.7;0" dur="2.6s" begin="1.1s" repeatCount="indefinite" />
    </circle>
    """


def generate() -> Path:
    data = load_profile_data()
    stats = data["stats"]
    top_langs = [l["name"] for l in data.get("top_languages", [])[:4]]
    stack_line = " / ".join(top_langs) if top_langs else "TypeScript / Python / Dart"

    name_svg = render_dot_matrix_text(
        DISPLAY_NAME,
        x_start=62,
        y_start=182,
        cell=5.5,
        gap=1.6,
        letter_spacing=6.5,
        fill_color=THEME["text_primary"],
        accent_color=THEME["accent_cyan"],
        stagger_base=0.20,
        stagger_step=0.045,
    )
    subname_svg = render_dot_matrix_text(
        DISPLAY_SUBNAME,
        x_start=62,
        y_start=254,
        cell=4.2,
        gap=1.3,
        letter_spacing=4.8,
        fill_color=THEME["text_secondary"],
        accent_color=THEME["accent_coral"],
        stagger_base=0.75,
        stagger_step=0.038,
    )

    globe_svg = _build_dotted_globe(cx=852, cy=246, radius=164)

    metrics = [
        ("REPOSITORIES", str(stats["public_repos"])),
        ("STARS", str(stats["stars"])),
        ("CONTRIBUTIONS", str(stats["contributions"])),
        ("FOLLOWERS", str(stats["followers"])),
    ]
    metric_cells: list[str] = []
    col_w = 244
    for i, (label, val) in enumerate(metrics):
        mx = 62 + i * col_w
        delay = round(1.0 + i * 0.12, 2)
        dot_sep = (
            f'<circle cx="{mx + col_w - 28}" cy="488" r="2.8" fill="{THEME["accent_coral"]}" fill-opacity="0.78" class="dot-blink" />'
            if i < len(metrics) - 1
            else ""
        )
        metric_cells.append(
            f"""
    <g class="fade-up" style="animation-delay:{delay}s">
      <text x="{mx}" y="472" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="2.6" fill="{THEME['text_muted']}">{label}</text>
      <text x="{mx}" y="514" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="34" font-weight="600" fill="{THEME['text_primary']}">{val}</text>
    </g>
    {dot_sep}"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 560" width="100%" height="100%" role="img" aria-label="EL SONK JIMMY — Living Identity Profile">
  <defs>
    <pattern id="bg-grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{THEME['grid_line']}" stroke-width="0.9" />
    </pattern>
    <radialGradient id="ambient-left" cx="18%" cy="32%" r="48%">
      <stop offset="0%" stop-color="{THEME['accent_coral']}" stop-opacity="0.09" />
      <stop offset="100%" stop-color="{THEME['bg_card']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="ambient-right" cx="78%" cy="44%" r="42%">
      <stop offset="0%" stop-color="{THEME['accent_cyan']}" stop-opacity="0.08" />
      <stop offset="100%" stop-color="{THEME['bg_card']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="globe-glow" cx="42%" cy="42%" r="58%">
      <stop offset="0%" stop-color="{THEME['accent_cyan']}" stop-opacity="0.14" />
      <stop offset="55%" stop-color="{THEME['accent_coral']}" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="scan-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{THEME['accent_cyan']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{THEME['accent_cyan']}" stop-opacity="0.16" />
      <stop offset="100%" stop-color="{THEME['accent_cyan']}" stop-opacity="0" />
    </linearGradient>
    <clipPath id="card-clip">
      <rect x="1" y="1" width="1098" height="558" rx="18" />
    </clipPath>
    <style>
      @keyframes fadeUp {{
        0% {{ opacity: 0; transform: translateY(10px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes glyphBoot {{
        0% {{ opacity: 0; transform: scale(0.86) translateY(6px); }}
        60% {{ opacity: 1; transform: scale(1.03) translateY(-1px); }}
        100% {{ opacity: 1; transform: scale(1) translateY(0); }}
      }}
      @keyframes scanSweep {{
        0% {{ transform: translateY(-90px); opacity: 0; }}
        15% {{ opacity: 1; }}
        85% {{ opacity: 0.7; }}
        100% {{ transform: translateY(620px); opacity: 0; }}
      }}
      @keyframes orbitSpin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes orbitSpinRev {{
        from {{ transform: rotate(360deg); }}
        to {{ transform: rotate(0deg); }}
      }}
      @keyframes dotPulse {{
        0%, 100% {{ opacity: 0.35; }}
        50% {{ opacity: 1; }}
      }}
      @keyframes floatSoft {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
      }}
      .fade-up {{
        opacity: 0;
        animation: fadeUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .glyph-reveal {{
        opacity: 0;
        transform-box: fill-box;
        transform-origin: center;
        animation: glyphBoot 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .scanline {{
        animation: scanSweep 2.4s ease-out 0.1s 1 forwards;
        opacity: 0;
      }}
      .orbit-spin-slow {{
        animation: orbitSpin 42s linear infinite;
      }}
      .orbit-spin-rev {{
        animation: orbitSpinRev 30s linear infinite;
      }}
      .globe-dot-pulse {{
        animation: dotPulse 3.2s ease-in-out infinite;
      }}
      .globe-float {{
        animation: floatSoft 7s ease-in-out infinite;
      }}
      .dot-blink {{
        animation: dotPulse 2.8s ease-in-out infinite;
      }}
    </style>
  </defs>

  <g clip-path="url(#card-clip)">
    <!-- Base Obsidian Surface -->
    <rect x="0" y="0" width="1100" height="560" fill="{THEME['bg_card']}" />
    <rect x="0" y="0" width="1100" height="560" fill="url(#bg-grid)" />
    <rect x="0" y="0" width="1100" height="560" fill="url(#ambient-left)" />
    <rect x="0" y="0" width="1100" height="560" fill="url(#ambient-right)" />

    <!-- Animated Boot Scanline -->
    <rect class="scanline" x="0" y="0" width="1100" height="68" fill="url(#scan-grad)" />

    <!-- Animated Dotted 3D Globe -->
    {globe_svg}

    <!-- Top Metadata Header -->
    <text x="62" y="54" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="3.2" fill="{THEME['text_muted']}">LIVING IDENTITY  //  ANIMATED TELEMETRY</text>
    <g>
      <circle cx="918" cy="50" r="3.6" fill="{THEME['accent_green']}">
        <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite" />
      </circle>
      <text x="930" y="54" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" letter-spacing="1.4" fill="{THEME['text_muted']}">@{html.escape(GITHUB_USERNAME)}</text>
    </g>

    <!-- Greeting Hook -->
    <text class="fade-up" style="animation-delay:0.08s" x="62" y="144" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="15" font-weight="600" letter-spacing="3.6" fill="{THEME['accent_coral']}">HELLO, WORLD. I'M</text>

    <!-- Staggered Dot-Matrix Display Name -->
    {name_svg}
    {subname_svg}

    <!-- Live Stack & Context -->
    <g class="fade-up" style="animation-delay:1.05s">
      <text x="62" y="346" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="16" font-weight="500" fill="{THEME['text_secondary']}">{html.escape(stack_line)}</text>
      <text x="62" y="376" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13.5" fill="{THEME['text_muted']}">{html.escape(LOCATION_LABEL)}</text>
    </g>

    <!-- Subtle Divider -->
    <line x1="62" y1="430" x2="1038" y2="430" stroke="{THEME['border']}" stroke-width="1" />

    <!-- Bottom KPI Metrics Bar -->
    {"".join(metric_cells)}

    <!-- Corner Signature -->
    <text x="1038" y="538" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" letter-spacing="1.2" fill="#465066">updated {html.escape(data['updated_at'][:10])} · self-hosted svg</text>
  </g>

  <!-- Crisp Outer Border -->
  <rect x="1" y="1" width="1098" height="558" rx="18" fill="none" stroke="{THEME['border']}" stroke-width="1.4" />
</svg>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"[ok] Generated {OUT_PATH}")
    return OUT_PATH


if __name__ == "__main__":
    generate()
