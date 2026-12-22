"""Shared look for every iogames.us page: light mode ("puzzle box") and dark mode ("arcade").

Pages follow the visitor's device setting until they tap the toggle; the choice is remembered on that device
(localStorage "iogames-theme"). Used by home/build.py and build_game.py.
"""

LIGHT = {
    "bg": "#e9eef2", "panel": "#ffffff", "cell": "#f3f6f9", "edge": "#b7c2cd", "ink": "#14161b", "muted": "#55606d",
    "gold": "#c2410c", "ember": "#d6293e", "teal": "#12805a", "shadow": "#14161b", "on": "#ffe7a3",
    "btn": "#ff5b3a", "btn-ink": "#14161b",
    "ok-bg": "#d3f2e2", "ok-edge": "#12805a", "ok-ink": "#0b4d36",
    "given-bg": "#fff0c4", "given-edge": "#c79a1e",
    "promo-bg": "#fff0f3", "promo-edge": "#f0a3b2",
    "paper": "#ffffff", "paper-edge": "#9aa7b4", "spade": "#14161b",
    "red": "#d6293e", "suit-d": "#c2410c", "suit-c": "#12805a",
    "card-on": "#d3f2e2", "card-lock": "#fff0c4", "card-lock-edge": "#c79a1e", "card-given": "#e3e8ee", "card-given-edge": "#9aa7b4",
    "p1": "#ffc83a", "p2": "#ff5b3a", "p3": "#22b8d6", "lilac": "#ff86b9",
    "title-fg": "#14161b", "title-sh": "#ff5b3a", "frame": "#14161b", "lift": "4px 4px 0 #14161b",
}
DARK = {
    "bg": "#0b1b30", "panel": "#10264a", "cell": "#17325c", "edge": "#2b4d7e", "ink": "#eaf2ff", "muted": "#9cb3d1",
    "gold": "#ffd23f", "ember": "#ff5f7a", "teal": "#3ee08f", "shadow": "#050d18", "on": "#2a5290",
    "btn": "#3ee08f", "btn-ink": "#06121f",
    "ok-bg": "#0f4034", "ok-edge": "#3ee08f", "ok-ink": "#c9ffe4",
    "given-bg": "#3b3416", "given-edge": "#b8962a",
    "promo-bg": "#2a1a33", "promo-edge": "#6b3a5c",
    "paper": "#f4f7fb", "paper-edge": "#9cb3d1", "spade": "#14161b",
    "red": "#d6293e", "suit-d": "#c2410c", "suit-c": "#12805a",
    "card-on": "#d3f2e2", "card-lock": "#fff0c4", "card-lock-edge": "#c79a1e", "card-given": "#c9d4e2", "card-given-edge": "#8ea3bd",
    "p1": "#ffd23f", "p2": "#ff5f7a", "p3": "#3fd7ff", "lilac": "#ff8fd2",
    "title-fg": "#ffffff", "title-sh": "#ff4f6d", "frame": "#24426f", "lift": "0 0 0 3px #050d18",
}
FONT = '"Archivo", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif'


def _vars(d):
    return " ".join(f"--{k}: {v};" for k, v in d.items())


CSS = (
    "@font-face { font-family: \"Archivo\"; font-style: normal; font-display: swap; font-weight: 100 900; font-stretch: 62% 125%;"
    " src: url(/fonts/archivo.woff2) format(\"woff2\"); }\n"
    f":root {{ {_vars(LIGHT)} --body: {FONT}; --mono: {FONT}; color-scheme: light; }}\n"
    f"@media (prefers-color-scheme: dark) {{ :root:not([data-theme=\"light\"]) {{ {_vars(DARK)} color-scheme: dark; }} }}\n"
    f":root[data-theme=\"dark\"] {{ {_vars(DARK)} color-scheme: dark; }}\n"
    ".title .fg, .wordmark .fg, .ph .fg { fill: var(--title-fg); } .title .sh, .wordmark .sh, .ph .sh { fill: var(--title-sh); }\n"
    ".go.alt { color: var(--bg); }\n"
    ".mode { appearance: none; display: inline-grid; place-items: center; width: 40px; height: 40px; padding: 0; flex: none;"
    " border: 2px solid var(--edge); border-radius: 999px; background: var(--panel); color: var(--ink); cursor: pointer; }\n"
    ".mode:hover { border-color: var(--ink); }\n"
    ".mode svg { width: 20px; height: 20px; display: block; }\n"
    ".mode .sun { display: none; }\n"
    "@media (prefers-color-scheme: dark) { :root:not([data-theme=\"light\"]) .mode .sun { display: block; } :root:not([data-theme=\"light\"]) .mode .moon { display: none; } }\n"
    ":root[data-theme=\"dark\"] .mode .sun { display: block; } :root[data-theme=\"dark\"] .mode .moon { display: none; }\n"
)

# runs in <head> before the page draws, so there is no flash of the wrong mode
HEAD_JS = ("<script>try{var t=localStorage.getItem(\"iogames-theme\");if(t===\"light\"||t===\"dark\")document.documentElement.dataset.theme=t;}catch(e){}</script>")

METAS = ('<meta name="theme-color" content="#e9eef2" media="(prefers-color-scheme: light)">\n'
         '<meta name="theme-color" content="#0b1b30" media="(prefers-color-scheme: dark)">')

TOGGLE = ('<button class="mode" type="button" aria-label="Switch between light and dark mode">'
          '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20 15.5A8.5 8.5 0 0 1 8.5 4a8.5 8.5 0 1 0 11.5 11.5z"/></svg>'
          '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/>'
          '<g stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></g></svg>'
          '</button>')

TOGGLE_JS = """(function () {
  /* light/dark toggle: remembered on this device; until tapped, the page follows the device setting */
  var root = document.documentElement;
  function dark() { return root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches; }
  document.querySelectorAll(".mode").forEach(function (b) {
    function label() { b.setAttribute("aria-label", dark() ? "Switch to light mode" : "Switch to dark mode"); }
    label();
    b.addEventListener("click", function () {
      var t = dark() ? "light" : "dark";
      root.dataset.theme = t;
      try { localStorage.setItem("iogames-theme", t); } catch (e) {}
      document.querySelectorAll(".mode").forEach(function (x) { x.setAttribute("aria-label", t === "dark" ? "Switch to light mode" : "Switch to dark mode"); });
    });
  });
})();"""


def recolor_svg(svg):
    """word_svg draws gold letters on a brown shadow; give those parts classes so the theme colors them."""
    return svg.replace('fill="#7a4a1c"', 'class="sh"').replace('fill="#f2c14e"', 'class="fg"').replace('fill="#ece6d6"', 'class="fg"').replace('fill="#3a3352"', 'class="sh"')


def apply(html):
    """Add the theme to a finished page: font, color sets, early mode script, theme-color metas, toggle script."""
    html = html.replace('<meta name="theme-color" content="#14111f">', METAS)
    html = html.replace("</head>", "<style>\n" + CSS + "</style>\n" + HEAD_JS + "\n</head>", 1)
    html = html.replace("</body>", "<script>\n" + TOGGLE_JS + "\n</script>\n</body>", 1)
    assert "\u2014" not in html
    return html
