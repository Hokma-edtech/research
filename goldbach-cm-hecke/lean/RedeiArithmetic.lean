import Lean

set_option autoImplicit false

/-!
Arithmetic of the Frobenius and Rédei constructions for N = 2^(2^(r-1)+2).
Ideal-theoretic input and reciprocity are explicit hypotheses below.
-/

namespace GoldbachCMHecke.RedeiArithmetic

def k (r : Nat) : Nat := 2 ^ (r - 1)
def N (r : Nat) : Int := 2 ^ (k r + 2)
def D (r : Nat) (p : Int) : Int := -p * (N r - p)
def t (r : Nat) (p : Int) : Int := 2 ^ (k r + 1) - p

variable {r : Nat} {p : Int}

theorem twice_k (hr : 2 ≤ r) : k r + k r = 2 ^ r := by
  unfold k
  calc
    _ = 2 ^ (r - 1) * 2 := by omega
    _ = _ := by rw [← Nat.pow_succ, show (r - 1).succ = r by omega]

/-- An explicit square root valid at every level r ≥ 2. -/
def root (r : Nat) : Int := 2 ^ (2 ^ (r - 2) + 1 : Nat)

theorem square_N (hr : 2 ≤ r) : N r = root r * root r := by
  unfold N root k
  rw [← Int.pow_add]
  have h : 2 ^ (r - 1) = 2 ^ (r - 2) * 2 := by
    rw [← Nat.pow_succ, show (r - 2).succ = r - 1 by omega]
  congr 1
  omega

/-- Four times the norms of (t + √D)/2 and (p + √D)/2. -/
theorem norm_identities (hr : 2 ≤ r) (p : Int) :
    t r p * t r p - D r p = 4 * 2 ^ (2 ^ r : Nat) ∧
    p * p - D r p = 4 * p * 2 ^ k r := by
  unfold t D N
  rw [← twice_k hr, Int.pow_add 2 (k r) (k r), Int.pow_add 2 (k r) 2,
    Int.pow_add 2 (k r) 1]
  constructor <;> grind

theorem half_mod_eight (hr : 2 ≤ r) : (2 : Int) ^ (k r + 1) % 8 = 0 := by
  have hk : 2 ≤ k r := Nat.pow_le_pow_right (n := 2) (i := 1) (by decide) (by omega)
  have he : k r + 1 = 3 + (k r - 2) := by omega
  rw [he, Int.pow_add]
  exact Int.emod_eq_zero_of_dvd ⟨_, rfl⟩

theorem sector (hr : 2 ≤ r) (hp : p % 8 = 3) :
    t r p % 8 = 5 ∧ (N r - p) % 8 = 5 ∧ D r p % 8 = 1 := by
  have hh := half_mod_eight hr
  have hn : N r % 8 = 0 := by
    unfold N
    rw [Int.pow_succ]
    omega
  have hb : (N r - p) % 8 = 5 := by omega
  refine ⟨by unfold t; omega, hb, ?_⟩
  unfold D
  rw [Int.mul_emod, hb, show -p % 8 = 5 by omega]
  decide

private theorem square_mod_eight (z : Int) :
    z*z % 8 = 0 ∨ z*z % 8 = 1 ∨ z*z % 8 = 4 := by
  rw [Int.mul_emod]
  have h : z % 8 = 0 ∨ z % 8 = 1 ∨ z % 8 = 2 ∨ z % 8 = 3 ∨
      z % 8 = 4 ∨ z % 8 = 5 ∨ z % 8 = 6 ∨ z % 8 = 7 := by omega
  rcases h with h|h|h|h|h|h|h|h <;> rw [h] <;> decide

/-- Even without assuming the trace z is odd, neither sign can occur. -/
theorem trace_obstruction (hr : 2 ≤ r) (hp : p % 8 = 3) (z : Int) :
    t r p ≠ z*z - 2 ^ (k r + 1) ∧ t r p ≠ -(z*z - 2 ^ (k r + 1)) := by
  have ht := (sector hr hp).1
  have hh := half_mod_eight hr
  have hz := square_mod_eight z
  omega

private theorem odd_divisor_pow_two (d s : Nat) (ho : d % 2 = 1)
    (hd : d ∣ 2 ^ s) : d = 1 := by
  induction s with
  | zero => exact Nat.eq_one_of_dvd_one hd
  | succ s ih =>
    obtain ⟨u, hu⟩ := hd
    rw [Nat.pow_succ] at hu
    have he : u % 2 = 0 := by
      have h := congrArg (fun a : Nat => a % 2) hu
      change (2^s * 2) % 2 = (d * u) % 2 at h
      rw [Nat.mul_mod d, ho, Nat.one_mul] at h
      omega
    apply ih
    refine ⟨u / 2, ?_⟩
    have heq : u = u / 2 * 2 := by omega
    rw [heq, ← Nat.mul_assoc] at hu
    exact Nat.mul_right_cancel (by decide) hu

/-- The order argument modulo the two ideal-theoretic implications:
π gives annihilation by 2^r, and principality at k yields a signed square.
No conclusion about ideal factorization itself is being assumed silently. -/
theorem exact_order (hr : 2 ≤ r) (hp : p % 8 = 3) (d : Nat) (hd : d ∣ 2 ^ r)
    (hsq : d ∣ k r → ∃ z : Int,
      t r p = z*z - 2 ^ (k r + 1) ∨ t r p = -(z*z - 2 ^ (k r + 1))) :
    d = 2 ^ r := by
  obtain ⟨u, hu⟩ := hd
  by_cases he : u % 2 = 0
  · have hd' : d ∣ k r := by
      refine ⟨u / 2, ?_⟩
      have heq : u = u / 2 * 2 := by omega
      rw [heq, ← Nat.mul_assoc, ← twice_k hr] at hu
      omega
    obtain ⟨z, hz⟩ := hsq hd'
    exact False.elim (hz.elim (trace_obstruction hr hp z).1 (trace_obstruction hr hp z).2)
  · have hu1 := odd_divisor_pow_two u r (by omega) ⟨d, hu.trans (Nat.mul_comm d u)⟩
    rw [hu1, Nat.mul_one] at hu
    exact hu.symm

/-- This works for every odd divisor q > 1 of b, including composite ones. -/
theorem nonzero_square_mod_q (hr : 2 ≤ r) {q : Nat} (hq : 1 < q)
    (ho : q % 2 = 1) (hd : (q : Int) ∣ N r - p) :
    p % (q : Int) ≠ 0 ∧ (root r * root r) % (q : Int) = p % (q : Int) := by
  constructor
  · intro h
    have hqN : (q : Int) ∣ N r := by
      have he := Int.dvd_add hd (Int.dvd_iff_emod_eq_zero.mpr h)
      rwa [show N r - p + p = N r by omega] at he
    have hqN' : q ∣ 2 ^ (k r + 2) := by
      rw [← Int.natCast_dvd_natCast, Int.natCast_pow]
      exact hqN
    have hq1 := odd_divisor_pow_two _ _ ho hqN'
    omega
  · rw [← square_N hr, Int.emod_eq_emod_iff_emod_sub_eq_zero]
    exact Int.emod_eq_zero_of_dvd hd

end GoldbachCMHecke.RedeiArithmetic
