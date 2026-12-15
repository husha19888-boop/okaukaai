#!/usr/bin/env python3
"""Ochiq litsenziyali kadr qidirish: Wikimedia Commons (video+rasm) va NASA (PD).
Ishlatish:
  python3 footage_search.py commons "night city timelapse" --type video --n 10
  python3 footage_search.py nasa "earth from space" --type video --n 10
  python3 footage_search.py get URL chiqish_fayl     # yuklab olish
Natija: sarlavha, litsenziya, muallif, o'lcham/davomiylik, to'g'ridan-to'g'ri URL.
Faqat PD / CC0 / CC BY / CC BY-SA qaytaradi (NC/ND va noaniq litsenziyalar tashlanadi).
"""
import json, re, sys, time, urllib.parse, urllib.request, urllib.error, argparse, html

UA = {"User-Agent": "okauka-footage/1.1 (https://github.com/husha19888-boop/okaukaai; educational video tool)"}
OK = re.compile(r"^(public domain|pd|cc0|cc[- ]by(-sa)?[- ]?\d?(\.\d)?)", re.I)

def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 4: raise
            w = 15 * (k + 1); print(f"429 — {w} s kutaman...", file=sys.stderr); time.sleep(w)

def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

def commons(q, typ, n):
    ft = "filetype:video" if typ == "video" else "filetype:bitmap"
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": f"{q} {ft}", "gsrlimit": min(50, n * 4), "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280})
    out = []
    for p in (get(api).get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        lic = strip(m.get("LicenseShortName", {}).get("value", ""))
        if not OK.match(lic) or "nc" in lic.lower() or "nd" in lic.lower():
            continue
        url = (ii.get("url") or "").split("?")[0]
        if typ == "video" and "/commons/" in url:   # asl fayl 429 beradi -> 720p transkod nusxa
            a, b = url.split("/commons/", 1); name = b.rsplit("/", 1)[-1]
            url = f"{a}/commons/transcoded/{b}/{name}.720p.vp9.webm"
        elif typ == "image" and ii.get("thumburl"):
            url = ii["thumburl"].split("?")[0]           # 1280px thumb (asl fayl o'rniga)
        out.append({"title": p["title"], "license": lic,
                    "author": strip(m.get("Artist", {}).get("value", ""))[:80],
                    "size": f'{ii.get("width")}x{ii.get("height")}',
                    "duration": ii.get("duration"), "mime": ii.get("mime"),
                    "url": url, "thumb": ii.get("thumburl"),
                    "page": ii.get("descriptionurl")})
        if len(out) >= n: break
    return out

def nasa(q, typ, n):
    d = get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": typ}))
    out = []
    for it in d["collection"]["items"][: n]:
        meta = it["data"][0]
        try:
            files = get(it["href"])
        except Exception:
            files = []
        pick = [f for f in files if f.endswith((".mp4",) if typ == "video" else (".jpg", ".png"))]
        pref = [f for f in pick if "~orig" in f or "~large" in f] or pick
        out.append({"title": meta.get("title"), "license": "Public domain (NASA)",
                    "author": meta.get("photographer") or meta.get("center", "NASA"),
                    "date": meta.get("date_created", "")[:10], "url": (pref or [None])[0],
                    "page": f'https://images.nasa.gov/details/{meta.get("nasa_id")}'})
    return out

def download(url, out):
    url = url.replace("http://images-assets.nasa.gov", "https://images-assets.nasa.gov")
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(out, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b)
            print("yuklandi:", out); return
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < 4:
                w = 15 * (k + 1); print(f"429 — {w} s kutaman..."); time.sleep(w); continue
            if e.code == 404 and "/transcoded/" in url and ".720p." in url:
                url = url.replace(".720p.", ".480p."); continue
            raise

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src", choices=["commons", "nasa", "get"])
    ap.add_argument("query"); ap.add_argument("out", nargs="?")
    ap.add_argument("--type", default="video", choices=["video", "image"])
    ap.add_argument("--n", type=int, default=8)
    a = ap.parse_args()
    if a.src == "get":
        download(a.query, a.out or a.query.rsplit("/", 1)[-1].split("?")[0]); sys.exit()
    res = commons(a.query, a.type, a.n) if a.src == "commons" else nasa(a.query, a.type, a.n)
    print(json.dumps(res, ensure_ascii=False, indent=1))
