import RankSelector

set_option autoImplicit false

namespace GoldbachCMHecke.Rough
open Lean.Grind
open GoldbachCMHecke.Selector (IsPrime)

/-- Local rough factor, with denominators cleared:
((p-2)/(p-1)) * (p/(p-1)) = p(p-2)/(p-1)^2. -/
theorem local_factor_invariance (p : Int) :
    ((p - 2) * p) * ((p - 1) * (p - 1)) =
      (p * (p - 2)) * ((p - 1) * (p - 1)) := by grind

/-- Squarefree local factor. The middle factor is 1-ρ(p) and
the leftmost factor is K_p; the only cancelled factor is positive. -/
theorem local_factor_squarefree_eq (p : Int) (hp : 3 ≤ p) :
    0 < p * (p - 1) - 1 ∧
    (p * (p - 1) - 1) * ((p * (p - 1) - 1) - (p - 1)) * p =
      (p * (p - 2)) * (p * (p - 1) - 1) * p := by
  constructor
  · have := Int.mul_nonneg (show 0 ≤ p - 3 by omega) (show 0 ≤ p + 2 by omega)
    have h : (p - 3) * (p + 2) = p * (p - 1) - 6 := by grind
    omega
  · grind

def Survives (z n : Nat) : Prop :=
  ∀ q ≤ z, IsPrime q → q ≠ 2 → ¬ q ∣ n

theorem prime_survives_rough_filter {b z : Nat} (hb : IsPrime b) (h : z < b) :
    Survives z b := by
  intro q hq hprime _ hdiv
  rcases hb.2 q hdiv with he | he
  · have := hprime.1
    omega
  · omega

/-- Separate the rough filter from the finite differences with the same cutoff. -/
theorem rough_selector_identity {A : Type} [IntModule A]
    (clip : A → A) (hc : ∀ x, clip x - clip (-x) = x)
    (R : Prop) [Decidable R] (a : A) (xs : List A) :
    (if R then Selector.weight clip (a :: xs) else 0) +
      (if R then Selector.sign xs.length (Selector.weight clip (a :: xs)) else 0) =
    if R ∧ xs.length = 0 then a + a else 0 := by
  by_cases h : R
  · simpa [h] using Selector.isolate clip hc a xs
  · simp [h]; grind

/-- k is recovered by taking gcd with the product of the sieve primes.
Once k is known, the factor [h²,d] is recovered by cancellation. -/
theorem rough_modulus_unique (P k₁ k₂ h₁ h₂ : Nat)
    (hpos : 0 < k₁) (hk₁ : k₁ ∣ P) (hk₂ : k₂ ∣ P)
    (cop₁ : Nat.Coprime h₁ P) (cop₂ : Nat.Coprime h₂ P)
    (h : k₁ * h₁ = k₂ * h₂) : k₁ = k₂ ∧ h₁ = h₂ := by
  have he := congrArg (fun x => Nat.gcd x P) h
  rw [cop₁.gcd_mul_right_cancel k₁, cop₂.gcd_mul_right_cancel k₂,
    Nat.gcd_eq_left hk₁, Nat.gcd_eq_left hk₂] at he
  exact ⟨he, Nat.mul_left_cancel hpos (he.symm ▸ h)⟩

/-- Conservation with the errors kept as explicit additive terms. -/
theorem signed_mass_conservation {A : Type} [IntModule A]
    (u v uFiltered vFiltered truncation error : A)
    (h : uFiltered + vFiltered = u + v + truncation) (hu : uFiltered = u + error) :
    vFiltered = v + (truncation - error) := by grind

export Selector (sector_pair_of_moment)

end GoldbachCMHecke.Rough
#print axioms GoldbachCMHecke.Rough.local_factor_squarefree_eq
#print axioms GoldbachCMHecke.Rough.signed_mass_conservation
