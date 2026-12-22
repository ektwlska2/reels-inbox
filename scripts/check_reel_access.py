"""Show what Instagram serves publicly (no login) for reels: the reel page and its embed page.

Run on a GitHub runner: Backtest workflow, script = ../scripts/check_reel_access.py
"""
import html
import re
import urllib.request

REELS = ["DhHIyV4hMRP", "DhGZEnKBrwm", "DhDdkdWy6JH"]  # the last one downloads fine
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"

for reel in REELS:
    for path in (f"reel/{reel}/", f"p/{reel}/embed/captioned/"):
        print(f"== {path}")
        try:
            req = urllib.request.Request(f"https://www.instagram.com/{path}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                body, status, final = r.read().decode("utf-8", "replace"), r.status, r.geturl()
        except Exception as e:
            print("  failed:", e)
            continue
        print("  status", status, "bytes", len(body), "final", final.split("?")[0])
        for tag in ("og:title", "og:description", "og:type"):
            m = re.search(rf'property="{tag}" content="([^"]*)"', body)
            print(f"  {tag}:", html.unescape(m.group(1))[:900] if m else None)
        cap = re.search(r'class="Caption"(.*?)class="CaptionComments"', body, re.S)
        print("  embed caption:", html.unescape(re.sub(r"<[^>]+>", " ", cap.group(1)))[:1500] if cap else None)
        for word in ("video_url", ".mp4", "EmbedIsBroken", "may be broken", "Restricted", "age", "log in to"):
            print(f"  has {word!r}:", word in body)
