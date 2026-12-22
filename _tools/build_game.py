"""Build a live game page.  python3 _tools/build_game.py wordtangle|pemdash|meld|crazypath|pokerrows|nextinline|scales|assist
Reads _tools/<game>/template.html and puzzles.enc, writes <game>/index.html (the published page)."""
import os, sys, json, re
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, here); import codec, theme
game = sys.argv[1]
PREVIEW = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] else None  # build_game.py <game> <out.html>: playable preview with a puzzle picker, not connected to the counter
API = "https://script.google.com/macros/s/AKfycbzxlJIAAwQbGZ2rSdf8uBiRgskIYVQDvIWddeXoB1oAFMRCLFsgr0P7StOB6naYKIwz/exec"
ns = {"__name__": "x", "sys": sys, "__file__": os.path.join(here, "home", "build.py")}
src = open(os.path.join(here, "home", "build.py")).read().split("wordmark = ")[0].replace("OUT = sys.argv[1]", "OUT=None")
exec(src, ns)
title = ns["word_svg"]({"wordtangle": "WORDTANGLE", "pemdash": "PEMDASH", "meld": "RUMMY RUN", "crazypath": "CRAZY PATH", "pokerrows": "POKER ROWS", "nextinline": "NEXT IN LINE", "scales": "SCALES", "floginim": "FLOGINIM", "assist": "ASSIST"}[game], "title", "#f2c14e", "#7a4a1c", {"wordtangle": "WordTangle", "pemdash": "Pemdash", "meld": "Rummy Run", "crazypath": "Crazy Path", "pokerrows": "Poker Rows", "nextinline": "Next in Line", "scales": "Scales", "assist": "Assist", "floginim": "Floginim"}[game])
title = theme.recolor_svg(title)
def themed(h, link):
    """light/dark look, and the mode toggle next to the header link"""
    h = h.replace('<a class="home" href="/">IO Games</a>', '<span class="topr">' + link + theme.TOGGLE + '</span>', 1)
    h = h.replace("</style>", ".topr { display: flex; align-items: center; gap: 12px; }\n</style>", 1)
    return theme.apply(h)
data = codec.dec(game, open(os.path.join(here, game, "puzzles.enc")).read().strip())
html = open(os.path.join(here, game, "template.html")).read()
if PREVIEW:
    html = (html.replace("{{TITLE_SVG}}", title).replace("{{FAVICON}}", ns["favicon"]()).replace("{{DATA}}", codec.enc(game, data))
            .replace("{{LIVE}}", "false").replace("{{API}}", "").replace("{{ROBOTS}}", '<meta name="robots" content="noindex">')
            )
    html = themed(html, '<a class="home" href="https://iogames.us">IO Games</a>')
    assert "\u2014" not in html
    open(PREVIEW, "w").write(html); print("preview", game, len(data), "puzzles"); sys.exit(0)
html = (html.replace("{{TITLE_SVG}}", title).replace("{{FAVICON}}", ns["favicon"]()).replace("{{DATA}}", codec.enc(game, data))
        .replace("{{LIVE}}", "true").replace("{{API}}", API).replace("{{ROBOTS}}", "")
        .replace(" prototype by IO Games", " by IO Games")
        .replace("Your progress stays on this device.", "Your progress stays on this device. Finished puzzles are counted anonymously (puzzle number, result and score only)."))
# games that are live on the site, in home-page order (used for the "More daily puzzles" links)
LIVE_GAMES = [g for g in [
    {"id": "wordtangle", "name": "WordTangle", "key": "iogames-wt"},
    {"id": "pemdash", "name": "Pemdash", "key": "iogames-pz"},
    {"id": "meld", "name": "Rummy Run", "key": "iogames-md"},
    {"id": "crazypath", "name": "Crazy Path", "key": "iogames-cp"},
    {"id": "pokerrows", "name": "Poker Rows", "key": "iogames-pr"},
    {"id": "nextinline", "name": "Next in Line", "key": "iogames-nl"},
    {"id": "scales", "name": "Scales", "key": "iogames-sc"},
    {"id": "assist", "name": "Assist", "key": "iogames-as"},
    {"id": "floginim", "name": "Floginim", "key": "iogames-fg"},
] if os.path.exists(os.path.join(root, g["id"], "index.html")) or g["id"] == game]
# report finish time with each result, so players can be ranked by score, then time
html = html.replace("result: st, score:", "result: st, secs: Math.round(S.elapsed / 1000), score:")
# header link goes back to the puzzle list on the home page
html = themed(html, '<a class="home" href="/#daily">&lsaquo; All puzzles</a>')
after = open(os.path.join(here, "after.js")).read().replace("{{API}}", API).replace("{{GAME}}", game).replace("{{GAMES}}", json.dumps(LIVE_GAMES)).replace("{{KEY}}", {"wordtangle": "iogames-wt", "pemdash": "iogames-pz", "meld": "iogames-md", "crazypath": "iogames-cp", "pokerrows": "iogames-pr", "nextinline": "iogames-nl", "scales": "iogames-sc", "assist": "iogames-as", "floginim": "iogames-fg"}[game])
html = html.replace("</body>", "<script>\n" + after + "</script>\n</body>", 1)
# archive: ?p=<n> opens an earlier puzzle. Past puzzles are counted for that puzzle's leaderboard
# but never touch the player's streak or stats, and never move the daily queue (the counter only advances on today's puzzle).
NEW_LIVE = """  var ARCH = false;
  if (LIVE) {
    /* today's puzzle comes from the play counter; until it answers, show the last one this device saw.
       ?p=<n> opens an earlier puzzle from the archive instead. */
    $("prev").hidden = true; $("next").hidden = true;
    var arWant = parseInt((location.search.match(/[?&]p=(\\d+)/) || [])[1], 10) || 0;
    var arShown = 0;
    function arOpen(cur) {
      var id = arWant && arWant < cur && indexOf(arWant) >= 0 ? arWant : cur;
      ARCH = id !== cur;
      document.body.classList.toggle("past", ARCH);
      var n = $("pastNote");
      if (n) { n.hidden = !ARCH; n.innerHTML = "Past puzzle. Playing it won't change your streak. <a href=\\"./\\">Today's puzzle is #" + cur + " &rsaquo;</a>"; }
      if (id !== arShown) { arShown = id; load(Math.max(0, indexOf(id))); }
    }
    var arKnown = store(KEY + ":current") || 1;
    /* the puzzle this device saw last may be yesterday's (often already solved): keep the puzzle hidden
       until the counter says which one is today's, so yesterday's answer never flashes up */
    var arWait = !!API && !(arWant && arWant < arKnown);
    function arShow() { document.documentElement.classList.remove("iog-wait"); }
    if (arWait) { document.documentElement.classList.add("iog-wait"); setTimeout(arShow, 2500); }
    arOpen(arKnown);
    if (API) {
      fetch(API).then(function (r) { return r.json(); }).then(function (d) {
        var c = d && d[GAME] && d[GAME].current;
        if (c && indexOf(c) >= 0) { store(KEY + ":current", c); arOpen(c); }
        arShow();
      }).catch(arShow);
    }
  } else {"""
html, n = re.subn(r"  if \(LIVE\) \{\n.*?\n  \} else \{", lambda m: NEW_LIVE, html, count=1, flags=re.S)
assert n == 1, "live block not found"
html = html.replace('store(KEY + ":stats", ', 'ARCH || store(KEY + ":stats", ').replace('store(KEY + ":last", P.id)', 'ARCH || store(KEY + ":last", P.id)')
assert 'ARCH || store(KEY + ":stats", ' in html
html = html.replace('<details class="how" id="how">', '<p class="past-note" id="pastNote" hidden></p>\n  <details class="how" id="how">', 1)
html = html.replace("</style>", ".past-note { margin: 0; padding: 10px 14px; background: var(--given-bg); border: 2px solid var(--given-edge); font: .8125rem/1.45 var(--mono); }\n.iog-wait main > *:not(.top):not(.meta) { visibility: hidden; }\n.past-note a { color: var(--gold); font-weight: 700; white-space: nowrap; text-underline-offset: 3px; }\n</style>", 1)
# live pages: no "Reset puzzle", so a finished puzzle is counted once
html = html.replace("</style>", "#again { display: none !important; }\n</style>", 1)
assert "\u2014" not in html
os.makedirs(os.path.join(root, game), exist_ok=True)
open(os.path.join(root, game, "index.html"), "w").write(html)
print("built", game, len(data), "puzzles")
