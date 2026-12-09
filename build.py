#!/usr/bin/env python3
"""Builds the animated, monochrome SVGs for the bambini-tech GitHub profile.

Every asset is written twice, once per theme (ink on paper / paper on ink),
so the README can swap them with <picture> and prefers-color-scheme.
Run: python3 build.py   (writes into ./assets)
"""
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")
LOGO_SRC = os.environ.get("DD_LOGO", os.path.join(HERE, "logo-mark.svg"))

THEMES = {
    "dark": {"bg": "#0c0d10", "ink": "#ededec", "edge": "#ededec"},
    "light": {"bg": "#f7f6f3", "ink": "#0c0d10", "edge": "#0c0d10"},
}

SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

LOGO_D = re.search(r'\bd="([^"]+)"', open(LOGO_SRC).read()).group(1)
LOGO_W, LOGO_H = 404.44, 512.0

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def logo(x, y, h, cls="ink"):
    s = h / LOGO_H
    return (f'<path class="{cls}" fill-rule="evenodd" transform="translate({x} {y}) '
            f'scale({s:.5f})" d="{LOGO_D}"/>')


def frame(w, h, t, body, extra_css="", title=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
<clipPath id="card"><rect width="{w}" height="{h}" rx="20"/></clipPath>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{t['ink']}" fill-opacity=".07"/></pattern>
<style>
.bg{{fill:{t['bg']}}}
.ink{{fill:{t['ink']}}}
.sans{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
.o55{{fill-opacity:.55}} .o30{{fill-opacity:.3}} .o14{{fill-opacity:.14}}
.line{{stroke:{t['ink']};fill:none}}
.flow{{stroke:{t['ink']};stroke-opacity:.6;stroke-width:1.4;fill:none;stroke-dasharray:5 90;animation:flow 3.4s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-95}}}}
.pulse{{animation:pulse 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pulse{{0%,100%{{opacity:.35;transform:scale(1)}}50%{{opacity:1;transform:scale(1.5)}}}}
.blink{{animation:blink 1.05s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
{extra_css}
{REDUCED}
</style>
</defs>
<g clip-path="url(#card)">
<rect class="bg" width="{w}" height="{h}"/>
<rect width="{w}" height="{h}" fill="url(#dots)"/>
{body}
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="19.5" fill="none" stroke="{t['edge']}" stroke-opacity=".12"/>
</g>
</svg>
"""


# ---------------------------------------------------------------- holder map
def holder_map(cx, cy, scale, seed, t, label=True):
    """The holder map as an emblem: a token at the centre, wallet clusters
    around it, money flowing along the links."""
    rnd = random.Random(seed)
    out = []
    ring = (f'<g style="transform-origin:{cx}px {cy}px">'
            f'<circle class="line spin1" cx="{cx}" cy="{cy}" r="{58 * scale:.1f}" stroke-opacity=".22" stroke-dasharray="2 9"/>'
            f'<circle class="line spin2" cx="{cx}" cy="{cy}" r="{96 * scale:.1f}" stroke-opacity=".10" stroke-dasharray="50 16"/>'
            f'<circle class="line spin1" cx="{cx}" cy="{cy}" r="{150 * scale:.1f}" stroke-opacity=".06" stroke-dasharray="1 7"/></g>')
    out.append(ring)
    clusters = [(-150, 0.95, 6, 16), (-78, 1.05, 4, 11), (-12, 0.9, 7, 14),
                (52, 1.0, 5, 12), (122, 0.98, 6, 18), (188, 1.04, 3, 9)]
    links, nodes = [], []
    for i, (ang, dist, n, hr) in enumerate(clusters):
        a = math.radians(ang)
        hx = cx + math.cos(a) * 165 * dist * scale
        hy = cy + math.sin(a) * 120 * dist * scale
        links.append(f'<path class="flow" style="animation-delay:-{i * .55:.2f}s" d="M{cx} {cy} L{hx:.1f} {hy:.1f}"/>')
        links.append(f'<path class="line" stroke-opacity=".16" d="M{cx} {cy} L{hx:.1f} {hy:.1f}"/>')
        sats = []
        for k in range(n):
            sa = a + (k - (n - 1) / 2) * 0.62 + rnd.uniform(-.15, .15)
            sd = (34 + rnd.uniform(0, 22)) * scale
            sx, sy = hx + math.cos(sa) * sd, hy + math.sin(sa) * sd
            r = rnd.uniform(2.6, 6.5) * scale
            links.append(f'<path class="line" stroke-opacity=".14" d="M{hx:.1f} {hy:.1f} L{sx:.1f} {sy:.1f}"/>')
            dur = rnd.uniform(5, 9)
            sats.append(f'<circle class="ink float" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s" '
                        f'cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill-opacity="{rnd.choice([.3, .55, .55, 1])}"/>')
        nodes.extend(sats)
        nodes.append(f'<circle class="ink" cx="{hx:.1f}" cy="{hy:.1f}" r="{hr * scale:.1f}" fill-opacity=".14"/>')
        nodes.append(f'<circle class="ink" cx="{hx:.1f}" cy="{hy:.1f}" r="{hr * scale * .55:.1f}" fill-opacity=".9"/>')
        nodes.append(f'<circle class="line pulse" style="animation-delay:-{i * .5:.1f}s" cx="{hx:.1f}" cy="{hy:.1f}" r="{hr * scale:.1f}" stroke-opacity=".5"/>')
    out.extend(links)
    out.extend(nodes)
    # the token
    out.append(f'<circle class="ink" cx="{cx}" cy="{cy}" r="{30 * scale:.1f}" fill-opacity=".1"/>')
    out.append(f'<circle class="ink" cx="{cx}" cy="{cy}" r="{20 * scale:.1f}"/>')
    lh = 22 * scale
    out.append(f'<path class="bg" fill-rule="evenodd" transform="translate({cx - lh * LOGO_W / LOGO_H / 2:.1f} {cy - lh / 2:.1f}) scale({lh / LOGO_H:.5f})" d="{LOGO_D}"/>')
    out.append(f'<circle class="line pulse" cx="{cx}" cy="{cy}" r="{30 * scale:.1f}" stroke-opacity=".6"/>')
    if label:
        out.append(f'<g class="mono" font-size="11" letter-spacing="1.5"><circle class="ink pulse" cx="{cx + 118 * scale:.0f}" cy="{cy - 152 * scale:.0f}" r="3"/>'
                   f'<text class="ink o55" x="{cx + 128 * scale:.0f}" y="{cy - 148 * scale:.0f}">HOLDER MAP · LIVE</text></g>')
    return "\n".join(out)


MAP_CSS = """
.spin1{animation:spin 60s linear infinite}
.spin2{animation:spin 90s linear infinite reverse}
@keyframes spin{to{transform:rotate(360deg)}}
.float{animation:float 7s ease-in-out infinite;transform-box:fill-box}
@keyframes float{0%,100%{transform:translate(0,0)}33%{transform:translate(2px,-3px)}66%{transform:translate(-2px,2px)}}
"""


def candles(x0, base, n, w, gap, seed, h=90, cls="o30"):
    """Monochrome candles: rising hollow, falling filled. They grow in one by one."""
    rnd = random.Random(seed)
    price, out = 50.0, []
    lo_all, hi_all = [], []
    series = []
    for i in range(n):
        o = price
        c = o + rnd.gauss(0.9, 5.5)
        hi = max(o, c) + abs(rnd.gauss(0, 2.5))
        lo = min(o, c) - abs(rnd.gauss(0, 2.5))
        series.append((o, c, hi, lo))
        price = c
        lo_all.append(lo)
        hi_all.append(hi)
    mn, mx = min(lo_all), max(hi_all)
    def y(v):
        return base - (v - mn) / (mx - mn) * h
    for i, (o, c, hi, lo) in enumerate(series):
        x = x0 + i * (w + gap)
        mid = x + w / 2
        top, bot = y(max(o, c)), y(min(o, c))
        bh = max(bot - top, 1.5)
        d = f"{i * 0.08:.2f}"
        g = [f'<g class="grow" style="animation-delay:{d}s;transform-origin:{mid:.1f}px {base}px">',
             f'<path class="line" stroke-opacity=".5" d="M{mid:.1f} {y(hi):.1f}V{top:.1f}M{mid:.1f} {top + bh:.1f}V{y(lo):.1f}"/>']
        if c >= o:
            g.append(f'<rect class="line" stroke-opacity=".65" x="{x + .5:.1f}" y="{top:.1f}" width="{w - 1}" height="{bh:.1f}"/>')
        else:
            g.append(f'<rect class="ink" fill-opacity=".55" x="{x:.1f}" y="{top:.1f}" width="{w}" height="{bh:.1f}"/>')
        g.append("</g>")
        out.append("".join(g))
    return f'<g class="{cls}" opacity="{.3 if cls == "o30" else 1}">' + "\n".join(out) + "</g>", series, y


CANDLE_CSS = """
.grow{animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}
@keyframes grow{from{transform:scaleY(0);opacity:0}to{transform:scaleY(1);opacity:1}}
"""


# ---------------------------------------------------------------- typing line
def typer(x, y, phrases, t, size=15, cycle=None):
    """Phrases typed one after another, each in its own window of the cycle."""
    cw = size * 0.6
    n = len(phrases)
    slot = 5.0
    cycle = cycle or slot * n
    css, body = [], []
    for i, p in enumerate(phrases):
        chars = len(p)
        W = chars * cw + 2
        win = 100 / n
        typed = win * 0.55
        css.append(
            f"@keyframes win{i}{{0%,{win - .01:.2f}%{{opacity:1}}{win:.2f}%,100%{{opacity:0}}}}"
            f"@keyframes typ{i}{{0%{{transform:translateX(0);animation-timing-function:steps({chars},end)}}"
            f"{typed:.2f}%,100%{{transform:translateX({W:.1f}px)}}}}"
            f".ph{i}{{opacity:{1 if i == 0 else 0};animation:win{i} {cycle}s linear infinite;animation-delay:-{((n - i) % n) * slot:.0f}s}}"
            f".cv{i}{{transform:translateX({W:.1f}px);animation:typ{i} {cycle}s linear infinite;animation-delay:-{((n - i) % n) * slot:.0f}s}}")
        body.append(
            f'<g class="ph{i}"><text class="ink mono" x="{x}" y="{y}" font-size="{size}">{p}</text>'
            f'<g class="cv{i}"><rect class="bg" x="{x}" y="{y - size - 2}" width="{W + 40:.0f}" height="{size + 8}"/>'
            f'<rect class="ink" x="{x}" y="{y - size - 2}" width="{W + 40:.0f}" height="{size + 8}" fill-opacity=".05"/>'
            f'<rect class="ink blink" x="{x + 1}" y="{y - size + 2}" width="{cw:.1f}" height="{size + 1}" fill-opacity=".8"/></g></g>')
    return "\n".join(body), "\n".join(css)


# ---------------------------------------------------------------- marquee
def marquee(y, text, t, L=1500, dur=45, size=12):
    css = f".mq{{animation:mq {dur}s linear infinite}}@keyframes mq{{to{{transform:translateX(-{L}px)}}}}"
    one = lambda x: (f'<text class="ink o55 mono" x="{x}" y="{y}" font-size="{size}" letter-spacing="3" '
                     f'textLength="{L - 40}" lengthAdjust="spacing">{text}</text>')
    return f'<g class="mq">{one(20)}{one(L + 20)}</g>', css




# ================================================================ live data
# Everything below the fold that says how much and how recently comes from the
# public mirror, so a daily run keeps the profile current on its own.
MIRROR = "https://raw.githubusercontent.com/bambini-tech/digitaldon-public/main/"
LABEL = {"bot": "bot", "webapp": "analyzer", "website": "site", "widget": "widget",
         "dido": "dido", "dido-backend": "dido backend"}


def fetch(path):
    import urllib.request
    with urllib.request.urlopen(MIRROR + path, timeout=20) as r:
        return r.read().decode("utf-8")


PRODUCTS = {  # component key in the public mirror -> (name, link)
    "dido": ("DiDo", "https://dido.surf"),
    "bot": ("Telegram bot", "https://t.me/DigitalDonAnalyzeBot"),
    "webapp": ("Web Analyzer", "https://analyzer.digitaldon.net"),
    "widget": ("Widget", "https://widget.digitaldon.net/demo"),
    "website": ("Website", "https://digitaldon.net"),
    "dido-backend": ("DiDo backend", "https://dido.surf"),
}


def live_data():
    """Everything the profile counts, read from the public mirror. None when the
    mirror cannot be read: the caller then keeps what the profile shows now."""
    import datetime as dt
    import json
    try:
        comps = json.loads(fetch("versions.json"))["components"]
        per, dates, log = {}, [], []
        for key in comps:
            md = fetch(f"changelog/{key}.md")
            secs = re.split(r"^## \[", md, flags=re.M)[1:]
            cdates = []
            for sec in secs:
                m = re.match(r"([^\]]+)\] - (\d{4}-\d{2}(?:-\d{2})?)", sec)
                if not m:
                    continue
                ver, date = m.group(1), m.group(2)
                if len(date) == 7:
                    date += "-01"
                cdates.append(date)
                bullet = re.search(r"^- (.+(?:\n  .+)*)", sec, flags=re.M)
                note = re.sub(r"\s+", " ", bullet.group(1)).strip() if bullet else ""
                note = re.sub(r"[`*_]", "", note)
                if note and not note.lower().startswith("internal"):
                    log.append((key, ver, date, note))
            per[key] = {"version": comps[key]["version"], "count": len(secs),
                        "first": min(cdates), "last": max(cdates)}
            dates.extend(cdates)
        log.sort(key=lambda e: e[2], reverse=True)
        today = dt.date.today()
        days = {dt.date.fromisoformat(d) for d in dates}
        streak, day = 0, today if today in days else today - dt.timedelta(days=1)
        while day in days:
            streak += 1
            day -= dt.timedelta(days=1)
        cutoff = (today - dt.timedelta(days=30)).isoformat()
        data = {"releases": len(dates), "first": min(dates), "last": max(dates),
                "releases_30d": sum(1 for d in dates if d > cutoff),
                "ship_days_30d": len({d for d in dates if d > cutoff}),
                "streak": streak, "per": per, "log": log[:14],
                "dido_version": per["dido"]["version"], "dido_releases": per["dido"]["count"],
                "dido_first": per["dido"]["first"], "activity": None}
        try:  # commit counts, once the mirror publishes them
            data["activity"] = json.loads(fetch("activity.json"))
        except Exception:
            pass
        return data
    except Exception as e:
        print("mirror unreachable, keeping the current profile:", e)
        return None


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clip(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip(" ,.;:") + "…"


def months_since(d):
    import datetime as dt
    a = dt.date.fromisoformat(d)
    b = dt.date.today()
    return max(1, (b.year - a.year) * 12 + b.month - a.month - (1 if b.day < a.day else 0))


def weeks_since(d):
    import datetime as dt
    return max(1, (dt.date.today() - dt.date.fromisoformat(d)).days // 7)


def short_date(d):
    import datetime as dt
    x = dt.date.fromisoformat(d)
    return x.strftime("%b ").lower() + str(x.day)


def month_name(d):
    import datetime as dt
    return dt.date.fromisoformat(d).strftime("%B %Y").lower()


# ================================================================ header: about me
WHAT_I_BUILD = ["ANALYSIS ENGINES", "HOLDER MAPS", "TRADING TERMINALS", "TELEGRAM BOTS",
                "MCP SERVERS", "EMBEDDABLE WIDGETS", "ON-CHAIN DATA PIPELINES", "TEN CHAINS"]


def ship_log(x, y, w, h, data, t):
    row = 54
    entries = data["log"]
    n = len(entries)
    rows = []
    for k in range(2):  # the list twice, so the scroll loops without a seam
        for i, (comp, ver, date, note) in enumerate(entries):
            yy = y + 74 + (k * n + i) * row
            rows.append(
                f'<circle class="ink" cx="{x + 22}" cy="{yy - 5}" r="3.5" fill-opacity="{1 if comp == "dido" else .55}"/>'
                f'<text class="ink mono" x="{x + 40}" y="{yy}" font-size="13" font-weight="700">{LABEL.get(comp, comp)}'
                f'<tspan class="o55" font-weight="400"> v{esc(ver)}</tspan></text>'
                f'<text class="ink o30 mono" x="{x + w - 22}" y="{yy}" font-size="12" text-anchor="end">{short_date(date)}</text>'
                f'<text class="ink o55 sans" x="{x + 40}" y="{yy + 20}" font-size="13.5">{esc(clip(note, 56))}</text>')
    dist = n * row
    css = f".feed{{animation:feed {n * 3.4:.0f}s linear infinite}}@keyframes feed{{to{{transform:translateY(-{dist}px)}}}}"
    body = [
        f'<rect class="ink" x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill-opacity=".035"/>',
        f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="{t["ink"]}" stroke-opacity=".14"/>',
        f'<clipPath id="feedclip"><rect x="{x}" y="{y + 48}" width="{w}" height="{h - 49}" rx="0"/></clipPath>',
        f'<g clip-path="url(#feedclip)"><path class="line" stroke-opacity=".12" d="M{x + 22} {y + 40}V{y + h}"/>'
        f'<g class="feed">{"".join(rows)}</g></g>',
        f'<linearGradient id="ftop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="fbot" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient>',
        f'<rect x="{x + 1}" y="{y + 48}" width="{w - 2}" height="46" fill="url(#ftop)"/>',
        f'<rect x="{x + 1}" y="{y + h - 50}" width="{w - 2}" height="49" fill="url(#fbot)"/>',
        f'<path class="line" stroke-opacity=".12" d="M{x} {y + 48}H{x + w}"/>',
        f'<g class="mono" font-size="11" letter-spacing="2"><circle class="ink pulse" cx="{x + 22}" cy="{y + 24}" r="3.5"/>'
        f'<text class="ink" x="{x + 36}" y="{y + 28}">SHIP LOG</text>'
        f'<text class="ink o30" x="{x + w - 20}" y="{y + 28}" text-anchor="end" letter-spacing="1">LIVE FROM THE CHANGELOGS</text></g>',
    ]
    return "\n".join(body), css


def work_log(x, y, w, h, act, t):
    """One row per project worked on in the last 30 days: commits this week,
    a bar per day, and when it was last touched."""
    import activity as A
    rows = []
    projects = [p for p in act["projects"] if p["d30"]][:3]
    top = max([max(p["spark"]) for p in projects] + [1])
    for i, p in enumerate(projects):
        yy = y + 84 + i * 54
        rows.append(f'<text class="ink mono" x="{x + 22}" y="{yy}" font-size="13" font-weight="700">{esc(p["label"])}</text>'
                    f'<text class="ink o55 mono" x="{x + w - 22}" y="{yy}" font-size="12" text-anchor="end">'
                    f'{p["week"]} this week · {A.ago(p["last"], act["today"])}</text>')
        bw = (w - 44) / 30
        for k, v in enumerate(p["spark"]):
            bh = 2 if not v else 3 + 15 * v / top
            rows.append(f'<rect class="ink bar{i}" style="animation-delay:{k * .025 + i * .1:.2f}s" x="{x + 22 + k * bw:.1f}" y="{yy + 26 - bh:.1f}" '
                        f'width="{bw - 3:.1f}" height="{bh:.1f}" rx="1" fill-opacity="{.14 if not v else (1 if k == 29 else .55)}"/>')
    css = (".wl rect{transform-box:fill-box;transform-origin:bottom;animation:barup .7s cubic-bezier(.2,.7,.2,1) both}"
           "@keyframes barup{from{transform:scaleY(0)}to{transform:scaleY(1)}}")
    body = [
        f'<rect class="ink" x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill-opacity=".035"/>',
        f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="{t["ink"]}" stroke-opacity=".14"/>',
        f'<path class="line" stroke-opacity=".12" d="M{x} {y + 48}H{x + w}"/>',
        f'<g class="mono" font-size="11" letter-spacing="2"><circle class="ink pulse" cx="{x + 22}" cy="{y + 24}" r="3.5"/>'
        f'<text class="ink" x="{x + 36}" y="{y + 28}">WORK LOG</text>'
        f'<text class="ink o30" x="{x + w - 20}" y="{y + 28}" text-anchor="end" letter-spacing="1">EVERY COMMIT · LAST 30 DAYS</text></g>',
        f'<g class="wl">{"".join(rows)}</g>',
        f'<path class="line" stroke-opacity=".12" d="M{x} {y + h - 92}H{x + w}"/>',
    ]
    cells = [(f"{act['commits_week']:,}", "THIS WEEK"), (str(act["commits_today"]), "TODAY"),
             (str(act["streak"]), "DAY STREAK"), (f"{act['active_days_30d']}/30", "DAYS ACTIVE")]
    cw = w / len(cells)
    for i, (num, label) in enumerate(cells):
        cx = x + cw * i + cw / 2
        body.append(f'<g class="rise" style="animation-delay:{.3 + i * .1:.1f}s">'
                    f'<text class="ink sans" x="{cx:.0f}" y="{y + h - 42}" font-size="28" font-weight="700" letter-spacing="-1" text-anchor="middle">{num}</text>'
                    f'<text class="ink o55 mono" x="{cx:.0f}" y="{y + h - 20}" font-size="10" letter-spacing="1.5" text-anchor="middle">{label}</text></g>')
    return "\n".join(body), css


def header(t, data, act):
    W, H = 1200, 470
    body = []
    body.append(f'<radialGradient id="glow" cx="900" cy="210" r="320" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{t["ink"]}" stop-opacity=".07"/><stop offset="1" stop-color="{t["ink"]}" stop-opacity="0"/></radialGradient>'
                f'<rect width="{W}" height="{H}" fill="url(#glow)"/>')
    tag = f"BUILDING IN PUBLIC · {act['streak']}-DAY STREAK" if act and act["streak"] > 1 else "BUILDING IN PUBLIC"
    body.append(f'<g class="rise"><g class="mono" font-size="11" letter-spacing="2.4"><circle class="ink pulse" cx="76" cy="70" r="3.5"/>'
                f'<text class="ink o55" x="90" y="74">{tag}</text></g></g>')
    body.append(f'<g class="rise" style="animation-delay:.1s"><text class="ink sans" x="68" y="150" font-size="64" font-weight="700" letter-spacing="-2.6">bambini-tech</text></g>')
    body.append(f'<g class="rise" style="animation-delay:.2s"><text class="ink sans" x="70" y="200" font-size="30" font-weight="650" letter-spacing="-.8">I build on-chain products</text></g>')
    body.append(f'<g class="rise" style="animation-delay:.3s"><text class="ink o30 sans" x="70" y="240" font-size="30" font-weight="650" letter-spacing="-.8">for people who trade.</text></g>')
    if act and act["commits_week"]:
        top = next((p for p in act["projects"] if p["week"]), None)
        n = act["projects_week"]
        line1 = f"This week: {act['commits_week']:,} commits across {n} project{'s' if n != 1 else ''}."
        line2 = (f"{'All' if n == 1 else 'Most'} of it went into {top['label']}.") if top else ""
    else:
        line1, line2 = "Data pipelines, analysis engines, holder maps,", "bots and trading interfaces."
    body.append(f'<g class="rise" style="animation-delay:.4s"><text class="ink o55 sans" font-size="17">'
                f'<tspan x="72" y="290">{esc(line1)}</tspan><tspan x="72" y="315">{esc(line2)}</tspan></text></g>')
    phrases = ["whoami"]
    if act:
        phrases.append(f"git log --since=monday | wc -l   # {act['commits_week']}")
    phrases.append("open https://dido.surf")
    tb, tcss = typer(104, 371, phrases, t)
    body.append(f'<rect class="ink" x="72" y="347" width="420" height="36" rx="10" fill-opacity=".05"/>'
                f'<rect x="72.5" y="347.5" width="419" height="35" rx="9.5" fill="none" stroke="{t["ink"]}" stroke-opacity=".14"/>'
                f'<text class="ink o30 mono" x="86" y="371" font-size="15">›</text>')
    body.append(f'<clipPath id="tbox"><rect x="73" y="348" width="418" height="34" rx="9"/></clipPath><g clip-path="url(#tbox)">{tb}</g>')
    if act and any(p["d30"] for p in act["projects"]):
        log, lcss = work_log(650, 40, 480, 352, act, t)
    else:
        log, lcss = ship_log(650, 40, 480, 352, data, t)
    body.append(log)
    body.append(f'<path class="line" stroke-opacity=".1" d="M0 {H - 46}H{W}"/>')
    mq, mcss = marquee(H - 18, "   ·   ".join(WHAT_I_BUILD) + "   ·", t, L=1700)
    body.append(mq)
    return frame(W, H, t, "\n".join(body), tcss + lcss + mcss,
                 "bambini-tech: I build on-chain products for people who trade.")


# ================================================================ activity heatmap
def heatmap(t, act):
    import datetime as dt
    W, H = 1200, 290
    today = dt.date.fromisoformat(act["today"])
    start = today - dt.timedelta(days=today.weekday() + 52 * 7)
    days = {dt.date.fromisoformat(k): v for k, v in act["days"].items()}
    vals = sorted(v for d, v in days.items() if d >= start and v)
    q = [vals[int(len(vals) * f)] if vals else 1 for f in (.25, .5, .75)]
    def level(v):
        return 0 if not v else 1 if v <= q[0] else 2 if v <= q[1] else 3 if v <= q[2] else 4
    op = [.07, .25, .45, .7, 1]
    cell, gap, x0, y0 = 16, 4, 72, 96
    b = [f'<g class="mono" font-size="11" letter-spacing="2"><circle class="ink pulse" cx="76" cy="44" r="3.5"/>'
         f'<text class="ink" x="90" y="48">ACTIVITY</text>'
         f'<text class="ink o30" x="186" y="48" letter-spacing="1">EVERY COMMIT, EVERY PROJECT · LAST 12 MONTHS</text></g>',
         f'<text class="ink sans" x="{W - 72}" y="50" font-size="22" font-weight="700" text-anchor="end" letter-spacing="-.5">'
         f'{act["commits_year"]:,} <tspan class="o55" font-size="15" font-weight="500">commits</tspan></text>']
    last_month = None
    for col in range(53):
        wk = start + dt.timedelta(days=col * 7)
        if wk.month != last_month and wk.day <= 7:
            b.append(f'<text class="ink o30 mono" x="{x0 + col * (cell + gap)}" y="{y0 - 10}" font-size="10.5" letter-spacing="1">{wk.strftime("%b").lower()}</text>')
            last_month = wk.month
        cells = []
        for row in range(7):
            d = wk + dt.timedelta(days=row)
            if d > today:
                continue
            v = days.get(d, 0)
            cls = "ink pulse" if d == today else "ink"
            cells.append(f'<rect class="{cls}" x="{x0 + col * (cell + gap)}" y="{y0 + row * (cell + gap)}" width="{cell}" height="{cell}" rx="3.5" fill-opacity="{op[level(v)]}"/>')
        b.append(f'<g class="col" style="animation-delay:{col * .018:.2f}s">{"".join(cells)}</g>')
    ly = y0 + 7 * (cell + gap) + 26
    b.append(f'<text class="ink o30 mono" x="{x0}" y="{ly}" font-size="10.5" letter-spacing="1">LESS</text>')
    for i, o in enumerate(op):
        b.append(f'<rect class="ink" x="{x0 + 44 + i * 18}" y="{ly - 11}" width="13" height="13" rx="3" fill-opacity="{o}"/>')
    b.append(f'<text class="ink o30 mono" x="{x0 + 44 + 5 * 18 + 6}" y="{ly}" font-size="10.5" letter-spacing="1">MORE</text>')
    b.append(f'<text class="ink o55 mono" x="{W - 72}" y="{ly}" font-size="11.5" text-anchor="end" letter-spacing="1">'
             f'STREAK {act["streak"]} DAYS · LONGEST {act["longest_streak"]} · {act["active_days_30d"]}/30 DAYS ACTIVE</text>')
    css = ".col{animation:colin .5s ease-out both}@keyframes colin{from{opacity:0}to{opacity:1}}"
    return frame(W, H, t, "\n".join(b), css,
                 f"{act['commits_year']} commits in the last 12 months, current streak {act['streak']} days.")


# ================================================================ DiDo: the focus
def dido(t, data):
    W, H = 1200, 400
    b = []
    b.append(f'<radialGradient id="dglow" cx="880" cy="200" r="340" gradientUnits="userSpaceOnUse">'
             f'<stop offset="0" stop-color="{t["ink"]}" stop-opacity=".07"/><stop offset="1" stop-color="{t["ink"]}" stop-opacity="0"/></radialGradient>'
             f'<rect width="{W}" height="{H}" fill="url(#dglow)"/>')
    b.append(f'<g class="mono" font-size="11" letter-spacing="2"><circle class="ink pulse" cx="78" cy="70" r="3.5"/>'
             f'<text class="ink o55" x="92" y="74">NOW SHIPPING · v{data["dido_version"]}</text></g>')
    b.append(f'<text class="ink sans" x="68" y="150" font-size="78" font-weight="700" letter-spacing="-3">DiDo</text>')
    b.append(f'<text class="ink sans" x="72" y="194" font-size="26" font-weight="650" letter-spacing="-.5">Discover. Analyze. Trade.</text>')
    b.append(f'<text class="ink o55 sans" font-size="16"><tspan x="72" y="232">The trading terminal I am building. The holder map is</tspan>'
             f'<tspan x="72" y="255">the ground, and the chart, the security strip and your</tspan><tspan x="72" y="278">trades sit right on top of it. One surface.</tspan></text>')
    b.append(f'<rect class="ink" x="72" y="310" width="208" height="46" rx="23"/>'
             f'<text class="bg sans" x="100" y="339" font-size="17" font-weight="700">dido.surf  →</text>'
             f'<text class="ink o30 mono" font-size="11.5" letter-spacing="1"><tspan x="300" y="329">{data["dido_releases"]} RELEASES IN {weeks_since(data["dido_first"])} WEEKS</tspan>'
             f'<tspan x="300" y="347">BETA OPEN TO $DON HOLDERS</tspan></text>')
    x0, y0, w, h = 600, 34, 568, 332
    b.append(f'<clipPath id="win"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="14"/></clipPath>')
    b.append(f'<g clip-path="url(#win)"><rect class="bg" x="{x0}" y="{y0}" width="{w}" height="{h}"/><rect class="ink" x="{x0}" y="{y0}" width="{w}" height="{h}" fill-opacity=".03"/>')
    b.append(f'<g opacity=".45">{holder_map(x0 + w / 2, y0 + 185, .9, 23, t, label=False)}</g>')
    cs, _, _ = candles(x0 + 26, y0 + 280, 34, 8, 5.5, 5, h=170, cls="o100")
    b.append(f'<g opacity=".9">{cs}</g>')
    for lv, name in ((0.84, "TP 2"), (0.63, "TP 1"), (0.22, "ENTRY")):
        yy = y0 + 280 - lv * 170
        b.append(f'<path class="line" stroke-opacity=".35" stroke-dasharray="3 5" d="M{x0 + 20} {yy:.1f}H{x0 + w - 70}"/>'
                 f'<text class="ink o55 mono" x="{x0 + w - 62}" y="{yy + 4:.1f}" font-size="10" letter-spacing="1">{name}</text>')
    b.append(f'<rect class="bg" x="{x0}" y="{y0}" width="{w}" height="38" fill-opacity=".85"/>'
             f'<path class="line" stroke-opacity=".12" d="M{x0} {y0 + 38}H{x0 + w}"/>')
    for i in range(3):
        b.append(f'<circle class="ink o14" cx="{x0 + 22 + i * 16}" cy="{y0 + 19}" r="4.5"/>')
    cx = x0 + 90
    for c in ["SCORE", "ZONES", "HOLDERS", "SECURITY", "TRADE"]:
        cw_ = len(c) * 6.6 + 22
        b.append(f'<rect class="line" x="{cx}" y="{y0 + 9}" width="{cw_:.0f}" height="20" rx="10" stroke-opacity=".25"/>'
                 f'<text class="ink o55 mono" x="{cx + 11}" y="{y0 + 23}" font-size="10.5" letter-spacing=".8">{c}</text>')
        cx += cw_ + 8
    b.append(f'<rect class="ink" x="{x0 + w - 186}" y="{y0 + h - 50}" width="168" height="34" rx="17"/>'
             f'<text class="bg mono" x="{x0 + w - 166}" y="{y0 + h - 28}" font-size="12" font-weight="700" letter-spacing="1.5">BUY</text>'
             f'<path stroke="{t["bg"]}" stroke-opacity=".35" d="M{x0 + w - 102} {y0 + h - 42}V{y0 + h - 24}"/>'
             f'<text class="bg mono" x="{x0 + w - 86}" y="{y0 + h - 28}" font-size="12" font-weight="700" letter-spacing="1.5">SELL</text>')
    b.append('</g>')
    b.append(f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{t["ink"]}" stroke-opacity=".18"/>')
    return frame(W, H, t, "\n".join(b), MAP_CSS + CANDLE_CSS,
                 "DiDo, the trading terminal: discover, analyze, trade. Live at dido.surf.")


# ================================================================ the rest of DigitalDon
def family(t):
    W, H = 1200, 190
    items = [
        ("Web Analyzer", "any token, in your browser"),
        ("Telegram bot", "/don in any chat or group"),
        ("API + MCP", "the scan for your AI agent"),
        ("Widget", "a scan card on your site"),
    ]
    b = [f'<g class="mono" font-size="11" letter-spacing="2">{logo(40, 28, 18)}'
         f'<text class="ink o55" x="{40 + 18 * LOGO_W / LOGO_H + 10:.0f}" y="42">ALSO IN DIGITALDON · ONE ENGINE, THE SAME SCORE EVERYWHERE</text></g>',
         f'<path class="line" stroke-opacity=".1" d="M0 64H{W}"/>']
    cw = W / 4
    css = (".gauge{stroke-dasharray:132;stroke-dashoffset:132;animation:gauge 6s cubic-bezier(.3,.7,.2,1) infinite}"
           "@keyframes gauge{0%{stroke-dashoffset:132}45%,85%{stroke-dashoffset:24}100%{stroke-dashoffset:132}}"
           ".dot{animation:hop 1.2s ease-in-out infinite;transform-box:fill-box}"
           "@keyframes hop{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-4px);opacity:1}}"
           ".flowv{stroke-dasharray:4 12;animation:fv 1.6s linear infinite}@keyframes fv{to{stroke-dashoffset:-16}}"
           ".card{animation:card 4.5s ease-in-out infinite;transform-box:fill-box}"
           "@keyframes card{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}")
    for i, (name, line) in enumerate(items):
        x = i * cw + 40
        cy = 122
        if i:
            b.append(f'<path class="line" stroke-opacity=".1" d="M{i * cw:.0f} 86V{H - 24}"/>')
        if i == 0:
            b.append(f'<circle class="line" cx="{x + 22}" cy="{cy}" r="21" stroke-opacity=".14" stroke-width="4"/>'
                     f'<circle class="line gauge" cx="{x + 22}" cy="{cy}" r="21" stroke-width="4" stroke-linecap="round" transform="rotate(-90 {x + 22} {cy})"/>')
        elif i == 1:
            b.append(f'<path class="line" stroke-opacity=".5" d="M{x} {cy - 14}q0-8 8-8h30q8 0 8 8v20q0 8-8 8h-20l-10 9v-9q-8 0-8-8z"/>')
            for k in range(3):
                b.append(f'<circle class="ink dot" style="animation-delay:{k * .18:.2f}s" cx="{x + 13 + k * 10}" cy="{cy - 3}" r="3"/>')
        elif i == 2:
            b.append(f'<text class="ink sans" x="{x - 2}" y="{cy + 14}" font-size="40" font-weight="300" fill-opacity=".8">{{</text>'
                     f'<text class="ink sans" x="{x + 34}" y="{cy + 14}" font-size="40" font-weight="300" fill-opacity=".8">}}</text>')
            for k in range(3):
                b.append(f'<path class="line flowv" style="animation-delay:-{k * .4:.1f}s" stroke-width="2" stroke-linecap="round" d="M{x + 17} {cy - 7 + k * 8}H{x + 34 - k * 4}"/>')
        else:
            b.append(f'<rect class="line" x="{x}" y="{cy - 20}" width="46" height="40" rx="7" stroke-opacity=".3"/>'
                     f'<g class="card"><rect class="ink" x="{x + 8}" y="{cy - 8}" width="30" height="20" rx="4"/>'
                     f'<rect class="bg" x="{x + 13}" y="{cy - 3}" width="14" height="3" rx="1.5"/>'
                     f'<rect class="bg" x="{x + 13}" y="{cy + 3}" width="20" height="3" rx="1.5" fill-opacity=".55"/></g>')
        b.append(f'<text class="ink sans" x="{x + 64}" y="{cy - 2}" font-size="18" font-weight="700" letter-spacing="-.3">{esc(name)}</text>'
                 f'<text class="ink o55 sans" x="{x + 64}" y="{cy + 20}" font-size="13">{esc(line)}</text>')
    return frame(W, H, t, "\n".join(b), css,
                 "Also in DigitalDon: Web Analyzer, Telegram bot, API and MCP, Widget.")


# ================================================================ footer
def footer(t):
    W, H = 1200, 150
    b = []
    rnd = random.Random(3)
    pts, v = [], 75.0
    for i in range(61):
        v += rnd.gauss(-.35, 6)
        v = max(30, min(120, v))
        pts.append(f"{i * 20},{v:.1f}")
    d = "M" + " L".join(pts)
    css = (".draw{stroke-dasharray:1800;stroke-dashoffset:1800;animation:draw 9s ease-in-out infinite}"
           "@keyframes draw{0%{stroke-dashoffset:1800}55%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-1800}}")
    b.append(f'<path class="line" stroke-opacity=".08" d="{d}"/>')
    b.append(f'<path class="line draw" stroke-opacity=".5" stroke-width="1.5" d="{d}"/>')
    b.append(f'<text class="ink sans" x="600" y="84" font-size="22" font-weight="700" text-anchor="middle" letter-spacing="-.5">stop guessing. <tspan class="o30">start scoring.</tspan></text>'
             f'<text class="ink o30 mono" x="600" y="114" font-size="11" text-anchor="middle" letter-spacing="2">BAMBINI-TECH · INK ON PAPER · DIDO.SURF</text>')
    return frame(W, H, t, "\n".join(b), css, "stop guessing. start scoring.")


def long_date(d):
    import datetime as dt
    x = dt.date.fromisoformat(d)
    return f"{x.strftime('%b')} {x.day}, {x.year}"


def live_blocks(data, act):
    """The README's text blocks that change with the work."""
    import activity as A
    blocks = {}
    if act:
        top = next((p for p in act["projects"] if p["week"]), None)
        n = act["projects_week"]
        now = (f"**This week:** {act['commits_week']:,} commits across {n} project{'s' if n != 1 else ''}"
               + (f", {'all' if n == 1 else 'most'} of them in **{top['label']}**" if top else "")
               + f". **Today:** {act['commits_today']} so far. **Streak:** {act['streak']} days in a row.")
        blocks["now"] = now
        stats = [(f"{act['commits_year']:,}", "commits, last 12 months"),
                 (f"{act['commits_30d']:,}", "commits, last 30 days"),
                 (f"{act['active_days_30d']}/30", "days active"),
                 (str(act["streak"]), "day streak"),
                 (str(act["longest_streak"]), "longest streak"),
                 (str(act["projects_30d"]), "projects this month")]
        blocks["stats"] = ("<div align=\"center\">\n\n| " + " | ".join(f"**{n}**" for n, _ in stats) + " |\n|"
                           + ":---:|" * len(stats) + "\n| " + " | ".join(l for _, l in stats) + " |\n\n</div>")
        rows = ["| Project | This week | Last 30 days | Every day, last 30 | Last commit |", "|:--|--:|--:|:--|:--|"]
        for p in act["projects"]:  # only projects with a commit in the last 30 days
            if not p["d30"]:
                continue
            rows.append(f"| **{p['label']}** | {p['week']} | {p['d30']} | `{A.sparkline(p['spark'])}` | {A.ago(p['last'], act['today'])} |")
        blocks["projects"] = "\n".join(rows)
    if data:
        blocks["releases"] = (f"**{data['releases']:,} releases** since {month_name(data['first']).title()}, "
                              f"**{data['releases_30d']}** of them in the last 30 days.")
        blocks["dido"] = (f"`v{data['dido_version']}` · **{data['dido_releases']} releases in "
                          f"{weeks_since(data['dido_first'])} weeks** · last shipped "
                          f"**{long_date(data['per']['dido']['last'])}**")
        rows = ["| Product | Version | Releases | Last shipped |", "|:--|:--|--:|:--|"]
        for key, (name, link) in PRODUCTS.items():
            p = data["per"].get(key)
            if not p:
                continue
            cl = f"https://github.com/bambini-tech/digitaldon-public/blob/main/changelog/{key}.md"
            rows.append(f"| [{name}]({link}) | [`v{p['version']}`]({cl}) | {p['count']} | {long_date(p['last'])} |")
        blocks["products"] = "\n".join(rows)
        items = []
        for comp, ver, date, note in data["log"][:6]:
            name = PRODUCTS.get(comp, (comp,))[0]
            items.append(f"- **{name}** `v{ver}` · {short_date(date)}: {clip(note, 110)}")
        blocks["log"] = "\n".join(items)
    return blocks


def write_readme(data, act):
    path = os.path.join(HERE, "README.md")
    text = open(path).read()
    for name, block in live_blocks(data, act).items():
        text = re.sub(rf"(<!-- live:{name} -->).*?(<!-- /live:{name} -->)",
                      lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), text, flags=re.S)
    text = bust_cache(text)
    with open(path, "w") as f:
        f.write(text)


def bust_cache(text):
    """Every graphic's link carries a short hash of its content, so browsers
    and GitHub's image cache fetch a new copy the moment it changes, and an
    unchanged image keeps its link (no commit when nothing moved)."""
    import hashlib

    def tag(m):
        path = os.path.join(HERE, "assets", m.group(1))
        if not os.path.exists(path):
            return m.group(0)
        h = hashlib.sha1(open(path, "rb").read()).hexdigest()[:8]
        return f"assets/{m.group(1)}?v={h}"
    return re.sub(r"assets/([a-z0-9-]+\.svg)(?:\?v=[0-9a-f]+)?", tag, text)


def main():
    import activity
    data = live_data()
    try:
        act = activity.collect()
    except Exception as e:  # keep what the profile shows now rather than show zeros
        print("activity unreadable, keeping the current numbers:", e)
        act = None
    if data is None and act is None:
        return
    os.makedirs(OUT, exist_ok=True)
    jobs = {"family": family, "footer": footer}
    if data:
        jobs["dido"] = lambda t: dido(t, data)
    if data or (act and any(p["d30"] for p in act["projects"])):
        jobs["header"] = lambda t: header(t, data, act)
    if act:
        jobs["activity"] = lambda t: heatmap(t, act)
    for name, fn in jobs.items():
        for th, t in THEMES.items():
            with open(os.path.join(OUT, f"{name}-{th}.svg"), "w") as f:
                f.write(fn(t))
    write_readme(data, act)
    if act:
        print(f"activity: {act['commits_year']} commits/12mo, {act['commits_week']} this week, "
              f"streak {act['streak']}, {len(act['projects'])} projects")
    if data:
        print(f"releases: {data['releases']}, dido v{data['dido_version']}")


if __name__ == "__main__":
    main()
