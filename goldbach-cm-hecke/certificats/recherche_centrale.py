"""Recherche CRT de couples centraux, distincte du vérificateur de Pocklington.

Usage : python recherche_centrale.py 4 11 > nouveaux-centraux.json
Les tests de Fermat servent uniquement au tri. Seul verifier.py accepte une preuve.
"""
from functools import cache
from math import gcd, isqrt
import json
import sys


def primes_to(limit):
    sieve = bytearray([1]) * (limit + 1)
    for q in range(2, isqrt(limit) + 1):
        if sieve[q]:
            sieve[q*q::q] = bytes(1 + (limit - q*q) // q)
    return [q for q in range(2, limit + 1) if sieve[q]]


PRIMES = primes_to(150000)


@cache
def proof(n):
    if n <= 10000:
        if n > 1 and all(n % d for d in range(2, isqrt(n) + 1)):
            return {"n": str(n), "factors": []}
        return None
    if pow(2, n-1, n) != 1:
        return None
    rows, part, left = [], 1, n-1
    for d in PRIMES:
        if left % d:
            continue
        e = 0
        while left % d == 0:
            e += 1
            left //= d
        for a in range(2, 90):
            if pow(a, n-1, n) == 1 and gcd(pow(a, (n-1)//d, n)-1, n) == 1:
                child = proof(d)
                if child is None:
                    break
                rows.append({"exponent": e, "base": a, "prime": child})
                part *= d**e
                break
        if part*part > n:
            return {"n": str(n), "factors": rows}
    return None


def find(r):
    s = (1 << (r-1)) + 2
    N = 1 << s
    # On choisit deux diviseurs lisses distincts de p-1 et q-1.
    # La progression laisse environ 2^32 choix et ~16 bits à certifier de chaque côté.
    A, B = 1, 1
    if r >= 7:
        # Les ordres de 2 modulo 5 et 13 sont divisibles par 4, or s ≡ 2 mod 4.
        while (A*5).bit_length() <= s//2-15:
            A *= 5
        while (B*13).bit_length() <= s//2-15:
            B *= 13
    # La classe p=3 mod 8 implique q=5 mod 8.
    if gcd(A,B) != 1 or gcd(N-1,A*B) != 1:
        raise ValueError("Modules incompatibles")
    offset = 1 + A * (2 * pow(A,-1,8) % 8)
    offset += 8*A * ((N-1-offset)*pow(8*A,-1,B) % B)
    step = 8*A*B
    lower, upper = N//3+1, (2*N+2)//3
    start = lower + (offset-lower) % step
    size = 1 << 17
    for beg in range(start, upper, size*step):
        count = min(size, 1+(upper-1-beg)//step)
        mask = bytearray([1]) * count
        for d in PRIMES:
            if d*d > N or d > 20000:
                break
            if step % d:
                inv = pow(step,-1,d)
                for pos in (-beg*inv % d, (N-beg)*inv % d):
                    if pos < count:
                        mask[pos::d] = bytes(1 + (count-1-pos)//d)
        for i, ok in enumerate(mask):
            if ok:
                p = beg+i*step
                q = N-p
                if pow(2,p-1,p) == 1 and pow(2,q-1,q) == 1 and proof(p) and proof(q):
                    return {"r": r, "p": proof(p), "q": proof(q)}
    raise ValueError(f"Pas de certificat trouvé pour r={r}")


if __name__ == "__main__":
    rows = []
    for r in range(int(sys.argv[1]), int(sys.argv[2])+1):
        rows.append(find(r))
        print(f"r={r} trouvé", file=sys.stderr, flush=True)
    print(json.dumps(rows, indent=2))
