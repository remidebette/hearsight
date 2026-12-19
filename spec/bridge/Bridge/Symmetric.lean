import MusicSpec
import KnownResults.GroupTheory.GroupAction.LimitedTransposition

/-!
# Symmetric scales: Hearsight's `keptBy` is the stabiliser of music-conjectures' modes of limited transposition

`keptBy scale t` (`MusicSpec/Symmetric.lean`) asks whether moving the notes of `scale` up by `t` gives back its notes.
That is membership in the stabiliser of the set of notes under transposition, `AddAction.stabilizer (ZMod 12)`
(`keptBy_iff_mem_stabilizer`, from `ZMod.mem_stabilizer_toFinset_iff`), so the general theorems of
`LimitedTransposition.lean` (Hook 2023, §6.5, pp. 234–236; Messiaen's modes of limited transposition) hold for it:

* the transpositions that keep a scale are the multiples of its number of transpositions `d`
  (`ZMod.vadd_finset_eq_self_iff_minimalPeriod_dvd`), so `Symmetric.limited_transposition` follows from
  `ZMod.limitedTransposition_twelve` (`limited_transposition_of_period`);
* a set of distinct notes whose size shares no factor with the clock is kept by the octave only
  (`ZMod.vadd_finset_eq_self_iff_eq_zero_of_coprime`): on every clock (`kept_only_by_zero_of_coprime`), and so
  `Symmetric.seven_note_scales_only_octave` for every seven-note set of notes (`seven_note_scales_only_octave_of_coprime`);
* two moves that keep a scale make a third because the stabiliser is a subgroup (`keptBy_add_of_stabilizer`);
* a stack of copies of a chord is kept by what keeps the chord (`AddAction.stabilizer_le_stabilizer_add`), on every
  clock (`stacked_shift_mem_of_stabilizer`; `stacked` is the pointwise sum, `stacked_toFinset`);
* a scale holds the copy of its dividing chord moved to `r` exactly when `r` is one of its notes
  (`ZMod.forall_add_mul_mem_iff`): `holdsCopy_iff_mem`, the general half of `Symmetric.chords_held`.
-/

namespace Bridge

open Symmetric
open scoped Pointwise

/-- A note of a clock of `k + 1` notes as an element of `ZMod (k + 1)`, the same type: Hearsight's `Fin` read with
    Mathlib's ring and its action on sets of notes. -/
def toZ {k : ℕ} (x : Fin (k + 1)) : ZMod (k + 1) := x

/-- A list of notes, read the same way. -/
def toZs {k : ℕ} (xs : List (Fin (k + 1))) : List (ZMod (k + 1)) := xs

/-- **`keptBy` is the stabiliser**: moving a scale up by `t` gives back its notes exactly when `t` is in the
    stabiliser of its set of notes. -/
theorem keptBy_iff_mem_stabilizer (scale : List PC) (t : PC) :
    Symmetric.keptBy scale t = true ↔
      (toZ t) ∈ AddAction.stabilizer (ZMod 12) (toZs scale).toFinset := by
  rw [ZMod.mem_stabilizer_toFinset_iff]
  simp only [Symmetric.keptBy, List.all_eq_true, List.contains_iff_mem]
  exact Iff.rfl

theorem keptBy_iff_vadd (scale : List PC) (t : PC) :
    Symmetric.keptBy scale t = true ↔
      (toZ t) +ᵥ (toZs scale).toFinset = (toZs scale).toFinset := by
  rw [keptBy_iff_mem_stabilizer, AddAction.mem_stabilizer_iff]

/-- Two moves that keep a scale make a third (`Symmetric.keptBy_add`): the stabiliser is a subgroup. -/
theorem keptBy_add_of_stabilizer (scale : List PC) (u t : PC) (hu : Symmetric.keptBy scale u = true)
    (ht : Symmetric.keptBy scale t = true) : Symmetric.keptBy scale (u + t) = true :=
  (keptBy_iff_mem_stabilizer _ _).mpr
    (add_mem ((keptBy_iff_mem_stabilizer _ _).mp hu) ((keptBy_iff_mem_stabilizer _ _).mp ht))

theorem augmented_toFinset :
    (toZs augmented.notes).toFinset = {0, 3, 4, 7, 8, 11} := by decide
theorem augmentedInverse_toFinset :
    (toZs augmentedInverse.notes).toFinset = {0, 1, 4, 5, 8, 9} := by decide
theorem diminishedHalfWhole_toFinset :
    (toZs diminishedHalfWhole.notes).toFinset = {0, 1, 3, 4, 6, 7, 9, 10} := by decide
theorem diminishedWholeHalf_toFinset :
    (toZs diminishedWholeHalf.notes).toFinset = {0, 2, 3, 5, 6, 8, 9, 11} := by decide
theorem messiaenThree_toFinset :
    (toZs messiaenThree.notes).toFinset = {0, 2, 3, 4, 6, 7, 8, 10, 11} := by decide

/-- **`Symmetric.limited_transposition`, from the general theorem**: each scale is kept exactly by the multiples of
    its number of transpositions (`ZMod.limitedTransposition_twelve`, from
    `ZMod.vadd_finset_eq_self_iff_minimalPeriod_dvd`), 4 for the augmented scales and mode 3, 3 for the
    diminished ones. -/
theorem limited_transposition_of_period : ∀ t : PC,
    (Symmetric.keptBy augmented.notes t ↔ t.val % 4 = 0) ∧ (Symmetric.keptBy augmentedInverse.notes t ↔ t.val % 4 = 0) ∧
      (Symmetric.keptBy diminishedHalfWhole.notes t ↔ t.val % 3 = 0) ∧
      (Symmetric.keptBy diminishedWholeHalf.notes t ↔ t.val % 3 = 0) ∧
      (Symmetric.keptBy messiaenThree.notes t ↔ t.val % 4 = 0) := by
  intro t
  obtain ⟨h1, h2, h3, h4, h5, -⟩ := ZMod.limitedTransposition_twelve (toZ t)
  simp only [keptBy_iff_vadd, augmented_toFinset, augmentedInverse_toFinset, diminishedHalfWhole_toFinset,
    diminishedWholeHalf_toFinset, messiaenThree_toFinset, h1, h2, h3, h4, h5, ← Nat.dvd_iff_mod_eq_zero]
  exact ⟨Iff.rfl, Iff.rfl, Iff.rfl, Iff.rfl, Iff.rfl⟩

/-- **Kept by the octave only, on every clock**: on a clock of `k + 1` notes, a list of distinct notes whose length
    shares no factor with `k + 1` gives back its notes moved up by `t` only for `t = 0` (Hook 2023, Ex. 6.5.8 p. 236;
    `ZMod.vadd_finset_eq_self_iff_eq_zero_of_coprime`). The test is `keptBy`'s, on any clock. -/
theorem kept_only_by_zero_of_coprime {k : ℕ} (xs : List (Fin (k + 1))) (hd : xs.Nodup)
    (hc : xs.length.Coprime (k + 1)) (t : Fin (k + 1)) :
    (xs.all fun x => xs.contains (x + t)) = true ↔ t = 0 := by
  have h := ZMod.vadd_finset_eq_self_iff_eq_zero_of_coprime (n := k + 1)
    (A := (toZs xs).toFinset) (by rw [List.toFinset_card_of_nodup (l := toZs xs) hd]; exact hc)
    (toZ t)
  rw [← AddAction.mem_stabilizer_iff, ZMod.mem_stabilizer_toFinset_iff] at h
  simp only [List.all_eq_true, List.contains_iff_mem]
  exact h

theorem allPCs_filter_eq_zero : allPCs.filter (fun t => decide (t = 0)) = [0] := by decide

theorem maskNotes_nodup (m : ℕ) : (maskNotes m).Nodup :=
  List.Nodup.filter _ (by decide : allPCs.Nodup)

/-- A list of distinct notes on 12 whose length shares no factor with 12 (5, 7, 11 notes) has no move but the
    octave. -/
theorem scaleMoves_of_coprime (scale : List PC) (hd : scale.Nodup) (hc : scale.length.Coprime 12) :
    Symmetric.scaleMoves scale = [0] := by
  have h := kept_only_by_zero_of_coprime (k := 11) scale hd hc
  rw [Symmetric.scaleMoves, ← allPCs_filter_eq_zero]
  congr 1
  funext t
  rw [Bool.eq_iff_iff, decide_eq_true_iff]
  exact h t

/-- **`Symmetric.seven_note_scales_only_octave`, from the general theorem**: every set of seven notes (a `mask`, of
    any size) has no move but the octave, since 7 and 12 share no factor. -/
theorem seven_note_scales_only_octave_of_coprime (m : ℕ) (h7 : (maskNotes m).length = 7) :
    Symmetric.scaleMoves (maskNotes m) = [0] :=
  scaleMoves_of_coprime _ (maskNotes_nodup m) (by rw [h7]; decide)

theorem mem_stacked {k : ℕ} (chord moves : List (Fin (k + 1))) (x : Fin (k + 1)) :
    x ∈ Symmetric.stacked chord moves ↔ ∃ y ∈ chord, ∃ m ∈ moves, y + m = x := by
  simp only [Symmetric.stacked, List.mem_flatMap, List.mem_map, Clock.shift]
  constructor
  · rintro ⟨m, hm, y, hy, e⟩; exact ⟨y, hy, m, hm, e⟩
  · rintro ⟨y, hy, m, hm, e⟩; exact ⟨m, hm, y, hy, e⟩

/-- A stack is the pointwise sum of the chord and the moves, on every clock. -/
theorem stacked_toFinset {k : ℕ} (chord moves : List (Fin (k + 1))) :
    (toZs (Symmetric.stacked chord moves)).toFinset = (toZs chord).toFinset + (toZs moves).toFinset := by
  ext x
  rw [List.mem_toFinset, Finset.mem_add]
  simp only [List.mem_toFinset]
  exact mem_stacked chord moves x

/-- **`Symmetric.stacked_shift_mem`, from the general theorem**: what keeps a chord keeps every stack of its copies
    (`AddAction.stabilizer_le_stabilizer_add`), on every clock. -/
theorem stacked_shift_mem_of_stabilizer {k : ℕ} (chord moves : List (Fin (k + 1))) (t : Fin (k + 1))
    (h : ∀ x ∈ chord, x + t ∈ chord) : ∀ x ∈ Symmetric.stacked chord moves, x + t ∈ Symmetric.stacked chord moves := by
  have hc : (toZ t) ∈ AddAction.stabilizer (ZMod (k + 1)) (toZs chord).toFinset :=
    (ZMod.mem_stabilizer_toFinset_iff _ _).mpr h
  have hs := AddAction.stabilizer_le_stabilizer_add (toZs chord).toFinset (toZs moves).toFinset hc
  rw [← stacked_toFinset, ZMod.mem_stabilizer_toFinset_iff] at hs
  exact hs

/-- A scale holds the copy, moved to `r`, of a chord made of multiples of the scale's number of transpositions `d`
    (the chord dividing the octave) exactly when `r` is a note of the scale (`ZMod.forall_add_mul_mem_iff`). -/
theorem holdsCopy_iff_mem_of_period (scale chord : List PC) (d : ℕ)
    (hd : Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs scale).toFinset = d)
    (h0 : (0 : PC) ∈ chord) (hc : ∀ x ∈ chord, ∃ j : ℕ, (toZ x) = (j : ZMod 12) * (d : ℕ))
    (r : PC) : Symmetric.holdsCopy scale chord r = true ↔ r ∈ scale := by
  simp only [Symmetric.holdsCopy, List.all_eq_true, List.contains_iff_mem]
  constructor
  · intro h
    have := h 0 h0
    rwa [Fin.zero_add] at this
  · intro hr x hx
    obtain ⟨j, hj⟩ := hc x hx
    have hm := ZMod.add_mul_mem_of_mem (A := (toZs scale).toFinset)
      (x := (toZ r)) (List.mem_toFinset.mpr hr) j
    rw [hd, ← hj, add_comm (toZ r)] at hm
    exact List.mem_toFinset.mp hm

theorem period_four (A : Finset (ZMod 12)) (h4 : ((4 : ℕ) : ZMod 12) +ᵥ A = A)
    (h : ∀ k < 4, 0 < k → ((k : ℕ) : ZMod 12) +ᵥ A ≠ A) : Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) A = 4 :=
  ZMod.minimalPeriod_vadd_finset_eq A (by decide) h4 h

theorem period_three (A : Finset (ZMod 12)) (h3 : ((3 : ℕ) : ZMod 12) +ᵥ A = A)
    (h : ∀ k < 3, 0 < k → ((k : ℕ) : ZMod 12) +ᵥ A ≠ A) : Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) A = 3 :=
  ZMod.minimalPeriod_vadd_finset_eq A (by decide) h3 h

theorem augmented_period : Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs augmented.notes).toFinset = 4 := by
  rw [augmented_toFinset]; exact period_four _ (by decide) (by decide)
theorem augmentedInverse_period :
    Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs augmentedInverse.notes).toFinset = 4 := by
  rw [augmentedInverse_toFinset]; exact period_four _ (by decide) (by decide)
theorem diminishedHalfWhole_period :
    Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs diminishedHalfWhole.notes).toFinset = 3 := by
  rw [diminishedHalfWhole_toFinset]; exact period_three _ (by decide) (by decide)
theorem diminishedWholeHalf_period :
    Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs diminishedWholeHalf.notes).toFinset = 3 := by
  rw [diminishedWholeHalf_toFinset]; exact period_three _ (by decide) (by decide)
theorem messiaenThree_period :
    Function.minimalPeriod ((1 : ZMod 12) +ᵥ ·) (toZs messiaenThree.notes).toFinset = 4 := by
  rw [messiaenThree_toFinset]; exact period_four _ (by decide) (by decide)

theorem augmentedTriad_mul : ∀ x ∈ augmentedTriad, ∃ j : ℕ, (toZ x) = (j : ZMod 12) * (4 : ℕ) := by
  simp only [augmentedTriad, List.mem_cons, List.not_mem_nil, or_false]
  rintro x (rfl | rfl | rfl)
  exacts [⟨0, by decide⟩, ⟨1, by decide⟩, ⟨2, by decide⟩]

theorem diminishedSeventh_mul :
    ∀ x ∈ diminishedSeventh, ∃ j : ℕ, (toZ x) = (j : ZMod 12) * (3 : ℕ) := by
  simp only [diminishedSeventh, List.mem_cons, List.not_mem_nil, or_false]
  rintro x (rfl | rfl | rfl | rfl)
  exacts [⟨0, by decide⟩, ⟨1, by decide⟩, ⟨2, by decide⟩, ⟨3, by decide⟩]

/-- **The copies each scale holds, from the general theorem**: the augmented scales and mode 3 hold the augmented
    triad moved to `r`, and the diminished scales the diminished seventh, exactly when `r` is one of their notes
    (`ZMod.forall_add_mul_mem_iff`). `Symmetric.chords_held` names those notes by `r` mod 4 or mod 3. -/
theorem holdsCopy_iff_mem : ∀ r : PC,
    (Symmetric.holdsCopy augmented.notes augmentedTriad r ↔ r ∈ augmented.notes) ∧
      (Symmetric.holdsCopy augmentedInverse.notes augmentedTriad r ↔ r ∈ augmentedInverse.notes) ∧
      (Symmetric.holdsCopy diminishedHalfWhole.notes diminishedSeventh r ↔ r ∈ diminishedHalfWhole.notes) ∧
      (Symmetric.holdsCopy diminishedWholeHalf.notes diminishedSeventh r ↔ r ∈ diminishedWholeHalf.notes) ∧
      (Symmetric.holdsCopy messiaenThree.notes augmentedTriad r ↔ r ∈ messiaenThree.notes) := by
  intro r
  exact ⟨holdsCopy_iff_mem_of_period _ _ 4 augmented_period (by decide) augmentedTriad_mul r,
    holdsCopy_iff_mem_of_period _ _ 4 augmentedInverse_period (by decide) augmentedTriad_mul r,
    holdsCopy_iff_mem_of_period _ _ 3 diminishedHalfWhole_period (by decide) diminishedSeventh_mul r,
    holdsCopy_iff_mem_of_period _ _ 3 diminishedWholeHalf_period (by decide) diminishedSeventh_mul r,
    holdsCopy_iff_mem_of_period _ _ 4 messiaenThree_period (by decide) augmentedTriad_mul r⟩

end Bridge
