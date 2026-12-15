"""Contrôle exact des rangs de la note de Rédei, sans bibliothèque externe.

Deux calculs indépendants de la matrice :
  * classes ambiguës et coniques avec témoins entiers (r = 2 à 5 inclus),
  * énumération et duplication des formes réduites (r = 2, 3, 4).

On utilise la correspondance classique entre formes réduites positives et
classes d'idéaux. Les rangs à 2 ne changent pas si on garde la partie impaire
du groupe des classes, sur laquelle la multiplication par 2 est bijective.
Réduction et formes ambiguës : MIT 18.785, automne 2021, feuille 9, p. 8.
"""

from collections import Counter
from functools import cache
from math import gcd, isqrt, prod


def check(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def factors(n):
    """Facteurs premiers avec multiplicité, par division d'essai."""
    result = []
    q = 2
    while q * q <= n:
        while n % q == 0:
            result.append(q)
            n //= q
        q = 3 if q == 2 else q + 2
    if n > 1:
        result.append(n)
    return tuple(result)


def rank(rows):
    """Élimination dans F2. Chaque ligne est codée par un entier."""
    basis = {}
    for row in rows:
        x = sum(bit << i for i, bit in enumerate(row))
        while x:
            pivot = x.bit_length()
            if pivot not in basis:
                basis[pivot] = x
                break
            x ^= basis[pivot]
    return len(basis)


def redei(qs):
    matrix = []
    e = []
    for i, q in enumerate(qs):
        d = q if q % 4 == 1 else -q
        row = [int(pow(d, (h - 1) // 2, h) == h - 1) for h in qs]
        row[i] = sum(row) % 2  # le symbole sur la diagonale valait zéro
        matrix.append(row)
        e.append(int(d % 8 == 5))
    j = len(qs)
    augmented = [row + [bit] for row, bit in zip(matrix, e)]
    return matrix, e, (j, j - rank(matrix), j - 1, j - rank(augmented))


def reduce_form(a, b, D):
    """Forme réduite (a,b,c), -a < b <= a <= c et b positif si a = c."""
    while True:
        b = a - (a - b) % (2 * a)
        c, rem = divmod(b * b - D, 4 * a)
        check(rem == 0, f"Forme invalide pour D={D}")
        if a <= c:
            return a, abs(b) if a == c else b, c
        a, b = c, -b


def subgroup(D, p, r):
    """Classes de P^i pour P au-dessus de 2, via relèvement de b² = D."""
    m = 1 << r
    unit = reduce_form(1, 1, D)
    group = {unit}
    b = 1
    for i in range(1, m + 1):
        a = 1 << i
        # b reste congru à 1 modulo 4. L'idéal (a,(b+√D)/2) est de
        # norme 2^i et n'est divisible que par le premier P choisi.
        if (b * b - D) % (4 * a):
            b += a
        form = reduce_form(a, b, D)
        check((form == unit) == (i == m), f"Ordre de P incorrect pour D={D}")
        if i == m // 2:
            check(form == reduce_form(p, p, D), f"Classe ramifiée pour D={D}")
        group.add(form)
    check(len(group) == m, f"Nombre de puissances distinctes pour D={D}")
    return group


def sqrt_prime(n, q):
    """Tonelli-Shanks sur un résidu quadratique connu."""
    n %= q
    if n == 0 or q == 2:
        return n
    t = q - 1
    s = 0
    while t % 2 == 0:
        t //= 2
        s += 1
    root = pow(n, (t + 1) // 2, q)
    rem = pow(n, t, q)
    if rem == 1:
        return root
    z = next(z for z in range(2, q) if pow(z, (q - 1) // 2, q) == q - 1)
    base = pow(z, t, q)
    while rem != 1:
        k = next(i for i in range(1, s) if pow(rem, 1 << i, q) == 1)
        u = pow(base, 1 << (s - k - 1), q)
        root = root * u % q
        base = u * u % q
        rem = rem * base % q
        s = k
    return root


def descend(a, b):
    """Cherche x,y,z avec a x² + b y² = z². Le témoin est revérifié ensuite."""
    if b == 1:
        return 0, 1, 1
    if a == 1:
        return 1, 0, 1
    if abs(a) < abs(b):
        y, x, z = descend(b, a)
        return x, y, z

    # Les coefficients sont sans carré. Recollement chinois de t² = b mod a.
    t, modulus = 0, 1
    for q in factors(abs(a)):
        t += modulus * ((sqrt_prime(b, q) - t) * pow(modulus, -1, q) % q)
        modulus *= q
    if 2 * t > modulus:
        t -= modulus
    m, rem = divmod(t * t - b, a)
    check(rem == 0 and abs(m) < abs(a), f"Échec de descente pour {a}, {b}")
    if m == 0:
        return 0, 1, t
    # m = u² m'. Multiplier u(z + y√b) par t + √b, de norme a m.
    u = prod(q ** (v // 2) for q, v in Counter(factors(abs(m))).items())
    x, y, z = descend(m // (u * u), b)
    return m * x, u * (z + t * y), u * (t * z + b * y)


def is_double(a, b, eps, primes):
    """Test de [Q_a] + log2(eps) g dans 2 Cl, où -D = a b et eps = 1 ou 2.

    Q_a est le produit des idéaux ramifiés au-dessus de a. Si Q_a P^e est
    un carré en classes, multiplier par un carré d'idéal pour le rendre
    principal. Deux fois le générateur s'écrit a x + y√D et la norme donne
    a x² + b y² = eps z². Dans une solution primitive, q|a implique q∤y
    (sinon q|z puis q|x), et symétriquement pour q|b.

    Inversement, si (x,y)=1, l'idéal de a x + y√D a norme a eps z².
    Les valuations ramifiées impaires donnent Q_a. Hors de 2 aucun couple
    de premiers décomposés conjugués ne divise cet élément, car il faudrait
    diviser x et y. En 2 la différence des valuations vaut e modulo 2.
    Cela certifie la classe voulue modulo les doubles.
    """
    for q in primes:
        other = b if a % q == 0 else a
        if pow(eps * other, (q - 1) // 2, q) == q - 1:
            return False  # obstruction locale explicite

    x, y, t = descend(eps * a, eps * b)
    g = gcd(x, y)
    check(g > 0 and t % (eps * g) == 0, f"Témoin dégénéré pour {a}, {b}, {eps}")
    x, y, z = x // g, y // g, t // (eps * g)
    check(gcd(x, y) == 1 and a * x * x + b * y * y == eps * z * z,
          f"Conique non vérifiée pour {a}, {b}, {eps}")
    return True


def log2_exact(n):
    check(n > 0 and n & (n - 1) == 0, f"{n} n'est pas une puissance de 2")
    return n.bit_length() - 1


def conic_ranks(D, primes):
    """Compte A[2] et A[2] ∩ 2A pour A = C puis B."""
    divisors = [1]
    for q in primes:
        divisors += [q * x for x in divisors]
    ambiguous = set()
    doubles = residual = 0
    for a in divisors:
        b = -D // a
        if a > b:
            continue
        # Pour D impair, les formes réduites ambiguës ont B=A ou A=C.
        # Si b>=3a on a (a,a,(a+b)/4), sinon ((a+b)/4,(b-a)/2,(a+b)/4).
        # Inversement, pour A=C on retrouve a=2A-B et b=2A+B.
        form = reduce_form(a, a, D)
        check(form not in ambiguous, f"Classe ambiguë répétée pour D={D}")
        ambiguous.add(form)
        plain = is_double(a, b, 1, primes)
        shifted = is_double(a, b, 2, primes)
        if a == 1:
            check(plain and not shifted, f"Primitivité de P pour D={D}")
        check(not (plain and shifted), f"Deux classes de parité pour D={D}")
        doubles += plain
        residual += plain or shifted
    # g non double : si 2x = n g alors n est pair, x - (n/2)g est de
    # 2-torsion. Le noyau C[2] -> B[2] est d'ordre 2. Pour atteindre 2B,
    # tester les deux seules possibilités x ou x+g dans 2C.
    d2 = log2_exact(len(ambiguous))
    ranks = d2, log2_exact(doubles), d2 - 1, log2_exact(residual) - 1
    # Les deux tests sont exclusifs pour chaque classe ambiguë.
    return ranks, residual, 2 * len(ambiguous) - residual


def square(form, D):
    """Duplication directe de I=(a,w), w=(b+√D)/2, w²=b w-a c."""
    a, b, c = form
    s = gcd(a, b)
    A = a // s
    # I²/s = (A², w - u A c) par Bézout entre A et b/s.
    u = pow(b // s, -1, A)
    return reduce_form(A * A, b - 2 * u * A * c, D)


def enumerate_classes(D, group):
    """Calcule les rangs par dénombrement exhaustif des noyaux de 2 et 4."""
    unit = reduce_form(1, 1, D)
    forms = set()
    for a in range(1, isqrt(-D // 3) + 1):
        for b in range(1, a + 1, 2):
            c, rem = divmod(b * b - D, 4 * a)
            if not rem and a <= c:
                forms.add((a, b, c))
                if b < a < c:
                    forms.add((a, -b, c))
    check(group <= forms, f"Puissances de P manquantes pour D={D}")
    two = {x: square(x, D) for x in forms}
    check(set(two.values()) <= forms, f"Double non réduit pour D={D}")
    c2 = log2_exact(sum(y == unit for y in two.values()))
    c4 = log2_exact(sum(two[y] == unit for y in two.values())) - c2
    # Les noyaux dans Cl/<g> sont comptés avec multiplicité |<g>|.
    lifts = log2_exact(sum(y in group for y in two.values()))
    b2 = lifts - log2_exact(len(group))
    b4 = log2_exact(sum(two[y] in group for y in two.values())) - lifts
    return (c2, c4, b2, b4), len(forms)


def main():
    examples = {
        443: ([[1, 1], [0, 0]], [0, 1], (1, 0), 5),
        347: ([[0]], [1], (0, 0), 4),
    }
    # Nombre de discriminants admissibles, de B triviaux, de formes énumérées.
    reference = {2: (2, 2, 8), 3: (4, 3, 40), 4: (36, 11, 7088), 5: (4317, 645, 0)}
    distribution = Counter()
    solutions = obstructions = 0
    for r in range(2, 6):
        n = 1 << ((1 << (r - 1)) + 2)
        cases = trivial = forms = 0
        for p in range(3, n - 1, 8):
            if factors(p) != (p,):
                continue
            qs = factors(n - p)
            if len(qs) != len(set(qs)):
                continue
            cases += 1
            D = -p * (n - p)
            matrix, e, ranks = redei(qs)
            group = subgroup(D, p, r)
            direct, yes, no = conic_ranks(D, (p, *qs))
            solutions += yes
            obstructions += no
            check(ranks == direct, f"D={D}, matrice {ranks}, coniques {direct}")
            trivial += direct[2] == 0
            if r == 5:
                if n < 3 * p < 2 * n:
                    distribution[ranks[2:]] += 1
                continue
            exact, h = enumerate_classes(D, group)
            forms += h
            check(ranks == exact, f"D={D}, matrice {ranks}, formes {exact}")
            if r == 4 and p in examples:
                v = log2_exact(h & -h)
                check((matrix, e, ranks[2:], v) == examples.pop(p), f"Exemple p={p}")
                print(f"p={p}, b={n-p}, M={matrix}, e'={e}, d2,d4(B)={ranks[2:]}, h={h}, v2={v}")
        check((cases, trivial, forms) == reference[r], f"Décompte incorrect pour r={r}")
        extra = f", {forms} formes réduites" if r < 5 else ""
        print(f"r={r}, N={n}, {cases} discriminants, {trivial} quotients triviaux{extra}, 0 écart")

    check(not examples, "Exemple manquant")
    print(f"Coniques : {solutions} témoins entiers, {obstructions} obstructions locales")
    expected = [(206, 0, 0), (290, 281, 0), (186, 253, 13), (64, 83, 8), (3, 9, 0)]
    check(distribution == Counter({(i, j): v for i, row in enumerate(expected)
                                   for j, v in enumerate(row) if v}), "Tableau 1 incorrect")
    print("Tableau 1, r=5, N/3 < p < 2N/3")
    print("d2(B)  d4=0  d4=1  d4=2 total")
    for i in range(5):
        row = [distribution[i, j] for j in range(3)]
        print(f"{i:5}", *(f"{v:5}" for v in (*row, sum(row))))
    totals = [sum(distribution[i, j] for i in range(5)) for j in range(3)]
    print("total", *(f"{v:5}" for v in (*totals, sum(totals))))


if __name__ == "__main__":
    main()
