import Lean

set_option autoImplicit false

namespace GoldbachCMHecke

/-- Exponent in the manuscript's sequence of powers of two. -/
def exponent (r : Nat) : Nat := 2 ^ (r - 1) + 2

private theorem pow_two_mod_28 (k : Nat) :
    (2 ^ (2 + k)) % 28 = 4 ∨ (2 ^ (2 + k)) % 28 = 8 ∨
      (2 ^ (2 + k)) % 28 = 16 := by
  induction k with
  | zero => decide
  | succ k ih =>
    rw [show 2 + k.succ = 2 + k + 1 by omega, Nat.pow_succ, Nat.mul_mod]
    rcases ih with h | h | h <;> simp [h]

theorem exponent_mod_28 (r : Nat) (hr : 4 ≤ r) :
    exponent r % 28 = 6 ∨ exponent r % 28 = 10 ∨ exponent r % 28 = 18 := by
  have h := pow_two_mod_28 (r - 3)
  rw [show 2 + (r - 3) = r - 1 by omega] at h
  unfold exponent
  rcases h with h | h | h <;> omega

private theorem exponent_at_least_eight (r : Nat) (hr : 4 ≤ r) :
    8 ≤ exponent r := by
  have hp : 0 < (2 : Nat) ^ (r - 4) := Nat.pow_pos (by decide)
  unfold exponent
  rw [show r - 1 = 3 + (r - 4) by omega, Nat.pow_add]
  change 8 ≤ 8 * (2 : Nat) ^ (r - 4) + 2
  omega

private theorem repeat_period (a : Nat → Bool)
    (period : ∀ s, 8 ≤ s → a (s + 28) = a s)
    (s k : Nat) (hs : 8 ≤ s) : a (s + 28 * k) = a s := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [show s + 28 * k.succ = (s + 28 * k) + 28 by omega, period _ (by omega), ih]

/-- A coefficient identity for the two powers of U₂ implies period 28 on dyadic indices. -/
theorem period_of_coefficient_identity (coeff : Nat → Bool)
    (identity : ∀ n, coeff (2 ^ 36 * n) = coeff (2 ^ 8 * n))
    (s : Nat) (hs : 8 ≤ s) : coeff (2 ^ (s + 28)) = coeff (2 ^ s) := by
  have h := identity (2 ^ (s - 8))
  simpa only [← Nat.pow_add, show 36 + (s - 8) = s + 28 by omega,
    show 8 + (s - 8) = s by omega] using h

private theorem family_of_exponent_period (a : Nat → Bool)
    (period : ∀ s, 8 ≤ s → a (s + 28) = a s)
    (h6 : a 6 = true) (h10 : a 10 = true)
    (h18 : a 18 = true) (h34 : a 34 = true)
    (r : Nat) (hr : 3 ≤ r) : a (exponent r) = true := by
  by_cases h : r = 3
  · subst r
    exact h6
  have hr4 : 4 ≤ r := by omega
  have hs := exponent_at_least_eight r hr4
  let j := 8 + (exponent r - 8) % 28
  have hdecomp : exponent r = j + 28 * ((exponent r - 8) / 28) := by
    dsimp [j]
    omega
  have hreduce := repeat_period a period j ((exponent r - 8) / 28) (by
      dsimp [j]
      omega)
  have hrepr : j = 10 ∨ j = 18 ∨ j = 34 := by
    dsimp [j]
    rcases exponent_mod_28 r hr4 with hx | hx | hx <;> omega
  rw [hdecomp, hreduce]
  rcases hrepr with hx | hx | hx
  · exact hx ▸ h10
  · exact hx ▸ h18
  · exact hx ▸ h34

/-- The manuscript's coefficient identity and four finite evaluations imply
non-annulation on the family. The finite data are explicit hypotheses. -/
theorem family_of_periodic_coefficients (coeff : Nat → Bool)
    (identity : ∀ n, coeff (2 ^ 36 * n) = coeff (2 ^ 8 * n))
    (h6 : coeff (2 ^ 6) = true) (h10 : coeff (2 ^ 10) = true)
    (h18 : coeff (2 ^ 18) = true) (h34 : coeff (2 ^ 34) = true)
    (r : Nat) (hr : 3 ≤ r) : coeff (2 ^ exponent r) = true :=
  family_of_exponent_period (fun s => coeff (2 ^ s))
    (period_of_coefficient_identity coeff identity) h6 h10 h18 h34 r hr

/-- Exponents below the leading degree of the exact transfer relation. -/
def transferLags : List Nat := [16, 18, 19, 20, 22, 25, 27, 31, 33, 34, 42, 45, 47, 51, 52, 53,
  55, 56, 58, 60, 61, 64, 65, 66, 68, 70, 71, 75, 76, 77, 78, 79,
  81, 82, 84, 86, 87, 91, 92, 93, 95, 99, 100, 101, 103]

private def xorValues (f : Nat → Bool) : List Nat → Bool
  | [] => false
  | k :: ks => Bool.xor (f k) (xorValues f ks)

private theorem xorValues_congr (f g : Nat → Bool) (ks : List Nat)
    (h : ∀ k ∈ ks, f k = g k) : xorValues f ks = xorValues g ks := by
  induction ks with
  | nil => rfl
  | cons k ks ih =>
    have head := h k (by simp)
    have tail := ih (fun j hj => h j (by simp [hj]))
    simp only [xorValues, head, tail]

private theorem transferLag_lt (k : Nat) (hk : k ∈ transferLags) : k < 104 := by
  have hall : transferLags.all (fun k => decide (k < 104)) = true := by decide
  exact of_decide_eq_true (List.all_eq_true.mp hall k hk)

/-- The recurrence checked on the entire transfer space, evaluated at its root. -/
def RootRecurrence (a : Nat → Bool) : Prop :=
  ∀ n, a (n + 104) = xorValues (fun k => a (n + k)) transferLags

/-- The 104 equalities on the root values certify the entire eventual period. -/
theorem period_of_root_recurrence (a : Nat → Bool) (hrec : RootRecurrence a)
    (seeds : ∀ j, 5 ≤ j → j < 109 → a (j + 28) = a j) :
    ∀ j, 5 ≤ j → a (j + 28) = a j := by
  intro j
  induction j using Nat.strongRecOn with
  | ind j ih =>
    intro hj
    by_cases h : j < 109
    · exact seeds j hj h
    let offset := j - 104
    have hright := hrec offset
    have hleft := hrec (offset + 28)
    rw [show offset + 104 = j by omega] at hright
    rw [show offset + 28 + 104 = j + 28 by omega] at hleft
    rw [hleft, hright]
    apply xorValues_congr
    intro k hk
    have hlt := transferLag_lt k hk
    rw [show offset + 28 + k = offset + k + 28 by omega]
    exact ih (offset + k) (by omega) (by omega)

/-- The independent transfer certificate gives the family parity using its
relation, period seeds, and four individual evaluations. -/
theorem family_of_root_recurrence (a : Nat → Bool) (hrec : RootRecurrence a)
    (seeds : ∀ j, 5 ≤ j → j < 109 → a (j + 28) = a j)
    (h3 : a 3 = true) (h7 : a 7 = true)
    (h15 : a 15 = true) (h31 : a 31 = true)
    (r : Nat) (hr : 3 ≤ r) : a (exponent r - 3) = true := by
  apply family_of_exponent_period (fun s => a (s - 3)) _ h3 h7 h15 h31 r hr
  intro s hs
  change a ((s + 28) - 3) = a (s - 3)
  rw [show s + 28 - 3 = (s - 3) + 28 by omega]
  exact period_of_root_recurrence a hrec seeds (s - 3) (by omega)

end GoldbachCMHecke

#print axioms GoldbachCMHecke.family_of_periodic_coefficients
#print axioms GoldbachCMHecke.family_of_root_recurrence
