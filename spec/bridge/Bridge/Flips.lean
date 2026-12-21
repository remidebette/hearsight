import MusicSpec
import MusicConjectures.Chords.FlipDistance

/-!
# Flips: Hearsight's `flipSteps` is the distance of music-conjectures' flip graph

`flipSteps a b` (`MusicSpec/Change.lean`) is the fewest flips P, L, R from the triad `a` to the triad `b`, found by
growing the ball of triads within `k` flips (`flipBall`). music-conjectures' `FlipDistance.flipGraph K` joins two
chords one flip of `K` apart, in the coordinates of `ChordDuality` (`(a, false)` the chord `a + S`, `(c, true)` its
mirror `c - S`, here `S = {0, 4, 7}`), and proves, on every note clock and for every set of flips, that between two
chords of the same kind the fewest flips are twice the fewest steps between their roots on the note graph
(`flipGraph_dist_false_false`).

Here: Hearsight's triads in those coordinates (`dual`, a bijection), each flip P, L, R one Wechsel (`wechsel_undual`),
and so `flipSteps` is the graph distance (`flipSteps_eq_dist`): the ball grows one flip at a time, so a walk of `k`
flips stays in the ball of `k`, and every triad of the ball of `k` is reached by a walk of at most `k` flips. Then the
general theorem gives `flipSteps_major`: between two major triads, twice the steps between their roots on the Tonnetz
folded onto the clock (minor and major thirds, fifths); between two minor triads twice the steps between their fifths
(`flipSteps_minor`, from `flipGraph_dist_true_true`); from a major to a minor triad an odd number
(`flipSteps_major_minor`, from `exists_flipGraph_dist_false_true`); and never more than five (`flipSteps_le_five_of_dist`,
from `flipDist_le_five`). A shortest walk read as a word of P, L, R (`exists_word_of_walk`) then gives `Triads.lean`'s
`every_triad_within_5`, there by `decide` over the 364 words of at most five letters, from the general theorem
(`every_triad_within_5_of_dist`), and from every triad (`exists_word_le_five`).
-/

namespace Bridge

open FlipDistance SimpleGraph

/-- Hearsight's triad in the coordinates of `ChordDuality`: the major triad on `r` is `r + S`, `(r, false)`; the minor
    triad on `r` (notes `r`, `r + 3`, `r + 7`) is `(r + 7) - S`, `(r + 7, true)`. -/
def dual (t : Triad) : ChordDuality.Chord 12 :=
  if t.2 then ((show ZMod 12 from t.1), false) else ((show ZMod 12 from (t.1 + 7 : PC)), true)

/-- Back from the coordinates of `ChordDuality` to Hearsight's triads. -/
def undual (x : ChordDuality.Chord 12) : Triad :=
  if x.2 then ((show PC from x.1) - 7, false) else ((show PC from x.1), true)

theorem undual_dual : ∀ t : Triad, undual (dual t) = t := by decide

theorem dual_undual : ∀ x : ChordDuality.Chord 12, dual (undual x) = x := by decide

/-- The flips of `ChordDuality` read on Hearsight's triads: `wechsel 4` is R, `wechsel 7` is P, `wechsel 11` is L. -/
theorem wechsel_undual : ∀ y : ChordDuality.Chord 12,
    undual (ChordDuality.wechsel 4 y) = R (undual y) ∧ undual (ChordDuality.wechsel 7 y) = P (undual y) ∧
      undual (ChordDuality.wechsel 11 y) = L (undual y) := by
  decide

theorem wechsel_snd (k : ZMod 12) (x : ChordDuality.Chord 12) : (ChordDuality.wechsel k x).2 = !x.2 := by
  rcases x with ⟨a, _ | _⟩ <;> rfl

/-- One step of the flip graph of P, L, R is one Wechsel of `4`, `7` or `11`. -/
theorem adj_plr {x y : ChordDuality.Chord 12} :
    (flipGraph plr).Adj x y ↔
      y = ChordDuality.wechsel 4 x ∨ y = ChordDuality.wechsel 7 x ∨ y = ChordDuality.wechsel 11 x := by
  have hne : ∀ k, x.2 ≠ (ChordDuality.wechsel k x).2 := fun k => by rw [wechsel_snd]; cases x.2 <;> decide
  constructor
  · rintro ⟨-, k, hk, rfl⟩
    simp only [plr, Set.mem_insert_iff, Set.mem_singleton_iff] at hk
    rcases hk with rfl | rfl | rfl <;> simp
  · rintro (rfl | rfl | rfl)
    · exact ⟨hne _, 4, by simp [plr], rfl⟩
    · exact ⟨hne _, 7, by simp [plr], rfl⟩
    · exact ⟨hne _, 11, by simp [plr], rfl⟩

/-- One step of the flip graph, read on Hearsight's triads, is a flip P, L or R, both ways. -/
theorem adj_undual {x y : ChordDuality.Chord 12} (h : (flipGraph plr).Adj x y) :
    undual x = P (undual y) ∨ undual x = L (undual y) ∨ undual x = R (undual y) := by
  have hy := wechsel_undual y
  rcases adj_plr.mp h.symm with rfl | rfl | rfl
  · exact Or.inr (Or.inr hy.1)
  · exact Or.inl hy.2.1
  · exact Or.inr (Or.inl hy.2.2)

/-- Each flip from the ball of `k` lands in the ball of `k + 1`; the ball of 5 holds all 24 triads. -/
theorem ball_step_all : ∀ t : Triad, ∀ k : Fin 6, (flipBall t k).all (fun s =>
    (flipBall t (min (k + 1) 5)).contains (P s) && (flipBall t (min (k + 1) 5)).contains (L s) &&
      (flipBall t (min (k + 1) 5)).contains (R s)) = true := by
  decide +kernel

theorem ball_step {t s : Triad} {k : ℕ} (hk : k ≤ 5) (hs : s ∈ flipBall t k) :
    P s ∈ flipBall t (min (k + 1) 5) ∧ L s ∈ flipBall t (min (k + 1) 5) ∧ R s ∈ flipBall t (min (k + 1) 5) := by
  have h := List.all_eq_true.mp (ball_step_all t ⟨k, by omega⟩) s hs
  simp only [Bool.and_eq_true, List.contains_iff_mem] at h
  exact ⟨h.1.1, h.1.2, h.2⟩

/-- A walk of `L` flips ending on `y` starts in the ball of `min L 5` around `y`. -/
theorem walk_mem_ball {x y : ChordDuality.Chord 12} (w : (flipGraph plr).Walk x y) :
    undual x ∈ flipBall (undual y) (min w.length 5) := by
  induction w with
  | nil => simp [flipBall]
  | @cons x v y h w ih =>
    rw [Walk.length_cons]
    have hk : min w.length 5 ≤ 5 := Nat.min_le_right _ _
    have step := ball_step hk ih
    have e : min (min w.length 5 + 1) 5 = min (w.length + 1) 5 := by omega
    rw [e] at step
    rcases adj_undual h with h' | h' | h' <;> rw [h']
    · exact step.1
    · exact step.2.1
    · exact step.2.2

/-- The fewest flips are at most `k` once the triad is in the ball of `k`. -/
theorem flipSteps_le_all : ∀ a b : Triad, ∀ k : Fin 6, (flipBall a k).contains b → flipSteps a b ≤ k := by
  decide +kernel

/-- A triad of the ball of `k` is reached by a walk of at most `k` flips. -/
theorem exists_walk_of_mem_ball (t : Triad) :
    ∀ (k : ℕ) (s : Triad), s ∈ flipBall t k → ∃ w : (flipGraph plr).Walk (dual t) (dual s), w.length ≤ k
  | 0, s, hs => by
    simp only [flipBall, List.mem_singleton] at hs
    exact ⟨hs ▸ .nil, by subst hs; simp⟩
  | k + 1, s, hs => by
    simp only [flipBall, List.mem_eraseDups, List.mem_append, List.mem_flatMap, List.mem_cons,
      List.not_mem_nil, or_false] at hs
    rcases hs with hs | ⟨s', hs', hflip⟩
    · obtain ⟨w, hw⟩ := exists_walk_of_mem_ball t k s hs
      exact ⟨w, by omega⟩
    · obtain ⟨w, hw⟩ := exists_walk_of_mem_ball t k s' hs'
      have hadj : (flipGraph plr).Adj (dual s') (dual s) := by
        have hy := wechsel_undual (dual s')
        rw [undual_dual] at hy
        apply adj_plr.mpr
        rcases hflip with rfl | rfl | rfl
        · right; left; rw [← hy.2.1, dual_undual]
        · right; right; rw [← hy.2.2, dual_undual]
        · left; rw [← hy.1, dual_undual]
      exact ⟨w.concat hadj, by rw [Walk.length_concat]; omega⟩

theorem mem_ball_flipSteps : ∀ a b : Triad, (flipBall a (flipSteps a b)).contains b = true := by
  decide +kernel

/-- **Hearsight's fewest flips are the distance of music-conjectures' flip graph** of P, L, R on 12 notes. -/
theorem flipSteps_eq_dist (a b : Triad) : flipSteps a b = (flipGraph plr).dist (dual a) (dual b) := by
  obtain ⟨w, hw⟩ := exists_walk_of_mem_ball a _ b (List.contains_iff_mem.mp (mem_ball_flipSteps a b))
  have hr : (flipGraph plr).Reachable (dual a) (dual b) := ⟨w⟩
  obtain ⟨w', hw'⟩ := hr.exists_walk_length_eq_dist
  have hb := walk_mem_ball w'
  rw [undual_dual, undual_dual] at hb
  have h1 := flipSteps_le_all b a ⟨min w'.length 5, by omega⟩ (List.contains_iff_mem.mpr hb)
  have h2 := dist_le w
  have hsymm := flipSteps_symm a (mem_triads a.1 a.2) b (mem_triads b.1 b.2)
  simp only at h1
  omega

/-- **Between two major triads, twice the steps between their roots** on the note graph (the Tonnetz folded onto the
    clock: minor thirds, major thirds, fifths, both ways): `flipGraph_dist_false_false`, stated on every note clock,
    read on Hearsight's flips. -/
theorem flipSteps_major (r s : PC) :
    flipSteps (r, true) (s, true) = 2 * (noteGraph plr).dist (show ZMod 12 from r) (show ZMod 12 from s) := by
  rw [flipSteps_eq_dist]
  exact flipGraph_dist_false_false _ _

/-- Two major triads are at most four flips apart (music-conjectures' `major_flipDist_le_four`). -/
theorem flipSteps_major_le_four (r s : PC) : flipSteps (r, true) (s, true) ≤ 4 := by
  rw [flipSteps_eq_dist]
  exact major_flipDist_le_four _ _

/-! ## Every triad within five flips, from the general theorem -/

/-- Any two of Hearsight's triads are joined by a walk of the flip graph. -/
theorem reachable_dual (a b : Triad) : (flipGraph plr).Reachable (dual a) (dual b) :=
  ⟨(exists_walk_of_mem_ball a _ b (List.contains_iff_mem.mp (mem_ball_flipSteps a b))).choose⟩

/-- **Never more than five flips**, for every pair of triads: `flipDist_le_five` (four between two of the same kind,
    five between a major and a minor one), read on Hearsight's `flipSteps`. `Change.lean`'s `flipSteps_le_five` checks
    it by `decide`. -/
theorem flipSteps_le_five_of_dist (a b : Triad) : flipSteps a b ≤ 5 := by
  rw [flipSteps_eq_dist]
  exact flipDist_le_five _ _

/-- A walk of the flip graph, read on Hearsight's triads, is a word of P, L, R of its length (`Triads.lean`'s `run`). -/
theorem exists_word_of_walk {x y : ChordDuality.Chord 12} (w : (flipGraph plr).Walk x y) :
    ∃ ws : List Op, ws.length = w.length ∧ run ws (undual x) = undual y := by
  induction w with
  | nil => exact ⟨[], rfl, rfl⟩
  | @cons x v y h w ih =>
    obtain ⟨ws, hl, hr⟩ := ih
    have hx := wechsel_undual x
    rcases adj_plr.mp h with rfl | rfl | rfl
    · exact ⟨.R :: ws, by simp [hl], by simp only [run, List.foldl_cons, Op.apply, ← hx.1]; exact hr⟩
    · exact ⟨.P :: ws, by simp [hl], by simp only [run, List.foldl_cons, Op.apply, ← hx.2.1]; exact hr⟩
    · exact ⟨.L :: ws, by simp [hl], by simp only [run, List.foldl_cons, Op.apply, ← hx.2.2]; exact hr⟩

/-- The words of `Triads.lean`'s `words n` are those of `n` letters. -/
theorem mem_words : ∀ (n : ℕ) (w : List Op), w ∈ words n ↔ w.length = n
  | 0, w => by cases w <;> simp [words]
  | n + 1, w => by
    simp only [words, List.mem_flatMap, List.mem_cons, List.not_mem_nil, or_false]
    constructor
    · rintro ⟨w', hw', rfl | rfl | rfl⟩ <;> simp [(mem_words n w').mp hw']
    · intro h
      obtain _ | ⟨o, w'⟩ := w
      · simp at h
      · refine ⟨w', (mem_words n w').mpr (by simpa using h), ?_⟩
        cases o <;> simp

/-- From every triad to every triad, a word of at most five flips: `flipDist_le_five` turned into a word. -/
theorem exists_word_le_five (a b : Triad) : ∃ ws : List Op, ws.length ≤ 5 ∧ run ws a = b := by
  obtain ⟨w, hw⟩ := (reachable_dual a b).exists_walk_length_eq_dist
  obtain ⟨ws, hl, hr⟩ := exists_word_of_walk w
  rw [undual_dual, undual_dual] at hr
  exact ⟨ws, by rw [hl, hw]; exact flipDist_le_five _ _, hr⟩

/-- **`Triads.lean`'s `every_triad_within_5`, from the general theorem**: every triad is reached from C major by a
    word of at most five letters (there by `decide` over the 364 words; here from `flipDist_le_five`, and from every
    triad, `exists_word_le_five`). -/
theorem every_triad_within_5_of_dist : ∀ r : PC, ∀ m : Bool,
    (wordsUpTo 5).any (fun w => run w (0, true) == (r, m)) := by
  intro r m
  obtain ⟨ws, hl, hr⟩ := exists_word_le_five (0, true) (r, m)
  simp only [List.any_eq_true, beq_iff_eq, wordsUpTo, List.mem_flatMap, List.mem_range]
  exact ⟨ws, ⟨ws.length, by omega, (mem_words _ _).mpr rfl⟩, hr⟩

/-- **Between two minor triads, twice the steps between their fifths** on the note graph: `flipGraph_dist_true_true`
    (the minor triad on `r` is the mirror of the major one on `r + 7`). -/
theorem flipSteps_minor (r s : PC) :
    flipSteps (r, false) (s, false) =
      2 * (noteGraph plr).dist (show ZMod 12 from (r + 7 : PC)) (show ZMod 12 from (s + 7 : PC)) := by
  rw [flipSteps_eq_dist]
  exact flipGraph_dist_true_true _ _

/-- Two minor triads are as many flips apart as the major triads a fifth above their roots (C minor and D minor as G
    and A). -/
theorem flipSteps_minor_eq_major (r s : PC) : flipSteps (r, false) (s, false) = flipSteps (r + 7, true) (s + 7, true) := by
  rw [flipSteps_minor, flipSteps_major]

/-- **From a major to a minor triad, an odd number of flips**: one more than twice the steps from the major root to
    the root of a major triad one flip from the minor one (`exists_flipGraph_dist_false_true`). -/
theorem flipSteps_major_minor (r s : PC) :
    ∃ k ∈ plr, flipSteps (r, true) (s, false) =
      2 * (noteGraph plr).dist (show ZMod 12 from r) ((show ZMod 12 from (s + 7 : PC)) - k) + 1 := by
  obtain ⟨k, hk, -, h⟩ := exists_flipGraph_dist_false_true (reachable_dual (r, true) (s, false))
  exact ⟨k, hk, by rw [flipSteps_eq_dist]; exact h⟩

end Bridge
