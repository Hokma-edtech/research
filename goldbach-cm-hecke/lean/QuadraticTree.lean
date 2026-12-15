import Lean

set_option autoImplicit false

namespace GoldbachCMHecke

structure Quad where
  x : Int
  y : Int
  z : Int
  w : Int

namespace Quad

def odd (n : Int) : Prop := n % 2 = 1

def positiveOdd (q : Quad) : Prop :=
  (0 < q.x ∧ odd q.x) ∧ (0 < q.y ∧ odd q.y) ∧
    (0 < q.z ∧ odd q.z) ∧ (0 < q.w ∧ odd q.w)

def norm (q : Quad) : Int :=
  q.x * q.x + 2 * (q.y * q.y) + q.z * q.z + 4 * (q.w * q.w)

private def absi (n : Int) : Int := if n < 0 then -n else n

private theorem absi_square (n : Int) : absi n * absi n = n * n := by
  unfold absi
  split <;> grind

private theorem absi_positiveOdd {n : Int} (hn : odd n) : 0 < absi n ∧ odd (absi n) := by
  unfold absi odd at *
  split <;> omega

def branch (q : Quad) (swap : Bool) : Quad :=
  let large := q.x + 2 * q.w
  let small := absi (q.x - 2 * q.w)
  if swap then ⟨small, q.z, large, q.y⟩ else ⟨large, q.z, small, q.y⟩

theorem branch_norm (q : Quad) (b : Bool) : (q.branch b).norm = 2 * q.norm := by
  cases b <;> simp [branch, norm, absi_square] <;> grind

theorem branch_positiveOdd (q : Quad) (b : Bool) (hq : q.positiveOdd) :
    (q.branch b).positiveOdd := by
  rcases hq with ⟨⟨hx, hxodd⟩, hy, hz, ⟨hw, hwodd⟩⟩
  have hsmall : 0 < absi (q.x - 2 * q.w) ∧ odd (absi (q.x - 2 * q.w)) := by
    apply absi_positiveOdd
    unfold odd at *
    omega
  have hlarge : 0 < q.x + 2 * q.w ∧ odd (q.x + 2 * q.w) := by
    unfold odd at *
    omega
  cases b
  · exact ⟨hlarge, hz, hsmall, hy⟩
  · exact ⟨hsmall, hz, hlarge, hy⟩

/-- The larger projected coordinate minus the smaller one is recovered from the parity halves. -/
private def halfSum (x z : Int) : Int := (x + z) / 2

private def halfDifference (x z : Int) : Int := absi (x - z) / 2

def parent (q : Quad) : Quad :=
  let a := halfSum q.x q.z
  let b := halfDifference q.x q.z
  if a % 2 = 1 then ⟨a, q.w, q.y, b / 2⟩ else ⟨b, q.w, q.y, a / 2⟩

def parentBranch (q : Quad) : Bool := decide (q.x < q.z)

private theorem project_forward {x w : Int} (hx : 0 < x) (hw : 0 < w) (ho : odd x) :
    let big := x + 2 * w
    let small := absi (x - 2 * w)
    small < big ∧
      (if halfSum big small % 2 = 1 then
        (halfSum big small, halfDifference big small / 2)
       else (halfDifference big small, halfSum big small / 2)) = (x, w) := by
  simp only [halfSum, halfDifference]
  unfold odd at ho
  by_cases hd : x - 2 * w < 0
  · have hsmall : absi (x - 2 * w) = 2 * w - x := by
      simp [absi, hd]
      omega
    rw [hsmall]
    have hdif : absi (x + 2 * w - (2 * w - x)) = 2 * x := by
      unfold absi
      split <;> omega
    rw [hdif]
    have heven : (x + 2 * w + (2 * w - x)) / 2 % 2 ≠ 1 := by omega
    simp only [heven, ite_false, Prod.mk.injEq]
    omega
  · have hsmall : absi (x - 2 * w) = x - 2 * w := ite_eq_right hd
    rw [hsmall]
    have hdif : absi (x + 2 * w - (x - 2 * w)) = 4 * w := by
      unfold absi
      split <;> omega
    rw [hdif]
    have hodd : (x + 2 * w + (x - 2 * w)) / 2 % 2 = 1 := by omega
    simp only [hodd, ite_true, Prod.mk.injEq]
    omega

private theorem half_pair_symmetric (x z : Int) :
    halfSum z x = halfSum x z ∧ halfDifference z x = halfDifference x z := by
  constructor
  · unfold halfSum
    omega
  · unfold halfDifference absi
    split <;> split <;> omega

theorem branch_injective (p q : Quad) (b c : Bool)
    (hp : p.positiveOdd) (hq : q.positiveOdd)
    (heq : p.branch b = q.branch c) : p = q ∧ b = c := by
  have inv (t : Quad) (a : Bool) (ht : t.positiveOdd) :
      (t.branch a).parent = t ∧ (t.branch a).parentBranch = a := by
    cases t with
    | mk x y z w =>
      obtain ⟨⟨hx, ho⟩, _, _, ⟨hw, _⟩⟩ := ht
      have ⟨hlt, hp⟩ := project_forward hx hw ho
      let big := x + 2 * w
      let small := absi (x - 2 * w)
      change small < big at hlt
      change (if halfSum big small % 2 = 1 then
          (halfSum big small, halfDifference big small / 2)
          else (halfDifference big small, halfSum big small / 2)) = (x, w) at hp
      have ⟨hs, hd⟩ := half_pair_symmetric big small
      cases a
      · change (if halfSum big small % 2 = 1 then
            Quad.mk (halfSum big small) y z (halfDifference big small / 2)
          else Quad.mk (halfDifference big small) y z (halfSum big small / 2)) =
          Quad.mk x y z w ∧ decide (big < small) = false
        have hn : ¬big < small := by omega
        constructor
        · split at hp
          · rename_i hodd
            simp only [hodd, ite_true]
            obtain ⟨h1, h2⟩ := Prod.mk.inj hp
            rw [h1, h2]
          · rename_i hodd
            simp only [hodd, ite_false]
            obtain ⟨h1, h2⟩ := Prod.mk.inj hp
            rw [h1, h2]
        · simp [hn]
      · change (if halfSum small big % 2 = 1 then
            Quad.mk (halfSum small big) y z (halfDifference small big / 2)
          else Quad.mk (halfDifference small big) y z (halfSum small big / 2)) =
          Quad.mk x y z w ∧ decide (small < big) = true
        rw [hs, hd]
        constructor
        · split at hp
          · rename_i hodd
            simp only [hodd, ite_true]
            obtain ⟨h1, h2⟩ := Prod.mk.inj hp
            rw [h1, h2]
          · rename_i hodd
            simp only [hodd, ite_false]
            obtain ⟨h1, h2⟩ := Prod.mk.inj hp
            rw [h1, h2]
        · simp [hlt]
  have ⟨h1, h2⟩ := inv p b hp
  have ⟨h3, h4⟩ := inv q c hq
  rw [heq, h3] at h1
  rw [heq, h4] at h2
  exact ⟨h1.symm, h2.symm⟩

private theorem odd_square_mod_eight (n : Int) (hn : odd n) : (n * n) % 8 = 1 := by
  unfold odd at hn
  have h : n % 8 = 1 ∨ n % 8 = 3 ∨ n % 8 = 5 ∨ n % 8 = 7 := by omega
  rw [Int.mul_emod]
  rcases h with h | h | h | h <;> rw [h] <;> decide

private theorem quarter_is_odd (n : Int) (he : n % 2 = 0) (h : (n * n) % 8 = 4) :
    odd (n / 2) := by
  have hcases : n % 8 = 0 ∨ n % 8 = 2 ∨ n % 8 = 4 ∨ n % 8 = 6 := by omega
  rw [Int.mul_emod] at h
  unfold odd
  rcases hcases with h0 | h2 | h4 | h6
  · rw [h0] at h
    contradiction
  · omega
  · rw [h4] at h
    contradiction
  · omega

private theorem absi_swap (x z : Int) : absi (x - z) = absi (z - x) := by
  unfold absi
  split <;> split <;> omega

private theorem lift_halves (a b y w M : Int)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (haOdd : odd a) (hbEven : b % 2 = 0)
    (hy : 0 < y ∧ odd y) (hw : 0 < w ∧ odd w)
    (hsum : a * a + b * b + y * y + 2 * (w * w) = M) (hM : M % 8 = 0) :
    let p : Quad := ⟨a, w, y, b / 2⟩
    p.positiveOdd ∧ p.norm = M ∧ p.branch false = ⟨a + b, y, absi (a - b), w⟩ := by
  have ha8 := odd_square_mod_eight a haOdd
  have hy8 := odd_square_mod_eight y hy.2
  have hw8 := odd_square_mod_eight w hw.2
  have hb8 : (b * b) % 8 = 4 := by omega
  have hbOdd := quarter_is_odd b hbEven hb8
  have hb2 : 2 * (b / 2) = b := by omega
  have hbSq : b * b = 4 * ((b / 2) * (b / 2)) := by grind
  have hapos : 0 < a := by
    unfold odd at haOdd
    omega
  have hbpos : 0 < b / 2 := by
    unfold odd at hbOdd
    omega
  refine ⟨⟨⟨hapos, haOdd⟩, hw, hy, ⟨hbpos, hbOdd⟩⟩, ?_, ?_⟩
  · dsimp [norm]
    omega
  · simp only [branch, Bool.false_eq_true, ↓reduceIte, hb2]

private theorem reconstruct_ordered (q : Quad) (M : Int) (ho : q.z ≤ q.x)
    (hpos : q.positiveOdd) (hqn : q.norm = 2 * M) (hM : M % 8 = 0) :
    q.parent.positiveOdd ∧ q.parent.norm = M ∧ q.parent.branch false = q := by
  cases q with
  | mk x y z w =>
    obtain ⟨⟨hx, hxOdd⟩, hy, ⟨hz, hzOdd⟩, hw⟩ := hpos
    change 0 < x at hx
    change odd x at hxOdd
    change 0 < z at hz
    change odd z at hzOdd
    change 0 < y ∧ odd y at hy
    change 0 < w ∧ odd w at hw
    change z ≤ x at ho
    change x * x + 2 * (y * y) + z * z + 4 * (w * w) = 2 * M at hqn
    let a := halfSum x z
    let b := halfDifference x z
    have hbval : b = (x - z) / 2 := by
      have hn : ¬ x - z < 0 := by omega
      simp [b, halfDifference, absi, hn]
    have haval : a = (x + z) / 2 := rfl
    have hxa : x = a + b := by
      unfold odd at hxOdd hzOdd
      omega
    have hza : z = a - b := by
      unfold odd at hxOdd hzOdd
      omega
    have ha : 0 ≤ a := by omega
    have hb : 0 ≤ b := by omega
    have hzz : absi (a - b) = z := by
      rw [← hza]
      simp [absi, show ¬z < 0 by omega]
    have hab : x * x + z * z = 2 * (a * a + b * b) := by
      calc
        x * x + z * z = (a + b) * (a + b) + (a - b) * (a - b) := by rw [← hxa, ← hza]
        _ = 2 * (a * a + b * b) := by grind
    have hsum : a * a + b * b + y * y + 2 * (w * w) = M := by omega
    by_cases haO : odd a
    · have hbE : b % 2 = 0 := by
        unfold odd at hxOdd haO
        omega
      have h := lift_halves a b y w M ha hb haO hbE hy hw hsum hM
      change a % 2 = 1 at haO
      have hp : (Quad.mk x y z w).parent = ⟨a, w, y, b / 2⟩ := by
        change (if a % 2 = 1 then Quad.mk a w y (b / 2) else Quad.mk b w y (a / 2)) = _
        simp [haO]
      rw [hp]
      simpa only [← hxa, hzz] using h
    · have haE : a % 2 = 0 := by
        unfold odd at haO
        omega
      have hbO : odd b := by
        unfold odd at hxOdd ⊢
        omega
      have h := lift_halves b a y w M hb ha hbO haE hy hw (by omega) hM
      have hsw : absi (b - a) = z := (absi_swap b a).trans hzz
      have hxsw : b + a = x := by omega
      change ¬a % 2 = 1 at haO
      have hp : (Quad.mk x y z w).parent = ⟨b, w, y, a / 2⟩ := by
        change (if a % 2 = 1 then Quad.mk a w y (b / 2) else Quad.mk b w y (a / 2)) = _
        simp [haO]
      rw [hp]
      simpa only [hxsw, hsw] using h

/-- Each positive odd quadruple of norm 2M has a parent of norm M when 8 ∣ M. -/
theorem branch_surjective (q : Quad) (M : Int) (hpos : q.positiveOdd)
    (hqn : q.norm = 2 * M) (hM : M % 8 = 0) :
    ∃ p : Quad, ∃ b : Bool, p.positiveOdd ∧ p.norm = M ∧ p.branch b = q := by
  by_cases ho : q.z ≤ q.x
  · exact ⟨q.parent, false, reconstruct_ordered q M ho hpos hqn hM⟩
  · let swapped : Quad := ⟨q.z, q.y, q.x, q.w⟩
    have hspos : swapped.positiveOdd :=
      ⟨hpos.2.2.1, hpos.2.1, hpos.1, hpos.2.2.2⟩
    have hsnorm : swapped.norm = 2 * M := by
      have e : swapped.norm = q.norm := by dsimp [norm, swapped]; grind
      exact e.trans hqn
    obtain ⟨hp, hpn, hpre⟩ := reconstruct_ordered swapped M (by dsimp [swapped]; omega)
      hspos hsnorm hM
    refine ⟨swapped.parent, true, hp, hpn, ?_⟩
    have e (p : Quad) :
        p.branch true = ⟨(p.branch false).z, (p.branch false).y,
          (p.branch false).x, (p.branch false).w⟩ := rfl
    rw [e, hpre]

end Quad
end GoldbachCMHecke

#print axioms GoldbachCMHecke.Quad.branch_norm
#print axioms GoldbachCMHecke.Quad.branch_positiveOdd
#print axioms GoldbachCMHecke.Quad.branch_injective
#print axioms GoldbachCMHecke.Quad.branch_surjective
