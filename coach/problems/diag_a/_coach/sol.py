"""Hidden intended solution: sorted prefix sums + two pointers (hash-table free)."""
import sys


def solve(data):
    it = iter(data.split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n, k = int(next(it)), int(next(it))
        p = [0]
        acc = 0
        for _ in range(n):
            acc += int(next(it))
            p.append(acc)
        p.sort()
        ans = 0
        if k == 0:
            i = 0
            while i <= n:
                j = i
                while j <= n and p[j] == p[i]:
                    j += 1
                ans += (j - i) * (j - i - 1) // 2
                i = j
        else:
            lo = hi = 0
            for x in p:
                v = x - k
                while lo <= n and p[lo] < v:
                    lo += 1
                if hi < lo:
                    hi = lo
                while hi <= n and p[hi] == v:
                    hi += 1
                ans += hi - lo
        out.append(ans)
    return out


def main():
    sys.stdout.write("\n".join(map(str, solve(sys.stdin.buffer.read()))) + "\n")


if __name__ == "__main__":
    main()
