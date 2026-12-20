"""Generate README.md tying together the animated Living Identity SVG suite (no raw markdown tables)."""

from __future__ import annotations

from pathlib import Path

from config import FLAGSHIP_HIGHLIGHTS, GITHUB_USERNAME, SOCIAL_LINKS
from fetch_data import load_profile_data

README_PATH = Path(__file__).resolve().parent.parent / "README.md"


def _build_social_badges() -> str:
    """Render sleek dark obsidian pill links using valid HTML anchor + shields.io badges."""
    colors = {
        "Portfolio": "00d8d6",
        "LinkedIn": "38bdf8",
        "X / Twitter": "eef2f7",
        "Instagram": "ff5442",
        "Email": "f5a623",
    }
    pills = []
    for label, url in SOCIAL_LINKS:
        encoded = label.replace(" ", "%20").replace("/", "%2F")
        accent = colors.get(label, "00d8d6")
        pills.append(
            f'<a href="{url}">'
            f'<img src="https://img.shields.io/badge/{encoded}-080a10?style=flat-square&amp;labelColor=080a10&amp;color=0c0f18&amp;logoColor={accent}" alt="{label}" />'
            f"</a>"
        )
    return "\n  ".join(pills)


def _build_quick_links_row(repos: list[dict]) -> str:
    """Clean centered HTML row of clickable repo links (never breaks inside <p>)."""
    links = [f'<a href="{r["url"]}"><strong>{r["name"]}</strong></a>' for r in repos]
    return " &nbsp;&middot;&nbsp; ".join(links)


def _build_flagship_links_row() -> str:
    links = []
    for item in FLAGSHIP_HIGHLIGHTS[:4]:
        url = item.get("demo") or f"https://github.com/{GITHUB_USERNAME}/{item['repo']}"
        links.append(f'<a href="{url}"><strong>{item["name"]}</strong></a>')
    return " &nbsp;&middot;&nbsp; ".join(links)


def generate() -> Path:
    data = load_profile_data()
    repos = data.get("featured_repos", [])[:4]

    content = f"""<p align="center">
  <img src="./assets/hero-identity.svg" alt="{GITHUB_USERNAME} — Living Identity Animated Profile Card" width="100%" />
</p>

<p align="center">
  {_build_social_badges()}
</p>

<br />

<p align="center">
  <img src="./assets/project-constellation.svg" alt="Project Constellation — A universe of work" width="100%" />
</p>

<p align="center">
  <img src="./assets/project-launch-sequence.svg" alt="Project Launch Sequence — Where the work went next" width="100%" />
</p>

<br />

<p align="center">
  <img src="./assets/featured-repos.svg" alt="Featured Repositories" width="100%" />
</p>
<p align="center">
  <sub>{_build_quick_links_row(repos)}</sub>
</p>

<br />

<p align="center">
  <img src="./assets/flagship-highlights.svg" alt="Flagship Highlights" width="100%" />
</p>
<p align="center">
  <sub>{_build_flagship_links_row()}</sub>
</p>

<br />

<p align="center">
  <img src="./assets/telemetry-languages.svg" alt="Live Telemetry and Languages" width="100%" />
</p>

<br />

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake.svg" />
    <img alt="GitHub contribution snake animation" src="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <sub>Auto-synced daily via GitHub Actions &middot; 100% self-hosted animated SVGs &middot; Last update: <code>{data['updated_at']}</code></sub>
</p>
"""

    README_PATH.write_text(content, encoding="utf-8")
    print(f"[ok] Generated {README_PATH}")
    return README_PATH


if __name__ == "__main__":
    generate()
