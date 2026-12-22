#!/usr/bin/env python3
"""Floginim puzzle generator ("mini golf" backwards: you build the hole, the ball plays itself).

The tee always fires the same putt: a fixed direction and power. The player places a tray of pieces
on the grass so the putt rolls into the cup. Puzzles are kept only if exactly one placement sinks it.

Rules (the game's JS uses the same ones):
- Each tick the ball tries to roll one square. Rolling costs 1 power. At 0 power it stops (short).
- Walls (#) and the edge bounce it straight back: it stays put that tick and loses 1 power.
  If it bounces back onto a bumper or booster, that piece turns it again.
- Gates (w, m) block their square on alternate ticks: w (the odd gate) is open on odd ticks, m (the even gate) on even ticks.
  Rolling into a shut gate bounces like a wall. An open gate is grass.
- Water (~): the ball is lost. Sand (:): costs 3 more power (so the ball often stops in it).
- Cup (O): drops in if the ball arrives with LIP power or less left; faster than that it lips out and keeps rolling.
- Bumpers turn the ball 90 degrees: "/" and "\\" (pieces), F and B (fixed "/" and "\\" on the course).
- Boosters (^ v < >, pieces) send the ball in their arrow's direction and add BOOST power.
- Ramps (A Y Q P = facing up, down, left, right; pieces): a ball rolling the way the ramp faces leaves it flying
  and lands two squares on (1 tick), clearing whatever is between. From any other direction a ramp is flat ground.
  If the landing square is a wall or off the course, it bounces back like a wall.
Cell codes: . grass, S tee, O cup, # wall, ~ water, : sand, w/m windmill, F/B fixed bumpers."""
import random, json, sys

LIP, BOOST, MAXT = 4, 4, 160
D = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
ARROW = {"^": (0, -1), "v": (0, 1), "<": (-1, 0), ">": (1, 0)}
RAMP = {"A": (0, -1), "Y": (0, 1), "Q": (-1, 0), "P": (1, 0)}  # ramps facing up, down, left, right

def sim(rows, tee, d, power, pieces):
    """pieces: {(x, y): code}. Returns (result, visits, path). result: sunk/water/short/loop.
    visits: list of (tick, (x, y)) squares entered by rolling or landing. path: list of (x, y, event) per tick."""
    H, W = len(rows), len(rows[0])
    x, y = tee; dx, dy = d; t = 0; p = power
    visits = []; path = [(x, y, "start")]
    def cell(cx, cy):
        if not (0 <= cx < W and 0 <= cy < H): return "#"
        return pieces.get((cx, cy)) or rows[cy][cx]
    def blocked(c, tick):
        return c == "#" or (c == "w" and tick % 2 == 0) or (c == "m" and tick % 2 == 1)
    while t < MAXT:
        here = cell(x, y)
        jump = here in RAMP and RAMP[here] == (dx, dy)
        step = 2 if jump else 1
        nx, ny = x + dx * step, y + dy * step
        t += 1
        c = cell(nx, ny)
        if blocked(c, t):
            dx, dy = -dx, -dy; p -= 1
            # bouncing back onto a piece hits that piece again
            if here in ("/", "F"): dx, dy = -dy, -dx
            elif here in ("\\", "B"): dx, dy = dy, dx
            elif here in ARROW: dx, dy = ARROW[here]; p += BOOST
            path.append((x, y, "bounce"))
            if p <= 0: return "short", visits, path
            continue
        x, y = nx, ny; p -= 1
        visits.append((t, (x, y)))
        ev = "jump" if jump else "roll"
        if c == "~": path.append((x, y, "water")); return "water", visits, path
        if c == ":": p -= 3
        if c == "O":
            if p <= LIP: path.append((x, y, "sunk")); return "sunk", visits, path
            ev = "lip"
        if c in ("/", "F"): dx, dy = -dy, -dx
        elif c in ("\\", "B"): dx, dy = dy, dx
        elif c in ARROW: dx, dy = ARROW[c]; p += BOOST
        path.append((x, y, ev))
        if p <= 0: return "short", visits, path
    return "loop", visits, path

def solutions(rows, tee, d, power, tray, cap=3):
    """Every placement (using any part of the tray) that sinks the putt, up to cap.
    Pieces are tried only on grass the ball actually reaches, in the order it reaches them."""
    found = []
    def rec(placed, left, after):
        if len(found) >= cap: return
        res, visits, _ = sim(rows, tee, d, power, placed)
        if res == "sunk": found.append(dict(placed))
        if not left: return
        seen = set()
        for t, sq in visits:
            if t <= after or sq in seen or sq in placed: continue
            seen.add(sq)
            if rows[sq[1]][sq[0]] != ".": continue
            for code in sorted(set(left)):
                l2 = list(left); l2.remove(code)
                placed[sq] = code
                rec(placed, l2, t)
                del placed[sq]
                if len(found) >= cap: return
    rec({}, list(tray), 0)
    return found

def make(rng, W, H, k, opts):
    """One random course; returns a puzzle dict or None."""
    g = [["."] * W for _ in range(H)]
    tx = rng.randrange(W); tee = (tx, H - 1); g[H - 1][tx] = "S"
    d = "U"
    cx, cy = rng.randrange(W), rng.randrange(0, H // 2)
    g[cy][cx] = "O"
    def free():
        for _ in range(50):
            x, y = rng.randrange(W), rng.randrange(H)
            if g[y][x] == "." and (x, y) != (tx, H - 2): return x, y
        return None
    for _ in range(rng.randint(*opts["walls"])):
        s = free()
        if not s: continue
        x, y = s; ln = rng.randint(1, 3); hz = rng.random() < .5
        for i in range(ln):
            xx, yy = (x + i, y) if hz else (x, y + i)
            if 0 <= xx < W and 0 <= yy < H and g[yy][xx] == ".": g[yy][xx] = "#"
    for code, key in (("~", "water"), (":", "sand"), ("F", "fixed"), ("B", "fixed")):
        for _ in range(rng.randint(*opts[key])):
            s = free()
            if s:
                x, y = s; g[y][x] = code
                if code in "~:" and rng.random() < .5:
                    xx = x + 1
                    if xx < W and g[y][xx] == ".": g[y][xx] = code
    for _ in range(rng.randint(*opts["mills"])):
        s = free()
        if s: g[s[1]][s[0]] = rng.choice("wm")
    rows = ["".join(r) for r in g]
    tray = [rng.choice(list(RAMP)) if c == "R*" else c for c in (rng.choice(opts["pieces"]) for _ in range(k))]
    power = rng.randint(*opts["power"])
    if sim(rows, tee, D[d], power, {})[0] == "sunk": return None
    sols = solutions(rows, tee, D[d], power, tray)
    if len(sols) != 1 or len(sols[0]) != k: return None
    sol = sols[0]
    res, visits, path = sim(rows, tee, D[d], power, sol)
    # interesting: the ball should travel a decent way, and hit each feature the course offers
    if len(path) < opts["minlen"]: return None
    entered = [sq for _, sq in visits]
    if any(entered.count(sq) > 1 for sq in sol): return None
    for i in range(1, len(path)):
        if path[i][2] == "jump":
            mid = ((path[i - 1][0] + path[i][0]) // 2, (path[i - 1][1] + path[i][1]) // 2)
            if mid in sol: return None
    touched = {rows[y][x] for _, (x, y) in visits if 0 <= y < H}
    if opts.get("need_mill") and not (touched & set("wm")): return None
    if opts.get("need_fixed") and not (touched & set("FB")): return None
    if opts.get("need_sand") and ":" not in touched: return None
    if opts.get("need_jump") and not any(e == "jump" for _, _, e in path): return None
    if opts.get("need_bounce") and not any(e == "bounce" for _, _, e in path): return None
    return {"rows": rows, "tee": list(tee), "dir": d, "power": power, "tray": sorted(tray),
            "sol": [[x, y, c] for (x, y), c in sorted(sol.items(), key=lambda kv: kv[0][::-1])], "ticks": len(path) - 1}

LEVELS = [
    dict(k=2, pieces=["/", "\\"], walls=(1, 3), water=(1, 2), sand=(0, 1), fixed=(0, 0), mills=(0, 0), power=(9, 13), minlen=9),
    dict(k=3, pieces=["/", "\\", "^", ">", "<"], walls=(2, 4), water=(1, 3), sand=(0, 1), fixed=(0, 1), mills=(0, 0), power=(9, 13), minlen=12),
    dict(k=3, pieces=["/", "\\", "R*"], walls=(2, 4), water=(2, 4), sand=(0, 1), fixed=(0, 1), mills=(1, 2), power=(10, 14), minlen=12, need_mill=True, need_jump=True),
    dict(k=4, pieces=["/", "\\", "R*", ">", "<", "^"], walls=(2, 5), water=(2, 4), sand=(1, 2), fixed=(0, 1), mills=(0, 1), power=(11, 16), minlen=15, need_jump=True),
    dict(k=4, pieces=["/", "\\", "R*", ">", "<", "^", "v"], walls=(3, 5), water=(2, 4), sand=(1, 2), fixed=(1, 2), mills=(1, 2), power=(12, 17), minlen=16, need_mill=True, need_fixed=True),
]

# difficulty by puzzle number: a gentle first week, then a mix of the harder levels
SCHEDULE = [0, 1, 1, 2, 2, 3, 4] + [1, 2, 3, 2, 4, 3, 4] * 4

if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    sched = SCHEDULE[:count] if count > 5 else list(range(5))
    rng = random.Random(seed)
    out, seen = [], set()
    for i, li in enumerate(sched):
        lv = LEVELS[li]; tries = 0
        while True:
            tries += 1
            p = make(rng, 7, 9, lv["k"], lv)
            if p and tuple(p["rows"]) not in seen: break
        seen.add(tuple(p["rows"]))
        p["id"] = i + 1; p["level"] = li + 1
        out.append(p)
        print(f"#{i+1}: level {li+1}, {tries} tries, power {p['power']}, tray {''.join(p['tray'])}, ticks {p['ticks']}", file=sys.stderr)
    json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "puzzles.json", "w"))
