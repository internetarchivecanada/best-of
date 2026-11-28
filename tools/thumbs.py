"""Fetch one thumbnail per item into public/thumbs/<id>.webp (640x360, centre crop).

Order tried for each item:
  1. item["image"]           an explicit image URL (YouTube, archive.org, chosen by hand)
  2. og:image / twitter:image of item["url"] (live page)
  3. the same, read from the Wayback Machine copy of the page
  4. item["itn_shot"]        the In the News screenshot, if the item came from there
Existing files are kept; pass --force to refetch, or ids to limit.
"""
import html, io, json, re, subprocess, sys, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "thumbs"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
ITN = "https://wayback-labs.sf.archive.org/inthenews/"


def get(url, binary=False, timeout=25):
    try:
        r = subprocess.run(["curl", "-sLk", "--compressed", "-m", str(timeout), "-A", UA, url],
                           capture_output=True, timeout=timeout + 5)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode != 0 or not r.stdout:
        return None
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def og_image(page_url):
    page = get(page_url)
    if not page:
        return None
    for pat in (r'<meta[^>]+(?:property|name)=["\'](?:og:image(?::secure_url)?|twitter:image(?::src)?)["\'][^>]*content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)["\']'):
        m = re.search(pat, page, re.I)
        if m:
            u = html.unescape(m.group(1)).strip()
            if u.startswith("//"):
                u = "https:" + u
            if u.startswith("/"):
                base = re.match(r"https?://[^/]+", page_url)
                u = (base.group(0) if base else "") + u
            return u
    return None


def wayback(url):
    j = get("https://archive.org/wayback/available?url=" + url)
    try:
        snap = json.loads(j)["archived_snapshots"]["closest"]
        ts = snap["timestamp"]
        return f"https://web.archive.org/web/{ts}id_/{url}"
    except Exception:
        return None


def save(data, dest):
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return False
    if im.width < 200 or im.height < 110:
        return False
    im = im.convert("RGB")
    tw, th = 640, 360
    scale = max(tw / im.width, th / im.height)
    im = im.resize((max(tw, round(im.width * scale)), max(th, round(im.height * scale))), Image.LANCZOS)
    left = (im.width - tw) // 2
    top = (im.height - th) // 2
    if im.height > th * 1.25:          # portrait-ish: keep the top (headlines, faces)
        top = min(top, round(im.height * 0.08))
    im.crop((left, top, left + tw, top + th)).save(dest, "WEBP", quality=80)
    return True


def candidates(it):
    if it.get("image"):
        yield "image", it["image"]
    if it.get("url") and not it.get("no_og"):
        u = og_image(it["url"])
        if u:
            yield "og", u
        w = wayback(it["url"])
        if w:
            page = get(w)
            if page:
                m = re.search(r'(?:og:image|twitter:image)["\'][^>]*content=["\']([^"\']+)', page, re.I)
                if m:
                    img = html.unescape(m.group(1))
                    yield "wayback-og", img
                    if img.startswith("http"):
                        yield "wayback-og-copy", "https://web.archive.org/web/2im_/" + img
    if it.get("itn_shot"):
        yield "itn", ITN + it["itn_shot"]


def main():
    force = "--force" in sys.argv
    only = {a for a in sys.argv[1:] if not a.startswith("--")}
    items = json.load(open(ROOT / "data" / "items.json"))
    OUT.mkdir(parents=True, exist_ok=True)
    log = {}
    for it in items:
        if only and it["id"] not in only:
            continue
        dest = OUT / f"{it['id']}.webp"
        if (dest.exists() and not force) or it.get("no_thumb"):
            continue
        got = None
        for how, src in candidates(it):
            data = get(src, binary=True)
            if data and save(data, dest):
                got = (how, src)
                break
        log[it["id"]] = got
        print(("ok  " if got else "MISS"), it["id"], got[0] if got else "")
    misses = [k for k, v in log.items() if not v]
    print(f"{len(log) - len(misses)} fetched, {len(misses)} missing: {' '.join(misses)}")


if __name__ == "__main__":
    main()
