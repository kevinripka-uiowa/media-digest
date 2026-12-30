"""Build index.html: a list of every digest in this folder, newest first.
Also stamps the kevinripka.com site header (with its "AI & Media Updates"
dropdown) onto index.html and every digest page, replacing any older nav.

Run from anywhere: python3 build_index.py
"""
import datetime
import html
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2}) Media Digest\.html$")
# Special issues: "YYYY-MM-DD Special Digest - Topic.html", listed by their <title>
SPECIAL = re.compile(r"^(\d{4}-\d{2}-\d{2}) Special Digest - .+\.html$")

# The kevinripka.com header, as on the website and on the AI timeline and AI tools
# pages (media-and-ai/make_site.py). Change the labels in all three places together.
SITE = "https://kevinripka.com"
HEADER_START, HEADER_END = "<!-- site-header -->", "<!-- /site-header -->"
OLD_NAV = re.compile(r'<nav aria-label="Site"[^>]*>.*?</nav>', re.S)
OLD_HEADER = re.compile(re.escape(HEADER_START) + ".*?" + re.escape(HEADER_END) + r"\n?", re.S)
BODY = re.compile(r"<body[^>]*>")

HEADER_CSS = """<style>
/* kevinripka.com header (added by build_index.py) */
html{padding-top:var(--kr-h,56px);scroll-padding-top:calc(var(--kr-h,56px) + 12px)}
.kr-top{--kr-bg:#fff;--kr-fg:#111;--kr-red:#E4002B;--kr-blue:#002FA7;position:fixed;top:0;left:0;right:0;z-index:35;display:grid;grid-template-columns:repeat(12,1fr);column-gap:20px;align-items:baseline;
  padding:18px 40px 14px;background:var(--kr-bg);border-bottom:1px solid var(--kr-fg);color:var(--kr-fg);
  font:16px/1.45 "Helvetica Neue",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;text-align:left}
@media (prefers-color-scheme:dark){.kr-top{--kr-bg:#161616;--kr-fg:#eee;--kr-red:#ff4d6a;--kr-blue:#8ec1ff}}
.kr-top a{color:inherit;text-decoration:none}
.kr-top a:focus-visible,.kr-top button:focus-visible{outline:3px solid var(--kr-blue);outline-offset:2px}
.kr-top .kr-name{grid-column:1 / 5;font-weight:700}
.kr-top nav{grid-column:5 / 13;display:flex;flex-wrap:wrap;gap:4px 28px;font-size:14px;margin:0;padding:0;border:0}
.kr-top nav a:hover{color:var(--kr-red)}
.kr-top nav a[aria-current="page"]{color:var(--kr-red);font-weight:700}
.kr-dd{position:relative}
.kr-dd-btn{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;line-height:inherit}
.kr-dd-btn::after{content:"";display:inline-block;width:.42em;height:.42em;margin-left:.45em;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-.25em) rotate(45deg);transition:transform .15s}
.kr-dd.open .kr-dd-btn::after{transform:translateY(-.02em) rotate(-135deg)}
.kr-dd-btn:hover,.kr-dd.open .kr-dd-btn,.kr-dd-btn[aria-current]{color:var(--kr-red)}
.kr-dd-btn[aria-current]{font-weight:700}
.kr-dd-menu{display:none;position:absolute;z-index:40;top:100%;right:-16px;margin-top:10px;min-width:max-content;flex-direction:column;background:var(--kr-bg);border:1px solid var(--kr-fg);padding:6px 0}
.kr-dd-menu a{padding:7px 16px}
.kr-first .kr-dd-menu{right:auto;left:-16px}
.kr-dd.open .kr-dd-menu,html:not(.kr-dd-js) .kr-dd:hover .kr-dd-menu,html:not(.kr-dd-js) .kr-dd:focus-within .kr-dd-menu{display:flex}
.kr-menu-btn{display:none}
@media (max-width:760px){
  .kr-top{padding:18px 20px 14px}
  .kr-top nav{grid-column:1 / 13;margin-top:6px;gap:4px 18px}
  .kr-has-menu .kr-top{align-items:center;padding-top:14px;padding-bottom:12px}
  .kr-has-menu .kr-top .kr-name{grid-column:1 / 11;grid-row:1;position:relative;z-index:31}
  .kr-has-menu .kr-menu-btn{display:block;grid-column:11 / 13;grid-row:1;justify-self:end;position:relative;z-index:31;
    width:44px;height:36px;margin-right:-8px;padding:0;border:0;background:none;color:inherit;cursor:pointer}
  .kr-menu-btn .kr-mb{position:absolute;left:8px;right:8px;height:3px;background:currentColor;transition:transform .2s,top .2s}
  .kr-menu-btn .kr-mb:nth-child(1){top:11px}
  .kr-menu-btn .kr-mb:nth-child(2){top:22px}
  .kr-menu-open .kr-menu-btn .kr-mb:nth-child(1){top:16px;transform:rotate(45deg)}
  .kr-menu-open .kr-menu-btn .kr-mb:nth-child(2){top:16px;transform:rotate(-45deg)}
  .kr-has-menu .kr-top nav{position:fixed;inset:0;z-index:30;margin:0;background:var(--kr-bg);
    display:flex;flex-direction:column;flex-wrap:nowrap;gap:0;padding:88px 20px 40px;overflow-y:auto;
    font-size:clamp(34px,10vw,56px);font-weight:700;letter-spacing:-.035em;line-height:1;visibility:hidden;opacity:0}
  .kr-has-menu .kr-top nav a{border-top:1px solid var(--kr-fg);padding:14px 0 18px}
  .kr-menu-open .kr-top nav{visibility:visible;opacity:1;transition:opacity .15s}
  .kr-menu-open,.kr-menu-open body{overflow:hidden}
  .kr-has-menu .kr-top nav .kr-dd{border-top:1px solid var(--kr-fg);border-bottom:1px solid var(--kr-fg)}
  .kr-has-menu .kr-top nav .kr-first{border-bottom:0}
  .kr-has-menu .kr-top nav .kr-dd-btn{display:block;width:100%;text-align:left;padding:14px 0 18px;font-weight:700;letter-spacing:-.035em;cursor:default;color:inherit}
  .kr-has-menu .kr-top nav .kr-dd-btn::after{display:none}
  .kr-has-menu .kr-top nav .kr-dd-menu{display:flex;position:static;margin:0 0 14px;border:0;padding:0 0 0 .6em;font-size:.6em;background:none}
  .kr-has-menu .kr-top nav .kr-dd-menu a{border-top:0;padding:8px 0}
}
@media (prefers-reduced-motion:reduce){.kr-has-menu .kr-top nav,.kr-menu-btn .kr-mb,.kr-dd-btn::after{transition:none}}
</style>"""

HEADER_JS = """<script>
(function () {
  var top = document.querySelector('.kr-top'); if (!top) return;
  var nav = top.querySelector('nav'), root = document.documentElement, phone = matchMedia('(max-width: 760px)');
  // keep the page below the fixed header, whatever height it wraps to
  function fit() { root.style.setProperty('--kr-h', top.offsetHeight + 'px'); }
  fit(); addEventListener('resize', fit);
  // phones: a button opens the nav as a full-screen overlay
  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'kr-menu-btn';
  btn.setAttribute('aria-controls', nav.id); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-label', 'Menu');
  btn.innerHTML = '<span class="kr-mb"></span><span class="kr-mb"></span>';
  top.appendChild(btn); root.classList.add('kr-has-menu'); fit();
  function isOpen() { return root.classList.contains('kr-menu-open'); }
  function setMenu(open) {
    root.classList.toggle('kr-menu-open', open);
    btn.setAttribute('aria-expanded', String(open)); btn.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    if (open) nav.querySelector('a').focus();
  }
  btn.addEventListener('click', function () { setMenu(!isOpen()); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', function (e) {
    if (!isOpen()) return;
    if (e.key === 'Escape') { setMenu(false); btn.focus(); }
    if (e.key === 'Tab') {
      var items = [].slice.call(nav.querySelectorAll('a, button')).filter(function (el) { return el.offsetParent; }).concat(btn);
      var i = items.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); items[items.length - 1].focus(); }
      else if (!e.shiftKey && i === items.length - 1) { e.preventDefault(); items[0].focus(); }
    }
  });
  phone.addEventListener('change', function (m) { if (!m.matches) setMenu(false); fit(); });
  // dropdowns: open on click; on phones they always stay open
  root.classList.add('kr-dd-js');
  top.querySelectorAll('.kr-dd').forEach(function (dd) {
    var b = dd.querySelector('.kr-dd-btn');
    function setDd(open) { dd.classList.toggle('open', open); b.setAttribute('aria-expanded', String(open || phone.matches)); }
    setDd(false);
    phone.addEventListener('change', function () { setDd(false); });
    b.addEventListener('click', function () { if (!phone.matches) setDd(!dd.classList.contains('open')); });
    dd.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dd.classList.contains('open')) { e.stopPropagation(); setDd(false); b.focus(); }
    });
    dd.addEventListener('focusout', function (e) { if (e.relatedTarget && !dd.contains(e.relatedTarget)) setDd(false); });
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) setDd(false); });
  });
})();
</script>"""


def header(is_index):
    here = ' aria-current="page"' if is_index else ""
    return f"""{HEADER_START}
{HEADER_CSS}
<header class="kr-top">
  <a class="kr-name" href="{SITE}/">Kevin Ripka</a>
  <nav aria-label="Main" id="kr-nav">
    <div class="kr-dd kr-first">
      <button type="button" class="kr-dd-btn" aria-expanded="false" aria-controls="kr-ai">AI in Media Education</button>
      <div class="kr-dd-menu" id="kr-ai">
        <a href="{SITE}/ai/">The framework</a>
        <a href="{SITE}/ai/design/">Learning design with AI</a>
      </div>
    </div>
    <a href="{SITE}/teaching/">Teaching</a>
    <a href="{SITE}/work/">Work</a>
    <a href="{SITE}/about/">About</a>
    <div class="kr-dd">
      <button type="button" class="kr-dd-btn" aria-expanded="false" aria-controls="kr-updates" aria-current="true">AI &amp; Media Updates</button>
      <div class="kr-dd-menu" id="kr-updates">
        <a href="https://kevinripka-uiowa.github.io/media-and-ai/timeline.html">AI timeline</a>
        <a href="https://kevinripka-uiowa.github.io/media-and-ai/guide.html">AI tools &amp; models</a>
        <a href="index.html"{here}>Media digest</a>
      </div>
    </div>
  </nav>
</header>
{HEADER_JS}
{HEADER_END}
"""


def stamp_header(text, is_index=False):
    """Put the site header right after <body>, replacing an older header or nav."""
    text = OLD_HEADER.sub("", text)
    text = OLD_NAV.sub("", text, count=1)
    m = BODY.search(text)
    if not m:
        return text
    return text[:m.end()] + "\n" + header(is_index) + text[m.end():].lstrip("\n")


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
        m = PATTERN.match(f.name) or SPECIAL.match(f.name)
        if m:
            digests.append((m.group(1), f))
    digests.sort(reverse=True)

    rows = []
    for date, f in digests:
        d = datetime.date.fromisoformat(date)
        special = SPECIAL.match(f.name)
        href = quote(f.name)
        text = f.read_text(encoding="utf-8")
        if special:
            label = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
        else:
            label = covered_range(d)
        stamped = stamp_header(text)
        if stamped != text:
            f.write_text(stamped, encoding="utf-8")
        tops = top_items(stamped, href)
        li = "".join(
            f'<li><a href="{html.escape(link)}">{html.escape(t)}</a></li>' for t, link in tops
        )
        rows.append(
            f'<li class="week"><h2><a href="{href}">{label}</a></h2>'
            + (f'<p class="m">{d:%B} {d.day}, {d.year}</p>' if special else "")
            + (f"<p class=\"m\">{'Top 3 to read' if special else 'Top 3 this week'}:</p><ol>{li}</ol>" if li else "")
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
<h1>Media Digest</h1>
<p class="m">A weekly digest of news on journalism, strategic communication, design software, AI models, AI in media making, and ethics, copyright, and labeling. Newest first.</p>
<ul class="weeks">
{chr(10).join(rows)}
</ul>
</main>
</body>
</html>
"""
    (HERE / "index.html").write_text(stamp_header(page, is_index=True), encoding="utf-8")
    print(f"index.html: {len(digests)} digests")


if __name__ == "__main__":
    main()
