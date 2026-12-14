"""Build index.html: a list of every digest in this folder, newest first.

Run from anywhere: python3 build_index.py
"""
import datetime
import html
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2}) Media Digest\.html$")


def top_items(text, href):
    """Return (title, link) pairs from the digest's "Top 3" list, if it has one."""
    m = re.search(r"Top\s*3.*?<ol[^>]*>(.*?)</ol>", text, re.I | re.S)
    if not m:
        return []
    items = []
    for li in re.findall(r"<li[^>]*>(.*?)</li>", m.group(1), re.S):
        a = re.search(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', li, re.S)
        title = re.sub(r"<[^>]+>", "", a.group(2) if a else li).strip()
        link = href + a.group(1) if a and a.group(1).startswith("#") else href
        if title:
            items.append((html.unescape(title), link))
    return items


def covered_range(d):
    """The digest covers the 7 days before its run date, e.g. Dec 14 -> December 7-13, 2026."""
    start = d - datetime.timedelta(days=7)
    end = d - datetime.timedelta(days=1)
    if start.year != end.year:
        return f"{start:%B} {start.day}, {start.year} \u2013 {end:%B} {end.day}, {end.year}"
    if start.month != end.month:
        return f"{start:%B} {start.day} \u2013 {end:%B} {end.day}, {end.year}"
    return f"{start:%B} {start.day}\u2013{end.day}, {end.year}"


def main():
    digests = []
    for f in HERE.iterdir():
        m = PATTERN.match(f.name)
        if m:
            digests.append((m.group(1), f))
    digests.sort(reverse=True)

    rows = []
    for date, f in digests:
        d = datetime.date.fromisoformat(date)
        label = covered_range(d)
        href = quote(f.name)
        tops = top_items(f.read_text(encoding="utf-8"), href)
        li = "".join(
            f'<li><a href="{html.escape(link)}">{html.escape(t)}</a></li>' for t, link in tops
        )
        rows.append(
            f'<li class="week"><h2><a href="{href}">{label}</a></h2>'
            + (f"<p class=\"m\">Top 3 this week:</p><ol>{li}</ol>" if li else "")
            + "</li>"
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Media Digest</title>
<style>
:root{{--bg:#fff;--fg:#1a1a1a;--m:#4a4a4a;--lk:#0b4f9c;--bd:#ccc}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161616;--fg:#eee;--m:#bbb;--lk:#8ec1ff;--bd:#444}}}}
body{{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;padding:16px}}
main{{max-width:720px;margin:0 auto}}
a{{color:var(--lk);text-decoration:underline}}
.m{{color:var(--m);margin:.25rem 0}}
ul.weeks{{list-style:none;padding:0}}
li.week{{border-top:1px solid var(--bd);padding:.75rem 0}}
li.week h2{{font-size:1.25rem;margin:.25rem 0}}
ol li{{margin:.25rem 0}}
</style>
</head>
<body>
<main>
<nav aria-label="Site" style="display:flex;flex-wrap:wrap;gap:1.25rem;padding-bottom:.5rem;margin-bottom:1rem;border-bottom:1px solid #8888"><a href="index.html" aria-current="page">Media Digest</a><a href="https://kevinripka-uiowa.github.io/media-timeline/ai.html">AI Timeline</a></nav>
<h1>Media Digest</h1>
<p class="m">A weekly digest of news on journalism, strategic communication, design software, AI models, AI in media making, and ethics, copyright, and labeling. Newest first.</p>
<ul class="weeks">
{chr(10).join(rows)}
</ul>
</main>
</body>
</html>
"""
    (HERE / "index.html").write_text(page, encoding="utf-8")
    print(f"index.html: {len(digests)} digests")


if __name__ == "__main__":
    main()
