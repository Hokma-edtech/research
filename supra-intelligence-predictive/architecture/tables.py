"""Recalculate the two result tables and the voting bound from archived data."""
from collections import Counter
import json
from math import comb
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent


def data(n):
    return json.loads((ROOT / f"worlds{n}.json").read_text(encoding="utf8"))


def total(rows, column):
    return sum(row[column] for row in rows)


def qstats(rows):
    calls = [r["queries"] for r in rows]
    return min(calls), max(calls), mean(calls), round(stdev(calls), 5)


def table_one():
    print("Table 1. Family | adaptive, pair shape matches | calls (min max mean SD)"
          " | % errors (adaptive, pairs, CART) | compatible shapes")
    for family, rows in data(12).items():
        tested = total(rows, "tested")
        rates = [format(100 * total(rows, key) / tested, ".2f")
                 for key in ("errors", "pair_errors", "cart_errors")]
        print(family, total(rows, "exact"), total(rows, "pair_exact"),
              qstats(rows), rates, sorted({r["shapes"] for r in rows}))
    rows = [row for values in data(6).values() for row in values]
    print("Exhaustive n=6: instances, errors, tested",
          len(rows), total(rows, "errors"), total(rows, "tested"))


def table_two():
    print("Table 2. n | fixed | compact cap | checked cap | (min max mean SD)"
          " | recovered, errors, tested")
    for n in (16, 32, 64):
        rows = data(n)["symmetric"]
        base = 1 + 2*n + 9*comb(n, 2)
        cap = base + 2*sum((2*j - 2).bit_length() for j in range(2, n))
        print(n, base + 27*comb(n, 3), cap, cap+n, qstats(rows),
              total(rows, "exact"), total(rows, "errors"), total(rows, "tested"))


def noise():
    rows = data(12)["symmetric"]
    for key in ("votes_1", "votes_9"):
        print(key, dict(Counter(r[key][0] for r in rows)),
              "mean physical calls", mean(r[key][1] for r in rows))
    for count in range(1, 10, 2):
        upper = 709 * sum(comb(count, i) * .05**i * .95**(count-i)
                          for i in range(count//2+1, count+1))
        print("repetitions", count, "union bound", upper)


if __name__ == "__main__":
    table_one()
    table_two()
    noise()
