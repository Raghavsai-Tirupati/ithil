"""The lab pages: home, about, research, contact, terms and privacy.

These six pages have their own look (assets/css/lab.css) and their own header and footer.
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
MAIL = '<a class="link" href="mailto:hello@ithillabs.com">hello@ithillabs.com</a>'

NAV = [("/about", "About"), ("/research", "Research"), ("/contact", "Contact")]
FOOT = [("/terms", "Terms"), ("/privacy", "Privacy")]

TERMS = ("Terms", "The short version: read and share our work freely, and don’t rely on this site as a promise.", [
    ("Using this site", "This site is run by Ithil Labs to share our research and what we do. By using it you agree to these terms. If you don’t agree, please don’t use the site."),
    ("Our content", "The writing, images and research here belong to Ithil Labs unless we say otherwise. You’re welcome to quote and link to our work with credit. Please don’t republish it in full or present it as your own."),
    ("No guarantees", "We work to keep this site accurate, but it is provided as is, without warranties of any kind. Our research describes specific experiments and isn’t a promise of the same results on your work. To the extent the law allows, Ithil Labs isn’t liable for losses that come from using this site."),
    ("Working with us", "Any project or pilot we do together is covered by its own written agreement, not by these terms."),
    ("Changes and contact", f"We may update these terms, and the date above will change when we do. Questions go to {MAIL}."),
])
PRIVACY = ("Privacy", "The short version: we only collect what you send us, and we only use it to reply to you.", [
    ("What we collect", "When you email us or fill in a form on this site, we receive what you choose to send, such as your name, email and company. Form submissions reach our inbox through our email provider, Resend. If you book a call, the booking is handled by Calendly under its own privacy policy."),
    ("Analytics", "We use Vercel Web Analytics to count visits and see which pages are read. It uses no cookies and doesn’t identify you. Our host, Vercel, keeps standard server logs, such as IP addresses and pages requested, to run and secure the site."),
    ("How we use it", "We use what you send to reply to you and to work with you. We don’t sell your information or share it with anyone for marketing. Data you share during a pilot is covered by the agreement for that pilot."),
    ("Your choices", f"To see, correct or delete what we have about you, email {MAIL}."),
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
<a class="brand" href="/" aria-label="Ithil Labs home"><img src="/assets/img/ithil-mark.png" alt="" width="271" height="118"><svg class="wordmark" viewBox="97 -2981 10146 4163" aria-hidden="true"><path d="M1005 217.5H107.2V145.6Q179.6 145.6 225.8 123.3Q272 100.9 298.2 64Q324.3 27.1 333.7 -21.5Q343 -70.1 343 -124.5V-2242.3Q343 -2281.2 333 -2325.9Q322.9 -2370.6 296.8 -2408.5Q270.7 -2446.4 225.1 -2471.6Q179.6 -2496.9 107.2 -2496.9V-2568.8H1005V-2496.9Q931.3 -2496.9 885.1 -2474.5Q838.8 -2452.2 812.7 -2414.3Q786.6 -2376.4 777.2 -2327.8Q767.8 -2279.3 767.8 -2224.9V-124.5Q767.8 -85.6 776.5 -39Q785.2 7.7 810 48.5Q834.8 89.3 881.7 117.4Q928.6 145.6 1005 145.6ZM1161.9 -1467.4Q1189.9 -1547.1 1197.4 -1626.2Q1204.9 -1705.2 1204.9 -1764.6Q1204.9 -1780.6 1204.4 -1792.9Q1203.9 -1805.2 1203.9 -1814Q1202.9 -1824.1 1202.9 -1832.8L1239.9 -1841.5Q1242.9 -1776.2 1264.4 -1729.8Q1285.9 -1683.5 1317.4 -1652.3Q1348.9 -1621.1 1386.9 -1602.2Q1424.9 -1583.4 1461.9 -1574Q1498.9 -1564.5 1530.4 -1561.7Q1561.9 -1558.8 1581.9 -1558.8H2363.9Q2336.9 -1477.5 2328.9 -1399.2Q2320.9 -1321 2320.9 -1261.5Q2320.9 -1245.5 2320.9 -1233.2Q2320.9 -1220.9 2321.9 -1212.2Q2321.9 -1202 2322.9 -1193.3L2286.9 -1184.6Q2282.9 -1249.9 2261.4 -1296.3Q2239.9 -1342.7 2208.4 -1373.9Q2176.9 -1405 2138.9 -1423.9Q2100.9 -1442.8 2064.4 -1452.2Q2027.9 -1461.6 1995.9 -1464.5Q1963.9 -1467.4 1944.9 -1467.4H1925.9Q1830.9 -1460.1 1756.4 -1400Q1681.9 -1339.8 1630.4 -1241.9Q1578.9 -1144 1551.4 -1017.9Q1523.9 -891.8 1522.9 -754Q1522.9 -616.2 1538.9 -489.4Q1554.9 -362.5 1589.9 -265.4Q1624.9 -168.2 1681.9 -110.9Q1738.9 -53.6 1819.9 -53.6Q1878.9 -53.6 1921.9 -81.2Q1964.9 -108.8 1995.9 -157.3Q2026.9 -205.9 2048.9 -271.1Q2070.9 -336.4 2087.9 -413.2L2322.9 -297.2Q2286.9 -223.3 2240.4 -160.9Q2193.9 -98.6 2133.4 -52.9Q2072.9 -7.2 1996.9 18.8Q1920.9 44.9 1825.9 44.9Q1724.9 44.9 1641.4 13Q1557.9 -18.8 1491.4 -75.4Q1424.9 -131.9 1375.4 -208.1Q1325.9 -284.2 1292.9 -372.6Q1259.9 -461.1 1243.9 -556.8Q1227.9 -652.5 1227.9 -748.2Q1227.9 -870 1252.9 -979.5Q1277.9 -1089 1325.4 -1181Q1372.9 -1273.1 1442.9 -1345.6Q1512.9 -1418.1 1602.9 -1467.4ZM3025.9 0H2451.9V-53.6Q2493.9 -53.6 2519.9 -66Q2545.9 -78.3 2560.9 -99.3Q2575.9 -120.3 2581.4 -147.2Q2586.9 -174 2586.9 -204.4V-1805.2Q2586.9 -1827 2581.4 -1851.7Q2575.9 -1876.3 2560.9 -1897.3Q2545.9 -1918.3 2519.9 -1932.8Q2493.9 -1947.3 2451.9 -1947.3V-2001H2889.9V-1297.8Q2909.9 -1348.5 2937.9 -1397.1Q2965.9 -1445.6 3003.4 -1486.2Q3040.9 -1526.8 3088.4 -1557.3Q3135.9 -1587.8 3195.9 -1603.7Q3279.9 -1625.5 3345.9 -1611Q3411.9 -1596.5 3461.9 -1555.8Q3511.9 -1515.2 3546.9 -1452.2Q3581.9 -1389.1 3603.9 -1312.2Q3625.9 -1235.4 3635.9 -1148.4Q3645.9 -1061.4 3645.9 -974.4V-204.4Q3645.9 -182.7 3650.9 -156.6Q3655.9 -130.5 3669.9 -108Q3683.9 -85.5 3710.4 -69.6Q3736.9 -53.6 3780.9 -53.6V0H3219.9V-53.6Q3261.9 -53.6 3287.9 -66Q3313.9 -78.3 3328.9 -99.3Q3343.9 -120.3 3349.4 -147.2Q3354.9 -174 3354.9 -204.4V-1062.8Q3354.9 -1176 3336.9 -1254.2Q3318.9 -1332.5 3288.9 -1378.2Q3258.9 -1423.9 3218.9 -1438.4Q3178.9 -1452.9 3133.9 -1437Q3071.9 -1415.2 3026.4 -1360.8Q2980.9 -1306.5 2951.4 -1230.3Q2921.9 -1154.2 2906.9 -1060Q2891.9 -965.7 2889.9 -864.2V-204.4Q2889.9 -182.7 2894.9 -156.6Q2899.9 -130.5 2914.4 -108Q2928.9 -85.5 2955.4 -69.6Q2981.9 -53.6 3025.9 -53.6ZM4434.9 0H3872.9V-53.6Q3914.9 -53.6 3941.4 -66Q3967.9 -78.3 3982.9 -99.3Q3997.9 -120.3 4003.4 -147.2Q4008.9 -174 4008.9 -204.4V-1351.4Q4008.9 -1373.1 4003.9 -1400Q3998.9 -1426.8 3984.4 -1449.3Q3969.9 -1471.8 3943.4 -1487Q3916.9 -1502.2 3872.9 -1502.2V-1558.8H4434.9V-1502.2Q4394.9 -1502.2 4368.4 -1490.6Q4341.9 -1479 4326.4 -1460.2Q4310.9 -1441.3 4304.9 -1415.9Q4298.9 -1390.5 4298.9 -1363V-204.4Q4298.9 -182.7 4303.9 -156.6Q4308.9 -130.5 4323.4 -108Q4337.9 -85.5 4364.4 -69.6Q4390.9 -53.6 4434.9 -53.6ZM3999.9 -1944.5Q3999.9 -1990.8 4012.4 -2032.2Q4024.9 -2073.5 4045.9 -2103.9Q4066.9 -2134.4 4095.4 -2152.5Q4123.9 -2170.7 4155.9 -2170.7Q4187.9 -2170.7 4216.4 -2152.5Q4244.9 -2134.4 4265.9 -2103.9Q4286.9 -2073.5 4299.4 -2032.2Q4311.9 -1990.8 4311.9 -1944.5Q4311.9 -1898 4299.4 -1856.7Q4286.9 -1815.4 4265.9 -1784.9Q4244.9 -1754.5 4216.4 -1737.1Q4187.9 -1719.7 4155.9 -1719.7Q4123.9 -1719.7 4095.4 -1737.1Q4066.9 -1754.5 4045.9 -1784.9Q4024.9 -1815.4 4012.4 -1856.7Q3999.9 -1898 3999.9 -1944.5ZM4542.9 -53.6Q4581.9 -53.6 4607.9 -64.5Q4633.9 -75.4 4649.4 -94.2Q4664.9 -113.1 4671.4 -138.5Q4677.9 -163.8 4677.9 -192.8V-2088Q4677.9 -2109.8 4672.4 -2135.1Q4666.9 -2160.5 4651.9 -2181.5Q4636.9 -2202.5 4610.9 -2216.3Q4584.9 -2230.1 4542.9 -2230.1V-2286.7H4968.9V-195.8Q4968.9 -174 4974.4 -149.3Q4979.9 -124.7 4994.9 -103.7Q5009.9 -82.6 5036.4 -68.1Q5062.9 -53.6 5103.9 -53.6V0H4542.9ZM5645.4 -2960.7H6246.9V158H7716.9Q7670.5 223.5 7638.8 310.2Q7607.1 396.9 7587.6 476.5Q7565.6 570.2 7552.2 665.8L7494.8 683.4Q7500.9 651.6 7502.8 619.8Q7504.6 587.9 7504.6 561.4Q7504.6 444.6 7454 421.6Q7403.3 398.6 7309.4 378.3Q7215.5 357.9 6788.5 360.6Q6361.6 363.3 6192 363.3L5645.4 296V230.6Q5710.1 230.6 5751.6 212Q5793 193.4 5817.4 160.7Q5841.8 128 5851 85.5Q5860.1 43.1 5860.1 -4.7V-2663.5Q5860.1 -2698.9 5851 -2739.6Q5841.8 -2780.3 5818.1 -2814.8Q5794.3 -2849.2 5752.8 -2872.2Q5711.3 -2895.2 5645.4 -2895.2ZM7002.9 -1621.1Q7077.9 -1621.1 7140.4 -1597.9Q7202.9 -1574.7 7251.4 -1541.3Q7299.9 -1508 7335.4 -1470.3Q7370.9 -1432.6 7391.9 -1402.1Q7422.9 -1437 7458.9 -1465.2Q7494.9 -1493.5 7531.9 -1513.8Q7568.9 -1534.1 7605.4 -1545Q7641.9 -1555.8 7674.9 -1558.8L7686.9 -1510.9Q7646.9 -1487.7 7614.9 -1435.5Q7587.9 -1390.5 7564.9 -1312.2Q7541.9 -1234 7539.9 -1107.8Q7538.9 -1033.8 7538.9 -954.1Q7538.9 -874.4 7538.4 -796.8Q7537.9 -719.2 7537.4 -648.9Q7536.9 -578.5 7536.4 -523.4Q7535.9 -468.3 7535.9 -434.3Q7535.9 -400.2 7535.9 -394.4Q7535.9 -268.2 7558.4 -189.9Q7580.9 -111.6 7608.9 -66.7Q7641.9 -14.5 7682.9 8.7L7670.9 56.5Q7621.9 53.6 7565.9 31.9Q7509.9 10.2 7456.9 -29Q7403.9 -68.1 7358.9 -122.5Q7313.9 -176.9 7285.9 -246.5Q7265.9 -191.4 7234.9 -139.2Q7203.9 -87 7158.9 -46.4Q7113.9 -5.8 7052.9 19.6Q6991.9 44.9 6912.9 44.9Q6782.9 44.9 6684.4 -22.5Q6585.9 -89.9 6519.9 -199.4Q6453.9 -308.8 6420.4 -446.6Q6386.9 -584.4 6386.9 -725Q6386.9 -830.9 6404.4 -938.2Q6421.9 -1045.5 6456.4 -1144.8Q6490.9 -1244.1 6542.4 -1331.1Q6593.9 -1418.1 6662.4 -1482.6Q6730.9 -1547.1 6815.9 -1584.1Q6900.9 -1621.1 7002.9 -1621.1ZM7006.9 -107.3Q7076.9 -107.3 7122.9 -153.7Q7168.9 -200.1 7196.4 -266.8Q7223.9 -333.5 7236.9 -407.4Q7249.9 -481.4 7254.9 -537.9L7262.9 -1087.5Q7260.9 -1118 7255.4 -1161.5Q7249.9 -1205 7238.9 -1251.3Q7227.9 -1297.8 7210.4 -1344.9Q7192.9 -1392 7165.9 -1428.2Q7138.9 -1464.5 7101.4 -1487.7Q7063.9 -1510.9 7013.9 -1510.9Q6938.9 -1510.9 6877.9 -1455.8Q6816.9 -1400.7 6773.9 -1305.7Q6730.9 -1210.8 6707.4 -1084.6Q6683.9 -958.4 6683.9 -816.4Q6683.9 -630.8 6711.4 -497.4Q6738.9 -363.9 6784.4 -276.9Q6829.9 -189.9 6887.9 -148.6Q6945.9 -107.3 7006.9 -107.3ZM7838.9 -2283.8H8276.9Q8276.9 -2163.4 8271.9 -2061.9Q8266.9 -1960.4 8258.9 -1871.9Q8250.9 -1783.5 8240.9 -1705.2Q8230.9 -1626.9 8219.9 -1553Q8272.9 -1580.5 8330.9 -1595Q8388.9 -1609.5 8457.9 -1609.5Q8568.9 -1609.5 8658.4 -1576.2Q8747.9 -1542.8 8817.4 -1484.1Q8886.9 -1425.3 8936.4 -1345.6Q8985.9 -1265.8 9017.9 -1173Q9049.9 -1080.2 9064.9 -979.5Q9079.9 -878.7 9079.9 -778.6Q9079.9 -682.9 9064.9 -585.1Q9049.9 -487.2 9017.4 -395.9Q8984.9 -304.5 8935.4 -224Q8885.9 -143.5 8816.4 -84.1Q8746.9 -24.6 8657.9 10.1Q8568.9 44.9 8457.9 44.9Q8350.9 44.9 8263.9 10.9Q8176.9 -23.2 8107.9 -82.6Q8038.9 -142.1 7988.4 -222.6Q7937.9 -303.1 7904.9 -394.4Q7871.9 -485.8 7855.4 -584.3Q7838.9 -682.9 7838.9 -778.6V-804.8Q7839.9 -932.4 7851.4 -1029.5Q7862.9 -1126.6 7878.9 -1212.9Q7894.9 -1299.2 7913.4 -1383.3Q7931.9 -1467.4 7945.9 -1567.4Q7959.9 -1667.5 7967.9 -1793.7Q7975.9 -1919.8 7971.9 -2090.9Q7970.9 -2112.7 7965.4 -2136.6Q7959.9 -2160.5 7944.9 -2181.5Q7929.9 -2202.5 7904.4 -2216.3Q7878.9 -2230.1 7838.9 -2230.1ZM8143.9 -784.4Q8143.9 -646.7 8157.4 -516.2Q8170.9 -385.7 8205.4 -284.2Q8239.9 -182.7 8299.4 -119.6Q8358.9 -56.5 8450.9 -53.6Q8511.9 -53.6 8559.9 -83.4Q8607.9 -113.1 8643.9 -165.3Q8679.9 -217.5 8704.9 -287.1Q8729.9 -356.7 8745.9 -436.4Q8761.9 -516.2 8769.4 -601.8Q8776.9 -687.3 8778.9 -771.4Q8778.9 -856.9 8772.9 -945.4Q8766.9 -1033.8 8752.9 -1115.8Q8738.9 -1197.7 8715.9 -1269.5Q8692.9 -1341.2 8657.9 -1394.2Q8622.9 -1447.1 8574.9 -1477.5Q8526.9 -1508 8463.9 -1508Q8374.9 -1508 8314.4 -1450.7Q8253.9 -1393.5 8216.4 -1297Q8178.9 -1200.6 8161.9 -1074.4Q8144.9 -948.3 8143.9 -810.5ZM9548.9 29Q9477.9 29 9433.4 22.5Q9388.9 15.9 9360.4 7.2Q9331.9 -1.4 9313.9 -8Q9295.9 -14.5 9276.9 -14.5Q9284.9 -63.8 9287.9 -104.4Q9290.9 -145 9290.9 -178.3Q9290.9 -227.7 9284.9 -270.4Q9278.9 -313.2 9270.9 -359.6L9304.9 -362.5Q9326.9 -292.9 9369.4 -240Q9411.9 -187 9464.4 -150.8Q9516.9 -114.5 9573.9 -95.7Q9630.9 -76.8 9681.9 -76.8Q9744.9 -76.8 9793.9 -100.8Q9842.9 -124.7 9876.9 -166.8Q9910.9 -208.8 9928.4 -266.8Q9945.9 -324.8 9945.9 -394.4Q9945.9 -468.3 9925.4 -515.5Q9904.9 -562.6 9868.9 -591.6Q9832.9 -620.6 9784.9 -634.4Q9736.9 -648.1 9681.9 -656.9Q9639.9 -662.6 9591.9 -671.3Q9543.9 -680 9495.9 -697.5Q9447.9 -714.9 9403.4 -743.9Q9358.9 -772.9 9324.9 -817.8Q9290.9 -862.8 9270.4 -927.3Q9249.9 -991.8 9249.9 -1080.2Q9249.9 -1184.6 9278.9 -1262.9Q9307.9 -1341.2 9355.4 -1397.8Q9402.9 -1454.3 9464.9 -1490.6Q9526.9 -1526.8 9592.4 -1547.9Q9657.9 -1568.9 9722.4 -1577.6Q9786.9 -1586.3 9839.9 -1586.3Q9933.9 -1586.3 10004.4 -1572.5Q10074.9 -1558.8 10122.9 -1558.8Q10112.9 -1508 10109.4 -1460.9Q10105.9 -1413.8 10105.9 -1377.5Q10105.9 -1331.1 10111.4 -1288.3Q10116.9 -1245.5 10126.9 -1199.1L10091.9 -1196.2Q10073.9 -1257.1 10057.4 -1308.6Q10040.9 -1360.1 10007.4 -1397.1Q9973.9 -1434 9913.9 -1455.1Q9853.9 -1476.1 9747.9 -1476.1Q9713.9 -1476.1 9676.9 -1459.4Q9639.9 -1442.8 9609.4 -1408.7Q9578.9 -1374.6 9558.9 -1323.8Q9538.9 -1273.1 9538.9 -1205Q9538.9 -1115 9566.4 -1062.8Q9593.9 -1010.6 9632.9 -982.4Q9671.9 -954.1 9713.9 -944.7Q9755.9 -935.2 9784.9 -932.4Q9820.9 -928 9868.4 -919.3Q9915.9 -910.6 9965.4 -892.5Q10014.9 -874.4 10062.9 -845.4Q10110.9 -816.4 10148.9 -770Q10186.9 -723.5 10209.9 -657.6Q10232.9 -591.6 10232.9 -501.7Q10232.9 -382.8 10202.9 -297.2Q10172.9 -211.7 10121.4 -153Q10069.9 -94.2 10001.4 -58Q9932.9 -21.8 9856.9 -2.9Q9780.9 15.9 9701.9 22.5Q9622.9 29 9548.9 29Z"></path></svg></a>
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

PAGES = ["index.html", "about.html", "research.html", "contact.html", "terms.html", "privacy.html"]

def build(root, site, org, sitemap):
    """Write the six lab pages into root and put them at the front of the sitemap list."""
    part = lambda name: (CONTENT / f"lab-{name}.html").read_text()
    sea = "<script>\n" + (CONTENT / "lab-sea.js").read_text().strip() + "\n</script>"
    about = "Ithil is an independent research lab studying how language models specialize. We turn our research into efficient, specialized models that organizations can own."
    args = (root, site, org)
    page(*args, "index.html", "Ithil Labs: an independent AI research lab", about, part("home").replace("<!-- sea script -->", sea), home=True, sky=part("home-sky"))
    page(*args, "about.html", "About · Ithil Labs", about, part("about"))
    page(*args, "research.html", "Research · Ithil Labs", "How we run our experiments, and what they found, including what didn’t work.", part("research"), script=SORT)
    page(*args, "contact.html", "Contact · Ithil Labs", "Want to work with Ithil Labs, or curious about our research? Write to hello@ithillabs.com.", part("contact"))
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
