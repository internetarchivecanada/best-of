"""Render cover/best-of-cover.jpg (1200x630): mosaic of key-item thumbnails + title. Needs Chrome."""
import json, pathlib, subprocess, tempfile
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent
items = json.load(open(R / "data/items.json"))
key = [i for i in items if i.get("key") and (R / "public/thumbs" / f"{i['id']}.webp").exists()]
step = max(1, len(key) // 24)
pick = key[::step][:24]
n = len(items); y0, y1 = min(i["date"][:4] for i in items), max(i["date"][:4] for i in items)
tiles = "".join(f'<img src="file://{R}/public/thumbs/{i["id"]}.webp">' for i in pick)
html = f"""<!doctype html><html><head><meta charset=utf-8><style>
body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#15140f;font-family:Georgia,serif}}
.m{{position:absolute;inset:-20px;display:grid;grid-template-columns:repeat(6,1fr);gap:6px;transform:rotate(-4deg) scale(1.08)}}
.m img{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px;filter:saturate(.85)}}
.s{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(21,20,15,.95) 0%,rgba(21,20,15,.86) 52%,rgba(21,20,15,.35) 100%)}}
.t{{position:absolute;left:64px;top:150px;color:#f6f2e9}}
h1{{margin:0;font-size:104px;line-height:.95;letter-spacing:-2px}} h1 em{{color:#e2644d;font-style:italic}}
p{{margin:26px 0 0;font:500 30px/1.35 -apple-system,Helvetica,sans-serif;color:#e6dfd0}}
p b{{color:#fff}}
</style></head><body><div class=m>{tiles}</div><div class=s></div>
<div class=t><h1>Best of<br>the <em>Press</em></h1><p><b>{n} picks · {y0}–{y1}</b><br>The Internet Archive &amp; the Wayback Machine<br>in articles, broadcasts and talks</p></div></body></html>"""
d = tempfile.mkdtemp(); f = pathlib.Path(d) / "c.html"; f.write_text(html)
png = pathlib.Path(d) / "c.png"
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", f"--user-data-dir={d}/p",
                "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630", "--allow-file-access-from-files",
                "--virtual-time-budget=3000", f"--screenshot={png}", f"file://{f}"], capture_output=True, timeout=60)
im = Image.open(png).convert("RGB")
im.save(R / "cover/best-of-cover.jpg", quality=88)
im.save(R / "public/static/cover.jpg", quality=85)
print(im.size, len(pick))
