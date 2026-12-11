#!/usr/bin/env python3
"""Tell Bing (and other IndexNow engines) which URLs changed.

Run AFTER a deploy is live, never before: the engines fetch the key file from the site.

    python3 tools/indexnow.py          # dry run, prints what would be sent
    python3 tools/indexnow.py --send   # submits every URL in sitemap.xml

The key is public by design. It only proves that whoever pings also controls the site,
because the same value is served at https://www.ithillabs.com/<key>.txt.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "www.ithillabs.com"
KEY = "06de979115828dbc4442100edaaa7964"


def main():
    urls = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text())
    if not (ROOT / f"{KEY}.txt").exists():
        sys.exit(f"missing key file {KEY}.txt at the site root")
    body = {"host": HOST, "key": KEY,
            "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}
    if "--send" not in sys.argv:
        print(f"dry run: would submit {len(urls)} URLs to api.indexnow.org")
        print("\n".join(urls))
        return
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow replied {r.status} for {len(urls)} URLs (200 or 202 means accepted)")


if __name__ == "__main__":
    main()
