#!/usr/bin/env python3
"""jojoa 공유 미리보기 페이지 + 사이트맵 자동 생성 (GitHub Actions에서 실행)"""
import html, json, os, re, sys, urllib.request

SUPA = os.environ.get("SUPA_URL", "https://xwqocchruvgeltcjxrbw.supabase.co")
KEY = "sb_publishable_4enpw36x57BlF7WK7J-gBA_rhwb-nT-"   # 공개용 키 (사이트 코드에도 들어 있는 값)
SITE = "https://jojoa.co.kr"
OUT = "v"

def fetch():
    url = SUPA + "/rest/v1/videos?select=id,title,description,thumb_path,uploader_name,created_at&order=created_at.desc&limit=5000"
    req = urllib.request.Request(url, headers={"apikey": KEY, "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def page(v):
    e = lambda s: html.escape(str(s or ""), quote=True)
    vid = int(v["id"])
    title = (v.get("title") or "jojoa 동영상").strip()
    desc = re.sub(r"\s+", " ", v.get("description") or "").strip()[:150] or f"{v.get('uploader_name') or '익명'}님의 영상 - jojoa 동영상"
    img = f"{SUPA}/storage/v1/object/public/videos/{v['thumb_path']}" if v.get("thumb_path") else f"{SITE}/icon-192.png"
    share = f"{SITE}/v/{vid}.html"
    watch = f"{SITE}/watch.html?id={vid}"
    card = "summary_large_image" if v.get("thumb_path") else "summary"
    return f"""<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} - jojoa 동영상</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{watch}">
<meta property="og:type" content="video.other">
<meta property="og:site_name" content="jojoa 동영상">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(img)}">
<meta property="og:url" content="{share}">
<meta name="twitter:card" content="{card}">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(img)}">
<meta http-equiv="refresh" content="0;url=/watch.html?id={vid}">
<script>location.replace('/watch.html?id={vid}'+location.hash);</script>
</head><body style="background:#0f0f0f;color:#f1f1f1;font-family:sans-serif;padding:24px">
<a style="color:#a78bfa" href="/watch.html?id={vid}">{e(title)} - 영상 보러 가기</a>
</body></html>
"""

def main():
    vids = fetch()
    if not isinstance(vids, list):
        sys.exit("영상 목록을 받지 못했어요: " + str(vids)[:200])
    os.makedirs(OUT, exist_ok=True)
    keep = set()
    for v in vids:
        name = f"{int(v['id'])}.html"
        keep.add(name)
        body = page(v)
        path = os.path.join(OUT, name)
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != body:
            open(path, "w", encoding="utf-8").write(body)
    for f in os.listdir(OUT):          # 삭제된 영상의 공유 페이지 정리
        if f.endswith(".html") and f not in keep:
            os.remove(os.path.join(OUT, f))
    urls = [f"  <url><loc>{SITE}{u}</loc></url>" for u in ["/", "/terms.html", "/privacy.html", "/contact.html"]]
    urls += [f"  <url><loc>{SITE}/watch.html?id={int(v['id'])}</loc><lastmod>{str(v['created_at'])[:10]}</lastmod></url>" for v in vids]
    open("sitemap.xml", "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    print(f"영상 {len(vids)}개 처리 완료")

if __name__ == "__main__":
    main()
