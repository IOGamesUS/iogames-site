"""Search-engine basics for iogames.us: page titles, descriptions, canonical links, structured data,
readable headings, a short "about" line on each game, robots.txt and sitemap.xml.

build_game.py and home/build.py call this; make_files() writes robots.txt and sitemap.xml for the pages that are live
(published in git). Run it by itself with:  python3 _tools/seo.py"""
import json, os, re, subprocess, datetime

SITE = "https://iogames.us"
# per game: name, the kind of puzzle people search for, a genre, and a description (140 to 160 characters)
GAMES = {
    "wordtangle": ("WordTangle", "daily word puzzle", "Word game",
                   "WordTangle is a free daily word puzzle: four clues, one rectangle of words that share their corners. New puzzle every day, no sign-up."),
    "pemdash": ("Pemdash", "daily math puzzle", "Math game",
                "Pemdash is a free daily math puzzle: put the signs in the gaps so the equation comes out right, order of operations included. New every day."),
    "meld": ("Rummy Run", "daily rummy card puzzle", "Card game",
             "Rummy Run is a free daily rummy card puzzle: split one hand into sets and runs using every card. A new hand every day, no sign-up needed."),
    "crazypath": ("Crazy Path", "daily card path puzzle", "Card game",
                  "Crazy Path is a free daily card puzzle: find the one path through every card, matching suit or rank on each step. New puzzle every day."),
    "pokerrows": ("Poker Rows", "daily poker logic puzzle", "Logic game",
                  "Poker Rows is a free daily poker logic puzzle: place the cards so every row and column makes its poker hand. New puzzle every day, no sign-up."),
    "nextinline": ("Next in Line", "daily pattern puzzle", "Logic game",
                   "Next in Line is a free daily pattern puzzle: spot how the shapes change from frame to frame, then draw what comes next. New puzzle every day."),
    "scales": ("Scales", "daily balance logic puzzle", "Logic game",
               "Scales is a free daily logic puzzle: read the balanced scales, then work out how many shapes it takes to balance the gold one. New every day."),
    "assist": ("Assist", "daily hockey puzzle", "Puzzle game",
               "Assist is a free daily hockey puzzle: slide the puck across the ice, pass to every teammate, then score. Watch for thin ice. New every day."),
    "floginim": ("Floginim", "daily mini golf puzzle", "Puzzle game",
                 "Floginim is mini golf played backwards: place bumpers, boosters and ramps so one fixed putt drops in the cup. A free new course every day."),
}
HOME_TITLE = "IO Games: free daily puzzles and Rummycraft"
HOME_DESC = "Free daily puzzles from IO Games: word, math, card, logic and mini golf puzzles, the same for everyone, new every day. Plus Rummycraft, a rummy roguelite."

SR_CSS = ".sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }\n"
PUBLISHER = {"@type": "Organization", "name": "IO Games", "url": SITE + "/", "sameAs": ["https://www.instagram.com/iogames.us/"]}


def game_title(game):
    name, kind, _, _ = GAMES[game]
    return f"{name}: free {kind} | IO Games"


def _jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def apply_game(html, game):
    """Title, description, canonical, structured data, a readable heading and an about line for one game page."""
    name, kind, genre, desc = GAMES[game]
    url = f"{SITE}/{game}/"
    html, n = re.subn(r"<title>[^<]*</title>", f"<title>{game_title(game)}</title>", html, count=1); assert n == 1
    html, n = re.subn(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', html, count=1); assert n == 1
    ld = _jsonld({"@context": "https://schema.org", "@type": "VideoGame", "name": name, "url": url, "description": desc,
                  "genre": [genre, "Puzzle"], "gamePlatform": "Web browser", "applicationCategory": "Game", "operatingSystem": "Any",
                  "inLanguage": "en", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                  "image": f"{SITE}/og/{game}.png", "publisher": PUBLISHER})
    html = html.replace("</head>", f'<link rel="canonical" href="{url}">\n<link rel="icon" href="/favicon.ico" sizes="any">\n{ld}\n</head>', 1)
    # the pixel-art heading gets plain text too, for search engines and screen readers
    html, n = re.subn(r"(<h1[^>]*>)", r'\1<span class="sr-only">' + f"{name}: {kind}" + "</span>", html, count=1); assert n == 1
    about = (f'<p class="seo-about">{name} is a free {kind} from IO Games. Everyone gets the same puzzle each day, it takes a few minutes, '
             f'and you can play every past puzzle too. <a href="/#daily">More daily puzzles</a></p>')
    html = html.replace("<footer>", about + "\n  <footer>", 1)
    html = html.replace("</style>", SR_CSS + ".seo-about { margin: 0; font: .8125rem/1.5 var(--body); color: var(--muted); text-align: center; }\n"
                        ".seo-about a { color: var(--gold); }\n</style>", 1)
    return html


def apply_home(html, live):
    html, n = re.subn(r"<title>[^<]*</title>", f"<title>{HOME_TITLE}</title>", html, count=1); assert n == 1
    html, n = re.subn(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{HOME_DESC}">', html, count=1); assert n == 1
    html = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{HOME_TITLE}">', html, count=1)
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{g}/", "name": GAMES[g][0]} for i, g in enumerate(live)]
    ld = _jsonld({"@context": "https://schema.org", "@graph": [
        dict(PUBLISHER, **{"@id": SITE + "/#org", "logo": SITE + "/og/home.png"}),
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "IO Games", "publisher": {"@id": SITE + "/#org"}},
        {"@type": "ItemList", "name": "Daily puzzles", "itemListElement": items}]})
    html = html.replace("</head>", f'<link rel="canonical" href="{SITE}/">\n<link rel="icon" href="/favicon.ico" sizes="any">\n{ld}\n</head>', 1)
    html, n = re.subn(r"(<h1[^>]*>)", r'\1<span class="sr-only">IO Games: free daily puzzles</span>', html, count=1); assert n == 1
    html = html.replace("</style>", SR_CSS + "</style>", 1)
    return html


def published_games(root):
    """Games whose page is committed (live), in this file's order."""
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split()
    return [g for g in GAMES if f"{g}/index.html" in files]


def make_files(root, games=None):
    games = published_games(root) if games is None else games
    today = datetime.date.today().isoformat()
    urls = [(SITE + "/", "1.0")] + [(f"{SITE}/{g}/", "0.8") for g in games]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>{p}</priority></url>" for u, p in urls]
    xml.append("</urlset>")
    open(os.path.join(root, "sitemap.xml"), "w").write("\n".join(xml) + "\n")
    open(os.path.join(root, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    return games


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print("sitemap:", ["home"] + make_files(root))
