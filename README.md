# metric-balls-max

Exact constructions and checks for the maximum number of distinct balls in a finite
metric space, following

> Evgeniy Petrov and Igor Potapov, *On the maximum number of balls in finite metric
> spaces*, [arXiv:2612.38716v1](https://arxiv.org/abs/2612.38716v1) [math.CO],
> 23 December 2026.

This is an independent implementation. It is not affiliated with or endorsed by the
authors of the paper.

## Results implemented

Balls are counted as subsets: different centres and radii may give the same ball.
Let b_n be the maximum number of distinct balls in an n-point metric space.

- **Values.** b_1 = 1, b_2 = 3, b_3 = 6, b_n = n² − n for even n ≥ 4 and
  b_n = n² − n − 1 for odd n ≥ 5.
- **Conjecture 1.4.** The conjectured values were those of OEIS A263511. They agree with
  b_n up to n = 5 and fail at n = 6, where b_6 = 30 and not 29.
- **Proposition 1.5.** Adding the maximum distance to every off-diagonal entry turns a
  finite semimetric into a metric with the same balls.
- **Theorem 2.1, Algorithm 2.2, Proposition 2.3.** The extremal space for even n, with
  Step 3 implemented both by sorting keys and by the linear traversal.
- **Theorem 3.2.** The extremal space for odd n, obtained by adjoining one point.
- **Lemma 3.1.** For odd n, at most n − 1 balls have n − 1 points; the sharpness example
  is included.
- **Appendix A.** Table 1, Table 2 and the Step 3 key list for n = 16, copied from the
  paper and compared with the computed values.

All arithmetic is exact (`int` and `fractions.Fraction`).

## Installation

Python 3.10 or later is required. There are no runtime dependencies. From a copy of this
repository:

```sh
pip install .
```

For development:

```sh
pip install -e ".[dev]"
pytest -W error
ruff check .
ruff format --check .
mypy --strict src
```

## Command line

The command is `metric-balls-max`, or `python -m metric_balls_max`. Every subcommand
accepts `--json`. The exit status is 0 on success, 1 if a check fails and 2 on invalid
input.

Print b_1, ..., b_N, optionally next to the known prefix of A263511:

```console
$ metric-balls-max sequence -n 8 --compare
 n   b_n  A263511
 1     1        1
 2     3        3
 3     6        6
 4    12       12
 5    19       19
 6    30       29
 7    41       40
 8    56        -
first difference: n = 6
```

Build an extremal space. `--semimetric` shows the matrix before Proposition 1.5 is applied:

```console
$ metric-balls-max construct -n 6
 0 16 22 28 21 23
16  0 17 25 29 24
22 17  0 18 26 30
28 25 18  0 19 27
21 29 26 19  0 20
23 24 30 27 20  0

metric, 6 points, 30 distinct balls (b_6 = 30)
```

```console
$ metric-balls-max construct -n 5 --semimetric
   0    1    5    4 21/5
   1    0    2    6 11/5
   5    2    0    3 16/5
   4    6    3    0 22/5
21/5 11/5 16/5 22/5    0

semimetric, 5 points, 19 distinct balls (b_5 = 19)
```

Count the balls of your own space, from a file or standard input. Entries are integers or
fraction strings:

```console
$ echo '[[0, 1, "3/2"], [1, 0, 1], ["3/2", 1, 0]]' | metric-balls-max count
points: 3
semimetric: yes
metric: yes
distinct balls: 6 (b_3 = 6)
balls by size 1..3: 3, 2, 1
```

```console
$ echo '[[0, 1, 5], [1, 0, 1], [5, 1, 0]]' | metric-balls-max count --json
{"n": 3, "semimetric": true, "metric": false, "balls": 6, "maximum": 6, "profile": [3, 2, 1]}
```

Show the sharpness example of Lemma 3.1:

```console
$ metric-balls-max lemma -n 5
points: a1, b1, a2, b2, c
  0   2   1   1 3/2
  2   0   1   1   1
  1   1   0   2   1
  1   1   2   0   1
3/2   1   1   1   0

balls of size 4: 4 (bound 4)
omitted points: a1, b1, a2, b2
```

Search all ordinal types on a few points (n ≤ 5):

```console
$ metric-balls-max brute -n 4
orders examined: 4683 (with ties)
maximum number of balls: 12 (b_4 = 12)
maximum for each size 1..4: 4, 3, 4, 1
a space attaining it:
0 3 2 4
3 0 4 1
2 4 0 1
4 1 1 0
```

`metric-balls-max reproduce` (alias `verify`) runs every check; see
[Reproduction](#reproduction).

## Python API

Points are numbered from 0.

```python
>>> from fractions import Fraction
>>> from metric_balls_max import ball_profile, balls, count_balls, extremal_metric, max_balls
>>> space = extremal_metric(6)
>>> count_balls(space), max_balls(6)
(30, 30)
>>> ball_profile(space)
(6, 5, 6, 6, 6, 1)
>>> path = [[0, 1, 2], [1, 0, 1], [2, 1, 0]]
>>> sorted(sorted(ball) for ball in balls(path))
[[0], [0, 1], [0, 1, 2], [1], [1, 2], [2]]
>>> count_balls([[0, Fraction(1, 2)], [Fraction(1, 2), 0]])
3
>>> count_balls([[0, 0.5], [0.5, 0]])
Traceback (most recent call last):
    ...
metric_balls_max.spaces.InvalidInputError: entry (0, 1) is 0.5 of type float; distances must be int or fractions.Fraction
```

## Reproduction

Unedited output of `metric-balls-max reproduce`:

<!-- reproduce:start -->
```text
Reproduction of arXiv:2612.38716v1

[PASS] Section 4: first 16 values of b_n
       1, 3, 6, 12, 19, 30, 41, 56, 71, 90, 109, 132, 155, 182, 209, 240
[PASS] Conjecture 1.4: a 6-point metric space exceeds A263511(6) = 29
       first difference at n = 6: 30 balls against 29
[PASS] Proposition 1.5: M + d is a metric with the same balls (4 points, distances in {1, 2, 5})
       729 semimetrics, 608 of them not metric, 0 failures
[PASS] Proposition 1.5: same for the extremal semimetrics
       holds for n = 4, 5, ..., 41
[PASS] Theorem 2.1: distances 1, ..., binom(n, 2) are used once each
       holds for n = 4, 6, ..., 40
[PASS] Proposition 2.3: sorted and linear Step 3 agree
       holds for n = 4, 6, ..., 40
[PASS] Table 1: distance matrix for n = 16
       256 entries, 0 mismatches
[PASS] Table 2: points ordered by distance, n = 16
       16 rows, 0 mismatches
[PASS] Appendix A: Step 3 keys and distances for n = 16
       97 printed lines, 97 computed, identical in order
[PASS] Theorem 2.1: n^2 - n distinct balls, n even
       holds for n = 4, 6, ..., 40
[PASS] Theorem 2.1: a_1 = n, a_2 = n - 1, a_k = n for 3 <= k <= n - 1, a_n = 1
       holds for n = 4, 6, ..., 40
[PASS] Theorem 2.1: {x_1, x_2} is the only proper ball with two centres
       holds for n = 4, 6, ..., 40
[PASS] Lemma 3.1: example with n - 1 balls of size n - 1, n odd
       holds for n = 3, 5, ..., 41
[PASS] Theorem 3.2: A_i < c_i < F_i, distinct and unused
       holds for n = 5, 7, ..., 41
[PASS] Theorem 3.2: n^2 - n - 1 distinct balls, n odd
       holds for n = 5, 7, ..., 41
[PASS] Theorem 3.2: a_2 = a_{n-1} = n - 1, a_k = n for 3 <= k <= n - 2
       holds for n = 5, 7, ..., 41
[PASS] Section 4: b_1, b_2, and {0, 1, 3} in R
       1, 3, 6 balls
[PASS] Section 4: 3 points: 6 balls iff the diameter is attained by one pair
       13 ordinal types, 27 matrices, 15 with 6 balls, 0 failures
[PASS] Exhaustive search: b_3 = 6 and the bounds on a_k
       13 weak orders: maximum 6, max a_k = 3, 2, 1
[PASS] Exhaustive search: b_4 = 12 and the bounds on a_k
       4683 weak orders: maximum 12, max a_k = 4, 3, 4, 1
[PASS] Exhaustive search: b_5 = 19 and the bounds on a_k
       80640 strict orders up to symmetry: maximum 19, max a_k = 5, 4, 5, 4, 1

21 of 21 checks passed
```
<!-- reproduce:end -->

The test suite checks that this block and the examples above match the program.

## Implementation notes

- **Ties.** A ball is an initial segment of the points ordered by distance from its
  centre, cut only between two different distances. Equidistant points enter together.
- **Floats are rejected**, since rounding could create or destroy ties.
- **Choice of c_i in Theorem 3.2.** The paper only asks for distinct values with
  A_i < c_i < F_i that avoid the existing distances. With q = n − 1, this package takes
  c_i = A_i + k/(q + 1) for the smallest k ≥ 1 whose value is still unused.
- **Value of N in Algorithm 2.2.** N is the binomial coefficient C(n, 2), as in the proof of
  Theorem 2.1; Example 2.5 has N = 120 for n = 16. Text extracted from the PDF can flatten
  this binomial to "n2", which is easily misread as n².
- **Exhaustive search.** Balls depend only on comparisons between distances, so it is enough
  to enumerate orders of the pairs of points. For n ≤ 4 all orders with ties are examined.
  For n = 5 only strict orders are, up to relabelling of the first two pairs. This loses
  nothing: breaking a tie adds cuts and removes none, so every ball remains a ball.

## Limitations

- Finite checks do not prove the theorems. The constructions are verified for n ≤ 41, and
  the upper bound is verified independently only for n = 3, 4, 5. For larger n the upper
  bound rests on the proofs in the paper.
- The terms of A263511 are those quoted in the paper; they were not retrieved from the OEIS.
- Matrices are stored in full and counting is written for clarity, not for very large n.

## AI Generation Disclosure

This implementation was produced with the assistance of Claude Opus 5.6 (high effort) and
independently reviewed by Grok 4.7 (high reasoning effort). The authors of the paper are
not involved in this project.

## License

[MIT](LICENSE), Copyright (c) 2026 leazah.
