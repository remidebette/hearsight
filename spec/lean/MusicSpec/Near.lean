import MusicSpec.Pole

/-!
# The chords a half step away: how far the note that moves most goes

The spec of the last part of `hearsight/triads.py` (`largest_step`, `NEAR`, `Near`, `near`). Two ways to
say how near two triads are: in all, `halfSteps` (Augmented.lean), the half steps every note moves added
up, the "taxicab distance" (D. Tymoczko, "Geometrical Methods in Recent Music Theory", *Music Theory
Online* 16/1 (2010), [5]); note by note, `largestStep`, how far the note that moves most goes. Triads
whose notes each move at most a half step are J. Douthett and P. Steinbach's P(m,0) relations
("Parsimonious Graphs", *Journal of Music Theory* 42/2 (1998), pp. 241–263, read: the definition
p. 243, the notes the two share held and, of the others, m moved by a half step and n by a whole step,
with four triad examples in Fig. 1, p. 244; as S. Reenan and R. Bass also give it, *Music Theory
Online* 22/2 (2016), [1.1]). Every fact below is computed and proved here.

- **The note that moves most** (`largestStep`): a distance on the 28 chords of the Cube Dance, as
  `halfSteps` is (`largestStep_symm`, `largestStep_eq_zero`, `largestStep_triangle`), never more than
  `halfSteps` and never less than a third of it (`largestStep_halfSteps`). From C, 9 triads are at 1,
  12 at 2 and 2 at 3 (G♭ and B♭m: `largestStep_from_C`).
- **Each note at most a half step** (`near t 1 3`): nine from every triad, always the same nine moves
  (`near_each_names`): one note moving, P and L; two, S, N, PL and LP; all three, H and the triad a
  half step up and down (+½, −½). The notes that move are as many as the half steps in all
  (`near_each_moving`). The four with two notes moving are the Weitzmann region of the triad's
  augmented triad, but the triad itself and its R (`near_two_region`): each goes through the augmented
  triad, one half step in and one out. The three with every note moving are `allHalfSteps`
  (Pole.lean; `near_three_all_half_steps`). Symmetric (`near_each_symm`).
- **At most two half steps in all** (`near t 6 2`): seven, P, L, R, S, N, PL, LP (`near_total_names`);
  against the other reading, R comes in (one note a whole step) and H, +½, −½ go out.
- **Complete** (`near_complete`): each reading lists exactly the triads, other than the triad itself,
  that near, each once. So the ten names (`nearNames`) are all it takes.

What depends on the 12 notes: the half step up and down as root steps (1 and 11), the 24 triads, the
moves' root steps and everything proved by `decide`.

Method: `decide` on the 24 triads, their 576 pairs, and the 28 chords for the distance. Compared with
the Python by `scripts/spec_test.py` (`near.tsv`).
-/

/-! ## The note that moves most -/

/-- The largest step of one note, notes `xs` paired in order with `ys`, each the shorter way round. -/
def largestPaired (xs ys : List PC) : Nat := ((xs.zip ys).map fun (x, y) => shortestDistance x y).foldl max 0

/-- How far the note that moves most goes, the pairing taken that makes this least (the Python's
    `largest_step`). -/
def largestStep (a b : Trichord) : Nat := ((orders3 b.notes).map (largestPaired a.notes)).foldl min 6

/-- Symmetric. -/
theorem largestStep_symm : ∀ a ∈ dance, ∀ b ∈ dance, largestStep a b = largestStep b a := by decide +kernel

/-- Zero only from a chord to itself. -/
theorem largestStep_eq_zero : ∀ a ∈ dance, ∀ b ∈ dance, (largestStep a b = 0 ↔ a = b) := by decide +kernel

/-- Never more than through a third chord: the triangle inequality, on every triple of the 28. -/
theorem largestStep_triangle : ∀ a ∈ dance, ∀ b ∈ dance, ∀ c ∈ dance,
    largestStep a c ≤ largestStep a b + largestStep b c := by
  decide +kernel

/-- Never more than the half steps in all, never less than a third of them. -/
theorem largestStep_halfSteps : ∀ a ∈ dance, ∀ b ∈ dance,
    largestStep a b ≤ halfSteps a b ∧ halfSteps a b ≤ 3 * largestStep a b := by
  decide +kernel

/-- From C to each of the 24 triads, in `triads`' order: 9 at 1, 12 at 2, G♭ and B♭m at 3. -/
theorem largestStep_from_C : triads.map (fun t => largestStep (.inl (0, true)) (.inl t)) =
    [0, 1, 1, 1, 2, 2, 2, 2, 1, 1, 2, 1, 3, 2, 2, 2, 1, 1, 2, 2, 2, 3, 1, 2] := by
  decide

/-! ## The chords a half step away -/

/-- The moves the chords near a triad are named by (the Python's `NEAR`): a flip, S, N, a word of two
    flips, H, a half step up (+½) or down (−½). -/
inductive NearName | flip (o : Op) | S | N | two (a b : Op) | H | up | down
  deriving DecidableEq, Repr

/-- The move a name stands for. On 12 notes, a half step down is 11 up. -/
def NearName.move : NearName → Triad → Triad
  | .flip o => o.apply
  | .S => _root_.S
  | .N => _root_.N
  | .two a b => run [a, b]
  | .H => _root_.H
  | .up => T 1
  | .down => T 11

/-- A flip's letter. -/
def Op.letter : Op → String | .P => "P" | .L => "L" | .R => "R"

/-- The name as the Python writes it: "P", "S", "PL", "+½". -/
def NearName.text : NearName → String
  | .flip o => o.letter
  | .S => "S" | .N => "N"
  | .two a b => a.letter ++ b.letter
  | .H => "H" | .up => "+½" | .down => "−½"

/-- The ten names, in the Python's order (`NEAR`). -/
def nearNames : List NearName :=
  [.flip .P, .flip .L, .flip .R, .S, .N, .two .P .L, .two .L .P, .H, .up, .down]

/-- A triad near another (the Python's `Near`): the triad, its name, how many notes move, the half
    steps in all. -/
structure Near where
  triad : Triad
  name : NearName
  moving : Nat
  total : Nat
  deriving DecidableEq, Repr

/-- The triads other than `t` reached by one of the ten moves with every note moving at most `each`
    half steps and all of them at most `total`, by half steps in all, then in `nearNames`' order (the
    Python's `near`). -/
def near (t : Triad) (each total : Nat) : List Near :=
  (List.range total).flatMap fun i => nearNames.filterMap fun n =>
    let u := n.move t
    if u != t && halfSteps (.inl t) (.inl u) == i + 1 && largestStep (.inl t) (.inl u) ≤ each then
      some ⟨u, n, 3 - common t u, i + 1⟩
    else none

/-- From C, each note at most a half step: Cm, Em; C♯m, Fm, A♭, E; A♭m, C♯, B. At most two half steps
    in all: Cm, Em, Am, C♯m, Fm, A♭, E. -/
theorem near_C : (near (0, true) 1 3).map (·.triad) =
      [(0, false), (4, false), (1, false), (5, false), (8, true), (4, true), (8, false), (1, true), (11, true)] ∧
    (near (0, true) 6 2).map (·.triad) =
      [(0, false), (4, false), (9, false), (1, false), (5, false), (8, true), (4, true)] := by
  decide

/-- Each note at most a half step: from every triad the same nine moves, in this order. -/
theorem near_each_names : ∀ r : PC, ∀ m : Bool, (near (r, m) 1 3).map (·.name) =
    [.flip .P, .flip .L, .S, .N, .two .P .L, .two .L .P, .H, .up, .down] := by
  decide

/-- Two of them move one note, four move two, three move all three; as many notes move as half steps
    in all, so each note that moves goes a half step. -/
theorem near_each_moving : ∀ r : PC, ∀ m : Bool,
    (near (r, m) 1 3).map (·.moving) = [1, 1, 2, 2, 2, 2, 3, 3, 3] ∧ (near (r, m) 1 3).all (fun n => n.moving == n.total) := by
  decide

/-- At most two half steps in all: from every triad P, L, R, S, N, PL and LP, in this order. -/
theorem near_total_names : ∀ r : PC, ∀ m : Bool, (near (r, m) 6 2).map (·.name) =
    [.flip .P, .flip .L, .flip .R, .S, .N, .two .P .L, .two .L .P] := by
  decide

/-- Complete and sound: each reading lists exactly the triads other than `t` that near, each once. -/
theorem near_complete : ∀ t ∈ triads, ((near t 1 3).map (·.triad)).Nodup ∧ ((near t 6 2).map (·.triad)).Nodup ∧
    ∀ u ∈ triads, (near t 1 3).any (·.triad == u) = (u != t && largestStep (.inl t) (.inl u) ≤ 1) ∧
      (near t 6 2).any (·.triad == u) = (u != t && halfSteps (.inl t) (.inl u) ≤ 2) := by
  decide +kernel

/-- Symmetric: `u` is a half step a note from `t` exactly when `t` is from `u`. -/
theorem near_each_symm : ∀ t ∈ triads, ∀ u ∈ triads,
    (near t 1 3).any (·.triad == u) = (near u 1 3).any (·.triad == t) := by
  decide +kernel

/-- The four with two notes moving: the region of the triad's augmented triad, but itself and its R. -/
theorem near_two_region : ∀ t ∈ triads, ∀ u ∈ triads,
    ((near t 1 3).filter (·.moving == 2)).any (·.triad == u) =
      ((region (regionOf t)).contains u && u != t && u != R t) := by
  decide +kernel

/-- The three with every note moving: the triads every note reaches by a half step (Pole.lean). -/
theorem near_three_all_half_steps : ∀ t ∈ triads, ∀ u ∈ triads,
    ((near t 1 3).filter (·.moving == 3)).any (·.triad == u) = (allHalfSteps t).contains u := by
  decide +kernel
