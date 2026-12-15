"""Hidden test generator. Usage: python3 gen.py SEED  (never shown to the contestant)."""
import random
import sys

KILLERS = ["sorted ascending", "constant array with d = 0", "many cases (sum n)", "alternating extremes"]
N = 5 * 10 ** 5


def case(n, d, values):
    return f"{n} {d}\n{' '.join(map(str, values))}\n"


def main(seed):
    rnd = random.Random(seed)
    tier, killer = seed % 5, (seed - 4) // 5
    if tier == 1:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            n = rnd.randint(1, 8)
            cases.append(case(n, rnd.randint(0, 6), [rnd.randint(0, 6) for _ in range(n)]))
    elif tier == 2:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            n = rnd.randint(50, 200)
            cases.append(case(n, rnd.randint(0, 10), [rnd.randint(0, 20) for _ in range(n)]))
    elif tier == 3:
        cases = [case(N, rnd.randint(0, 10 ** 8), [rnd.randint(0, 10 ** 9) for _ in range(N)])]
    elif killer == 0:
        cases = [case(N, 10, sorted(rnd.randint(0, 10 ** 9) for _ in range(N)))]
    elif killer == 1:
        cases = [case(N, 0, [7] * N)]
    elif killer == 2:
        cases = [case(50, rnd.randint(0, 50), [rnd.randint(0, 100) for _ in range(50)]) for _ in range(10 ** 4)]
    else:
        cases = [case(N, rnd.choice([0, 10 ** 9]), [0 if i % 2 else 10 ** 9 for i in range(N)])]
    return f"{len(cases)}\n" + "".join(cases)


if __name__ == "__main__":
    sys.stdout.write(main(int(sys.argv[1])))
