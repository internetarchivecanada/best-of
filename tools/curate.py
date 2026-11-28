"""Assemble data/items.json: the hand-picked list.

Sources:
  raw/inthenews.json          In The News records (ITN ids below)
  research/broadcast.json     checked TV and radio pieces (index B[n])
  research/landmarks.json     checked landmark articles (index L[n])
  research/october_events.json  recordings of events at 300 Funston
Every summary here is written to say only what the piece covers.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "research"
ITN = {x["id"]: x for x in json.load(open(ROOT / "raw" / "inthenews.json"))}
B = json.load(open(R / "broadcast.json"))
L = json.load(open(R / "landmarks.json"))

items = []


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60].strip("-")


def add(date, kind, outlet, title, url, summary, *, author=None, key=False, embed=None, image=None,
        duration=None, quote=None, wayback_url=None, itn_shot=None, speakers=None, note=None, id=None):
    it = dict(id=id or f"{date[:4]}-{slug(outlet.split('(')[0])}-{slug(title)[:36]}".strip("-"), date=date, kind=kind,
              outlet=outlet, title=title, url=url, summary=summary, key=key)
    for k, v in dict(author=author, embed=embed, image=image, duration=duration, quote=quote, wayback_url=wayback_url,
                     itn_shot=itn_shot, speakers=speakers, note=note).items():
        if v:
            it[k] = v
    items.append(it)


def itn(i, kind, summary, *, outlet=None, title=None, key=False, **kw):
    x = ITN[i]
    add(x["date_parsed"], kind, outlet or x["source"], title or x["headline"].strip(), x["url"], summary,
        author=", ".join(x["author_names"] or []) or None, key=key, itn_shot=x.get("shot") or None, **kw)


def lm(n, summary, *, outlet=None, title=None, kind="article", key=False, **kw):
    x = L[n]
    a = x.get("author")
    if a and ("unsigned" in a or "not confirmed" in a or a == x["outlet"] or "series" in a):
        a = None
    add(x["date"], kind, outlet or re.sub(r"\s*\(.*?\)", "", x["outlet"]).strip(), title or x["title"], x["url"],
        summary, author=a, key=key, wayback_url=x.get("wayback_url") or None, **kw)


def bc(n, summary, *, outlet=None, title=None, key=False, **kw):
    x = B[n]
    yt = x.get("youtube_id")
    add(x["date"], x["kind"], outlet or x["outlet"], title or x["title"], x["url"], summary, key=key,
        duration=x.get("duration") if x.get("duration") and "min" not in str(x.get("duration")) else
        (x.get("duration").replace("about ", "") if x.get("duration") else None),
        embed={"youtube": yt} if yt else None,
        image=f"https://i.ytimg.com/vi/{yt}/hqdefault.jpg" if yt else None, **kw)


def ia(date, ident, title, summary, *, outlet="Internet Archive", key=False, duration=None, speakers=None,
       start=None, end=None, kind="event", quote=None, note=None, id=None):
    em = {"archive": ident}
    if start is not None:
        em["start"] = start
    if end is not None:
        em["end"] = end
    add(date, kind, outlet, title, f"https://archive.org/details/{ident}" + (f"?start={start}" if start else ""),
        summary, key=key, embed=em, image=f"https://archive.org/services/img/{ident}", duration=duration,
        speakers=speakers, quote=quote, note=note, id=id)


# ---------------------------------------------------------------- 1996–2013: landmarks
lm(0, "The New York Times reports on Brewster Kahle's new project to save a copy of the entire public web — the start of the Internet Archive.", key=True, outlet="The New York Times")
lm(1, "An early essay on what is lost when the web forgets, and on Kahle's plan to keep it.")
lm(3, "Profile of Brewster Kahle's San Francisco effort to capture the web as it was in 1996; read here in a syndicated reprint.", outlet="The Washington Post", title="In California, Creating a Web of the Past")
lm(4, "Wired visits the Internet Archive in its first year: a few racks of tape and disks holding a snapshot of the whole web.", key=True, outlet="Wired")
lm(6, "Brewster Kahle's own case, in Scientific American, for why the web needs a library — and how to build one.", key=True)
lm(7, "John Markoff on the privacy questions raised by a library that saves everything published on the web.", key=True, outlet="The New York Times")
lm(9, "The Chronicle on Kahle's digital snapshots of the web, two years into the archive.", outlet="San Francisco Chronicle")
lm(10, "MIT Technology Review on the young Internet Archive and the problem of keeping web history.")
lm(11, "The Wayback Machine opens to the public: 10 billion pages of web history, searchable by address.", outlet="Los Angeles Times")
lm(12, "Wired on the launch of the Wayback Machine, which let anyone browse old versions of web sites for the first time.", key=True)
lm(13, "The New York Times on the newly opened Wayback Machine, the library of web pages from 1996 on.", outlet="The New York Times", title="A Library of Web Pages That Warms the Cockles of the Wired")
lm(18, "Cabinet magazine asks who owns history, through Brewster Kahle and his archive.", outlet="Cabinet")
lm(19, "Slate profiles Brewster Kahle as the archive expands from web pages to everyone's files.")
lm(22, "The Economist profiles Brewster Kahle, 'the internet's librarian', and his goal of universal access to all knowledge.", key=True, outlet="The Economist")
lm(25, "IEEE Spectrum on how the Wayback Machine works and what it takes to keep 150 billion web pages.")
lm(26, "The Chronicle profiles Brewster Kahle and the Internet Archive in its new home, a former church in the Richmond District.", outlet="San Francisco Chronicle")
lm(27, "The Guardian on the Internet Archive's work to keep web history alive as it passes hundreds of billions of saved pages.", outlet="The Guardian", title="Brewster's trillions: Internet Archive strives to keep web history alive")

# ---------------------------------------------------------------- broadcasts
bc(22, "NPR's Talk of the Nation on digital preservation, months before the Wayback Machine opened to the public.", outlet="NPR Talk of the Nation")
bc(21, "Ira Flatow on how libraries are entering the digital age, with Brewster Kahle.", outlet="NPR Science Friday")
bc(37, "Brewster Kahle on KRON 4's Bay Area Web, explaining the Internet Archive to local television viewers.", outlet="KRON 4")
bc(2, "Brewster Kahle's TED talk: the plan to put all books, music, film and the web online, free to everyone.", key=True, outlet="TED", title="A free digital library")
bc(18, "Brewster Kahle and Rick Prelinger talk with Amy Goodman about preserving books, film and television.", outlet="Democracy Now!", title="Brewster Kahle and Rick Prelinger on preservation")
bc(23, "On the Media on the Internet Archive's plan to collect a physical copy of every book.", outlet="WNYC On the Media")
bc(36, "NPR on the lost first web page, and why so much early web history is gone.", outlet="NPR All Things Considered")
bc(32, "C-SPAN's American History TV tours the Internet Archive's headquarters.", outlet="C-SPAN")
bc(27, "CBS This Morning goes inside the Internet Archive and its Wayback Machine.", key=True, outlet="CBS This Morning", title="An inside look at the Internet Archive")
bc(20, "Science Friday on how — and why — the Internet Archive backs up the World Wide Web.", outlet="Science Friday")
bc(11, "Brewster Kahle on Democracy Now! after the archive announced a copy of its collections in Canada.", outlet="Democracy Now!")
bc(1, "PBS NewsHour's Jeffrey Brown visits the Internet Archive for a report on how fragile online history is.", key=True, outlet="PBS NewsHour")
bc(7, "NBC's Sunday TODAY on the Internet Archive's aim to be a digital library of everything.", key=True, outlet="NBC Sunday TODAY")
bc(14, "KQED Forum marks the Internet Archive's 25th anniversary with Brewster Kahle.", outlet="KQED Forum")
bc(15, "BBC World Service's Digital Planet celebrates the Internet Archive's 25 years.", outlet="BBC World Service")
bc(38, "The San Francisco Standard visits the former church where the internet is archived.", outlet="The San Francisco Standard")
bc(24, "On the Media on Hachette v. Internet Archive and the future of e-book lending by libraries.", outlet="WNYC On the Media")
bc(12, "Brewster Kahle on NPR's TED Radio Hour: how — and why — to build an archive of all human knowledge.", key=True, outlet="NPR TED Radio Hour")
bc(25, "ABC7 on the San Francisco digital library at the center of a legal fight with publishers.", outlet="ABC7 News Bay Area")
bc(31, "C-SPAN's The Communicators on the Internet Archive and digital libraries.", outlet="C-SPAN")
bc(0, "David Pogue for CBS Sunday Morning on the Wayback Machine and the people who keep the web's past.", key=True, outlet="CBS Sunday Morning")
bc(16, "CBC's As It Happens on the October 2024 attack on the Internet Archive.", outlet="CBC As It Happens")
bc(5, "Mary Louise Kelly asks Brewster Kahle what would be lost if the Internet Archive were gone.", key=True, outlet="NPR All Things Considered")
bc(13, "WBUR's On Point on lawsuits and attacks facing the Internet Archive and its Wayback Machine.", outlet="WBUR On Point")
bc(9, "CBS News on how the Wayback Machine preserves government web pages that change or come down.", outlet="CBS News")
bc(10, "Democracy Now! on the Wayback Machine saving federal web pages as government sites change.", outlet="Democracy Now!")
bc(29, "KQED's Close All Tabs asks what would happen if the Internet Archive went dark.", outlet="KQED Close All Tabs")
bc(6, "NPR on the Internet Archive's race to save federal web pages before they are taken down.", key=True, outlet="NPR All Things Considered")
bc(3, "BBC's Tech Now on whether the Internet Archive can save our digital history.", key=True, outlet="BBC News")
bc(4, "CNN's Hadas Gold inside the former church where the Wayback Machine passed one trillion saved web pages.", key=True, outlet="CNN", title="Inside the old church where one trillion webpages are being saved")
bc(30, "Marketplace Tech on news sites blocking the Wayback Machine.", outlet="Marketplace Tech")
bc(39, "TVO's Big [If True] explains the Wayback Machine in under two minutes.", outlet="TVO Today")

# Marketplace (In The News)
itn(10173, "audio", "Marketplace Tech's Molly Wood on why what is online is not permanent, and who keeps it.", outlet="Marketplace Tech")
itn(5042, "audio", "Marketplace Tech on the challenges of archiving a web that changes every minute.", outlet="Marketplace Tech", title="The challenges of archiving the internet")
itn(5203, "article", "Marketplace on what the Internet Archive lawsuit shows about the economics of e-books for libraries.", outlet="Marketplace")
itn(3813, "audio", "Marketplace Tech on expiring web links, link rot, and what archiving can save.", outlet="Marketplace Tech")

# Rachel Maddow (Mark's Google Doc)
ia("2016-11-29", "MSNBCRachelMaddow11292016WaybackMachine", "Rachel Maddow: “The Wayback Machine, it is a national treasure”",
   "Rachel Maddow on how her show uses the Wayback Machine to see what people tried to make disappear.",
   outlet="MSNBC The Rachel Maddow Show", kind="video", key=True, start=267,
   quote="The Wayback Machine, it is a national treasure, it's an international treasure, we have used it hundreds, probably thousands of times in the preparation of this show.",
   id="2016-maddow-national-treasure")
ia("2016-12-16", "MSNBCTheRachelMaddowShow12162016", "Rachel Maddow: “God bless you, Wayback Machine”",
   "Rachel Maddow on a deleted tweet by Michael Flynn that the Wayback Machine had already saved.",
   outlet="MSNBC The Rachel Maddow Show", kind="video",
   quote="Thanks to the Wayback Machine, God bless you Internet Archive, God bless you Wayback Machine… nothing ever really disappears anymore.",
   id="2016-maddow-god-bless")
ia("2022-05-10", "MSNBCW_20220510_010000_The_Rachel_Maddow_Show", "Rachel Maddow on anti-war headlines the Wayback Machine saved",
   "Rachel Maddow on articles posted briefly on Russian news sites and saved by the Wayback Machine before they were taken down.",
   outlet="MSNBC The Rachel Maddow Show", kind="video", start=184, end=548,
   quote="…they were up for long enough that the great and good people at the Internet Archive, the Wayback Machine, they captured and saved all of it.",
   note="Broadcast 9 May 2022, 6 pm Pacific; the TV News Archive files it under its UTC date.", id="2022-maddow-russian-sites")

# ---------------------------------------------------------------- 2014–2026 articles
itn(12698, "article", "Mother Jones meets the people behind the Wayback Machine, with a short film of the archive at work.", outlet="Mother Jones")
lm(28, "Motherboard profiles Brewster Kahle, the librarian of 404 billion web pages.", outlet="Vice")
itn(12674, "article", "The New York Times on the archive's reach beyond the web — television news, music, books, software — and Brewster Kahle's ambition.", key=True)
lm(30, "Jill Lepore's New Yorker essay on whether the web can be archived, and the Wayback Machine's role in keeping it.", key=True)
lm(31, "The Atlantic on the people trying to save the web's past, and why links break.", key=True)
lm(32, "Kalev Leetaru goes behind the scenes as the Internet Archive turns 20.")
itn(12431, "article", "Fortune on the Internet Archive's plan to keep a copy of its collections in Canada.")
itn(11658, "article", "Philip Bump on how the Joy Reid blog dispute showed the Wayback Machine's place in modern politics.", outlet="The Washington Post")
lm(35, "Virginia Heffernan on decay, memory and the Wayback Machine, for Wired's 25th anniversary.")
lm(36, "The Hustle goes inside the Wayback Machine, the internet's time capsule.")
itn(10955, "article", "BBC News on how Wayback Machine copies were used to fix nine million broken links on Wikipedia.")
itn(10218, "article", "BBC Future on why so little of the early web survives, and the Internet Archive's role in keeping what does.")
itn(9611, "article", "The Financial Times on the Wayback Machine as a tool against misinformation.")
itn(8958, "article", "NPR on the National Emergency Library, opened while schools and libraries were closed in the pandemic.")
itn(8571, "article", "NPR on four major publishers suing the Internet Archive over its digital book lending.")
lm(37, "Brewster Kahle, writing in Time at the archive's 25th anniversary, on building a library of Alexandria for the internet age.")
lm(38, "Nieman Lab on Brewster Kahle and the archive's 25 years of work to democratize knowledge.", outlet="Nieman Lab")
itn(5229, "article", "NPR on the March 2023 ruling for the publishers in Hachette v. Internet Archive.")
itn(5201, "article", "Kate Knibbs on the split among writers and librarians over the Internet Archive's book lending.")
itn(4837, "article", "Rolling Stone on record labels suing over the Great 78 Project's digitized 78 rpm records.")
itn(3592, "audio", "Nilay Patel interviews Wayback Machine director Mark Graham on link rot and keeping the web's record.", key=True, outlet="Decoder (The Verge)", duration="40:01")
itn(3550, "article", "MIT Technology Review on why the appeals-court ruling against the Internet Archive matters for every library.")
itn(3530, "article", "BBC Future on the archivists battling to save the web, and the scale of what is being lost.", key=True, outlet="BBC Future")
itn(3460, "article", "Wired's long look inside the Internet Archive as lawsuits threaten parts of its work.", key=True, outlet="Wired")
itn(3341, "article", "NBC News on the October 2024 cyberattacks that took the Internet Archive offline.")
itn(3327, "article", "The Washington Post on the Internet Archive under attack, and its staff bringing it back.", key=True)
itn(3019, "article", "Ars Technica on how Wayback Machine captures were used to track removals of CDC data.", outlet="Ars Technica")
itn(2908, "article", "CNN on the Wayback Machine preserving government websites that were taken down in 2025.", key=True)
itn(2869, "article", "Vox on Mark Graham and the work to capture the web before it disappears.", key=True, outlet="Vox")
itn(2370, "video", "BBC Reel goes inside the Internet Archive to see how it saves the web.", outlet="BBC Reel")
itn(2111, "article", "Mashable on the Internet Archive becoming a Federal Depository Library.")
itn(1654, "article", "Ars Technica on the end of the archive's legal fights, its trillionth web page, and what Brewster Kahle says was lost.", key=True, outlet="Ars Technica")
itn(935, "article", "The Verge on news organizations blocking the Wayback Machine from saving their pages.")
lm(42, "Kate Knibbs on the pressures on the Wayback Machine as publishers block it.", key=True)
itn(770, "article", "Le Monde marks the Internet Archive's 30th anniversary and the threats it faces.", title="Internet Archive a 30 ans : pourquoi ce pilier du Web est aujourd'hui menacé")
lm(43, "Fast Company on the Internet Archive at 30, and whether the web's memory bank can withstand the AI era.", key=True)

# ---------------------------------------------------------------- events at 300 Funston
ia("2010-10-21", "booksinbrowserspresentation", "Books in Browsers 2010: Brewster Kahle's keynote",
   "Brewster Kahle opens the first Books in Browsers, the Internet Archive's meeting on the future of books on the web, held at its headquarters.",
   key=True, duration="43:47", speakers="Brewster Kahle")
ia("2011-10-27", "BooksInBrowsers2011Videos", "Books in Browsers 2011",
   "Talks from the second Books in Browsers (27–28 October 2011), on new forms of reading and publishing on the web, recorded at the Internet Archive.")
ia("2012-10-24", "BooksInBrowsers2012Videos", "Books in Browsers 2012",
   "Talks from Books in Browsers 2012 (24–26 October), on digital publishing and reading, recorded at the Internet Archive.")
ia("2025-10-07", "the-vast-blue-we-del-sol-quartet-at-the-internet-archive", "The Vast Blue We: Del Sol Quartet at the Internet Archive",
   "Del Sol Quartet performs at the Internet Archive's headquarters.", duration="1:51:54")
ia("2025-10-22", "the-web-weve-built-2025", "The Web We've Built: celebrating one trillion web pages",
   "The Internet Archive's celebration of the Wayback Machine passing one trillion archived web pages, held at its headquarters.",
   key=True, duration="1:20:29")
ia("2025-10-22", "the-web-weve-built-documentary", "The Web We've Built: documentary",
   "A short film made for the one trillion pages celebration.", duration="2:31")
ia("2026-10-21", "democracys-library-tools-for-participation", "Democracy's Library: Tools for Participation",
   "The Internet Archive's 2026 annual celebration at its headquarters, with Brewster Kahle's keynote and the Hero Award to Poynter and Investigative Reporters and Editors.",
   key=True, duration="1:30:49",
   speakers="Brewster Kahle, Jason Scott, Nancy Pelosi, Kristen Hare, Jonathan Kealing")
add("2025-10-09", "event", "The Commonwealth Club", "Building and Preserving the Web: Tim Berners-Lee and Brewster Kahle",
    "https://archive.org/details/youtube-mM5WFHtdgQE",
    "Sir Tim Berners-Lee and Brewster Kahle in conversation at the Commonwealth Club in San Francisco, ahead of the trillion pages celebration.",
    embed={"youtube": "mM5WFHtdgQE"}, image="https://i.ytimg.com/vi/mM5WFHtdgQE/hqdefault.jpg", duration="46:18",
    speakers="Tim Berners-Lee, Brewster Kahle")



# ---------------------------------------------------------------- Open Library and TV News Archive (added 2026-11-28)
RS = {f: json.load(open(R / f"{f}.json")) for f in ("open_library", "tv_news")}


def rs(f, n, summary, *, outlet=None, title=None, key=False, author=None):
    x = RS[f][n]
    yid = x.get("youtube_id")
    a = author if author is not None else x.get("author")
    if a and (a == x["outlet"] or a.startswith(("The Associated", "C-SPAN", "CNN", "TechCrunch", "Zeitgeist")) or "(speaker)" in a):
        a = None
    add(x["date"], x["kind"], outlet or re.sub(r"\s*\(.*?\)", "", x["outlet"]).strip(), title or x["title"], x["url"], summary,
        author=a, key=key, wayback_url=x.get("wayback_url") or None,
        embed={"youtube": yid} if yid else None, image=f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg" if yid else None)


# Open Library
rs("open_library", 1, "BBC News on the launch of Open Library and its plan for a web page for every book ever published, quoting Aaron Swartz.", key=True, outlet="BBC News")
rs("open_library", 2, "Scott McLemee interviews Aaron Swartz about building Open Library, a catalog with a page for every book.")
rs("open_library", 3, "Aaron Swartz explains Open Library and its aim of a web page for every book, in a talk at Harvard's Berkman Center.", key=True, outlet="Berkman Center, Harvard", title="Aaron Swartz on the Open Library")
rs("open_library", 15, "Education Week on the Internet Archive making about a million books available in accessible formats to print-disabled readers.")
rs("open_library", 11, "Brewster Kahle shows how a Scribe book-scanning station works.", outlet="David Weinberger", title="How to digitize a million books")
rs("open_library", 9, "The Associated Press at the Richmond, California, warehouse where the Internet Archive keeps a physical copy of the books it scans.", outlet="CBC News / Associated Press", title="Every book wanted by internet pioneer")
rs("open_library", 0, "David Streitfeld on the Internet Archive's physical book archive in shipping containers, and its goal of keeping one copy of every book.", key=True)
rs("open_library", 10, "The Guardian on Britain's Society of Authors objecting to Open Library lending scanned books.")
rs("open_library", 4, "Wired on Wikipedia book citations that now link straight to the cited page in a book the Internet Archive lends.")
itn(8977, "article", "CNET on the National Emergency Library and how to borrow from it.", outlet="CNET")
rs("open_library", 6, "The Guardian on writers' groups accusing the National Emergency Library of piracy.")
rs("open_library", 7, "NPR on the authors' and publishers' case against the National Emergency Library, and the Archive's reply.")
itn(8909, "article", "Vox explains controlled digital lending and why authors objected when the National Emergency Library lifted waitlists.", outlet="Vox")
itn(8602, "article", "The New York Times on four major publishers suing the Internet Archive over its e-book lending.", key=True, outlet="The New York Times")
rs("open_library", 14, "Brewster Kahle, Chris Freeland and Kyle Courtney explain controlled digital lending on Michael Geist's LawBytes podcast.", outlet="LawBytes", author="")
rs("open_library", 12, "Open Culture on how the Internet Archive scans books page by page, around a widely shared video of a scanner operator.")
itn(5935, "article", "The Conversation explains why the world's biggest online library is in court over digital lending.", outlet="The Conversation")
itn(5238, "article", "The Verge on the March 2023 ruling against the Internet Archive's scanning and lending of e-books.", outlet="The Verge")
rs("open_library", 8, "Ars Technica on about 500,000 books removed from Open Library lending after the publishers' court win.")
itn(3596, "article", "The New York Times on the Internet Archive losing its appeal in the lending case.", outlet="The New York Times")
rs("open_library", 17, "TechCrunch explains Open Library's one-copy, one-loan lending and the lost appeal.", outlet="TechCrunch")
itn(3558, "article", "KQED on Open Library's uncertain future after the appeals court sided with the publishers.", key=True, outlet="KQED")

# TV News Archive
rs("tv_news", 18, "DNAinfo on the launch of Understanding 9/11, a week of television coverage from 20 channels, at NYU.", outlet="DNAinfo New York")
itn(12720, "article", "The New York Times on the launch of the TV News Archive: US television news since 2009, searchable by what was said.", key=True,
    outlet="The New York Times", title="All the TV News Since 2009, on One Web Site")
itn(12716, "article", "The Wall Street Journal on the Internet Archive offering free, searchable clips of TV news.", outlet="The Wall Street Journal")
rs("tv_news", 3, "Columbia Journalism Review on the launch of TV news search, built on closed captions from 20 US channels.")
rs("tv_news", 4, "Smithsonian on the Internet Archive's new searchable collection of TV news recorded since 2009.", outlet="Smithsonian")
rs("tv_news", 0, "The story that brought Marion Stokes to a wide audience: she taped TV news around the clock for decades, and her tapes went to the Internet Archive.", key=True)
rs("tv_news", 1, "CNN on Marion Stokes's collection of news tapes and the Internet Archive's plan to digitize it.", title="TV producer Marion Stokes' 840,000 hours of news tapes to be archived")
rs("tv_news", 2, "A CNN segment on Marion Stokes's tapes and their move to the Internet Archive.", outlet="CNN", title="News junkie puts 35 years of TV news on VHS and Beta")
rs("tv_news", 5, "WNYC's TLDR podcast on Marion Stokes and the second life of her tapes at the Internet Archive.", outlet="WNYC TLDR", title="The Second Life of Marion Stokes", author="PJ Vogt, Alex Goldman")
rs("tv_news", 17, "On the Media on the first of Marion Stokes's tapes going online at the Internet Archive.", outlet="WNYC On the Media")
rs("tv_news", 13, "Kalev Leetaru charts how often each 2016 presidential candidate was mentioned on TV news, using the TV News Archive's captions.")
rs("tv_news", 10, "PBS NewsHour on the launch of the Political TV Ad Archive, tracking where and how often 2016 campaign ads aired.")
rs("tv_news", 11, "Nieman Lab on how newsrooms used the Political TV Ad Archive while covering the 2016 primaries.", outlet="Nieman Lab")
rs("tv_news", 19, "Roger Macdonald, director of the TV News Archive, shows how to search television coverage of a topic.", outlet="San Francisco Public Press")
itn(12418, "article", "Business Insider on the Trump Archive, a collection of Donald Trump's televised statements.", outlet="Business Insider")
itn(12393, "article", "The New Yorker on spending time in the Internet Archive's Trump Archive of television footage.", outlet="The New Yorker", title="Immersion Therapy in the Trump Archive")
rs("tv_news", 12, "The Pudding compares the on-screen headlines of CNN, MSNBC and Fox News, using the TV News Archive's chyron data.")
rs("tv_news", 9, "Atlas Obscura on Marion Stokes's decades of taping and the Internet Archive's work digitizing her tapes.")
itn(10043, "article", "BBC News on Marion Stokes, the woman who taped 30 years of TV news.", outlet="BBC News")
rs("tv_news", 8, "The official trailer for Recorder: The Marion Stokes Project, Matt Wolf's 2019 documentary.", key=True, outlet="Zeitgeist Films", title="Recorder: The Marion Stokes Project (trailer)")
rs("tv_news", 6, "The Guardian on Marion Stokes and Matt Wolf's documentary Recorder.")
rs("tv_news", 7, "The New York Times reviews Recorder, the documentary about Marion Stokes.")
rs("tv_news", 15, "Here & Now talks with director Matt Wolf about Marion Stokes and her tapes.", outlet="Here & Now (WBUR/NPR)")

# ---------------------------------------------------------------- YouTube (research/youtube.json, added 2026-11-28)
Y = json.load(open(R / "youtube.json"))


def yt(n, summary, *, date=None, outlet=None, title=None, key=False, kind="video", note=None):
    x = Y[n]
    add(date or x["date"], kind, outlet or x["channel"], title or x["title"],
        f"https://www.youtube.com/watch?v={x['youtube_id']}", summary, key=key,
        duration=x.get("duration"), embed={"youtube": x["youtube_id"]},
        image=f"https://i.ytimg.com/vi/{x['youtube_id']}/hqdefault.jpg", note=note)


yt(24, "Brewster Kahle, months after founding the Internet Archive, describes it and Alexa to the Computer History Museum's Marc Weber.",
   date="1996-10-29", outlet="Computer History Museum", title="Brewster Kahle and Tim Pozar interviewed in 1996", key=True,
   note="Recorded 29 October 1996; posted to YouTube in March 2020.")
yt(15, "Associated Press footage of donated books arriving at the Internet Archive's physical archive in Richmond, California.",
   date="2011-07-21", outlet="AP Archive", title="The plan to scan every book ever published",
   note="Filmed 21 July 2011; posted to YouTube in July 2015.")
yt(3, "Brewster Kahle's Long Now seminar, hosted by Stewart Brand, on universal access to all knowledge: books, the web, music and film.",
   date="2011-11-30", outlet="The Long Now Foundation", title="Universal Access to All Knowledge", key=True,
   note="Given 30 November 2011; posted to YouTube in May 2020.")
yt(1, "VPRO Backlight's documentary on digital memory loss, with a segment at the Internet Archive with Brewster Kahle and Jason Scott.",
   outlet="VPRO Backlight", title="Digital Amnesia", key=True)
yt(16, "Jason Scott on rescuing GeoCities and early text files, and making old software playable in the browser at the Internet Archive.",
   date="2015-02-24", outlet="The Long Now Foundation", title="The Web in an Eye Blink",
   note="Given 24 February 2015; posted to YouTube in February 2020.")
yt(5, "CNET goes inside the Internet Archive's San Francisco building as it turns 20.", outlet="CNET",
   title="The world's digital history is stored in this old church")
yt(23, "A retro-tech YouTuber's tour of the Wayback Machine and how to browse websites back to 1996.", outlet="Michael MJD",
   title="The Wayback Machine: view old websites in your browser")
yt(14, "An independent filmmaker visits the Internet Archive's headquarters and explains why it matters.", outlet="Joey Yee",
   title="The Internet Archive is way more important than you think")
yt(19, "Brewster Kahle in conversation with New York Public Library president Tony Marx about the Internet Archive at 25.",
   outlet="The New York Public Library", title="Brewster Kahle and Tony Marx: The Internet Archive at 25")
yt(18, "Brewster Kahle at the Commonwealth Club on public libraries, democracy and digital lending.",
   outlet="The Commonwealth Club", title="Brewster Kahle: Public Libraries and American Democracy")
yt(2, "A video essay on Hachette v. Internet Archive and what losing it could mean for preservation; seen nearly a million times.",
   outlet="All Things Lost", title="What is happening to the Internet Archive?")
yt(9, "Music critic Anthony Fantano on the record labels' lawsuit over the Great 78 Project.", outlet="fantano",
   title="The Internet Archive situation")
yt(0, "Fireship's fast explainer on the October 2024 attacks that took the Wayback Machine offline; seen almost two million times.",
   outlet="Fireship", title="Hackers are destroying the Internet's history book right now", key=True)
yt(6, "SomeOrdinaryGamers on the October 2024 hack and outage of the Internet Archive.", outlet="SomeOrdinaryGamers",
   title="Hackers took down the Internet Archive")


# ---------------------------------------------------------------- podcasts (research/podcasts.json, added 2026-11-28)
P = json.load(open(R / "podcasts.json"))


def pod(n, summary, *, outlet, title=None, key=False):
    x = P[n]
    yid = x.get("youtube_id")
    dur = x.get("duration")
    if dur and dur.startswith("about "):
        dur = None
    add(x["date"], "audio", outlet, title or x["title"], x["url"], summary, key=key, duration=dur,
        speakers=x.get("guests") if x.get("guests") and x["guests"] not in ("None", "none (host-narrated)") else None,
        embed={"youtube": yid} if yid else None,
        image=f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg" if yid else None)


pod(12, "Leo Laporte's long-form interview with Brewster Kahle on his career and the Internet Archive.",
    outlet="TWiT Triangulation", title="Triangulation 98: Brewster Kahle")
pod(2, "Kara Swisher interviews Brewster Kahle about the Internet Archive, the Wayback Machine and the copy in Canada.",
    outlet="Recode Decode", title="Brewster Kahle, the Internet Archive", key=True)
pod(10, "Douglas Rushkoff talks with Brewster Kahle about building a library of everything.",
    outlet="Team Human", title="The Library of Everything")
pod(18, "A short explainer on how the Wayback Machine works.", outlet="BrainStuff",
    title="How does the Wayback Machine work?")
pod(11, "Brewster Kahle and Sam Williams on closing the web's memory hole.", outlet="a16z Podcast",
    title="Preserving digital history: how to close the web's memory hole")
pod(8, "Jason Calacanis interviews Brewster Kahle about archiving the entire internet.", outlet="This Week in Startups",
    title="Brewster Kahle on archiving the entire internet")
pod(14, "Maria Bustillos on the publishers' lawsuit against the Internet Archive's digital lending.",
    outlet="Tech Won't Save Us", title="Major publishers want to shut down digital lending")
pod(4, "Wired's Kate Knibbs on the lawsuits that endanger the Internet Archive.", outlet="Slate What Next: TBD",
    title="The Internet Archive endangered")
pod(13, "A full episode of TechStuff on the history and work of the Internet Archive.", outlet="TechStuff",
    title="The Internet Archive")
pod(1, "Chris Hayes talks with Brewster Kahle and Harvard's Kyle Courtney about digital lending and the future of libraries.",
    outlet="Why Is This Happening? (MSNBC)", title="The end of libraries as we know them?", key=True)
pod(3, "Today, Explained on the government web pages going offline in 2025, with Mark Graham of the Wayback Machine.",
    outlet="Today, Explained (Vox)", title="Breaking the internet")
pod(5, "BBC World Service's The Forum on libraries in the digital age, with Brewster Kahle.",
    outlet="BBC World Service The Forum", title="Libraries in the digital age")
pod(7, "Brian Lehrer talks with Mark Graham about preserving the internet.", outlet="WNYC The Brian Lehrer Show",
    title="Preserving the internet")
pod(17, "KQED's Close All Tabs on the Internet Archive becoming a federal depository library.",
    outlet="KQED Close All Tabs", title="A big win for the Internet Archive")
pod(6, "The EFF's How to Fix the Internet with Brewster Kahle on building and preserving the library of everything.",
    outlet="EFF How to Fix the Internet", title="Building and preserving the library of everything")

# originals that no longer load (checked 2026-11-28): link the Wayback Machine copy instead
DEAD = {"1996-slate-the-art-of-losing-why-forgetting-eve", "1996-wired-internet-in-a-box"}
for it in items:
    if it["id"] in DEAD:
        it["original_url"], it["url"] = it["url"], it["wayback_url"]
        it["note"] = "The original address no longer works; this link opens the copy saved in the Wayback Machine."

# topic tags (searchable): which part of the Archive a piece is about
TOPICS = [("Wayback Machine", r"wayback|web ?pages?|websites?|link ?rot|links|the web\b|web's|early web|web history|world wide web|deleted|disappear|trillion|crawl|404|first web|government (web)?sites|federal web|purge|save the web|archiving the (entire )?(web|internet)|archive the (entire )?(web|internet)|preserving the internet|backstop|web archiv|copy of the (entire )?(web|internet)|internet in a box|cobweb|lost web"),
          ("Open Library", r"open library|openlibrary|book|lending|emergency library|hachette|scann|e-?book|print-disabled|swartz"),
          ("TV News Archive", r"tv news|television|maddow|stokes|political tv ad|trump archive|chyron|recorder|9/11|captions")]
for it in items:
    text = " ".join(str(it.get(k) or "") for k in ("title", "summary", "outlet"))
    tags = [t for t, pat in TOPICS if re.search(pat, text, re.I)]
    if tags:
        it["topics"] = tags

# previews that are only cookie walls or error pages: show the outlet card instead
NO_THUMB = {"2009-the-economist-the-internet-s-librarian", "2011-wnyc-on-the-media-an-internet-archivist-recommits-to-b",
            "2013-the-guardian-brewster-s-trillions-internet-archiv", "2025-today-explained-breaking-the-internet",
            "2020-the-guardian-internet-archive-accused-of-using-co"}
for it in items:
    if it["id"] in NO_THUMB:
        it["no_thumb"] = True

ids = [i["id"] for i in items]
dups = {x for x in ids if ids.count(x) > 1}
assert not dups, dups
items.sort(key=lambda x: x["date"])
json.dump(items, open(ROOT / "data" / "items.json", "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(items), Counter(i["kind"] for i in items), "key", sum(i["key"] for i in items))
