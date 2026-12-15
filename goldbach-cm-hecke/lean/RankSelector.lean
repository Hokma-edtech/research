import Lean

set_option autoImplicit false

/-!
The input is a list of additive weights, one for each distinct prime of
a nontrivial squarefree complement. No prime distribution or class-field
hypotheses are used in the finite-difference calculation below.
-/

namespace GoldbachCMHecke.Selector
open Lean.Grind

variable {A : Type} [IntModule A]

def total : List A → A
  | [] => 0
  | a :: xs => a + total xs

/-- Multiplication by (-1)^j. -/
def sign : Nat → A → A
  | 0, x => x
  | n + 1, x => -sign n x

private theorem sign_sub (n : Nat) (a b : A) :
    sign n (a - b) = sign n a - sign n b := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [sign, ih]; grind

/-- Subsets contribute with alternating signs, each selected weight
subtracted twice from the argument. For a_i = log q_i and x = log b,
the argument for divisor d is log(b/d²). -/
def diff : List A → (A → A) → A → A
  | [], f, x => f x
  | a :: xs, f, x => diff xs f x - diff xs f (x - (a + a))

theorem complement (xs : List A) (f : A → A) (x : A) :
    diff xs (fun y => f (-y)) x =
      sign xs.length (diff xs f (total xs + total xs - x)) := by
  induction xs generalizing x with
  | nil =>
    simp only [diff, total, List.length_nil, sign]
    exact congrArg f (by grind)
  | cons a xs ih =>
    simp only [diff, ih, total, List.length_cons, sign, sign_sub]
    rw [show a + total xs + (a + total xs) - x - (a + a) =
      total xs + total xs - x by grind,
      show a + total xs + (a + total xs) - x =
      total xs + total xs - (x - (a + a)) by grind]
    grind

private theorem remove_clip (xs : List A) (clip : A → A)
    (hc : ∀ x, clip x - clip (-x) = x) (x : A) :
    diff xs clip x - diff xs (fun y => clip (-y)) x = diff xs id x := by
  induction xs generalizing x with
  | nil => exact hc x
  | cons a xs ih =>
    simp only [diff]
    have h₁ := ih x
    have h₂ := ih (x - (a + a))
    grind

private theorem affine_constant (a : A) (xs : List A) (x y : A) :
    diff (a :: xs) id x = diff (a :: xs) id y := by
  induction xs generalizing a x y with
  | nil => simp only [diff, id]; grind
  | cons b xs ih =>
    change diff (b :: xs) id x - diff (b :: xs) id (x - (a + a)) =
      diff (b :: xs) id y - diff (b :: xs) id (y - (a + a))
    rw [ih b x y, ih b (x - (a + a)) (y - (a + a))]

def weight (clip : A → A) (xs : List A) : A := diff xs clip (total xs)

/-- The centered weight plus its twist by (-1)^(j-1) isolates rank zero.
The external genus identification is j = d₂(B)+1. This identity works for
any additive weights, not just logarithms. -/
theorem isolate (clip : A → A) (hc : ∀ x, clip x - clip (-x) = x)
    (a : A) (xs : List A) :
    weight clip (a :: xs) + sign xs.length (weight clip (a :: xs)) =
      if xs.length = 0 then a + a else 0 := by
  have h := remove_clip (a :: xs) clip hc (total (a :: xs))
  rw [complement, show total (a :: xs) + total (a :: xs) - total (a :: xs) =
    total (a :: xs) by grind, List.length_cons, sign] at h
  unfold weight
  rw [show ∀ x y : A, x + y = x - -y from by intros; grind, h]
  cases xs with
  | nil => simp only [diff, id, List.length_nil, ↓reduceIte]; grind
  | cons b ys =>
    rw [diff, affine_constant b ys _ (total (a :: b :: ys) - (a + a))]
    simp; grind

/-- If the sum of both moments does not vanish, some complement has one
factor. The family may contain repetitions and need not be central. -/
theorem witness_of_moment (clip : A → A) (hc : ∀ x, clip x - clip (-x) = x)
    (rows : List (A × List A))
    (hne : total (rows.map fun r => weight clip (r.1 :: r.2)) +
      total (rows.map fun r => sign r.2.length (weight clip (r.1 :: r.2))) ≠ 0) :
    ∃ r ∈ rows, r.2.length = 0 := by
  induction rows with
  | nil => simp [total] at hne; grind
  | cons r rs ih =>
    by_cases h : r.2.length = 0
    · exact ⟨r, by simp, h⟩
    have hr := isolate clip hc r.1 r.2
    simp only [h, ↓reduceIte] at hr
    simp only [List.map_cons, total] at hne
    obtain ⟨s, hs, he⟩ := ih (by grind)
    exact ⟨s, List.mem_cons_of_mem _ hs, he⟩

theorem int_clip (x : Int) : max x 0 - max (-x) 0 = x := by omega

def IsPrime (n : Nat) : Prop :=
  2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n

structure Candidate (N : Nat) where
  p : Nat
  q : Nat
  rest : List Nat
  pp : IsPrime p
  qp : IsPrime q
  factors : ∀ t ∈ rest, IsPrime t
  squarefree : (q :: rest).Nodup
  sum : p + q * rest.prod = N
  sectorP : p % 8 = 3
  sectorB : (q * rest.prod) % 8 = 5

def row {N : Nat} (w : Nat → Nat → A) (c : Candidate N) : A × List A :=
  (w c.p c.q, c.rest.map (w c.p))

/-- For the real formula use w p q = log p * log q. Nonvanishing
is a hypothesis. No positivity or completeness of the sample is assumed. -/
theorem sector_pair_of_moment {N : Nat} (cs : List (Candidate N))
    (w : Nat → Nat → A) (clip : A → A) (hc : ∀ x, clip x - clip (-x) = x)
    (hne : total ((cs.map (row w)).map fun r => weight clip (r.1 :: r.2)) +
      total ((cs.map (row w)).map fun r => sign r.2.length (weight clip (r.1 :: r.2))) ≠ 0) :
    ∃ p q : Nat, IsPrime p ∧ IsPrime q ∧ p % 8 = 3 ∧ q % 8 = 5 ∧ p + q = N := by
  obtain ⟨r, hr, he⟩ := witness_of_moment clip hc _ hne
  obtain ⟨c, _, rfl⟩ := List.mem_map.mp hr
  have hempty : c.rest = [] := List.length_eq_zero_iff.mp (by simpa [row] using he)
  exact ⟨c.p, c.q, c.pp, c.qp, c.sectorP, by simpa [hempty] using c.sectorB,
    by simpa [hempty] using c.sum⟩

end GoldbachCMHecke.Selector

#print axioms GoldbachCMHecke.Selector.isolate
#print axioms GoldbachCMHecke.Selector.witness_of_moment
#print axioms GoldbachCMHecke.Selector.sector_pair_of_moment
