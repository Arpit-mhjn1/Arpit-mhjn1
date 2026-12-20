"""Fetch GitHub contribution calendar and featured repository metadata into JSON."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.request
from pathlib import Path

USERNAME = os.getenv("GITHUB_USERNAME", "Arpit-mhjn1")
ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "data" / "contributions.json"

FEATURED_REPOS = [
    "clear-speak",
    "ai-research-platform",
    "ai-interview-coach",
    "algerian-forest-fire-prediction",
    "edc-event-manager",
    "dropix",
    "News-Application",
    "stock-price-prediction",
    "movie-rating-prediction",
    "Library-Management-System",
    "arpit-portfolio",
]

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def compute_metrics(weeks: list[list[dict]]) -> dict:
    """Derive total, streaks, active days, busiest day, and last-12-months totals."""
    days = [day for week in weeks for day in week]
    days.sort(key=lambda d: d["date"])

    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)

    busiest = max(days, key=lambda d: (d["count"], d["date"])) if days else {"date": "", "count": 0}

    # Longest streak across the window
    longest_streak = 0
    running = 0
    for d in days:
        if d["count"] > 0:
            running += 1
            if running > longest_streak:
                longest_streak = running
        else:
            running = 0

    # Current streak ending today (or yesterday if today has 0 commits yet)
    current_streak = 0
    if days:
        idx = len(days) - 1
        if days[idx]["count"] == 0 and idx > 0 and days[idx - 1]["count"] > 0:
            idx -= 1
        while idx >= 0 and days[idx]["count"] > 0:
            current_streak += 1
            idx -= 1

    # Aggregate into ordered monthly buckets (keep most recent 12 months)
    month_totals: dict[str, int] = {}
    for d in days:
        ym = d["date"][:7]
        month_totals[ym] = month_totals.get(ym, 0) + d["count"]

    ordered_months = sorted(month_totals.keys())[-12:]
    monthly = []
    for ym in ordered_months:
        year, month = map(int, ym.split("-"))
        label = dt.date(year, month, 1).strftime("%b")
        monthly.append({"month": ym, "label": label, "count": month_totals[ym]})

    return {
        "total_contributions": total,
        "active_days": active_days,
        "total_days": len(days),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "busiest_day": {"date": busiest["date"], "count": busiest["count"]},
        "monthly": monthly,
    }


def fetch_via_graphql(token: str) -> tuple[list[list[dict]], dict]:
    """Fetch contribution calendar and featured repo metadata via GitHub GraphQL API."""
    repo_queries = "\n".join(
        f'''repo_{i}: repository(owner: "{USERNAME}", name: "{name}") {{
            name
            stargazerCount
            forkCount
            pushedAt
            primaryLanguage {{ name color }}
            url
        }}'''
        for i, name in enumerate(FEATURED_REPOS)
    )

    query = f"""
    query($login: String!) {{
      user(login: $login) {{
        contributionsCollection {{
          contributionCalendar {{
            totalContributions
            weeks {{
              contributionDays {{
                date
                contributionCount
                contributionLevel
              }}
            }}
          }}
        }}
      }}
      {repo_queries}
    }}
    """

    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Arpit-Profile-Cards",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks: list[list[dict]] = []
    for week in cal["weeks"]:
        weeks.append(
            [
                {
                    "date": day["date"],
                    "count": int(day["contributionCount"]),
                    "level": LEVEL_MAP.get(day["contributionLevel"], 0),
                }
                for day in week["contributionDays"]
            ]
        )

    repos: dict[str, dict] = {}
    for i, name in enumerate(FEATURED_REPOS):
        node = data["data"].get(f"repo_{i}")
        if node:
            lang = node.get("primaryLanguage") or {}
            repos[name] = {
                "stars": int(node.get("stargazerCount", 0)),
                "forks": int(node.get("forkCount", 0)),
                "language": lang.get("name") or "Code",
                "language_color": lang.get("color") or "#22d3ee",
                "pushed_at": node.get("pushedAt", ""),
                "url": node.get("url", f"https://github.com/{USERNAME}/{name}"),
            }

    return weeks, repos


def fetch_via_public_scrape() -> tuple[list[list[dict]], dict]:
    """Fallback scraper using GitHub's public contributions fragment and REST API."""
    req = urllib.request.Request(
        f"https://github.com/users/{USERNAME}/contributions",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read().decode("utf-8", errors="ignore")

    # Map tooltip IDs ("tooltip-...") -> parsed integer contribution count
    tooltip_counts: dict[str, int] = {}
    for tid, text in re.findall(
        r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.DOTALL
    ):
        clean = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
        m = re.match(r"(\d+)\s+contribution", clean)
        tooltip_counts[tid] = int(m.group(1)) if m else 0

    day_entries: dict[str, dict] = {}
    for tag in re.findall(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', page):
        id_m = re.search(r'\bid="([^"]+)"', tag)
        date_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        level_m = re.search(r'data-level="(\d)"', tag)
        if not (date_m and level_m):
            continue
        date_str = date_m.group(1)
        level = int(level_m.group(1))
        count = tooltip_counts.get(id_m.group(1), 0) if id_m else 0
        day_entries[date_str] = {"date": date_str, "count": count, "level": level}

    # Rebuild ordered Sunday->Saturday weeks matching the heatmap grid
    sorted_dates = sorted(day_entries.keys())
    weeks: list[list[dict]] = []
    current_week: list[dict] = []
    for d_str in sorted_dates:
        d_obj = dt.date.fromisoformat(d_str)
        # Python weekday: Mon=0..Sun=6 -> Sunday=0..Saturday=6
        if d_obj.weekday() == 6 and current_week:
            weeks.append(current_week)
            current_week = []
        current_week.append(day_entries[d_str])
    if current_week:
        weeks.append(current_week)

    # Fetch featured repo metadata from REST API
    req_repos = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100",
        headers={"User-Agent": "Arpit-Profile-Cards"},
    )
    with urllib.request.urlopen(req_repos, timeout=20) as resp:
        all_repos = json.loads(resp.read().decode("utf-8"))

    by_name = {r["name"]: r for r in all_repos}
    repos: dict[str, dict] = {}
    for name in FEATURED_REPOS:
        node = by_name.get(name)
        if node:
            repos[name] = {
                "stars": int(node.get("stargazers_count", 0)),
                "forks": int(node.get("forks_count", 0)),
                "language": node.get("language") or "Code",
                "pushed_at": node.get("pushed_at", ""),
                "url": node.get("html_url", f"https://github.com/{USERNAME}/{name}"),
            }

    return weeks, repos


def main() -> None:
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token:
        weeks, repos = fetch_via_graphql(token)
    else:
        weeks, repos = fetch_via_public_scrape()

    metrics = compute_metrics(weeks)
    payload = {
        "username": USERNAME,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        **metrics,
        "weeks": weeks,
        "repos": repos,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {OUT_PATH} | total={payload['total_contributions']} "
        f"streak={payload['current_streak']}d longest={payload['longest_streak']}d "
        f"active={payload['active_days']}d busiest={payload['busiest_day']}"
    )


if __name__ == "__main__":
    main()
