import Lean

set_option autoImplicit false

/-!
The cyclic quotient in the Rédei note. An IntModule is an abelian group with
integer multiples. We work with an arbitrary presentation of B as a quotient
of C, so no finite group classification or splitting assumption is needed.
-/

namespace GoldbachCMHecke.Residual
open Lean.Grind

variable {C B : Type} [IntModule C] [IntModule B]

structure CyclicProjection (g : C) (π : C → B) : Prop where
  add : ∀ x y, π (x + y) = π x + π y
  onto : Function.Surjective π
  kernel : ∀ x, π x = 0 ↔ ∃ n : Int, x = n • g

def Primitive (g : C) : Prop := ¬ ∃ a : C, g = a + a

/-- The class of g mod 2C is represented by an element killed by 2
exactly when 2g belongs to 4C. -/
theorem twice_in_four_iff (g : C) :
    (∃ a : C, g + g = (a + a) + (a + a)) ↔
    ∃ t a : C, t + t = 0 ∧ g = t + (a + a) := by
  constructor
  · intro ⟨a, ha⟩
    exact ⟨g - (a + a), a, by grind, by grind⟩
  · intro ⟨t, a, ht, h⟩
    exact ⟨a, by grind⟩

variable {g : C} {π : C → B}

theorem CyclicProjection.sub (P : CyclicProjection g π) (x y : C) :
    π (x - y) = π x - π y := by
  have h := P.add (x - y) y
  rw [show x - y + y = x by grind] at h
  grind

/-- If an even element of C is a multiple of a primitive g, its integer
coefficient must be even. This also covers negative multiples. -/
theorem even_coefficient (hg : Primitive g) (x : C) (n : Int)
    (h : x + x = n • g) : ∃ k : Int, n = k + k := by
  by_cases he : n = n / 2 + n / 2
  · exact ⟨n / 2, he⟩
  have ho : n = n / 2 + n / 2 + 1 := by omega
  rw [ho, IntModule.add_zsmul, IntModule.add_zsmul, IntModule.one_zsmul] at h
  exact False.elim (hg ⟨x - (n / 2) • g, by grind⟩)

/-- Surjectivity of the restriction C[2] → B[2]. -/
theorem CyclicProjection.lift_two_torsion (P : CyclicProjection g π) (hg : Primitive g)
    (b : B) (hb : b + b = 0) : ∃ t : C, t + t = 0 ∧ π t = b := by
  obtain ⟨x, rfl⟩ := P.onto b
  obtain ⟨n, hn⟩ := (P.kernel (x + x)).mp ((P.add _ _).trans hb)
  obtain ⟨k, rfl⟩ := even_coefficient hg _ _ hn
  rw [IntModule.add_zsmul] at hn
  have hk := (P.kernel (k • g)).mpr ⟨k, rfl⟩
  exact ⟨x - k • g, by grind, by rw [P.sub, hk]; grind⟩

/-- Representatives x stand for 2x in 2C/4C. -/
def fourRel (C : Type) [IntModule C] : Setoid C where
  r x y := ∃ a : C, (x - y) + (x - y) = (a + a) + (a + a)
  iseqv := by
    constructor
    · exact fun _ => ⟨0, by grind⟩
    · intro x y ⟨a, ha⟩
      exact ⟨-a, by grind⟩
    · intro x y z ⟨a, ha⟩ ⟨b, hb⟩
      refine ⟨a + b, ?_⟩
      calc
        _ = ((x-y) + (x-y)) + ((y-z) + (y-z)) := by grind
        _ = _ := by rw [ha, hb]; grind

def q4 (x : C) : Quotient (fourRel C) := Quotient.mk _ x

theorem q4_eq (x y : C) : q4 x = q4 y ↔
    ∃ t a : C, t + t = 0 ∧ x - y = t + (a + a) := by
  exact Iff.trans ⟨Quotient.exact, Quotient.sound⟩ (twice_in_four_iff (x - y))

/-- The map x ↦ 2π(x) mod 4B is onto. -/
theorem CyclicProjection.onto_four (P : CyclicProjection g π) :
    Function.Surjective (fun x => q4 (π x)) := by
  intro q
  refine Quotient.inductionOn q ?_
  intro b
  obtain ⟨x, rfl⟩ := P.onto b
  exact ⟨x, rfl⟩

/-- The fibres of C → 2B/4B are precisely the cosets of C[2] + 2C + ℤg.
This is the quotient by the augmented image in C/2C. -/
theorem CyclicProjection.augmented_criterion (P : CyclicProjection g π)
    (hg : Primitive g) (x y : C) :
    q4 (π x) = q4 (π y) ↔
    ∃ (t a : C) (n : Int), t + t = 0 ∧ x - y = t + (a + a) + n • g := by
  rw [q4_eq]
  constructor
  · intro ⟨s, b, hs, h⟩
    obtain ⟨t, ht, rfl⟩ := P.lift_two_torsion hg s hs
    obtain ⟨a, rfl⟩ := P.onto b
    have he : π (x - y - (t + (a + a))) = 0 := by
      rw [P.sub, P.sub, P.add, P.add, h]
      grind
    obtain ⟨n, hn⟩ := (P.kernel _).mp he
    exact ⟨t, a, n, ht, by rw [← hn]; grind⟩
  · intro ⟨t, a, n, ht, h⟩
    have h₀ : π (0 : C) = 0 := (P.kernel _).mpr ⟨0, (IntModule.zero_zsmul g).symm⟩
    have hn : π (n • g) = 0 := (P.kernel _).mpr ⟨n, rfl⟩
    refine ⟨π t, π a, by rw [← P.add, ht, h₀], ?_⟩
    rw [← P.sub, h, P.add, P.add, P.add, hn]
    grind

private theorem q4_shift (x y z : C) : q4 (x + z) = q4 (y + z) ↔ q4 x = q4 y := by
  rw [q4_eq, q4_eq, show x + z - (y + z) = x - y by grind]

private theorem q4_fixed (x : C) : q4 x = q4 (x + g) ↔
    ∃ t a : C, t + t = 0 ∧ g = t + (a + a) := by
  rw [eq_comm, q4_eq, show x + g - x = g by grind]

/-- A class modulo 4 on the residual side has at most two preimages
among the classes of 2C/4C. -/
theorem CyclicProjection.two_lifts (P : CyclicProjection g π) (hg : Primitive g)
    (x y : C) : q4 (π x) = q4 (π y) ↔ q4 x = q4 y ∨ q4 x = q4 (y + g) := by
  rw [P.augmented_criterion hg, q4_eq, q4_eq]
  constructor
  · intro ⟨t, a, n, ht, h⟩
    by_cases he : n = n / 2 + n / 2
    · rw [he, IntModule.add_zsmul] at h
      left
      exact ⟨t, a + (n / 2) • g, ht, by rw [h]; grind⟩
    · have ho : n = n / 2 + n / 2 + 1 := by omega
      rw [ho, IntModule.add_zsmul, IntModule.add_zsmul, IntModule.one_zsmul] at h
      right
      refine ⟨t, a + (n / 2) • g, ht, ?_⟩
      rw [show x - (y + g) = x - y - g by grind, h]
      grind
  · intro h
    rcases h with ⟨t, a, ht, h⟩ | ⟨t, a, ht, h⟩
    · exact ⟨t, a, 0, ht, by rw [IntModule.zero_zsmul]; grind⟩
    · exact ⟨t, a, 1, ht, by rw [IntModule.one_zsmul, ← h]; grind⟩

/-- A finite set has size n if it admits an exhaustive enumeration
without repetitions of length n. -/
def HasSize (X : Type) (n : Nat) : Prop :=
  ∃ l : List X, l.Nodup ∧ (∀ x, x ∈ l) ∧ l.length = n

theorem HasSize.unique {X : Type} {m n : Nat} (hm : HasSize X m) (hn : HasSize X n) :
    m = n := by
  obtain ⟨l, hl, al, rfl⟩ := hm
  obtain ⟨k, hk, ak, rfl⟩ := hn
  exact Nat.le_antisymm (hl.length_le_of_subset fun x _ => ak x)
    (hk.length_le_of_subset fun x _ => al x)

private theorem map_nodup {X Y : Type} {l : List X} (h : l.Nodup)
    {f : X → Y} (hf : Function.Injective f) : (l.map f).Nodup := by
  unfold List.Nodup at *
  exact List.pairwise_map.mpr (h.imp fun hne e => hne (hf e))

def HasFourRank (C : Type) [IntModule C] (d : Nat) : Prop :=
  HasSize (Quotient (fourRel C)) (2 ^ d)

theorem HasSize.pow_unique {X : Type} {m n : Nat} (hm : HasSize X (2 ^ m))
    (hn : HasSize X (2 ^ n)) : m = n := by
  have h := hm.unique hn
  exact Nat.le_antisymm
    ((Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp (Nat.le_of_eq h))
    ((Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp (Nat.le_of_eq h.symm))

open scoped Classical in
private theorem count_lifts {X Y : Type} (Q : C → X) (R : C → Y)
    (hQ : Function.Surjective Q) (hR : Function.Surjective R)
    (lifts : ∀ x y, R x = R y ↔ Q x = Q y ∨ Q x = Q (y + g))
    (shift : ∀ x y, Q (x + g) = Q (y + g) ↔ Q x = Q y)
    (F : Prop) (fixed : ∀ x, Q x = Q (x + g) ↔ F)
    {dB : Nat} (hB : HasSize Y (2 ^ dB)) :
    HasSize X (2 ^ (dB + (if F then 0 else 1))) := by
  let s : Y → C := fun q => Classical.choose (hR q)
  have hs : ∀ q, R (s q) = q := fun q => Classical.choose_spec (hR q)
  let f := fun q => Q (s q)
  let k := fun q => Q (s q + g)
  have hf : Function.Injective f := by
    intro a b h
    exact (hs a).symm.trans (((lifts _ _).mpr (.inl h)).trans (hs b))
  have hk : Function.Injective k := by
    intro a b h
    exact hf ((shift _ _).mp h)
  have cover : ∀ z, ∃ q, z = f q ∨ z = k q := by
    intro z
    obtain ⟨x, rfl⟩ := hQ z
    exact ⟨R x, (lifts _ _).mp (hs _).symm⟩
  obtain ⟨l, hl, al, hlen⟩ := hB
  split
  · next h =>
      refine ⟨l.map f, map_nodup hl hf, ?_, by simp [hlen]⟩
      intro z
      obtain ⟨q, hq⟩ := cover z
      refine List.mem_map.mpr ⟨q, al q, ?_⟩
      exact hq.elim Eq.symm fun e => ((fixed (s q)).mpr h).trans e.symm
  · next h =>
      refine ⟨l.map f ++ l.map k, ?_, ?_, by simp [hlen, Nat.pow_succ, Nat.mul_two]⟩
      · refine List.nodup_append.mpr ⟨map_nodup hl hf, map_nodup hl hk, ?_⟩
        intro a ha b hb e
        obtain ⟨i, _, rfl⟩ := List.mem_map.mp ha
        obtain ⟨j, _, rfl⟩ := List.mem_map.mp hb
        have hij := (hs i).symm.trans (((lifts _ _).mpr (.inr e)).trans (hs j))
        subst j
        exact h ((fixed (s i)).mp e)
      · intro z
        obtain ⟨q, hq⟩ := cover z
        apply List.mem_append.mpr
        exact hq.imp (fun e => List.mem_map.mpr ⟨q, al q, e.symm⟩)
          (fun e => List.mem_map.mpr ⟨q, al q, e.symm⟩)

open scoped Classical in
/-- Cardinal form of the augmented-image lemma. For e ∈ E no rank
is lost. Otherwise d₄(C) = d₄(B) + 1. The proof counts the lifts
explicitly and does not assume that ℤg splits off C. -/
theorem CyclicProjection.four_rank (P : CyclicProjection g π) (hg : Primitive g)
    {dB dC : Nat} (hB : HasFourRank B dB) (hC : HasFourRank C dC) :
    dC = dB + (if ∃ t a : C, t + t = 0 ∧ g = t + (a + a) then 0 else 1) := by
  apply HasSize.pow_unique hC
  exact count_lifts q4 (fun x => q4 (π x)) (fun z => Quotient.inductionOn z fun x =>
    ⟨x, rfl⟩) P.onto_four (P.two_lifts hg) (fun x y => q4_shift x y g) _ q4_fixed hB

/-- Congruence modulo 2C. -/
def twoRel (C : Type) [IntModule C] : Setoid C where
  r x y := ∃ a : C, x - y = a + a
  iseqv := by
    constructor
    · exact fun _ => ⟨0, by grind⟩
    · intro x y ⟨a, ha⟩
      exact ⟨-a, by grind⟩
    · intro x y z ⟨a, ha⟩ ⟨b, hb⟩
      exact ⟨a + b, by rw [show x - z = x - y + (y - z) by grind, ha, hb]; grind⟩

def q2 (x : C) : Quotient (twoRel C) := Quotient.mk _ x

def HasTwoRank (C : Type) [IntModule C] (d : Nat) : Prop :=
  HasSize (Quotient (twoRel C)) (2 ^ d)

theorem q2_eq (x y : C) : q2 x = q2 y ↔ ∃ a : C, x - y = a + a :=
  ⟨Quotient.exact, fun h => Quotient.sound (s := twoRel C) h⟩

theorem CyclicProjection.mod_two (P : CyclicProjection g π) (x y : C) :
    q2 (π x) = q2 (π y) ↔ q2 x = q2 y ∨ q2 x = q2 (y + g) := by
  rw [q2_eq, q2_eq, q2_eq]
  constructor
  · intro ⟨b, hb⟩
    obtain ⟨a, rfl⟩ := P.onto b
    have he : π (x - y - (a + a)) = 0 := by rw [P.sub, P.sub, P.add, hb]; grind
    obtain ⟨n, hn⟩ := (P.kernel _).mp he
    have h : x - y = a + a + n • g := by rw [← hn]; grind
    by_cases he : n = n / 2 + n / 2
    · rw [he, IntModule.add_zsmul] at h
      exact .inl ⟨a + (n / 2) • g, by rw [h]; grind⟩
    · have ho : n = n / 2 + n / 2 + 1 := by omega
      rw [ho, IntModule.add_zsmul, IntModule.add_zsmul, IntModule.one_zsmul] at h
      right
      refine ⟨a + (n / 2) • g, ?_⟩
      rw [show x - (y + g) = x - y - g by grind, h]
      grind
  · intro h
    rcases h with ⟨a, ha⟩ | ⟨a, ha⟩
    · exact ⟨π a, by rw [← P.sub, ha, P.add]⟩
    · have h₀ : π g = 0 := (P.kernel g).mpr ⟨1, (IntModule.one_zsmul g).symm⟩
      have h := congrArg π ha
      rw [P.sub, P.add, P.add, h₀] at h
      exact ⟨π a, by grind⟩

/-- In the primitive case every class of B/2B has two lifts in C/2C. -/
theorem CyclicProjection.two_rank (P : CyclicProjection g π) (hg : Primitive g)
    {dB dC : Nat} (hB : HasTwoRank B dB) (hC : HasTwoRank C dC) :
    dC = dB + 1 := by
  have hQ : Function.Surjective (@q2 C _) := fun z => Quotient.inductionOn z fun x => ⟨x, rfl⟩
  have hR : Function.Surjective (fun x => q2 (π x)) := by
    intro z
    refine Quotient.inductionOn z ?_
    intro b
    obtain ⟨x, rfl⟩ := P.onto b
    exact ⟨x, rfl⟩
  have shift : ∀ x y, q2 (x + g) = q2 (y + g) ↔ q2 x = q2 y := by
    intro x y
    rw [q2_eq, q2_eq, show x + g - (y + g) = x - y by grind]
  have fixed : ∀ x, q2 x = q2 (x + g) ↔ False := by
    intro x
    rw [eq_comm, q2_eq, show x + g - x = g by grind]
    exact iff_false_intro hg
  have hs := count_lifts q2 (fun x => q2 (π x)) hQ hR P.mod_two shift False fixed hB
  simp only [ite_false] at hs
  exact HasSize.pow_unique hC hs

/-- If B has exponent dividing 2^n and B = 2B then B is trivial. -/
theorem trivial_of_doubling (onto : ∀ b : B, ∃ a, b = a + a)
    (n : Nat) (h : ∀ b : B, (2 : Int) ^ n • b = 0) : ∀ b : B, b = 0 := by
  induction n with
  | zero => simpa only [Int.pow_zero, IntModule.one_zsmul] using h
  | succ n ih =>
    apply ih
    intro b
    obtain ⟨a, rfl⟩ := onto b
    have ha := h a
    rw [Int.pow_succ, show (2 : Int)^n * 2 = 2^n + 2^n by omega, IntModule.add_zsmul] at ha
    rw [IntModule.zsmul_add]
    exact ha

/-- The exact rank-one target when the genus theory supplies d₂(C) = j.
Only a power-of-two exponent bound on B is needed. -/
theorem CyclicProjection.trivial_iff (P : CyclicProjection g π) (hg : Primitive g)
    {j d : Nat} (hC : HasTwoRank C j) (hB : HasTwoRank B d)
    (n : Nat) (h : ∀ b : B, (2 : Int) ^ n • b = 0) :
    (∀ b : B, b = 0) ↔ j = 1 := by
  constructor
  · intro ht
    apply P.two_rank hg (dB := 0) _ hC
    refine ⟨[q2 (0 : B)], by simp, ?_, rfl⟩
    intro z
    refine Quotient.inductionOn z ?_
    intro b
    rw [ht b]
    exact List.mem_singleton.mpr rfl
  · intro hj
    have hd := P.two_rank hg hB hC
    have hd₀ : d = 0 := by omega
    subst d
    obtain ⟨l, _, allMem, hlen⟩ := hB
    obtain ⟨z, rfl⟩ := List.length_eq_one_iff.mp hlen
    refine trivial_of_doubling ?_ n h
    intro b
    have he : q2 b = q2 0 := (List.mem_singleton.mp (allMem (q2 b))).trans
      (List.mem_singleton.mp (allMem (q2 0))).symm
    rw [q2_eq, show b - 0 = b by grind] at he
    exact he

end GoldbachCMHecke.Residual
