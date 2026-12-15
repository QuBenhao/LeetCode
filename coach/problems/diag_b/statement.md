# B. Calm Stretch

Time limit: 3 s · Memory limit: 256 MB

## Statement

A wind sensor records `a_i` during second `i` (`1 <= i <= n`). A **stretch** is a
contiguous block of seconds `[l, r]`. The stretch is **calm** when the difference
between its highest and lowest reading is at most `d`:

```
max(a_l ... a_r) - min(a_l ... a_r) <= d
```

Find the length of the longest calm stretch.

## Input

The first line holds `t`, the number of test cases (`1 <= t <= 10^4`).

Each test case spans two lines:

- a line with `n` and `d`, separated by a space;
- a line with `n` integers `a_1 ... a_n`, separated by single spaces.

## Output

For each test case print exactly one line with a single integer: the maximal
length of a calm stretch. A single second is always calm.

## Constraints

- `1 <= n <= 5 * 10^5`
- `0 <= d <= 10^9`
- `0 <= a_i <= 10^9`
- the sum of `n` over all test cases in one input does not exceed `5 * 10^5`

## Samples

### Sample 1

Input (`samples/1.in`)

```
1
8 2
1 3 1 2 4 8 6 5
```

Output (`samples/1.ans`)

```
4
```

`[1 3 1 2]` has max 3 and min 1. No stretch of length 5 is calm.

### Sample 2

Input (`samples/2.in`)

```
1
5 0
7 7 7 7 7
```

Output (`samples/2.ans`)

```
5
```

### Sample 3

Input (`samples/3.in`)

```
2
6 3
10 1 2 3 9 5
1 0
1000000000
```

Output (`samples/3.ans`)

```
3
1
```
