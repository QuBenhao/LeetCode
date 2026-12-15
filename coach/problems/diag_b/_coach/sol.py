"""Hidden intended solution: two pointers with monotonic deques, one pass per test case."""
import sys
from collections import deque


def solve(data):
    it = iter(data.split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, d = int(next(it)), int(next(it))
        a = [int(next(it)) for _ in range(n)]
        best = left = 0
        hi = deque()  # indices, readings decreasing: hi[0] is the maximum of the window
        lo = deque()  # indices, readings increasing: lo[0] is the minimum of the window
        for r, x in enumerate(a):
            while hi and a[hi[-1]] <= x:
                hi.pop()
            hi.append(r)
            while lo and a[lo[-1]] >= x:
                lo.pop()
            lo.append(r)
            while a[hi[0]] - a[lo[0]] > d:
                if hi[0] == left:
                    hi.popleft()
                if lo[0] == left:
                    lo.popleft()
                left += 1
            best = max(best, r - left + 1)
        out.append(best)
    return out


def main():
    sys.stdout.write("\n".join(map(str, solve(sys.stdin.buffer.read()))) + "\n")


if __name__ == "__main__":
    main()
