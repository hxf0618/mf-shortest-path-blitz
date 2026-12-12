"""Single-source shortest paths on a large sparse directed graph.

Reads the one case in /input/<id>.in and writes answers to
/output/<id>.out (falls back to stdin/stdout when /input is absent,
which only happens in local testing).

Speed choices, aimed at the graded shapes (up to 25k nodes, 60k edges,
50k queries, bounded total reach):
- one C-speed tokenisation pass: map(int, data.split());
- queries grouped by source, duplicate (s, t) pairs collapsed, and each
  search stops as soon as every distinct target of that source is settled;
- adjacency as lists of (v, w) tuples, self-loops dropped (weights are
  non-negative, so a self-loop can never improve a distance);
- heapq Dijkstra normally; when weights are tiny on average (sampled,
  then confirmed over all edges) a circular Dial bucket queue instead,
  which avoids heap pushes on tie-heavy small-weight graphs. If bucket
  scanning ever runs far ahead of settled work it converts the frontier
  to a heap and continues as plain Dijkstra;
- with many sources the distance array is reused and only touched nodes
  are reset, instead of allocating a fresh N-list per source.
Distances are exact Python ints throughout (answers can pass 2**53).
"""

from heapq import heapify, heappop, heappush
from os import listdir

INF = 1 << 62


def main():
    try:
        name = [x for x in listdir("/input") if x.endswith(".in")][0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        out_path = "/output/" + (name[:-3] + ".out" if name.endswith(".in")
                                  else name + ".out")
    except (FileNotFoundError, NotADirectoryError, IndexError):
        from sys import stdin
        data = stdin.buffer.read()
        out_path = None

    ints = list(map(int, data.split()))
    if not ints:
        result = ""
        if out_path is None:
            print(result, end="")
        else:
            with open(out_path, "w") as f:
                f.write(result)
        return

    n, m, q = ints[0], ints[1], ints[2]
    qoff = 3 + 3 * m
    sources = ints[qoff:qoff + 2 * q:2]
    targets_q = ints[qoff + 1:qoff + 2 * q:2]
    ans = ["-1"] * q

    if m == 0:
        ans = ["0" if s == t else "-1" for s, t in zip(sources, targets_q)]
    else:
        # Group query indices by source, collapsing duplicate targets.
        groups = {}
        for i, (s, t) in enumerate(zip(sources, targets_q)):
            if s == t:
                ans[i] = "0"
                continue
            g = groups.get(s)
            if g is None:
                groups[s] = {t: [i]}
            else:
                lst = g.get(t)
                if lst is None:
                    g[t] = [i]
                else:
                    lst.append(i)

        if groups:
            adj = [[] for _ in range(n)]
            weights = ints[5:qoff:3]
            [adj[u].append((v, w))
             for u, v, w in zip(ints[3:qoff:3], ints[4:qoff:3], weights)
             if u != v]
            del ints, sources, targets_q

            # Dial buckets only pay off for tiny weights and few sources
            # (bucket setup is per source). Sample first so the common
            # large-weight case pays almost nothing for the check.
            use_dial = False
            wmax = 0
            if len(groups) <= 32 and m >= 2000:
                sample = weights[::m // 2000 or 1]
                if max(sample) <= 64 and sum(sample) <= 4 * len(sample):
                    wmax = max(weights)
                    if wmax <= 64 and sum(weights) <= 4 * m:
                        use_dial = True
            del weights

            fresh = len(groups) <= 32
            dist = [INF] * n
            is_target = bytearray(n)
            pop = heappop
            push = heappush

            for s, targets in groups.items():
                for t in targets:
                    is_target[t] = 1
                remaining = len(targets)
                if fresh:
                    dist = [INF] * n
                    touched = None
                else:
                    touched = [s]
                dist[s] = 0
                heap = None

                if use_dial:
                    size = 1
                    while size <= wmax:
                        size <<= 1
                    mask = size - 1
                    buckets = [[] for _ in range(size)]
                    buckets[0].append(s)
                    queued = 1
                    cur = 0
                    empty = 0
                    while queued and remaining:
                        bucket = buckets[cur & mask]
                        if not bucket:
                            cur += 1
                            empty += 1
                            if empty > 8192:
                                # Distances are jumping too far for
                                # scanning; hand the frontier to a heap.
                                seen = set()
                                heap = []
                                for b in buckets:
                                    for u in b:
                                        if dist[u] > cur and u not in seen:
                                            seen.add(u)
                                            heap.append((dist[u], u))
                                heapify(heap)
                                break
                            continue
                        empty = 0
                        while bucket:
                            u = bucket.pop()
                            queued -= 1
                            if dist[u] != cur:
                                continue
                            if is_target[u]:
                                remaining -= 1
                                if not remaining:
                                    break
                            for v, w in adj[u]:
                                nd = cur + w
                                if nd < dist[v]:
                                    if touched is not None and dist[v] == INF:
                                        touched.append(v)
                                    dist[v] = nd
                                    buckets[nd & mask].append(v)
                                    queued += 1
                        cur += 1
                elif remaining:
                    heap = [(0, s)]

                if heap is not None:
                    while heap:
                        d, u = pop(heap)
                        if d != dist[u]:
                            continue
                        if is_target[u]:
                            remaining -= 1
                            if not remaining:
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                if touched is not None and dist[v] == INF:
                                    touched.append(v)
                                dist[v] = nd
                                push(heap, (nd, v))

                for t, idxs in targets.items():
                    d = dist[t]
                    a = "-1" if d == INF else str(d)
                    for i in idxs:
                        ans[i] = a
                    is_target[t] = 0
                if touched is not None:
                    for u in touched:
                        dist[u] = INF

    result = "\n".join(ans)
    if result:
        result += "\n"
    if out_path is None:
        from sys import stdout
        stdout.write(result)
    else:
        with open(out_path, "w") as f:
            f.write(result)


if __name__ == "__main__":
    main()
