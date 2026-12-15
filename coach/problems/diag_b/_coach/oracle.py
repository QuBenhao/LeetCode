"""Hidden oracle: O(n^2) brute force for small n, binary search on the answer up to n = 3000,
then a two-pointer sweep written with plain lists."""
import sys
from collections import deque


def brute(a, d):
    best = 0
    for i in range(len(a)):
        mx = mn = a[i]
        for j in range(i, len(a)):
            mx = max(mx, a[j])
            mn = min(mn, a[j])
            if mx - mn > d:
                break
            best = max(best, j - i + 1)
    return best


def valid(a, d, length):
    hi, lo = deque(), deque()
    for r, x in enumerate(a):
        while hi and a[hi[-1]] <= x:
            hi.pop()
        hi.append(r)
        while lo and a[lo[-1]] >= x:
            lo.pop()
        lo.append(r)
        if r >= length - 1:
            if r - length >= 0:
                if hi[0] == r - length:
                    hi.popleft()
                if lo[0] == r - length:
                    lo.popleft()
            if a[hi[0]] - a[lo[0]] <= d:
                return True
    return False


def by_search(a, d):
    low, high = 1, len(a)
    while low < high:
        mid = (low + high + 1) // 2
        if valid(a, d, mid):
            low = mid
        else:
            high = mid - 1
    return low


def by_sweep(a, d):
    best = left = 0
    hi_stack, lo_stack, hh, lh = [], [], 0, 0
    for r in range(len(a)):
        x = a[r]
        while len(hi_stack) > hh and a[hi_stack[-1]] <= x:
            hi_stack.pop()
        hi_stack.append(r)
        while len(lo_stack) > lh and a[lo_stack[-1]] >= x:
            lo_stack.pop()
        lo_stack.append(r)
        while a[hi_stack[hh]] - a[lo_stack[lh]] > d:
            if hi_stack[hh] == left:
                hh += 1
            if lo_stack[lh] == left:
                lh += 1
            left += 1
        best = max(best, r - left + 1)
    return best


def solve_one(a, d):
    if len(a) <= 200:
        return brute(a, d)
    return by_search(a, d) if len(a) <= 3000 else by_sweep(a, d)


def main():
    it = iter(sys.stdin.buffer.read().split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, d = int(next(it)), int(next(it))
        a = [int(next(it)) for _ in range(n)]
        out.append(solve_one(a, d))
    sys.stdout.write("\n".join(map(str, out)) + "\n")


if __name__ == "__main__":
    main()
