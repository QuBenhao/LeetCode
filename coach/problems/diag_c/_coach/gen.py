"""Hidden test generator. Usage: python3 gen.py SEED  (never shown to the contestant)."""
import random
import sys

KILLERS = ["recursion chain (conveyor row)", "long corridor", "many cases (sum n*m)", "serpentine"]
N = 4 * 10 ** 5


def field(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows) + "\n"


def random_field(rnd, n, m, walls=0.15, conveyors=0.25):
    if n == 1 and m == 1:
        n = 2  # a 1 x 1 field has no room for two distinct endpoints
    cells = [(r, c) for r in range(n) for c in range(m)]
    start, end = rnd.sample(cells, 2)  # reserved before the walls go up
    rows = []
    for _ in range(n):
        rows.append(["#" if rnd.random() < walls else rnd.choice(">v") if rnd.random() < conveyors else "."
                     for _ in range(m)])
    rows[start[0]][start[1]], rows[end[0]][end[1]] = "S", "E"
    return field(["".join(row) for row in rows])


def main(seed):
    rnd = random.Random(seed)
    tier, killer = seed % 5, (seed - 4) // 5
    if tier == 1:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            n, m = rnd.randint(1, 2), rnd.randint(1, 4)  # m == 1 included: a single column
            cases.append(random_field(rnd, n, m, walls=0.2, conveyors=0.3))
    elif tier == 2:
        cases = []
        for _ in range(rnd.randint(1, 3)):
            cases.append(random_field(rnd, rnd.randint(10, 30), rnd.randint(10, 30)))
    elif tier == 3:
        rows = [["#" if rnd.random() < 0.2 else rnd.choice(">v") if rnd.random() < 0.25 else "." for _ in range(800)]
                for _ in range(500)]
        rows[0][0], rows[499][799] = "S", "E"
        cases = [field(["".join(row) for row in rows])]
    elif killer == 0:
        cases = [field(["S" + ">" * (N - 2) + "E"])]
    elif killer == 1:
        cases = [field(["S" + "." * (N - 2) + "E"])]
    elif killer == 2:
        cases = [field(["S" + "".join(rnd.choice(".>v") for _ in range(38)) + "E"]) for _ in range(10 ** 4)]
    else:
        n, m = 1000, 400
        rows = []
        for r in range(n):
            if r % 2 == 0:
                rows.append(["."] * m)
            else:
                opening = m - 1 if (r // 2) % 2 == 0 else 0
                rows.append(["#" if c != opening else "." for c in range(m)])
        rows[0][0], rows[998][0] = "S", "E"
        cases = [field(["".join(row) for row in rows])]
    return f"{len(cases)}\n" + "".join(cases)


if __name__ == "__main__":
    sys.stdout.write(main(int(sys.argv[1])))
