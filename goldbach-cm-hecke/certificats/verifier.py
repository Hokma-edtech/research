"""Vérifie les couples et les preuves récursives de primalité avec Python seul."""

import json
from math import gcd, isqrt
from pathlib import Path

TRIAL_LIMIT = 10_000


def prime_by_trial(n):
    return n >= 2 and all(n % divisor for divisor in range(2, isqrt(n) + 1))


def verified_prime(certificate):
    n = int(certificate["n"])
    factors = certificate["factors"]
    if not factors:
        if not 2 <= n <= TRIAL_LIMIT or not prime_by_trial(n):
            raise ValueError(f"Division d'essai échouée pour {n}")
        return n

    seen = set()
    factored_part = 1
    for row in factors:
        q = verified_prime(row["prime"])
        exponent, base = row["exponent"], row["base"]
        if not 2 <= q < n or q in seen or exponent < 1 or not 1 < base < n:
            raise ValueError(f"Facteur ou base incorrecte pour {n}")
        seen.add(q)
        factored_part *= q**exponent
        if (n - 1) % factored_part:
            raise ValueError(f"{factored_part} ne divise pas {n - 1}")
        if pow(base, n - 1, n) != 1 or gcd(pow(base, (n - 1) // q, n) - 1, n) != 1:
            raise ValueError(f"Condition de Pocklington échouée pour {n}, facteur {q}")

    if factored_part**2 <= n:
        raise ValueError(f"Partie factorisée insuffisante pour {n}")
    return n


def main():
    path = Path(__file__).with_name("couples-premiers.json")
    certificates = json.loads(path.read_text(encoding="utf-8"))
    if [row["r"] for row in certificates] != list(range(2, 9)):
        raise ValueError("Les certificats doivent couvrir exactement les indices 2 à 8")

    for row in certificates:
        r = row["r"]
        exponent = 2 ** (r - 1) + 2
        p = verified_prime(row["p"])
        q = verified_prime(row["q"])
        if not (p % 8 == 3 and q % 8 == 5 and p + q == 1 << exponent):
            raise ValueError(f"Le couple ne vérifie pas la décomposition pour r={r}")
        print(f"r={r}, 2^{exponent} = {p} + {q}")

    central = json.loads(Path(__file__).with_name("centraux.json").read_text(encoding="utf-8"))
    if [row["r"] for row in central] != list(range(4, 12)):
        raise ValueError("Couverture centrale attendue de r=4 à r=11")
    for row in central:
        r = row["r"]
        exponent = 2 ** (r - 1) + 2
        n = 1 << exponent
        p, q = verified_prime(row["p"]), verified_prime(row["q"])
        if (p % 8, q % 8, p + q) != (3, 5, n) or not n < 3*p < 2*n:
            raise ValueError(f"Couple central invalide pour r={r}")
        print(f"Centre r={r}, 2^{exponent} = {p} + {q}")

    # Un témoin composé qui survit au filtre et approche le seuil de discriminant.
    p, q, f, n = 5099, 134669, 5, 2**18
    a, b = p * f**2, q
    d = p * q
    if not (
        prime_by_trial(p)
        and prime_by_trial(q)
        and p % 8 == 3
        and q % 8 == 5
        and a + b == n
        and a * b == d * f**2
        and all(term % square for term in (a, b) for square in (9, 49))
        and 999 * n**2 < 1000 * 100 * d
        and 100 * d < n**2
    ):
        raise ValueError("Le témoin de conducteur 5 ne satisfait pas les conditions")
    print(f"Témoin composé vérifié : {n} = {p} × {f}² + {q}, |D| = {d}.")


if __name__ == "__main__":
    main()
