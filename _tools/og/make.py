#!/usr/bin/env python3
"""Link-preview images (1200 x 630) for the home page and every game: /og/<game>.png and /og/home.png.

Each card reuses the game's home-page tile drawing and color, so a new game gets its card by running this again:
    python3 _tools/og/make.py
Needs Playwright (preinstalled in Claude's workspace)."""
import os, sys, json, asyncio
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
sys.path.insert(0, os.path.join(root, "_tools")); sys.path.insert(0, os.path.join(root, "_tools", "home"))
import theme, tileart
src = open(os.path.join(root, "_tools/home/build.py")).read()
src = src.split("games_html = (")[0].replace("OUT = sys.argv[1]", "OUT = None")
ns = {"__name__": "og", "sys": sys, "__file__": os.path.join(root, "_tools/home/build.py")}
sys.argv = ["x", None]; exec(src, ns)
GAMES = [g for g in ns["HOME_GAMES"] if os.path.exists(os.path.join(root, g[0], "index.html"))]
COLORS = ns["TILE_COLORS"]
WORDMARK = theme.recolor_svg(ns["word_svg"]("IO GAMES", "wordmark", "#f2c14e", "#7a4a1c", "IO Games"))
import base64
FONT = "data:font/woff2;base64," + base64.b64encode(open(os.path.join(root, "fonts", "archivo.woff2"), "rb").read()).decode()

BASE = f"""<style>
@font-face {{ font-family: Archivo; src: url({FONT}) format("woff2"); font-weight: 100 900; font-stretch: 62% 125%; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 1200px; height: 630px; overflow: hidden; font-family: Archivo, sans-serif; color: #14161b; }}
.art .p {{ fill: #fff; }} .art .k {{ fill: #14161b; }} .art .a {{ fill: #14161b; }} .art .s {{ fill: rgba(255,255,255,.55); }}
.art .ko {{ stroke: #14161b; stroke-width: 2; }} .art .dash {{ stroke-dasharray: 3 3; }}
.art .tx {{ font: 800 12px Archivo, sans-serif; stroke: none; }}
.art .line {{ stroke: #14161b; stroke-width: 3; stroke-dasharray: 5 4; stroke-linecap: round; fill: none; }}
.art .hl {{ stroke: #14161b; stroke-width: 3; fill: none; }}
.wordmark .fg {{ fill: #14161b; }} .wordmark .sh {{ fill: #ff5b3a; }}
</style>"""

def game_card(g):
    gid, key, name, kind, desc, _ = g
    c = COLORS[gid][0]
    return BASE + f"""<body style="background:{c};display:grid;grid-template-columns:520px minmax(0,1fr);align-items:center;gap:56px;padding:0 72px">
<div style="background:{c};border:8px solid #14161b;border-radius:28px;box-shadow:14px 14px 0 #14161b;padding:34px 30px">
<svg class="art" viewBox="0 0 120 72" style="width:100%;height:auto;overflow:visible">{tileart.ART[gid]}</svg></div>
<div style="display:grid;grid-template-columns:minmax(0,1fr);gap:22px;min-width:0">
<div class="nm" style="font:900 96px/0.95 Archivo;font-stretch:118%;letter-spacing:-.02em">{name}</div>
<div style="font:500 38px/1.25 Archivo;max-width:16em">{desc}</div>
<div style="display:flex;flex-wrap:wrap;align-items:center;gap:14px 18px;margin-top:18px">
<span style="background:#14161b;color:#fff;border-radius:999px;padding:12px 24px;font:800 28px/1 Archivo;white-space:nowrap">Play today's puzzle</span>
<span style="font:700 28px/1 Archivo;white-space:nowrap">iogames.us/{gid}</span></div></div></body>"""

def home_card():
    tiles = "".join(f'<div style="background:{COLORS[g[0]][0]};border:5px solid #14161b;border-radius:16px;box-shadow:6px 6px 0 #14161b;padding:14px">'
                    f'<svg class="art" viewBox="0 0 120 72" style="width:100%;height:auto;overflow:visible">{tileart.ART[g[0]]}</svg></div>' for g in GAMES)
    return BASE + f"""<body style="background:#e9eef2;padding:58px 72px;display:grid;grid-template-columns:420px 1fr;gap:56px;align-items:center">
<div style="display:grid;gap:26px"><div style="width:380px">{WORDMARK.replace('class="wordmark"', 'class="wordmark" style="width:100%;height:auto;shape-rendering:crispEdges"')}</div>
<div style="font:900 64px/1 Archivo;font-stretch:115%">Daily puzzles</div>
<div style="font:500 30px/1.3 Archivo">Quick original puzzles. Same one for everyone, every day.</div>
<div style="font:700 28px/1 Archivo">iogames.us</div></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px">{tiles}</div></body>"""

async def main():
    from playwright.async_api import async_playwright
    out = os.path.join(root, "og"); os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        for name, html in [("home", home_card())] + [(g[0], game_card(g)) for g in GAMES]:
            await pg.set_content("<!doctype html><html><head><meta charset='utf-8'></head>" + html + "</html>")
            await pg.evaluate("document.fonts.ready")
            assert await pg.evaluate("document.fonts.check('900 40px Archivo')"), "font did not load"
            # shrink a long game name until it fits its column
            await pg.evaluate("""() => { const n = document.querySelector('.nm'); if (!n) return;
              let f = 96; while ((n.scrollWidth > n.clientWidth + 1 || n.getBoundingClientRect().height > 2 * f) && f > 48) { f -= 4; n.style.fontSize = f + 'px'; } }""")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=os.path.join(out, name + ".png"))
            print("wrote og/" + name + ".png")
        # favicon.ico for search results and bookmarks, from the site's diamond icon (16, 32 and 48 px)
        from urllib.parse import unquote
        svg = unquote(ns["favicon"]().split(",", 1)[1])
        fp = await b.new_page(viewport={"width": 48, "height": 48})
        await fp.set_content("<html><body style='margin:0'>" + svg.replace("<svg ", "<svg width='48' height='48' ") + "</body></html>")
        png = os.path.join(out, "favicon-48.png")
        await fp.screenshot(path=png)
        from PIL import Image
        Image.open(png).convert("RGBA").save(os.path.join(root, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
        os.remove(png)
        print("wrote favicon.ico")
        await b.close()

asyncio.run(main())
