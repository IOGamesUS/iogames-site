#!/usr/bin/env python3
"""Scales puzzle generator.
Each shape has a hidden whole-number weight. Some balanced scales are shown; the question scale asks how
many of one shape balance a given group. The scales are chosen so they pin down every weight up to scale
(one fewer independent scale than shapes), which makes the answer the same for every possible set of
weights. No shape's weight is ever shown, and no single scale answers the question by itself."""
import random, json, sys
from fractions import Fraction

def nullity_one(rows, k):
    """True if the homogeneous system rows . w = 0 has rank k-1 (weights fixed up to scale)."""
    m = [[Fraction(x) for x in r] for r in rows]
    rank = 0
    for col in range(k):
        piv = next((i for i in range(rank, len(m)) if m[i][col] != 0), None)
        if piv is None:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for i in range(len(m)):
            if i != rank and m[i][col] != 0:
                f = m[i][col] / m[rank][col]
                m[i] = [a - f * b for a, b in zip(m[i], m[rank])]
        rank += 1
    return rank == k - 1

def side(rng, k, max_items):
    s = [0] * k
    for _ in range(rng.randint(1, max_items)):
        s[rng.randrange(k)] += 1
    return s

def balance(rng, w, k, max_items, tries=400):
    for _ in range(tries):
        left = side(rng, k, max_items)
        target = sum(a * b for a, b in zip(left, w))
        # build a right side with the same total and no shape on both sides
        for _ in range(60):
            right = [0] * k; tot = 0
            order = [i for i in range(k) if left[i] == 0]
            if not order:
                break
            rng.shuffle(order)
            items = 0
            while tot < target and items < max_items + 2:
                i = rng.choice(order)
                if tot + w[i] > target:
                    order = [j for j in order if tot + w[j] <= target]
                    if not order:
                        break
                    continue
                right[i] += 1; tot += w[i]; items += 1
            if tot == target:
                return left, right
    return None

def make(rng, k, max_items, wmax):
    for _ in range(3000):
        w = rng.sample(range(1, wmax + 1), k)
        scales = []
        for _ in range(k - 1):
            b = balance(rng, w, k, max_items)
            if not b:
                break
            scales.append(b)
        if len(scales) != k - 1:
            continue
        rows = [[l - r for l, r in zip(L, R)] for L, R in scales]
        if not nullity_one(rows, k):
            continue
        unit = rng.randrange(k)
        q = side(rng, k, max_items)
        q[unit] = 0
        if not any(q):
            continue
        total = sum(a * b for a, b in zip(q, w))
        if total % w[unit] or total // w[unit] < 2 or total // w[unit] > 24:
            continue
        # the question must not already be one of the scales
        if any((L == q and sum(R) == R[unit]) or (R == q and sum(L) == L[unit]) for L, R in scales):
            continue
        return {"k": k, "scales": [[L, R] for L, R in scales], "q": q, "unit": unit, "answer": total // w[unit], "w": w}
    return None

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    for args in [(3, 3, 6), (4, 3, 8), (5, 4, 9)]:
        print(json.dumps(make(rng, *args)), flush=True)
