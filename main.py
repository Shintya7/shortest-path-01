#!/usr/bin/env python3
"""Shortest Path Blitz scaffold: Dijkstra per distinct source, exact ints.

Graded mode: reads the single case file in /input, writes answers to
/output/<id>.out (standard input is closed; standard output is not read).
Local test mode: python3 main.py <infile> <outfile>.
"""
import heapq
import os
import sys


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        with open(out_path, "w") as f:
            f.write("")
        return
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    idx = 3
    for _ in range(m):
        u, v, w = nums[idx], nums[idx + 1], nums[idx + 2]
        idx += 3
        adj[u].append((v, w))
    queries = []
    for _ in range(q):
        s, t = nums[idx], nums[idx + 1]
        idx += 2
        queries.append((s, t))
    ans = [-1] * q
    by_src = {}
    for i, (s, t) in enumerate(queries):
        by_src.setdefault(s, []).append((t, i))
    INF = float("inf")  # sentinel for "unreached" only; never written out
    for s, qlist in by_src.items():
        targets = {t for t, _ in qlist}
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        settled = set()
        while heap and len(settled) < len(targets):
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            if u in targets:
                settled.add(u)
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        for t, i in qlist:
            if dist[t] != INF:
                ans[i] = dist[t]
    with open(out_path, "w") as f:
        f.write("\n".join(str(a) for a in ans))
        if ans:
            f.write("\n")


def main():
    if len(sys.argv) == 3:
        solve(sys.argv[1], sys.argv[2])
        return
    in_dir = "/input"
    out_dir = "/output"
    names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    if not names:
        return
    name = names[0]
    case_id = name[:-3]
    os.makedirs(out_dir, exist_ok=True)
    solve(os.path.join(in_dir, name), os.path.join(out_dir, case_id + ".out"))


if __name__ == "__main__":
    main()
