#!/usr/bin/env python3
"""Shortest-path solver for the make.fun Shortest Path Blitz bounty.

Reads one case from /input/<id>.in, writes one answer per query to
/output/<id>.out.  Queries are grouped by source; Dijkstra (binary heap,
exact Python ints) runs once per distinct source and stops as soon as every
target of that source is settled.  Repeated query pairs are answered once.
Standard library only, no network.
"""

import os
from heapq import heappop, heappush


def main():
    # In the grading sandbox the case is mounted at /input and answers go
    # to /output; the process driver instead names those directories with
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        data = f.read().split()
    nums = list(map(int, data))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Answers, default -1 (unreachable).
    ans = [-1] * q

    # Adjacency: node -> list of (neighbour, weight).
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group queries by source: source -> {target: [query indices]}.
    # s == t answers 0 straight away (empty path).
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s == t:
            ans[qi] = 0
        else:
            tgt = by_src.get(s)
            if tgt is None:
                by_src[s] = {t: [qi]}
            else:
                lst = tgt.get(t)
                if lst is None:
                    tgt[t] = [qi]
                else:
                    lst.append(qi)

    if by_src:
        if m == 0:
            # No edges: every non-trivial query is unreachable (-1 already).
            pass
        else:

            # Reused distance / visited-stamp arrays: no O(N) allocation
            # per source (matters when there are hundreds of sources).
            dist = [0] * n
            seen = [0] * n
            mark = 0
            hpop = heappop
            hpush = heappush

            for s, targets in by_src.items():
                mark += 1
                dist[s] = 0
                seen[s] = mark
                heap = [(0, s)]
                remaining = len(targets)
                while heap:
                    d, u = hpop(heap)
                    if d != dist[u]:
                        continue
                    lst = targets.get(u)
                    if lst is not None:
                        for qi in lst:
                            ans[qi] = d
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if seen[v] != mark or nd < dist[v]:
                            seen[v] = mark
                            dist[v] = nd
                            hpush(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, names[0][:-3] + ".out")
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
