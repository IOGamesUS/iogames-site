#!/usr/bin/env python3
"""Assist puzzle generator.
A rink grid. The puck slides in the pushed direction until it hits the boards or a cone.
Teammates catch it: the puck stops on a teammate's square, and that pass counts.
The net only opens once every teammate has had a pass; sliding into the open net scores.
Thin ice cracks once the puck crosses it; crossing a cracked square sinks the puck (undo).

Cell codes: . ice, # cone, t thin ice, p teammate, G net, S start."""
import random, json, sys
from collections import deque

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}

def parse(rows):
    h, w = len(rows), len(rows[0])
    cones, thin, mates = set(), [], []
    start = net = None
    for r in range(h):
        for c in range(w):
            ch = rows[r][c]
            if ch == "#": cones.add((r, c))
            elif ch == "t": thin.append((r, c))
            elif ch == "p": mates.append((r, c))
            elif ch == "G": net = (r, c)
            elif ch == "S": start = (r, c)
    return h, w, cones, thin, mates, start, net

def slide(board, pos, got, cracked, d):
    """One push. Returns (pos, got, cracked, result) with result 'move', 'goal', 'sink' or None (no movement)."""
    h, w, cones, thin, mates, start, net = board
    tidx = {p: i for i, p in enumerate(thin)}
    midx = {p: i for i, p in enumerate(mates)}
    dr, dc = DIRS[d]
    r, c = pos
    moved = False
    while True:
        nr, nc = r + dr, c + dc
        if not (0 <= nr < h and 0 <= nc < w) or (nr, nc) in cones:
            break
        if (nr, nc) == net:
            if got == (1 << len(mates)) - 1:
                return net, got, cracked, "goal"
            break  # net closed: it acts like the boards
        if (nr, nc) in tidx:
            b = 1 << tidx[(nr, nc)]
            if cracked & b:
                return (nr, nc), got, cracked, "sink"
            cracked |= b
        r, c = nr, nc
        moved = True
        if (r, c) in midx and not got & (1 << midx[(r, c)]):
            got |= 1 << midx[(r, c)]
            break  # a teammate catches the pass
    if not moved:
        return pos, got, cracked, None
    return (r, c), got, cracked, "move"

def solve(board, limit=60):
    """Shortest list of pushes from the start to a goal, or None."""
    start = (board[5], 0, 0)
    prev = {start: None}
    q = deque([start])
    while q:
        s = q.popleft()
        for d in "UDLR":
            pos, got, cr, res = slide(board, *s, d)
            if res in (None, "sink"):
                continue
            if res == "goal":
                path = [d]
                while prev[s]:
                    s, dd = prev[s]
                    path.append(dd)
                return path[::-1]
            ns = (pos, got, cr)
            if ns not in prev:
                prev[ns] = (s, d)
                q.append(ns)
    return None

def make(rng, h, w, n_mates, n_cones, n_thin, min_moves, max_moves):
    for _ in range(20000):
        cells = [(r, c) for r in range(h) for c in range(w)]
        rng.shuffle(cells)
        k = 0
        start = cells[k]; k += 1
        net = cells[k]; k += 1
        mates = cells[k:k + n_mates]; k += n_mates
        cones = cells[k:k + n_cones]; k += n_cones
        thin = cells[k:k + n_thin]; k += n_thin
        if any(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for i, a in enumerate(mates) for b in mates[i + 1:]):
            continue  # teammates spread out, not standing shoulder to shoulder
        rows = [["."] * w for _ in range(h)]
        for (r, c) in cones: rows[r][c] = "#"
        for (r, c) in thin: rows[r][c] = "t"
        for (r, c) in mates: rows[r][c] = "p"
        rows[net[0]][net[1]] = "G"
        rows[start[0]][start[1]] = "S"
        rows = ["".join(r) for r in rows]
        board = parse(rows)
        sol = solve(board)
        if not sol or not (min_moves <= len(sol) <= max_moves):
            continue
        # thin ice has to matter: without cracking, the puzzle must have a shorter or different shortest path
        plain = parse([r.replace("t", ".") for r in rows])
        sol_plain = solve(plain)
        if n_thin and sol_plain and len(sol_plain) == len(sol) and sol_plain == sol:
            continue
        return {"rows": rows, "moves": len(sol), "solution": "".join(sol)}
    return None

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    for args in [(6, 6, 2, 4, 3, 6, 9), (7, 7, 3, 6, 5, 9, 13), (8, 8, 4, 8, 7, 12, 18)]:
        p = make(rng, *args)
        print(args, json.dumps(p) if p else None, flush=True)
