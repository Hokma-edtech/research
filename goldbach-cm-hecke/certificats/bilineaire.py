"""Evaluate the central weights on small dyadic inputs with the standard library."""
import argparse
from collections import defaultdict
from decimal import Decimal, localcontext
from math import fsum, isclose, isqrt, log, prod


def least_factors(n):
    """Exact least prime factors by Eratosthenes, including for prime powers."""
    least = list(range(n))
    for p in range(2, isqrt(n - 1) + 1):
        if least[p] == p:
            for m in range(p * p, n, p):
                if least[m] == m:
                    least[m] = p
    return least


def squarefree_factors(n, least):
    factors = []
    while n > 1:
        q = least[n]
        n //= q
        if n % q == 0:
            return None
        factors.append(q)
    return factors


def cutoff(n, epsilon):
    def evaluate(precision):
        with localcontext() as context:
            context.prec = precision
            size = Decimal(n)
            return int(size.sqrt() * (-(size.ln() ** Decimal(epsilon))).exp())

    low_precision, high_precision = evaluate(48), evaluate(96)
    if low_precision != high_precision:
        raise ValueError("Borne de troncature numériquement ambiguë")
    return high_precision


def divisors_signed(factors):
    rows = [(1, 1)]
    for q in factors:
        rows.extend([(q * d, -mu) for d, mu in rows])
    return rows


def check_close(actual, expected, scale):
    if not isclose(actual, expected, rel_tol=2e-12, abs_tol=2e-12 * scale):
        raise ValueError(f"Identité numérique échouée: {actual} contre {expected}")


def evaluate(exponent, thresholds, epsilon):
    n = 1 << exponent
    limit = cutoff(n, epsilon)
    least = least_factors(n)
    sums = {z: defaultdict(list) for z in thresholds}
    bins = {z: defaultdict(list) for z in thresholds}
    counts = {z: [0, 0] for z in thresholds}
    pair_count = 0
    for b in range(n // 3 + 1, (2*n + 2) // 3):
        if b % 8 != 5:
            continue
        p = n - b
        base = least[p]
        remaining = p
        while remaining % base == 0:
            remaining //= base
        if remaining != 1:
            continue
        factors = squarefree_factors(b, least)
        if factors is None:
            continue
        is_prime = p == base
        both_prime = is_prime and len(factors) == 1
        pair_count += both_prime
        mu_b = (-1) ** len(factors)
        log_p, log_b = log(base), log(b)
        full = []
        short = []
        terms = defaultdict(list)
        for d, mu_d in divisors_signed(factors):
            if d*d < b:
                full.append(mu_d * (log_b/2 - log(d)))
            if d <= limit:
                short.append(mu_d * (log_b/2 - log(d)))
                e = b // d
                mu_e = (-1) ** len(squarefree_factors(e, least))
                if mu_e != mu_d * mu_b:
                    raise ValueError("L'identité entière de Möbius a échoué")
                terms[d.bit_length() - 1].append(mu_e * log_p * log(e/d))

        full_weight = fsum(full)
        if is_prime:
            check_close((1-mu_b) * full_weight, log_b if both_prime else 0, log_b)
        truncated = log_p * fsum(short)
        for z in thresholds:
            if factors[0] <= z:
                continue
            row = sums[z]
            if is_prime:
                counts[z][0] += 1
                counts[z][1] += both_prime
                row["u"].append(truncated)
                row["v"].append(-mu_b * truncated)
                row["full"].append(log_p * full_weight)
                row["error"].append(abs(log_p * full_weight - truncated))
                row["pair"].append(log_p * log_b if both_prime else 0)
            else:
                row["powers"].append(fsum(weight for block in terms.values() for weight in block))
            for index, weights in terms.items():
                bins[z][index].extend(weights)

    print(f"s={exponent} N={n} D={limit} couples_centre={pair_count}")
    print("z candidats couples U/N V/N B/N B_d=1/N erreur_abs/N |B_puissances|/N")
    for z in thresholds:
        subset, pairs = counts[z]
        if z < n/3 and pairs != pair_count:
            raise ValueError("Le filtre a éliminé un couple premier dans sa plage de conservation")
        row = {key: fsum(sums[z][key]) for key in ("u", "v", "full", "error", "pair", "powers")}
        blocks = {i: fsum(vals) for i, vals in sorted(bins[z].items())}
        bilinear = fsum(blocks.values())
        check_close(bilinear - row["powers"], -2 * row["v"], n)
        if abs(row["u"] + row["v"] - row["pair"]) > 2*row["error"] + 2e-12*n:
            raise ValueError("L'erreur de troncature excède la borne absolue calculée")
        print(f"{z:d} {subset:d} {pairs:d}", *(f"{value/n:.9f}" for value in
              (row["u"], row["v"], bilinear, blocks.get(0, 0), row["error"], abs(row["powers"]))))
        if blocks:
            print("  B/N par [2^j,2^(j+1))", " ".join(f"{i}={v/n:.9f}" for i, v in blocks.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exponents", type=int, nargs="+", default=[4, 6, 10, 18])
    parser.add_argument("--thresholds", type=int, nargs="+", default=[2, 3, 7, 13, 31])
    parser.add_argument("--epsilon", default="0.01")
    opts = parser.parse_args()
    if any(not 4 <= s <= 22 for s in opts.exponents) or any(z < 2 for z in opts.thresholds):
        parser.error("Exposants autorisés de 4 à 22 et seuils entiers au moins égaux à 2")
    if not Decimal(0) < Decimal(opts.epsilon) < Decimal("0.017214"):
        parser.error("epsilon doit être positif et inférieur à delta/5")
    least = least_factors(100_000)
    singular = 2 * prod(1 - 1/(p-1)**2 for p in range(3, len(least)) if least[p] == p)
    print(f"S/12 (produit jusqu'à 100000) = {singular/12:.9f}")
    for s in opts.exponents:
        evaluate(s, opts.thresholds, opts.epsilon)


if __name__ == "__main__":
    main()
