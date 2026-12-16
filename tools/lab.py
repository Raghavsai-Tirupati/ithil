"""The lab pages: home, about, research, contact, terms and privacy.

These seven pages have their own look (assets/css/lab.css) and their own header and footer.
tools/build.py calls build() from here, so `python3 tools/build.py` still builds everything.

Where things live:
- words and layout of each page: tools/content/lab-<page>.html (the <main> of the page)
- Terms and Privacy wording:     TERMS and PRIVACY below
- header, footer, <head>:        this file
- a study's article:             tools/content/lab-study-<name>.html, added in build() below
- the home page's sky and sun:    tools/content/lab-home-sky.html (sits behind the page)
- the home page's water, sunrise and day/night switch: tools/content/lab-sea.js (inlined into the home page)
"""
import json, html, pathlib

HERE = pathlib.Path(__file__).parent
CONTENT = HERE / "content"
UPDATED = "December 12, 2026"   # shown on Terms and Privacy; change it when their wording changes
LASTMOD = "2026-12-12"         # sitemap date for these pages; change it when any of them changes
BOOKING = "https://calendly.com/shivamkanodia77/ai-spend-audit-call"  # the Calendly link on Contact
CONTACT = '<a class="link" href="/contact">our contact page</a>'

NAV = [("/about", "About"), ("/team", "Team"), ("/research", "Research"), ("/contact", "Contact")]
FOOT = [("/terms", "Terms"), ("/privacy", "Privacy")]

TERMS = ("Terms", "The short version: read and share our work freely, and don’t rely on this site as a promise.", [
    ("Using this site", "This site is run by Ithil Labs to share our research and what we do. By using it you agree to these terms. If you don’t agree, please don’t use the site."),
    ("Our content", "The writing, images and research here belong to Ithil Labs unless we say otherwise. You’re welcome to quote and link to our work with credit. Please don’t republish it in full or present it as your own."),
    ("No guarantees", "We work to keep this site accurate, but it is provided as is, without warranties of any kind. Our research describes specific experiments and isn’t a promise of the same results on your work. To the extent the law allows, Ithil Labs isn’t liable for losses that come from using this site."),
    ("Working with us", "Any project or pilot we do together is covered by its own written agreement, not by these terms."),
    ("Changes and contact", f"We may update these terms, and the date above will change when we do. For questions, reach us through {CONTACT}."),
])
PRIVACY = ("Privacy", "The short version: we only collect what you send us, and we only use it to reply to you.", [
    ("What we collect", "When you email us or fill in a form on this site, we receive what you choose to send, such as your name, email and company. Form submissions reach our inbox through our email provider, Resend. If you book a call, the booking is handled by Calendly under its own privacy policy."),
    ("Analytics", "We use Vercel Web Analytics to count visits and see which pages are read. It uses no cookies and doesn’t identify you. Our host, Vercel, keeps standard server logs, such as IP addresses and pages requested, to run and secure the site."),
    ("How we use it", "We use what you send to reply to you and to work with you. We don’t sell your information or share it with anyone for marketing. Data you share during a pilot is covered by the agreement for that pilot."),
    ("Your choices", f"To see, correct or delete what we have about you, reach us through {CONTACT}."),
])

SERIF = "'Instrument Serif', 'Iowan Old Style', Georgia, serif"

def legal(doc):
    """Terms and Privacy share one plain layout: title, one-line summary, then short sections."""
    title, lede, parts = doc
    rows = "\n".join(f'''<div style="display: flex; flex-direction: column; gap: 8px">
<h2 style="margin: 0; font-family: {SERIF}; font-size: clamp(22px, min(1.5vw, 3vh), 28px); font-weight: 400; line-height: 1.15; color: #edeae3">{h}</h2>
<p style="margin: 0; font-family: {SERIF}; font-size: clamp(17px, min(1.05vw, 2.2vh), 20px); line-height: 1.5; color: #a9a7a0; text-wrap: pretty">{p}</p>
</div>''' for h, p in parts)
    return f'''<main style="box-sizing: border-box; flex: 1 1 auto; width: 100%; max-width: 760px; margin: 0 auto; padding: clamp(20px, 5vh, 64px) clamp(20px, 4vw, 40px) clamp(24px, 5vh, 56px); display: flex; flex-direction: column; gap: clamp(20px, 3.4vh, 34px)">

<section style="display: flex; flex-direction: column; gap: clamp(10px, 1.8vh, 18px)">
<h1 style="margin: 0; font-family: {SERIF}; font-size: clamp(40px, min(4vw, 7.4vh), 80px); font-weight: 400; font-style: italic; line-height: 1.02; letter-spacing: -0.015em; color: #edeae3">{title}</h1>
<p style="margin: 0; font-family: {SERIF}; font-size: clamp(18px, min(1.3vw, 2.7vh), 26px); line-height: 1.35; color: #a9a7a0; text-wrap: pretty">{lede}</p>
<p style="margin: 0; font-size: 14px; line-height: 1.4; color: #8b8983">Last updated {UPDATED}</p>
</section>

<section style="display: flex; flex-direction: column; gap: clamp(18px, 3vh, 30px); padding-top: clamp(18px, 3vh, 30px); border-top: 1px solid rgba(237, 234, 227, 0.12)">
{rows}
</section>

</main>'''

def links(items, current):
    return "\n".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in items)

def head(site, org, url, title, desc, noindex=False):
    t, d = html.escape(title), html.escape(desc)
    robots = '\n  <meta name="robots" content="noindex, nofollow">' if noindex else ''
    og = f"{site}/assets/img/og.jpg"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [org, {"@type": "WebPage", "url": url, "name": title, "description": desc, "isPartOf": {"@type": "WebSite", "@id": f"{site}/#website", "url": f"{site}/", "name": "Ithil Labs", "publisher": {"@id": f"{site}/#org"}}}]}, indent=2, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <link rel="canonical" href="{url}">{robots}
  <meta name="theme-color" content="#1c1c1c">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Ithil Labs">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="750">
  <meta property="og:image:alt" content="{t}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{t}">
  <meta name="twitter:description" content="{d}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="icon" type="image/png" sizes="192x192" href="/assets/img/favicon-192.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">
  <link rel="preload" href="/assets/fonts/instrument-serif-400-italic-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/instrument-serif-400-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/lab.css">
  <script type="speculationrules">{{"prefetch": [{{"where": {{"selector_matches": ".site-head a, .site-foot a"}}, "eagerness": "moderate"}}]}}</script>
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
  <script type="application/ld+json">
{ld}
  </script>
</head>'''

MODE = '''<button class="mode" id="ithil-mode" type="button" aria-label="Switch to day" aria-pressed="false" hidden>
<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">
<g id="ithil-icon-sun"><circle cx="10" cy="10" r="3.4"></circle><path d="M10 2.2v2M10 15.8v2M2.2 10h2M15.8 10h2M4.5 4.5l1.4 1.4M14.1 14.1l1.4 1.4M4.5 15.5l1.4-1.4M14.1 5.9l1.4-1.4"></path></g>
<g id="ithil-icon-moon" opacity="0"><path d="M15.6 12.2A6.4 6.4 0 0 1 7.8 4.4a6.4 6.4 0 1 0 7.8 7.8Z"></path></g>
</svg>
</button>'''  # the day and night switch; only the home page has a day version so far

# On every other page an empty slot of the same size keeps About, Research and Contact exactly where they sit on Home.
MODE_SPACE = '<span class="mode-space" aria-hidden="true"></span>'

def page(root, site, org, path, title, desc, main, home=False, sky="", section=None, noindex=False, script=""):
    """section: the nav entry to mark as current for a page that lives under it (an article under /research)."""
    current = "/" if path == "index.html" else "/" + path[:-5]
    url = f"{site}/" if home else f"{site}{current}"
    assert main.lstrip().startswith("<main "), path
    main = main.strip().replace("<main ", '<main id="main" ', 1)
    out = f'''{head(site, org, url, title, desc, noindex)}
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="page{" page--home" if home else ""}">
{sky}<header class="site-head">
<div class="site-head__row">
<a class="brand" href="/" aria-label="Ithil Labs home"><img src="/assets/img/ithil-mark.png" alt="" width="271" height="118"><span>Ithil Labs</span></a>
<nav class="nav" aria-label="Primary">
{links(NAV, section or current)}{chr(10) + (MODE if home else MODE_SPACE)}
</nav>
</div>
</header>

{main}

<footer class="site-foot nav">
{links(FOOT, current)}
</footer>
</div>
{script}</body>
</html>
'''
    (root / path).write_text(out)

COPY = '''<script>
(function () {
  var b = document.getElementById('ithil-copy'), src = document.getElementById('ithil-bibtex');
  if (!b || !src || !navigator.clipboard) return;
  b.addEventListener('click', function () {
    navigator.clipboard.writeText(src.textContent).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1600); });
  });
})();
</script>
'''  # the Copy button on an article's Cite block

SORT = '''<script>
(function () {
  var list = document.getElementById('ithil-list'), buttons = document.querySelectorAll('[data-sort]');
  if (!list || !buttons.length) return;
  function sort(order) {
    var items = Array.prototype.slice.call(list.children);
    items.sort(function (a, b) {
      var x = a.getAttribute('data-date') || '', y = b.getAttribute('data-date') || '';
      return x === y ? 0 : (x < y) === (order === 'oldest') ? -1 : 1;
    });
    items.forEach(function (item) { list.appendChild(item); });
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-sort') === order)); });
  }
  buttons.forEach(function (b) { b.addEventListener('click', function () { sort(b.getAttribute('data-sort')); }); });
})();
</script>
'''  # Newest / Oldest on the Research page: reorders the entries by their data-date

PAGES = ["index.html", "about.html", "team.html", "research.html", "contact.html", "terms.html", "privacy.html"]

def build(root, site, org, sitemap):
    """Write the seven lab pages into root and put them at the front of the sitemap list."""
    part = lambda name: (CONTENT / f"lab-{name}.html").read_text()
    sea = "<script>\n" + (CONTENT / "lab-sea.js").read_text().strip() + "\n</script>"
    about = "Ithil is an independent research lab studying how language models specialize. We turn our research into efficient, specialized models that organizations can own."
    args = (root, site, org)
    page(*args, "index.html", "Ithil Labs: an independent AI research lab", about, part("home").replace("<!-- sea script -->", sea), home=True, sky=part("home-sky"))
    page(*args, "about.html", "About · Ithil Labs", about, part("about"))
    page(*args, "research.html", "Research · Ithil Labs", "How we run our experiments, and what they found, including what didn’t work.", part("research"), script=SORT)
    page(*args, "contact.html", "Contact · Ithil Labs", "Want to work with Ithil Labs, or curious about our research? Book a call with the founders.", part("contact").replace("{BOOKING}", BOOKING))
    page(*args, "team.html", "Team · Ithil Labs", "Meet the founders of Ithil Labs: Raghavsai Tirupati, Amritaraj Nair and Shivam Kanodia.", part("team"))
    page(*args, "terms.html", "Terms · Ithil Labs", "The terms for using the Ithil Labs website.", legal(TERMS))
    page(*args, "privacy.html", "Privacy · Ithil Labs", "What Ithil Labs collects when you contact us, how we use it, and that we never sell it.", legal(PRIVACY))
    # Studies. Both are publication drafts: they are marked noindex and left out of the sitemap until they are final.
    page(*args, "research/how-small-can-a-tool-calling-model-be.html", "How small can a tool-calling model be? · Ithil Labs",
         "A 4-billion-parameter language model learns a tool interface with 96.5% strict test accuracy after task-specific post-training. We examine how model size, training data, scoring and serving costs change the result.",
         part("study-tool-calling"), section="/research", noindex=True, script=COPY)
    page(*args, "research/teaching-models-skills-not-answers.html", "Teaching models skills, not answers? · Ithil Labs",
         "A 9-billion-parameter language model practises on one part of a codebook and is tested on the parts withheld from training. We separate learning the reply format, learning to select, and learning when to leave an answer out.",
         part("study-codebook-transfer"), section="/research", noindex=True, script=COPY)
    sitemap[:0] = PAGES
