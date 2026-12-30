"""Finite checks for Learning read-once computation trees from final outputs.

Run with Python 3.10 or later. No external dependencies or data files are
needed. The checks are independent of the reconstruction implementation.
"""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import comb


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def discrepancies(block, first=0, second=1):
    """Compare two bracketings, adjoining a two-sided identity named 0."""
    q = len(block) + 1

    def h(a, b):
        return block[a - 1][b - 1] if a and b else a + b

    def values(a, b, c):
        return h(h(a, b), c), h(a, h(b, c)), h(h(a, c), b)

    support = set()
    for point in product(range(q), repeat=3):
        outputs = values(*point)
        if outputs[first] != outputs[second]:
            support.add(point)
    return frozenset(support)


def check_examples():
    examples = [
        (((2, 2), (1, 2)), {(1, 1, 1), (1, 2, 1)}),
        (((2, 1), (1, 0)), {(1, 1, 2), (2, 1, 1)}),
        (((1, 3, 3), (1, 2, 3), (3, 3, 3)), {(1, 2, 1)}),
    ]
    for block, expected in examples:
        require(discrepancies(block) == expected, f"Incorrect support for {block}")
    print("Three displayed operations: exact disagreement sets verified.")


def cube_images(support):
    """Allow all leaf orders and all independent swaps of symbols 1 and 2."""
    for order in permutations(range(3)):
        for flip in product((False, True), repeat=3):
            yield frozenset(
                tuple(3 - x[i] if swap else x[i] for i, swap in zip(order, flip))
                for x in support
            )


def check_ternary():
    cube = tuple(product((1, 2), repeat=3))
    census = Counter()
    mandatory_hits = set()
    for a, b, c, d in product(range(3), repeat=4):
        block = ((a, b), (c, d))
        support = discrepancies(block)
        census[len(support)] += 1
        if not support:
            continue
        # In the symmetric case a third possible closest pair is admissible.
        candidates = 3 if b == c else 2
        for i, j in combinations(range(candidates), 2):
            diff = discrepancies(block, i, j)
            require(diff and diff <= set(cube), f"Bad candidate pair for {block}")
            mandatory_hits.update(cube_images(diff))

    require((sum(census.values()), census[0], census[2]) == (81, 11, 14),
            "Unexpected ternary census")
    opposite = {frozenset((x, tuple(3 - v for v in x))) for x in cube}
    # Exhaust all 256 possible sets of omitted vertices.
    valid = {
        frozenset(missing)
        for size in range(9)
        for missing in combinations(cube, size)
        if all(not diff.issubset(missing) for diff in mandatory_hits)
    }
    expected = opposite | {frozenset((x,)) for x in cube} | {frozenset()}
    require(valid == expected, "Ternary omissions disagree with the theorem")
    print("q=3, number of gates by disagreement size:", dict(sorted(census.items())))
    print("q=3, valid omission sets by size:", dict(sorted(Counter(map(len, valid)).items())))


def binary_functions(n):
    """Enumerate all Boolean read-once functions satisfying the reference test.

    A truth table is one integer. Bit x records the function at input x, whose
    binary digits give the leaf values. At a split we allow all 16 Boolean
    gates, absorbing any leaf encodings into the adjacent gates. Only the
    complete output is filtered by the common-reference assumption.
    """
    points = range(1 << n)
    domain = (1 << len(points)) - 1

    @cache
    def tables(indices):
        if len(indices) == 1:
            i = indices[0]
            return {sum(1 << x for x in points if x & (1 << i))}
        results = set()
        # Keeping the first leaf on the left removes duplicate unordered splits.
        for k in range(len(indices) - 1):
            for extra in combinations(indices[1:], k):
                left = (indices[0],) + extra
                right = tuple(i for i in indices if i not in left)
                for a, b in product(tables(left), tables(right)):
                    cells = (domain ^ (a | b), b & ~a, a & ~b, a & b)
                    # Each gate is the union of a subset of the four cells.
                    outputs = {0}
                    for cell in cells:
                        outputs |= {y | cell for y in outputs}
                    results.update(outputs)
        return results

    rays = sum(1 << (1 << i) for i in range(n))
    return {f for f in tables(tuple(range(n))) if f & (1 | rays) in (1, rays)}


def check_binary(n):
    functions = binary_functions(n)
    points = range(1 << n)

    def separating_sets(size):
        designs = set()
        for selected in combinations(points, size):
            mask = sum(1 << x for x in selected)
            if len({f & mask for f in functions}) == len(functions):
                designs.add(frozenset(selected))
        return designs

    pairs = frozenset(x for x in points if x.bit_count() == 2)
    expected = {pairs | {x} for x in points if x.bit_count() <= 1}
    # Any smaller separating set could be enlarged to one of size len(pairs).
    require(not separating_sets(len(pairs)), "A smaller binary design exists")
    actual = separating_sets(len(pairs) + 1)
    require(actual == expected, "Unexpected minimum binary designs")
    print(f"q=2, n={n}: {len(functions)} functions, {len(actual)} minimum "
          f"designs of size {len(pairs) + 1}.")


def check_budgets():
    expected = {
        6: (148, 688, 172, 178),
        12: (619, 6559, 697, 709),
        16: (1113, 16233, 1231, 1247),
        32: (4529, 138449, 4837, 4869),
        64: (18273, 1143201, 19027, 19091),
    }
    print("q=4: n, base, fixed minimum, adaptive cap, cap with unary checks")
    for n, row in expected.items():
        base = 1 + 2 * n + 9 * comb(n, 2)
        fixed = base + 27 * comb(n, 3)
        # (m - 1).bit_length() equals ceil(log2(m)) for positive m.
        cap = base + 2 * sum((2 * j - 2).bit_length() for j in range(2, n))
        actual = (base, fixed, cap, cap + n)
        require(actual == row, f"Unexpected query budget for n={n}")
        print(n, *actual)


if __name__ == "__main__":
    check_examples()
    check_ternary()
    for count in (2, 3, 4):
        check_binary(count)
    check_budgets()
