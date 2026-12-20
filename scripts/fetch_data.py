"""Fetch live GitHub profile telemetry via GraphQL (supports GITHUB_TOKEN or gh CLI)."""

from __future__ import annotations

import json
import os
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import CURATED_DESCRIPTIONS, EXCLUDED_REPOS, GITHUB_USERNAME

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "profile.json"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        isPrivate
        createdAt
        pushedAt
        url
        primaryLanguage { name color }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          stargazerCount
          forkCount
          primaryLanguage { name color }
          url
          createdAt
          pushedAt
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""


def _fetch_via_http(token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": GITHUB_USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "elsonkjimmy-living-identity",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_via_gh_cli() -> dict[str, Any]:
    cmd = [
        "gh",
        "api",
        "graphql",
        "-f",
        f"query={GRAPHQL_QUERY}",
        "-F",
        f"login={GITHUB_USERNAME}",
    ]
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def _normalize(raw: dict[str, Any]) -> dict[str, Any]:
    user = raw["data"]["user"]
    all_nodes = user["repositories"]["nodes"]
    public_repos = [r for r in all_nodes if not r.get("isPrivate")]

    # Compute language distribution across public owned repositories
    lang_bytes: dict[str, dict[str, Any]] = {}
    for repo in public_repos:
        for edge in repo.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#94a3b8"
            entry = lang_bytes.setdefault(name, {"size": 0, "color": color})
            entry["size"] += int(edge["size"])

    total_bytes = sum(v["size"] for v in lang_bytes.values()) or 1
    top_languages = [
        {
            "name": name,
            "percent": round(meta["size"] / total_bytes * 100, 1),
            "color": meta["color"],
        }
        for name, meta in sorted(lang_bytes.items(), key=lambda kv: -kv[1]["size"])[:6]
    ]

    # Select top 4 featured repositories (exclude profile repo itself)
    candidates = [r for r in public_repos if r["name"] not in EXCLUDED_REPOS]
    candidates.sort(key=lambda r: (r["stargazerCount"], r["pushedAt"]), reverse=True)
    featured_raw = candidates[:4]

    featured = []
    for r in featured_raw:
        lang = r["primaryLanguage"]["name"] if r.get("primaryLanguage") else "Code"
        color = r["primaryLanguage"]["color"] if r.get("primaryLanguage") else "#94a3b8"
        desc = (r.get("description") or "").strip() or CURATED_DESCRIPTIONS.get(
            r["name"], "Selected public project actively maintained on GitHub."
        )
        featured.append(
            {
                "name": r["name"],
                "description": desc,
                "stars": int(r["stargazerCount"]),
                "forks": int(r["forkCount"]),
                "language": lang,
                "color": color,
                "url": r["url"],
                "created_at": r["createdAt"],
                "pushed_at": r["pushedAt"],
            }
        )

    contrib = user["contributionsCollection"]
    return {
        "login": user["login"],
        "name": user["name"],
        "bio": user["bio"],
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "stats": {
            "public_repos": len(public_repos),
            "total_repos": int(user["repositories"]["totalCount"]),
            "stars": sum(int(r["stargazerCount"]) for r in public_repos),
            "forks": sum(int(r["forkCount"]) for r in public_repos),
            "followers": int(user["followers"]["totalCount"]),
            "following": int(user["following"]["totalCount"]),
            "contributions": int(contrib["contributionCalendar"]["totalContributions"]),
            "commits": int(contrib["totalCommitContributions"]),
            "prs": int(contrib["totalPullRequestContributions"]),
            "issues": int(contrib["totalIssueContributions"]),
            "restricted_contributions": int(contrib["restrictedContributionsCount"]),
        },
        "top_languages": top_languages,
        "featured_repos": featured,
    }


def fetch_and_save() -> dict[str, Any]:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    raw: dict[str, Any] | None = None

    if token:
        try:
            raw = _fetch_via_http(token)
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            print(f"[warn] GraphQL HTTP fetch failed ({exc}); falling back to gh CLI.")

    if raw is None:
        raw = _fetch_via_gh_cli()

    normalized = _normalize(raw)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(normalized, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ok] Saved live profile telemetry to {DATA_PATH}")
    return normalized


def load_profile_data() -> dict[str, Any]:
    if not DATA_PATH.exists():
        return fetch_and_save()
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    fetch_and_save()
