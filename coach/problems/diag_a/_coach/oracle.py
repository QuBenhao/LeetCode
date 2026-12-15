"""Hidden oracle: O(n^2) brute force for small n, bisect on sorted prefix sums otherwise."""
import sys
from bisect import bisect_left, bisect_right


def brute(a, k):
    total = 0
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            total += s == k
    return total


def fast(a, k):
    p = [0]
    for x in a:
        p.append(p[-1] + x)
    p.sort()
    total = sum(bisect_right(p, x - k) - bisect_left(p, x - k) for x in p)
    return (total - len(p)) // 2 if k == 0 else total


def main():
    it = iter(sys.stdin.buffer.read().split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, k = int(next(it)), int(next(it))
        a = [int(next(it)) for _ in range(n)]
        out.append(brute(a, k) if n <= 200 else fast(a, k))
    sys.stdout.write("\n".join(map(str, out)) + "\n")


if __name__ == "__main__":
    main()
