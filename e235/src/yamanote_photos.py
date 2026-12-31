"""Wikimedia Commons から山手線E235系の写真をまとめて保存する。

使い方:  python yamanote_photos.py          (各テーマ最大15枚)
         python yamanote_photos.py 30       (各テーマ最大30枚)
保存先:  yamanote_photos/<テーマ>/  と  credits.csv(撮影者・ライセンス・出典)
追加インストール不要(Python 3.8以降)。再実行すると続きから取得する。
"""
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "YamanotePhotoFetcher/1.0 (personal 3D modelling reference; Python urllib)"
OUT = Path("yamanote_photos")
WIDTH = 1920
WAIT = 1.0

THEMES = {
    "exterior": ["E235 Yamanote Line", "山手線 E235系"],
    "interior": ["E235 interior", "E235系 車内"],
    "bogie": ["E235 bogie", "E235系 台車"],
    "roof_pantograph": ["E235 pantograph", "E235系 パンタグラフ"],
}


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            retry = e.headers.get("Retry-After", "")
            time.sleep(int(retry) if retry.isdigit() else 5 * 2 ** attempt)


def search(query, limit):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6,
        "gsrlimit": min(limit, 50), "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata", "iiurlwidth": WIDTH,
        "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl",
    }
    data = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    pages = data.get("query", {}).get("pages", {}).values()
    return sorted(pages, key=lambda p: p.get("index", 0))


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text or "")).strip()


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    seen, credits, saved, failed = set(), [], 0, 0
    for theme, queries in THEMES.items():
        folder = OUT / theme
        folder.mkdir(parents=True, exist_ok=True)
        count = 0
        for query in queries:
            for page in search(query, limit):
                info = (page.get("imageinfo") or [{}])[0]
                if count >= limit:
                    break
                if page["pageid"] in seen or info.get("mime") not in ("image/jpeg", "image/png"):
                    continue
                seen.add(page["pageid"])
                title = page["title"].split(":", 1)[-1]
                stem = re.sub(r"[^\w.-]+", "_", Path(title).stem)[:80]
                ext = ".png" if info["mime"] == "image/png" else ".jpg"
                path = folder / f"{stem}_{page['pageid']}{ext}"
                if not path.exists():
                    try:
                        body = get(info.get("thumburl") or info["url"])
                    except OSError as e:
                        failed += 1
                        print(f"  失敗: {title} ({e})")
                        continue
                    path.write_bytes(body)
                    saved += 1
                    time.sleep(WAIT)
                count += 1
                meta = info.get("extmetadata", {})
                credits.append([
                    path.relative_to(OUT).as_posix(),
                    clean(meta.get("Artist", {}).get("value")),
                    clean(meta.get("LicenseShortName", {}).get("value")),
                    meta.get("LicenseUrl", {}).get("value", ""),
                    info.get("descriptionurl", ""),
                ])
        print(f"{theme}: {count}枚")
    with open(OUT / "credits.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "author", "license", "license_url", "source"])
        w.writerows(credits)
    print(f"完了: 新規{saved}枚 / 失敗{failed}枚 → {OUT.resolve()}")


if __name__ == "__main__":
    main()
