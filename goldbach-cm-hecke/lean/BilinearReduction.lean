import Lean

set_option autoImplicit false

namespace GoldbachCMHecke.Bilinear

/-- Multiplicativity for coprime arguments and vanishing on square multiples
suffice for the coefficient after opening the divisor sum. -/
theorem mobius_product_coprime (mu : Nat → Int)
    (mul : ∀ a b, Nat.Coprime a b → mu (a * b) = mu a * mu b)
    (zero : ∀ t n, 1 < t → t * t ∣ n → mu n = 0)
    (d e : Nat) :
    mu d * mu (d * e) = if Nat.Coprime d e then (mu d)^2 * mu e else 0 := by
  by_cases h : Nat.Coprime d e
  · simp only [mul d e h, Int.pow_succ]
    grind
  · by_cases hz : Nat.gcd d e = 0
    · have hd := Nat.gcd_dvd_left d e
      rw [hz, Nat.zero_dvd] at hd
      simp [hd, zero 2 0 (by decide) (Nat.dvd_zero _)]
    have hg : 1 < Nat.gcd d e := by
      unfold Nat.Coprime at h
      omega
    simp only [h, ↓reduceIte, zero _ _ hg (Nat.mul_dvd_mul (Nat.gcd_dvd_left d e)
      (Nat.gcd_dvd_right d e)), Int.mul_zero]

/-- Division-free statement of e/d > (N/3)/D². -/
theorem divisor_variable_separation (N d e D : Nat) (hd : 0 < d)
    (hD : d ≤ D) (hI : N < 3 * (d * e)) : N * d < 3 * e * D^2 := by
  have h := Nat.mul_lt_mul_of_pos_right hI hd
  have hs := Nat.mul_le_mul_left (3 * e) (Nat.pow_le_pow_left hD 2)
  refine Nat.lt_of_lt_of_le ?_ hs
  simpa only [Nat.pow_two, Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm] using h

theorem rough_factor_lower_bound {n d z : Nat}
    (hd : d ∣ n) (h : ∀ a, 1 < a → a ∣ n → z < a) (hne : 1 < d) : z < d :=
  h d hne hd

/-- Algebraic step of the split. The real logarithm identities and
extension from primes to prime powers are supplied by the analytic argument. -/
theorem dyadic_bilinear_identity (m n k w : Int) :
    2 * (m * n * w) = m * n * k ↔ m * n * (2 * w - k) = 0 := by grind

/-- The finite weighted count is positive if the signed upper bound
and the absolute remainder fit below the main term by a positive margin. -/
theorem bilinear_bound_implies_nonvanishing (count main bilinear error margin : Int)
    (h : 2 * count = main - bilinear + error)
    (upper : bilinear ≤ main - 2 * margin) (err : -margin ≤ error)
    (pos : 0 < margin) : 0 < count := by omega

end GoldbachCMHecke.Bilinear
#print axioms GoldbachCMHecke.Bilinear.mobius_product_coprime
#print axioms GoldbachCMHecke.Bilinear.divisor_variable_separation
