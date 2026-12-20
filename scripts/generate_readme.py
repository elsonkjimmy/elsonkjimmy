"""Generate README.md tying together the animated Living Identity SVG suite."""

from __future__ import annotations

from pathlib import Path

from config import (
    BIO_LINE,
    FLAGSHIP_HIGHLIGHTS,
    GITHUB_USERNAME,
    ROLE_LINE,
    SOCIAL_LINKS,
)
from fetch_data import load_profile_data

README_PATH = Path(__file__).resolve().parent.parent / "README.md"


def _build_featured_table(repos: list[dict]) -> str:
    if not repos:
        return ""
    header = "| " + " | ".join(f"[{r['name']}]({r['url']})" for r in repos) + " |"
    sep = "| " + " | ".join(":---" for _ in repos) + " |"
    descs = "| " + " | ".join(r["description"] for r in repos) + " |"
    meta = "| " + " | ".join(f"**{r['language']}** · ⭐ {r['stars']}" for r in repos) + " |"
    return "\n".join([header, sep, descs, meta])


def _build_flagship_table() -> str:
    rows = [
        "| Project | Focus | Summary | Links |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for item in FLAGSHIP_HIGHLIGHTS:
        repo_url = f"https://github.com/{GITHUB_USERNAME}/{item['repo']}"
        links = f"[Code]({repo_url})"
        if item.get("demo"):
            links += f" · [Live]({item['demo']})"
        rows.append(f"| **{item['name']}** | `{item['badge']}` | {item['summary']} | {links} |")
    return "\n".join(rows)


def generate() -> Path:
    data = load_profile_data()
    stats = data["stats"]
    repos = data.get("featured_repos", [])[:4]
    top_langs = ", ".join(f"`{l['name']} {l['percent']}%`" for l in data.get("top_languages", [])[:5])
    socials = " · ".join(f"[{label}]({url})" for label, url in SOCIAL_LINKS)

    content = f"""<p align="center">
  <sub><strong>LIVING IDENTITY · {GITHUB_USERNAME.upper()} · LIVE</strong></sub>
</p>

<p align="center">
  <img src="./assets/hero-identity.svg" alt="{GITHUB_USERNAME} — Living Identity Animated Profile Card" width="100%" />
</p>

<p align="center">
  <strong>{ROLE_LINE}</strong> · <em>on the public internet</em><br />
  <sub>{BIO_LINE}</sub>
</p>

<p align="center">
  {socials}
</p>

---

<p align="center">
  <img src="./assets/project-constellation.svg" alt="Project Constellation — A universe of work" width="100%" />
</p>

<p align="center">
  <img src="./assets/project-launch-sequence.svg" alt="Project Launch Sequence — Where the work went next" width="100%" />
</p>

### Featured Repositories

{_build_featured_table(repos)}

---

### Flagship Highlights

{_build_flagship_table()}

---

### Live Telemetry & Languages

- **Top languages (public repos):** {top_langs}
- **Annual activity:** **{stats['contributions']}** contributions ({stats['commits']} commits · {stats['prs']} PRs · {stats['issues']} issues)
- **Focus:** Climate Smart Agriculture · Offline-First Mobile (NFC) · Fashion Tech · AI for emerging markets

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake.svg" />
    <img alt="GitHub contribution snake animation" src="https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_USERNAME}/output/github-contribution-grid-snake.svg" width="100%" />
  </picture>
</p>

---

<p align="center">
  <sub>Auto-generated daily via GitHub Actions · Self-hosted animated SVGs · Last sync: <code>{data['updated_at']}</code></sub>
</p>
"""

    README_PATH.write_text(content, encoding="utf-8")
    print(f"[ok] Generated {README_PATH}")
    return README_PATH


if __name__ == "__main__":
    generate()
