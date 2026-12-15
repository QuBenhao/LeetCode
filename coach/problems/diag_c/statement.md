# C. Conveyor Field

Time limit: 3 s · Memory limit: 256 MB

## Statement

A field has `n` rows and `m` columns. Each cell is one of:

- `.` empty floor,
- `#` a wall you cannot enter,
- `>` a conveyor that pushes you one cell to the right,
- `v` a conveyor that pushes you one cell down,
- `S` the cell where you start (it is floor),
- `E` the exit (it is floor).

You begin on `S`. One **move** is the following:

1. Step onto an orthogonally adjacent cell (up, down, left or right) that is
   not a wall. The cell you step onto is your choice.
2. If you are now on a conveyor, it pushes you one cell in its direction. If
   that cell is outside the field or a wall, nothing happens and you stay
   where you are. Otherwise, if the cell you were pushed onto is itself a
   conveyor, it pushes you again, and so on, until you stand on a cell that
   either is not a conveyor or is a conveyor that cannot push you.

The whole chain of pushes counts as part of the same single move.

Find the minimum number of moves needed to stand on `E`, and the number of
distinct move sequences of that minimum length, modulo `1_000_000_007`.

Two sequences are distinct if the cells you *step onto* differ at some move.
The pushes of the conveyors are not choices, so they never make two sequences
distinct.

## Input

The first line holds `t`, the number of test cases (`1 <= t <= 10^4`).

Each test case starts with a line holding `n` and `m`. Then follow `n` lines,
each with exactly `m` characters, describing the field row by row.

## Output

For each test case print exactly one line with two integers separated by a
space: the minimum number of moves and the number of shortest move sequences
modulo `1_000_000_007`. If `E` cannot be reached, print `-1 0`.

## Constraints

- `1 <= n`, `1 <= m`, `n * m <= 4 * 10^5`
- the sum of `n * m` over all test cases in one input does not exceed `4 * 10^5`
- each field contains exactly one `S` and exactly one `E`

## Samples

### Sample 1

Input (`samples/1.in`)

```
1
1 3
S.E
```

Output (`samples/1.ans`)

```
2 1
```

### Sample 2

Input (`samples/2.in`)

```
1
2 4
S.>E
....
```

Output (`samples/2.ans`)

```
2 1
```

Step right onto `.`, then step right onto `>`; the conveyor pushes you onto `E`.
That is two moves. Going down first takes at least three.

### Sample 3

Input (`samples/3.in`)

```
2
2 3
S.>
v.E
1 3
S#E
```

Output (`samples/3.ans`)

```
3 3
-1 0
```

In the first field both conveyors push into the border, so they do not move you.
The three shortest sequences step onto `E` from above, from the left, or by first
stepping onto the `v` on the left (which leaves you in place).

### Sample 4

Input (`samples/4.in`)

```
1
1 5
S>>>E
```

Output (`samples/4.ans`)

```
1 1
```
