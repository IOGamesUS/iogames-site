#!/usr/bin/env python3
"""Next in Line puzzle generator, version 2: patterns and bounces.

Four frames of a small grid are shown; the player draws frame five.
Each shape follows a pattern, one action per step:
  slide   moves the same way every step, one square
  speed   moves the same way, one more square each step (1, 2, 3, 4)
  alt     alternates between two actions (A, B, A, B): each a one-square slide, a turn, a flip, or a pause
  circle  slides one square, turning its heading a quarter turn each step (right, down, left, up)
The uniqueness check also rules out "slow down" (4, 3, 2, 1 squares), which puzzles never use.
  spin    the same turn or flip every step
Its color may also step through gold, red, teal every step.
Physics: a moving shape bounces off the walls like a ball (its direction across that wall reverses), and when
it would bump into another shape it turns back the way it came. Shapes move one square at a time, together.

A puzzle is kept only if
  1. every combination of patterns that explains frames 1 to 4 predicts the same frame 5, and
  2. simply repeating the last change gives the wrong frame 5, so there is always something to work out.
python3 gen.py [seed]  -> rewrites puzzles.enc: version 1 puzzles 1 to 3, then these 32 as #4 to #35, easiest first and prints a summary."""
import random, json, sys, itertools, os

COLORS = 3
SHOWN = 4
START = 4  # first puzzle id of this version (1 to 3 came from version 1)
UNIT_DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
TURNS = {
    "rotcw": lambda y, x: (x, -y),
    "rotccw": lambda y, x: (-x, y),
    "rot180": lambda y, x: (-y, -x),
    "flipH": lambda y, x: (y, -x),
    "flipV": lambda y, x: (-y, x),
}

def turn(cells, name):
    """Turn or flip in place. Only shapes with a square bounding box turn, so the center never drifts."""
    f = TURNS[name]
    pts = [f(r, c) for r, c in cells]
    mr = min(p[0] for p in pts); mc = min(p[1] for p in pts)
    r0 = min(r for r, c in cells); c0 = min(c for r, c in cells)
    return frozenset((r - mr + r0, c - mc + c0) for r, c in pts)

def square_box(cells):
    return (max(r for r, c in cells) - min(r for r, c in cells)) == (max(c for r, c in cells) - min(c for r, c in cells))

def norm(cells):
    mr = min(r for r, c in cells); mc = min(c for r, c in cells)
    return frozenset((r - mr, c - mc) for r, c in cells)

def corner(cells): return (min(r for r, c in cells), min(c for r, c in cells))

# ---- patterns -------------------------------------------------------------------------------------------
def plan(prog, k):
    """(action, squares to move) on step k. action: ("m", slot) | ("t", name) | ("p",)"""
    kind = prog[0]
    if kind in ("slide", "circle"): return ("m", 0), 1
    if kind == "speed": return ("m", 0), k + 1
    if kind == "slow": return ("m", 0), max(SHOWN - k, 1)
    if kind == "spin": return ("t", prog[1]), 0
    if kind == "stay": return ("p",), 0
    a = prog[1] if k % 2 == 0 else prog[2]
    if a[0] == "m": return ("m", k % 2), 1
    return a, 0

def init_dirs(prog):
    if prog[0] in ("slide", "speed", "slow", "circle"): return [prog[1]]
    if prog[0] == "alt":
        return [prog[1][1] if prog[1][0] == "m" else None, prog[2][1] if prog[2][0] == "m" else None]
    return []

def all_programs(can_turn):
    acts = [("m", d) for d in UNIT_DIRS] + ([("t", t) for t in TURNS] if can_turn else []) + [("p",)]
    progs = [("stay",)]
    for d in UNIT_DIRS: progs += [("slide", d), ("speed", d), ("slow", d), ("circle", d, 1), ("circle", d, -1)]
    if can_turn: progs += [("spin", t) for t in TURNS]
    progs += [("alt", a, b) for a in acts for b in acts if a != b]
    return progs

PROGS = {True: all_programs(True), False: all_programs(False)}

# ---- simulation -----------------------------------------------------------------------------------------
def inside(cells, n): return all(0 <= r < n and 0 <= c < n for r, c in cells)
def shift(cells, d): return frozenset((r + d[0], c + d[1]) for r, c in cells)

def wall_step(cells, d, n):
    """One square in direction d, bouncing off walls. (cells, new d, bounced); cells None if there is no room."""
    dr, dc = d
    nc = shift(cells, d); hit = False
    if any(not (0 <= r < n) for r, c in nc): dr = -dr; hit = True
    if any(not (0 <= c < n) for r, c in nc): dc = -dc; hit = True
    if hit:
        nc = shift(cells, (dr, dc))
        if not inside(nc, n): return None, d, hit
    return nc, (dr, dc), hit

def simulate(n, shapes, steps=SHOWN):
    """shapes: [(cells, color, prog, cstep)]. Returns (frames, events, states) or None if the patterns can't be
    played out. frames[k]: tuple n*n. events[k]: {"wall", "bump"} on step k. states[k]: [(cells, color)]."""
    st = [{"cells": c, "col": col, "prog": p, "cs": cs, "dirs": init_dirs(p)} for c, col, p, cs in shapes]
    if not all(inside(s["cells"], n) for s in st): return None
    snap = lambda: [(s["cells"], s["col"]) for s in st]
    f0 = draw(n, st)
    if f0 is None: return None
    frames, events, states = [f0], [], [snap()]
    for k in range(steps):
        ev = {"wall": 0, "bump": 0}
        acts = [plan(s["prog"], k) for s in st]
        for s in st:  # a circling shape turns its heading a quarter turn before every move after the first
            if s["prog"][0] == "circle" and k > 0:
                dr, dc = s["dirs"][0]
                s["dirs"][0] = (dc, -dr) if s["prog"][2] == 1 else (-dc, dr)
        for s, (a, u) in zip(st, acts):
            if a[0] == "t":
                s["cells"] = turn(s["cells"], a[1])
                if not inside(s["cells"], n): return None
        for i in range(len(st)):
            for j in range(i + 1, len(st)):
                if st[i]["cells"] & st[j]["cells"]: return None
        rem = [u if a[0] == "m" else 0 for a, u in acts]
        for sub in range(max(rem, default=0)):
            movers = [i for i in range(len(st)) if rem[i] > sub]
            tent = {}
            for i in movers:
                s = st[i]; slot = acts[i][0][1]
                nc, d2, hit = wall_step(s["cells"], s["dirs"][slot], n)
                if nc is None: return None
                ev["wall"] += hit; s["dirs"][slot] = d2; tent[i] = nc
            turned = set()
            for _ in range(8):
                pos = [tent.get(i, st[i]["cells"]) for i in range(len(st))]
                bad = set()
                for i in range(len(st)):
                    for j in range(i + 1, len(st)):
                        if pos[i] & pos[j]: bad |= {i, j}
                if not bad: break
                hitm = [i for i in bad if i in tent and tent[i] != st[i]["cells"]]
                if not hitm: return None
                for i in hitm:
                    s = st[i]; slot = acts[i][0][1]
                    if i in turned: tent[i] = s["cells"]; continue
                    turned.add(i); ev["bump"] += 1
                    d = s["dirs"][slot]; d = (-d[0], -d[1]); s["dirs"][slot] = d
                    nc, d2, hit = wall_step(s["cells"], d, n)
                    if nc is None: tent[i] = s["cells"]
                    else: s["dirs"][slot] = d2; tent[i] = nc
            else:
                return None
            for i in movers: st[i]["cells"] = tent[i]
        for s in st: s["col"] = (s["col"] - 1 + s["cs"]) % COLORS + 1
        f = draw(n, st)
        if f is None: return None
        frames.append(f); events.append(ev); states.append(snap())
    return frames, events, states

def draw(n, st):
    g = [0] * (n * n)
    for s in st:
        for r, c in s["cells"]:
            if g[r * n + c]: return None
            g[r * n + c] = s["col"]
    return tuple(g)

def touching(state):
    """Two same-colored shapes sharing an edge would read as one piece."""
    owner = {}
    for i, (cells, col) in enumerate(state):
        for p in cells: owner[p] = (i, col)
    for (r, c), (i, col) in owner.items():
        for q in ((r + 1, c), (r, c + 1)):
            if q in owner and owner[q][0] != i and owner[q][1] == col: return True
    return False

# ---- uniqueness -----------------------------------------------------------------------------------------
def components(n, grid):
    seen = set(); comps = []
    for i in range(n * n):
        if grid[i] and i not in seen:
            col = grid[i]; stack = [i]; cells = set(); seen.add(i)
            while stack:
                j = stack.pop(); r, c = divmod(j, n); cells.add((r, c))
                for rr, cc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    k = rr * n + cc
                    if 0 <= rr < n and 0 <= cc < n and k not in seen and grid[k] == col:
                        seen.add(k); stack.append(k)
            comps.append((frozenset(cells), col))
    return comps

def predictions(n, shown, truth):
    """Frame-5 predictions of every pattern combination that reproduces the shown frames.
    Candidates per shape: patterns that fit its own squares when it is alone, plus patterns that fit every frame
    with the other shapes on their real patterns (catches explanations that lean on a bump)."""
    comps = components(n, shown[0])
    if len(comps) != len(truth): return None
    by = {t[0]: t for t in truth}
    if any(c not in by for c, _ in comps): return None
    truth = [by[c] for c, _ in comps]
    # in every frame, each shape is exactly one whole piece of its color (pieces of one color never touch)
    pieces = [set(components(n, f)) for f in shown]
    cands = []
    for i, (cells, col) in enumerate(comps):
        opts = []
        for p in PROGS[square_box(cells)]:
            for cs in range(COLORS):
                r = simulate(n, [(cells, col, p, cs)], SHOWN - 1)
                ok = r and all(r[2][k][0] in pieces[k] for k in range(1, SHOWN))
                if not ok and len(truth) > 1:
                    trial = list(truth); trial[i] = (cells, col, p, cs)
                    r = simulate(n, trial, SHOWN - 1)
                    ok = r and r[0] == list(shown)
                if ok: opts.append((p, cs))
        if not opts: return set()
        cands.append(opts)
    total = 1
    for c in cands: total *= len(c)
    if total > 200000: return None
    preds = set()
    for combo in itertools.product(*cands):
        trial = [(comps[i][0], comps[i][1], combo[i][0], combo[i][1]) for i in range(len(comps))]
        r = simulate(n, trial)
        if r and r[0][:SHOWN] == list(shown):
            preds.add(r[0][SHOWN])
            if len(preds) > 1: break
    return preds

def naive(n, states):
    """Frame 5 if every shape simply repeated its last change (same shift, same turn, same color step)."""
    g = [0] * (n * n)
    for i in range(len(states[0])):
        (a, ca), (b, cb) = states[SHOWN - 2][i], states[SHOWN - 1][i]
        nb = b
        if norm(a) != norm(b):
            t = next((t for t in TURNS if norm(turn(a, t)) == norm(b)), None)
            if t is None: return None
            nb = turn(b, t)
            base = turn(a, t)
        else:
            base = a
        d = (corner(b)[0] - corner(base)[0], corner(b)[1] - corner(base)[1])
        nb = shift(nb, d)
        col = (cb - 1 + (cb - ca)) % COLORS + 1
        for r, c in nb:
            if not (0 <= r < n and 0 <= c < n): return None
            if g[r * n + c]: return None
            g[r * n + c] = col
    return tuple(g)

# ---- making puzzles -------------------------------------------------------------------------------------
SHAPES = [
    [(0, 0), (0, 1)], [(0, 0), (1, 0), (1, 1)], [(0, 0), (0, 1), (0, 2)], [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 0), (0, 1), (1, 1)], [(0, 1), (1, 0), (1, 1), (1, 2)], [(0, 0), (1, 0), (1, 1), (2, 1)],
    [(0, 0), (0, 1), (1, 0)], [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
    [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)], [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)],
    [(0, 0), (0, 1), (0, 2), (1, 1), (2, 1)], [(0, 0), (1, 0), (2, 0), (0, 1)],
]

def rand_prog(rng, kinds, can_turn):
    k = rng.choice(kinds)
    if k == "spin" and not can_turn: k = "slide"
    if k == "slide": return (k, rng.choice(UNIT_DIRS))
    if k == "circle": return (k, rng.choice(UNIT_DIRS[:4]), rng.choice([1, -1]))
    if k == "speed": return (k, rng.choice(UNIT_DIRS[:4]))  # speed-ups go straight, so their bounces read clearly
    if k == "spin": return ("spin", rng.choice(list(TURNS)))
    acts = [("m", d) for d in UNIT_DIRS] + ([("t", t) for t in TURNS] if can_turn else []) + [("p",)]
    while True:
        a, b = rng.choice(acts), rng.choice(acts)
        if a != b and not (a[0] == "p" and b[0] == "p"): return ("alt", a, b)

def moving(prog): return prog[0] in ("slide", "speed", "slow", "circle") or (prog[0] == "alt" and "m" in (prog[1][0], prog[2][0]))

def make(rng, spec):
    n, ns = spec["n"], spec["shapes"]
    for attempt in range(400000):
        shapes, cols = [], [1, 2, 3]
        rng.shuffle(cols)
        for s in range(ns):
            base = rng.choice(SHAPES)
            r0, c0 = rng.randint(0, n - 3), rng.randint(0, n - 3)
            cells = frozenset((r + r0, c + c0) for r, c in base)
            can_turn = square_box(cells)
            kinds = spec["kinds"][s] if isinstance(spec["kinds"][0], list) else spec["kinds"]
            prog = rand_prog(rng, kinds, can_turn)
            cs = rng.choice([1, 2]) if spec.get("color", 0) > rng.random() else 0
            shapes.append((cells, cols[s], prog, cs))
        if "bump" in spec.get("need", {}) and ns >= 2:
            shapes = aim(rng, shapes)
            if shapes is None: continue
        if spec.get("all_move") and not all(moving(p) for _, _, p, _ in shapes): continue
        if spec.get("need_color") and not any(cs for *_, cs in shapes): continue
        if spec.get("pattern") and not any(p[0] in ("speed", "alt", "circle") for _, _, p, _ in shapes): continue
        r = simulate(n, shapes)
        if not r: continue
        frames, events, states = r
        if any(frames[k] == frames[k + 1] for k in range(SHOWN)): continue
        if any(touching(s) for s in states): continue
        # every shape visibly changes on every step (a shape pinned by a bump may hold still)
        if any(states[k][i] == states[k + 1][i] and not events[k]["bump"] for k in range(SHOWN) for i in range(ns)): continue
        walls = [e["wall"] for e in events]; bumps = [e["bump"] for e in events]
        need = spec.get("need", {})
        if "wall" in need and not ok_events(walls, need["wall"]): continue
        if "bump" in need and not ok_events(bumps, need["bump"]): continue
        if "nowall" in spec and sum(walls): continue
        if sum(walls) > spec.get("maxwall", 3): continue
        if "nobump" in spec and sum(bumps): continue
        nv = naive(n, states)
        if nv == frames[SHOWN]: continue
        preds = predictions(n, frames[:SHOWN], [(c, col, p, cs) for c, col, p, cs in shapes])
        if preds != {frames[SHOWN]}: continue
        return {"n": n, "frames": [list(f) for f in frames], "par": spec.get("par", 2),
                "_rules": [describe(p, cs) for _, _, p, cs in shapes], "_walls": walls, "_bumps": bumps}
    return None

def aim(rng, shapes):
    """Point the first two shapes' moves at each other, so a bump is likely."""
    (a, ca, pa, sa), (b, cb, pb, sb) = shapes[0], shapes[1]
    ra, rb = corner(a), corner(b)
    sg = lambda x: (x > 0) - (x < 0)
    d = (sg(rb[0] - ra[0]), sg(rb[1] - ra[1]))
    if d == (0, 0): return None
    if rng.random() < .5:  # mostly straight lines, so the bump reads clearly
        if abs(rb[0] - ra[0]) > abs(rb[1] - ra[1]): d = (d[0], 0)
        else: d = (0, d[1])
        if d == (0, 0): return None
    back = (-d[0], -d[1])
    def point(p, dd):
        if p[0] in ("slide", "speed"): return (p[0], dd if p[0] == "slide" or 0 in dd else p[1])
        if p[0] == "circle": return p
        if p[0] == "alt":
            a1, a2 = p[1], p[2]
            if a1[0] == "m": a1 = ("m", dd)
            elif a2[0] == "m": a2 = ("m", dd)
            if a1 == a2: return None
            return ("alt", a1, a2)
        return p
    pa2, pb2 = point(pa, d), point(pb, back)
    if pa2 is None or pb2 is None: return None
    return [(a, ca, pa2, sa), (b, cb, pb2, sb)] + shapes[2:]

def ok_events(counts, rule):
    if rule == "any": return sum(counts) > 0
    if rule == "last": return counts[-1] > 0
    if rule == "shown": return sum(counts[:-1]) > 0
    if rule == "shown+last": return sum(counts[:-1]) > 0 and counts[-1] > 0
    return True

def describe(p, cs):
    d = {(-1, 0): "up", (1, 0): "down", (0, -1): "left", (0, 1): "right", (-1, -1): "up-left", (-1, 1): "up-right", (1, -1): "down-left", (1, 1): "down-right"}
    act = lambda a: "slide " + d[a[1]] if a[0] == "m" else (a[1] if a[0] == "t" else "pause")
    s = {"slide": lambda: "slide " + d[p[1]], "speed": lambda: "speed up " + d[p[1]], "spin": lambda: p[1],
         "slow": lambda: "slow down " + d[p[1]], "circle": lambda: "circle " + ("clockwise" if p[2] == 1 else "anticlockwise") + " from " + d[p[1]],
         "stay": lambda: "stay", "alt": lambda: act(p[1]) + " / " + act(p[2])}[p[0]]()
    return s + (" +color" if cs else "")

# The 32-day ladder. "last" = the bounce or bump happens on the step you draw.
LADDER = (
    [dict(n=6, shapes=1, kinds=["alt"], nowall=1, nobump=1)] * 2 +
    [dict(n=6, shapes=1, kinds=["speed"], nobump=1, maxwall=2)] * 2 +
    [dict(n=6, shapes=1, kinds=["slide"], need={"wall": "last"}, maxwall=1)] * 2 +
    [dict(n=6, shapes=1, kinds=["alt"], need={"wall": "any"}, maxwall=2)] * 2 +
    [dict(n=7, shapes=2, kinds=["slide", "speed", "alt", "spin", "circle"], pattern=1, need={"wall": "any"}, nobump=1, maxwall=3)] * 4 +
    [dict(n=7, shapes=2, kinds=["slide", "speed", "alt", "spin", "circle"], pattern=1, color=.4, need={"wall": "last"}, nobump=1, maxwall=3)] * 4 +
    [dict(n=7, shapes=2, kinds=["slide", "speed", "alt", "circle"], all_move=1, need={"bump": "shown"}, maxwall=2, par=3)] * 4 +
    [dict(n=7, shapes=2, kinds=["slide", "speed", "alt", "circle"], all_move=1, color=.4, need={"bump": "last"}, maxwall=2, par=3)] * 4 +
    [dict(n=8, shapes=3, kinds=["slide", "speed", "alt", "spin", "circle"], pattern=1, color=.5, need={"bump": "any"}, maxwall=3, par=3)] * 4 +
    [dict(n=8, shapes=3, kinds=["slide", "speed", "alt", "spin", "circle"], pattern=1, color=.6, need_color=1, need={"bump": "last"}, maxwall=3, par=3)] * 4
)

if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    only = int(sys.argv[2]) if len(sys.argv) > 2 else len(LADDER)
    rng = random.Random(seed)
    out = []
    for i, spec in enumerate(LADDER[:only]):
        p = make(rng, spec)
        if not p: print(i + 1, "FAILED", flush=True); sys.exit(1)
        p["id"] = i + 1
        print(p["id"], p["n"], p["_rules"], "walls", p["_walls"], "bumps", p["_bumps"], flush=True)
        out.append(p)
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.dirname(here))
    from codec import enc
    from codec import dec
    clean = [{k: v for k, v in p.items() if not k.startswith("_")} for p in out]
    # puzzles 1 to 3 were played under the first version and stay as past puzzles; this ladder starts at #4
    for i, p in enumerate(clean): p["id"] = START + i
    keep = [p for p in dec("nextinline", open(os.path.join(here, "puzzles.enc")).read().strip()) if p["id"] < START]
    if only == len(LADDER):
        open(os.path.join(here, "puzzles.enc"), "w").write(enc("nextinline", keep + clean) + "\n")
    json.dump(out, open("/tmp/nl_plain.json", "w"))
