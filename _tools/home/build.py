#!/usr/bin/env python3
"""Builds iogames.us index.html with inline pixel-art SVGs (no external requests)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme, tileart

OUT = sys.argv[1]

G = {
'A':[".###.","#...#","#...#","#####","#...#","#...#","#...#"],
'B':["####.","#...#","#...#","####.","#...#","#...#","####."],
'C':[".####","#....","#....","#....","#....","#....",".####"],
'E':["#####","#....","#....","####.","#....","#....","#####"],
'F':["#####","#....","#....","####.","#....","#....","#...."],
'G':[".####","#....","#....","#.###","#...#","#...#",".###."],
'H':["#...#","#...#","#...#","#####","#...#","#...#","#...#"],
'I':["#####","..#..","..#..","..#..","..#..","..#..","#####"],
'K':["#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"],
'M':["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"],
'N':["#...#","##..#","#.#.#","#..##","#...#","#...#","#...#"],
'O':[".###.","#...#","#...#","#...#","#...#","#...#",".###."],
'P':["####.","#...#","#...#","####.","#....","#....","#...."],
'R':["####.","#...#","#...#","####.","#.#..","#..#.","#...#"],
'S':[".####","#....","#....",".###.","....#","....#","####."],
'T':["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
'U':["#...#","#...#","#...#","#...#","#...#","#...#",".###."],
'X':["#...#","#...#",".#.#.","..#..",".#.#.","#...#","#...#"],
'Y':["#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."],
'D':["####.","#...#","#...#","#...#","#...#","#...#","####."],
'L':["#....","#....","#....","#....","#....","#....","#####"],
'Z':["#####","....#","...#.","..#..",".#...","#....","#####"],
'W':["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
' ':[".....",".....",".....",".....",".....",".....","....."],
}

def runs(rows, ox=0, oy=0):
    """Yield (x,y,w) horizontal runs of '#'."""
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x] == '#':
                s = x
                while x < len(row) and row[x] == '#':
                    x += 1
                yield (ox + s, oy + y, x - s)
            else:
                x += 1

def rects(rows, ox, oy, fill):
    return "".join(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{fill}"/>' for x, y, w in runs(rows, ox, oy))

def word_svg(text, cls, fg, shadow, label):
    adv = 6
    width = len(text) * adv - 1 + 1
    parts = []
    for i, ch in enumerate(text):
        parts.append(rects(G[ch], i * adv + 1, 1, shadow))
    for i, ch in enumerate(text):
        parts.append(rects(G[ch], i * adv, 0, fg))
    return (f'<svg class="{cls}" viewBox="0 0 {width} 8" role="img" aria-label="{label}" '
            f'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>')

SUITS = {
 'heart':  ([".##.##.","#######","#######",".#####.","..###..","...#...","......."], "#e8604c"),
 'spade':  (["...#...","..###..",".#####.","#######","#######","..#.#..",".#####."], "#ece6d6"),
 'diamond':(["...#...","..###..",".#####.","#######",".#####.","..###..","...#..."], "#f2c14e"),
 'club':   (["..###..","..###..","##.#.##","#######","##.#.##","...#...","..###.."], "#5fbfb2"),
}
def suit_svg(name, cls="suit"):
    rows, col = SUITS[name]
    return (f'<svg class="{cls}" viewBox="0 0 7 7" aria-hidden="true" shape-rendering="crispEdges" '
            f'xmlns="http://www.w3.org/2000/svg">{rects(rows, 0, 0, col)}</svg>')

def scene_svg():
    W, H = 96, 54
    p = []
    R = lambda x, y, w, h, c: p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    R(0, 0, W, H, "#14111f")
    # dungeon wall bricks
    for row in range(0, 30, 4):
        off = 0 if (row // 4) % 2 == 0 else 6
        for bx in range(-6 + off, W, 12):
            R(bx, row, 11, 3, "#1e1a2e")
    R(0, 30, W, 24, "#0f0d18")
    for fx in range(0, W, 8):
        R(fx, 30, 7, 1, "#231e35")
    # torches
    for tx in (12, 80):
        R(tx, 12, 2, 6, "#6b4a2b")
        R(tx - 1, 9, 4, 3, "#e8604c")
        R(tx, 8, 2, 2, "#f2c14e")
        R(tx, 7, 1, 1, "#fff1b8")
    # slime monster
    slime = [
        "......######......",
        "....##########....",
        "...############...",
        "..##############..",
        ".################.",
        ".################.",
        "##################",
        "##################",
        "##################",
        ".################.",
    ]
    sx, sy = 39, 14
    for x, y, w in runs(slime, sx, sy):
        R(x, y, w, 1, "#5fbfb2")
    R(sx + 3, sy + 2, 3, 1, "#a6eadf")
    R(sx + 4, sy + 4, 3, 3, "#ece6d6"); R(sx + 5, sy + 5, 2, 2, "#14111f")
    R(sx + 11, sy + 4, 3, 3, "#ece6d6"); R(sx + 11, sy + 5, 2, 2, "#14111f")
    R(sx + 7, sy + 7, 4, 1, "#2a6b63")
    R(sx, sy + 10, 18, 1, "#0a0812")
    # HP bar
    R(sx - 1, sy - 4, 20, 3, "#0a0812")
    R(sx, sy - 3, 13, 1, "#e8604c")
    R(sx + 13, sy - 3, 5, 1, "#3a2230")
    # hand of cards
    cards = [("heart", 22), ("heart", 33), ("heart", 44), ("spade", 55), ("diamond", 66)]
    for i, (suit, cx) in enumerate(cards):
        cy = 34 + (2 if i in (0, 4) else 0) - (2 if i in (1, 2, 3) and i < 3 else 0)
        lift = i < 3
        cy = 33 if lift else 36
        R(cx + 1, cy + 1, 9, 13, "#0a0812")
        R(cx, cy, 9, 13, "#ece6d6")
        R(cx, cy, 9, 1, "#fff8e6")
        rows, col = SUITS[suit]
        for x, y, w in runs(rows, cx + 1, cy + 3):
            R(x, y, w, 1, col if suit != "spade" else "#2a2540")
        if lift:
            R(cx, cy - 2, 9, 1, "#f2c14e")
    # meld label pixels (gold underline under the run)
    R(22, 48, 31, 1, "#f2c14e")
    return (f'<svg class="scene" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="Rummycraft: a hand of cards with a three card meld raised, facing a slime in a torchlit dungeon" '
            f'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">{"".join(p)}</svg>')

def favicon():
    rows, col = SUITS['diamond']
    body = rects(rows, 0.5, 0.5, col)
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 8' shape-rendering='crispEdges'><rect width='8' height='8' fill='%2314111f'/>{body.replace(chr(34), chr(39)).replace('#', '%23')}</svg>"
    return "data:image/svg+xml," + svg

wordmark = theme.recolor_svg(word_svg("IO GAMES", "wordmark", "#f2c14e", "#7a4a1c", "IO Games"))
h_rummy = theme.recolor_svg(word_svg("RUMMYCRAFT", "ph", "#ece6d6", "#3a3352", "Rummycraft"))
h_hyper = theme.recolor_svg(word_svg("HYPERBREAKS", "ph", "#ece6d6", "#3a3352", "HyperBreaks"))
h_spell = theme.recolor_svg(word_svg("SPELLBOUNCE", "ph", "#ece6d6", "#3a3352", "Spellbounce"))
h_daily = theme.recolor_svg(word_svg("DAILY PUZZLES", "ph", "#ece6d6", "#3a3352", "Daily puzzles"))
h_contact = theme.recolor_svg(word_svg("CONTACT", "ph", "#ece6d6", "#3a3352", "Contact"))
suits_row = "".join(suit_svg(s) for s in ("spade", "heart", "club", "diamond"))


# Daily puzzle tiles. Only games whose page is published are shown (set PREVIEW_ALL=1 to show every game).
import os as _os, json as _json
HOME_GAMES = [
    ("wordtangle", "iogames-wt", "WordTangle", "Words", "Four clues, one rectangle of words.", '<div class="mini" aria-hidden="true"><i class="g"></i><i class="g"></i><i class="g"></i><i class="g"></i><i class="g"></i><i></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="c"></i><i></i><i class="v"></i><i class="v"></i><i class="v"></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'),
    ("pemdash", "iogames-pz", "Pemdash", "Math", "Put the signs in the gaps to make it true.", '<div class="mini row" aria-hidden="true"><b>8</b><u class="f">&divide;</u><b>4</b><u class="c"></u><b>2</b></div>'),
    ("meld", "iogames-md", "Rummy Run", "Cards", "Split the hand into sets and runs.", '<div class="mini row" aria-hidden="true"><u class="f" style="color:#e8604c">7&hearts;&#xFE0E;</u><u class="f" style="color:#e8604c">8&hearts;&#xFE0E;</u><u class="f" style="color:#e8604c">9&hearts;&#xFE0E;</u></div>'),
    ("crazypath", "iogames-cp", "Crazy Path", "Paths", "One path through every card.", '<div class="mini row" aria-hidden="true"><u class="f" style="color:#5fbfb2">8&clubs;&#xFE0E;</u><b style="color:#5fbfb2">&rsaquo;</b><u class="f" style="color:#ece6d6">8&spades;&#xFE0E;</u><b style="color:#5fbfb2">&rsaquo;</b><u class="f" style="color:#ece6d6">K&spades;&#xFE0E;</u></div>'),
    ("pokerrows", "iogames-pr", "Poker Rows", "Logic", "Make every line's poker hand.", '<div class="mini row" aria-hidden="true"><u class="f" style="color:#e8604c">9&hearts;&#xFE0E;</u><u class="f" style="color:#ece6d6">9&spades;&#xFE0E;</u><b style="color:#f2c14e;font-size:.6875rem">PAIR</b></div>'),
    ("nextinline", "iogames-nl", "Next in Line", "Patterns", "Spot the rule, draw what comes next.", '<div class="mini" aria-hidden="true"><i class="r"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="r"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="r"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="v"></i><i class="c"></i><i class="v"></i></div>'),
    ("scales", "iogames-sc", "Scales", "Reasoning", "Balance the shapes, find the weight.", '<div class="mini row" aria-hidden="true"><b style="color:#f2c14e">&#9679;</b><b style="color:#e8604c">&#9650;</b><b style="color:#a59fb8">=</b><b style="color:#5fbfb2">&#9632;&#9632;</b></div>'),
    ("floginim", "iogames-fg", "Floginim", "Trick shots", "Mini golf backwards: build the hole.", ""),
    ("assist", "iogames-as", "Assist", "Spatial", "Pass to every teammate, then score.", '<div class="mini" aria-hidden="true"><i class="k"></i><i class="k"></i><i class="k"></i><i class="r"></i><i class="k"></i><i class="k"></i><i class="c"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="c"></i><i class="g"></i><i class="k"></i><i class="k"></i><i class="k"></i><i class="k"></i></div>'),
]
_root = _os.path.dirname(_os.path.abspath(OUT)) if OUT else "."
_live = [g for g in HOME_GAMES if _os.environ.get("PREVIEW_ALL") or _os.path.exists(_os.path.join(_root, g[0], "index.html"))]
# launch date of each newer game: it is labelled "New" and kept near the top for two weeks
NEW_SINCE = {"floginim": "2026-12-22"}
# tile color for each game: (light mode, dark mode)
TILE_COLORS = {"wordtangle": ("#ff5b3a", "#ff4f6d"), "pemdash": ("#4a74ff", "#5b8cff"), "meld": ("#ffc83a", "#ffd23f"),
               "crazypath": ("#1fb37f", "#3ee08f"), "pokerrows": ("#ff86b9", "#ff8fd2"), "nextinline": ("#22b8d6", "#3fd7ff"),
               "scales": ("#ff9a2e", "#ff9b3d"), "assist": ("#8fd8ff", "#b9f2ff"), "floginim": ("#a3e05f", "#b5f27a")}
def _tile(g):
    gid, key, name, kind, desc, _mini = g
    cl, cd = TILE_COLORS[gid]
    art = f'<svg class="art" viewBox="0 0 120 72" aria-hidden="true">{tileart.ART[gid]}</svg>'
    new = f' data-new="{NEW_SINCE[gid]}"' if gid in NEW_SINCE else ""
    return (f'<a class="game" href="/{gid}/" data-game="{gid}" data-key="{key}"{new} style="--cl:{cl};--cd:{cd}">{art}'
            f'<span class="gname">{name}</span><span class="gdesc">{desc}</span>'
            f'<span class="gfoot"><span class="kind" data-kind="{kind}">{kind}</span><span class="chip">Play</span></span></a>')
games_html = ('<div class="games" id="games">' + "".join(_tile(g) for g in _live) + '</div>'
              '<div class="pastrow" id="pastrow" hidden><span class="pr-h">Past puzzles</span><span class="pr-l"></span>'
              '<span class="pr-n">Every earlier puzzle stays playable, with its own leaderboard.</span></div>')
games_js = """(function () {
  /* Today's unplayed puzzles go first. A game counts as done when this device finished today's puzzle. */
  var API = "https://script.google.com/macros/s/AKfycbzxlJIAAwQbGZ2rSdf8uBiRgskIYVQDvIWddeXoB1oAFMRCLFsgr0P7StOB6naYKIwz/exec";
  var grid = document.getElementById("games"), prog = document.getElementById("progress");
  if (!grid) return;
  function get(k) { try { var r = localStorage.getItem(k); return r ? JSON.parse(r) : null; } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function arrange(cur) {
    var tiles = Array.prototype.slice.call(grid.children), done = 0;
    tiles.forEach(function (t, i) {
      var key = t.dataset.key, id = (cur && cur[t.dataset.game] && cur[t.dataset.game].current) || get(key + ":current");
      var S = id ? get(key + ":p:" + id) : null, fin = !!(S && (S.status === "solved" || S.status === "failed"));
      t.classList.toggle("done", fin);
      t.querySelector(".chip").textContent = fin ? "Done \u2713" : (S && S.started ? "Resume" : "Play");
      t.setAttribute("aria-label", t.querySelector(".gname").textContent + (fin ? ", done today" : ", not played yet today"));
      t._fin = fin; t._i = i;
      t._plays = (cur && cur[t.dataset.game] && cur[t.dataset.game].plays7) || 0;
      t._new = !!t.dataset.new && (Date.now() - new Date(t.dataset.new + "T12:00:00").getTime()) < 14 * 86400000;
      if (fin) done++;
    });
    /* order: games still to play first, most played this week on top; a new game sits right behind the leader
       so it gets seen; finished games last. With no play counts yet, the list keeps its usual order. */
    var open = tiles.filter(function (t) { return !t._fin; }).sort(function (a, b) { return b._plays - a._plays || a._i - b._i; });
    var fresh = open.filter(function (t) { return t._new; });
    open = open.filter(function (t) { return !t._new; });
    open.splice.apply(open, [open.length && open[0]._plays > 0 ? 1 : 0, 0].concat(fresh));
    var lead = open.filter(function (t) { return !t._new; })[0];
    tiles.forEach(function (t) {
      var kind = t.querySelector(".kind"), label = "";
      if (!t._fin && t._new) label = "New";
      else if (!t._fin && t === lead && t._plays >= 3) label = "Most played";
      kind.textContent = label || kind.dataset.kind; kind.classList.toggle("tag", !!label);
    });
    var fin = tiles.filter(function (t) { return t._fin; }).sort(function (a, b) { return a._i - b._i; });
    open.concat(fin).forEach(function (t, k) { t._order = k; });
    tiles.sort(function (a, b) { return a._order - b._order; }).forEach(function (t) { grid.appendChild(t); });
    if (prog) prog.textContent = done === tiles.length ? "All done today" : done + " of " + tiles.length + " done today";
    /* links to each game's past puzzles, once a game has any */
    var row = document.getElementById("pastrow"), links = row && row.querySelector(".pr-l");
    if (!links || !cur) return;
    links.innerHTML = "";
    tiles.forEach(function (t) {
      var c = cur[t.dataset.game] && cur[t.dataset.game].current;
      if (!c || c < 2) return;
      var a = document.createElement("a");
      a.href = "/" + t.dataset.game + "/?p=" + (c - 1);
      a.textContent = t.querySelector(".gname").textContent + " (" + (c - 1) + ")";
      links.appendChild(a);
    });
    row.hidden = !links.children.length;
  }
  arrange(get("iogames-home:current"));
  fetch(API).then(function (r) { return r.json(); }).then(function (d) { set("iogames-home:current", d); arrange(d); }).catch(function () {});
})();"""

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>IO Games</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="IO Games is an indie studio making daily puzzles and card games. Play quick original puzzles every day, and Rummycraft, a rummy roguelite, free in your browser.">
<meta name="theme-color" content="#14111f">
<meta property="og:title" content="IO Games">
<meta property="og:description" content="Quick original daily puzzles, the same one for everyone, plus Rummycraft, a rummy roguelite.">
<meta property="og:url" content="https://iogames.us/">
<meta property="og:type" content="website">
<meta property="og:image" content="https://iogames.us/og/home.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://iogames.us/og/home.png">
<link rel="icon" href="{favicon()}">
<style>
/* Layout: one narrow column, each section a framed dungeon panel, stacked top to bottom. */

*, *::before, *::after {{ box-sizing: border-box; }}
html {{ background: var(--bg); }}
body {{
  margin: 0;
  background-color: var(--bg);
  color: var(--ink);
  font: 16px/1.6 var(--body);
  -webkit-text-size-adjust: 100%;
}}
.wrap {{
  max-width: 780px;
  margin: 0 auto;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 40px 32px;
  display: grid;
  gap: 28px;
}}
svg {{ display: block; image-rendering: pixelated; }}
a {{ color: var(--gold); text-underline-offset: 3px; }}
a:focus-visible, .btn:focus-visible {{ outline: 3px solid var(--teal); outline-offset: 3px; }}

/* hero */
.hero {{ display: grid; gap: 14px; padding-block: 8px 4px; }}
.hero-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }}
.wordmark {{ width: min(100%, 360px); height: auto; }}
.tagline {{ margin: 0; font-size: 1.125rem; color: var(--ink); max-width: 34ch; }}
.suits {{ display: flex; gap: 10px; }}
.suit {{ width: 21px; height: 21px; }}

/* panels */
.panel {{
  grid-template-columns: minmax(0, 1fr);
  background: var(--panel);
  border: 3px solid var(--frame);
  border-radius: 12px;
  box-shadow: 6px 6px 0 var(--shadow);
  padding: 22px 18px;
  display: grid;
  gap: 16px;
  min-width: 0;
}}
.ph {{ height: 22px; width: auto; max-width: 100%; }}
.kicker {{
  margin: -6px 0 0;
  font: 600 .75rem/1.4 var(--mono);
  letter-spacing: .14em;
  text-transform: uppercase;
  color: var(--teal);
}}
.panel p {{ margin: 0; max-width: 60ch; }}
.muted {{ color: var(--muted); font-size: .9375rem; }}

.shot {{
  border: 3px solid var(--frame);
  border-radius: 8px;
  overflow: hidden;
  background: var(--bg);
  max-width: 100%;
}}
.scene {{ width: 100%; height: auto; aspect-ratio: 16 / 9; }}

.modes {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; }}
.modes li {{ display: grid; grid-template-columns: 14px 1fr; gap: 10px; align-items: baseline; }}
.modes li::before {{ content: ""; width: 8px; height: 8px; background: var(--gold); transform: translateY(-1px); }}
.modes b {{ color: var(--ink); }}

.actions {{ display: flex; flex-wrap: wrap; gap: 14px; }}
.btn {{
  display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 10px 20px;
  font: 800 1rem/1 var(--body); font-stretch: 112%; text-decoration: none;
  color: var(--btn-ink); background: var(--btn); border: 3px solid var(--shadow); border-radius: 8px;
  box-shadow: 4px 4px 0 var(--shadow); transition: transform .08s ease, box-shadow .08s ease; flex: 1 1 160px;
}}
.btn:hover {{ transform: translate(-1px, -1px); box-shadow: 5px 5px 0 var(--shadow); }}
.btn:active {{ transform: translate(3px, 3px); box-shadow: 1px 1px 0 var(--shadow); }}
.btn.alt {{ background: var(--cell); color: var(--ink); }}
.btn.cool {{ background: var(--teal); color: var(--btn-ink); }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .btn {{ border-color: transparent; box-shadow: 0 0 18px color-mix(in srgb, var(--btn) 40%, transparent); }} }}
:root[data-theme="dark"] .btn {{ border-color: transparent; box-shadow: 0 0 18px color-mix(in srgb, var(--btn) 40%, transparent); }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .btn.alt {{ border-color: var(--edge); box-shadow: none; }} }}
:root[data-theme="dark"] .btn.alt {{ border-color: var(--edge); box-shadow: none; }}

/* daily puzzles: a grid of tiles, today's unplayed games first */

.daily-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; flex-wrap: wrap; }}
.pastrow {{ display: grid; gap: 8px; margin-top: 14px; padding-top: 12px; border-top: 2px dashed var(--edge); }}
.pastrow[hidden] {{ display: none; }}
.pr-h {{ font: 700 .75rem/1.3 var(--mono); letter-spacing: .1em; text-transform: uppercase; color: var(--teal); }}
.pr-l {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.pr-l a {{ display: inline-flex; align-items: center; min-height: 40px; padding: 6px 12px; background: var(--bg); border: 2px solid var(--edge); color: var(--ink); font: 700 .8125rem/1.2 var(--mono); text-decoration: none; }}
.pr-l a:hover {{ border-color: var(--teal); }}
.pr-n {{ font: .75rem/1.4 var(--mono); color: var(--muted); }}
.progress {{ font: 700 .75rem/1.4 var(--mono); letter-spacing: .08em; text-transform: uppercase; color: var(--teal); }}
.games {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
@media (min-width: 600px) {{ .games {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
.game {{
  --c: var(--cl); --t-ink: #14161b;
  --art-p: #ffffff; --art-k: #14161b; --art-a: #14161b; --art-s: rgba(255,255,255,.55); --art-line: #14161b;
  position: relative; display: grid; grid-template-rows: auto auto 1fr auto; gap: 4px; min-width: 0;
  padding: 10px 12px 12px; border-radius: 8px; background: var(--c); color: var(--t-ink); text-decoration: none;
  border: 3px solid #14161b; box-shadow: 4px 4px 0 #14161b;
  transition: transform .15s ease, box-shadow .15s ease;
}}
.game:hover {{ transform: translate(-2px, -2px); box-shadow: 6px 6px 0 #14161b; }}
.game:focus-visible {{ outline: 3px solid var(--ink); outline-offset: 4px; }}
.art {{ width: 100%; height: auto; aspect-ratio: 120 / 72; margin: 2px 0 4px; overflow: visible; image-rendering: auto; }}
.art .p {{ fill: var(--art-p); }} .art .k {{ fill: var(--art-k); }} .art .a {{ fill: var(--art-a); }} .art .s {{ fill: var(--art-s); }}
.art .ko {{ stroke: var(--art-line); stroke-width: 2; }}
.art .dash {{ stroke-dasharray: 3 3; }}
.art .tx {{ font: 800 12px var(--body); stroke: none; }}
.art .line {{ stroke: var(--art-line); stroke-width: 3; stroke-dasharray: 5 4; stroke-linecap: round; }}
.art .hl {{ stroke: var(--art-line); stroke-width: 3; }}
.gname {{ font: 850 1.0625rem/1.15 var(--body); font-stretch: 118%; letter-spacing: -.01em; }}
.gdesc {{ font-size: .8125rem; line-height: 1.35; }}
.gfoot {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; font: 600 .75rem/1.2 var(--body); margin-top: 6px; }}
.kind.tag {{ padding: 3px 8px; border-radius: 999px; background: #fff; color: #14161b; border: 2px solid #14161b; font-weight: 800; white-space: nowrap; }}
.chip {{ padding: 4px 10px; border-radius: 999px; background: var(--t-ink); color: var(--c); font-weight: 800; white-space: nowrap; }}
.game.done {{ --c: #d6dde4; }}
.game.done .art {{ opacity: .45; }}
.game.done::after {{ content: "\\2713"; position: absolute; top: 10px; right: 10px; width: 30px; height: 30px; display: grid; place-items: center; border-radius: 50%; background: #14161b; color: #fff; font: 900 1rem/1 var(--body); }}
.game.done .chip {{ background: transparent; color: #14161b; border: 2px solid #14161b; padding: 2px 8px; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game {{ --c: var(--cd); --t-ink: #06121f; --art-p: #06121f; --art-k: #eaf2ff; --art-a: #eaf2ff; --art-s: rgba(6,18,31,.35); --art-line: #06121f; border: 0; box-shadow: 0 0 0 3px #06121f, 0 0 22px color-mix(in srgb, var(--c) 40%, transparent); }} }}
:root[data-theme="dark"] .game {{ --c: var(--cd); --t-ink: #06121f; --art-p: #06121f; --art-k: #eaf2ff; --art-a: #eaf2ff; --art-s: rgba(6,18,31,.35); --art-line: #06121f; border: 0; box-shadow: 0 0 0 3px #06121f, 0 0 22px color-mix(in srgb, var(--c) 40%, transparent); }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game:hover {{ transform: translateY(-2px); box-shadow: 0 0 0 3px #06121f, 0 0 28px color-mix(in srgb, var(--c) 55%, transparent); }} }}
:root[data-theme="dark"] .game:hover {{ transform: translateY(-2px); box-shadow: 0 0 0 3px #06121f, 0 0 28px color-mix(in srgb, var(--c) 55%, transparent); }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game[data-game="assist"] .art .line, :root:not([data-theme="light"]) .game[data-game="floginim"] .art .line {{ stroke: #eaf2ff; }} }}
:root[data-theme="dark"] .game[data-game="assist"] .art .line, :root[data-theme="dark"] .game[data-game="floginim"] .art .line {{ stroke: #eaf2ff; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game.done {{ --c: #1a3358; --t-ink: #9cb3d1; --art-p: #24426f; --art-k: #9cb3d1; --art-a: #9cb3d1; --art-line: #9cb3d1; --art-s: #1a3358; box-shadow: 0 0 0 3px #24426f; }} }}
:root[data-theme="dark"] .game.done {{ --c: #1a3358; --t-ink: #9cb3d1; --art-p: #24426f; --art-k: #9cb3d1; --art-a: #9cb3d1; --art-line: #9cb3d1; --art-s: #1a3358; box-shadow: 0 0 0 3px #24426f; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game.done::after {{ background: #3ee08f; color: #06121f; }} }}
:root[data-theme="dark"] .game.done::after {{ background: #3ee08f; color: #06121f; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) .game.done .chip {{ background: #3ee08f; color: #06121f; border: 0; padding: 4px 10px; }} }}
:root[data-theme="dark"] .game.done .chip {{ background: #3ee08f; color: #06121f; border: 0; padding: 4px 10px; }}
@media (prefers-reduced-motion: reduce) {{ .game {{ transition: none; }} }}
.links {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }}
.links li {{ display: grid; grid-template-columns: 92px 1fr; gap: 12px; align-items: baseline; min-width: 0; }}
.links .k {{ font: 600 .75rem/1.4 var(--mono); letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }}
.links a {{ overflow-wrap: anywhere; }}

footer {{
  font: .8125rem/1.5 var(--mono);
  color: var(--muted);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px;
  padding-top: 4px;
}}

@media (min-width: 640px) {{
  .wrap {{ padding-block: 64px 40px; gap: 32px; }}
  .panel {{ padding: 28px 28px; }}
  .ph {{ height: 26px; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .btn {{ transition: none; }}
}}
</style>
</head>
<body>
<main class="wrap">

  <header class="hero">
    <div class="hero-top"><h1 style="margin:0">{wordmark}</h1>{theme.TOGGLE}</div>
    <p class="tagline">An indie studio making card games and daily puzzles.</p>
    <a class="btn" style="justify-self:start;flex:none" href="#daily">Play today&#39;s puzzles</a>
  </header>

  <section class="panel daily" aria-labelledby="daily">
    <div class="daily-head"><h2 id="daily" style="margin:0">{h_daily}</h2><span class="progress" id="progress" aria-live="polite"></span></div>
    <p class="kicker">New puzzles every day</p>
    <p>Quick puzzles from IO Games. Everyone gets the same puzzle, it takes a couple of minutes, and you can share your score with friends.</p>
    {games_html}
  </section>

  <section class="panel" aria-labelledby="rummycraft">
    <h2 id="rummycraft" style="margin:0">{h_rummy}</h2>
    <p class="kicker">Rummy roguelite</p>
    <div class="shot">{scene_svg()}</div>
    <p>Meld runs, sets and flushes to fight your way through a dungeon full of monsters. Every hand is an attack, so build it well.</p>
    <ul class="modes">
      <li><span><b>Campaign:</b> work through the dungeon floor by floor.</span></li>
      <li><span><b>The Delve:</b> go as deep as your deck can carry you.</span></li>
      <li><span><b>Daily Delve:</b> one shared run each day that everyone plays.</span></li>
    </ul>
    <div class="actions">
      <a class="btn" href="https://play.iogames.us">Play now</a>
      <a class="btn alt" href="https://iogamesus.itch.io/rummycraft">itch.io</a>
    </div>
    <p class="muted">On a phone? Rummycraft plays best right in your browser at <a href="https://play.iogames.us">play.iogames.us</a>.</p>
  </section>

  <section class="panel" aria-labelledby="spellbounce">
    <h2 id="spellbounce" style="margin:0">{h_spell}</h2>
    <p class="kicker">Dungeon puzzle arcade</p>
    <div class="shot"><img class="scene" src="/img/spellbounce.png" width="960" height="540" loading="lazy" style="display:block;image-rendering:pixelated" alt="Spellbounce: a crystal ball bouncing through a torchlit dungeon past goblins and ogres toward caged gems"></div>
    <p>A wizard's crystal ball that never stops bouncing. Steer it left and right to grab every gem, beat weaker monsters to level up, and open gates with keys, plates and the right element.</p>
    <ul class="modes">
      <li><span><b>Campaign:</b> 30 hand-made levels, from first bounce to Inferno Keep.</span></li>
      <li><span><b>Level editor:</b> build your own levels and share them with a code.</span></li>
    </ul>
    <div class="actions">
      <a class="btn" href="https://spellbounce.iogames.us">Play now</a>
    </div>
    <p class="muted">Free in your browser, on a computer or a phone turned sideways.</p>
  </section>

  <section class="panel" aria-labelledby="hyperbreaks">
    <h2 id="hyperbreaks" style="margin:0">{h_hyper}</h2>
    <p class="kicker">Live card breaks</p>
    <p>Live trading card breaks, streamed on Whatnot. Grab a spot and rip packs with us.</p>
    <div class="actions">
      <a class="btn cool" href="https://www.whatnot.com/user/hyperbreaks">Whatnot shop</a>
      <a class="btn alt" href="https://www.instagram.com/hyper.breaks/">Instagram</a>
    </div>
  </section>

  <section class="panel" aria-labelledby="contact">
    <h2 id="contact" style="margin:0">{h_contact}</h2>
    <ul class="links">
      <li><span class="k">Email</span><a href="mailto:ian@iogames.us">ian@iogames.us</a></li>
      <li><span class="k">Instagram</span><a href="https://www.instagram.com/iogames.us/">@iogames.us</a></li>
    </ul>
  </section>

  <footer>
    <span>&copy; 2026 IO Games</span>
    <span>No trackers. No cookies.</span>
  </footer>

</main>
<script>
{games_js}
</script>
</body>
</html>
"""

import seo
html = seo.apply_home(html, [g[0] for g in _live])  # title, description, canonical, structured data
seo.make_files(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))  # robots.txt, sitemap.xml
html = theme.apply(html)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", OUT, len(html), "bytes")
