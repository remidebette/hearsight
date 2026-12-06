/-!
# Transposition, and the laws of adding on a clock of any size

The one definition of transposition, and the laws of adding and subtracting distances on a clock of
`n` notes (`Fin n`) that the rest of the spec leans on. Every file moves notes up with `shift`, and
chords, chords heard and triads (anything stored as a root and something else) with `shiftRoot`:
`T` (Triads.lean), `raise` (Scale.lean), `up` and `Segment.up` (ChordList.lean) are names for it.

Nothing here depends on the 12: each law is stated for every `n` and proved from the arithmetic of
`Fin n` (mostly by `grind`), so a 12-note fact such as "moving both notes up keeps the distance
between them" is an instance of it, not 1,728 cases worked out. The laws carry Mathlib's names for
the same facts about an additive group (`add_left_inj`, `add_right_comm`, `add_assoc`,
`add_sub_add_right_eq_sub`, `sub_add_cancel`, `zero_add`), in the namespace `Clock`. Laws about the
mirror and flips, and what changes on 24 notes, are in `Clock.lean`.
-/

namespace Clock

/-- Transposition by `k` steps: C (0) moved up by a fifth (7) is G (7); G moved up by a fifth is D (2). -/
def shift {n : Nat} (k x : Fin n) : Fin n := x + k

/-- A chord, a chord heard or a triad (a root and something else), its root moved up by `k` steps:
    C major moved up by 2 is D major. -/
def shiftRoot {n : Nat} {α : Type} (k : Fin n) (p : Fin n × α) : Fin n × α := (shift k p.1, p.2)

/-- Two notes moved up by the same distance are the same note exactly when they were. -/
theorem add_left_inj {n : Nat} [NeZero n] (k a b : Fin n) : a + k = b + k ↔ a = b := by
  constructor
  · intro h; grind
  · intro h; rw [h]

/-- The same, as the test `==` the programs use. -/
theorem add_right_beq {n : Nat} [NeZero n] (k a b : Fin n) : ((a + k) == (b + k)) = (a == b) := by
  apply Bool.eq_iff_iff.mpr
  simp only [beq_iff_eq]
  exact add_left_inj k a b

/-- Moving up by two distances, in either order, lands on the same note. -/
theorem add_right_comm {n : Nat} (a b c : Fin n) : a + b + c = a + c + b := by grind

/-- Adding distances: grouping does not matter. -/
theorem add_assoc {n : Nat} (a b c : Fin n) : a + b + c = a + (b + c) := by grind

/-- Moving two notes up by the same distance keeps the distance from one to the other: from C to G
    is 7, and so is from D to A. -/
theorem add_sub_add_right_eq_sub {n : Nat} [NeZero n] (x h k : Fin n) : (x + k) - (h + k) = x - h := by grind

/-- The note `x` is the distance from `a` to `x`, added to `a`. -/
theorem sub_add_cancel {n : Nat} [NeZero n] (x a : Fin n) : (x - a) + a = x := by grind

/-- Adding to the first note, C, leaves a distance as it is. -/
theorem zero_add {n : Nat} [NeZero n] (a : Fin n) : 0 + a = a := by grind

/-- Moving a root up adds the distance to the root and keeps what goes with it. A `simp` rule: the
    proofs about lists of chords then see the chord moved up as a pair. -/
@[simp] theorem shiftRoot_eq {n : Nat} {α : Type} (k : Fin n) (p : Fin n × α) :
    shiftRoot k p = (p.1 + k, p.2) := rfl

/-- Moving a root up keeps what goes with it, and moves the root by `shift`. -/
theorem shiftRoot_fst {n : Nat} {α : Type} (k : Fin n) (p : Fin n × α) : (shiftRoot k p).1 = p.1 + k := rfl

/-- Two chords moved up by the same distance are the same chord exactly when they were. -/
theorem shiftRoot_inj {n : Nat} [NeZero n] {α : Type} (k : Fin n) (p q : Fin n × α) :
    shiftRoot k p = shiftRoot k q ↔ p = q := by
  obtain ⟨p1, p2⟩ := p
  obtain ⟨q1, q2⟩ := q
  simp only [shiftRoot, shift, Prod.mk.injEq, add_left_inj]

end Clock
