# ithillabs.com

Static site on Vercel. The pages are generated, so edit `tools/build.py`, not the HTML.

```bash
python3 tools/build.py     # rewrites every *.html page and sitemap.xml
python3 tools/serve.py     # preview at http://localhost:4321 (clean URLs, like Vercel)
```

- Styles: `assets/css/site.css`. Fonts and images: `assets/`.

## Lab pages (home, about, research, contact, terms, privacy)

These six pages have their own look and are written by `tools/lab.py`, which `tools/build.py` calls.

- Each page's words and layout: `tools/content/lab-<page>.html`. Terms and Privacy wording: `TERMS` and
  `PRIVACY` in `tools/lab.py`.
- Header, footer and `<head>`: `tools/lab.py`. Styles and page-to-page transitions: `assets/css/lab.css`.
- The home page is one screen over a sea photograph (`assets/img/home-sea-1920.webp` and `home-sea-3840.webp`) with the white logo lockup
  (`assets/img/ithil-logo-white.png`). Its words are in `tools/content/lab-home.html`; its layout is the "Home"
  section of `assets/css/lab.css`, sized in `--u` so it keeps the proportions of the 16:9 frame it was drawn on.
  The photograph was enlarged 4x from a 960px original with Real-ESRGAN, so its fine detail is reconstructed;
  replace both files from the full-size original when there is one.
- To add a study to `/research`, copy the `<article>` block in `tools/content/lab-research.html`.
- A study's own page: `tools/content/lab-study-<name>.html`, registered at the end of `build()` in `tools/lab.py`.
  The tool-calling study is a publication draft, so it is built with `noindex=True` and is not in the sitemap;
  drop that flag and add its path to the sitemap when it is final.

The older pages (blog, studies, audit, pilots, calculator, FAQ, glossary) are unchanged and still
use `site.css`. The new header does not link to them.
- `llms.txt` and `robots.txt` are edited by hand.
- Social preview images: edit the titles in `tools/og.py`, then run
  `uv run --with pillow --with fonttools --with brotli python tools/og.py`.

## Pilot form

`/request` posts to `api/pilot.js`, which emails the request through Resend. Set these in
Vercel → Settings → Environment Variables:

| Variable | Value |
|---|---|
| `RESEND_API_KEY` | Resend API key |
| `LEAD_TO` | inbox(es) that receive requests, comma-separated |
| `LEAD_FROM` | e.g. `Ithil Labs <pilots@ithillabs.com>` (verify ithillabs.com in Resend first) |

Until these are set, the form shows an error with the email address instead.

## Email

`hello@ithillabs.com` needs MX records on the domain (DNS is on Vercel). Any provider works,
e.g. Google Workspace, or free forwarding through ImprovMX.

## Free audit page and booking

`/audit` embeds a Calendly calendar. Set `BOOKING_URL` near the top of `tools/build.py` to
`https://calendly.com/<username>/ai-spend-audit` and rebuild. While the placeholder is in place the page shows
an email link instead of a calendar. After a booking the page sends visitors to `/audit/booked`.

`/ai-spend-calculator` runs in the browser only (`assets/js/calculator.js`). Its defaults match
the modeled figures in the tool-calling study, so change both together.

## Analytics

The pages load Vercel Web Analytics. Turn it on under the project's Analytics tab.

Custom events (Vercel Pro plan or higher; the Hobby plan drops them):

| Event | Fires when |
|---|---|
| `audit_cta_click` | any link with `data-cta` is clicked; data: `location`, `page` |
| `audit_calendar_loaded` | the Calendly embed is ready |
| `audit_booking_success` | Calendly reports a completed booking |
| `calculator_used` | a visitor first changes a calculator input |

On Hobby, read the funnel from page views instead: `/` → `/audit` → `/audit/booked`.

## Search and answer engines

- `tools/indexnow.py --send` tells Bing which URLs changed. Run it after a deploy is live.
  The key file at the site root is public by design.
- `tools/aeo/queries.csv` is the target query list. `tools/aeo/weekly.py` makes the weekly
  worksheet for checking whether answer engines cite the site, and reports the rate.

## Deploying

Vercel deploys from GitHub through its Git integration (`vercel.json` only sets clean URLs).
The Vercel team is on the Hobby plan, so Vercel only builds commits whose **git author is the
project owner**. Commits authored by anyone else show "Deployment was blocked" on GitHub.

To ship changes from other contributors, the owner merges their pull request on GitHub with
**Create a merge commit** (not squash or rebase). The merge commit is authored by the owner, so
Vercel builds and deploys it to production. The owner can also deploy any commit from the
Vercel dashboard: Deployments → Create Deployment → `main`.
