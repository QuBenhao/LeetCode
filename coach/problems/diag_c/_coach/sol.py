"""Hidden intended solution: landing cells by an iterative bottom-up pass, then BFS with a count array."""
import sys
from collections import deque

MOD = 10 ** 9 + 7
WALL, RIGHT, DOWN, START, EXIT = 35, 62, 118, 83, 69


def solve(data):
    it = iter(data.split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, m = int(next(it)), int(next(it))
        g = [next(it) for _ in range(n)]
        nm = n * m
        # landing[i]: where you end up after stepping onto cell i (conveyors only push right/down)
        landing = list(range(nm))
        for r in range(n - 1, -1, -1):
            row = g[r]
            base = r * m
            for c in range(m - 1, -1, -1):
                ch = row[c]
                if ch == RIGHT:
                    if c + 1 < m and row[c + 1] != WALL:
                        landing[base + c] = landing[base + c + 1]
                elif ch == DOWN:
                    if r + 1 < n and g[r + 1][c] != WALL:
                        landing[base + c] = landing[base + m + c]
        start = end = -1
        for r, row in enumerate(g):
            c = row.find(START)
            if c >= 0:
                start = r * m + c
            c = row.find(EXIT)
            if c >= 0:
                end = r * m + c
        dist = [-1] * nm
        cnt = [0] * nm
        dist[start], cnt[start] = 0, 1
        queue = deque([start])
        while queue:
            u = queue.popleft()
            r, c = divmod(u, m)
            du, cu = dist[u] + 1, cnt[u]
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                rr, cc = r + dr, c + dc
                if not 0 <= rr < n or not 0 <= cc < m or g[rr][cc] == WALL:
                    continue
                w = landing[rr * m + cc]
                if dist[w] < 0:
                    dist[w], cnt[w] = du, cu
                    queue.append(w)
                elif dist[w] == du:
                    cnt[w] = (cnt[w] + cu) % MOD
        out.append(f"{dist[end]} {cnt[end]}" if dist[end] >= 0 else "-1 0")
    return out


def main():
    sys.stdout.write("\n".join(solve(sys.stdin.buffer.read())) + "\n")


if __name__ == "__main__":
    main()
