#!/usr/bin/env python3
"""Builds the pages in docs/ from settings.json and reviews.json."""
import json
import pathlib
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "docs"
S = json.loads((ROOT / "settings.json").read_text())
REVIEWS = json.loads((ROOT / "reviews.json").read_text())
DIMS = json.loads((ROOT / "tools/dims.json").read_text())
SOURCES = {"google": "Google", "facebook": "Facebook", "marketplace": "Marketplace"}
TEL = "".join(c for c in S["phone"] if c.isdigit())
# Leave "phone" empty in settings.json to hide it everywhere.
PHONE = f'<a href="tel:+1{TEL}">{escape(S["phone"])}</a>' if TEL else ""

ICONS = {
    "Facebook": '<path fill="currentColor" d="M14 21v-7.5h2.6l.5-3.2H14V8.2c0-.9.5-1.7 1.8-1.7h1.4V3.8S15.9 3.5 14.7 3.5c-2.5 0-4.1 1.5-4.1 4.3v2.5H7.8v3.2h2.8V21z"/>',
    "Instagram": '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="4.5"/>'
                 '<circle cx="12" cy="12" r="3.6"/></g><circle cx="16.6" cy="7.4" r="1.2" fill="currentColor"/>',
    "YouTube": '<path fill="currentColor" fill-rule="evenodd" d="M6 5.5h12a3.5 3.5 0 0 1 3.5 3.5v6a3.5 3.5 0 0 1-3.5 3.5H6A3.5 3.5 0 0 1 2.5 15V9A3.5 3.5 0 0 1 6 5.5zM10 8.8v6.4l5.4-3.2z"/>',
}
# Remove a line from "social" in settings.json to hide that link.
SOCIAL = "".join(
    f'<a href="{escape(url)}" target="_blank" rel="noopener">'
    f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">{ICONS[name]}</svg>{name}</a>'
    for name, url in S["social"].items())
SOCIAL = f'<nav class="social" aria-label="Social media">{SOCIAL}</nav>' if SOCIAL else ""


def photos(cat):
    names = sorted(n for n in DIMS if n.rsplit("-", 1)[0] == cat["photos"])
    return [n for n in names if n not in S["skip_photos"]]


def img(name, alt, small=True, lazy=True, cls=""):
    w, h = DIMS[name]
    load = ' loading="lazy"' if lazy else ""
    klass = f' class="{cls}"' if cls else ""
    return (f'<img{klass} src="/img/work/{name}{"-s" if small else ""}.jpg" '
            f'width="{w}" height="{h}" alt="{escape(alt)}"{load}>')


# Leave "booking" empty in settings.json to hide the notice.
BOOKING = (f'<p class="booking"><strong>{escape(S["booking"])}</strong> {escape(S["booking_note"])}</p>'
           if S["booking"] else "")


# Leave "deposit" empty in settings.json to hide it.
DEPOSIT = f'<p class="deposit">{escape(S["deposit"])}</p>' if S["deposit"] else ""


def price_panel(p):
    """The price box on a category page. Every part of it is optional."""
    if not p:
        return ""
    top = ""
    if p.get("from"):
        what = f'<span>{escape(p["for"])}</span>' if p.get("for") else ""
        top = f'<p class="from"><span>Starting at</span><b>{escape(p["from"])}</b>{what}</p>'
    rows = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in p.get("options", []))
    rows = f"<dl>{rows}</dl>" if rows else ""
    note = f'<p>{escape(p["note"])}</p>' if p.get("note") else ""
    return f'<div class="price">{top}<div class="terms">{rows}{note}{DEPOSIT}</div></div>'


def page(path, title, body, desc=None):
    nav = [("/work/", "Work"), ("/reviews/", "Reviews"), ("/quote/", "Get a quote")]
    links = "".join(
        f'<a href="{h}"{" aria-current=page" if path == h else ""}>{t}</a>' for h, t in nav)
    colors = ";".join(f"--{k}:{v}" for k, v in S["colors"].items())
    full = S["name"] if path == "/" else f"{title} | {S['name']}"
    desc = desc or f"{S['headline']} in {S['place']}."
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="icon" href="/img/icon.png">
<link rel="apple-touch-icon" href="/img/icon.png">
<link rel="stylesheet" href="/style.css">
<style>:root{{{colors}}}</style>
</head>
<body>
<header class="top">
  <a class="brand" href="/"><img src="/img/logo.png" alt="" width="64" height="64"><span>{escape(S['name'])}</span></a>
  <nav>{links}</nav>
</header>
<main>
{body}
</main>
<footer>
  <img src="/img/logo.png" alt="" width="96" height="96" loading="lazy">
  <p><strong>{escape(S['name'])}</strong><br>{escape(S['place'])}</p>
  <p>{PHONE + "<br>" if PHONE else ""}<a href="mailto:{S['email']}">{S['email']}</a></p>
  {SOCIAL}
</footer>
<script src="/site.js"></script>
</body>
</html>
"""
    dest = OUT / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)


def redirect(path, to):
    dest = OUT / path / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={to}">'
                    f'<link rel="canonical" href="{to}"><a href="{to}">This page has moved.</a>\n')


def tiles(cats):
    out = []
    for c in cats:
        start = (c.get("price") or c.get("named", {}).get("price") or {}).get("from")
        start = f"<small>From {escape(start)}</small>" if start else ""
        out.append(f'<a class="tile" href="/{c["slug"]}/">{img(c["cover"], c["title"])}'
                   f'<span>{escape(c["title"])}{start}</span></a>')
    return f'<div class="tiles">{"".join(out)}</div>'


def review(r):
    link = S["links"][r["source"]]
    text = "".join(f"<p>{escape(p)}</p>" for p in r["text"].split("\n"))
    meta = " · ".join(filter(None, [r.get("date"), SOURCES[r["source"]]]))
    reply = (f'<div class="reply"><strong>Reply from Moe</strong><p>{escape(r["reply"])}</p></div>'
             if r["reply"] else "")
    stars = '<div class="stars" aria-label="5 out of 5 stars">★★★★★</div>' if r["source"] == "google" else ""
    return (f'<article class="review" data-source="{r["source"]}">'
            f'<header><span class="initial" aria-hidden="true">{escape(r["name"][0])}</span>'
            f'<div><h3>{escape(r["name"])}</h3><a href="{link}" target="_blank" rel="noopener">{meta} ↗</a></div></header>'
            f'{stars}{text}{reply}</article>')


def badges():
    items = [("google", "5.0 ★", "11 ratings on Google"),
             ("facebook", "100%", "recommend on Facebook (5 reviews)"),
             ("marketplace", "4.9 ★", "101 Marketplace ratings, across everything Moe has sold")]
    return '<div class="badges">' + "".join(
        f'<a href="{S["links"][k]}" target="_blank" rel="noopener"><b>{n}</b><span>{t} ↗</span></a>'
        for k, n, t in items) + "</div>"


def home():
    picks = [next(r for r in REVIEWS if r["name"] == n) for n in S["home_review_names"]]
    body = f"""<section class="hero">
  <div>
    <h1>{escape(S['headline'])}</h1>
    <p>{escape(S['intro'])}</p>
    {BOOKING}
    <p><a class="button" href="/quote/">Get a quote</a> <a class="button plain" href="/work/">See the work</a></p>
  </div>
  {img(S['hero_photo'], 'A glass top shadow box table', small=False, lazy=False)}
</section>
<section><h2>What I build</h2>{tiles(S['categories'])}</section>
<section><h2>What people say</h2>{badges()}
<div class="reviews">{"".join(review(r) for r in picks)}</div>
<p class="center"><a class="button plain" href="/reviews/">Read all reviews</a></p></section>"""
    page("/", S["name"], body)


def work():
    page("/work/", "Work", f"<section><h1>Work</h1>{tiles(S['categories'])}</section>")
    for c in S["categories"]:
        names = photos(c)
        sets = [[n for n in g if n in names] for g in c.get("sets", [])]
        listed = {n for g in sets for n in g}
        sets += [[n] for n in names if n not in listed]
        # A named design gets its own heading; the other pieces go under "Other".
        named = c.get("named")
        sets = list(filter(None, sets))
        if named:
            parts = [(named["title"], named["title"], [g for g in sets if g[0] in named["covers"]]),
                     (f"Other {c['title']}", c["title"], [g for g in sets if g[0] not in named["covers"]])]
        else:
            parts = [("", c["title"], sets)]
        grids = []
        for heading, prefix, groups in parts:
            blocks = []
            for number, group in enumerate(groups, 1):
                label = f"{prefix} {number}"
                cover, rest = group[0], group[1:]
                badge = f'<span class="count">{len(group)} photos</span>' if rest else ""
                tag = S["tags"].get(cover)
                badge += f'<span class="count tag">{escape(tag)}</span>' if tag else ""
                more = "".join(f'<a href="/img/work/{n}.jpg" hidden></a>' for n in rest)
                blocks.append(f'<div class="set" data-label="{escape(label)}">'
                              f'<a href="/img/work/{cover}.jpg" class="shot">{img(cover, label)}{badge}</a>{more}</div>')
            if blocks:
                title = f"<h2>{escape(heading)}</h2>" if heading else ""
                if named and heading == named["title"]:
                    title += price_panel(named.get("price"))
                grids.append(f'{title}<div class="sets">{"".join(blocks)}</div>')
        lines = f'<p>{escape(c["note"])}</p>' if c.get("note") else ""
        lines += price_panel(c.get("price"))
        body = (f'<section><p><a href="/work/">← All work</a></p><h1>{escape(c["title"])}</h1>'
                f'{lines}{"".join(grids)}'
                f'<p class="center"><a class="button" href="/quote/">Ask for one like this</a></p></section>')
        page(f"/{c['slug']}/", c["title"], body)


def reviews():
    body = f"""<section><h1>Reviews</h1>{badges()}
<p class="center"><a class="button" href="/review/">Leave a review</a></p>
<div class="reviews">{"".join(review(r) for r in REVIEWS)}</div></section>"""
    page("/reviews/", "Reviews", body)


def form(subject, fields, button):
    return f"""<form class="card" action="{S['form_url']}" method="POST">
<input type="hidden" name="_subject" value="{subject}">
<input type="text" name="_gotcha" class="trap" tabindex="-1" autocomplete="off">
{fields}
<button class="button" type="submit">{button}</button>
</form>"""


def forms():
    options = "".join(f"<option>{escape(c['title'])}</option>" for c in S["categories"] if c["slug"] != "color-samples")
    colors = next(c for c in S["categories"] if c["slug"] == "color-samples")
    quote = f"""<label>Your name <input name="name" autocomplete="name" required></label>
<label>Email <input type="email" name="email" autocomplete="email" required></label>
<label>Phone (optional) <input type="tel" name="phone" autocomplete="tel"></label>
<label>What would you like? <select name="item">{options}<option>Something else</option></select></label>
<label>Size, wood, color and any other details <textarea name="message" rows="6" required></textarea></label>"""
    page("/quote/", "Get a quote", f"""<section class="narrow"><h1>Get a quote</h1>
<p>Tell me what you have in mind. A rough drawing or idea is enough to start.
Want to pick a finish? <a href="/{colors['slug']}/">See the color samples</a>.</p>
{BOOKING}
{DEPOSIT}
{form("Quote request", quote, "Send request")}
<p class="center">Or {"call " + PHONE if PHONE else f'email <a href="mailto:{S["email"]}">{S["email"]}</a>'}.</p></section>""")

    stars = "".join(f'<option value="{n}">{"★" * n} ({n})</option>' for n in range(5, 0, -1))
    fields = f"""<label>Your first name <input name="name" autocomplete="given-name" required></label>
<label>Email (not shown on the site) <input type="email" name="email" autocomplete="email" required></label>
<label>Rating <select name="rating">{stars}</select></label>
<label>What did I make for you? <input name="item"></label>
<label>Your review <textarea name="review" rows="6" required></textarea></label>"""
    page("/review/", "Leave a review", f"""<section class="narrow"><h1>Leave a review</h1>
<p>Thank you for taking the time. I read each review before it goes on the site.</p>
{form("New website review", fields, "Send review")}</section>""")


home()
work()
reviews()
forms()
redirect("cabinates", "/cabinets/")
redirect("contact", "/quote/")
print("Built", OUT)
