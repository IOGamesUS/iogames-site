#!/usr/bin/env python3
"""Next in Line puzzle generator.
Three frames of a small pixel grid. Each colored shape in the grid follows its own rule every step:
it slides (up, down, left, right or diagonally, one square), turns a quarter or half turn about its own
center, or flips; and its color may step through gold, red, teal. The player draws frame four.

A puzzle is kept only if every combination of rules from that same list that explains frames 1 to 3
predicts exactly the same frame 4, so the answer is never a matter of opinion."""
import random, json, sys, itertools

COLORS = 3  # 1 gold, 2 red, 3 teal (0 is empty)

def norm(cells):
    mr = min(r for r, c in cells); mc = min(c for r, c in cells)
    return frozenset((r - mr, c - mc) for r, c in cells)

def transforms():
    """(name, function(cells) -> cells). Turns and flips happen in place, keeping the shape centered."""
    out = [("stay", lambda s: s)]
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        out.append((f"move{dr},{dc}", (lambda dr, dc: lambda s: frozenset((r + dr, c + dc) for r, c in s))(dr, dc)))
    def about_center(f):
        """Turn or flip the shape in place: keep its bounding box centered where it was (rounded down)."""
        def g(s):
            pts = [f(r, c) for r, c in s]
            mr = min(p[0] for p in pts); mc = min(p[1] for p in pts)
            pts = [(r - mr, c - mc) for r, c in pts]
            r0 = min(r for r, c in s); c0 = min(c for r, c in s)
            h0 = max(r for r, c in s) - r0; w0 = max(c for r, c in s) - c0
            h1 = max(r for r, c in pts); w1 = max(c for r, c in pts)
            dr = r0 + (h0 - h1) // 2; dc = c0 + (w0 - w1) // 2
            return frozenset((r + dr, c + dc) for r, c in pts)
        return g
    out.append(("rotcw", about_center(lambda y, x: (x, -y))))
    out.append(("rotccw", about_center(lambda y, x: (-x, y))))
    out.append(("rot180", about_center(lambda y, x: (-y, -x))))
    out.append(("flipH", about_center(lambda y, x: (y, -x))))
    out.append(("flipV", about_center(lambda y, x: (-y, x))))
    return out

T = transforms()

def run(cells, color, t, cstep, n, steps=4):
    """Frames of one shape: list of (cells, color) or None if it leaves the grid or a turn lands off-grid."""
    seq = []
    cur, col = cells, color
    for k in range(steps):
        if cur is None or any(not (0 <= r < n and 0 <= c < n) for r, c in cur):
            return None
        seq.append((cur, col))
        cur = t(cur)
        col = (col - 1 + cstep) % COLORS + 1
    return seq

def render(n, shapes_frames, k):
    g = [0] * (n * n)
    for fr in shapes_frames:
        cells, col = fr[k]
        for r, c in cells:
            if g[r * n + c]:
                return None  # shapes may not overlap
            g[r * n + c] = col
    return tuple(g)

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

def predictions(n, frames):
    """All frame-4 predictions from rule combinations that reproduce frames 1-3 exactly."""
    comps = components(n, frames[0])
    per = []
    for cells, col in comps:
        opts = []
        for name, t in T:
            for cs in range(COLORS):
                seq = run(cells, col, t, cs, n)
                if not seq:
                    continue
                ok = True
                for k in (1, 2):
                    sc, scol = seq[k]
                    if any(frames[k][r * n + c] != scol for r, c in sc):
                        ok = False; break
                if ok:
                    opts.append(seq)
        if not opts:
            return set()
        per.append(opts)
    preds = set()
    for combo in itertools.product(*per):
        if all(render(n, combo, k) == frames[k] for k in (1, 2)):
            f4 = render(n, combo, 3)
            if f4 is not None:
                preds.add(f4)
        if len(preds) > 1:
            break
    return preds

SHAPES = [
    [(0, 0), (0, 1)], [(0, 0), (1, 0), (1, 1)], [(0, 0), (0, 1), (0, 2)], [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 0), (0, 1), (1, 1)], [(0, 1), (1, 0), (1, 1), (1, 2)], [(0, 0), (1, 1)], [(0, 0), (0, 1), (1, 0), (2, 0)],
    [(0, 0), (1, 0), (1, 1), (2, 1)], [(0, 0)], [(0, 0), (0, 2), (1, 1)], [(0, 0), (0, 1), (1, 0)],
]

def make(rng, n, nshapes, allow_turn, allow_color, min_size=1):
    for _ in range(20000):
        shapes = []
        used_cols = set()
        for s in range(nshapes):
            base = rng.choice([s for s in SHAPES if len(s) >= min_size])
            r0 = rng.randint(0, n - 1); c0 = rng.randint(0, n - 1)
            cells = frozenset((r + r0, c + c0) for r, c in base)
            col = rng.choice([c for c in (1, 2, 3) if c not in used_cols] or [1])
            used_cols.add(col)
            pool = [t for t in T if t[0] != "stay"]
            if not allow_turn:
                pool = [t for t in pool if t[0].startswith("move")]
            name, t = rng.choice(pool)
            cs = rng.choice([0, 1, 2]) if allow_color and rng.random() < 0.5 else 0
            seq = run(cells, col, t, cs, n)
            if not seq or seq[0] == seq[1]:
                break  # every shape must visibly change each step
            shapes.append((seq, name, cs))
        if len(shapes) != nshapes:
            continue
        if allow_turn and not any(not nm.startswith("move") for _, nm, _ in shapes):
            continue  # harder days use at least one turn or flip
        if allow_color and not any(c for _, _, c in shapes):
            continue  # and at least one color change
        shapes = [s for s, _, _ in shapes]
        frames = [render(n, shapes, k) for k in range(4)]
        if None in frames or len(set(frames)) < 4:
            continue
        # shapes must not touch each other in frame 1, so each is read as one piece
        if len(components(n, frames[0])) != nshapes:
            continue
        preds = predictions(n, frames[:3])
        if preds == {frames[3]}:
            return {"n": n, "frames": [list(f) for f in frames]}
    return None

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    for args in [(5, 1, False, False), (5, 2, True, False), (6, 2, True, True), (6, 3, True, True)]:
        p = make(rng, *args)
        print(args, "ok" if p else "none", flush=True)
