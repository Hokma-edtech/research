import Lean

set_option autoImplicit false

/-!
Binary Rédei reduction. A matrix is indexed by columns. Its image is the list of
distinct binary combinations of these columns, so rank is computed from its exact
cardinality. No arithmetic or genus-theory identification is assumed implicitly.
-/

namespace GoldbachCMHecke.Redei

abbrev V (n : Nat) := Fin n → Bool

variable {n : Nat}

local instance : DecidableEq (V n) := fun x y =>
  if h : ∀ i, x i = y i then isTrue (funext h)
  else isFalse (fun h' => h (congrFun h'))

def zero : V n := fun _ => false

def add (x y : V n) : V n := fun i => x i ^^ y i

theorem add_zero (x : V n) : add x zero = x := by
  funext i
  exact Bool.xor_false _

theorem add_cancel (x y : V n) : add x (add x y) = y := by
  funext i
  simp only [add, ← Bool.xor_assoc, Bool.xor_self, Bool.false_xor]

theorem add_comm (x y : V n) : add x y = add y x := by
  funext i
  exact Bool.xor_comm _ _

theorem add_inj (x y z : V n) (h : add x y = add x z) : y = z := by
  simpa only [add_cancel] using congrArg (add x) h

def cons (b : Bool) (x : V n) : V (n+1) := Fin.cases b x

def tail (x : V (n+1)) : V n := fun i => x i.succ

theorem cons_tail (x : V (n+1)) : cons (x 0) (tail x) = x := by
  funext i
  cases i using Fin.cases <;> rfl

theorem tail_add (x y : V (n+1)) : tail (add x y) = add (tail x) (tail y) := rfl

def parity : {k : Nat} → V k → Bool
  | 0, _ => false
  | _+1, x => x 0 ^^ parity (tail x)

theorem parity_zero : parity (zero : V n) = false := by
  induction n with
  | zero => rfl
  | succ n ih => exact (Bool.false_xor _).trans ih

theorem parity_add (x y : V n) : parity (add x y) = (parity x ^^ parity y) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [parity, tail_add, ih, parity, parity]
    have h : ∀ a b c d : Bool, ((a ^^ b) ^^ (c ^^ d)) = ((a ^^ c) ^^ (b ^^ d)) := by decide
    exact h _ _ _ _

def W (x : V (n+1)) : Prop := parity x = false

def lift (y : V n) : V (n+1) := cons (parity y) y

theorem lift_mem (y : V n) : W (lift y) := Bool.xor_self (parity y)

theorem tail_lift (y : V n) : tail (lift y) = y := rfl

theorem lift_tail {x : V (n+1)} (h : W x) : lift (tail x) = x := by
  have h' : (x 0 ^^ parity (tail x)) = false := h
  have e : parity (tail x) = x 0 := Bool.xor_right_inj.mp (h'.trans (Bool.xor_self _).symm)
  exact (congrArg (fun b => cons b (tail x)) e).trans (cons_tail x)

theorem lift_inj {x y : V n} (h : lift x = lift y) : x = y := congrArg tail h

theorem lift_add (x y : V n) : lift (add x y) = add (lift x) (lift y) := by
  funext i
  cases i using Fin.cases with
  | zero => exact parity_add _ _
  | succ i => rfl

theorem lift_zero : lift (zero : V n) = zero := (lift_tail (x := zero) parity_zero)

/-- All binary vectors, used to count the ambient space. -/
def vectors : (k : Nat) → List (V k)
  | 0 => [zero]
  | k+1 => (vectors k).map (cons false) ++ (vectors k).map (cons true)

theorem vectors_complete (x : V n) : x ∈ vectors n := by
  induction n with
  | zero =>
    have h : x = zero := funext fun i => Fin.elim0 i
    simp [vectors, h]
  | succ n ih =>
    rw [vectors, List.mem_append]
    have h := cons_tail x
    cases hx : x 0 <;> rw [hx] at h
    · exact Or.inl (List.mem_map.mpr ⟨_, ih (tail x), h⟩)
    · exact Or.inr (List.mem_map.mpr ⟨_, ih (tail x), h⟩)

theorem vectors_length : (vectors n).length = 2^n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [vectors, ih, Nat.pow_succ, Nat.mul_two]

private theorem nd_map {α β : Type} {xs : List α} (f : α → β)
    (inj : ∀ x y, f x = f y → x = y) (h : xs.Nodup) : (xs.map f).Nodup :=
  List.pairwise_map.mpr (List.Pairwise.imp (fun {x y} ne e => ne (inj x y e)) h)

theorem vectors_nodup : (vectors n).Nodup := by
  induction n with
  | zero => simp [vectors]
  | succ n ih =>
    rw [vectors, List.nodup_append]
    refine ⟨nd_map _ (fun _ _ h => congrArg tail h) ih,
      nd_map _ (fun _ _ h => congrArg tail h) ih, ?_⟩
    intro x hx y hy h
    obtain ⟨a, _, rfl⟩ := List.mem_map.mp hx
    obtain ⟨b, _, rfl⟩ := List.mem_map.mp hy
    have : false = true := congrFun h 0
    contradiction

/-- A duplicate-free enumeration of the hyperplane, with its exact cardinality. -/
theorem hyperplane_card :
    let w := (vectors n).map lift
    w.Nodup ∧ (∀ x, x ∈ w ↔ W x) ∧ w.length = 2^n := by
  refine ⟨nd_map _ (fun _ _ => lift_inj) vectors_nodup, ?_, by rw [List.length_map, vectors_length]⟩
  intro x
  constructor
  · intro h
    obtain ⟨y, _, rfl⟩ := List.mem_map.mp h
    exact lift_mem y
  · intro h
    exact List.mem_map.mpr ⟨tail x, vectors_complete _, lift_tail h⟩

/-- Binary linear combinations of a list of columns. At each extension the
new column is either redundant or contributes a disjoint translate. -/
def span : List (V n) → List (V n)
  | [] => [zero]
  | x :: xs =>
    let s := span xs
    if x ∈ s then s else s ++ s.map (add x)

theorem zero_mem (xs : List (V n)) : zero ∈ span xs := by
  induction xs with
  | nil => simp [span]
  | cons x xs ih =>
    simp only [span]
    split
    · exact ih
    · exact List.mem_append.mpr (.inl ih)

theorem span_closed (xs : List (V n)) {y z : V n}
    (hy : y ∈ span xs) (hz : z ∈ span xs) : add y z ∈ span xs := by
  induction xs generalizing y z with
  | nil =>
    simp only [span, List.mem_singleton] at *
    rw [hy, hz, add_zero]
  | cons x xs ih =>
    simp only [span] at *
    split at hy <;> rename_i hx
    · rw [ite_eq_left hx] at hz ⊢
      exact ih hy hz
    · rw [ite_eq_right hx] at hz ⊢
      simp only [List.mem_append, List.mem_map] at hy hz ⊢
      rcases hy with hy | ⟨u, hu, rfl⟩ <;> rcases hz with hz | ⟨v, hv, rfl⟩
      · exact .inl (ih hy hz)
      · exact .inr ⟨_, ih hy hv, funext fun i => Bool.xor_left_comm _ _ _⟩
      · exact .inr ⟨_, ih hu hz, funext fun i => (Bool.xor_assoc _ _ _).symm⟩
      · have h : add (add x u) (add x v) = add u v := by
          funext i
          exact (show ∀ a b c : Bool, ((a ^^ b) ^^ (a ^^ c)) = (b ^^ c) by decide) _ _ _
        exact .inl (h.symm ▸ ih hu hv)

theorem mem_span_cons (x y : V n) (xs : List (V n)) :
    y ∈ span (x :: xs) ↔ y ∈ span xs ∨ ∃ z ∈ span xs, add x z = y := by
  simp only [span]
  split
  · rename_i hx
    constructor
    · exact Or.inl
    · rintro (h | ⟨z, hz, rfl⟩)
      · exact h
      · exact span_closed _ hx hz
  · rw [List.mem_append, List.mem_map]

theorem span_nodup (xs : List (V n)) : (span xs).Nodup := by
  induction xs with
  | nil => simp [span]
  | cons x xs ih =>
    simp only [span]
    split
    · exact ih
    · rename_i hx
      refine List.nodup_append.mpr ⟨ih, nd_map _ (add_inj x) ih, ?_⟩
      intro a ha b hb h
      obtain ⟨z, hz, rfl⟩ := List.mem_map.mp hb
      apply hx
      rw [h, add_comm x] at ha
      simpa only [add_cancel] using span_closed _ hz ha

def rank (xs : List (V n)) : Nat := (span xs).length.log2

theorem span_card (xs : List (V n)) : (span xs).length = 2 ^ rank xs := by
  suffices ∃ k : Nat, (span xs).length = 2^k by
    obtain ⟨k, hk⟩ := this
    rw [rank, hk, Nat.log2_two_pow]
  induction xs with
  | nil => exact ⟨0, rfl⟩
  | cons x xs ih =>
    obtain ⟨k, hk⟩ := ih
    simp only [span]
    split
    · exact ⟨k, hk⟩
    · exact ⟨k+1, by rw [List.length_append, List.length_map, hk, Nat.pow_succ, Nat.mul_two]⟩

theorem rank_le (xs : List (V n)) : rank xs ≤ n := by
  have h := (span_nodup xs).length_le_of_subset (l₂ := vectors n) (fun {_} _ => vectors_complete _)
  rw [span_card, vectors_length] at h
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp h

theorem span_lift (xs : List (V n)) : span (xs.map lift) = (span xs).map lift := by
  induction xs with
  | nil => simp [span, lift_zero]
  | cons x xs ih =>
    have hx : lift x ∈ (span xs).map lift ↔ x ∈ span xs := by
      constructor
      · intro h
        obtain ⟨y, hy, he⟩ := List.mem_map.mp h
        exact lift_inj he ▸ hy
      · exact fun h => List.mem_map.mpr ⟨x, h, rfl⟩
    simp only [List.map_cons, span, ih, hx]
    split
    · rfl
    · simp only [List.map_append, List.map_map, Function.comp_def, lift_add]

abbrev Matrix (j : Nat) := Fin j → V j

def block (R : Matrix (n+1)) : Matrix n := fun i => tail (R i.succ)

def rowSums (xs : List (V n)) : V n := xs.foldr add zero

def balanced (R : Matrix (n+1)) : Prop := ∀ i, W (R i)

/-- Zero first column and even column sums force the upper right row.
The relation R = [0, lift M] is an equality of the actual columns. -/
theorem block_columns (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R) :
    List.ofFn R = zero :: (List.ofFn (block R)).map lift := by
  rw [List.ofFn_succ, h₀, List.map_ofFn]
  have he : (lift ∘ block R) = fun i => R i.succ := funext fun i => lift_tail (h i.succ)
  rw [he]

theorem rowSums_lift (xs : List (V n)) : rowSums (xs.map lift) = lift (rowSums xs) := by
  induction xs with
  | nil => exact lift_zero.symm
  | cons x xs ih =>
    change add (lift x) (rowSums (xs.map lift)) = lift (add x (rowSums xs))
    rw [ih, lift_add]

/-- When the rows of R also sum to zero the rows of the lower block do too. -/
theorem block_rowSums (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R)
    (hs : rowSums (List.ofFn R) = zero) : rowSums (List.ofFn (block R)) = zero := by
  rw [block_columns R h₀ h] at hs
  change add zero (rowSums ((List.ofFn (block R)).map lift)) = zero at hs
  rw [add_comm, add_zero, rowSums_lift] at hs
  exact congrArg tail hs

theorem block_image (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R) :
    span (List.ofFn R) = (span (List.ofFn (block R))).map lift := by
  rw [block_columns R h₀ h, span]
  exact (ite_eq_left (zero_mem _)).trans (span_lift _)

theorem block_rank (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R) :
    rank (List.ofFn R) = rank (List.ofFn (block R)) := by
  rw [rank, block_image R h₀ h, List.length_map]
  rfl

/-- Column order does not matter for the generated space. We store the
extra column first. The full and reduced images coincide under lifting. -/
theorem augmented_image (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R)
    (e : V (n+1)) (he : W e) :
    span (e :: List.ofFn R) = (span (tail e :: List.ofFn (block R))).map lift := by
  rw [← span_lift, List.map_cons, lift_tail he, span, span, block_image R h₀ h, span_lift]

theorem augmented_codim (R : Matrix (n+1)) (h₀ : R 0 = zero) (h : balanced R)
    (e : V (n+1)) (he : W e) :
    ((vectors n).map lift).length.log2 - rank (e :: List.ofFn R) =
      n - rank (tail e :: List.ofFn (block R)) := by
  rw [List.length_map, vectors_length, Nat.log2_two_pow, rank, augmented_image R h₀ h e he,
    List.length_map]
  rfl

section Counting

variable {Q : Type}

/-- A finite list of representatives without repetitions, even if equality on
the quotient is not decidable. This is only used for a cardinality proof. -/
private theorem distinct_cover (l : List Q) : ∃ r : List Q, r.Nodup ∧ l ⊆ r := by
  induction l with
  | nil => exact ⟨[], by simp, fun {_} h => h⟩
  | cons a l ih =>
    obtain ⟨r, hr, hs⟩ := ih
    by_cases h : a ∈ r
    · refine ⟨r, hr, ?_⟩
      intro b hb
      rcases List.mem_cons.mp hb with rfl | hm
      · exact h
      · exact hs hm
    · refine ⟨a :: r, List.nodup_cons.mpr ⟨h, hr⟩, ?_⟩
      intro b hb
      exact List.mem_cons.mpr ((List.mem_cons.mp hb).imp_right (fun hm => hs hm))

private def fibers (xs : List (V n)) (s : Q → V n) (qs : List Q) :=
  qs.flatMap fun q => (span xs).map (add (s q))

private theorem fibers_length (xs : List (V n)) (s : Q → V n) (qs : List Q) :
    (fibers xs s qs).length = qs.length * 2 ^ rank xs := by
  induction qs with
  | nil => simp [fibers]
  | cons q qs ih =>
    change ((span xs).map (add (s q)) ++ fibers xs s qs).length = _
    rw [List.length_append, List.length_map, ih, span_card, List.length_cons, Nat.succ_mul,
      Nat.add_comm]

private theorem fibers_mem (xs : List (V n)) (f : V n → Q) (s : Q → V n)
    (hs : ∀ q, f (s q) = q) (hk : ∀ x y, f x = f y ↔ add x y ∈ span xs)
    (qs : List Q) (x : V n) : x ∈ fibers xs s qs ↔ f x ∈ qs := by
  rw [fibers, List.mem_flatMap]
  constructor
  · rintro ⟨q, hq, hx⟩
    obtain ⟨z, hz, rfl⟩ := List.mem_map.mp hx
    have he := (hk (s q) (add (s q) z)).mpr (by rw [add_cancel]; exact hz)
    rw [← he, hs]
    exact hq
  · intro h
    exact ⟨f x, h, List.mem_map.mpr ⟨_, (hk _ _).mp (hs (f x)), add_cancel (s (f x)) x⟩⟩

private theorem fibers_nodup (xs : List (V n)) (f : V n → Q) (s : Q → V n)
    (hs : ∀ q, f (s q) = q) (hk : ∀ x y, f x = f y ↔ add x y ∈ span xs)
    (qs : List Q) (hqs : qs.Nodup) : (fibers xs s qs).Nodup := by
  induction qs with
  | nil => simp [fibers]
  | cons q qs ih =>
    have ⟨hne, ht⟩ := List.nodup_cons.mp hqs
    change ((span xs).map (add (s q)) ++ fibers xs s qs).Nodup
    refine List.nodup_append.mpr ⟨nd_map _ (add_inj _) (span_nodup _), ih ht, ?_⟩
    rintro a ha b hb rfl
    obtain ⟨z, hz, rfl⟩ := List.mem_map.mp ha
    have h := (fibers_mem xs f s hs hk qs _).mp hb
    have he := (hk (s q) (add (s q) z)).mpr (by rw [add_cancel]; exact hz)
    rw [← he, hs] at h
    exact hne h

/-- Count the classes of the relation x ~ y iff x+y is in the column space. -/
theorem quotient_card (xs : List (V n)) (f : V n → Q)
    (hf : ∀ q, ∃ x, f x = q) (hk : ∀ x y, f x = f y ↔ add x y ∈ span xs) :
    ∃ l : List Q, l.Nodup ∧ (∀ q, q ∈ l) ∧ l.length = 2 ^ (n - rank xs) := by
  let s := fun q => Classical.choose (hf q)
  have hs : ∀ q, f (s q) = q := fun q => Classical.choose_spec (hf q)
  obtain ⟨l, hl, sub⟩ := distinct_cover ((vectors n).map f)
  have allq : ∀ q, q ∈ l := fun q => sub (List.mem_map.mpr ⟨s q, vectors_complete _, hs q⟩)
  refine ⟨l, hl, allq, ?_⟩
  have h₁ := (fibers_nodup xs f s hs hk l hl).length_le_of_subset
    (l₂ := vectors n) (fun {_} _ => vectors_complete _)
  have h₂ := (vectors_nodup (n := n)).length_le_of_subset (l₂ := fibers xs s l)
    (fun {x} _ => (fibers_mem xs f s hs hk l x).mpr (allq _))
  have h := Nat.le_antisymm h₁ h₂
  rw [fibers_length, vectors_length] at h
  apply Nat.mul_right_cancel (m := 2 ^ rank xs) (Nat.pow_pos (by decide))
  rw [h, ← Nat.pow_add, Nat.sub_add_cancel (rank_le xs)]

/-- Genus interface. The maps q and f are the proposed surjective maps to
2B/4B and to the genus hyperplane. Their actual arithmetic identification,
including the description of the kernel, is an explicit hypothesis. -/
theorem augmented_quotient_card {C : Type} (R : Matrix (n+1)) (h₀ : R 0 = zero)
    (h : balanced R) (e : V (n+1)) (he : W e)
    (q : C → Q) (hq : ∀ b, ∃ x, q x = b) (f : C → V (n+1))
    (hw : ∀ x, W (f x)) (hf : ∀ v, W v → ∃ x, f x = v)
    (hk : ∀ x y, q x = q y ↔ add (f x) (f y) ∈ span (e :: List.ofFn R)) :
    ∃ l : List Q, l.Nodup ∧ (∀ b, b ∈ l) ∧
      l.length = 2 ^ (n - rank (tail e :: List.ofFn (block R))) := by
  let s := fun y => Classical.choose (hf (lift y) (lift_mem y))
  have hs : ∀ y, f (s y) = lift y := fun y => Classical.choose_spec (hf _ (lift_mem y))
  apply quotient_card _ (fun y => q (s y))
  · intro b
    obtain ⟨x, rfl⟩ := hq b
    refine ⟨tail (f x), (hk _ _).mpr ?_⟩
    rw [hs, lift_tail (hw x)]
    have hxx : add (f x) (f x) = zero := funext fun _ => Bool.xor_self _
    rw [hxx]
    exact zero_mem _
  · intro x y
    rw [hk, hs, hs, ← lift_add, augmented_image R h₀ h e he]
    constructor
    · intro hm
      obtain ⟨z, hz, heq⟩ := List.mem_map.mp hm
      exact lift_inj heq ▸ hz
    · intro hm
      exact List.mem_map.mpr ⟨_, hm, rfl⟩

end Counting

/-- The two matrices supplied for N = 1024, columns in the order of the note.
These checks start from the entries, not the Legendre symbols. -/
theorem examples_1024 :
    let u : V 2 := cons true (cons false zero)
    let e : V 2 := cons false (cons true zero)
    rank [u, u] = 1 ∧ rank [e, u, u] = 2 ∧ rank [cons true (zero : V 0), zero] = 1 := by
  decide

end GoldbachCMHecke.Redei

#print axioms GoldbachCMHecke.Redei.augmented_codim
#print axioms GoldbachCMHecke.Redei.augmented_quotient_card
#print axioms GoldbachCMHecke.Redei.examples_1024
