"""Hidden test generator. Usage: python3 gen.py SEED  (never shown to the contestant)."""
import random
import sys

KILLERS = ["anti-hash values", "many cases (sum n)", "all zeros with k = 0"]
HASH_PRIME = 2 ** 61 - 1  # CPython reduces int hashes modulo this prime: every multiple hashes to 0
N = 5 * 10 ** 5


def case(n, k, values):
    return f"{n} {k}\n{' '.join(map(str, values))}\n"


def main(seed):
    rnd = random.Random(seed)
    tier, killer = seed % 5, (seed - 4) // 5
    if tier == 1:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            n = rnd.randint(1, 8)
            cases.append(case(n, rnd.randint(0, 10), [rnd.randint(0, 6) for _ in range(n)]))
    elif tier == 2:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            n = rnd.randint(50, 200)
            cases.append(case(n, rnd.randint(0, 30), [rnd.randint(0, 20) for _ in range(n)]))
    elif tier == 3:
        cases = [case(N, rnd.randint(0, 10 ** 9), [rnd.randint(0, 10 ** 9) for _ in range(N)])]
    elif killer == 0:
        cases = [case(N, HASH_PRIME, [rnd.choice([HASH_PRIME, 2 * HASH_PRIME]) for _ in range(N)])]
    elif killer == 1:
        cases = [case(50, rnd.randint(0, 2000), [rnd.randint(0, 1000) for _ in range(50)]) for _ in range(10 ** 4)]
    else:
        cases = [case(N, 0, [0] * N)]
    return f"{len(cases)}\n" + "".join(cases)


if __name__ == "__main__":
    sys.stdout.write(main(int(sys.argv[1])))
