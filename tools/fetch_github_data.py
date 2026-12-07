"""Build-time snapshot of public GitHub data for the portfolio's "个人数据" section.

Only uses public, unauthenticated endpoints:
  - https://api.github.com/users/<login>
  - https://api.github.com/users/<login>/repos
  - https://api.github.com/repos/<login>/<repo>/languages   (non-fork repos only)
  - https://github.com/users/<login>/contributions            (public contribution calendar HTML)

Writes data/github-stats.json and data/github-stats.js (the .js copy lets the page
load the snapshot when opened directly from disk via file://).

Usage:  python tools/fetch_github_data.py [login]
Fails loudly (non-zero exit) on any HTTP or parse error; never writes partial data.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "2511367897-cpu"
ROOT = Path(__file__).resolve().parent.parent
CST = timezone(timedelta(hours=8))


def get(url: str, accept: str = "application/vnd.github+json") -> str:
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "portfolio-snapshot"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status != 200:
            raise RuntimeError(f"{url} -> HTTP {resp.status}")
        return resp.read().decode("utf-8")


def main() -> None:
    user = json.loads(get(f"https://api.github.com/users/{LOGIN}"))
    repos = json.loads(get(f"https://api.github.com/users/{LOGIN}/repos?per_page=100&type=owner"))
    if not isinstance(repos, list):
        raise RuntimeError(f"unexpected repos payload: {repos!r}")

    own = [r for r in repos if not r["fork"]]
    forks = [r for r in repos if r["fork"]]

    lang_bytes: Counter[str] = Counter()
    site_repo = f"{LOGIN}.github.io".lower()
    for r in own:
        if r["name"].lower() == site_repo:
            continue  # the portfolio site itself would skew "languages I write projects in"
        langs = json.loads(get(f"https://api.github.com/repos/{LOGIN}/{r['name']}/languages"))
        lang_bytes.update(langs)
    total_bytes = sum(lang_bytes.values())
    languages = [
        {"name": k, "bytes": v, "percent": round(v * 100 / total_bytes, 1)}
        for k, v in lang_bytes.most_common()
    ]

    html = get(f"https://github.com/users/{LOGIN}/contributions", accept="text/html")
    cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*?id="([^"]+)"[^>]*data-level="(\d)"', html)
    if not cells:
        # attribute order differs between page versions; try the other order
        cells = [(d, i, l) for i, d, l in re.findall(
            r'id="([^"]+)"[^>]*?data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)]
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html))
    if len(cells) < 300 or not tips:
        raise RuntimeError(f"contribution calendar parse failed: {len(cells)} cells, {len(tips)} tooltips")
    days = []
    for date, cid, level in sorted(cells):
        tip = tips.get(cid, "")
        m = re.match(r"(\d+) contributions?", tip)
        days.append({"date": date, "count": int(m.group(1)) if m else 0, "level": int(level)})
    total_m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    contrib_total = int(total_m.group(1).replace(",", "")) if total_m else None
    if contrib_total is not None and contrib_total != sum(d["count"] for d in days):
        raise RuntimeError(f"calendar sum {sum(d['count'] for d in days)} != header total {contrib_total}")

    pushed = max(r["pushed_at"] for r in repos)
    data = {
        "login": LOGIN,
        "snapshot_date": datetime.now(CST).strftime("%Y-%m-%d"),
        "snapshot_at": datetime.now(CST).isoformat(timespec="seconds"),
        "name": user.get("name"),
        "created_at": user["created_at"],
        "public_repos": user["public_repos"],
        "own_repos": len(own),
        "fork_repos": len(forks),
        "followers": user["followers"],
        "stars": sum(r["stargazers_count"] for r in own),
        "last_push": pushed,
        "languages": languages,
        "language_note": "按字节统计，来自各非 fork 公开仓库（不含本站仓库）默认分支的 /languages 接口",
        "contributions_last_year": contrib_total,
        "contribution_days": days,
        "repos": [
            {
                "name": r["name"],
                "description": r["description"],
                "language": r["language"],
                "stars": r["stargazers_count"],
                "fork": r["fork"],
                "pushed_at": r["pushed_at"],
                "url": r["html_url"],
            }
            for r in sorted(repos, key=lambda r: r["pushed_at"], reverse=True)
        ],
    }
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    (out / "github-stats.json").write_text(text + "\n", encoding="utf-8")
    (out / "github-stats.js").write_text(f"window.GITHUB_SNAPSHOT = {text};\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k not in ("contribution_days", "repos")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
