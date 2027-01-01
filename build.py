#!/usr/bin/env python3
"""Build RadioJupiter's poetry site. Requires only Python 3 (standard library)."""

from datetime import date
from html import escape
from pathlib import Path
import json
import math
import random
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / ".generated-pages.json"
RESERVED = {"index", "about", "404"}


def esc(value):
    return escape(str(value), quote=True)


def parse_front_matter(path):
    text = path.read_text(encoding="utf-8-sig")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path.name}: start the file with --- front matter.")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError(f"{path.name}: close the front matter with ---.") from None
    meta = {}
    for number, line in enumerate(lines[1:end], start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{path.name}:{number}: expected key: value.")
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key] = value
    body = "\n".join(lines[end + 1:])
    return meta, body


def stanzas(body):
    # Remove only empty lines surrounding the poem; preserve every character
    # within each line, including trailing spaces.
    lines = body.split("\n")
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    result, current = [], []
    for line in lines:
        if not line.strip():
            if current:
                result.append(current)
                current = []
        else:
            current.append(line)
    if current:
        result.append(current)
    return result


def slugify(value):
    value = value.lower().replace(" ", "-")
    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def load_poems():
    poems = []
    seen = set(RESERVED)
    for path in sorted((ROOT / "poems").iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        if path.name.startswith(("_", ".")):
            continue
        meta, body = parse_front_matter(path)
        if not meta.get("title") or not meta.get("date"):
            raise ValueError(f"{path.name}: both title and date are required.")
        try:
            day = date.fromisoformat(meta["date"])
        except ValueError:
            raise ValueError(f"{path.name}: date must be YYYY-MM-DD.") from None
        parts = stanzas(body)
        if not parts:
            raise ValueError(f"{path.name}: the poem is empty.")
        slug = slugify(meta.get("slug") or path.stem)
        if not slug:
            raise ValueError(f"{path.name}: use a filename with letters or numbers, or set slug.")
        if slug in seen:
            raise ValueError(f"{path.name}: the page name '{slug}' is already used. Set a different slug.")
        seen.add(slug)
        image = meta.get("image", "")
        if image:
            image_path = (ROOT / image).resolve()
            if not image_path.is_relative_to(ROOT) or not image_path.is_file():
                raise ValueError(f"{path.name}: image '{image}' was not found in this repository.")
            if not meta.get("image_alt"):
                raise ValueError(f"{path.name}: add image_alt describing the image.")
            image = image_path.relative_to(ROOT).as_posix()
        poems.append({
            **meta,
            "slug": slug,
            "url": f"{slug}.html",
            "day": day,
            "stanzas": parts,
            "image": image,
        })
    poems.sort(key=lambda p: (-p["day"].toordinal(), p["title"].casefold(), p["slug"]))
    return poems


MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]


def time_tag(poem):
    d = poem["day"]
    return f'<time datetime="{d.isoformat()}">{MONTHS[d.month - 1]} {d.day}, {d.year}</time>'


def star(x, y, size, opacity=1):
    s = size
    return (f'<path transform="translate({x:.2f} {y:.2f})" opacity="{opacity}" '
            f'd="M0 {-s:.2f} Q{s*.13:.2f} {-s*.13:.2f} {s*.72:.2f} 0 '
            f'Q{s*.13:.2f} {s*.13:.2f} 0 {s:.2f} '
            f'Q{-s*.13:.2f} {s*.13:.2f} {-s*.72:.2f} 0 '
            f'Q{-s*.13:.2f} {-s*.13:.2f} 0 {-s:.2f}Z" fill="currentColor"/>')


def celestial_chart():
    rng = random.Random(38)
    # Schematic sky chart; east is to the left, as on a traditional star map.
    stars = {
        "kappa": (377, 221, 3.5),
        "vega": (334, 154, 15),
        "epsilon": (293, 112, 4.5),
        "zeta": (284, 183, 5),
        "delta": (222, 167, 5.5),
        "beta": (238, 280, 6.5),
        "gamma": (173, 263, 7),
        "eta": (154, 131, 4),
        "theta": (145, 184, 3.5),
    }
    links = [
        ("kappa", "vega"), ("vega", "epsilon"), ("vega", "zeta"),
        ("zeta", "delta"), ("delta", "gamma"), ("gamma", "beta"),
        ("beta", "zeta"), ("delta", "eta"), ("eta", "theta"),
    ]
    ticks = []
    for i in range(120):
        a = math.radians(i * 3)
        inner = 211 if i % 10 == 0 else (218 if i % 5 == 0 else 222)
        ticks.append(
            f'M{280+math.cos(a)*inner:.1f} {260+math.sin(a)*inner:.1f}'
            f'L{280+math.cos(a)*226:.1f} {260+math.sin(a)*226:.1f}'
        )
    dots = []
    for _ in range(85):
        a = rng.random() * math.tau
        r = math.sqrt(rng.random()) * 200
        dots.append(
            f'<circle cx="{280+math.cos(a)*r:.1f}" cy="{260+math.sin(a)*r:.1f}" '
            f'r="{rng.uniform(.45, 1.35):.2f}" fill="#e6d8b8" opacity="{rng.uniform(.18,.65):.2f}"/>'
        )
    lines = "".join(
        f'<line x1="{stars[a][0]}" y1="{stars[a][1]}" x2="{stars[b][0]}" y2="{stars[b][1]}"/>'
        for a, b in links
    )
    points = []
    for name, (x, y, size) in stars.items():
        if name == "vega":
            points.append(
                f'<circle cx="{x}" cy="{y}" r="39" fill="url(#vega-glow)"/>'
                f'<g class="vega">{star(x,y,size)}</g>'
                f'<circle cx="{x}" cy="{y}" r="2.5" fill="#fff5d9"/>'
            )
        else:
            points.append(f'<g fill="currentColor">{star(x,y,size,.9)}</g>')
    return f'''<figure class="celestial">
<svg viewBox="0 0 560 520" role="img" aria-labelledby="lyra-title">
<title id="lyra-title">Star chart of the constellation Lyra, with its brightest star, Vega</title>
<defs>
<radialGradient id="chart-fill"><stop offset="0" stop-color="#1c2b40" stop-opacity=".72"/><stop offset=".7" stop-color="#101c2c" stop-opacity=".48"/><stop offset="1" stop-color="#080e18" stop-opacity=".1"/></radialGradient>
<radialGradient id="vega-glow"><stop offset="0" stop-color="#f4d9a4" stop-opacity=".45"/><stop offset=".3" stop-color="#cfad76" stop-opacity=".16"/><stop offset="1" stop-color="#cfad76" stop-opacity="0"/></radialGradient>
<path id="chart-arc" d="M 90,260 A 190,190 0 0,1 470,260"/>
</defs>
<circle cx="280" cy="260" r="239" fill="url(#chart-fill)" stroke="currentColor" stroke-opacity=".3"/>
<circle cx="280" cy="260" r="226" fill="none" stroke="currentColor" stroke-opacity=".55"/>
<circle cx="280" cy="260" r="207" fill="none" stroke="currentColor" stroke-opacity=".3"/>
<path d="{''.join(ticks)}" stroke="currentColor" stroke-opacity=".55" fill="none"/>
<g fill="none" stroke="currentColor" stroke-opacity=".14">
<circle cx="280" cy="260" r="151"/>
<circle cx="280" cy="260" r="87"/>
<ellipse cx="280" cy="260" rx="206" ry="95" transform="rotate(-28 280 260)"/>
<path d="M280 33V487 M53 260H507"/>
</g>
<ellipse cx="280" cy="260" rx="252" ry="165" transform="rotate(32 280 260)" fill="none" stroke="currentColor" stroke-opacity=".23" stroke-dasharray="2 6"/>
{''.join(dots)}
<g stroke="currentColor" stroke-width="1" stroke-opacity=".68" stroke-linecap="round">{lines}</g>
{''.join(points)}
<g font-family="EB Garamond, Georgia, serif" fill="#e8dcc4">
<text x="350" y="148" font-size="23" font-style="italic">Vega</text>

<text x="247" y="303" font-size="16" font-style="italic" opacity=".8">Sheliak</text>
<text x="161" y="287" font-size="16" font-style="italic" text-anchor="end" opacity=".8">Sulafat</text>
<text x="280" y="391" text-anchor="middle" font-size="35" letter-spacing="12" fill="#d9bd8c">LYRA</text>
<text x="280" y="416" text-anchor="middle" font-size="15" font-style="italic" fill="#bfb9ae">the Lyre</text>
</g>
<g fill="currentColor">
{star(280, 20, 7)}{star(280, 500, 5)}{star(40,260,5)}{star(520,260,5)}
</g>
</svg>
<figcaption><span>Fig. I</span><span>Lyra &amp; Vega</span></figcaption>
</figure>'''


def ornament():
    return '''<div class="ornament" aria-hidden="true"><span></span><svg viewBox="0 0 40 20"><path d="M20 1L22.5 7.5 30 10l-7.5 2.5L20 19l-2.5-6.5L10 10l7.5-2.5Z"/><circle cx="4" cy="10" r="1.2"/><circle cx="36" cy="10" r="1.2"/></svg><span></span></div>'''


def sky():
    rng = random.Random(2026)
    circles = []
    for i in range(150):
        x, y = rng.random() * 1440, rng.random() * 1000
        r = rng.choice([.45, .6, .75, .9, 1.1, 1.4])
        cls = ' class="twinkle"' if i % 13 == 0 else ""
        color = rng.choice(["#e9dfc9", "#e9dfc9", "#b8c8dd", "#e4c99d"])
        circles.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" opacity="{rng.uniform(.15,.65):.2f}"{cls}/>'
        )
    return f'''<div class="sky" aria-hidden="true">
<svg viewBox="0 0 1440 1000" preserveAspectRatio="xMidYMid slice" focusable="false">{''.join(circles)}</svg>
<div class="grain"></div>
</div>'''


def picture(poem, priority=False):
    image = Path(poem["image"])
    webp = image.with_suffix(".webp")
    small = image.with_name(image.stem + "-800.webp")
    sources = ""
    if (ROOT / webp).is_file() and image.suffix.lower() != ".webp":
        candidates = []
        if (ROOT / small).is_file():
            candidates.append(f"{esc(small.as_posix())} 800w")
            candidates.append(f"{esc(webp.as_posix())} 1600w")
            srcset = ", ".join(candidates)
            sources = f'<source type="image/webp" srcset="{srcset}" sizes="(max-width: 1280px) 100vw, 1200px">'
        else:
            sources = f'<source type="image/webp" srcset="{esc(webp.as_posix())}">'
    loading = 'fetchpriority="high"' if priority else 'loading="lazy"'
    dims = ' width="1600" height="640"' if image.as_posix() == "assets/images/lampblack.jpg" else ""
    return (f'<picture>{sources}<img src="{esc(image.as_posix())}" '
            f'alt="{esc(poem["image_alt"])}"{dims} {loading} decoding="async"></picture>')


def layout(title, main, active="", description="Poems by RadioJupiter."):
    def nav(href, label, key):
        current = ' aria-current="page"' if active == key else ""
        return f'<a href="{href}"{current}>{label}</a>'
    page_title = "Poems by RadioJupiter" if title == "Poems by RadioJupiter" else f"{title} — Poems by RadioJupiter"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#080d16">
<meta name="description" content="{esc(description)}">
<title>{esc(page_title)}</title>
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/eb-garamond.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<script defer src="assets/site.js"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{sky()}
<header class="site-header">
<div class="header-art" aria-hidden="true"></div>
<div class="header-inner">
<a class="brand" href="index.html" aria-label="Poems by RadioJupiter — home">
<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M5 7Q11 4 16 8 21 4 27 7V26Q21 23 16 27 11 23 5 26Z M16 8V27" fill="none" stroke="currentColor" stroke-width="1"/><path d="M16 0L17 3 20 4 17 5 16 8 15 5 12 4 15 3Z" fill="currentColor"/></svg>
<span>RadioJupiter<span class="brand-sub">Poems</span></span>
</a>
<nav aria-label="Main navigation">{nav("index.html", "Poems", "poems")}{nav("about.html", "About", "about")}</nav>
</div>
</header>
<main id="main">
{main}
</main>
<footer class="site-footer">
<div class="footer-inner">
<span class="footer-name">RadioJupiter</span>
<span>Written beneath the same stars.</span>
<a href="#main">Back to top <span aria-hidden="true">↑</span></a>
</div>
</footer>
</body>
</html>
'''


def render_home(poems):
    entries = []
    for i, p in enumerate(poems, 1):
        first = p["stanzas"][0][0]
        number = f"{i:02d}"
        art = ""
        if p["image"]:
            art = f'<div class="entry-art">{picture(p, priority=(i == 1))}</div>'
        cls = "entry entry-illustrated" if p["image"] else "entry"
        entries.append(f'''<li class="{cls} reveal">
<a class="entry-link" href="{esc(p["url"])}">
{art}
<div class="entry-content">
<span class="entry-number" aria-hidden="true">{number}</span>
<div class="entry-title"><h3>{esc(p["title"])}</h3><p class="entry-first">{esc(first)}</p></div>
<div class="entry-meta">{time_tag(p)}<span class="read-more">Read the poem <span aria-hidden="true">↗</span></span></div>
</div>
</a>
</li>''')
    listing = "\n".join(entries) if entries else '<li class="empty">The first poem is yet to arrive.</li>'
    count = f'{len(poems)} {"poem" if len(poems) == 1 else "poems"}'
    main = f'''<section class="intro" aria-labelledby="home-title">
<div class="intro-copy">
<p class="eyebrow"><span class="small-star" aria-hidden="true">✦</span> A collection of verse</p>
<h1 id="home-title">Poems<br><em>by RadioJupiter</em></h1>
<div class="intro-rule" aria-hidden="true"></div>
<p class="intro-note">Of fading light, wandering thoughts,<br>and the stars that remain.</p>
<a class="text-link" href="collection.html">Enter the collection <span aria-hidden="true">↓</span></a>
</div>
{celestial_chart()}
</section>'''
    collection_main = f'''<section class="collection" id="collection" aria-labelledby="collection-title">
<div class="section-heading">
<h2 id="collection-title">The Collection</h2>
<span class="section-line" aria-hidden="true"></span>
<span class="count">{count}</span>
</div>
<ol class="poem-list">
{listing}
</ol>
</section>'''
    return layout("Poems by RadioJupiter", main, "poems"), layout("The Collection", collection_main, "poems")


def render_poem(poems, i):
    p = poems[i]
    banner = f'<figure class="poem-banner">{picture(p, priority=True)}</figure>' if p["image"] else ""
    body = "\n".join(
        '<p class="stanza reveal">' + "<br>".join(esc(line) for line in stanza) + "</p>"
        for stanza in p["stanzas"]
    )
    glossary = ""
    if p.get("glossary") == "greek":
        glossary = '''<aside class="glossary" aria-label="Glossary">
<span class="glossary-label">A note</span>
<p><i>kalos</i>, beautiful; <i>eidos</i>, form or shape; <i>skopeō</i>, to examine.</p>
</aside>'''
    neighbors = []
    if i > 0:
        prev = poems[i - 1]
        neighbors.append(f'<a href="{esc(prev["url"])}"><span>← Newer poem</span>{esc(prev["title"])}</a>')
    if i < len(poems) - 1:
        nxt = poems[i + 1]
        neighbors.append(f'<a class="next" href="{esc(nxt["url"])}"><span>Older poem →</span>{esc(nxt["title"])}</a>')
    pager = f'<nav class="pager" aria-label="More poems">{"".join(neighbors)}</nav>' if neighbors else ""
    main = f'''<article class="poem">
<div class="poem-heading">
<a class="text-link back" href="collection.html"><span aria-hidden="true">←</span> The collection</a>
<h1>{esc(p["title"])}</h1>
<p class="byline">RadioJupiter <span aria-hidden="true">·</span> {time_tag(p)}</p>
</div>
{banner}
<div class="poem-body">
{ornament()}
<div class="poem-text" id="poem-text">
{body}
</div>
<div class="end-mark" aria-hidden="true">✦</div>
{glossary}
</div>
</article>
<div class="poem-end">
{pager}
<a class="text-link" href="collection.html"><span aria-hidden="true">←</span> Return to the collection</a>
</div>'''
    return layout(p["title"], main, "poems", p["stanzas"][0][0])


def render_about():
    path = ROOT / "about.md"
    text = path.read_text(encoding="utf-8")
    paragraphs = "\n".join(
        '<p class="reveal">' + "<br>".join(esc(line) for line in part) + "</p>"
        for part in stanzas(text)
    )
    main = f'''<section class="about">
<p class="eyebrow"><span class="small-star" aria-hidden="true">✦</span> The writer</p>
<h1>About <em>RadioJupiter</em></h1>
{ornament()}
<div class="about-copy">{paragraphs}</div>
<a class="text-link" href="collection.html"><span aria-hidden="true">←</span> Return to the collection</a>
</section>'''
    return layout("About", main, "about", "About RadioJupiter.")


def build():
    poems = load_poems()
    home_page, collection_page = render_home(poems)
    pages = {"index.html": home_page, "collection.html": collection_page, "about.html": render_about()}
    for i, p in enumerate(poems):
        pages[p["url"]] = render_poem(poems, i)

    previous = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
    for name in pages:
        if name not in {"index.html", "collection.html", "about.html"} and name not in previous and (ROOT / name).exists():
            raise ValueError(f"Refusing to overwrite existing file {name}; choose another slug.")
    for name in previous:
        if (isinstance(name, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.html", name)
                and name not in pages and name not in {"index.html", "about.html"}):
            (ROOT / name).unlink(missing_ok=True)
    for name, content in pages.items():
        (ROOT / name).write_text(content, encoding="utf-8")
    MANIFEST.write_text(json.dumps([p["url"] for p in poems], indent=2) + "\n", encoding="utf-8")
    (ROOT / ".nojekyll").touch()
    print(f"Built {len(poems)} poem(s), home page, and About page.")


if __name__ == "__main__":
    try:
        build()
    except ValueError as error:
        raise SystemExit(f"Build error: {error}")
