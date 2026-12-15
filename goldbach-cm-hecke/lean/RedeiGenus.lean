import RedeiBlock

set_option autoImplicit false

namespace GoldbachCMHecke.Redei

variable {n : Nat}

/-- Coordinates of products of the prime discriminants, over F₂.
The product of all of them represents D, hence becomes a square over K.
This file proves the vector statement only. -/
def ones : V n := fun _ => true

def dot (x y : V n) : Bool := parity (fun i => x i && y i)

theorem dot_add (e x y : V n) : dot e (add x y) = (dot e x ^^ dot e y) := by
  unfold dot
  rw [← parity_add]
  apply congrArg parity
  funext i
  exact (show ∀ a b c : Bool, (a && (b ^^ c)) = ((a && b) ^^ (a && c)) by decide) _ _ _

/-- Product indexed by x of d_i * d_0^(e_i) for i>0. -/
def radical (e : V (n+1)) (x : V n) : V (n+1) := cons (dot (tail e) x) x

theorem radical_add (e : V (n+1)) (x y : V n) :
    radical e (add x y) = add (radical e x) (radical e y) := by
  funext i
  cases i using Fin.cases with
  | zero => exact dot_add _ _ _
  | succ i => rfl

theorem radical_injective (e : V (n+1)) {x y : V n} (h : radical e x = radical e y) :
    x = y := congrArg tail h

/-- Every fixed vector has exactly the indicated coordinates. -/
theorem radical_fixed (e v : V (n+1)) (he : e 0 = true) :
    dot e v = false ↔ radical e (tail v) = v := by
  have h : dot e v = (v 0 ^^ dot (tail e) (tail v)) := by
    change ((e 0 && v 0) ^^ dot (tail e) (tail v)) = _
    rw [he, Bool.true_and]
  rw [h]
  constructor
  · intro hx
    have k := Bool.xor_right_inj.mp (hx.trans (Bool.xor_self _).symm)
    exact (congrArg (fun b => cons b (tail v)) k).trans (cons_tail v)
  · intro hx
    have k : dot (tail e) (tail v) = v 0 := congrFun hx 0
    rw [k, Bool.xor_self]

theorem radical_ones (e : V (n+1)) (he : e 0 = true) (hw : W e) :
    radical e ones = ones := by
  apply (radical_fixed e ones he).mp
  have h : (fun i => e i && (ones : V (n+1)) i) = e :=
    funext fun i => Bool.and_true _
  unfold dot
  rw [h]
  exact hw

/-- Modulo the single relation D, omitting any one generator gives a
unique representative. No choice of a preferred omitted index is needed. -/
theorem omit_one (e v : V (n+1)) (he : e 0 = true) (hw : W e)
    (hv : dot e v = false) (i : Fin n) :
    ∃ x : V n, (x i = false ∧ (radical e x = v ∨ radical e x = add v ones)) ∧
      ∀ y : V n, y i = false → (radical e y = v ∨ radical e y = add v ones) → y = x := by
  have h := (radical_fixed e v he).mp hv
  have h' : radical e (add (tail v) ones) = add v ones := by
    rw [radical_add, h, radical_ones e he hw]
  cases hi : tail v i with
  | false =>
    refine ⟨tail v, ⟨hi, .inl h⟩, ?_⟩
    rintro y hy (h₁|h₂)
    · exact congrArg tail h₁
    · have k := radical_injective e (h₂.trans h'.symm)
      simp [k, add, hi, ones] at hy
  | true =>
    refine ⟨add (tail v) ones, ⟨by simp [add, hi, ones], .inr h'⟩, ?_⟩
    rintro y hy (h₁|h₂)
    · have k : y = tail v := congrArg tail h₁
      simp [k, hi] at hy
    · exact radical_injective e (h₂.trans h'.symm)

end GoldbachCMHecke.Redei

#print axioms GoldbachCMHecke.Redei.omit_one
