"""Generate the Ithil Labs static pages with a shared header, footer and head.

Edit content here, then run from the repo root:  python3 tools/build.py
Preview locally:                                 python3 tools/serve.py   (http://localhost:4321)
Writes every *.html page and sitemap.xml. llms.txt and assets are edited by hand."""
import json, sys, pathlib, html, re
import lab  # the lab pages: home, about, research, contact, terms, privacy

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
HERE = pathlib.Path(__file__).parent
SITE = "https://www.ithillabs.com"
PAGES = []  # filled by page(); used for sitemap.xml
LASTMOD = {}  # path -> date for pages that carry their own date (articles)
UPDATED = "2026-12-09"

# Calendly booking link for the free AI spend audit (https://calendly.com/<username>/<event-slug>).
# Until the placeholder is replaced, /audit shows an email fallback instead of a calendar.
BOOKING_URL = "https://calendly.com/shivamkanodia77/ai-spend-audit-call"

ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Ithil Labs", "alternateName": ["Ithil", "ithillabs"], "url": f"{SITE}/",
       "logo": f"{SITE}/logo.png", "email": "hello@ithillabs.com",
       "description": "Ithil Labs post-trains smaller open-weight language models on a company's existing workload, builds the automation around them, and verifies them against the current frontier model before deployment.",
       "disambiguatingDescription": "Language model post-training and fine-tuning company based in College Station, Texas. Not a space, satellite or blockchain company.",
       "address": {"@type": "PostalAddress", "addressLocality": "College Station", "addressRegion": "TX", "addressCountry": "US"},
       "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "email": "hello@ithillabs.com", "url": f"{SITE}/audit"},
       "knowsAbout": ["language model post-training", "LLM fine-tuning", "model distillation",
                      "open-weight language models", "LLM evaluation", "AI automation", "inference cost reduction",
                      "small language models", "LoRA", "function calling", "structured output", "LLM API cost reduction"]}

ARROW = '<span class="arrow" aria-hidden="true">→</span>'
CHECK = '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'
PLUS = '<svg viewBox="0 0 18 18" fill="none" aria-hidden="true"><path d="M9 2v14M2 9h14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'

NAV = [("pilots.html", "Pilots", [("audit.html", "Free AI spend audit"), ("ai-spend-calculator.html", "Cost calculator")]),
       ("/research", "Research", [("/blog", "Blog")]), ("team.html", "Team", []), ("faq.html", "FAQ", [])]

def audit_btn(where, label="Book your free audit", arrow=True, cls="btn"):
    """The one primary call to action. data-cta feeds the audit_cta_click analytics event (assets/js/site.js)."""
    return f'<a class="{cls}" href="audit.html" data-cta="{where}">{label}{" " + ARROW if arrow else ""}</a>'

def header(current, overlay=False):
    a = lambda h, t: f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
    links = "\n".join(
        f'          <li>{a(h, t)}' + (f'<ul class="nav__sub">{"".join(f"<li>{a(sh, st)}</li>" for sh, st in sub)}</ul>' if sub else '') + '</li>'
        for h, t, sub in NAV)
    cls = "site-header site-header--overlay" if overlay else "site-header"
    return f'''  <a class="skip" href="#main">Skip to content</a>
  <header class="{cls}">
    <div class="wrap">
      <a class="brand" href="/" aria-label="Ithil Labs home"><img src="/logo-white.png" alt="Ithil Labs" width="177" height="30"></a>
      <div class="header__actions">
        {audit_btn("header", arrow=False, cls="btn header__cta")}
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span><span></span></button>
      </div>
      <nav class="nav" id="site-nav" aria-label="Main">
        <ul class="nav__links">
{links}
        </ul>
        {audit_btn("nav", arrow=False)}
      </nav>
    </div>
  </header>'''

FOOTER = '''  <footer class="site-footer">
    <div class="wrap">
      <div class="site-footer__grid">
        <div class="site-footer__brand">
          <img src="/logo-white.png" alt="Ithil Labs" width="153" height="26">
          <p>Smaller language models, trained on your work and proven before they ship.</p>
        </div>
        <div>
          <h2>Company</h2>
          <ul>
            <li><a href="audit.html" data-cta="footer">Free AI spend audit</a></li>
            <li><a href="pilots.html">Pilots</a></li>
            <li><a href="team.html">Team</a></li>
          </ul>
        </div>
        <div>
          <h2>Resources</h2>
          <ul>
            <li><a href="ai-spend-calculator.html">AI spend calculator</a></li>
            <li><a href="glossary.html">Glossary</a></li>
            <li><a href="/research">Research</a></li>
            <li><a href="/blog">Blog</a></li>
            <li><a href="faq.html">FAQ</a></li>
            <li><a href="guide-replace-frontier-model.html">Replacing a frontier model</a></li>
          </ul>
        </div>
        <div>
          <h2>Contact</h2>
          <ul>
            <li><a href="audit.html" data-cta="footer">Book your free audit</a></li>
            <li><a href="request.html">Start a pilot</a></li>
            <li><a href="mailto:hello@ithillabs.com">hello@ithillabs.com</a></li>
          </ul>
        </div>
      </div>
      <div class="site-footer__base">
        <span>© 2026 Ithil Labs</span>
        <a href="privacy.html">Privacy</a>
      </div>
    </div>
  </footer>
  <script src="/assets/js/site.js" defer></script>'''

def og_image(slug):
    return f"{SITE}/assets/img/og/{slug.replace('/', '-')}.jpg" if (ROOT / "assets/img/og" / f"{slug.replace('/', '-')}.jpg").exists() else f"{SITE}/assets/img/og.jpg"

def head(path, title, desc, schema=None, og_type="website", noindex=False):
    robots = '\n  <meta name="robots" content="noindex, follow">' if noindex else ''
    url = f"{SITE}/" if path == "index.html" else f"{SITE}/{path[:-5]}"
    og = og_image(path[:-5])
    og_h = 750 if og.endswith("/og.jpg") else 630
    graph = [ORG] + (schema or [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
    t, d = html.escape(title), html.escape(desc)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <link rel="canonical" href="{url}">{robots}
  <meta name="theme-color" content="#050d11">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="Ithil Labs">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="{og_h}">
  <meta property="og:image:alt" content="{t}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{t}">
  <meta name="twitter:description" content="{d}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="icon" type="image/png" sizes="192x192" href="/assets/img/favicon-192.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">
  <link rel="preload" href="/assets/fonts/schibsted-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/instrument-serif-400-latin.woff2" as="font" type="font/woff2" crossorigin>
  <script>if (document.visibilityState === 'visible' && !matchMedia('(prefers-reduced-motion: reduce)').matches) document.documentElement.classList.add('anim');</script>
  <link rel="stylesheet" href="/assets/css/site.css">
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
  <script type="application/ld+json">
{ld}
  </script>
</head>'''

def page(path, title, desc, body, current=None, schema=None, og_type="website", overlay=False, noindex=False):
    if path in lab.PAGES:  # home, research and privacy now come from tools/lab.py (see the end of this file)
        return
    if len(title) > 60:  # search results cut long titles; Google shows the site name anyway
        title = title.removesuffix(" · Ithil Labs")
    out = f"{head(path, title, desc, schema, og_type, noindex)}\n<body>\n{header(current, overlay)}\n{body}\n{FOOTER}\n</body>\n</html>\n"
    out = re.sub(r'href="/?([a-z0-9-]+)\.html(#[a-z0-9-]+)?"', r'href="/\1\2"', out)
    out = out.replace('href="/index"', 'href="/"')
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(out)
    if not noindex:
        PAGES.append(path)

def closer(heading="<span class=\"line\">Running a frontier model?</span> <em class=\"line\">Test a smaller replacement.</em>",
           lede="Start with a free AI spend audit. We train a small model on 200 to 500 of your past examples, test it against the model you run today, and report what the switch would save."):
    return f'''    <section class="section section--rule">
      <div class="wrap closer">
        <h2>{heading}</h2>
        <p class="lede">{lede}</p>
        <div class="btn-row">
          {audit_btn("closer")}
          <a class="link" href="request.html">Start a pilot</a>
          <a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a>
        </div>
      </div>
    </section>'''

# ---------------------------------------------------------------- team data
TEAM = [
    dict(name="Shivam Kanodia", initials="SK", photo="/assets/img/team/shivam.webp",
         school="Industrial Eng. + M.S. Finance, Texas A&amp;M",
         roles=['CMO'],
         links=[("LinkedIn", "https://www.linkedin.com/in/shivamkanodia19/")]),
    dict(name="Amritaraj Nair", initials="AN", photo="/assets/img/team/amrit.webp",
         school="Computer Science + Math, Texas A&amp;M",
         roles=['CTO'],
         links=[("LinkedIn", "https://www.linkedin.com/in/amritnair1/"), ("GitHub", "https://github.com/amritnair")]),
    dict(name="Raghavsai Tirupati", initials="RT", photo="/assets/img/team/raghav.webp",
         school="Computer Science + Applied Math, Texas A&amp;M",
         roles=['CEO'],
         links=[("LinkedIn", "https://www.linkedin.com/in/raghavsait/"), ("GitHub", "https://github.com/Raghavsai-Tirupati")]),
]

def person(p, compact=False, hl="h3"):
    img = (f'<img src="{p["photo"]}" alt="{p["name"]}" width="560" height="560" loading="lazy" decoding="async">' if p["photo"]
           else f'<span class="person__initials" aria-hidden="true">{p["initials"]}</span>')
    links = " ".join(f'<a class="link" href="{u}" rel="noopener">{t}</a>' for t, u in p["links"])
    return f'''        <article class="person">
          <div class="person__photo">{img}</div>
          <{hl} class="person__name">{p["name"]}</{hl}>
          <p class="person__school">{p["school"]}</p>
          <ul class="person__roles">{"".join(f"<li>{r}</li>" for r in p["roles"])}</ul>
          <p class="person__links">{links}</p>
        </article>'''

def team_grid(compact=False, hl="h3"):
    cls = "team team--compact" if compact else "team"
    return f'      <div class="{cls}">\n' + "\n".join(person(p, compact, hl) for p in TEAM) + "\n      </div>"

def crew():
    items = "\n".join(f'''            <li><img src="{p["photo"]}" alt="" width="72" height="72" loading="lazy" decoding="async"><span><strong>{p["name"]}</strong>{p["roles"][0]}</span></li>''' for p in TEAM)
    return f'          <ul class="crew">\n{items}\n          </ul>'

# ---------------------------------------------------------------- FAQ data
FAQ = [
    ("What does Ithil Labs do?",
     "We post-train (fine-tune) smaller open-weight language models on a company’s existing workload and build the automation around them, so they can replace expensive frontier models like GPT or Claude on that task. Every candidate is tested against the current model on held-out work before anything goes live."),
    ("Why replace a frontier model with a smaller one?",
     "Frontier models are built to handle almost anything, and they’re priced that way. A model trained on one task can be much cheaper to run, and because the weights are open you aren’t tied to one provider’s pricing or model updates."),
    ("Is a fine-tuned small model as good as GPT or Claude?",
     "On broad, open-ended work, usually not. On a narrow task that repeats, with clear examples of good output, a fine-tuned smaller model can match a general frontier model. That’s why we test on held-out work and only recommend going live when it meets your bar."),
    ("How does a pilot work?",
     "A pilot runs for one month. You cover the compute. We train a smaller model on your workload and set up the system around it, and your team tests it on real work against what you use today."),
    ("What happens after the pilot?",
     "If the system works for you, you can buy it outright or lease it from us, priced per workflow. If it doesn’t meet your quality bar, you keep what you have today."),
    ("How do you host and serve the model in production?",
     "We serve your fine-tuned model with vLLM behind an OpenAI-compatible API, on our GPUs or in your own cloud, so switching over means changing a URL. If an answer fails its checks, the request falls back to your current frontier model, and we monitor quality continuously."),
    ("What does a pilot cost?",
     "During the pilot you pay for the compute it uses. After that, pricing is per workflow: each workflow we automate is bought or leased on its own, and we agree the price with you before its pilot starts."),
    ("Which workloads are a good fit?",
     "Narrow, repeated tasks that run at steady volume and have a clear measure of quality, such as classification, extraction, routing, tagging or structured summaries. Open-ended chat and tasks whose requirements change every week are usually a poor fit."),
    ("What is the difference between post-training, fine-tuning and distillation?",
     "Post-training is any training after a model’s initial pre-training. Fine-tuning on examples of a specific task is one form of it. Distillation trains a smaller model on a larger model’s outputs. We use these methods on examples from your own workload."),
    ("What is the free AI spend audit?",
     "A free first step before a pilot. You share 200 to 500 past examples from one workload, we train a small model on them, compare its accuracy with your current model on held-out examples, and report modeled monthly savings. Book a call at ithillabs.com/audit."),
    ("What happens to our data?",
     "We agree with you how examples are shared before any data moves, and the terms for a pilot are set out in writing before it starts."),
    ("Is Ithil Labs a space or blockchain company?",
     "No. Ithil Labs (ithillabs.com) works only on post-training small language models. An earlier idea about radiation-tolerant computing for space was dropped, and the company has no connection to the Ithil DeFi protocol."),
    ("What do we need to get started?",
     "Examples of the work your current model does, a way to judge whether an output is good, and someone on your team who knows the workload. Book a free audit call at ithillabs.com/audit or email hello@ithillabs.com."),
]

# ================================================================= HOME
home = f'''  <main id="main" class="home">
    <section class="hero">
      <div class="hero__bg" aria-hidden="true"></div>
      <div class="hero__sky" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><b></b><b></b></div>
      <div class="wrap hero__body">
        <h1><span class="line">Smaller models.</span> <em class="line">Tuned for your task.</em></h1>
        <p class="lede">We train a small open-weight model on one repeated AI task, then test it against the model you run today before you switch.</p>
        <div class="btn-row">
          {audit_btn("hero")}
          <a class="btn btn--ghost" href="#what-we-do">How it works</a>
        </div>
      </div>
      <div class="wrap hero__foot"><span class="dot" aria-hidden="true"></span> Ithil Labs is now taking pilot partners</div>
    </section>

    <section class="section proof" id="proof" aria-labelledby="proof-h">
      <div class="wrap">
        <h2 class="proof__title" id="proof-h">What we’ve measured so far</h2>
        <div class="big big--3">
          <div class="ours"><b>95.7%</b><span>strict accuracy on tools the model never saw in training, for a fine-tuned 4B model on a public tool-calling benchmark.</span></div>
          <div><b>+28 points</b><span>over the best prompt we could write for the same 4B model, on the same held-out test.</span></div>
          <div><b>$3.09</b><span>GPU cost of that one training run: 42 minutes on one H100. Not the cost of the whole project.</span></div>
        </div>
        <p class="proof__note">One task and one dataset, so we test every new workload before recommending a switch. <a class="link" href="/research/fine-tuned-4b-model-vs-frontier-models-tool-calling">Read the study</a>, or see <a class="link" href="/research/what-narrow-fine-tuning-cannot-teach">where the approach fails</a>.</p>
      </div>
    </section>

    <section class="section section--rule" id="what-we-do">
      <div class="wrap row">
        <h2>Most AI in production does one job, <em>over and over.</em></h2>
        <div>
        <p class="lede">We train a smaller model on that job, test it against your current model on held-out work, and recommend switching only if it meets your quality bar for less.</p>
        <p class="more"><a class="link" href="/research">Our research</a></p>
        </div>
      </div>
      <div class="wrap">
        <ol class="flow" aria-label="How a pilot works">
          <li><svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21"/></svg><b>Your frontier model</b><span>does the job today</span></li>
          <li><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M10 14h28M10 24h28M10 34h18"/></svg><b>Workload examples</b><span>real inputs and outputs</span></li>
          <li><svg viewBox="0 0 48 48" aria-hidden="true"><circle class="moon" cx="24" cy="24" r="9"/></svg><b>A smaller model</b><span>post-trained on that work</span></li>
          <li><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 9v31M17 41h14M7 12h34M7 12L1 30M7 12l6 18M41 12l-6 18M41 12l6 18M1 30q6 6 12 0M35 30q6 6 12 0"/><circle cx="24" cy="8" r="1.6"/><circle cx="7" cy="26" r="3.3"/><circle class="moon" cx="41" cy="27" r="2.8"/></svg><b>Held-out test</b><span>side by side on quality and cost</span></li>
          <li><svg viewBox="0 0 48 48" aria-hidden="true"><path class="tick" d="M12 25l8 8 16-17"/></svg><b>Deploy if it wins</b><span>or keep what you have</span></li>
        </ol>
      </div>
    </section>

    <section class="section section--ink" id="audit">
      <div class="wrap row">
        <h2>Start with a <em>free audit</em></h2>
        <div>
        <p class="lede">Send 200 to 500 past examples from one workload. We train a small model on them, compare it with your current model, and report modeled monthly savings.</p>
        <p class="more"><a class="link" href="audit.html" data-cta="home-audit">What the audit covers</a> &nbsp; <a class="link" href="ai-spend-calculator.html">Estimate your savings</a></p>
        </div>
      </div>
    </section>

    <section class="section" id="pilots">
      <div class="wrap row">
        <h2>One-month pilots</h2>
        <div>
        <p class="lede">You cover the compute. We build it. Your team tests it on real work.</p>
        <p class="more"><a class="link" href="pilots.html">How pilots work</a></p>
        </div>
      </div>
    </section>

    <section class="section section--rule" id="fit">
      <div class="wrap row">
        <h2>Where it fits</h2>
        <div>
        <p class="lede">Repeated tasks with a clear right answer: tickets, documents, routing, summaries.</p>
        <p class="more"><a class="link" href="guide-replace-frontier-model.html">When to replace a frontier model</a></p>
        </div>
      </div>
    </section>

    <section class="section section--rule" id="team">
      <div class="wrap row">
        <h2>Who we are</h2>
        <div>
{crew()}
        <p class="more"><a class="link" href="team.html">Meet the team</a></p>
        </div>
      </div>
    </section>

{closer()}
  </main>'''
page("index.html", "Ithil Labs: small fine-tuned models that replace frontier APIs",
     "Ithil Labs post-trains small open-weight language models to replace GPT or Claude on one repeated task, and tests them against your current model before you switch.",
     home, schema=[
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Ithil Labs", "publisher": {"@id": f"{SITE}/#org"}},
        {"@type": "Service", "@id": f"{SITE}/#service", "name": "Task-specific language model post-training",
         "serviceType": "LLM fine-tuning, distillation, evaluation and automation", "provider": {"@id": f"{SITE}/#org"},
         "description": "A one-month pilot in which Ithil Labs post-trains a smaller open-weight model on a company's workload, builds the system around it and tests it against the current frontier model. Afterwards the client can buy or lease each workflow's system, priced per workflow.",
         "areaServed": "Worldwide"}], overlay=True)

# ================================================================= APPROACH

# ================================================================= PILOTS
pilots = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>One month to <em>find out.</em></h1>
        <p class="lede">Every engagement starts with a pilot, so you see it work before you commit.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <h2 class="terms">You cover a month of compute. <span>We train a smaller model on your workload and build the system around it.</span> Your team uses it on real work, next to what you run today.</h2>
      </div>
    </section>

    <section class="section section--ink">
      <div class="wrap">
        <h2 class="options__title">Then keep it your way.</h2>
        <div class="options">
          <div><h3>Buy it</h3><p>One flat fee per workflow for the trained model and the system around it, subject to the base model’s license.</p></div>
          <div><h3>Lease it</h3><p>A recurring fee per workflow, and we keep it running for you.</p></div>
        </div>
        <p class="options__note">Pricing is per workflow, so you add workflows one at a time as each proves itself. We agree on the price with you before the pilot starts, and if the system isn’t right, you keep what you have.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap split">
        <h2>Where it runs</h2>
        <div class="prose">
          <p>We serve the model behind an OpenAI-compatible API, on our GPUs or in your own cloud. Switching over means changing a URL, not rewriting your code.</p>
          <p>Every answer is checked. If one fails, that request goes to the frontier model you use today, and we keep watching quality after launch.</p>
        </div>
      </div>
    </section>

    <section class="section section--ink">
      <div class="wrap split">
        <h2>What we need from you</h2>
        <div class="prose">
          <p>Examples of the work, a way to tell a good output from a bad one, and one person who knows the workload.</p>
        </div>
      </div>
      <div class="wrap split">
        <h2>How to start</h2>
        <ol class="steps">
          <li><h3>Answer three questions</h3><p>What your model does, what runs it, and roughly what it costs. <a class="link" href="request.html">It takes about a minute.</a></p></li>
          <li><h3>A short call</h3><p>We look at real examples with you and tell you plainly whether a smaller model is likely to work.</p></li>
          <li><h3>Agree the terms</h3><p>The month’s compute, how we’ll judge quality, and the per-workflow price if you keep it. All settled before work starts.</p></li>
          <li><h3>Run the pilot</h3><p>One month on your real work, side by side with what you use today. Then buy it, lease it, or keep what you have.</p></li>
        </ol>
      </div>
    </section>

{closer(heading="<span class=\"line\">Have a workload in mind?</span> <em class=\"line\">Let’s scope a pilot.</em>")}
  </main>'''
page("pilots.html", "Pilots · Ithil Labs",
     "Ithil Labs pilots run for one month: you cover compute, we train a smaller model and system on your workload, you test it, then buy or lease it, priced per workflow.",
     pilots, current="pilots.html")

# ================================================================= AUDIT (free AI spend audit + booking)
AUDIT_FAQ = [
    ("What is an AI spend audit?",
     "A free test of one AI workload. We train a small open-weight model on 200 to 500 of your past examples, compare its accuracy with the model you run today on examples it never saw, and report a modeled estimate of what switching would save each month."),
    ("What does the audit cost?",
     "Nothing. If the result is good, the usual next step is a paid one-month pilot. You are under no obligation to continue."),
    ("How many examples do you need?",
     "200 to 500 past inputs and outputs from one workload. In our tool-calling study, 400 training examples were enough for a 4B model to beat every prompt we tried on the same model. Your workload may need more, and the audit will show that."),
    ("How is the savings figure calculated?",
     "From your monthly request volume, what you pay per request today, and a modeled serving cost for the small model. It is a modeled figure, not a measurement, and the report lists every assumption behind it."),
    ("How do you handle our examples?",
     "We will agree with you how the examples are shared before any data moves."),
    ("What if the small model is worse than what we use now?",
     "Then the report says so and you keep what you have. We publish our negative results too, including a study where a fine-tuned model scored 0% on categories held out of training."),
    ("Which workloads are worth auditing?",
     "One narrow task that repeats at volume and has a clear right answer: extraction, classification, routing, tool calling, coding against a fixed code set. If your AI bill is small, the audit will probably tell you to stay where you are."),
    ("How long does the audit take?",
     "It depends on how quickly the examples can be shared and how you measure quality. We will give you a date on the call."),
]
audit_faq_items = "\n".join(
    f"""        <details>
          <summary>{html.escape(q)}{PLUS}</summary>
          <div><p>{html.escape(a)}</p></div>
        </details>""" for q, a in AUDIT_FAQ)
if "ITHIL-USERNAME" in BOOKING_URL:
    print("note: BOOKING_URL is still the placeholder; /audit will show the email fallback until it is replaced")
audit = f"""  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <p class="eyebrow">Free. Starts with a 20-minute call.</p>
        <h1>Free AI <em>spend audit</em></h1>
        <p class="lede">Send us 200 to 500 past examples from one AI workload. We train a small model on them, test it against the model you run today, and report what switching would save each month. The savings figure is modeled, and we show every assumption.</p>
        <div class="btn-row">
          <a class="btn" href="#book" data-cta="audit-top">Pick a time <span class="arrow" aria-hidden="true">↓</span></a>
          <a class="link" href="ai-spend-calculator.html">Estimate it yourself first</a>
        </div>
      </div>
    </section>

    <section class="section" id="what-it-is">
      <div class="wrap">
        <div class="section__head">
          <h2>What the audit is</h2>
          <p class="lede">One workload, your own examples, and a side-by-side result you can check.</p>
        </div>
        <ol class="phases">
          <li class="phase">
            <p class="phase__when">Step 1</p>
            <h3>You share examples</h3>
            <p>200 to 500 past inputs and outputs from one workload, plus how you tell a good output from a bad one.</p>
          </li>
          <li class="phase">
            <p class="phase__when">Step 2</p>
            <h3>We train and test</h3>
            <p>We train a small open-weight model on most of them, then score it next to your current model on examples it never saw.</p>
          </li>
          <li class="phase">
            <p class="phase__when">Step 3</p>
            <h3>You get the report</h3>
            <p>Accuracy for both models, the errors we found, and modeled monthly savings at your volume.</p>
          </li>
        </ol>
      </div>
    </section>

    <section class="section section--ink" id="what-you-get">
      <div class="wrap">
        <div class="fit fit--audit">
          <div class="yes">
            <h2 class="h3">What you get</h2>
            <ul>
              <li>{CHECK}Accuracy of the small model next to your current model, on held-out examples from your own workload.</li>
              <li>{CHECK}The failures, with examples, so you can see where it breaks and how badly.</li>
              <li>{CHECK}Modeled monthly savings at your request volume, with the assumptions written down.</li>
              <li>{CHECK}A straight recommendation: move to a pilot, or keep what you have.</li>
            </ul>
          </div>
          <div class="yes">
            <h2 class="h3">What we need from you</h2>
            <ul>
              <li>{CHECK}200 to 500 past examples from one workload: the input, and the output you accepted.</li>
              <li>{CHECK}Your definition of a correct output: a label, a validator, or a short rubric.</li>
              <li>{CHECK}Rough monthly request volume, and the model or provider you use today.</li>
              <li>{CHECK}One person who knows the workload, for a 20-minute call.</li>
            </ul>
          </div>
        </div>
        <p class="options__note">We’ll agree with you how the examples are shared before any data moves.</p>
      </div>
    </section>

    <section class="section" id="evidence">
      <div class="wrap row">
        <h2>Why we think it’s worth 20 minutes</h2>
        <div>
          <div class="big">
            <div class="ours"><b>96.5%</b><span>strict accuracy for a fine-tuned 4B model on 3,000 held-out tool-calling turns from a public benchmark.</span></div>
            <div><b>78 to 91%</b><span>lower modeled serving cost than the two frontier APIs we tested, at 1 million requests a month. Modeled, not measured at a customer.</span></div>
          </div>
          <p class="more">That is one benchmark, not your workload, which is the point of the audit. <a class="link" href="/research">Read the research</a>, including what failed.</p>
        </div>
      </div>
    </section>

    <section class="section section--rule" id="book">
      <div class="wrap">
        <div class="section__head">
          <h2>Book your audit call</h2>
          <p class="lede">20 minutes. We’ll ask what the workload does, your monthly volume, the model you use now, and how you judge a good output.</p>
        </div>
        <div class="booker" id="booker" data-booking-url="{BOOKING_URL}">
          <div class="booker__frame" id="booking-audit" role="region" aria-label="Booking calendar"></div>
          <div class="booker__fallback" id="booker-fallback" hidden>
            <h3>Book by email</h3>
            <p>The calendar isn’t available right now. Email <a class="link" href="mailto:hello@ithillabs.com?subject=AI%20spend%20audit" data-cta="audit-fallback-email">hello@ithillabs.com</a> with two times that work this week and we’ll confirm one.</p>
          </div>
          <noscript><div class="booker__fallback"><h3>Book by email</h3><p>The calendar needs JavaScript. Email <a class="link" href="mailto:hello@ithillabs.com?subject=AI%20spend%20audit">hello@ithillabs.com</a> with two times that work and we’ll confirm one.</p></div></noscript>
        </div>
        <p class="options__note">Booking runs on Calendly. See our <a class="link" href="privacy.html">privacy page</a> for what that means.</p>
      </div>
    </section>

    <section class="section section--rule" id="questions">
      <div class="wrap split">
        <h2>Audit questions</h2>
        <div class="faq">
{audit_faq_items}
        </div>
      </div>
    </section>
  </main>
  <script src="/assets/js/audit.js" defer></script>"""
audit_title = "Free AI spend audit · Ithil Labs"
audit_desc = "Free AI spend audit: we train a small model on 200 to 500 of your past examples, compare accuracy with your current model, and report modeled monthly savings."
page("audit.html", audit_title, audit_desc, audit, current="audit.html", schema=[
    {"@type": "Service", "@id": f"{SITE}/audit#service", "name": "Free AI spend audit", "serviceType": "LLM cost and accuracy audit",
     "provider": {"@id": f"{SITE}/#org"}, "url": f"{SITE}/audit", "areaServed": "Worldwide",
     "description": "Ithil Labs trains a small open-weight model on 200 to 500 of a company's past examples from one AI workload, compares its accuracy with the company's current model on held-out examples, and reports modeled monthly savings.",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "url": f"{SITE}/audit"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Free AI spend audit", "item": f"{SITE}/audit"}]},
    {"@type": "FAQPage", "url": f"{SITE}/audit", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in AUDIT_FAQ]}])

booked = f"""  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>You’re <em>booked.</em></h1>
        <p class="lede">A calendar invite with the call link is on its way to your inbox. If it doesn’t arrive, email <a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a>.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap split">
        <h2>Before the call</h2>
        <div class="prose">
          <p>You don’t need to send anything yet. It helps to have these in mind:</p>
          <ul class="ticks">
            <li>{CHECK}The one workload you’d test first, and what it does.</li>
            <li>{CHECK}Roughly how many requests it handles a month.</li>
            <li>{CHECK}The model or provider behind it today.</li>
            <li>{CHECK}How you tell a good output from a bad one.</li>
            <li>{CHECK}Whether you can export 200 to 500 past inputs and outputs.</li>
          </ul>
          <p>We’ll agree with you how the examples are shared before any data moves.</p>
          <p class="more"><a class="link" href="/research">Read our research</a> &nbsp; <a class="link" href="ai-spend-calculator.html">Try the cost calculator</a></p>
        </div>
      </div>
    </section>
  </main>"""
page("audit/booked.html", "You’re booked · Ithil Labs", "Your AI spend audit call is booked.", booked, noindex=True)

# ================================================================= AI SPEND CALCULATOR
CALC_FAQ = [
    ("How do I calculate what an LLM workload costs per month?",
     "Multiply monthly requests by the cost of one request. One request costs input tokens times the input price plus output tokens times the output price, with prices quoted per million tokens. For example, 1,000,000 requests at 1,500 input and 300 output tokens, priced at $3 and $15 per million, come to $9,000 a month."),
    ("When is a self-hosted fine-tuned model cheaper than an API?",
     "When volume is high enough to cover fixed serving costs. In our tool-calling study, the modeled cost at 1 million requests a month was about $1,200 to $1,700 including $1,000 of monthly overhead, against about $7,600 to $12,900 on the two frontier APIs we tested. Against the cheapest API tiers, self-hosting did not pay off below several million requests a month."),
    ("Are the savings from this calculator guaranteed?",
     "No. They are modeled from your inputs and from throughput we measured on one benchmark with short requests. Long prompts cost more to serve, and a saving only counts if the smaller model holds your accuracy. The free AI spend audit measures both on your own examples."),
    ("Does the calculator send my numbers anywhere?",
     "No. The arithmetic runs in your browser and the values you type are not sent to us."),
]
calc_faq_items = "\n".join(
    f"""            <details>
              <summary>{html.escape(q)}{PLUS}</summary>
              <div><p>{html.escape(a)}</p></div>
            </details>""" for q, a in CALC_FAQ)
calc_page = f"""  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <p class="eyebrow">Free. Runs in your browser.</p>
        <h1>AI spend <em>calculator</em></h1>
        <p class="lede">Enter what one AI workload costs you today. See a modeled monthly cost for a fine-tuned small model doing the same job, and whether switching is worth testing.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap calc-grid">
        <form class="calc-form form" id="calc" novalidate>
          <fieldset>
            <legend>Your workload today</legend>
            <div class="field field--wide">
              <label for="req">Requests per month</label>
              <input id="req" type="number" inputmode="numeric" min="0" step="1000" value="1000000">
            </div>
            <div class="field">
              <label for="tin">Input tokens per request</label>
              <input id="tin" type="number" inputmode="numeric" min="0" step="50" value="1500">
            </div>
            <div class="field">
              <label for="tout">Output tokens per request</label>
              <input id="tout" type="number" inputmode="numeric" min="0" step="10" value="300">
            </div>
            <div class="field">
              <label for="pin">Input price, $ per 1M tokens</label>
              <input id="pin" type="number" inputmode="decimal" min="0" step="0.01" value="3">
            </div>
            <div class="field">
              <label for="pout">Output price, $ per 1M tokens</label>
              <input id="pout" type="number" inputmode="decimal" min="0" step="0.01" value="15">
            </div>
            <div class="field field--wide">
              <label for="bill">Or your monthly bill for this workload, $ <span class="opt">(optional)</span></label>
              <input id="bill" type="number" inputmode="decimal" min="0" step="100" placeholder="Overrides the token math" aria-describedby="bill-hint">
              <p class="hint" id="bill-hint">The prices above are examples. Use your provider’s list prices, or enter the bill.</p>
            </div>
          </fieldset>
          <details>
            <summary>Small-model assumptions</summary>
            <div class="calc-form__inner">
              <div class="field">
                <label for="overhead">Overhead, $ a month</label>
                <input id="overhead" type="number" inputmode="decimal" min="0" step="100" value="1000">
              </div>
              <div class="field">
                <label for="slo">Serving, low, $ per 1M requests</label>
                <input id="slo" type="number" inputmode="decimal" min="0" step="10" value="200">
              </div>
              <div class="field">
                <label for="shi">Serving, high, $ per 1M requests</label>
                <input id="shi" type="number" inputmode="decimal" min="0" step="10" value="700">
              </div>
            </div>
          </details>
        </form>

        <div class="panel" aria-live="polite">
          <h2>Modeled estimate</h2>
          <dl>
            <div class="result"><dt>You pay today, per month</dt><dd id="out-cur">$9,000<small id="out-cur-note">$9.00 per 1,000 requests, from tokens and prices</small></dd></div>
            <div class="result"><dt>Fine-tuned small model, modeled, per month</dt><dd id="out-small">$1,200 to $1,700<small>Overhead plus serving. Modeled, not measured on your workload.</small></dd></div>
            <div class="result result--key"><dt>Modeled monthly saving</dt><dd id="out-save">$7,300 to $7,800<small id="out-save-note">81% to 87% lower, modeled</small></dd></div>
          </dl>
          <p class="verdict" id="out-verdict">Worth testing. The saving only counts if a small model holds your accuracy, and that is what the free audit measures on your own examples.</p>
          <p class="fine" id="out-be">Break-even at your cost per request: about 160,000 requests a month.</p>
          {audit_btn("calculator", label="Test it on your data, free")}
          <p class="fine">Every figure here is modeled from the numbers you enter and the assumptions below. None of it is a quote or a measured result.</p>
        </div>
      </div>
    </section>

    <section class="section section--rule">
      <div class="wrap">
        <article class="article">
          <h2 style="margin-top:0">How the estimate works</h2>
          <p><strong>What you pay today</strong> is requests times the cost of one request: input tokens times the input price, plus output tokens times the output price. If you enter a monthly bill, we use that instead.</p>
          <p><strong>The small-model cost</strong> is a fixed monthly overhead plus a serving cost. Serving is a low-to-high range per million requests, and it never drops below one million requests’ worth, because a GPU costs money whether or not it is busy.</p>
          <p><strong>The modeled saving</strong> is the difference. It is shown as a range because the serving cost is a range.</p>

          <h2>Where the defaults come from</h2>
          <p>They come from the cost section of <a class="link" href="/research/fine-tuned-4b-model-vs-frontier-models-tool-calling">our tool-calling study</a>. There, a fine-tuned 4B model served 72.5 requests a second on one H100 at full load, a floor of about $0.017 per 1,000 requests in GPU time alone. That floor is not an all-in price. With $1,000 a month of overhead, the modeled cost at 1 million requests a month was about $1,200 to $1,700. The two frontier APIs we tested cost $7.61 and $12.87 per 1,000 requests on the same task, so the modeled cost was 78 to 91% lower. No customer has measured these savings.</p>

          <h2>What it leaves out</h2>
          <ul>
            <li><strong>Accuracy.</strong> A cheaper model that gets more answers wrong is not a saving. The calculator cannot tell you whether a small model can do your task.</li>
            <li><strong>Request size.</strong> The study used short tool-calling requests. Long documents take more GPU time per request, so raise the serving range if your prompts are long.</li>
            <li><strong>Cheaper API tiers.</strong> In the same study, cheaper API models cost $0.14 to $0.47 per 1,000 requests with lower accuracy on the task. If one of those is good enough for you, it will usually beat self-hosting below several million requests a month.</li>
            <li><strong>One-off work.</strong> Collecting examples, building the test set and integrating the model are not in the monthly figure.</li>
          </ul>

          <h2>From an estimate to a measurement</h2>
          <p>The <a class="link" href="audit.html" data-cta="calculator-body">free AI spend audit</a> replaces the assumptions with numbers from your workload. We train a small model on 200 to 500 of your past examples, compare its accuracy with your current model on examples it never saw, and report modeled monthly savings at your volume.</p>

          <h2>Common questions</h2>
          <div class="faq">
{calc_faq_items}
          </div>
        </article>
      </div>
    </section>

{closer()}
  </main>
  <script src="/assets/js/calculator.js" defer></script>"""
calc_title = "AI spend calculator: API cost vs a fine-tuned small model"
calc_desc = "Free calculator: enter your monthly requests, tokens and API prices to see a modeled cost for a fine-tuned small model, and whether switching is worth testing."
page("ai-spend-calculator.html", f"{calc_title} · Ithil Labs", calc_desc, calc_page, current="ai-spend-calculator.html", schema=[
    {"@type": "WebApplication", "@id": f"{SITE}/ai-spend-calculator#app", "name": "AI spend calculator", "url": f"{SITE}/ai-spend-calculator",
     "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
     "description": calc_desc, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@id": f"{SITE}/#org"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "AI spend calculator", "item": f"{SITE}/ai-spend-calculator"}]},
    {"@type": "FAQPage", "url": f"{SITE}/ai-spend-calculator", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in CALC_FAQ]}])

# ================================================================= GLOSSARY
# Plain definitions answer engines can quote. Each term links to the page that goes deeper.
GLOSSARY = [
    ("AI spend audit", "A check of what one AI workload costs and whether a cheaper model can do it at the same quality. It ends with an accuracy comparison on held-out examples and a modeled monthly saving.", "/blog/what-is-an-ai-spend-audit"),
    ("Small language model", "A language model with a few billion parameters or fewer, small enough to train and serve on a single GPU. On one narrow task a fine-tuned small model can come close to much larger models; test it on your own held-out examples. On broad tasks it usually cannot.", "/blog/how-small-can-a-fine-tuned-model-be"),
    ("Frontier model", "The largest general-purpose models from providers such as OpenAI, Anthropic and Google, usually reached through a paid API and billed per token.", "/blog/small-models-vs-frontier-models"),
    ("Open-weight model", "A model whose trained weights are published, so anyone can download, fine-tune and run it under the terms of its license. Qwen, Llama, Mistral and Gemma are open-weight families.", "/blog/open-weight-vs-closed-models"),
    ("Fine-tuning", "Further training of an existing model on examples of one task so it does that task better or more cheaply. It changes the model's weights, unlike prompting.", "/blog/is-fine-tuning-worth-it"),
    ("Post-training", "Training done to a model after pretraining, such as supervised fine-tuning, preference training and reinforcement learning. Task-specific post-training aims one model at one job.", "/blog/what-is-task-specific-post-training"),
    ("LoRA", "Low-rank adaptation. A fine-tuning method that trains a small set of added weights while the base model stays frozen, which cuts memory and training cost.", "/blog/lora-vs-full-fine-tuning"),
    ("Distillation", "Training a smaller model to copy the outputs of a larger one on a task, so the small model can stand in for the large one.", "/blog/what-is-llm-distillation"),
    ("Function calling", "Also called tool calling. The model decides whether to call a tool and returns the function name and arguments as structured data for software to run.", "/blog/small-language-model-for-function-calling"),
    ("Structured output", "Model output that must follow a fixed format, usually JSON matching a schema, so other software can read it.", "/blog/constrained-decoding-structured-output"),
    ("Constrained decoding", "Restricting which tokens a model may produce so its output always fits a grammar or schema. It guarantees the format. The content can still be wrong.", "/blog/constrained-decoding-structured-output"),
    ("Held-out test set", "Examples kept out of training and used only to score the model. A result on held-out data is the honest estimate of how a model handles new inputs.", "/blog/how-to-evaluate-a-model-replacement"),
    ("Strict accuracy", "A scoring rule where an answer counts only if every part is right. For a tool call that means the decision to call, the function and every argument.", "/research/fine-tuned-4b-model-vs-frontier-models-tool-calling"),
    ("Prompt engineering", "Improving results by changing the instructions and examples sent to a model, without training it. Cheaper to try than fine-tuning, and often the right first step.", "/blog/prompt-engineering-vs-fine-tuning"),
    ("Retrieval-augmented generation (RAG)", "Looking up relevant documents at request time and adding them to the prompt. It suits changing knowledge; fine-tuning suits a repeated behaviour.", "/blog/fine-tuning-vs-rag"),
    ("Cost per 1,000 requests", "What a model costs to answer a thousand requests of a given size. It makes API pricing and self-served GPU cost comparable.", "/blog/llm-cost-per-1000-requests"),
    ("Inference cost", "The running cost of using a trained model: API fees, or GPU time and the people and systems that keep it serving.", "/blog/how-to-reduce-llm-inference-costs"),
]

GLOSSARY_FAQ = [
    ("What is the difference between a small language model and a frontier model?", "Size and scope. A frontier model is a very large general model reached through an API. A small language model has a few billion parameters and, once fine-tuned, is aimed at one task, where it can be much cheaper to run."),
    ("Is fine-tuning the same as training a model from scratch?", "No. Fine-tuning starts from a model that is already trained and adjusts it with examples of one task. Training from scratch costs far more and is rarely needed."),
]

def glossary_page():
    rows = "\n".join(f'''          <div id="{re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")}">
            <dt>{t}</dt>
            <dd>{d} <a class="link" href="{u}">Read more</a></dd>
          </div>''' for t, d, u in GLOSSARY)
    main = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>LLM cost and fine-tuning glossary</h1>
        <p class="lede">Plain definitions of the terms that come up when you compare AI models, cut API spend or fine-tune a small model.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <dl class="termlist">
{rows}
        </dl>
        <div class="faq" style="margin-top:56px">
{faq_block(GLOSSARY_FAQ)}
        </div>
      </div>
    </section>

{closer()}
  </main>'''
    url = f"{SITE}/glossary"
    terms = {"@type": "DefinedTermSet", "@id": f"{url}#terms", "name": "LLM cost and fine-tuning glossary", "url": url,
             "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d, "url": f"{SITE}{u}",
                                 "inDefinedTermSet": f"{url}#terms"} for t, d, u in GLOSSARY]}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Glossary", "item": url}]}
    faqpage = {"@type": "FAQPage", "url": url, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GLOSSARY_FAQ]}
    page("glossary.html", "LLM cost and fine-tuning glossary · Ithil Labs",
         "Plain definitions of small language models, fine-tuning, LoRA, distillation, function calling, constrained decoding, held-out tests and LLM cost per 1,000 requests.",
         main, schema=[terms, crumbs, faqpage])


# ================================================================= TEAM
founders = [{"@type": "Person", "name": p["name"], "alumniOf": {"@type": "CollegeOrUniversity", "name": "Texas A&M University"},
             "sameAs": [u for _, u in p["links"]], "worksFor": {"@id": f"{SITE}/#org"}} for p in TEAM]
team = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>The team</h1>
        <p class="lede">Ithil Labs is built by three engineers at Texas A&amp;M. We’ve built AI that physicians use, and data systems for startups in legal tech and clinic billing.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
{team_grid(hl="h2")}
      </div>
    </section>

{closer(heading="<span class=\"line\">Want to work with us?</span> <em class=\"line\">Start with a pilot.</em>", lede="Tell us about the workload, and we’ll get back to you about next steps.")}
  </main>'''
page("team.html", "Team · Ithil Labs",
     "Meet the Ithil Labs team: Shivam Kanodia, Amritaraj Nair and Raghavsai Tirupati, engineers at Texas A&M building task-specific language models.",
     team, current="team.html", schema=[{"@type": "AboutPage", "url": f"{SITE}/team", "about": {"@id": f"{SITE}/#org"}, "mentions": founders}])

# ================================================================= FAQ
faq_items = "\n".join(
    f'''        <details>
          <summary>{html.escape(q)}{PLUS}</summary>
          <div><p>{html.escape(a)}</p></div>
        </details>''' for q, a in FAQ)
faq = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>Questions, answered</h1>
        <p class="lede">What we do, how pilots work, and when a smaller model is the right call.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap"><div class="faq">
{faq_items}
      </div></div>
    </section>

{closer()}
  </main>'''
page("faq.html", "FAQ · Ithil Labs",
     "Answers about Ithil Labs: fine-tuning smaller open-weight models to replace GPT or Claude on a specific workload, how pilots work, and what happens after.",
     faq, current="faq.html", schema=[{"@type": "FAQPage", "url": f"{SITE}/faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}])

# ================================================================= GUIDE
guide_title = "When to replace GPT or Claude with a smaller fine-tuned model"
guide_desc = "A practical checklist for deciding when a smaller fine-tuned open-weight model can replace a frontier model like GPT or Claude, and how to test it before switching."
guide = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>{guide_title}</h1>
        <p class="lede">A smaller open-weight model fine-tuned on your task can replace a frontier model when the task is narrow, repeated, high-volume and measurable. If any of those is missing, keep the frontier model. Either way, test the replacement on held-out examples before you switch.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <article class="article">
          <p class="meta">Ithil Labs · Updated December 7, 2026</p>

          <h2>The short answer</h2>
          <p>Frontier models like GPT, Claude and Gemini are built to handle almost anything, and their price reflects that. Most production workloads don’t need almost anything. They need one job done the same way thousands or millions of times. For that kind of job, a smaller model trained on examples of the job is often enough, and it is much cheaper to run.</p>

          <h2>Is your workload a good candidate?</h2>
          <ol>
            <li><strong>It’s one narrow task.</strong> Classification, extraction, routing, tagging, structured summarization or a fixed transformation. Not open-ended conversation.</li>
            <li><strong>It runs at volume.</strong> Inference spend is a real line item, so a lower cost per request adds up. Low-volume tasks rarely repay the effort.</li>
            <li><strong>You can measure quality.</strong> You have labeled examples, a scoring rubric or an existing evaluation that tells you whether an output is right.</li>
            <li><strong>You have examples.</strong> Logged inputs and outputs from the current model, or examples you can label, to train on and to hold out for testing.</li>
            <li><strong>The task is stable.</strong> Requirements don’t change every week. A trained model learns the task as it was when the examples were collected.</li>
          </ol>
          <p>Latency and vendor independence are extra reasons to switch. An open-weight model doesn’t change under you when a provider updates or retires a model.</p>

          <h2>When not to replace your frontier model</h2>
          <ul>
            <li>The task needs broad world knowledge or open-ended reasoning across many topics.</li>
            <li>You have no reliable way to tell a good output from a bad one.</li>
            <li>Volume is low enough that the frontier bill doesn’t matter.</li>
            <li>The prompt and requirements are still changing quickly.</li>
          </ul>

          <h2>How to test a replacement before switching</h2>
          <ol>
            <li><strong>Hold out a test set.</strong> Set aside real workload examples that the smaller model never sees during training.</li>
            <li><strong>Score both models the same way.</strong> Run your current frontier model and the candidate on the held-out set, and score both with your quality measure.</li>
            <li><strong>Compare cost per request.</strong> Include hosting and serving, not just token prices.</li>
            <li><strong>Set the bar first.</strong> Decide what quality is acceptable before you see the results, and go live only if the candidate meets it and costs less.</li>
          </ol>

          <h2>Post-training, fine-tuning and distillation</h2>
          <p><strong>Post-training</strong> is any training after a model’s initial pre-training. <strong>Fine-tuning</strong> on examples of your task is one form of it. <strong>Distillation</strong> trains a smaller model on a larger model’s outputs, which is a natural fit when a frontier model is already doing the job.</p>

          <h2>How Ithil Labs does this</h2>
          <p>Ithil Labs post-trains smaller open-weight models on examples from your workload, builds the system around them, and compares each candidate with your frontier model on held-out work for quality and cost. In <a class="link" href="/research/fine-tuned-4b-model-vs-frontier-models-tool-calling">our tool-calling study</a>, a fine-tuned 4B model reached 95.7% strict accuracy on tools it never saw, for $3.09 of GPU time on the training run. That is one benchmark. To see what happens on your workload, start with the <a class="link" href="audit.html" data-cta="guide">free AI spend audit</a>, then a <a class="link" href="pilots.html">one-month pilot</a>.</p>
        </article>
      </div>
    </section>

{closer()}
  </main>'''
page("guide-replace-frontier-model.html", f"{guide_title} · Ithil Labs", guide_desc, guide, og_type="article", schema=[{
    "@type": "Article", "headline": guide_title, "description": guide_desc,
    "url": f"{SITE}/guide-replace-frontier-model", "datePublished": "2026-12-06", "dateModified": UPDATED,
    "image": f"{SITE}/assets/img/og.jpg", "author": {"@id": f"{SITE}/#org"}, "publisher": {"@id": f"{SITE}/#org"},
    "about": ["LLM fine-tuning", "model distillation", "inference cost reduction", "open-weight language models"]}])

# ================================================================= CONTACT (request.html)
contact = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>Start a pilot</h1>
        <p class="lede">Three quick questions about the workload you’d like to move off a frontier model. It takes about a minute, and a founder will reply by email to set up a short call. Want numbers first? The <a class="link" href="audit.html" data-cta="request">free AI spend audit</a> tests it on your own examples.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap form-grid">
        <form class="form form--steps" id="pilot-form" action="/api/pilot" method="post" novalidate>
          <div class="steps-progress" aria-hidden="true"><span></span></div>
          <p class="steps-count" id="steps-count" aria-live="polite"></p>

          <fieldset class="step" data-step="1">
            <legend tabindex="-1">What does your model do today?</legend>
            <div class="choices">
              <label class="choice"><input type="radio" name="task" value="Classification or tagging"><span>Classification or tagging</span></label>
              <label class="choice"><input type="radio" name="task" value="Extracting data from documents"><span>Extracting data from documents</span></label>
              <label class="choice"><input type="radio" name="task" value="Routing or triage"><span>Routing or triage</span></label>
              <label class="choice"><input type="radio" name="task" value="Summaries"><span>Summaries</span></label>
              <label class="choice"><input type="radio" name="task" value="Other"><span>Other</span></label>
            </div>
            <div class="field other" data-other="task">
              <label for="task-other">What does it do?</label>
              <input id="task-other" name="task_other" type="text" maxlength="60" autocomplete="off" placeholder="e.g. matching invoices to purchase orders">
            </div>
            <p class="error" id="task-error" aria-live="polite"></p>
            <div class="step-nav"><button class="btn" type="button" data-next>Next {ARROW}</button></div>
          </fieldset>

          <fieldset class="step" data-step="2">
            <legend tabindex="-1">What runs it, and what does it cost?</legend>
            <p class="step-q" id="model-q">Which model?</p>
            <div class="choices" role="radiogroup" aria-labelledby="model-q">
              <label class="choice"><input type="radio" name="model" value="OpenAI (GPT)"><span>OpenAI (GPT)</span></label>
              <label class="choice"><input type="radio" name="model" value="Anthropic (Claude)"><span>Anthropic (Claude)</span></label>
              <label class="choice"><input type="radio" name="model" value="Google (Gemini)"><span>Google (Gemini)</span></label>
              <label class="choice"><input type="radio" name="model" value="An open-weight model"><span>An open-weight model</span></label>
              <label class="choice"><input type="radio" name="model" value="Other"><span>Other</span></label>
              <label class="choice"><input type="radio" name="model" value="Not sure"><span>Not sure</span></label>
            </div>
            <div class="field other" data-other="model">
              <label for="model-other">Which one?</label>
              <input id="model-other" name="model_other" type="text" maxlength="60" autocomplete="off" placeholder="e.g. Mistral Large, Llama 3.1 70B">
            </div>
            <p class="step-q" id="spend-q">Roughly how much a month?</p>
            <div class="choices" role="radiogroup" aria-labelledby="spend-q">
              <label class="choice"><input type="radio" name="spend" value="Under $1k"><span>Under $1k</span></label>
              <label class="choice"><input type="radio" name="spend" value="$1k–$10k"><span>$1k–$10k</span></label>
              <label class="choice"><input type="radio" name="spend" value="$10k–$50k"><span>$10k–$50k</span></label>
              <label class="choice"><input type="radio" name="spend" value="$50k+"><span>$50k+</span></label>
              <label class="choice"><input type="radio" name="spend" value="Not sure"><span>Not sure</span></label>
            </div>
            <p class="error" id="step2-error" aria-live="polite"></p>
            <div class="step-nav"><button class="btn btn--ghost" type="button" data-back>Back</button><button class="btn" type="button" data-next>Next {ARROW}</button></div>
          </fieldset>

          <fieldset class="step" data-step="3">
            <legend tabindex="-1">Where should we send the pilot plan?</legend>
            <div class="field">
              <label for="name">Name</label>
              <input id="name" name="name" type="text" autocomplete="name" required aria-describedby="name-error">
              <p class="error" id="name-error" aria-live="polite"></p>
            </div>
            <div class="field">
              <label for="email">Work email</label>
              <input id="email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="email-error">
              <p class="error" id="email-error" aria-live="polite"></p>
            </div>
            <div class="field">
              <label for="company">Company</label>
              <input id="company" name="company" type="text" autocomplete="organization" required aria-describedby="company-error">
              <p class="error" id="company-error" aria-live="polite"></p>
            </div>
            <div class="field">
              <label for="workload">Anything else we should know? <span class="opt">(optional)</span></label>
              <textarea id="workload" name="workload" placeholder="How you judge a good output, volumes, deadlines."></textarea>
            </div>
            <div class="hp" aria-hidden="true"><label for="website">Leave this empty</label><input id="website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
            <div class="step-nav"><button class="btn btn--ghost" type="button" data-back>Back</button><button class="btn" type="submit">Send {ARROW}</button></div>
            <p class="note" id="form-status" role="status" aria-live="polite"></p>
          </fieldset>
        </form>

        <aside class="contact-aside">
          <h2 class="h3" style="font-size:30px">Prefer email?</h2>
          <p class="lede" style="font-size:18px;margin-top:14px">Write to us directly. A sentence or two about the workload is plenty to start.</p>
          <dl>
            <div><dt>Email</dt><dd><a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a></dd></div>
            <div><dt>How pilots work</dt><dd><a class="link" href="pilots.html">One month, then buy or lease</a></dd></div>
            <div><dt>Common questions</dt><dd><a class="link" href="faq.html">FAQ</a></dd></div>
          </dl>
        </aside>
      </div>
    </section>
  </main>
  <script>
    (() => {{
      const form = document.getElementById('pilot-form');
      const steps = [...form.querySelectorAll('.step')];
      const count = document.getElementById('steps-count');
      const bar = form.querySelector('.steps-progress span');
      let at = 0;
      const choice = (name) => (form.querySelector(`input[name="${{name}}"]:checked`) || {{}}).value || '';
      const otherText = (name) => {{ const el = form.elements[name + '_other']; return el ? el.value.trim() : ''; }};
      // The answer sent: the chip's label, or "Other: what they typed"
      const picked = (name) => choice(name) === 'Other' ? (otherText(name) ? 'Other: ' + otherText(name) : '') : choice(name);
      const missingOther = (name) => choice(name) === 'Other' && !otherText(name);

      // Steps 1 and 2: a choice must be made before moving on
      const stepRules = [
        () => missingOther('task') ? 'Tell us in a few words what it does.' : (picked('task') ? '' : 'Pick the closest one.'),
        () => missingOther('model') ? 'Tell us which model.' : ((picked('model') && picked('spend')) ? '' : 'Pick one of each. “Not sure” is fine.'),
      ];
      const stepErr = [document.getElementById('task-error'), document.getElementById('step2-error')];

      const show = (i, focus = true) => {{
        at = i;
        steps.forEach((s, n) => {{ s.hidden = n !== i; }});
        count.textContent = `Step ${{i + 1}} of ${{steps.length}}`;
        bar.style.width = `${{((i + 1) / steps.length) * 100}}%`;
        if (focus) steps[i].querySelector(i === 2 ? 'input' : 'legend').focus();
      }};
      const next = () => {{
        const msg = stepRules[at] ? stepRules[at]() : '';
        stepErr[at].textContent = msg;
        if (!msg) show(at + 1);
      }};
      form.querySelectorAll('[data-next]').forEach((b) => b.addEventListener('click', next));
      form.querySelectorAll('[data-back]').forEach((b) => b.addEventListener('click', () => show(at - 1)));

      // A tap or click on a choice moves on by itself once the step is complete.
      // Keyboard users (arrow keys, space) keep control and press Next.
      form.querySelectorAll('.choice').forEach((c) => c.addEventListener('click', (e) => {{
        if (e.detail === 0) return;
        stepErr[at].textContent = '';
        setTimeout(() => {{ if (!stepRules[at]()) next(); }}, 220);
      }}));

      // "Other" opens a short text box under its question
      form.querySelectorAll('.other').forEach((box) => {{
        const name = box.dataset.other;
        const input = box.querySelector('input');
        const sync = (focus) => {{
          const open = choice(name) === 'Other';
          box.classList.toggle('is-open', open);
          if (open && focus) input.focus();
        }};
        form.querySelectorAll(`input[name="${{name}}"]`).forEach((r) => r.addEventListener('change', () => sync(true)));
        input.addEventListener('input', () => {{ stepErr[at].textContent = ''; }});
        input.addEventListener('keydown', (e) => {{ if (e.key === 'Enter') {{ e.preventDefault(); next(); }} }});
        sync(false);
      }});

      form.classList.add('is-steps');
      show(0, false);

      // Step 3: contact details
      const rules = {{
        name: (el) => el.value.trim() ? '' : 'Enter your name.',
        email: (el) => !el.value.trim() ? 'Enter your work email.' : (!/^\\S+@\\S+\\.\\S+$/.test(el.value.trim()) ? 'Enter an email like name@company.com.' : ''),
        company: (el) => el.value.trim() ? '' : 'Enter your company name.',
      }};
      const shown = new Set();
      const check = (name) => {{
        const el = form.elements[name];
        const msg = rules[name](el);
        document.getElementById(name + '-error').textContent = msg;
        el.setAttribute('aria-invalid', msg ? 'true' : 'false');
        msg ? shown.add(name) : shown.delete(name);
        return !msg;
      }};
      Object.keys(rules).forEach((name) => {{
        const el = form.elements[name];
        el.addEventListener('blur', () => {{ if (el.value.trim() || shown.has(name)) check(name); }});
        el.addEventListener('input', () => {{ if (shown.has(name)) check(name); }});
      }});
      form.addEventListener('submit', (e) => {{
        e.preventDefault();
        if (at < 2) return next();
        const ok = Object.keys(rules).map(check);
        if (ok.includes(false)) {{ form.querySelector('[aria-invalid="true"]').focus(); return; }}
        const f = form.elements;
        const btn = form.querySelector('button[type="submit"]');
        const status = document.getElementById('form-status');
        const data = {{ task: picked('task'), model: picked('model'), spend: picked('spend'), name: f.name.value.trim(), email: f.email.value.trim(), company: f.company.value.trim(), workload: f.workload.value.trim(), website: f.website.value }};
        btn.disabled = true; status.textContent = 'Sending…';
        fetch('/api/pilot', {{ method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify(data) }})
          .then((r) => {{ if (!r.ok) throw new Error(); form.innerHTML = '<h2 class="h3" style="font-size:30px">Thanks, ' + data.name.replace(/[<>&"]/g, '') + '.</h2><p class="lede" style="font-size:18px;margin-top:14px">We have your answers and will reply by email with next steps.</p>'; }})
          .catch(() => {{ btn.disabled = false; status.innerHTML = 'That didn’t send. Please email us at <a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a>.'; }});
      }});
    }})();
  </script>'''
page("request.html", "Start a pilot · Ithil Labs",
     "Tell Ithil Labs about a workload where you’d like to replace a frontier model with a smaller, fine-tuned one. Pilots run for one month.",
     contact, current="request.html", schema=[{"@type": "ContactPage", "url": f"{SITE}/request", "about": {"@id": f"{SITE}/#org"}}])

# ================================================================= USE CASES

# ================================================================= PRIVACY
privacy = f'''  <main id="main">
    <section class="page-head">
      <div class="wrap">
        <h1>Privacy</h1>
        <p class="lede">The short version: we only collect what you send us, and we only use it to talk to you about working together.</p>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        <article class="article">
          <p class="meta">Last updated December 9, 2026</p>
          <h2>What we collect</h2>
          <p>When you contact us by email or through the pilot form, we receive what you choose to send: usually your name, work email, company and a description of your workload. When you submit the pilot form, our server passes what you entered to our email provider (Resend), which delivers it to our team’s inbox. The website itself doesn’t keep a copy.</p>
          <p>We use Vercel Web Analytics to count visits, see which pages are read, and count clicks on booking buttons and completed bookings. It doesn’t use cookies and doesn’t identify you personally. This site uses no advertising cookies. Like most websites, our hosting provider (Vercel) also keeps standard server logs, such as IP addresses and the pages requested, to run and secure the site.</p>
          <h2>Booking a call</h2>
          <p>The calendar on our audit page is provided by Calendly and loads from their servers. If you book a call, the details you enter (such as your name, email, company and answers to the booking questions) go to Calendly, which sends them to us and adds the meeting to our calendar. Calendly handles that information under its own privacy policy.</p>
          <h2>How we use it</h2>
          <p>We use what you send to reply to you, understand your workload and scope a pilot. We don’t sell your information or share it with anyone for marketing.</p>
          <h2>Data from pilots</h2>
          <p>Any data you share during a pilot is covered by the agreement we sign with you for that pilot, which sets out how it’s stored, used and deleted.</p>
          <h2>Your choices</h2>
          <p>To see, correct or delete what we have about you, email <a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a>.</p>
        </article>
      </div>
    </section>
  </main>'''
page("privacy.html", "Privacy · Ithil Labs", "What Ithil Labs collects when you contact us, how we use it, that we never sell it, and how data shared during a pilot is protected by its own agreement.", privacy)

# ================================================================= 404
notfound = f'''  <main id="main">
    <section class="page-head" style="border-bottom:0;min-height:60vh">
      <div class="wrap">
        <h1>Nothing up here <em>but sky.</em></h1>
        <p class="lede">That page doesn’t exist, or it moved.</p>
        <div class="btn-row" style="margin-top:36px">
          <a class="btn" href="/">Back to home {ARROW}</a>
          <a class="link" href="faq.html">Read the FAQ</a>
        </div>
      </div>
    </section>
  </main>'''
page("404.html", "Page not found · Ithil Labs", "This page doesn’t exist.", notfound, noindex=True)
# ================================================================= SITEMAP
# ================================================================= RESEARCH AND BLOG
# Article bodies live in tools/content/<name>.html; everything around them comes from here.
CONTENT = HERE / "content"

def human_date(d):
    y, m, day = d.split("-")
    return f'{["January","February","March","April","May","June","July","August","September","October","November","December"][int(m)-1]} {int(day)}, {y}'

def faq_block(items):
    return "\n".join(f'''            <details>
              <summary>{html.escape(q)}{PLUS}</summary>
              <div><p>{html.escape(a)}</p></div>
            </details>''' for q, a in items)

def post(section, slug, title, desc, lede, date, label, body, faq, kind="BlogPosting", extra=None, cite=None, related=None):
    path, url = f"{section}/{slug}.html", f"{SITE}/{section}/{slug}"
    LASTMOD[path] = date
    related_html = "" if not related else "\n          <h2>Keep reading</h2>\n          <ul class=\"related\">\n" + "\n".join(
        f'            <li><a class="link" href="{u}">{t}</a></li>' for u, t in related) + "\n          </ul>"
    content = (CONTENT / body).read_text()
    cite_html = f'''
          <h2>Cite this work</h2>
          <pre class="cite">{html.escape(cite)}</pre>''' if cite else ""
    main = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <p class="small"><a class="link" href="/{section}">{section.capitalize()}</a></p>
        <h1 style="max-width:20ch;margin-top:18px">{title}</h1>
        <p class="lede">{lede}</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <article class="article">
          <p class="meta">{label}<time datetime="{date}">{human_date(date)}</time></p>
{content}
          <aside class="callout">
            <p><strong>Want this tested on your own workload?</strong> The free AI spend audit trains a small model on 200 to 500 of your past examples and compares it with the model you run today.</p>
            <p><a class="link" href="/audit" data-cta="article">See how the audit works</a> &nbsp; <a class="link" href="/ai-spend-calculator">Estimate your savings</a></p>
          </aside>
          <h2>Common questions</h2>
          <div class="faq">
{faq_block(faq)}
          </div>{related_html}{cite_html}
        </article>
      </div>
    </section>

{closer()}
  </main>'''
    article = {"@type": kind, "headline": title, "description": desc, "url": url, "mainEntityOfPage": url,
               "datePublished": date, "dateModified": date, "inLanguage": "en", "image": og_image(f"{section}/{slug}"),
               "author": {"@id": f"{SITE}/#org"}, "publisher": {"@id": f"{SITE}/#org"}, "isPartOf": {"@id": f"{SITE}/#website"}, **(extra or {})}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": section.capitalize(), "item": f"{SITE}/{section}"},
        {"@type": "ListItem", "position": 3, "name": title, "item": url}]}
    faqpage = {"@type": "FAQPage", "url": url, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    page(path, f"{title} · Ithil Labs", desc, main, current=f"/{section}", schema=[article, crumbs, faqpage], og_type="article")
    return dict(slug=slug, title=title, date=date, desc=desc, section=section)

def listing(section, title, lede, entries, after="", desc=None):
    rows = "\n".join(f'''          <li>
            <span class="when">{e.get("when") or human_date(e["date"])}</span>
            <div>
              <h2>{f'<a href="/{section}/{e["slug"]}">{e["title"]}</a>' if e.get("slug") else e["title"]}</h2>
              <p>{e["summary"]}</p>{f'''
              <a class="read" href="/{section}/{e["slug"]}" tabindex="-1" aria-hidden="true">Read more {ARROW}</a>''' if e.get("slug") else ""}
            </div>
          </li>''' for e in entries)
    main = f'''  <main id="main">
    <section class="page-head page-head--glow">
      <div class="wrap">
        <h1>{title}</h1>
        <p class="lede">{lede}</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <ol class="entries">
{rows}
        </ol>{after}
      </div>
    </section>

{closer()}
  </main>'''
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{section}/{e['slug']}", "name": e["title"]}
             for i, e in enumerate(x for x in entries if x.get("slug"))]
    page(f"{section}.html", f"{title} · Ithil Labs", desc or lede, main, current=f"/{section}", schema=[
        {"@type": "CollectionPage", "url": f"{SITE}/{section}", "name": f"Ithil Labs {title}", "description": lede,
         "publisher": {"@id": f"{SITE}/#org"}, "mainEntity": {"@type": "ItemList", "itemListElement": items}}])

STUDY = {"@type": "Organization", "@id": f"{SITE}/#org"}
r1 = post("research", "fine-tuned-4b-model-vs-frontier-models-tool-calling",
    "A fine-tuned 4B model matches frontier models on tool calling",
    "A Qwen3-4B model fine-tuned with LoRA reached 95.7% strict accuracy on unseen tool schemas, level with Claude Opus 5.5 and Gemini 4 Carbon, for $3.09 of training.",
    "We trained a 4B open-weight model on 6,390 public tool-calling examples. On tools it had never seen it was right 95.7% of the time, 28 points better than the best prompt on the same model, and level with Claude Opus 5.5 and Gemini 4 Carbon within a margin we fixed before the run. Training took 42 minutes and $3.09.",
    "2026-12-07", "Research 002 · ", "research-tool-calling.html",
    [("Can a small fine-tuned model match a frontier model on tool calling?", "On this benchmark, yes: within a 2-point margin of Claude Opus 5.5 and Gemini 4 Carbon under lenient scoring, on seen and unseen tools. It is one task and one dataset, so test on your own workload before switching."),
     ("How much does fine-tuning beat prompt engineering on the same small model?", "By 23.6 points on seen tools and 28.1 on unseen tools, against the best of four prompts chosen on dev data. 400 training examples were already enough to beat every prompt."),
     ("How much did it cost to fine-tune the 4B model?", "$3.09 for the headline adapter: 42 minutes on one H100. All 21 adapters in the study cost $44.63 in GPU time."),
     ("Is self-hosting a fine-tuned small model always cheaper than an API?", "No. Against the cheapest API tiers it only pays off at several million requests a month. Against frontier-tier APIs it breaks even far sooner, at tens to hundreds of thousands of requests a month depending on overhead.")],
    kind="ScholarlyArticle",
    extra={"keywords": ["LoRA", "fine-tuning", "small language models", "tool calling", "function calling", "Schema-Guided Dialogue", "non-inferiority", "Qwen3-4B", "inference cost"],
           "isBasedOn": {"@type": "Dataset", "name": "Schema-Guided Dialogue (SGD)", "license": "https://creativecommons.org/licenses/by-sa/4.0/"}},
    cite="""@techreport{ithil2026toolcalling,
  title       = {A fine-tuned 4B model matches frontier models on tool calling},
  author      = {{Ithil Labs}},
  institution = {Ithil Labs},
  number      = {Research 002},
  year        = {2026},
  month       = dec,
  url         = {https://www.ithillabs.com/research/fine-tuned-4b-model-vs-frontier-models-tool-calling}
}""")
r2 = post("research", "what-narrow-fine-tuning-cannot-teach",
    "What narrow fine-tuning cannot teach a model",
    "A fine-tuned 4B model scored 99.7% on familiar diagnosis codes and 0% on held-out ones; adding the codes to the prompt recovered 58.5 points. How we test for it.",
    "The same kind of 4B model, trained on a knowledge-heavy task, was right 99.7% of the time on diagnosis codes it had trained on and 0% on codes we held out. More training data made that worse. Putting the missing codes in the prompt recovered most of the gap. This is how we find where a replacement breaks before a customer does.",
    "2026-12-07", "Research 003 and 004 · ", "research-held-out.html",
    [("Can a fine-tuned model handle categories it never saw in training?", "Not if the knowledge is in neither the training data nor the input. Our fine-tuned model scored 99.7% on familiar codes and 0% on held-out ones. Fine-tuning teaches behaviour and format; it cannot supply missing facts."),
     ("Does more fine-tuning data make over-specialisation worse?", "It can. Adapters trained on 1,600 examples still recalled one held-out code in up to 79 of 87 cases; at 6,400 examples all three recalled it in 0 of 87. Dev accuracy did not show it."),
     ("How do you fix a fine-tuned model that fails on unseen categories?", "Put the knowledge in the input. The code book in the prompt added 58.5 points on held-out cases, and retrieval cut wrong substitutions from 406 to 70 of 929 unfamiliar diagnoses."),
     ("Why test a fine-tuned model on the exact production prompt?", "Because output formats do not transfer. An adapter that scored 99.5% on its own test set produced 0 of 30 schema-valid outputs on a mismatched production prompt.")],
    kind="ScholarlyArticle",
    extra={"keywords": ["fine-tuning", "LoRA", "over-specialisation", "held-out evaluation", "ICD-10-CM", "retrieval-augmented generation", "structured output", "constrained decoding"]},
    cite="""@techreport{ithil2026heldout,
  title       = {What narrow fine-tuning cannot teach a model},
  author      = {{Ithil Labs}},
  institution = {Ithil Labs},
  number      = {Research 003--004},
  year        = {2026},
  month       = dec,
  url         = {https://www.ithillabs.com/research/what-narrow-fine-tuning-cannot-teach}
}""")
listing("research", "Research",
    "How we run our experiments, and what they found, including what didn’t work.",
    [dict(r1, summary="95.7% on tools the model never saw, level with Claude Opus 5.5 and Gemini 4 Carbon, 28 points ahead of the best prompt on the same model. $3.09 to train."),
     dict(r2, summary="99.7% on familiar diagnosis codes and 0% on held-out ones. Retrieval recovers most of the gap; the output format does not transfer."),
     dict(title="Does a staged method generalise to notes we didn’t write?", when="In progress",
          summary="A code-book training stage plus a task adapter, tested on notes written outside our own data generator. We’ll publish when the study finishes.")],
    desc="When can a small fine-tuned open-weight model replace a frontier model? Studies fixed before they run, every number recomputed, failures published.")

BLOG = json.loads((CONTENT / "blog.json").read_text())
SLUGS = list(BLOG)
def related_for(slug):
    """Links at the end of each post: the post's own "related" list if set, else the next three posts,
    always followed by the main study, so every article links into the evidence."""
    picks = BLOG[slug].get("related") or [SLUGS[(SLUGS.index(slug) + k) % len(SLUGS)] for k in (1, 2, 3)]
    out = [(f"/blog/{r}", BLOG[r]["title"]) for r in picks if r in BLOG and r != slug][:3]
    return out + [("/research/fine-tuned-4b-model-vs-frontier-models-tool-calling", "Study: a fine-tuned 4B model vs frontier models on tool calling")]
blog_entries = [dict(post("blog", slug, b["title"], b["desc"], b["lede"], b["date"], "", f"blog-{slug}.html", b["faq"],
                          related=related_for(slug)), summary=b["desc"])
                for slug, b in BLOG.items()]
listing("blog", "Blog",
    "Frequent thoughts and updates from the engineering team.",
    blog_entries,
    desc="Plain guides to post-training smaller models, deciding when they can replace a frontier model, and testing them before they do.")

glossary_page()  # defined above; called here because it needs faq_block()
lab.build(ROOT, SITE, ORG, PAGES)  # writes the six lab pages and lists them first in the sitemap
LASTMOD.update(dict.fromkeys(lab.PAGES, lab.LASTMOD))
urls = "\n".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p[:-5]}</loc><lastmod>{LASTMOD.get(p, UPDATED)}</lastmod></url>" for p in PAGES)
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
def text(h):
    h = re.sub(r"<(script|style|svg|figure)\b.*?</\1>", "", h, flags=re.S)
    h = re.sub(r"<h[23][^>]*>", "\n### ", h); h = re.sub(r"<li[^>]*>", "\n- ", h)
    h = re.sub(r"</(p|tr|h[23]|ul|ol|table)>", "\n", h); h = re.sub(r"<t[dh][^>]*>", " | ", h)
    h = html.unescape(re.sub(r"<[^>]+>", "", h))
    return re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", h)).strip()
docs = [(f"{SITE}/research/{r['slug']}", r["title"], r["desc"], f"research-{n}.html")
        for r, n in ((r1, "tool-calling"), (r2, "held-out"))]
docs += [(f"{SITE}/blog/{k}", b["title"], b["lede"], f"blog-{k}.html") for k, b in BLOG.items()]
full = "\n\n".join(f"## {t}\n\nURL: {u}\n\n{d}\n\n{text((CONTENT / f).read_text())}" for u, t, d, f in docs)
faq_txt = "\n\n".join(f"### {q}\n{a}" for q, a in FAQ + AUDIT_FAQ + CALC_FAQ)
(ROOT / "llms-full.txt").write_text(f"# Ithil Labs: full text\n\n> {ORG['description']} Contact: hello@ithillabs.com. Index: {SITE}/llms.txt\n\n## FAQ\n\n{faq_txt}\n\n{full}\n")
print("built", len(PAGES), "pages")
