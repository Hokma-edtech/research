import Lean

set_option autoImplicit false

namespace GoldbachCMHecke.Truncation

/-- Cauchy–Schwarz for an integer list on its support, with the square
on the left. The analytic version uses the same inequality over the reals. -/
theorem finite_cauchy_schwarz (xs : List Int) :
    xs.sum ^ 2 ≤ (xs.length : Int) * (xs.map fun x => x ^ 2).sum := by
  induction xs with
  | nil => decide
  | cons a xs ih =>
    cases xs with
    | nil => simp
    | cons b bs =>
      let n : Int := (b :: bs).length
      let s := (b :: bs).sum
      let q := ((b :: bs).map fun x => x ^ 2).sum
      have hn : 0 < n := by
        dsimp [n]
        omega
      change s^2 ≤ n*q at ih
      change (a+s)^2 ≤ ((b :: bs).length.succ : Int) * (a^2+q)
      rw [Int.natCast_succ]
      change (a+s)^2 ≤ (n+1) * (a^2+q)
      have eq : n*((n+1)*(a^2+q)-(a+s)^2) = (n+1)*(n*q-s^2)+(n*a-s)^2 := by
        grind
      have hl : 0 ≤ (n+1)*(n*q-s^2) := Int.mul_nonneg (by omega) (by omega)
      have hr : 0 ≤ (n*a-s)^2 := by
        rw [Int.pow_succ, Int.pow_one]
        by_cases h : 0 ≤ n*a-s
        · exact Int.mul_nonneg h h
        · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
      by_cases h : (a+s)^2 ≤ (n+1)*(a^2+q)
      · exact h
      · have hh := Int.mul_neg_of_pos_of_neg hn
          (show (n+1)*(a^2+q)-(a+s)^2 < 0 by omega)
        omega

/-- Squared inequality for an entrywise error bounded by the log weight
times the logarithmic width times a uniform first moment.
All bounds are natural integers, so this also applies to scaled rational bounds. -/
theorem integrate_moment_bound (observed weight width firstMoment support secondMoment : Nat)
    (h : observed ≤ weight * width * firstMoment)
    (cs : firstMoment ^ 2 ≤ support * secondMoment) :
    observed ^ 2 ≤ (weight * width) ^ 2 * (support * secondMoment) := by
  calc
    _ ≤ (weight * width * firstMoment) ^ 2 := Nat.pow_le_pow_left h _
    _ = (weight * width) ^ 2 * firstMoment ^ 2 := Nat.mul_pow ..
    _ ≤ _ := Nat.mul_le_mul_left _ cs

/-- Exponent bookkeeping in the squared error estimate. Exponents here
are integer multiples of a common positive scale. -/
theorem exponent_bookkeeping (delta epsilon : Int) :
    2 * (1 + epsilon) + (-1 - delta + epsilon) + (-1 + 2 * epsilon) =
      -delta + 5 * epsilon := by omega

end GoldbachCMHecke.Truncation
#print axioms GoldbachCMHecke.Truncation.integrate_moment_bound
#print axioms GoldbachCMHecke.Truncation.finite_cauchy_schwarz
