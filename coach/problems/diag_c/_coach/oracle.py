"""Hidden oracle: landing cells by direct simulation with a memo, BFS over dict states;
exhaustive simple-path enumeration for tiny fields."""
import sys
from collections import deque

MOD = 10 ** 9 + 7
ARROW = {62: (0, 1), 118: (1, 0)}


def follow(g, n, m, i):
    """Walk the conveyor chain from cell i with no memo (used by the brute force)."""
    while True:
        r, c = divmod(i, m)
        step = ARROW.get(g[r][c])
        if step is None:
            return i
        rr, cc = r + step[0], c + step[1]
        if rr >= n or cc >= m or g[rr][cc] == 35:
            return i
        i = rr * m + cc


def landing(g, n, m, memo, i):
    path = []
    while i not in memo:
        path.append(i)
        r, c = divmod(i, m)
        step = ARROW.get(g[r][c])
        if step is None:
            memo[i] = i
            break
        rr, cc = r + step[0], c + step[1]
        if rr >= n or cc >= m or g[rr][cc] == 35:
            memo[i] = i
            break
        i = rr * m + cc
    result = memo[i]
    for cell in path:
        memo[cell] = result
    return result


def ends(g, n, m):
    start = end = None
    for r in range(n):
        for c in range(m):
            if g[r][c] == 83:
                start = (r, c)
            elif g[r][c] == 69:
                end = (r, c)
    return start, end


def brute(g, n, m):
    start, end = ends(g, n, m)
    best = [-1, 0]
    seen = {start}

    def walk(pos, length):
        if pos == end:
            if best[0] < 0 or length < best[0]:
                best[0], best[1] = length, 1
            elif length == best[0]:
                best[1] += 1
            return
        if best[0] >= 0 and length >= best[0]:
            return
        r, c = pos
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= rr < n and 0 <= cc < m and g[rr][cc] != 35:
                w = divmod(follow(g, n, m, rr * m + cc), m)
                if w not in seen:
                    seen.add(w)
                    walk(w, length + 1)
                    seen.remove(w)

    walk(start, 0)
    return best


def by_bfs(g, n, m):
    start, end = ends(g, n, m)
    memo = {}
    dist = {start: 0}
    cnt = {start: 1}
    queue = deque([start])
    while queue:
        pos = queue.popleft()
        r, c = pos
        step = dist[pos] + 1
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if not (0 <= rr < n and 0 <= cc < m) or g[rr][cc] == 35:
                continue
            w = divmod(landing(g, n, m, memo, rr * m + cc), m)
            if w not in dist:
                dist[w], cnt[w] = step, cnt[pos]
                queue.append(w)
            elif dist[w] == step:
                cnt[w] = (cnt[w] + cnt[pos]) % MOD
    return (dist[end], cnt[end]) if end in dist else (-1, 0)


def main():
    it = iter(sys.stdin.buffer.read().split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, m = int(next(it)), int(next(it))
        g = [next(it) for _ in range(n)]
        dist, count = brute(g, n, m) if n * m <= 9 else by_bfs(g, n, m)
        out.append(f"{dist} {count}")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
