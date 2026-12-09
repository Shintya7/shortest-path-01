#!/usr/bin/env python3
"""Shortest Path Blitz: fast Dijkstra per distinct source, exact ints.

Graded mode: reads the single case file in /input, writes answers to
/output/<id>.out (standard input is closed; standard output is not read).
Local test mode: python3 main.py <infile> <outfile>.

Speed notes (all exact integer arithmetic, no floats anywhere):
- One Dijkstra per distinct source, early stop once that source's
  targets are all settled; repeated (s, t) pairs answered once.
- Flat per-node adjacency [v, w, v, w, ...]; index-stepped inner loop.
- One fresh dist list per source with a huge-int sentinel (2**62 is
  above any real distance: a path holds at most 24,999 edges of at
  most 10**12, so < 2.5e16), so the per-edge test is a single compare.
- Dial's bucket Dijkstra (circular list-stack buckets of size
  max_w + 1) when every weight is <= 2 (the many-ties tests);
  binary heap otherwise.
- s == t is 0; a source with no outgoing edges answers -1 for the rest.
"""
import heapq
import os
import sys

INF = 1 << 62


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
    maxw = 0
    for u, v, w in zip(nums[3:3 + 3 * m:3],
                       nums[4:3 + 3 * m:3],
                       nums[5:3 + 3 * m:3]):
        adj[u].extend((v, w))
        if w > maxw:
            maxw = w
    idx = 3 + 3 * m
    # Group queries by source, then by target (dedupe repeated pairs).
    by_src = {}
    for i in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    ans = [-1] * q
    if m == 0:
        # No edges: only s == t is reachable, at distance 0.
        for s, tmap in by_src.items():
            lst = tmap.get(s)
            if lst is not None:
                for i in lst:
                    ans[i] = 0
    else:
        use_dial = maxw <= 2
        heappush = heapq.heappush
        heappop = heapq.heappop
        for s, tmap in by_src.items():
            self_lst = tmap.get(s)
            if self_lst is not None:
                for i in self_lst:
                    ans[i] = 0
            if len(tmap) == 1 and self_lst is not None:
                continue  # only query is s == t
            if not adj[s]:
                continue  # isolated source: rest stay -1
            targets = set(tmap)
            nt = len(targets)
            dist = [INF] * n
            dist[s] = 0
            nset = 0
            if use_dial:
                nb = maxw + 1
                buckets = [[] for _ in range(nb)]
                buckets[0].append(s)
                pending = 1
                cur = 0
                bi = 0
                while pending and nset < nt:
                    b = buckets[bi]
                    while not b:
                        cur += 1
                        bi += 1
                        if bi == nb:
                            bi = 0
                        b = buckets[bi]
                    u = b.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue  # stale entry
                    if u in targets:
                        nset += 1
                    a = adj[u]
                    for j in range(0, len(a), 2):
                        w = a[j + 1]
                        nd = cur + w
                        v = a[j]
                        if nd < dist[v]:
                            dist[v] = nd
                            bj = bi + w
                            if bj >= nb:
                                bj -= nb
                            buckets[bj].append(v)
                            pending += 1
            else:
                heap = [(0, s)]
                while heap and nset < nt:
                    d, u = heappop(heap)
                    if d != dist[u]:
                        continue  # stale entry
                    if u in targets:
                        nset += 1
                    a = adj[u]
                    for j in range(0, len(a), 2):
                        nd = d + a[j + 1]
                        v = a[j]
                        if nd < dist[v]:
                            dist[v] = nd
                            heappush(heap, (nd, v))
            for t, ilist in tmap.items():
                if dist[t] != INF:
                    dv = dist[t]
                    for i in ilist:
                        ans[i] = dv
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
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
