"""Home page tile drawings, one per game (120 x 72). Colored by the theme through classes:
   .k ink, .p paper, .a accent, .s soft, .ko outline, .line dashed path, .hl highlight box."""

# Tile art: one drawing per game, colored by the theme through classes
#   .k ink   .p paper   .a accent   .s soft (secondary)
def card(x, y, w, h, label, red=False, rot=0, cls="p"):
    t = f' transform="rotate({rot} {x + w/2} {y + h})"' if rot else ""
    return (f'<g{t}><rect class="{cls} ko" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>'
            f'<text class="{"a" if red else "k"} tx" x="{x + 5}" y="{y + 14}" font-size="12">{label}</text></g>')

ART = {}
# WordTangle: a rectangle of letter squares, top word filled in
sq = []
cols, rows, s, g = 5, 3, 18, 3
x0, y0 = (120 - (cols * s + (cols - 1) * g)) / 2, (72 - (rows * s + (rows - 1) * g)) / 2
top = "PLANT"
for r in range(rows):
    for c in range(cols):
        if 0 < r < rows - 1 and 0 < c < cols - 1: continue
        x, y = x0 + c * (s + g), y0 + r * (s + g)
        hot = r == 0
        sq.append(f'<rect class="{"a" if (r, c) == (2, 4) else "p"} ko" x="{x}" y="{y}" width="{s}" height="{s}"/>')
        if hot: sq.append(f'<text class="k tx" x="{x + s/2}" y="{y + 13.5}" font-size="12" text-anchor="middle">{top[c]}</text>')
        if c == 4 and r == 1: sq.append(f'<text class="k tx" x="{x + s/2}" y="{y + 13.5}" font-size="12" text-anchor="middle">O</text>')
ART["wordtangle"] = "".join(sq)
# Pemdash: 8 _ 4 _ 2 = 6 with one sign placed
cells = [("8", "p", ""), ("÷", "a", ""), ("4", "p", ""), ("", "s", "d"), ("2", "p", "")]
out, x = [], 2
for t, cl, d in cells:
    w = 16
    out.append(f'<rect class="{cl} ko{" dash" if d else ""}" x="{x}" y="22" width="{w}" height="28"/>')
    if t: out.append(f'<text class="k tx" x="{x + w/2}" y="41" font-size="15" text-anchor="middle">{t}</text>')
    x += w + 3
out.append(f'<text class="k tx" x="{x + 5}" y="41" font-size="15" text-anchor="middle">=</text><text class="k tx" x="{x + 16}" y="41" font-size="15" text-anchor="middle">6</text>')
ART["pemdash"] = "".join(out)
# Rummy Run: three fanned hearts
ART["meld"] = card(24, 14, 30, 44, "7♥︎", True, -12) + card(45, 10, 30, 44, "8♥︎", True) + card(66, 14, 30, 44, "9♥︎", True, 12)
# Crazy Path: six cards, a path through them
cp = []
pos = [(10, 8), (46, 8), (82, 8), (10, 40), (46, 40), (82, 40)]
labs = ["8♣︎", "8♠︎", "K♠︎", "3♦︎", "K♦︎", "3♥︎"]
for (x, y), l in zip(pos, labs): cp.append(card(x, y, 28, 26, l, "♦" in l or "♥" in l))
cp.insert(0, '<polyline class="line" points="24,21 60,21 96,21 96,53 60,53 24,53" fill="none"/>')
ART["crazypath"] = "".join(cp)
# Poker Rows: 3x3 grid, middle row is a pair
pr = []
labs = [["", "J♣︎", ""], ["9♥︎", "9♠︎", "4♦︎"], ["", "", "A♠︎"]]
for r in range(3):
    for c in range(3):
        x, y = 26 + c * 24, 3 + r * 23
        l = labs[r][c]
        if l: pr.append(card(x, y, 21, 21, l, "♥" in l or "♦" in l))
        else: pr.append(f'<rect class="s ko dash" x="{x}" y="{y}" width="21" height="21" rx="3"/>')
pr.append('<rect class="hl" x="23" y="23" width="74" height="27" rx="4" fill="none"/>')
ART["pokerrows"] = "".join(pr)
# Next in Line: a shape stepping across three frames, the last one blank
nl = []
for i in range(3):
    fx = 8 + i * 37
    nl.append(f'<rect class="p ko" x="{fx}" y="18" width="32" height="32"/>')
    if i < 2:
        bx = fx + 5 + i * 9
        nl.append(f'<rect class="a" x="{bx}" y="24" width="7" height="7"/><rect class="a" x="{bx}" y="31" width="7" height="7"/><rect class="a" x="{bx + 7}" y="38" width="7" height="7"/>')
    else:
        nl.append(f'<text class="k tx" x="{fx + 16}" y="39" font-size="15" text-anchor="middle">?</text>')
ART["nextinline"] = "".join(nl)
# Scales: a balanced beam, circle and triangle against two squares
ART["scales"] = ('<polygon class="k" points="60,40 52,60 68,60"/><rect class="k" x="14" y="37" width="92" height="4"/>'
                 '<circle class="a ko" cx="26" cy="27" r="9"/><polygon class="s ko" points="44,36 51,22 58,36"/>'
                 '<rect class="p ko" x="74" y="21" width="14" height="15"/><rect class="p ko" x="91" y="21" width="14" height="15"/>')
# Assist: a rink with the puck's path through two teammates into the net
ART["assist"] = ('<rect class="p ko" x="8" y="6" width="104" height="60" rx="10"/>'
                 '<rect class="a" x="52" y="8" width="16" height="7"/>'
                 '<polyline class="line" points="24,54 24,26 92,26 92,44 60,44 60,15" fill="none"/>'
                 '<circle class="k" cx="24" cy="54" r="5"/><circle class="s ko" cx="92" cy="26" r="5"/><circle class="s ko" cx="60" cy="44" r="5"/>')


# Floginim: the putt's dashed route off two bumpers into the cup
ART["floginim"] = ('<rect class="p ko" x="8" y="6" width="104" height="60" rx="8"/>'
                   '<polyline class="line" points="24,54 24,18 92,18 92,44" fill="none"/>'
                   '<polygon class="a ko" points="16,22 21,27 32,16 27,11"/><polygon class="a ko" points="85,16 96,27 101,22 90,11"/>'
                   '<ellipse class="k" cx="92" cy="50" rx="7" ry="4"/><rect class="k" x="94" y="30" width="2" height="19"/><polygon class="a ko" points="96,30 106,34 96,38"/>'
                   '<circle class="s ko" cx="24" cy="56" r="5"/>')
