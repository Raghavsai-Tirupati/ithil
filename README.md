# ithillabs.com

Static site on Vercel. The pages are generated, so edit `tools/build.py`, not the HTML.

```bash
python3 tools/build.py     # rewrites every *.html page and sitemap.xml
python3 tools/serve.py     # preview at http://localhost:4321 (clean URLs, like Vercel)
```

- Styles: `assets/css/site.css`. Fonts and images: `assets/`.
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

## Analytics

The pages load Vercel Web Analytics. Turn it on under the project's Analytics tab.
