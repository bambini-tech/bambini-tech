"""Reads the work behind the profile: every commit in every repository the
account owns (or works in through an organization), from GitHub's REST API.

It counts every commit on each default branch, whoever typed it: work done
with a coding assistant is still the owner's work, even though GitHub's own
contribution graph leaves such commits out. Bots (dependabot, actions) are
not counted, nor is this profile repository's own refresh.

Only counts, dates and repository names leave here; commit messages and code
are never read into the profile.
"""
import datetime as dt
import json
import os
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://api.github.com"
HERE = os.path.dirname(os.path.abspath(__file__))


def load_config():
    with open(os.path.join(HERE, "profile.json")) as f:
        return json.load(f)


def _get(path, token):
    """One GET. With USE_GH_CLI=1 it goes through the gh CLI (local testing)."""
    if os.environ.get("USE_GH_CLI"):
        out = subprocess.run(["gh", "api", path.lstrip("/")], capture_output=True, text=True)
        if out.returncode:
            raise RuntimeError(out.stderr.strip()[:200])
        return json.loads(out.stdout or "null")
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-activity", **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        if e.code in (404, 409):  # gone, or an empty repository
            return None
        raise


def _pages(path, token, limit=50):
    sep = "&" if "?" in path else "?"
    for page in range(1, limit + 1):
        batch = _get(f"{path}{sep}per_page=100&page={page}", token)
        if not batch:
            return
        yield from batch
        if len(batch) < 100:
            return


def list_repos(cfg, token):
    owner = cfg["owner"]
    if cfg.get("repos"):  # an explicit list wins (local tests)
        names = cfg["repos"]
    elif token:
        names = [r["full_name"] for r in _pages("/user/repos?affiliation=owner,organization_member&sort=pushed", token)
                 if not r.get("fork")]
    else:  # no token: public repositories only
        names = [r["full_name"] for r in _pages(f"/users/{owner}/repos?type=owner&sort=pushed", token)
                 if not r.get("fork")]
    names += cfg.get("extra_repos", [])
    skip = {f"{owner}/{owner}".lower()} | {n.lower() for n in cfg.get("hide", [])}
    out = []
    for n in names:
        if n.lower() not in skip and n.split("/")[-1].lower() not in skip and n not in out:
            out.append(n)
    return out


def _is_bot(c):
    login = ((c.get("author") or {}).get("login") or "")
    name = ((c.get("commit") or {}).get("author") or {}).get("name") or ""
    return login.endswith("[bot]") or name.endswith("[bot]")


def collect(cfg=None, token=None):
    cfg = cfg or load_config()
    token = token if token is not None else os.environ.get("PROFILE_TOKEN") or os.environ.get("GH_TOKEN")
    tz = ZoneInfo(cfg.get("timezone", "UTC"))
    today = dt.datetime.now(tz).date()
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=371)).strftime("%Y-%m-%dT%H:%M:%SZ")
    per_repo, days = {}, {}
    for full in list_repos(cfg, token):
        stamps = []
        for c in _pages(f"/repos/{full}/commits?since={urllib.parse.quote(since)}", token):
            if _is_bot(c):
                continue
            when = ((c.get("commit") or {}).get("author") or {}).get("date")
            if when:
                stamps.append(dt.datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(tz))
        if not stamps:
            continue
        name = full.split("/")[-1]
        per_repo[name] = {"label": cfg.get("labels", {}).get(name, name), "stamps": stamps}
        for s in stamps:
            days[s.date()] = days.get(s.date(), 0) + 1
    return summarize(per_repo, days, today)


def _streaks(days, today):
    cur, d = 0, today if days.get(today) else today - dt.timedelta(days=1)
    while days.get(d):
        cur += 1
        d -= dt.timedelta(days=1)
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, run)
        prev = d
    return cur, best


def summarize(per_repo, days, today):
    week_start = today - dt.timedelta(days=today.weekday())
    d30 = today - dt.timedelta(days=29)
    year_ago = today - dt.timedelta(days=364)
    cur, best = _streaks(days, today)
    projects = []
    for name, r in per_repo.items():
        ds = [s.date() for s in r["stamps"]]
        last = max(r["stamps"])
        spark = [sum(1 for x in ds if x == d30 + dt.timedelta(days=i)) for i in range(30)]
        projects.append({"name": name, "label": r["label"],
                         "week": sum(1 for x in ds if x >= week_start),
                         "d30": sum(1 for x in ds if x >= d30),
                         "year": sum(1 for x in ds if x >= year_ago),
                         "last": last.isoformat(), "spark": spark})
    projects.sort(key=lambda p: (p["d30"], p["last"]), reverse=True)
    return {
        "today": today.isoformat(),
        "commits_today": days.get(today, 0),
        "commits_week": sum(n for d, n in days.items() if d >= week_start),
        "commits_30d": sum(n for d, n in days.items() if d >= d30),
        "commits_year": sum(n for d, n in days.items() if d >= year_ago),
        "active_days_30d": sum(1 for d, n in days.items() if d >= d30 and n),
        "projects_week": sum(1 for p in projects if p["week"]),
        "projects_30d": sum(1 for p in projects if p["d30"]),
        "streak": cur, "longest_streak": best,
        "projects": projects,
        "days": {d.isoformat(): n for d, n in days.items() if d >= year_ago - dt.timedelta(days=7)},
    }


def sparkline(values):
    bars = "▁▂▃▄▅▆▇█"
    top = max(values) or 1
    return "".join(" " if not v else bars[min(7, int(v / top * 7 + .5))] for v in values)


def ago(iso, today_iso):
    d = dt.date.fromisoformat(iso[:10])
    n = (dt.date.fromisoformat(today_iso) - d).days
    return "today" if n <= 0 else "yesterday" if n == 1 else f"{n} days ago"


if __name__ == "__main__":
    a = collect()
    print(json.dumps({k: v for k, v in a.items() if k != "days"}, indent=1)[:3000])
