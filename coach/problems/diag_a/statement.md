# A. Exact Calories

Time limit: 3 s · Memory limit: 256 MB

## Statement

Mira logs the energy of `n` consecutive meals; meal `i` has `a_i` calories
(`a_i >= 0`). A **diet window** is a non-empty contiguous block of meals.

Count how many diet windows have a total of exactly `k` calories.

## Input

The first line holds `t`, the number of test cases (`1 <= t <= 10^4`).

Each test case spans two lines:

- a line with `n` and `k`, separated by a space;
- a line with `n` integers `a_1 ... a_n`, separated by single spaces.

## Output

For each test case print exactly one line with a single integer: the number of
diet windows whose total is exactly `k`.

## Constraints

- `1 <= n <= 5 * 10^5`
- `0 <= k <= 5 * 10^18`
- `0 <= a_i <= 5 * 10^18`
- the sum of `n` over all test cases in one input does not exceed `5 * 10^5`

## Samples

### Sample 1

Input (`samples/1.in`)

```
1
5 3
1 2 3 0 3
```

Output (`samples/1.ans`)

```
5
```

The windows are `[1,2]`, `[3]`, `[3,0]`, `[0,3]` and `[3]` (the last meal).

### Sample 2

Input (`samples/2.in`)

```
1
4 0
0 0 5 0
```

Output (`samples/2.ans`)

```
4
```

### Sample 3

Input (`samples/3.in`)

```
1
4 1000000000000000000
1000000000000000000 0 1000000000000000000 1000000000000000000
```

Output (`samples/3.ans`)

```
5
```
