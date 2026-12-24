import MusicSpec.Change
import MusicSpec.MirrorModes
import MusicSpec.Octatonic

/-!
# Chords of any shape: seventh chords and the others

The spec of `hearsight/shapes.py` (with `triads.steps_apart` and `largest_apart`), which the theory guide's page
"Seventh chords and other shapes" (docs/shapes.html) draws. A chord is a root and a shape, a list of distances
above it (`shapes`: the three-note, four-note and extended chords the guide shows, spelled as the repository
spells them).

**On every clock** (namespace `Clock`, proved by `grind` and induction on lists):

- a voice's step, the shorter way round (`dist`), is the same both ways (`dist_comm`), after a transposition
  (`dist_shift`) and after a mirror (`dist_reflect`); so are the half steps of a pairing of voices (`cost_shift`,
  `cost_reflect`) and the fewest half steps over every pairing of two chords of the same size (`apart`:
  `apart_shift`, `apart_reflect`): moving a progression to another key, or turning it upside down, keeps how far
  its voices move;
- a shape keeps its distances above its root wherever it is put (`shapeNotes_distances`, `shapeNotes_shift`), and
  a mirror turns it into the shape of the same distances below the mirrored root (`shapeNotes_reflect`): the shape
  read backwards.

**On 12 notes** (namespace `Shapes`, by `decide`):

- where each shape lies on the Tonnetz (`footprint`, our rule: the least spread, then reaching furthest right, then
  highest), the triangles it covers, its other sides and its notes on no triangle (`footprints_four`,
  `triangles_four`): Cmaj7 is the triangles C and Em, Am7 (= C6) Am and C, C7 the triangle C and B♭ a minor third on,
  C°7 four notes in a row;
- the mirror's twin of each shape (`twins`): maj7, m7, 6, dim7, aug, dim, sus2, sus4 and 9 their own, 7 ↔ m7♭5,
  m6 → 7, major ↔ minor, maj9 ↔ m9, and none here for m(maj7), add9, 11 and 13;
- the same notes (`same_notes_identities`): C6 = Am7, Cm6 = Aø7, Csus2 = Gsus4, from every root;
- the fewest half steps generalise the triads' (`stepsApart_triads`); round the diminished seventh chords
  (`dim7_lowered`, `dim7_raised`, `one_dim7`): lowering any note of one a half step gives a dominant seventh, raising
  any a half-diminished seventh, and each dominant and each half-diminished seventh is one half step from exactly
  one; the chords one and two half steps away from each shape (`neighbour_counts`), the two-five-one and the
  tritone substitute (`two_five_one`), the key's sevenths by falling fifths and ii7 ♭II7 Imaj7 (`falling_fifths`);
- the triads in each shape (`triads_in_shapes`), a note added to C and Cm (`added_C`), and the two triads of a flip
  together (`flip_unions`): L a major seventh, R a minor seventh, P no shape (both thirds on one root);
- the sevenths of the major and the natural minor scale (`key_sevenths`);
- for the Jazz tab: the guide tones (`guide_tones_from_C`), tensions and avoid notes (`major_avoid_notes`), the
  major-third cycle (`coltrane_homes`) and the nine upper structures over a dominant seventh (`upper_from_C`,
  `upper_shift`);
- for Math fun: E. Gollin's lattice of sevenths in three dimensions (`gollinNote`, `gollinChord`): in a block of two
  cubes each way its tetrahedra up are dominant sevenths and those down half-diminished ones (`gollin_tetrahedra`),
  two of them sharing at most an edge (`gollin_edges`); the 7 and ø7 sharing three or two notes with one
  (`seventhFlips`: `seventh_flips_from_C`, `seventh_flips_shift`), exactly one sharing three, its note that goes
  moving a whole step (`one_three_note_flip`).

Compared with the Python by scripts/spec_test.py (shapes.tsv, shapechange.tsv, shapetriads.tsv,
modesevenths.tsv, gollin.tsv). The seventh chords round the diminished sevenths are drawn by R. Cohn, *Audacious Euphony*
(2012), pp. 150-158; the counts and footprints here are ours.
-/

namespace Clock

/-- How far one voice goes from `x` to `y`, the shorter way round (Pitch.lean's `shortestDistance` on 12 notes). -/
def dist {n : Nat} (x y : Fin n) : Nat := min (y - x).val (x - y).val

/-- The same both ways. -/
theorem dist_comm {n : Nat} (x y : Fin n) : dist x y = dist y x := by
  unfold dist; exact Nat.min_comm _ _

/-- The same in every key. -/
theorem dist_shift {n : Nat} [NeZero n] (k x y : Fin n) : dist (shift k x) (shift k y) = dist x y := by
  unfold dist shift; rw [add_sub_add_right_eq_sub, add_sub_add_right_eq_sub]

/-- The same in every mirror. -/
theorem dist_reflect {n : Nat} [NeZero n] (a b x y : Fin n) : dist (reflect a b x) (reflect a b y) = dist x y := by
  unfold dist; rw [reflect_sub_reflect, reflect_sub_reflect]; exact Nat.min_comm _ _

/-- The half steps of a pairing of voices, each pair (from, to). -/
def cost {n : Nat} (ps : List (Fin n × Fin n)) : Nat := (ps.map fun p => dist p.1 p.2).sum

/-- A pairing moved to another key moves its voices as far. -/
theorem cost_shift {n : Nat} [NeZero n] (k : Fin n) (ps : List (Fin n × Fin n)) :
    cost (ps.map fun p => (shift k p.1, shift k p.2)) = cost ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih => simp only [cost, List.map_cons, List.sum_cons, dist_shift] at *; rw [ih]

/-- A pairing in a mirror moves its voices as far. -/
theorem cost_reflect {n : Nat} [NeZero n] (a b : Fin n) (ps : List (Fin n × Fin n)) :
    cost (ps.map fun p => (reflect a b p.1, reflect a b p.2)) = cost ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih => simp only [cost, List.map_cons, List.sum_cons, dist_reflect] at *; rw [ih]

/-- Every way to put `x` into a list, from the front. -/
def insertAll {α : Type} (x : α) : List α → List (List α)
  | [] => [[x]]
  | y :: ys => (x :: y :: ys) :: (insertAll x ys).map (y :: ·)

/-- Every order of a list. -/
def perms {α : Type} : List α → List (List α)
  | [] => [[]]
  | x :: xs => (perms xs).flatMap (insertAll x)

theorem insertAll_map {α β : Type} (f : α → β) (x : α) (ys : List α) :
    insertAll (f x) (ys.map f) = (insertAll x ys).map (List.map f) := by
  induction ys with
  | nil => rfl
  | cons y ys ih => simp only [List.map_cons, insertAll, ih, List.map_map]; rfl

theorem perms_map {α β : Type} (f : α → β) (xs : List α) : perms (xs.map f) = (perms xs).map (List.map f) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, perms, ih, List.flatMap_map, List.map_flatMap, insertAll_map]

/-- The fewest half steps from the notes `xs` to the notes `ys`, the best order of `ys` against `xs` (the Python's
    `triads.steps_apart` on two chords of the same size). -/
def apart {n : Nat} (xs ys : List (Fin n)) : Nat :=
  ((perms ys).map fun o => cost (xs.zip o)).foldl min (cost (xs.zip ys))

/-- The same in every key: two chords moved together are as far apart. -/
theorem apart_shift {n : Nat} [NeZero n] (k : Fin n) (xs ys : List (Fin n)) :
    apart (xs.map (shift k)) (ys.map (shift k)) = apart xs ys := by
  have h : ∀ o : List (Fin n), cost ((xs.map (shift k)).zip (o.map (shift k))) = cost (xs.zip o) := fun o => by
    rw [List.zip_map, ← cost_shift k (xs.zip o)]; rfl
  unfold apart; rw [perms_map, List.map_map, h]; congr 1
  apply List.map_congr_left; intro o _; exact h o

/-- The same in every mirror: two chords turned over together are as far apart. -/
theorem apart_reflect {n : Nat} [NeZero n] (a b : Fin n) (xs ys : List (Fin n)) :
    apart (xs.map (reflect a b)) (ys.map (reflect a b)) = apart xs ys := by
  have h : ∀ o : List (Fin n), cost ((xs.map (reflect a b)).zip (o.map (reflect a b))) = cost (xs.zip o) := fun o => by
    rw [List.zip_map, ← cost_reflect a b (xs.zip o)]; rfl
  unfold apart; rw [perms_map, List.map_map, h]; congr 1
  apply List.map_congr_left; intro o _; exact h o

/-- The notes of a shape (distances above the root) on a root. -/
def shapeNotes {n : Nat} (r : Fin n) (s : List (Fin n)) : List (Fin n) := s.map (r + ·)

/-- A shape keeps its distances above its root. -/
theorem shapeNotes_distances {n : Nat} [NeZero n] (r : Fin n) (s : List (Fin n)) : (shapeNotes r s).map (· - r) = s := by
  unfold shapeNotes; rw [List.map_map]; conv => rhs; rw [← List.map_id s]
  apply List.map_congr_left; intro d _; simp only [Function.comp, id]; grind

/-- A shape moved to another key is the same shape on the moved root. -/
theorem shapeNotes_shift {n : Nat} (k r : Fin n) (s : List (Fin n)) :
    (shapeNotes r s).map (shift k) = shapeNotes (shift k r) s := by
  unfold shapeNotes shift; rw [List.map_map]; apply List.map_congr_left; intro d _; simp only [Function.comp]; grind

/-- A mirror turns a shape into the shape of the same distances below the mirrored root: its distances read
    backwards (C7, 0 4 7 10 on C, becomes 0 −4 −7 −10 on the mirror of C, a half-diminished seventh chord). -/
theorem shapeNotes_reflect {n : Nat} [NeZero n] (a b r : Fin n) (s : List (Fin n)) :
    (shapeNotes r s).map (reflect a b) = shapeNotes (reflect a b r) (s.map (0 - ·)) := by
  unfold shapeNotes reflect; rw [List.map_map, List.map_map]; apply List.map_congr_left; intro d _
  simp only [Function.comp]; grind

end Clock

namespace Shapes

open Clock
open Pads (samePCs)

/-! ## The shapes -/

/-- The shapes the guide shows, by name (as the Python spells them) and distances above the root: three notes,
    four notes, extensions (the Python's `shapes.SHAPES` with `moves.tones`). On 12 notes. -/
def shapes : List (String × List PC) :=
  [("", [0, 4, 7]), ("m", [0, 3, 7]), ("dim", [0, 3, 6]), ("aug", [0, 4, 8]), ("sus2", [0, 2, 7]), ("sus4", [0, 5, 7]),
   ("maj7", [0, 4, 7, 11]), ("7", [0, 4, 7, 10]), ("m7", [0, 3, 7, 10]), ("m7♭5", [0, 3, 6, 10]), ("dim7", [0, 3, 6, 9]),
   ("m(maj7)", [0, 3, 7, 11]), ("6", [0, 4, 7, 9]), ("m6", [0, 3, 7, 9]), ("add9", [0, 2, 4, 7]),
   ("9", [0, 2, 4, 7, 10]), ("maj9", [0, 2, 4, 7, 11]), ("m9", [0, 2, 3, 7, 10]), ("11", [0, 4, 7, 10, 2, 5]),
   ("13", [0, 4, 7, 9, 10])]

/-- The names of the shapes, in order. -/
def names : List String := shapes.map (·.1)

/-- The four-note shapes. -/
def four : List String := (names.drop 6).take 9

/-- A shape's distances above the root. -/
def tonesOf (s : String) : List PC := ((shapes.find? (·.1 == s)).map (·.2)).getD []

/-- A chord: a root and a shape's name. -/
abbrev Shaped := PC × String

/-- A chord's notes, in its shape's order. -/
def notesOf (c : Shaped) : List PC := shapeNotes c.1 (tonesOf c.2)

/-- The first chord of the shapes `among`, then by root from C, holding exactly the notes `xs`. -/
def named (among : List String) (xs : List PC) : Option Shaped :=
  ((among.flatMap fun s => allPCs.map fun r => (r, s)).find? fun c => samePCs (notesOf c) xs)

/-- Whether the notes `xs` are a chord of shape `s` on some root. -/
def isShape (s : String) (xs : List PC) : Bool := allPCs.any fun r => samePCs (notesOf (r, s)) xs

/-- The chords holding exactly the notes of `c`: `c` first, then by the shapes' order, each shape's roots up from
    c's (the Python's `same_notes`). -/
def sameNotes (c : Shaped) : List Shaped :=
  c :: (names.flatMap fun s => (List.range 12).map fun k => (c.1 + Fin.ofNat 12 k, s)).filter
    fun d => d != c && samePCs (notesOf d) (notesOf c)

/-- Same notes, from every root: C6 and Am7, Cm6 and Aø7, Csus2 and Gsus4. -/
theorem same_notes_identities : ∀ r : PC,
    samePCs (notesOf (r, "6")) (notesOf (r + 9, "m7")) ∧ samePCs (notesOf (r, "m6")) (notesOf (r + 9, "m7♭5")) ∧
      samePCs (notesOf (r, "sus2")) (notesOf (r + 7, "sus4")) := by
  decide

/-- From C, the shapes that hold the same notes as another: the augmented triads (three roots), sus2 and sus4, m7
    and 6, m7♭5 and m6, the diminished sevenths (four roots); every other shape alone. -/
theorem same_notes_from_C : names.map (fun s => ((sameNotes (0, s)).length)) =
    [1, 1, 1, 3, 2, 2, 1, 1, 2, 2, 4, 1, 2, 2, 1, 1, 1, 1, 1, 1] := by
  decide

/-! ## On the Tonnetz -/

/-- A pad of the Tonnetz layout: steps up-right (a major third) and up-left (a minor third down), Pads.lean's. -/
abbrev Pad := Int × Int

/-- The steps across a side of the grid between two pads. -/
def gridSteps (p q : Pad) : Nat := ((q.1 - p.1).natAbs + (q.2 - p.2).natAbs + (q.1 - p.1 + (q.2 - p.2)).natAbs) / 2

/-- Every two of a list, in order. -/
def pairs {α : Type} : List α → List (α × α)
  | [] => []
  | x :: xs => xs.map (x, ·) ++ pairs xs

/-- The sum of the grid steps between every two pads. -/
def spread (ps : List Pad) : Nat := ((pairs ps).map fun (p, q) => gridSteps p q).sum

/-- The pads searched, a from −3 to 3 and b from −4 to 4, a first. -/
def window : List Pad :=
  List.flatMap (fun (i : Nat) => List.map (fun (j : Nat) => (((i : Int) - 3, (j : Int) - 4) : Pad)) (List.range 9)) (List.range 7)

/-- The pads of the window holding the note `d` above the root's. -/
def placesOf (d : PC) : List Pad := window.filter fun p => Pads.pcOf (Pads.tonnetzPad p.1 p.2) == d

/-- Every choice of one from each list, the first list's outermost. -/
def product {α : Type} : List (List α) → List (List α)
  | [] => [[]]
  | c :: cs => c.flatMap fun p => (product cs).map (p :: ·)

/-- What the placement minimises, in order: the spread, minus how far right (a − b), minus how high (a + b). -/
def placeKey (ps : List Pad) : Nat × Int × Int :=
  (spread ps, -((ps.map fun p => p.1 - p.2).sum), -((ps.map fun p => p.1 + p.2).sum))

def keyLt (x y : Nat × Int × Int) : Bool := x.1 < y.1 || (x.1 == y.1 && (x.2.1 < y.2.1 || (x.2.1 == y.2.1 && x.2.2 < y.2.2)))

/-- Where each note of a shape lies, the root on (0, 0): the placement with the least `placeKey`, the first on a tie
    (the Python's `footprint`). -/
def footprint (s : String) : List Pad :=
  match ((((tonesOf s).drop 1).map placesOf) |> product).map ((0, 0) :: ·) with
  | [] => []
  | x :: xs => xs.foldl (fun best y => if keyLt (placeKey y) (placeKey best) then y else best) x

/-- A triangle's corners from its root's pad: up for a major triad, down for a minor one. -/
def cornersOf (p : Pad) (major : Bool) : List Pad :=
  if major then [p, (p.1 + 1, p.2), (p.1 + 1, p.2 - 1)] else [p, (p.1, p.2 - 1), (p.1 + 1, p.2 - 1)]

/-- The triangles whose corners are all notes of the footprint: each its root's pad and whether it is major. -/
def triangles (s : String) : List (Pad × Bool) :=
  ((footprint s).flatMap fun p => [(p, true), (p, false)]).filter fun (p, m) => (cornersOf p m).all (footprint s).contains

/-- The sides between two notes of the footprint that are no side of its triangles. -/
def lines (s : String) : List (Pad × Pad) :=
  (pairs (footprint s)).filter fun (p, q) =>
    gridSteps p q == 1 && !((triangles s).any fun (t, m) => (cornersOf t m).contains p && (cornersOf t m).contains q)

/-- The notes of the footprint on no triangle. -/
def ringed (s : String) : List Pad := (footprint s).filter fun p => !((triangles s).any fun (t, m) => (cornersOf t m).contains p)

/-- The footprints of the four-note shapes: maj7 C E G B, 7 with B♭ a minor third past G, m7, m7♭5, dim7 in a row
    of minor thirds, m(maj7), 6 with A above C, m6, add9 with D two fifths right. -/
theorem footprints_four : four.map footprint =
    [[(0, 0), (1, 0), (1, -1), (2, -1)], [(0, 0), (1, 0), (1, -1), (1, -2)], [(0, 0), (0, -1), (1, -1), (1, -2)],
     [(0, 0), (0, -1), (0, -2), (1, -2)], [(0, 0), (0, -1), (0, -2), (0, -3)], [(0, 0), (0, -1), (1, -1), (2, -1)],
     [(0, 0), (1, 0), (1, -1), (0, 1)], [(0, 0), (0, -1), (1, -1), (0, 1)], [(0, 0), (2, -2), (1, 0), (1, -1)]] := by
  decide +kernel

/-- The triangles each four-note shape covers (root pad, major), its other sides, its notes on no triangle: Cmaj7
    is C and Em sharing a side, C7 the triangle C, one side and B♭ ringed, Cm7 Cm and E♭, Cø7 E♭m with C ringed,
    C°7 no triangle and three sides, Cm(maj7) Cm with B, C6 C and Am, Cm6 Cm with A, Cadd9 C with D. -/
theorem triangles_four : four.map (fun s => (triangles s, (lines s).length, (ringed s).length)) =
    [([((0, 0), true), ((1, 0), false)], 0, 0), ([((0, 0), true)], 1, 1), ([((0, 0), false), ((0, -1), true)], 0, 0),
     ([((0, -1), false)], 1, 1), ([], 3, 4), ([((0, 0), false)], 1, 1), ([((0, 0), true), ((0, 1), false)], 0, 0),
     ([((0, 0), false)], 1, 1), ([((0, 0), true)], 1, 1)] := by
  decide +kernel

/-- The three-note shapes: the major and minor triangles, and four rows of three: the diminished triad and the
    augmented triad along the minor and the major thirds, sus2 and sus4 along the fifths, sus2 from its root, sus4
    round it. -/
theorem footprints_three : (names.take 6).map footprint =
    [[(0, 0), (1, 0), (1, -1)], [(0, 0), (0, -1), (1, -1)], [(0, 0), (0, -1), (0, -2)], [(0, 0), (1, 0), (2, 0)],
     [(0, 0), (2, -2), (1, -1)], [(0, 0), (-1, 1), (1, -1)]] := by
  decide +kernel

/-! ## The mirror -/

/-- A shape upside down: its distances below the root, as distances above it. -/
def turned (s : String) : List PC := (tonesOf s).map (0 - ·)

/-- The shape a mirror turns `s` into: itself when its notes turned over are a chord of the same shape, else the
    first of the shapes that is, else none (the Python's `twin`). -/
def twin (s : String) : Option String := (s :: names).find? fun t => isShape t (turned s)

/-- The twins: maj7, m7, dim7, m(maj7)'s none, 6 its own, m6 → 7; the triads major ↔ minor, dim, aug, sus2, sus4
    their own; 9 its own, maj9 ↔ m9, 11 and 13 none. -/
theorem twins : names.map twin =
    [some "m", some "", some "dim", some "aug", some "sus2", some "sus4",
     some "maj7", some "m7♭5", some "m7", some "7", some "dim7", none, some "6", some "7", none,
     some "9", some "m9", some "maj9", none, none] := by
  decide +kernel

/-- A mirror sends each chord of a shape that has a twin to a chord of its twin's shape: the notes mirrored, on
    every root, through the mirror of every sum (two pairs of notes with the same sum are the same mirror,
    Mirror.lean's `reflect_eq_iff`). -/
theorem mirror_is_twin : ∀ s ∈ names, ∀ r q : PC, ∀ t, twin s = some t → isShape t ((notesOf (r, s)).map (reflect q 0)) := by
  decide +kernel

/-! ## Changing a chord of four notes -/

/-- The fewest half steps between two chords of the same size (the Python's `triads.steps_apart`). -/
def stepsApart (xs ys : List PC) : Nat := apart xs ys

/-- How far the voice that moves most goes, the order of `ys` taken that makes this least (`largest_apart`). -/
def largestApart (xs ys : List PC) : Nat := ((perms ys).map (largestPaired xs)).foldl min 12

/-- On the triads and augmented triads, the triads' measures (Augmented.lean's `halfSteps`, Near.lean's
    `largestStep`): one rule for chords of every size. -/
theorem stepsApart_triads : ∀ a ∈ dance, ∀ b ∈ dance,
    stepsApart a.notes b.notes = halfSteps a b ∧ largestApart a.notes b.notes = largestStep a b := by
  decide +kernel

/-- The chords of four notes, each set of notes once, by the first four-note shape naming it then by root (the
    Python's `SEVENTHS`, 75). -/
def sevenths : List Shaped := ((four.flatMap fun s => allPCs.map fun r => named four (notesOf (r, s))).filterMap id).eraseDups

theorem sevenths_count : sevenths.length = 75 := by decide +kernel

/-- The notes of `a` that `b` keeps. -/
def kept (a b : Shaped) : Nat := ((notesOf a).filter (notesOf b).contains).length

/-- Whether `b` is reached from `a` with `k` voices moving a half step each and the others kept. -/
def halfStepsAway (k : Nat) (a b : Shaped) : Bool :=
  kept a b + k == (notesOf a).length && stepsApart (notesOf a) (notesOf b) == k && largestApart (notesOf a) (notesOf b) == 1

/-- The notes of a chord with note `i` moved by `d`. -/
def moveNote (xs : List PC) (i : Nat) (d : PC) : List PC := xs.set i (xs.getD i 0 + d)

/-- Lowering any note of a diminished seventh chord a half step makes a dominant seventh. -/
theorem dim7_lowered : ∀ d ∈ dims, ∀ i ∈ List.range 4, isShape "7" (moveNote (dimNotes d) i 11) := by decide

/-- Raising any note of a diminished seventh chord a half step makes a half-diminished seventh. -/
theorem dim7_raised : ∀ d ∈ dims, ∀ i ∈ List.range 4, isShape "m7♭5" (moveNote (dimNotes d) i 1) := by decide

/-- Each dominant seventh, and each half-diminished seventh, is one half step from exactly one diminished seventh
    chord; a major seventh, a minor seventh and a minor-major seventh from none. -/
theorem one_dim7 : ∀ r : PC,
    (dims.filter fun d => stepsApart (notesOf (r, "7")) (dimNotes d) == 1).length = 1 ∧
      (dims.filter fun d => stepsApart (notesOf (r, "m7♭5")) (dimNotes d) == 1).length = 1 ∧
      (dims.filter fun d => stepsApart (notesOf (r, "maj7")) (dimNotes d) == 1).length = 0 ∧
      (dims.filter fun d => stepsApart (notesOf (r, "m7")) (dimNotes d) == 1).length = 0 ∧
      (dims.filter fun d => stepsApart (notesOf (r, "m(maj7)")) (dimNotes d) == 1).length = 0 := by
  decide +kernel

/-- From the chord of each four-note shape on C, how many of the 75 are one half step away (one voice moving, three
    kept) and how many two (two voices a half step each, two kept): maj7 3 and 3, 7 4 and 13, m7 6 and 6, m7♭5 4 and
    13, dim7 8 and 12, m(maj7) 2 and 6, 6 as m7, m6 as m7♭5, add9 1 and 6. -/
theorem neighbour_counts : four.map (fun s => ((sevenths.filter (halfStepsAway 1 (0, s))).length,
    (sevenths.filter (halfStepsAway 2 (0, s))).length)) =
    [(3, 3), (4, 13), (6, 6), (4, 13), (8, 12), (2, 6), (6, 6), (4, 13), (1, 6)] := by
  decide +kernel

/-- In C: Dm7 to G7 keeps D and F, 3 half steps in all, a voice a whole step (A to G); G7 to Cmaj7 the same; G7 to
    D♭7, its tritone substitute, keeps the tritone B and F and moves the two others a half step each. -/
theorem two_five_one :
    (kept (2, "m7") (7, "7"), stepsApart (notesOf (2, "m7")) (notesOf (7, "7")), largestApart (notesOf (2, "m7")) (notesOf (7, "7"))) = (2, 3, 2) ∧
      (kept (7, "7") (0, "maj7"), stepsApart (notesOf (7, "7")) (notesOf (0, "maj7")), largestApart (notesOf (7, "7")) (notesOf (0, "maj7"))) = (2, 3, 2) ∧
      halfStepsAway 2 (7, "7") (1, "7") = true := by
  decide

/-- In C: the seven sevenths of the key by falling fifths, Cmaj7 Fmaj7 Bø7 Em7 Am7 Dm7 G7 back to Cmaj7, each keeping two
    notes and moving the two others at most a whole step (3 or 4 half steps in all); Dm7 to D♭7 to Cmaj7, the tritone
    substitute in the two-five-one, each keeping one note and moving every other voice a half step. -/
theorem falling_fifths :
    ([((0 : PC), "maj7"), (5, "maj7"), (11, "m7♭5"), (4, "m7"), (9, "m7"), (2, "m7"), (7, "7"), (0, "maj7")].zip
        [((5 : PC), "maj7"), (11, "m7♭5"), (4, "m7"), (9, "m7"), (2, "m7"), (7, "7"), (0, "maj7")]).map
        (fun (a, b) => (kept a b, stepsApart (notesOf a) (notesOf b), largestApart (notesOf a) (notesOf b))) =
      [(2, 4, 2), (2, 3, 2), (2, 3, 2), (2, 4, 2), (2, 4, 2), (2, 3, 2), (2, 3, 2)] ∧
    (kept (2, "m7") (1, "7"), stepsApart (notesOf (2, "m7")) (notesOf (1, "7")), largestApart (notesOf (2, "m7")) (notesOf (1, "7"))) = (1, 3, 1) ∧
    (kept (1, "7") (0, "maj7"), stepsApart (notesOf (1, "7")) (notesOf (0, "maj7")), largestApart (notesOf (1, "7")) (notesOf (0, "maj7"))) = (1, 3, 1) := by
  decide +kernel

/-! ## Guide tones -/

/-- Where a chord's third is looked for, in order: the major and the minor third, then the suspended fourth and second
    standing in where there is no third (the Python's `shapes.GUIDE_THIRDS`). On 12 notes. -/
def guideThirds : List PC := [4, 3, 5, 2]

/-- Where its seventh is looked for: the minor and the major seventh, then the sixth (the diminished seventh's own
    seventh, and the sixth chord's) (`shapes.GUIDE_SEVENTHS`). On 12 notes. -/
def guideSevenths : List PC := [10, 11, 9]

/-- A chord's guide tones, its third then its seventh, those it has: the first of each list that its shape holds,
    above the root (`shapes.guide_tones`). The voicing of a ii-V-I on its guide tones: D. Tymoczko, *A Geometry of
    Music*, 2011, §10.1, p. 353; the stand-ins where there is no third or no seventh are ours. -/
def guideTones (c : Shaped) : List PC :=
  [guideThirds, guideSevenths].filterMap (fun ds => ds.find? (tonesOf c.2).contains) |>.map (c.1 + ·)

/-- From C, the guide tones of every shape: E B♭ for C7, E B for Cmaj7, E♭ B♭ for Cm7 and Cø7, E♭ A for C°7, E A for
    C6, F for Csus4, D for Csus2, E alone where there is no seventh (C, Caug, Cadd9). -/
theorem guide_tones_from_C : names.map (fun s => guideTones (0, s)) =
    [[4], [3], [3], [4], [2], [5], [4, 11], [4, 10], [3, 10], [3, 10], [3, 9], [3, 11], [4, 9], [3, 9], [4],
     [4, 10], [4, 11], [3, 10], [4, 10], [4, 10]] := by
  decide

/-- The guide tones move with the root: on any root, those from C moved up to it. -/
theorem guide_tones_shift : ∀ r : PC, ∀ s ∈ names, guideTones (r, s) = (guideTones (0, s)).map (r + ·) := by
  decide

/-- A chord's guide tones are among its own notes. -/
theorem guide_tones_held : ∀ r : PC, ∀ s ∈ names, (guideTones (r, s)).all (notesOf (r, s)).contains := by
  decide

/-- In C: the two-five-one Dm7 G7 Cmaj7 on its guide tones, F C, B F, E B: at each move one tone stays and the other
    falls a half step (C to B, then F to E); G7 and its tritone substitute D♭7 hold the same two, B and F (C♭ and F). -/
theorem guide_two_five_one :
    (guideTones (2, "m7"), guideTones (7, "7"), guideTones (0, "maj7")) = ([5, 0], [11, 5], [4, 11]) ∧
      stepsApart (guideTones (2, "m7")) (guideTones (7, "7")) = 1 ∧
      stepsApart (guideTones (7, "7")) (guideTones (0, "maj7")) = 1 ∧
      samePCs (guideTones (7, "7")) (guideTones (1, "7")) = true := by
  decide

/-- Along the seven sevenths of C major by falling fifths, Cmaj7 Fmaj7 Bø7 Em7 Am7 Dm7 G7 and back to Cmaj7, one guide
    tone stays at each move and the other moves a step down: a whole step (B to A, E to D, A to G, D to C, G to F), then
    a half step from Dm7 to G7 to Cmaj7 (C to B, F to E). -/
theorem guide_falling_fifths :
    ([((0 : PC), "maj7"), (5, "maj7"), (11, "m7♭5"), (4, "m7"), (9, "m7"), (2, "m7"), (7, "7")].zip
        [((5 : PC), "maj7"), (11, "m7♭5"), (4, "m7"), (9, "m7"), (2, "m7"), (7, "7"), (0, "maj7")]).map
        (fun (a, b) => (((guideTones a).filter (guideTones b).contains).length, stepsApart (guideTones a) (guideTones b))) =
      [(1, 2), (1, 2), (1, 2), (1, 2), (1, 2), (1, 1), (1, 1)] := by
  decide

/-! ## Triads inside -/

/-- The four kinds of triad as shapes. -/
def triadShapes : List String := ["", "m", "dim", "aug"]

/-- The triads in a chord: by root up from its root, in the order major, minor, diminished, augmented, an augmented
    triad once (the Python's `triads_in`). -/
def triadsIn (c : Shaped) : List Shaped :=
  let all := ((List.range 12).flatMap fun k => triadShapes.map fun s => (c.1 + Fin.ofNat 12 k, s)).filter
    fun t => (notesOf t).all (notesOf c).contains
  all.foldl (fun acc t => if acc.any fun u => samePCs (notesOf u) (notesOf t) then acc else acc ++ [t]) []

/-- The triads in each four-note shape on C: Cmaj7 C and Em; C7 C and E°; Cm7 Cm and E♭; Cø7 C° and E♭m; C°7 four
    diminished triads; Cm(maj7) Cm and E♭+; C6 C and Am; Cm6 Cm and A°; Cadd9 C. -/
theorem triads_in_shapes : four.map (fun s => triadsIn (0, s)) =
    [[(0, ""), (4, "m")], [(0, ""), (4, "dim")], [(0, "m"), (3, "")], [(0, "dim"), (3, "m")],
     [(0, "dim"), (3, "dim"), (6, "dim"), (9, "dim")], [(0, "m"), (3, "aug")], [(0, ""), (9, "m")], [(0, "m"), (9, "dim")],
     [(0, "")]] := by
  decide +kernel

/-- Each note added to a triad that makes a four-note shape, with the chord (the Python's `added`). -/
def added (t : Triad) : List (PC × Shaped) :=
  ((List.range 11).map fun k => t.1 + Fin.ofNat 12 (k + 1)).filterMap fun x =>
    if (notes t).contains x then none else (named four (notes t ++ [x])).map (x, ·)

/-- C with D, A, B♭, B: Cadd9, Am7 (= C6), C7, Cmaj7; Cm with A♭, A, B♭, B: A♭maj7, Aø7 (= Cm6), Cm7, Cm(maj7). -/
theorem added_C : added (0, true) = [(2, (0, "add9")), (9, (9, "m7")), (10, (0, "7")), (11, (0, "maj7"))] ∧
    added (0, false) = [(8, (8, "maj7")), (9, (9, "m7♭5")), (10, (0, "m7")), (11, (0, "m(maj7)"))] := by
  decide

/-- A triad and its flip together: L makes a major seventh, R a minor seventh (the same notes as a sixth), P no
    four-note shape (both thirds on one root), from every triad. -/
theorem flip_unions : ∀ t ∈ triads,
    ((named four (notes t ++ leaving (L t) t)).map (·.2)) = some "maj7" ∧
      ((named four (notes t ++ leaving (R t) t)).map (·.2)) = some "m7" ∧
      named four (notes t ++ leaving (P t) t) = none := by
  decide +kernel

/-! ## In a key -/

/-- The chord of four notes on note `k` of mode `m` (0, 2, 4 and 6 scale steps up), as a distance above the home
    note and the shape naming it. -/
def seventhOn (m k : Nat) : Option Shaped :=
  named four ([0, 2, 4, 6].map fun j => scaleStep m (k + j))

/-- The seven sevenths of a mode (Scale.lean's numbering: 5 major, 2 natural minor). -/
def modeSevenths (m : Nat) : List (Option Shaped) := (List.range 7).map (seventhOn m)

/-- Major: Imaj7 ii7 iii7 IVmaj7 V7 vi7 viiø7; natural minor: i7 iiø7 ♭IIImaj7 iv7 v7 ♭VImaj7 ♭VII7. -/
theorem key_sevenths :
    modeSevenths 5 = [some (0, "maj7"), some (2, "m7"), some (4, "m7"), some (5, "maj7"), some (7, "7"), some (9, "m7"), some (11, "m7♭5")] ∧
      modeSevenths 2 = [some (0, "m7"), some (2, "m7♭5"), some (3, "maj7"), some (5, "m7"), some (7, "m7"), some (8, "maj7"), some (10, "7")] := by
  decide +kernel

/-! ## Tensions and avoid notes -/

/-- A chord's tensions in a scale (`shapes.tensions`): the scale's notes the chord does not hold, by their distance
    above the root, each with whether it is an avoid note, a half step above a note of the chord; none when the chord
    holds a note outside the scale. The rule: D. Tymoczko, *A Geometry of Music*, 2011, §10.1, p. 354, after
    M. Levine, *The Jazz Piano Book*, 1989. -/
def tensions (c : Shaped) (scale : List PC) : Option (List (PC × Bool)) :=
  if (notesOf c).all scale.contains then
    some <| (allPCs.map (c.1 + ·)).filterMap fun x =>
      if scale.contains x && !(notesOf c).contains x then some (x, (notesOf c).any (x - · == 1)) else none
  else none

/-- The avoid notes of a chord in a scale, from its tensions. -/
def avoidNotes (c : Shaped) (scale : List PC) : Option (List PC) :=
  (tensions c scale).map fun ts => (ts.filter (·.2)).map (·.1)

/-- The seven sevenths of C major and their avoid notes: Cmaj7 F (above E), Dm7 none, Em7 F and C (above E and B),
    Fmaj7 none, G7 C (above B), Am7 F (above E), Bø7 C (above B); each has three tensions. -/
theorem major_avoid_notes :
    (List.range 7).map (fun k => (seventhOn 5 k).bind fun c => avoidNotes c (modeSteps 5)) =
      [some [5], some [], some [5, 0], some [], some [0], some [5], some [0]] ∧
    (List.range 7).all (fun k => ((seventhOn 5 k).bind fun c => tensions c (modeSteps 5)).map List.length == some 3) = true := by
  decide +kernel

/-- A chord holding a note outside the scale has no tensions in it: D♭7 in C major. -/
theorem tensions_outside : tensions (1, "7") (modeSteps 5) = none := by decide


/-! ## The major-third cycle (the Jazz tab's figure J4) -/

/-- On 12 notes: the ii-V-I of the home `r` with the home reached through two other keys, each a major third below the
    last: ii7, then for ♭VI, III and I the dominant seventh a fifth above and the maj7 (in C: Dm7 E♭7 A♭maj7 B7 Emaj7
    G7 Cmaj7). -/
def coltraneCycle (r : PC) : List Shaped :=
  (r + 2, "m7") :: [r + 8, r + 4, r].flatMap fun t => [(t + 7, "7"), (t, "maj7")]

/-- The cycle's three homes are three equal steps of a major third down, and a fourth step would come back to the first:
    an augmented triad (on every note clock, `Clock.equal_steps_come_round`). -/
theorem coltrane_homes : ∀ r : PC,
    ((coltraneCycle r).filter (·.2 == "maj7")).map (·.1) = [r + 8, r + 8 + 8, r + 8 + 8 + 8] ∧ r + 8 + 8 + 8 = r := by
  decide

/-- Every dominant seventh of the cycle is the V of the chord after it: each new home is reached by its own V7. -/
theorem coltrane_dominants : ∀ r : PC,
    ((coltraneCycle r).zip (coltraneCycle r).tail).all (fun (a, b) => a.2 != "7" || a.1 == b.1 + 7) = true := by
  decide



/-! ## Upper structures (the Jazz tab's figure J5) -/

/-- The nine upper structures of the shorthand notation: a triad above a dominant seventh, named by its root above the
    dominant's (capitals major, small letters minor), its distance above the root and its shape (the Python's
    `shapes.UPPER_STRUCTURES`). On 12 notes. Source: M. Levine, *The Jazz Piano Book*, 1989, ch. 14,
    pp. 109-124 (Fig. 14-2, p. 109; Fig. 14-12, pp. 117-118; the chart Fig. 14-14, p. 119). -/
def upperStructures : List (String × PC × String) :=
  [("II", 2, ""), ("♭III", 3, ""), ("♭V", 6, ""), ("♭VI", 8, ""), ("VI", 9, ""),
   ("i", 0, "m"), ("♭ii", 1, "m"), ("♭iii", 3, "m"), ("♯iv", 6, "m")]

/-- The tensions an upper structure adds over the dominant seventh on `r`: the notes of the triad `t` the chord does not
    hold, by their distance above `r` (`shapes.upper_structures`). -/
def upperTensions (r : PC) (t : Shaped) : List PC :=
  (allPCs.map (r + ·)).filter fun x => (notesOf t).contains x && !(notesOf (r, "7")).contains x

/-- Over C7: USII D adds 9 ♯11 13; US♭III E♭ ♯9; US♭V G♭ ♭9 ♯11; US♭VI A♭ ♯9 ♭13; USVI A ♭9 13; USi Cm ♯9; US♭ii D♭m
    ♭9 ♭13; US♭iii E♭m ♯9 ♯11; US♯iv F♯m ♭9 ♯11 13. -/
theorem upper_from_C : upperStructures.map (fun u => upperTensions 0 (u.2.1, u.2.2)) =
    [[2, 6, 9], [3], [1, 6], [3, 8], [1, 9], [3], [1, 8], [3, 6], [1, 6, 9]] := by
  decide

/-- The tensions move with the root: over any dominant, those over C7 moved up to it. -/
theorem upper_shift : ∀ r : PC, upperStructures.all
    (fun u => upperTensions r (r + u.2.1, u.2.2) == (upperTensions 0 (u.2.1, u.2.2)).map (r + ·)) = true := by
  decide

/-! ## Gollin's sevenths in three dimensions (Math fun, figure 3f) -/

/-- The two shapes of E. Gollin's lattice ("Some Aspects of Three-Dimensional Tonnetze", *Journal of Music Theory* 42/2,
    1998, pp. 196-198): the tetrahedra pointing up are dominant sevenths, those pointing down half-diminished ones
    (the Python's `shapes.GOLLIN_SHAPES`). -/
def gollinShapes : List String := ["7", "m7♭5"]

/-- The note at the point `(i, j, k)` of the lattice from `o`: its three axes a major third, a fifth and a minor
    seventh, 4, 7 and 10 half steps (`shapes.gollin_note`, on 12 notes). -/
def gollinNote (o : PC) (p : Nat × Nat × Nat) : PC :=
  o + Fin.ofNat 12 (4 * p.1) + Fin.ofNat 12 (7 * p.2.1) + Fin.ofNat 12 (10 * p.2.2)

/-- The corners of the tetrahedron up from `q`: `q` and its three neighbours up the axes. -/
def gollinUp (q : Nat × Nat × Nat) : List (Nat × Nat × Nat) :=
  [q, (q.1 + 1, q.2.1, q.2.2), (q.1, q.2.1 + 1, q.2.2), (q.1, q.2.1, q.2.2 + 1)]

/-- The corners of the tetrahedron down in the unit cube from `q`: the four corners away from `q`. -/
def gollinDown (q : Nat × Nat × Nat) : List (Nat × Nat × Nat) :=
  [(q.1 + 1, q.2.1 + 1, q.2.2), (q.1 + 1, q.2.1, q.2.2 + 1), (q.1, q.2.1 + 1, q.2.2 + 1), (q.1 + 1, q.2.1 + 1, q.2.2 + 1)]

/-- The chord of a tetrahedron of the unit cube from `q`: up, the dominant seventh on `q`'s note; down, the
    half-diminished seventh on the note of `q + x + y` (`shapes.gollin_chord`). -/
def gollinChord (o : PC) (q : Nat × Nat × Nat) (down : Bool) : Shaped :=
  if down then (gollinNote o (q.1 + 1, q.2.1 + 1, q.2.2), "m7♭5") else (gollinNote o q, "7")

/-- The eight first corners of a block of two cubes each way (the figure's). -/
def gollinCorners : List (Nat × Nat × Nat) :=
  [0, 1].flatMap fun i => [0, 1].flatMap fun j => [0, 1].map fun k => (i, j, k)

/-- In the block, from any note: each tetrahedron's four notes are its chord's, up a dominant seventh (C E G B♭ from
    C), down a half-diminished one (B D F A). -/
theorem gollin_tetrahedra : ∀ o : PC, gollinCorners.all (fun q =>
    samePCs ((gollinUp q).map (gollinNote o)) (notesOf (gollinChord o q false)) &&
    samePCs ((gollinDown q).map (gollinNote o)) (notesOf (gollinChord o q true))) = true := by
  decide

/-- In the block two tetrahedra share at most two corners, an edge: never a face. -/
theorem gollin_edges : (gollinCorners.flatMap fun q => [gollinUp q, gollinDown q]).all (fun a =>
    (gollinCorners.flatMap fun q => [gollinUp q, gollinDown q]).all fun b =>
      a == b || (a.filter b.contains).length ≤ 2) = true := by
  decide

/-- The dominant and half-diminished sevenths sharing `k` notes with `c`, by root counted up from `c`'s, 7 before ø7. -/
def flipsSharing (k : Nat) (c : Shaped) : List Shaped :=
  (allPCs.flatMap fun d => gollinShapes.map fun s => (c.1 + d, s)).filter fun e => kept c e == k

/-- From a 7 or a ø7, those sharing three notes, then those sharing two (`shapes.seventh_flips`); none from another
    shape. -/
def seventhFlips (c : Shaped) : List Shaped :=
  if gollinShapes.contains c.2 then flipsSharing 3 c ++ flipsSharing 2 c else []

/-- From C7: Eø7 keeps three notes; E♭7, F♯7, A7, Cø7, C♯ø7, F♯ø7, Gø7, Aø7 and B♭ø7 two. From Eø7: C7 three, and nine
    two. -/
theorem seventh_flips_from_C :
    seventhFlips (0, "7") = [(4, "m7♭5"), (0, "m7♭5"), (1, "m7♭5"), (3, "7"), (6, "7"), (6, "m7♭5"), (7, "m7♭5"),
      (9, "7"), (9, "m7♭5"), (10, "m7♭5")] ∧
    seventhFlips (4, "m7♭5") = [(0, "7"), (4, "7"), (6, "7"), (7, "7"), (7, "m7♭5"), (9, "7"), (10, "7"),
      (10, "m7♭5"), (1, "m7♭5"), (3, "7")] := by
  decide

/-- The same from every root: the flips from C moved up to it. -/
theorem seventh_flips_shift : ∀ r : PC, gollinShapes.all (fun s =>
    seventhFlips (r, s) == (seventhFlips (0, s)).map fun e => (r + e.1, e.2)) = true := by
  decide

/-- Every dominant seventh has exactly one 7 or ø7 sharing three notes, the ø7 a major third up, and every ø7 one, the
    7 a major third down; the note that goes moves a whole step: the root up to the ninth (C to D, from C7 to Eø7). -/
theorem one_three_note_flip : ∀ r : PC,
    flipsSharing 3 (r, "7") = [(r + 4, "m7♭5")] ∧ flipsSharing 3 (r + 4, "m7♭5") = [(r, "7")] ∧
    (notesOf (r, "7")).filter (!(notesOf (r + 4, "m7♭5")).contains ·) = [r] ∧
    (notesOf (r + 4, "m7♭5")).filter (!(notesOf (r, "7")).contains ·) = [r + 2] := by
  decide

end Shapes
