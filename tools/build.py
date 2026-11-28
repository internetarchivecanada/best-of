"""Build the static site in public/ from data/items.json.

  public/index.html            every item, newest year first, as tiles
  public/item/<id>/index.html  one page per item (player for videos)
  public/about/index.html
  public/sitemap.xml, public/items.json
"""
import datetime, html, json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
BASE = "/best-of/"
SITE = "https://wayback-labs.sf.archive.org" + BASE
TITLE = "Best of the Press"
SUB = "The Internet Archive, its Wayback Machine, Open Library and TV News Archive in the news, 1996–2026"
FEEDBACK = "mailto:info@archive.org?subject=Best%20of%20the%20Press"

TOPIC_KEYS = {"Wayback Machine": "wayback", "Open Library": "openlibrary", "TV News Archive": "tvnews"}


def subtitle(up=""):
    def a(label, key):
        href = f"{up}./" + (f"?topic={key}" if key else "")
        return f'<a class="tl" href="{href}" data-topic="{key}">{label}</a>'
    return (f"The {a('Internet Archive', '')}, its {a('Wayback Machine', 'wayback')}, "
            f"{a('Open Library', 'openlibrary')} and {a('TV News Archive', 'tvnews')} in the news, 1996–2026")


KINDS = {
    "video": ("Watch", "▶"),
    "audio": ("Listen", "♪"),
    "article": ("Read", "¶"),
    "event": ("At the Archive", "●"),
}

e = lambda s: html.escape(str(s or ""), quote=True)


def fmt_date(d):
    if d and len(d) == 7:
        return datetime.date.fromisoformat(d + "-01").strftime("%B %Y")
    try:
        dt = datetime.date.fromisoformat(d)
        return dt.strftime("%-d %B %Y")
    except Exception:
        return d or ""


def fold(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def embed_src(it):
    em = it.get("embed") or {}
    if "youtube" in em:
        q = "?rel=0" + (f"&start={em['start']}" if em.get("start") else "")
        return f"https://www.youtube-nocookie.com/embed/{em['youtube']}{q}"
    if "archive" in em:
        q = []
        if em.get("start") is not None:
            q.append(f"start={em['start']}")
        if em.get("end") is not None:
            q.append(f"end={em['end']}")
        return f"https://archive.org/embed/{em['archive']}" + ("?" + "&".join(q) if q else "")
    return None


import hashlib
CSS = r"""
:root{--paper:#f6f2e9;--card:#fffdf8;--ink:#1c1a16;--soft:#5b554b;--faint:#8a8378;--rule:#e2dccf;
--accent:#b4321f;--accent-ink:#fff;--key:#1f4e79;--shadow:0 1px 2px rgba(40,30,10,.06),0 6px 18px rgba(40,30,10,.07)}
@media (prefers-color-scheme:dark){:root{--paper:#15140f;--card:#1f1d17;--ink:#f1ece0;--soft:#bdb5a6;--faint:#8f877a;
--rule:#353127;--accent:#e2644d;--accent-ink:#15140f;--key:#8db8e0;--shadow:0 1px 2px rgba(0,0,0,.3),0 8px 22px rgba(0,0,0,.35)}}
*{box-sizing:border-box}
html{scroll-padding-top:120px}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:inherit}
.serif{font-family:Georgia,"Iowan Old Style","Times New Roman",serif}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:8px;background:var(--card);padding:6px 10px;z-index:99}
header.top{display:flex;align-items:center;gap:16px;padding:22px 24px 14px;max-width:1320px;margin:0 auto}
header.top img{width:54px;height:54px;flex:none;filter:invert(1)}
@media (prefers-color-scheme:dark){header.top img{filter:none}}
header.top h1{margin:0;font:700 clamp(1.6rem,3.4vw,2.5rem)/1.05 Georgia,"Times New Roman",serif;letter-spacing:-.01em}
header.top h1 a{text-decoration:none}
header.top p{margin:4px 0 0;color:var(--soft);font-size:.98rem}
header.top nav{margin-left:auto;font-size:.92rem}
header.top nav a{margin-left:16px;color:var(--soft)}
.bar{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--paper) 92%,transparent);backdrop-filter:blur(8px);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.bar .in{max-width:1320px;margin:0 auto;padding:10px 24px;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{font:inherit;font-size:.88rem;border:1px solid var(--rule);background:var(--card);color:var(--ink);padding:5px 12px;border-radius:999px;cursor:pointer;text-decoration:none}
.chip[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.chip .n{opacity:.6;margin-left:4px;font-size:.8em}
.years{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;flex:1 1 300px;min-width:0;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 18px,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(90deg,transparent 0,#000 18px,#000 calc(100% - 28px),transparent);padding:0 14px}
.years::-webkit-scrollbar{display:none}
.years a{font-size:.8rem;color:var(--soft);text-decoration:none;padding:3px 6px;border-radius:5px;white-space:nowrap}
.years a:hover{background:var(--card);color:var(--ink)}
.count{font-size:.85rem;color:var(--faint);margin-left:auto}
header.top p.sub a.tl{color:var(--ink);text-decoration:underline;text-decoration-color:var(--rule);text-decoration-thickness:2px;text-underline-offset:3px;border-radius:4px;padding:0 2px}
header.top p.sub a.tl:hover{text-decoration-color:var(--accent)}
header.top p.sub a.tl[aria-current=true]{background:var(--ink);color:var(--paper);text-decoration:none}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.search{flex:0 1 260px;min-width:180px}
.search input{width:100%;font:inherit;font-size:.9rem;padding:6px 12px;border:1px solid var(--rule);border-radius:999px;background:var(--card);color:var(--ink)}
.search input:focus{outline:2px solid var(--key);outline-offset:1px}
.none{padding:30px 0;color:var(--soft);font-size:1.05rem}
.none[hidden]{display:none}
main{max-width:1320px;margin:0 auto;padding:8px 24px 40px}
.intro{max-width:760px;color:var(--soft);margin:18px 0 6px}
section.year{display:grid;grid-template-columns:110px 1fr;gap:18px;padding:26px 0 8px;border-bottom:1px solid var(--rule)}
section.year[hidden]{display:none}
.yl{position:relative}
.yl h2{position:sticky;top:70px;margin:0;font:700 2.6rem/1 Georgia,serif;color:var(--accent);letter-spacing:-.02em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));grid-auto-flow:row dense;gap:18px;align-content:start}
.tile{display:flex;flex-direction:column;background:var(--card);border-radius:10px;overflow:hidden;box-shadow:var(--shadow);text-decoration:none;color:inherit;transition:transform .15s ease,box-shadow .15s ease;position:relative}
.tile:hover,.tile:focus-visible{transform:translateY(-3px);box-shadow:0 2px 4px rgba(0,0,0,.08),0 14px 30px rgba(40,30,10,.16)}
.tile:focus-visible{outline:3px solid var(--key);outline-offset:2px}
.tile[hidden]{display:none}
.tile.key{grid-column:span 2}
@media (max-width:640px){.tile.key{grid-column:span 1}}
.thumb{position:relative;aspect-ratio:16/9;background:#2a2722;overflow:hidden}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.thumb .noimg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:16px;text-align:center;font:600 1.1rem/1.2 Georgia,serif;color:#f1ece0;background:linear-gradient(135deg,#3b2f22,#1f4e79)}
.badge{position:absolute;left:10px;bottom:10px;background:rgba(15,13,10,.82);color:#fff;font-size:.76rem;font-weight:600;padding:3px 8px;border-radius:5px;letter-spacing:.02em}
.badge.video,.badge.event{background:var(--accent);color:var(--accent-ink)}
.play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none}
.play span{width:58px;height:58px;border-radius:50%;background:rgba(15,13,10,.62);display:flex;align-items:center;justify-content:center;color:#fff;font-size:22px;padding-left:4px;transition:background .15s}
.tile:hover .play span{background:var(--accent)}
.star{position:absolute;right:10px;top:10px;background:var(--key);color:#fff;font-size:.72rem;font-weight:700;padding:2px 8px;border-radius:5px;letter-spacing:.04em;text-transform:uppercase}
@media (prefers-color-scheme:dark){.star{color:#15140f}}
.body{padding:12px 14px 14px;display:flex;flex-direction:column;gap:5px;flex:1}
.meta{font-size:.78rem;color:var(--faint);display:flex;gap:6px;flex-wrap:wrap}
.meta b{color:var(--soft);font-weight:600}
.body h3{margin:0;font:700 1.06rem/1.25 Georgia,serif}
.tile.key .body h3{font-size:1.3rem}
.body p{margin:0;font-size:.88rem;color:var(--soft);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.tile.key .body p{-webkit-line-clamp:4}
.quote{font:italic .92rem/1.4 Georgia,serif;color:var(--ink);border-left:3px solid var(--accent);padding-left:10px;margin:4px 0 0}
.empty{padding:40px 0;color:var(--soft)}
dialog{border:0;padding:0;background:var(--card);color:var(--ink);border-radius:12px;width:min(980px,94vw);max-height:92vh;box-shadow:0 30px 80px rgba(0,0,0,.45)}
dialog::backdrop{background:rgba(10,8,5,.72)}
dialog .frame{aspect-ratio:16/9;background:#000}
dialog iframe{width:100%;height:100%;border:0;display:block}
dialog .cap{padding:14px 18px 18px;display:flex;gap:12px;align-items:flex-start}
dialog .cap h3{margin:0 0 4px;font:700 1.15rem/1.3 Georgia,serif}
dialog .cap p{margin:0;font-size:.9rem;color:var(--soft)}
dialog .cap .links{margin-top:8px;font-size:.88rem}
dialog .cap .links a{margin-right:14px}
dialog .x{margin-left:auto;font:inherit;font-size:1.3rem;line-height:1;background:none;border:0;color:var(--soft);cursor:pointer;padding:4px 8px}
.page{max-width:900px;margin:0 auto;padding:10px 24px 40px}
.page h1{font:700 clamp(1.5rem,3vw,2.2rem)/1.15 Georgia,serif;margin:10px 0 6px}
.page .player{aspect-ratio:16/9;background:#000;border-radius:10px;overflow:hidden;margin:16px 0}
.page .player iframe{width:100%;height:100%;border:0}
.page .hero{border-radius:10px;overflow:hidden;margin:16px 0;aspect-ratio:16/9;background:#2a2722}
.page .hero img{width:100%;height:100%;object-fit:cover;display:block}
.page .go{display:inline-block;background:var(--ink);color:var(--paper);padding:9px 16px;border-radius:8px;text-decoration:none;font-weight:600;margin:6px 10px 6px 0}
.page .go.alt{background:transparent;color:var(--ink);border:1px solid var(--rule)}
.crumbs{font-size:.88rem;color:var(--soft)}
footer{border-top:1px solid var(--rule);color:var(--soft);font-size:.86rem;text-align:center;padding:22px 16px 34px}
footer p{margin:4px 0}
@media (max-width:760px){
  header.top{padding:16px 16px 10px;flex-wrap:wrap}header.top img{width:42px;height:42px}
  header.top nav{margin-left:0;width:100%}header.top nav a{margin:0 14px 0 0}
  .bar .in{padding:8px 16px;gap:6px 10px}.count{margin-left:0;display:none}
  .search{flex:1 1 100%}
  .chips{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;width:100%}.chip{white-space:nowrap}
  main,.page{padding-left:16px;padding-right:16px}
  section.year{grid-template-columns:1fr;gap:8px}.yl h2{position:static;font-size:2rem}
}
@media (prefers-reduced-motion:reduce){.tile{transition:none}.tile:hover{transform:none}}
"""


VER = None


def head(title, desc, canon, depth=0):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}static/cover.jpg">
<link rel="stylesheet" href="{up}static/site.css?v={VER}">
<link rel="icon" href="{up}static/ia-logo.png">
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a href="https://archive.org/"><img src="{up}static/ia-logo.png" alt="Internet Archive"></a>
  <div><h1><a href="{up}./">{TITLE}</a></h1><p class="sub">{subtitle(up)}</p></div>
  <nav aria-label="Site"><a href="{up}./">All picks</a><a href="{up}about/">About</a><a href="https://web.archive.org/">Wayback Machine</a></nav>
</header>"""


FOOT = f"""<footer>
  <p>A Wayback Machine Labs experiment, Internet Archive.</p>
  <p>Feedback? <a href="{FEEDBACK}">Email us</a></p>
</footer>"""


def tile(it, up=""):
    label, icon = KINDS[it["kind"]]
    dur = f" · {e(it['duration'])}" if it.get("duration") else ""
    thumb_file = PUB / "thumbs" / f"{it['id']}.webp"
    if thumb_file.exists():
        img = f'<img src="{up}thumbs/{e(it["id"])}.webp" alt="" loading="lazy" width="640" height="360">'
    else:
        img = f'<div class="noimg">{e(it["outlet"])}</div>'
    playable = bool(embed_src(it))
    play = '<div class="play" aria-hidden="true"><span>▶</span></div>' if playable else ""
    star = '<span class="star">Key</span>' if it.get("key") else ""
    quote = f'<p class="quote">“{e(it["quote"])}”</p>' if it.get("quote") else ""
    author = f" · {e(it['author'])}" if it.get("author") else ""
    href = f"{up}item/{e(it['id'])}/"
    hay = " ".join(str(it.get(f) or "") for f in ("title", "outlet", "author", "summary", "quote", "speakers", "date"))
    hay += " " + fmt_date(it["date"]) + " " + KINDS[it["kind"]][0] + " " + " ".join(it.get("topics", []))
    data = f'data-kind="{it["kind"]}" data-key="{1 if it.get("key") else 0}" data-id="{e(it["id"])}" data-s="{e(fold(hay))}" data-t="{' '.join(TOPIC_KEYS[x] for x in it.get('topics', []))}"'
    if playable:
        data += f' data-embed="{e(embed_src(it))}"'
    return f"""<a class="tile{' key' if it.get('key') else ''}" href="{href}" {data}>
  <div class="thumb">{img}{play}<span class="badge {it['kind']}">{icon} {label}{dur}</span>{star}</div>
  <div class="body"><div class="meta"><b>{e(it['outlet'])}</b><span>{fmt_date(it['date'])}{author}</span></div>
  <h3>{e(it['title'])}</h3>{quote}<p>{e(it['summary'])}</p></div>
</a>"""


JS = r"""
(function(){
const tiles=[...document.querySelectorAll('.tile')];
const secs=[...document.querySelectorAll('section.year')];
const chips=[...document.querySelectorAll('.chip[data-f]')];
const count=document.getElementById('count');
const qi=document.getElementById('q');
const fold=t=>t.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
let qt;qi.addEventListener('input',()=>{clearTimeout(qt);qt=setTimeout(()=>{const p=new URLSearchParams(location.search);
  qi.value.trim()?p.set('q',qi.value.trim()):p.delete('q');history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply()},120)});
document.querySelectorAll('a.tl').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();const p=new URLSearchParams(location.search);
  const k=a.dataset.topic;k&&p.get('topic')!==k?p.set('topic',k):p.delete('topic');
  history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply();document.getElementById('main').scrollIntoView({behavior:'smooth'})}));
qi.form.addEventListener('submit',ev=>{ev.preventDefault();qi.blur()});
function apply(){
  const p=new URLSearchParams(location.search);const k=p.get('kind')||'';const key=p.get('key')==='1';
  const q=fold(p.get('q')||'');const tp=p.get('topic')||'';
  document.querySelectorAll('a.tl').forEach(a=>a.setAttribute('aria-current',String(a.dataset.topic===tp)));const words=q.split(/\s+/).filter(Boolean);
  if(document.activeElement!==qi)qi.value=p.get('q')||'';
  chips.forEach(c=>{const f=c.dataset.f;c.setAttribute('aria-pressed',String(f==='key'?key:(f===k)||(f==='all'&&!k&&!key&&!tp&&!words.length)))});
  let n=0;tiles.forEach(t=>{const ok=(!k||t.dataset.kind===k)&&(!key||t.dataset.key==='1')&&words.every(w=>t.dataset.s.includes(w))&&(!tp||t.dataset.t.split(' ').includes(tp));t.hidden=!ok;if(ok)n++});
  secs.forEach(s=>{s.hidden=![...s.querySelectorAll('.tile')].some(t=>!t.hidden)});
  document.querySelectorAll('.years a').forEach(a=>{const s=document.getElementById(a.getAttribute('href').slice(1));a.hidden=s&&s.hidden});
  count.textContent=n+(n===1?' pick':' picks');
  document.getElementById('none').hidden=n>0;
  document.querySelector('.intro').hidden=!!(words.length||tp);
}
chips.forEach(c=>c.addEventListener('click',ev=>{ev.preventDefault();const f=c.dataset.f;const p=new URLSearchParams(location.search);
  if(f==='all'){p.delete('kind');p.delete('key');p.delete('q');p.delete('topic');qi.value=''}else if(f==='key'){p.get('key')==='1'?p.delete('key'):p.set('key','1')}else{p.get('kind')===f?p.delete('kind'):p.set('kind',f)}
  history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply()}));
apply();
const dlg=document.getElementById('player');const fr=dlg.querySelector('iframe');
function closeDlg(){fr.src='about:blank';dlg.close()}
dlg.querySelector('.x').addEventListener('click',closeDlg);
dlg.addEventListener('click',ev=>{if(ev.target===dlg)closeDlg()});
dlg.addEventListener('cancel',ev=>{ev.preventDefault();closeDlg()});
tiles.forEach(t=>{if(!t.dataset.embed)return;t.addEventListener('click',ev=>{
  if(ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.button)return;ev.preventDefault();
  const src=t.dataset.embed;fr.src=src+(src.includes('?')?'&':'?')+'autoplay=1';
  dlg.querySelector('h3').textContent=t.querySelector('h3').textContent;
  dlg.querySelector('.m').textContent=[...t.querySelector('.meta').children].map(c=>c.textContent).join(' · ');
  dlg.querySelector('.more').href=t.getAttribute('href');
  dlg.showModal();});});
})();
"""


def build():
    items = json.load(open(ROOT / "data" / "items.json"))
    items.sort(key=lambda x: x["date"], reverse=True)
    assert len({i["id"] for i in items}) == len(items)
    global VER
    VER = hashlib.sha1((CSS + JS).encode()).hexdigest()[:8]
    (PUB / "static").mkdir(parents=True, exist_ok=True)
    (PUB / "static" / "site.css").write_text(CSS)
    (PUB / "static" / "site.js").write_text(JS)

    years = {}
    for it in items:
        years.setdefault(it["date"][:4], []).append(it)
    kc = {k: sum(1 for i in items if i["kind"] == k) for k in KINDS}
    nkey = sum(1 for i in items if i.get("key"))
    first, last = min(years), max(years)

    chips = ['<a class="chip" data-f="all" href="./" aria-pressed="true">All</a>']
    for k, (label, icon) in KINDS.items():
        if kc[k]:
            chips.append(f'<a class="chip" data-f="{k}" href="./?kind={k}" aria-pressed="false">{icon} {label}<span class="n">{kc[k]}</span></a>')
    chips.append(f'<a class="chip" data-f="key" href="./?key=1" aria-pressed="false">★ Key pieces<span class="n">{nkey}</span></a>')
    yearnav = "".join(f'<a href="#y{y}">{y}</a>' for y in sorted(years, reverse=True))
    secs = []
    for y in sorted(years, reverse=True):
        secs.append(f'<section class="year" id="y{y}" aria-labelledby="h{y}"><div class="yl"><h2 id="h{y}">{y}</h2></div>'
                    f'<div class="grid">{"".join(tile(i) for i in years[y])}</div></section>')

    desc = (f"{len(items)} hand-picked articles, broadcasts and talks about the Internet Archive and the Wayback Machine, "
            f"{first}–{last}, shown over time.")
    page = head(f"{TITLE} — the Internet Archive in the news", desc, SITE) + f"""
<div class="bar"><div class="in">
  <form class="search" role="search" action="./" method="get"><label for="q" class="vh">Search the picks</label>
    <input id="q" name="q" type="search" placeholder="Search: Maddow, lawsuit, 2001, NPR…" autocomplete="off"></form>
  <div class="chips" role="group" aria-label="Show">{''.join(chips)}</div>
  <nav class="years" aria-label="Jump to year">{yearnav}</nav>
  <span class="count" id="count" aria-live="polite">{len(items)} picks</span>
</div></div>
<main id="main">
<p class="none" id="none" hidden>No picks match. <a href="./">Show all picks</a>.</p>
<p class="intro">A short, hand-picked gallery: the features, broadcasts and interviews that best explain what the Internet Archive
and its Wayback Machine, Open Library and TV News Archive are, why they matter, and how journalists use them — plus recordings of events at the Archive's
San Francisco headquarters. Videos play here; articles open at the publisher, with a Wayback Machine copy one click away.</p>
{''.join(secs)}
</main>
<dialog id="player" aria-label="Video player"><div class="frame"><iframe title="Video player" allow="autoplay; fullscreen; encrypted-media; picture-in-picture" allowfullscreen src="about:blank"></iframe></div>
<div class="cap"><div><h3></h3><p class="m"></p><p class="links"><a class="more" href="#">Details and source</a></p></div><button class="x" type="button" aria-label="Close">✕</button></div></dialog>
{FOOT}
<script src="static/site.js?v={VER}"></script>
</body></html>"""
    (PUB / "index.html").write_text(page)

    # item pages
    shutil.rmtree(PUB / "item", ignore_errors=True)
    for it in items:
        d = PUB / "item" / it["id"]
        d.mkdir(parents=True)
        src = embed_src(it)
        label, icon = KINDS[it["kind"]]
        if src:
            media = f'<div class="player"><iframe title="{e(it["title"])}" src="{e(src)}" allow="fullscreen; encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
        elif (PUB / "thumbs" / f"{it['id']}.webp").exists():
            media = f'<div class="hero"><img src="../../thumbs/{e(it["id"])}.webp" alt="" width="640" height="360"></div>'
        else:
            media = ""
        go = {"video": "Watch at", "audio": "Listen at", "article": "Read at", "event": "Watch at"}[it["kind"]]
        host = re.sub(r"^www\.", "", re.match(r"https?://([^/]+)", it["url"]).group(1))
        wb = it.get("wayback_url") or f"https://web.archive.org/web/{it['date'].replace('-', '')}/{it['url']}"
        links = f'<a class="go" href="{e(it["url"])}">{go} {e(host)}</a>'
        if "archive.org" not in host:
            links += f'<a class="go alt" href="{e(wb)}">Wayback Machine copy</a>'
        quote = f'<blockquote class="quote" style="font-size:1.05rem">“{e(it["quote"])}”</blockquote>' if it.get("quote") else ""
        extra = ""
        if it.get("speakers"):
            extra += f"<p><b>Speakers:</b> {e(it['speakers'])}</p>"
        if it.get("note"):
            extra += f"<p class='crumbs'>{e(it['note'])}</p>"
        body = head(f"{it['title']} — {it['outlet']} — {TITLE}", it["summary"], f"{SITE}item/{it['id']}/", 2) + f"""
<main id="main" class="page">
<p class="crumbs"><a href="../../#y{it['date'][:4]}">← {it['date'][:4]}</a> · {icon} {label}{(' · ' + e(it['duration'])) if it.get('duration') else ''}{' · ★ Key piece' if it.get('key') else ''}</p>
<h1>{e(it['title'])}</h1>
<p class="meta" style="font-size:.95rem"><b>{e(it['outlet'])}</b> · {fmt_date(it['date'])}{(' · ' + e(it['author'])) if it.get('author') else ''}</p>
{media}
{quote}
<p>{e(it['summary'])}</p>
{extra}
<p>{links}</p>
</main>
{FOOT}
</body></html>"""
        (d / "index.html").write_text(body)

    # about
    src_counts = ", ".join(f"{kc[k]} to {KINDS[k][0].lower()}" for k in KINDS if kc[k])
    about = head(f"About — {TITLE}", "How the picks were chosen.", f"{SITE}about/", 1) + f"""
<main id="main" class="page">
<h1>About this gallery</h1>
<p>{TITLE} is a hand-picked gallery of {len(items)} pieces ({src_counts}) about the Internet Archive and its Wayback Machine,
Open Library and TV News Archive, from {first} to {last}. It is meant as a starting point: the stories, broadcasts and interviews that best explain what the
Archive does and why people rely on it, shown year by year. It is not a complete record. For that, see
<a href="https://wayback-labs.sf.archive.org/inthenews/">In The News</a>, which lists more than 12,000 media mentions and was the
main source for these picks.</p>
<h2 class="serif">How items were chosen</h2>
<ul>
<li>General-audience pieces <em>about</em> the Internet Archive or the Wayback Machine, from major news organizations, chosen over
passing mentions or routine briefs.</li>
<li>Television and radio from Marketplace, CBS, NBC, the BBC, NPR and others, including Rachel Maddow's segments about the
Wayback Machine, played from the Internet Archive's TV News Archive.</li>
<li>Recordings of public events at the Internet Archive's headquarters in San Francisco.</li>
<li>Coverage of Open Library and of the TV News Archive (including Marion Stokes's tapes); search for
"Open Library" or "TV News Archive" to see those pieces.</li>
<li>Pieces marked <b>Key</b> are the ones to start with.</li>
</ul>
<p>Dates are publication or broadcast dates as given by the publisher. Summaries describe what each piece covers; quotations are
the speaker's own words. Thumbnails are the publisher's own preview images or video frames, shown small to identify each piece.
Articles link to the publisher, with a link to the Wayback Machine copy in case the original moves or goes away.</p>
<h2 class="serif">Web archives</h2>
<p>Web archives are welcome to capture this site. If your crawler has trouble capturing it, contact
<a href="mailto:info@archive.org">info@archive.org</a>.</p>
<h2 class="serif">Accessibility</h2>
<p>We aim for this site to meet WCAG 2.1 AA: every page works with a keyboard, follows the system's light or dark setting, and
respects reduced motion. Videos come from YouTube or the Internet Archive and use those players' own captions where they exist.
If something does not work for you, please <a href="{FEEDBACK}">tell us</a>.</p>
<h2 class="serif">Who made it</h2>
<p>This site was made by Claude, an AI model made by Anthropic, working in Claude Code at the direction of Mark Graham
(Internet Archive). Mark Graham decided what it should be and what it should cover; Claude did the research and wrote the code.</p>
<p>Built {datetime.date.today():%-d %B %Y}.</p>
</main>
{FOOT}
</body></html>"""
    (PUB / "about").mkdir(exist_ok=True)
    (PUB / "about" / "index.html").write_text(about)

    nf = head(f"Not found — {TITLE}", "Page not found.", SITE, 0).replace('href="static/', f'href="{BASE}static/').replace('src="static/', f'src="{BASE}static/').replace('href="./"', f'href="{BASE}"').replace('href="about/"', f'href="{BASE}about/"').replace('href="./?topic=', f'href="{BASE}?topic=')
    (PUB / "404.html").write_text(nf + f"""
<main id="main" class="page"><h1>Page not found</h1><p>There is nothing at this address. <a href="{BASE}">See all the picks</a>.</p></main>
{FOOT}
</body></html>""")

    urls = [SITE, SITE + "about/"] + [f"{SITE}item/{i['id']}/" for i in items]
    (PUB / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (PUB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    (PUB / "items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
    print(f"built {len(items)} items, {len(years)} years, {nkey} key")


if __name__ == "__main__":
    build()
