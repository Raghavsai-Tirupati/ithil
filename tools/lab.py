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
<a class="brand" href="/" aria-label="Ithil Labs home"><img src="/assets/img/ithil-mark.png" alt="" width="271" height="118"><svg class="wordmark" viewBox="70 -2827 10007 3857" aria-hidden="true"><path d="M750 0H80V-53.6Q134 -53.6 168.5 -70.3Q203 -87 222.5 -114.5Q242 -142.1 249 -178.3Q256 -214.6 256 -255.2V-1835.7Q256 -1864.7 248.5 -1898Q241 -1931.4 221.5 -1959.7Q202 -1988 168 -2006.8Q134 -2025.6 80 -2025.6V-2079.3H750V-2025.6Q695 -2025.6 660.5 -2009Q626 -1992.3 606.5 -1964Q587 -1935.8 580 -1899.5Q573 -1863.2 573 -1822.6V-255.2Q573 -226.2 579.5 -191.4Q586 -156.6 604.5 -126.2Q623 -95.7 658 -74.7Q693 -53.6 750 -53.6ZM880 -1467.4Q908 -1547.1 915.5 -1626.2Q923 -1705.2 923 -1764.6Q923 -1780.6 922.5 -1792.9Q922 -1805.2 922 -1814Q921 -1824.1 921 -1832.8L958 -1841.5Q961 -1776.2 982.5 -1729.8Q1004 -1683.5 1035.5 -1652.3Q1067 -1621.1 1105 -1602.2Q1143 -1583.4 1180 -1574Q1217 -1564.5 1248.5 -1561.7Q1280 -1558.8 1300 -1558.8H2082Q2055 -1477.5 2047 -1399.2Q2039 -1321 2039 -1261.5Q2039 -1245.5 2039 -1233.2Q2039 -1220.9 2040 -1212.2Q2040 -1202 2041 -1193.3L2005 -1184.6Q2001 -1249.9 1979.5 -1296.3Q1958 -1342.7 1926.5 -1373.9Q1895 -1405 1857 -1423.9Q1819 -1442.8 1782.5 -1452.2Q1746 -1461.6 1714 -1464.5Q1682 -1467.4 1663 -1467.4H1644Q1549 -1460.1 1474.5 -1400Q1400 -1339.8 1348.5 -1241.9Q1297 -1144 1269.5 -1017.9Q1242 -891.8 1241 -754Q1241 -616.2 1257 -489.4Q1273 -362.5 1308 -265.4Q1343 -168.2 1400 -110.9Q1457 -53.6 1538 -53.6Q1597 -53.6 1640 -81.2Q1683 -108.8 1714 -157.3Q1745 -205.9 1767 -271.1Q1789 -336.4 1806 -413.2L2041 -297.2Q2005 -223.3 1958.5 -160.9Q1912 -98.6 1851.5 -52.9Q1791 -7.2 1715 18.8Q1639 44.9 1544 44.9Q1443 44.9 1359.5 13Q1276 -18.8 1209.5 -75.4Q1143 -131.9 1093.5 -208.1Q1044 -284.2 1011 -372.6Q978 -461.1 962 -556.8Q946 -652.5 946 -748.2Q946 -870 971 -979.5Q996 -1089 1043.5 -1181Q1091 -1273.1 1161 -1345.6Q1231 -1418.1 1321 -1467.4ZM2744 0H2170V-53.6Q2212 -53.6 2238 -66Q2264 -78.3 2279 -99.3Q2294 -120.3 2299.5 -147.2Q2305 -174 2305 -204.4V-1805.2Q2305 -1827 2299.5 -1851.7Q2294 -1876.3 2279 -1897.3Q2264 -1918.3 2238 -1932.8Q2212 -1947.3 2170 -1947.3V-2001H2608V-1297.8Q2628 -1348.5 2656 -1397.1Q2684 -1445.6 2721.5 -1486.2Q2759 -1526.8 2806.5 -1557.3Q2854 -1587.8 2914 -1603.7Q2998 -1625.5 3064 -1611Q3130 -1596.5 3180 -1555.8Q3230 -1515.2 3265 -1452.2Q3300 -1389.1 3322 -1312.2Q3344 -1235.4 3354 -1148.4Q3364 -1061.4 3364 -974.4V-204.4Q3364 -182.7 3369 -156.6Q3374 -130.5 3388 -108Q3402 -85.5 3428.5 -69.6Q3455 -53.6 3499 -53.6V0H2938V-53.6Q2980 -53.6 3006 -66Q3032 -78.3 3047 -99.3Q3062 -120.3 3067.5 -147.2Q3073 -174 3073 -204.4V-1062.8Q3073 -1176 3055 -1254.2Q3037 -1332.5 3007 -1378.2Q2977 -1423.9 2937 -1438.4Q2897 -1452.9 2852 -1437Q2790 -1415.2 2744.5 -1360.8Q2699 -1306.5 2669.5 -1230.3Q2640 -1154.2 2625 -1060Q2610 -965.7 2608 -864.2V-204.4Q2608 -182.7 2613 -156.6Q2618 -130.5 2632.5 -108Q2647 -85.5 2673.5 -69.6Q2700 -53.6 2744 -53.6ZM4153 0H3591V-53.6Q3633 -53.6 3659.5 -66Q3686 -78.3 3701 -99.3Q3716 -120.3 3721.5 -147.2Q3727 -174 3727 -204.4V-1351.4Q3727 -1373.1 3722 -1400Q3717 -1426.8 3702.5 -1449.3Q3688 -1471.8 3661.5 -1487Q3635 -1502.2 3591 -1502.2V-1558.8H4153V-1502.2Q4113 -1502.2 4086.5 -1490.6Q4060 -1479 4044.5 -1460.2Q4029 -1441.3 4023 -1415.9Q4017 -1390.5 4017 -1363V-204.4Q4017 -182.7 4022 -156.6Q4027 -130.5 4041.5 -108Q4056 -85.5 4082.5 -69.6Q4109 -53.6 4153 -53.6ZM3718 -1944.5Q3718 -1990.8 3730.5 -2032.2Q3743 -2073.5 3764 -2103.9Q3785 -2134.4 3813.5 -2152.5Q3842 -2170.7 3874 -2170.7Q3906 -2170.7 3934.5 -2152.5Q3963 -2134.4 3984 -2103.9Q4005 -2073.5 4017.5 -2032.2Q4030 -1990.8 4030 -1944.5Q4030 -1898 4017.5 -1856.7Q4005 -1815.4 3984 -1784.9Q3963 -1754.5 3934.5 -1737.1Q3906 -1719.7 3874 -1719.7Q3842 -1719.7 3813.5 -1737.1Q3785 -1754.5 3764 -1784.9Q3743 -1815.4 3730.5 -1856.7Q3718 -1898 3718 -1944.5ZM4261 -53.6Q4300 -53.6 4326 -64.5Q4352 -75.4 4367.5 -94.2Q4383 -113.1 4389.5 -138.5Q4396 -163.8 4396 -192.8V-2088Q4396 -2109.8 4390.5 -2135.1Q4385 -2160.5 4370 -2181.5Q4355 -2202.5 4329 -2216.3Q4303 -2230.1 4261 -2230.1V-2286.7H4687V-195.8Q4687 -174 4692.5 -149.3Q4698 -124.7 4713 -103.7Q4728 -82.6 4754.5 -68.1Q4781 -53.6 4822 -53.6V0H4261ZM5359.5 -2807.3H5931.4V158H10067.4Q10023.3 220.3 9993.1 302.7Q9963 385.1 9944.4 460.8Q9923.5 550 9910.8 640.8L9856.2 657.6Q9862 627.3 9863.8 597.1Q9865.5 566.8 9865.5 541.5Q9865.5 430.5 9817.4 408.7Q9769.2 386.8 9679.9 367.5Q9590.6 348.1 7815.5 350.6Q6040.4 353.2 5879.2 353.2L5359.5 289.2V227Q5421 227 5460.4 209.4Q5499.8 191.7 5523 160.6Q5546.2 129.5 5554.9 89.1Q5563.6 48.7 5563.6 3.3V-2524.7Q5563.6 -2558.4 5554.9 -2597.1Q5546.2 -2635.8 5523.6 -2668.6Q5501 -2701.3 5461.6 -2723.2Q5422.1 -2745.1 5359.5 -2745.1ZM6687.4 -1621.1Q6762.4 -1621.1 6824.9 -1597.9Q6887.4 -1574.7 6935.9 -1541.3Q6984.4 -1508 7019.9 -1470.3Q7055.4 -1432.6 7076.4 -1402.1Q7107.4 -1437 7143.4 -1465.2Q7179.4 -1493.5 7216.4 -1513.8Q7253.4 -1534.1 7289.9 -1545Q7326.4 -1555.8 7359.4 -1558.8L7371.4 -1510.9Q7331.4 -1487.7 7299.4 -1435.5Q7272.4 -1390.5 7249.4 -1312.2Q7226.4 -1234 7224.4 -1107.8Q7223.4 -1033.8 7223.4 -954.1Q7223.4 -874.4 7222.9 -796.8Q7222.4 -719.2 7221.9 -648.9Q7221.4 -578.5 7220.9 -523.4Q7220.4 -468.3 7220.4 -434.3Q7220.4 -400.2 7220.4 -394.4Q7220.4 -268.2 7242.9 -189.9Q7265.4 -111.6 7293.4 -66.7Q7326.4 -14.5 7367.4 8.7L7355.4 56.5Q7306.4 53.6 7250.4 31.9Q7194.4 10.2 7141.4 -29Q7088.4 -68.1 7043.4 -122.5Q6998.4 -176.9 6970.4 -246.5Q6950.4 -191.4 6919.4 -139.2Q6888.4 -87 6843.4 -46.4Q6798.4 -5.8 6737.4 19.6Q6676.4 44.9 6597.4 44.9Q6467.4 44.9 6368.9 -22.5Q6270.4 -89.9 6204.4 -199.4Q6138.4 -308.8 6104.9 -446.6Q6071.4 -584.4 6071.4 -725Q6071.4 -830.9 6088.9 -938.2Q6106.4 -1045.5 6140.9 -1144.8Q6175.4 -1244.1 6226.9 -1331.1Q6278.4 -1418.1 6346.9 -1482.6Q6415.4 -1547.1 6500.4 -1584.1Q6585.4 -1621.1 6687.4 -1621.1ZM6691.4 -107.3Q6761.4 -107.3 6807.4 -153.7Q6853.4 -200.1 6880.9 -266.8Q6908.4 -333.5 6921.4 -407.4Q6934.4 -481.4 6939.4 -537.9L6947.4 -1087.5Q6945.4 -1118 6939.9 -1161.5Q6934.4 -1205 6923.4 -1251.3Q6912.4 -1297.8 6894.9 -1344.9Q6877.4 -1392 6850.4 -1428.2Q6823.4 -1464.5 6785.9 -1487.7Q6748.4 -1510.9 6698.4 -1510.9Q6623.4 -1510.9 6562.4 -1455.8Q6501.4 -1400.7 6458.4 -1305.7Q6415.4 -1210.8 6391.9 -1084.6Q6368.4 -958.4 6368.4 -816.4Q6368.4 -630.8 6395.9 -497.4Q6423.4 -363.9 6468.9 -276.9Q6514.4 -189.9 6572.4 -148.6Q6630.4 -107.3 6691.4 -107.3ZM7523.4 -2283.8H7961.4Q7961.4 -2163.4 7956.4 -2061.9Q7951.4 -1960.4 7943.4 -1871.9Q7935.4 -1783.5 7925.4 -1705.2Q7915.4 -1626.9 7904.4 -1553Q7957.4 -1580.5 8015.4 -1595Q8073.4 -1609.5 8142.4 -1609.5Q8253.4 -1609.5 8342.9 -1576.2Q8432.4 -1542.8 8501.9 -1484.1Q8571.4 -1425.3 8620.9 -1345.6Q8670.4 -1265.8 8702.4 -1173Q8734.4 -1080.2 8749.4 -979.5Q8764.4 -878.7 8764.4 -778.6Q8764.4 -682.9 8749.4 -585.1Q8734.4 -487.2 8701.9 -395.9Q8669.4 -304.5 8619.9 -224Q8570.4 -143.5 8500.9 -84.1Q8431.4 -24.6 8342.4 10.1Q8253.4 44.9 8142.4 44.9Q8035.4 44.9 7948.4 10.9Q7861.4 -23.2 7792.4 -82.6Q7723.4 -142.1 7672.9 -222.6Q7622.4 -303.1 7589.4 -394.4Q7556.4 -485.8 7539.9 -584.3Q7523.4 -682.9 7523.4 -778.6V-804.8Q7524.4 -932.4 7535.9 -1029.5Q7547.4 -1126.6 7563.4 -1212.9Q7579.4 -1299.2 7597.9 -1383.3Q7616.4 -1467.4 7630.4 -1567.4Q7644.4 -1667.5 7652.4 -1793.7Q7660.4 -1919.8 7656.4 -2090.9Q7655.4 -2112.7 7649.9 -2136.6Q7644.4 -2160.5 7629.4 -2181.5Q7614.4 -2202.5 7588.9 -2216.3Q7563.4 -2230.1 7523.4 -2230.1ZM7828.4 -784.4Q7828.4 -646.7 7841.9 -516.2Q7855.4 -385.7 7889.9 -284.2Q7924.4 -182.7 7983.9 -119.6Q8043.4 -56.5 8135.4 -53.6Q8196.4 -53.6 8244.4 -83.4Q8292.4 -113.1 8328.4 -165.3Q8364.4 -217.5 8389.4 -287.1Q8414.4 -356.7 8430.4 -436.4Q8446.4 -516.2 8453.9 -601.8Q8461.4 -687.3 8463.4 -771.4Q8463.4 -856.9 8457.4 -945.4Q8451.4 -1033.8 8437.4 -1115.8Q8423.4 -1197.7 8400.4 -1269.5Q8377.4 -1341.2 8342.4 -1394.2Q8307.4 -1447.1 8259.4 -1477.5Q8211.4 -1508 8148.4 -1508Q8059.4 -1508 7998.9 -1450.7Q7938.4 -1393.5 7900.9 -1297Q7863.4 -1200.6 7846.4 -1074.4Q7829.4 -948.3 7828.4 -810.5ZM9233.4 29Q9162.4 29 9117.9 22.5Q9073.4 15.9 9044.9 7.2Q9016.4 -1.4 8998.4 -8Q8980.4 -14.5 8961.4 -14.5Q8969.4 -63.8 8972.4 -104.4Q8975.4 -145 8975.4 -178.3Q8975.4 -227.7 8969.4 -270.4Q8963.4 -313.2 8955.4 -359.6L8989.4 -362.5Q9011.4 -292.9 9053.9 -240Q9096.4 -187 9148.9 -150.8Q9201.4 -114.5 9258.4 -95.7Q9315.4 -76.8 9366.4 -76.8Q9429.4 -76.8 9478.4 -100.8Q9527.4 -124.7 9561.4 -166.8Q9595.4 -208.8 9612.9 -266.8Q9630.4 -324.8 9630.4 -394.4Q9630.4 -468.3 9609.9 -515.5Q9589.4 -562.6 9553.4 -591.6Q9517.4 -620.6 9469.4 -634.4Q9421.4 -648.1 9366.4 -656.9Q9324.4 -662.6 9276.4 -671.3Q9228.4 -680 9180.4 -697.5Q9132.4 -714.9 9087.9 -743.9Q9043.4 -772.9 9009.4 -817.8Q8975.4 -862.8 8954.9 -927.3Q8934.4 -991.8 8934.4 -1080.2Q8934.4 -1184.6 8963.4 -1262.9Q8992.4 -1341.2 9039.9 -1397.8Q9087.4 -1454.3 9149.4 -1490.6Q9211.4 -1526.8 9276.9 -1547.9Q9342.4 -1568.9 9406.9 -1577.6Q9471.4 -1586.3 9524.4 -1586.3Q9618.4 -1586.3 9688.9 -1572.5Q9759.4 -1558.8 9807.4 -1558.8Q9797.4 -1508 9793.9 -1460.9Q9790.4 -1413.8 9790.4 -1377.5Q9790.4 -1331.1 9795.9 -1288.3Q9801.4 -1245.5 9811.4 -1199.1L9776.4 -1196.2Q9758.4 -1257.1 9741.9 -1308.6Q9725.4 -1360.1 9691.9 -1397.1Q9658.4 -1434 9598.4 -1455.1Q9538.4 -1476.1 9432.4 -1476.1Q9398.4 -1476.1 9361.4 -1459.4Q9324.4 -1442.8 9293.9 -1408.7Q9263.4 -1374.6 9243.4 -1323.8Q9223.4 -1273.1 9223.4 -1205Q9223.4 -1115 9250.9 -1062.8Q9278.4 -1010.6 9317.4 -982.4Q9356.4 -954.1 9398.4 -944.7Q9440.4 -935.2 9469.4 -932.4Q9505.4 -928 9552.9 -919.3Q9600.4 -910.6 9649.9 -892.5Q9699.4 -874.4 9747.4 -845.4Q9795.4 -816.4 9833.4 -770Q9871.4 -723.5 9894.4 -657.6Q9917.4 -591.6 9917.4 -501.7Q9917.4 -382.8 9887.4 -297.2Q9857.4 -211.7 9805.9 -153Q9754.4 -94.2 9685.9 -58Q9617.4 -21.8 9541.4 -2.9Q9465.4 15.9 9386.4 22.5Q9307.4 29 9233.4 29Z"></path></svg></a>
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
