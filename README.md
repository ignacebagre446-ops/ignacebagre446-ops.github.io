# ignacebagre.me

Bilingual portfolio (English at the root, French in `/fr/`), hosted on GitHub Pages.

## How to edit

1. Change the text in `content/en/*.html` (English) or `content/fr/*.html` (French).
2. Run `python3 tools/build.py` (needs Python 3 and `pip install pillow`).
3. Commit the generated pages as well as `content/`.

The `.html` files at the root and in `fr/` are generated: do not edit them by hand.

- Styles: `assets/style.css`
- Images: `img/`
- Page header, footer, SEO tags and language switch: `tools/build.py`
