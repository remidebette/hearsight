import MusicSpec.Change

/-!
# Steps with fifths: P, L, R and the move by a fifth

The spec of `hearsight/triads.py`'s `steps_with_fifths` and `fifth_path`, the fourth measure of the theory
guide's figure "Change a chord" (docs/change.html). A step is one of five moves: the flips P, L, R, or the
same kind of triad a fifth up or down (`D` and `D⁻¹`). C. L. Krumhansl, "Perceived Triad Distance",
*Journal of Music Theory* 42/2 (1998), pp. 265-281 (read): her D "shifts a major or minor triad up or down
a fifth" (p. 266), both ways one move; a distance is "the smallest number of transformations needed to
move from one triad to the other" (p. 269), and her Model 3 counts D, P, R and L. Tables 1 and 2
(pp. 270-271) give its paths from C major; `fifthSteps_from_C` agrees with their totals on all 23.
Of her three move sets, Model 3 fit the listeners' data best (Table 3, p. 272). Her data are measured
from C major only; the distance from every triad is ours.

What is proved, all on the 12-note clock (`decide` on the 24 triads and their 576 pairs; a fifth is 7
of the 12 notes, a fifth down 5):

- **A distance** (`fifthSteps_eq_zero`, `fifthSteps_symm`, `fifthSteps_triangle`), the same in every
  key (`fifthSteps_transpose`), one exactly for the five moves (`fifthSteps_one`), never more than 4
  (`fifthSteps_le_four`).
- **From C and from C minor** (`fifthSteps_from_C`, `fifthSteps_from_Cm`), and **the same shape from
  every chord** (`fifthSteps_counts`): of the 23 others 5 are one step away, 10 two, 7 three and 1 four
  (the same kind a tritone away).
- **Against the flips** (`fifthSteps_le_flipSteps`, `flipSteps_le_twice_fifthSteps`): never more than
  the flips, since the flips are three of the five moves; never less than half of them, since a fifth
  move is two flips (`fifth_is_two_flips`: L then R from a major triad, R then L from a minor one).
  From every triad (`fifthSteps_shorter_counts`) 12 of the 23 are as many steps as flips, 8 one fewer
  and 3 two fewer: from C, F and G (2 flips, 1 step), D♭, Dm, Fm, Gm, B and Bm one fewer, D, B♭ (4
  flips, 2 steps) and B♭m (5 flips, 3 steps) two fewer.
- **A shortest way** (`fifthPath`, `fifthPath_correct`): at each chord the first of the five moves, in
  `moves`' order, that leads one step nearer; it has as many moves as the distance, each move is the
  one it names, and it ends where it should.

On a clock of any size a fifth move is two flips, as Clock.lean's `flipThrough_flipThrough_shift`
proves (two flips are a transposition of the notes; on the triads, L then R moves a major triad up a fifth and a
minor one down a fifth, J. Hook's schritt S₇, "Uniform Triadic Transformations", JMT 46, 2002, p. 120 note 15,
so the fifth move is L then R from a major triad and R then L from a minor one); the distances of other clocks are not computed. Compared with
the Python by `scripts/spec_test.py` (`fifthsteps.tsv`, the 576 ordered pairs and their paths).
-/

namespace FifthSteps

/-- The five moves of one step, in this order (the Python's `triads.FIFTH_MOVES`): P, L, R, a fifth up
    (`D`, C to G) and a fifth down (`D⁻¹`, C to F). On 12 notes a fifth up is 7, down 5. Our `D` follows
    Krumhansl (1998, p. 266, both ways one move); in J. Hook's uniform triadic transformations, after D. Lewin,
    D is the fifth down, C to F, ⟨+, 5, 5⟩ (JMT 46, 2002, p. 65): our `D⁻¹`. -/
def moves : List (String × (Triad → Triad)) :=
  [("P", P), ("L", L), ("R", R), ("D", T 7), ("D⁻¹", T 5)]

/-- A fifth move is two flips: up, L then R from a major triad, R then L from a minor one; down, the
    other order. -/
theorem fifth_is_two_flips : ∀ t ∈ triads,
    T 7 t = (if t.2 then R (L t) else L (R t)) ∧ T 5 t = (if t.2 then L (R t) else R (L t)) := by
  decide

/-- The triads reached from `t` by at most `k` steps, each once. -/
def ball (t : Triad) : Nat → List Triad
  | 0 => [t]
  | k + 1 => let b := ball t k; (b ++ b.flatMap fun s => moves.map fun m => m.2 s).eraseDups

/-- The fewest steps from `a` to `b` (the Python's `triads.steps_with_fifths`); 5 if none within 4,
    which never happens (`fifthSteps_le_four`). -/
def fifthSteps (a b : Triad) : Nat := ((List.range 5).find? fun k => (ball a k).contains b).getD 5

/-- From C to each of the 24 triads, in `triads`' order: the totals of Krumhansl's Model 3, Tables 1
    and 2, pp. 270-271. -/
theorem fifthSteps_from_C : triads.map (fifthSteps (0, true)) =
    [0, 1, 3, 3, 2, 2, 2, 3, 2, 1, 1, 2, 4, 3, 1, 2, 2, 3, 2, 1, 2, 3, 3, 2] := by
  decide

/-- From C minor to each of the 24 triads, in `triads`' order. -/
theorem fifthSteps_from_Cm : triads.map (fifthSteps (0, false)) =
    [1, 0, 2, 3, 3, 2, 1, 2, 3, 2, 2, 1, 3, 4, 2, 1, 1, 2, 3, 2, 2, 2, 3, 3] := by
  decide

/-- Zero only from a triad to itself. -/
theorem fifthSteps_eq_zero : ∀ a ∈ triads, ∀ b ∈ triads, (fifthSteps a b = 0 ↔ a = b) := by decide +kernel

/-- One exactly for the five moves. -/
theorem fifthSteps_one : ∀ a ∈ triads, ∀ b ∈ triads,
    (fifthSteps a b = 1 ↔ (b = P a ∨ b = L a ∨ b = R a ∨ b = T 7 a ∨ b = T 5 a)) := by
  decide +kernel

/-- The same both ways. -/
theorem fifthSteps_symm : ∀ a ∈ triads, ∀ b ∈ triads, fifthSteps a b = fifthSteps b a := by decide +kernel

/-- Never more than through a third triad. -/
theorem fifthSteps_triangle : ∀ a ∈ triads, ∀ b ∈ triads, ∀ c ∈ triads,
    fifthSteps a c ≤ fifthSteps a b + fifthSteps b c := by
  decide +kernel

/-- The same in every key. -/
theorem fifthSteps_transpose : ∀ k : PC, ∀ a ∈ triads, ∀ b ∈ triads,
    fifthSteps (T k a) (T k b) = fifthSteps a b := by
  decide +kernel

/-- Never more than 4. -/
theorem fifthSteps_le_four : ∀ a ∈ triads, ∀ b ∈ triads, fifthSteps a b ≤ 4 := by decide +kernel

/-- From every triad, of the 23 others 5 are one step away, 10 two, 7 three, 1 four. -/
theorem fifthSteps_counts : ∀ t ∈ triads,
    (tally ((triads.filter (· != t)).map (fifthSteps t)) 5).drop 1 = [5, 10, 7, 1] := by
  decide +kernel

/-! ## Against the flips -/

/-- Never more than the fewest flips. -/
theorem fifthSteps_le_flipSteps : ∀ a ∈ triads, ∀ b ∈ triads, fifthSteps a b ≤ flipSteps a b := by
  decide +kernel

/-- Never less than half the fewest flips: a fifth move is two flips. -/
theorem flipSteps_le_twice_fifthSteps : ∀ a ∈ triads, ∀ b ∈ triads, flipSteps a b ≤ 2 * fifthSteps a b := by
  decide +kernel

/-- From every triad, of the 23 others 12 are as many steps as flips, 8 one fewer, 3 two fewer. -/
theorem fifthSteps_shorter_counts : ∀ t ∈ triads,
    tally ((triads.filter (· != t)).map fun u => flipSteps t u - fifthSteps t u) 3 = [12, 8, 3] := by
  decide +kernel

/-! ## A shortest way -/

/-- One shortest way from `a` to `b` (the Python's `triads.fifth_path`): at each chord the first move of
    `moves` that leads one step nearer, with its name and the chord it reaches. -/
def fifthPath (a b : Triad) : List (String × Triad) := go a 4
where
  go (s : Triad) : Nat → List (String × Triad)
    | 0 => []
    | fuel + 1 =>
      if s == b then [] else
        match moves.find? (fun m => fifthSteps (m.2 s) b < fifthSteps s b) with
        | some m => (m.1, m.2 s) :: go (m.2 s) fuel
        | none => []

/-- Following the moves of a way from `a`, each named move applied in turn, whether each lands on the
    chord the way gives. -/
def follows (a : Triad) : List (String × Triad) → Bool
  | [] => true
  | (n, u) :: rest => (moves.any fun m => m.1 == n && m.2 a == u) && follows u rest

/-- The way has as many moves as the distance, each the move it names, and ends on `b`. -/
theorem fifthPath_correct : ∀ a ∈ triads, ∀ b ∈ triads,
    (fifthPath a b).length = fifthSteps a b ∧ follows a (fifthPath a b) ∧
      ((fifthPath a b).getLast?.map (·.2)).getD a = b := by
  decide +kernel

end FifthSteps
