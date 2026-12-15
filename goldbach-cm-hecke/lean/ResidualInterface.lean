import RedeiArithmetic
import RedeiBlock
import ResidualGroup

set_option autoImplicit false

namespace GoldbachCMHecke.Redei

open Lean.Grind GoldbachCMHecke.Residual

variable {n : Nat} {C B : Type} [IntModule C] [IntModule B]

/-- External genus-theory input only. No ranks, residual-group data or
cardinalities are part of this interface. The columns are the images of the
ramified classes and their span is exactly the image of C[2]. -/
structure Genus (f : C → V (n+1)) (R : Matrix (n+1)) : Prop where
  plus : ∀ x y, f (x + y) = add (f x) (f y)
  lands : ∀ x, W (f x)
  onto : ∀ v, W v → ∃ x, f x = v
  kernel : ∀ x y, f x = f y ↔ ∃ a : C, x - y = a + a
  torsion : ∀ v, v ∈ span (List.ofFn R) ↔ ∃ t : C, t + t = 0 ∧ f t = v

variable {f : C → V (n+1)} {R : Matrix (n+1)} {g : C} {π : C → B}

private theorem column_in_span (xs : List (V n)) (x : V n) (h : x ∈ xs) :
    x ∈ span xs := by
  induction xs with
  | nil => contradiction
  | cons y ys ih =>
    rw [mem_span_cons]
    rcases List.mem_cons.mp h with rfl | hm
    · exact .inr ⟨zero, zero_mem _, add_zero _⟩
    · exact .inl (ih hm)

theorem Genus.balanced_columns (G : Genus f R) : balanced R := by
  intro i
  have hc := column_in_span (List.ofFn R) (R i) (List.mem_ofFn.mpr ⟨i, rfl⟩)
  obtain ⟨t, _, ht⟩ := (G.torsion _).mp hc
  rw [← ht]
  exact G.lands _

theorem Genus.primitive (G : Genus f R) (he : f g 0 = true) : Primitive g := by
  rintro ⟨a, rfl⟩
  rw [G.plus] at he
  exact Bool.false_ne_true ((Bool.xor_self (f a 0)).symm.trans he)

/-- Since k is even, the ramified-class identity already gives R₀ = 0.
No quadratic reciprocity is needed on this route. -/
theorem Genus.ramified_zero (G : Genus f R) (g : C) (r : Nat) (hr : 2 ≤ r)
    (h : R 0 = f (((RedeiArithmetic.k r : Nat) : Int) • g)) : R 0 = zero := by
  have hk : (RedeiArithmetic.k r : Int) = (2 : Int)^(r-2) + 2^(r-2) := by
    unfold RedeiArithmetic.k
    rw [Int.natCast_pow, Int.cast_ofNat_Int, show r - 1 = (r - 2) + 1 by omega,
      Int.pow_succ]
    omega
  rw [h, hk, IntModule.add_zsmul, G.plus]
  exact funext fun _ => Bool.xor_self _

/-- Alternative using the specified reciprocity law for the entries
of the first column. The supplied residue root is nonzero. -/
theorem Genus.reciprocity_zero (G : Genus f R) (r : Nat) (hr : 2 ≤ r)
    (p : Int) (q : Fin n → Nat) (hq : ∀ i, 1 < q i) (ho : ∀ i, q i % 2 = 1)
    (hd : ∀ i, (q i : Int) ∣ RedeiArithmetic.N r - p)
    (reciprocity : ∀ i, p % (q i : Int) ≠ 0 →
      (∃ x : Int, (x * x) % (q i : Int) = p % (q i : Int)) → R 0 i.succ = false) :
    R 0 = zero := by
  have ht : tail (R 0) = zero := by
    funext i
    have h := RedeiArithmetic.nonzero_square_mod_q hr (hq i) (ho i) (hd i)
    exact reciprocity i h.1 ⟨_, h.2⟩
  rw [← lift_tail (G.balanced_columns 0), ht, lift_zero]

theorem Genus.sub (G : Genus f R) (x y : C) : f (x - y) = add (f x) (f y) := by
  have h := G.plus (x - y) y
  rw [show x - y + y = x by grind] at h
  rw [add_comm (f x), h, add_comm (f (x-y)), add_cancel]

/-- The unaugmented Rédei image describes exactly the kernel of doubling
from C/2C to 2C/4C. -/
theorem Genus.four_eq (G : Genus f R) (x y : C) :
    q4 x = q4 y ↔ add (f x) (f y) ∈ span (List.ofFn R) := by
  rw [q4_eq, ← G.sub, G.torsion]
  constructor
  · rintro ⟨t, a, ht, h⟩
    exact ⟨t, ht, ((G.kernel _ _).mpr ⟨a, by rw [h]; grind⟩).symm⟩
  · rintro ⟨t, ht, h⟩
    obtain ⟨a, ha⟩ := (G.kernel _ _).mp h.symm
    exact ⟨t, a, ht, by rw [← ha]; grind⟩

private theorem add_mem_iff (e v : V n) (xs : List (V n)) :
    v ∈ span (e :: xs) ↔ v ∈ span xs ∨ add e v ∈ span xs := by
  rw [mem_span_cons]
  apply or_congr Iff.rfl
  constructor
  · rintro ⟨z, hz, rfl⟩
    rwa [add_cancel]
  · exact fun h => ⟨_, h, add_cancel _ _⟩

/-- The description of the residual kernel is a consequence of the
unaugmented genus data and the actual cyclic quotient. -/
theorem Genus.residual_four_eq (G : Genus f R) (P : CyclicProjection g π)
    (he : f g 0 = true) (x y : C) :
    q4 (π x) = q4 (π y) ↔ add (f x) (f y) ∈ span (f g :: List.ofFn R) := by
  rw [P.two_lifts (G.primitive he), G.four_eq, G.four_eq, G.plus, add_mem_iff]
  have h : add (f x) (add (f y) (f g)) = add (f g) (add (f x) (f y)) := by
    funext i
    exact (show ∀ a b c : Bool, (a ^^ (b ^^ c)) = (c ^^ (a ^^ b)) by decide) _ _ _
  rw [h]

/-- d₄(C) = n − rank M. -/
theorem Genus.four_rank (G : Genus f R) (h₀ : R 0 = zero) :
    HasFourRank C (n - rank (List.ofFn (block R))) := by
  have hs : ∀ {k} (xs : List (V k)), span (zero :: xs) = span xs := by
    intro k xs
    rw [span]
    exact ite_eq_left (zero_mem _)
  have h := augmented_quotient_card R h₀ G.balanced_columns zero parity_zero q4
    (fun b => Quotient.inductionOn b fun x => ⟨x, rfl⟩) f G.lands G.onto
    (fun x y => by rw [hs]; exact G.four_eq x y)
  change HasFourRank C (n - rank (zero :: List.ofFn (block R))) at h
  unfold rank at h ⊢
  rwa [hs] at h

/-- The residual formula d₄(B) = n − rank [M | e′]. In particular the
quotient size is proved without assuming that the cyclic subgroup splits. -/
theorem Genus.residual_four_rank (G : Genus f R) (P : CyclicProjection g π)
    (he : f g 0 = true) (h₀ : R 0 = zero) :
    HasFourRank B (n - rank (tail (f g) :: List.ofFn (block R))) :=
  augmented_quotient_card R h₀ G.balanced_columns (f g) (G.lands g)
    (fun x => q4 (π x)) P.onto_four f G.lands G.onto (G.residual_four_eq P he)

/-- The 2-rank of C follows from the genus coordinates alone. -/
theorem Genus.two_rank (G : Genus f R) : HasTwoRank C n := by
  let s := fun y => Classical.choose (G.onto (lift y) (lift_mem y))
  have hs : ∀ y, f (s y) = lift y := fun y => Classical.choose_spec (G.onto _ (lift_mem y))
  let v := fun y => q2 (s y)
  have hin : Function.Injective v := by
    intro a b h
    have he := (G.kernel _ _).mpr ((q2_eq _ _).mp h)
    rw [hs, hs] at he
    exact lift_inj he
  refine ⟨(vectors n).map v, ?_, ?_, by rw [List.length_map, vectors_length]⟩
  · unfold List.Nodup
    exact List.pairwise_map.mpr
      (List.Pairwise.imp (fun ne e => ne (hin e)) vectors_nodup)
  · intro b
    refine Quotient.inductionOn b ?_
    intro x
    exact List.mem_map.mpr ⟨tail (f x), vectors_complete _, (q2_eq _ _).mpr
      ((G.kernel _ _).mp ((hs _).trans (lift_tail (G.lands _))))⟩

/-- The 2-rank of B follows without assuming it exists in advance. -/
theorem Genus.residual_two_rank (G : Genus f R) (P : CyclicProjection g π)
    (he : f g 0 = true) : HasTwoRank B (n - 1) := by
  let s := fun y => Classical.choose (G.onto (lift y) (lift_mem y))
  have hs : ∀ y, f (s y) = lift y := fun y => Classical.choose_spec (G.onto _ (lift_mem y))
  let v := fun y => q2 (π (s y))
  have hv : ∀ b, ∃ y, v y = b := by
    intro b
    refine Quotient.inductionOn b ?_
    intro a
    obtain ⟨x, rfl⟩ := P.onto a
    exact ⟨tail (f x), (P.mod_two _ _).mpr (.inl ((q2_eq _ _).mpr
      ((G.kernel _ _).mp ((hs _).trans (lift_tail (G.lands _))))))⟩
  have hk : ∀ x y, v x = v y ↔ add x y ∈ span [tail (f g)] := by
    intro x y
    unfold v
    rw [P.mod_two, q2_eq, q2_eq, ← G.kernel, ← G.kernel, G.plus, hs, hs,
      mem_span_cons, span, List.mem_singleton]
    simp only [List.mem_singleton, exists_eq_left, add_zero]
    have heq : ∀ a b : V n, lift a = lift b ↔ a = b :=
      fun _ _ => ⟨lift_inj, congrArg lift⟩
    have hvv : ∀ a b c : V n, a = add b c ↔ c = add a b := by
      intro a b c
      constructor
      · intro h
        rw [h, add_comm (add b c), add_cancel]
      · intro h
        rw [h, add_comm a, add_cancel]
    rw [heq, ← lift_tail (G.lands g), ← lift_add, heq, hvv x y (tail (f g)), tail_lift]
    have hz := hvv x y zero
    rw [add_zero, eq_comm (a := zero)] at hz
    rw [hz]
  have hr : HasTwoRank B (n - rank [tail (f g)]) := quotient_card _ v hv hk
  have h := P.two_rank (G.primitive he) hr G.two_rank
  rwa [show n - 1 = n - rank [tail (f g)] by omega]

theorem Genus.trivial_iff (G : Genus f R) (P : CyclicProjection g π)
    (he : f g 0 = true) (k : Nat) (h : ∀ b : B, (2 : Int)^k • b = 0) :
    (∀ b : B, b = 0) ↔ n = 1 :=
  P.trivial_iff (G.primitive he) G.two_rank (G.residual_two_rank P he) k h

end GoldbachCMHecke.Redei

#print axioms GoldbachCMHecke.Redei.Genus.four_rank
#print axioms GoldbachCMHecke.Redei.Genus.residual_four_rank
#print axioms GoldbachCMHecke.Redei.Genus.trivial_iff
