#!/usr/bin/env python3
"""Build the bilingual portfolio (English at the site root, French in /fr/).

Usage (from the repository root):  python3 tools/build.py

Edit the text in  content/en/*.html  and  content/fr/*.html , then run this script.
It wraps each page with the shared header, footer, SEO tags and language switch,
and regenerates sitemap.xml. Do not edit the generated .html files by hand.
"""
import html
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # image sizes are only used to avoid layout shift
    Image = None

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ignacebagre.me"
EMAIL = "ignacebagre446@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/ignace-bagre-213a72291"
YOUTUBE = "https://www.youtube.com/@IgnaceBAGRE-bg"
GITHUB = "https://github.com/ignacebagre446-ops"

PAGES = ["index", "about", "projects", "tiogo", "massili", "deep-learning",
         "skills", "methods", "resources", "services", "contact"]

# which nav item is highlighted for each page
NAV_OF = {"index": "index", "about": "about", "projects": "projects", "tiogo": "projects",
          "massili": "projects", "deep-learning": "projects", "skills": "skills",
          "methods": "skills", "resources": "resources", "services": "services", "contact": "contact"}

UI = {
    "en": {
        "lang": "en", "locale": "en_US", "og": "og-cover.jpg", "other": "fr", "switch": "FR", "switch_title": "Lire en français",
        "skip": "Skip to content",
        "nav": [("index", "Home"), ("about", "About"), ("projects", "Projects"),
                ("skills", "Skills"), ("resources", "Resources"), ("services", "Services"), ("contact", "Contact")],
        "banner": "Open to internships, full-time roles, PhD positions and consulting — worldwide, remote or on-site.",
        "banner_cta": "Get in touch",
        "footer_l": "© 2026 Ignace BAGRE",
        "footer_m": "Geospatial analysis · Remote sensing · Water resources",
        "footer_r": "Ouagadougou, Burkina Faso",
        "site": "Ignace BAGRE",
        "cv_note": "CV (PDF, French)",
    },
    "fr": {
        "lang": "fr", "locale": "fr_FR", "og": "og-cover-fr.jpg", "other": "en", "switch": "EN", "switch_title": "Read in English",
        "skip": "Aller au contenu",
        "nav": [("index", "Accueil"), ("about", "À propos"), ("projects", "Projets"),
                ("skills", "Compétences"), ("resources", "Ressources"), ("services", "Services"), ("contact", "Contact")],
        "banner": "Disponible pour un stage, un emploi, un doctorat ou des missions de conseil — partout dans le monde, à distance ou sur site.",
        "banner_cta": "Me contacter",
        "footer_l": "© 2026 Ignace BAGRE",
        "footer_m": "Analyse géospatiale · Télédétection · Ressources en eau",
        "footer_r": "Ouagadougou, Burkina Faso",
        "site": "Ignace BAGRE",
        "cv_note": "CV (PDF)",
    },
}


def url(lang, slug):
    path = "" if slug == "index" else f"{slug}.html"
    return f"/{path}" if lang == "en" else f"/fr/{path}"


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


_dims = {}


def add_img_attrs(body):
    """Add width/height, lazy loading and async decoding to local images."""
    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="(/img/[^"]+)"', tag)
        if not src:
            return tag
        extra = ""
        if Image and "width=" not in tag:
            p = ROOT / src.group(1).lstrip("/")
            if p not in _dims and p.exists():
                with Image.open(p) as im:
                    _dims[p] = im.size
            if p in _dims:
                extra += f' width="{_dims[p][0]}" height="{_dims[p][1]}"'
        if "loading=" not in tag:
            extra += ' loading="lazy" decoding="async"'
        return tag[:-1].rstrip("/").rstrip() + extra + ">" if tag.endswith("/>") else tag[:-1] + extra + ">"
    return re.sub(r"<img\b[^>]*>", fix, body)


def person_jsonld(lang):
    desc = {
        "en": "Geospatial analyst specialising in remote sensing, GIS and deep learning for water resources and land-cover change in West Africa.",
        "fr": "Géomaticien spécialisé en télédétection, SIG et deep learning pour les ressources en eau et les changements d'occupation du sol en Afrique de l'Ouest.",
    }[lang]
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Ignace Bagré",
        "url": BASE + url(lang, "index"),
        "image": BASE + "/img/photo-profil.jpg",
        "jobTitle": "Geospatial analyst" if lang == "en" else "Géomaticien",
        "description": desc,
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "addressLocality": "Ouagadougou", "addressCountry": "BF"},
        "nationality": {"@type": "Country", "name": "Burkina Faso"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "AFRIGIST, Obafemi Awolowo University"},
            {"@type": "CollegeOrUniversity", "name": "Centre Universitaire de Ziniaré"},
        ],
        "knowsAbout": ["Remote sensing", "GIS", "Land-cover change", "Deep learning", "Spatial databases",
                       "Transboundary water resources"],
        "sameAs": [LINKEDIN, YOUTUBE, GITHUB],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def render(lang, slug, meta, body):
    t = UI[lang]
    other = t["other"]
    title = html.escape(meta["title"], quote=True)
    desc = html.escape(meta["description"], quote=True)
    canon = BASE + url(lang, slug)
    alt_en, alt_fr = BASE + url("en", slug), BASE + url("fr", slug)
    og_title = title
    nav_active = NAV_OF[slug]
    nav = "".join(
        f'<a href="{url(lang, k)}"' + (' aria-current="page"' if k == nav_active else "") + f">{label}</a>"
        for k, label in t["nav"])
    banner = ""
    if meta.get("banner") == "true":
        banner = (f'<div class="banner"><div class="wrap"><span><span class="pulse" aria-hidden="true"></span>'
                  f'{t["banner"]}</span><a href="{url(lang, "contact")}">{t["banner_cta"]} →</a></div></div>')
    jsonld = ""
    if slug == "index":
        jsonld = f'<script type="application/ld+json">\n{person_jsonld(lang)}\n</script>\n'
    coord = f'<div class="wrap coord">{meta["coord"]}</div>' if meta.get("coord") else ""
    body = add_img_attrs(body)
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="fr" href="{alt_fr}">
<link rel="alternate" hreflang="x-default" href="{alt_en}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{t['site']}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/img/{t['og']}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f6f2e8">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Spectral:ital,wght@0,400;0,500;0,600;1,400&display=swap">
<link rel="stylesheet" href="/assets/style.css">
{jsonld}</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="site-header">
  <div class="wrap nav-row">
    <a class="logo" href="{url(lang, 'index')}">IGNACE BAGRE</a>
    <div class="nav-right">
      <nav class="primary" aria-label="Main">{nav}</nav>
      <a class="lang" href="{url(other, slug)}" hreflang="{other}" lang="{other}" title="{t['switch_title']}">{t['switch']}</a>
    </div>
  </div>
  {coord}
</header>
{banner}
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-row">
    <span>{t['footer_l']}</span>
    <span>{t['footer_m']}</span>
    <span>{t['footer_r']} · <a href="mailto:{EMAIL}">{EMAIL}</a></span>
  </div>
</footer>
</body>
</html>
"""


def redirect_stub(target, label):
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8">
<title>{label}</title>
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{BASE}{target}">
<meta name="robots" content="noindex">
</head><body><p><a href="{target}">{label}</a></p></body></html>
"""


# old French URLs that now live under /fr/
OLD_URLS = {
    "projets.html": "/fr/projects.html", "apropos.html": "/fr/about.html",
    "competences.html": "/fr/skills.html", "ressources.html": "/fr/resources.html",
    "statistiques.html": "/fr/methods.html", "communaute.html": "/fr/",
}


def main():
    (ROOT / "fr").mkdir(exist_ok=True)
    problems = []
    for lang in ("en", "fr"):
        for slug in PAGES:
            src = ROOT / "content" / lang / f"{slug}.html"
            if not src.exists():
                problems.append(f"missing {src.relative_to(ROOT)}")
                continue
            meta, body = parse(src)
            out = ROOT / (url(lang, slug).lstrip("/") or "index.html")
            if out.name == "" or url(lang, slug).endswith("/"):
                out = ROOT / url(lang, slug).lstrip("/") / "index.html"
            out.write_text(render(lang, slug, meta, body), encoding="utf-8")
    for old, new in OLD_URLS.items():
        (ROOT / old).write_text(redirect_stub(new, "Cette page a déménagé / This page has moved"), encoding="utf-8")
    # sitemap
    rows = []
    for slug in PAGES:
        prio = {"index": "1.0", "projects": "0.9", "tiogo": "0.8", "massili": "0.8"}.get(slug, "0.6")
        for lang in ("en", "fr"):
            rows.append(
                f"  <url>\n    <loc>{BASE}{url(lang, slug)}</loc>\n"
                f'    <xhtml:link rel="alternate" hreflang="en" href="{BASE}{url("en", slug)}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="fr" href="{BASE}{url("fr", slug)}"/>\n'
                f"    <priority>{prio}</priority>\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"built {len(PAGES) * 2} pages + sitemap")


if __name__ == "__main__":
    main()
