"""Intersection exacte du filtre de Hecke et de la famille de Rédei."""
from fractions import Fraction
from math import isqrt
from redei import check, factors, redei


def support(n):
    """τ(n)/2 impair dans le secteur du manuscrit, après le filtre 3,7."""
    return n % 9 != 0 and n % 49 != 0 and sum(
        n % d == 0 for d in range(1, isqrt(n) + 1)
    ) % 2 == 1


def selector(b, qs):
    """exp(2 W(b)), calculé comme rationnel exact, sans évaluer de logarithme."""
    divisors = [(1, 1)]
    for q in qs:
        divisors += [(q*d, -s) for d, s in divisors]
    return_product = Fraction(1)
    for d, sign in divisors:
        if d*d < b:
            return_product *= Fraction(b, d*d)**sign
    return return_product


def main():
    expected = {2: (2, 2, 2), 3: (3, 4, 3), 4: (15, 36, 11), 5: (919, 4317, 645)}
    for r, counts in expected.items():
        n = 1 << ((1 << (r-1)) + 2)
        hecke, genus, selected, pairs = set(), set(), set(), set()
        central = 0
        for p in range(3, n, 8):
            b = n-p
            if support(p) and support(b):
                hecke.add(p)
            if factors(p) != (p,):
                continue
            if all(b % d for d in range(2, isqrt(b)+1)):
                pairs.add(p)
            qs = factors(b)
            if len(set(qs)) != len(qs):
                continue
            genus.add(p)
            d2 = redei(qs)[2][2]
            ratio = selector(b, qs)
            exact = ratio ** (1 + (-1)**d2)
            check(exact == (b*b if p in pairs else 1), f"Poids incorrect pour {r}, {p}")
            if exact != 1:
                selected.add(p)
                central += n < 3*p < 2*n
        check((len(hecke), len(genus), len(pairs)) == counts, f"Décompte pour r={r}")
        check(hecke & genus == selected == pairs, f"Intersection pour r={r}")
        print(f"r={r}: Hecke={len(hecke)}, Rédei={len(genus)}, "
              f"intersection={len(pairs)}, au centre={central}, écarts=0")


if __name__ == "__main__":
    main()
