import Lean

set_option autoImplicit false

namespace GoldbachCMHecke

theorem four_mul_le_sum_square (a b : Int) :
    4 * (a * b) ≤ (a + b) * (a + b) := by
  have h : 0 ≤ (a - b) * (a - b) := by
    by_cases h : 0 ≤ a - b
    · exact Int.mul_nonneg h h
    · have hn : 0 ≤ -(a - b) := by omega
      have hm := Int.mul_nonneg hn hn
      rwa [show -(a - b) * -(a - b) = (a - b) * (a - b) by grind] at hm
  have e : (a + b) * (a + b) = 4 * (a * b) + (a - b) * (a - b) := by grind
  omega

/-- Discriminant criterion for a positive odd conductor that survives the filter at 3.
Here d is the absolute fundamental discriminant, so a * b = d * f². -/
theorem conductor_one_of_discriminant
    (a b d f : Int) (hd : 0 ≤ d) (hf : 1 ≤ f) (hodd : f % 2 = 1)
    (h3 : f % 3 ≠ 0) (hprod : a * b = d * (f * f))
    (hgap : (a + b) * (a + b) < 100 * d) : f = 1 := by
  by_cases h : f = 1
  · exact h
  have hmin : 5 ≤ f := by omega
  have hpos : 0 ≤ (f - 5) * (f + 5) :=
    Int.mul_nonneg (by omega) (by omega)
  have hsq : (f - 5) * (f + 5) = f * f - 25 := by grind
  have hscaled : 0 ≤ (f * f - 25) * d := Int.mul_nonneg (by omega) hd
  have hmul : (f * f - 25) * d = d * (f * f) - 25 * d := by grind
  have hbound := four_mul_le_sum_square a b
  omega

/-- For the integral basis `(1, ω)` with `ω̄ = 1 - ω`, an element is fixed
by conjugation modulo c exactly when its non-scalar coordinate vanishes modulo c. -/
theorem conjugate_fixed_iff_scalar (x y c : Int) :
    (c ∣ x - (x + y) ∧ c ∣ y - (-y)) ↔ c ∣ y := by
  constructor
  · intro ⟨⟨k, hk⟩, _⟩
    exact ⟨-k, by grind⟩
  · intro ⟨k, hk⟩
    exact ⟨⟨-k, by grind⟩, ⟨2 * k, by grind⟩⟩

/-- A surviving pair with a nontrivial conductor at N = 1024. -/
theorem filtered_witness_1024 :
    179 + 5 * 13 * 13 = (1024 : Nat) ∧
    179 % 8 = 3 ∧ (5 * 13 * 13 : Nat) % 8 = 5 ∧
    179 % 9 ≠ 0 ∧ 179 % 49 ≠ 0 ∧
    (5 * 13 * 13 : Nat) % 9 ≠ 0 ∧ (5 * 13 * 13 : Nat) % 49 ≠ 0 ∧
    179 * (5 * 13 * 13) = (895 : Nat) * (13 * 13) ∧
    13 ≠ (1 : Nat) := by decide

/-- At `N = 2^18`, a surviving conductor 5 reaches over 99.9% of the discriminant cut-off. -/
theorem filtered_witness_near_cutoff :
    25 * 5099 + 134669 = (2 : Nat) ^ 18 ∧
    5099 % 8 = 3 ∧ 134669 % 8 = 5 ∧
    (25 * 5099 : Nat) % 9 ≠ 0 ∧ (25 * 5099 : Nat) % 49 ≠ 0 ∧
    134669 % 9 ≠ 0 ∧ 134669 % 49 ≠ 0 ∧
    999 * ((2 : Nat) ^ 18)^2 < 1000 * 100 * (5099 * 134669) ∧
    100 * (5099 * 134669) < ((2 : Nat) ^ 18)^2 := by decide

end GoldbachCMHecke

#print axioms GoldbachCMHecke.conductor_one_of_discriminant
#print axioms GoldbachCMHecke.conjugate_fixed_iff_scalar
#print axioms GoldbachCMHecke.filtered_witness_1024
#print axioms GoldbachCMHecke.filtered_witness_near_cutoff
