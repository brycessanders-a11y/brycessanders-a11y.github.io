#!/usr/bin/env python3
"""Build the personal blog (bryce-blog) from the four NorahPacker articles.

Reads ~/norahpacker-site/articles/*.html and writes cleaned, vendor-neutral
copies under ~/bryce-blog/articles/ with a personal header/footer and a
single end disclosure. Does not modify the source articles.
"""
import html
import json
import os
import re

SRC = os.path.expanduser("~/norahpacker-site/articles")
OUT = os.path.expanduser("~/bryce-blog")
BASE = "https://brycessanders-a11y.github.io"

SLUGS = [
    "win32-sandbox-package-testing",
    "intune-detection-rules",
    "packaging-non-msi-apps-intune",
    "win32-content-prep-tool-automation",
]

HEADER = """<header class="site-head">
  <a class="brand" href="../index.html">Bryce Sanders</a>
  <nav>
    <a href="../index.html">Writing</a>
  </nav>
</header>"""

FOOTER = """<footer class="site-foot">
  <div>
    <p>&copy; 2026 Bryce Sanders. Personal notes on Windows packaging and Microsoft Intune.</p>
    <p>Microsoft and Intune are trademarks of Microsoft Corporation. Not affiliated with Microsoft. Verify against current documentation before deploying.</p>
  </div>
</footer>"""

DISCLOSURE = """  <section class="tool-note">
    <h2>Disclosure</h2>
    <p>I build <a href="https://norahpacker.com/?utm_source=blog&amp;utm_medium=disclosure&amp;utm_content={slug}">NorahPacker</a>, a Windows packaging tool for Intune that automates the loop described above. Everything in this article works without it.</p>
  </section>"""

HARNESS_PARA = """  <p>The .wsb and runner from this guide are packaged as a small open-source script: <a href="https://github.com/brycessanders-a11y/intunewin-sandbox-test">intunewin-sandbox-test</a> on GitHub. Put install.ps1, uninstall.ps1 and detect.ps1 in a folder; it runs them in a throwaway Windows Sandbox and writes sandbox-result.json.</p>"""


def transform(slug: str) -> str:
    raw = open(os.path.join(SRC, slug + ".html"), encoding="utf-8").read()
    url = f"{BASE}/articles/{slug}.html"

    # Head: title suffix, canonical/og urls, site name
    raw = raw.replace(" | NorahPacker</title>", " | Bryce Sanders</title>")
    raw = raw.replace(f"https://norahpacker.com/articles/{slug}", url)
    raw = raw.replace('content="NorahPacker"', 'content="Bryce Sanders"')

    # JSON-LD publisher -> Person, keep everything else
    def fix_ld(m):
        try:
            d = json.loads(m.group(1))
            d["publisher"] = {"@type": "Person", "name": "Bryce Sanders", "url": BASE + "/"}
            d["mainEntityOfPage"] = url
            return '<script type="application/ld+json">' + json.dumps(d, separators=(",", ":")) + "</script>"
        except Exception:
            return m.group(0)

    raw = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, raw, flags=re.S)

    # Stylesheet
    raw = raw.replace('href="../assets/articles.css"', 'href="../style.css"')

    # Header
    raw = re.sub(r'<header class="site-head">.*?</header>', HEADER, raw, count=1, flags=re.S)

    # Footer
    raw = re.sub(r'<footer class="site-foot">.*?</footer>', FOOTER, raw, count=1, flags=re.S)

    # Body copy: remove the two inline product mentions (neutral rewrite)
    raw = raw.replace(
        " That is the loop <a href=\"../index.html\">NorahPacker</a> automates before upload.",
        " That is the loop worth automating before upload.",
    )
    raw = re.sub(
        r"\s*<a href=\"\.\./index\.html\">NorahPacker</a> takes winget IDs directly.*?not because winget alone is not enough\.",
        "",
        raw,
        flags=re.S,
    )

    # Replace the "About the author and the tool" pitch with the one-line end disclosure
    disc = DISCLOSURE.format(slug=slug)
    raw = re.sub(r'  <section class="tool-note">.*?</section>', disc, raw, count=1, flags=re.S)

    if slug == "win32-sandbox-package-testing" and "intunewin-sandbox-test</a> on GitHub" not in raw:
        raw = raw.replace('  <section class="tool-note">', HARNESS_PARA + '\n  <section class="tool-note">', 1)

    # Nothing product-branded should survive outside the one disclosure link
    body = re.sub(r'<section class="tool-note">.*?</section>', "", raw, flags=re.S)
    body = body.replace(HEADER, "").replace(FOOTER, "")
    assert "norahpacker" not in body.lower(), f"{slug}: product mention left outside disclosure"
    assert "../index.html" not in body, f"{slug}: stray product-relative link"
    assert "university" not in raw.lower(), f"{slug}: employer reference left"
    return raw


def meta(slug: str):
    raw = open(os.path.join(SRC, slug + ".html"), encoding="utf-8").read()
    title = re.search(r"<h1>(.*?)</h1>", raw, re.S).group(1)
    lede = re.search(r'<p class="lede">(.*?)</p>', raw, re.S).group(1)
    return html.unescape(re.sub(r"<[^>]+>", "", title)), html.unescape(re.sub(r"<[^>]+>", "", lede))


def main():
    os.makedirs(os.path.join(OUT, "articles"), exist_ok=True)
    cards = []
    for slug in SLUGS:
        out = transform(slug)
        with open(os.path.join(OUT, "articles", slug + ".html"), "w", encoding="utf-8") as fh:
            fh.write(out)
        title, lede = meta(slug)
        cards.append((slug, title, lede))

    items = []
    for slug, title, lede in cards:
        items.append(
            f'<li><a href="articles/{slug}.html">{html.escape(title)}</a>'
            f'<p>{html.escape(lede)}</p></li>'
        )
    index = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bryce Sanders - notes on Windows packaging and Intune</title>
<meta name="description" content="Notes on packaging Windows apps for Microsoft Intune: detection rules, installer switches, and testing packages in Windows Sandbox.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site-head">
  <a class="brand" href="index.html">Bryce Sanders</a>
  <nav><a href="index.html">Writing</a></nav>
</header>
<main class="article">
  <h1>Notes on Windows packaging and Intune</h1>
  <p class="lede">Things I have had to work out for myself: detection rules that tell the truth, installer switches for the common EXE families, and how to prove a package in Windows Sandbox before it goes anywhere.</p>
  <ul class="post-list">
{items}
  </ul>
  <h2>Tools</h2>
  <p><a href="https://github.com/brycessanders-a11y/intunewin-sandbox-test">intunewin-sandbox-test</a> - an open-source PowerShell harness that installs, detects and uninstalls a package in Windows Sandbox and writes a JSON result (MIT).</p>
</main>
{footer}
</body>
</html>
""".format(items="\n".join("    " + i for i in items), footer=FOOTER.replace("&copy;", "&copy;"))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(index)
    print("wrote", len(cards), "articles + index")


if __name__ == "__main__":
    main()
