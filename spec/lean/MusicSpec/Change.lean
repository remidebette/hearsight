import MusicSpec.Near
import MusicSpec.MoveNames

/-!
# Changing a chord: the 23 others, by three measures

The spec of `hearsight/triads.py`'s `flips`, `change_name`, `changes` and `ranked`, which the theory
guide's figure "Change a chord" (docs/change.html) draws. From a major or minor triad, the 23 others
are measured three ways:

- **notes kept** (`common`, Triads.lean): 2, 1 or 0. Harmony built on shared notes is D. Kopp's
  "common-tone tonality" (*Chromatic Transformations in Nineteenth-Century Music*, 2002, ch. 7);
- **half steps** (`halfSteps`, Augmented.lean): the semitones the three voices move in all, R. Cohn's
  "voice-leading work" (*Audacious Euphony*, 2012, p. 6), the chords grouped by the largest single voice
  (`largestStep`, Near.lean) and each group ordered by them;
- **flips** (`flipSteps`, new here): the fewest of P, L, R, each a step across a side of the Tonnetz.

What is proved, all on the 12-note clock (`decide` on the 24 triads and their 576 pairs):

- **A distance** (`flipSteps_eq_zero`, `flipSteps_symm`, `flipSteps_triangle`), the same in every
  key (`flipSteps_transpose`), one exactly for P, L and R (`flipSteps_one`), never more than 5
  (`flipSteps_le_five`; B♭m from C needs 5, Triads.lean's `Bbm_needs_5`).
- **Against the half steps** (`halfSteps_le_twice_flipSteps`): each flip moves one voice one or two
  half steps, so the half steps are at most twice the flips; and the two part ways
  (`measures_disagree`): C to F is 2 flips but 3 half steps, C to F minor 3 flips but 2 (D.
  Tymoczko, *A Geometry of Music*, 2011, p. 412), C to D♭ 4 flips but 3 half steps. The algebra of
  the moves does not by itself fix how far the notes go (J. Hook, *Exploring Musical Spaces*, 2023,
  p. 310): the two measures rank the same chords differently.
- **The same shape from every chord** (`change_counts`): from every triad, of the 23 others 3 keep two
  notes, 9 one and 11 none; 2 are 1 half step away, 5 are 2, 7 are 3, and 3 each are 4, 5 and 6; 3 are 1
  flip away, 6 are 2, 8 are 3, 5 are 4 and 1 is 5. The half-step measure's groups (`change_largest_counts`),
  by the note that moves most: 9 no note more than a half step (the nine of Near.lean's `near_complete`), 12
  a whole step, 2 three half steps, each group with the same counts of half steps in all.
- **The short names** (`changeName`, `changeName_nine`): a move of `namedMoves` (P, L, R, S, N, H, R′)
  or the same kind a half step up or down (+½, −½); from every triad exactly 9 of the 23 have one, and
  each name once.

What holds for every clock size is not stated here: the flips of other clocks are Clock.lean's
`flipThrough`, and their distances are not computed. Compared with the Python by
`scripts/spec_test.py` (`change.tsv`, the 576 ordered pairs).
-/

/-! ## The fewest flips -/

/-- The triads reached from `t` by at most `k` flips, each once. -/
def flipBall (t : Triad) : Nat → List Triad
  | 0 => [t]
  | k + 1 => let b := flipBall t k; (b ++ b.flatMap fun s => [P s, L s, R s]).eraseDups

/-- The fewest flips P, L, R from `a` to `b` (the Python's `triads.flips`); 6 if none within 5, which
    never happens (`flipSteps_le_five`). -/
def flipSteps (a b : Triad) : Nat := ((List.range 6).find? fun k => (flipBall a k).contains b).getD 6

/-- From C to each of the 24 triads, in `triads`' order. -/
theorem flipSteps_from_C : triads.map (flipSteps (0, true)) =
    [0, 1, 4, 3, 4, 3, 2, 3, 2, 1, 2, 3, 4, 3, 2, 3, 2, 3, 2, 1, 4, 5, 4, 3] := by
  decide

/-- Zero only from a triad to itself. -/
theorem flipSteps_eq_zero : ∀ a ∈ triads, ∀ b ∈ triads, (flipSteps a b = 0 ↔ a = b) := by decide +kernel

/-- One exactly for P, L and R. -/
theorem flipSteps_one : ∀ a ∈ triads, ∀ b ∈ triads, (flipSteps a b = 1 ↔ (b = P a ∨ b = L a ∨ b = R a)) := by
  decide +kernel

/-- The same both ways. -/
theorem flipSteps_symm : ∀ a ∈ triads, ∀ b ∈ triads, flipSteps a b = flipSteps b a := by decide +kernel

/-- Never more than through a third triad. -/
theorem flipSteps_triangle : ∀ a ∈ triads, ∀ b ∈ triads, ∀ c ∈ triads,
    flipSteps a c ≤ flipSteps a b + flipSteps b c := by
  decide +kernel

/-- The same in every key: moving both triads by the same distance keeps it. -/
theorem flipSteps_transpose : ∀ k : PC, ∀ a ∈ triads, ∀ b ∈ triads, flipSteps (T k a) (T k b) = flipSteps a b := by
  decide +kernel

/-- Never more than 5. -/
theorem flipSteps_le_five : ∀ a ∈ triads, ∀ b ∈ triads, flipSteps a b ≤ 5 := by decide +kernel

/-! ## Flips against half steps -/

/-- The half steps are at most twice the flips: each flip moves one voice by one or two half steps. -/
theorem halfSteps_le_twice_flipSteps : ∀ a ∈ triads, ∀ b ∈ triads,
    halfSteps (.inl a) (.inl b) ≤ 2 * flipSteps a b := by
  decide +kernel

/-- They part ways: C to F 2 flips, 3 half steps; C to F minor 3 flips, 2 half steps; C to D♭ 4 flips,
    3 half steps. Each of the three keeps one note or none, so the notes kept tell them apart less. -/
theorem measures_disagree :
    flipSteps (0, true) (5, true) = 2 ∧ halfSteps (.inl (0, true)) (.inl (5, true)) = 3 ∧ common (0, true) (5, true) = 1 ∧
      flipSteps (0, true) (5, false) = 3 ∧ halfSteps (.inl (0, true)) (.inl (5, false)) = 2 ∧ common (0, true) (5, false) = 1 ∧
      flipSteps (0, true) (1, true) = 4 ∧ halfSteps (.inl (0, true)) (.inl (1, true)) = 3 ∧ common (0, true) (1, true) = 0 := by
  decide

/-! ## The same shape from every chord -/

/-- How many of `xs` equal each of `0, …, n - 1`. -/
def tally (xs : List Nat) (n : Nat) : List Nat := (List.range n).map fun k => xs.count k

/-- From every triad: of the 23 others, by notes kept (0, 1, 2), by half steps (1 to 6) and by flips
    (1 to 5), always as many. -/
theorem change_counts : ∀ t ∈ triads,
    let others := triads.filter (· != t)
    tally (others.map (common t)) 3 = [11, 9, 3] ∧
      (tally (others.map fun u => halfSteps (.inl t) (.inl u)) 7).drop 1 = [2, 5, 7, 3, 3, 3] ∧
      (tally (others.map (flipSteps t)) 6).drop 1 = [3, 6, 8, 5, 1] := by
  decide +kernel

/-- By the note that moves most (`largestStep`, the half-step measure's groups): from every triad, of the 23
    others 9 move no note more than a half step (Near.lean's `near t 1 3`, by `near_complete`), 12 no note more
    than a whole step, and 2 move a note three half steps; and inside each group as many at each count of half
    steps in all: 2, 4, 3 at one to three; 1, 4, 3, 2, 2 at two to six; 1, 1 at five and six. -/
theorem change_largest_counts : ∀ t ∈ triads,
    let others := triads.filter (· != t)
    let group := fun k => (others.filter fun u => largestStep (.inl t) (.inl u) == k).map fun u => halfSteps (.inl t) (.inl u)
    (tally (others.map fun u => largestStep (.inl t) (.inl u)) 4).drop 1 = [9, 12, 2] ∧
      (tally (group 1) 7).drop 1 = [2, 4, 3, 0, 0, 0] ∧ (tally (group 2) 7).drop 1 = [0, 1, 4, 3, 2, 2] ∧
      (tally (group 3) 7).drop 1 = [0, 0, 0, 0, 1, 1] := by
  decide +kernel

/-! ## The short names -/

/-- The short name of the move from `a` to `b` (the Python's `change_name`): a move of `namedMoves`, else
    +½ or −½ for the same kind a half step up or down (Near.lean's names), else "". On 12 notes a half
    step down is 11 up. -/
def changeName (a b : Triad) : String :=
  match namedMoves.find? (fun m => m.2 a == b) with
  | some m => m.1
  | none => if T 1 a == b then "+½" else if T 11 a == b then "−½" else ""

/-- From every triad exactly 9 of the 23 others have a short name, each name once. -/
theorem changeName_nine : ∀ t ∈ triads,
    let named := (triads.filter (· != t)).map (changeName t) |>.filter (· != "")
    named.length = 9 ∧ named.Nodup := by
  decide +kernel
