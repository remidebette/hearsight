import MusicSpec.Pole

/-!
# The Tonnetz on a torus

The spec of `torus_position`, `torus_note` and `torus_cell` in `hearsight/triads.py`. The Tonnetz
repeats: three major thirds make the octave, and four minor thirds. So the whole plane of it is
twelve notes on a sheet 3 major thirds by 4 minor thirds whose opposite edges are glued, a torus
(A. Crans, T. Fiore, R. Satyendra, "Musical Actions of Dihedral Groups", section 5, glue the edges of
a rectangle of the Tonnetz; B. Hughes, *Open Music Theory*, "Neo-Riemannian Triadic Progressions",
section "The Tonnetz"). Neither source puts the 3 and the 4 apart, nor the chords below on it: that
is ours, computed and proved here.

- **Where a note sits** (`pos`): its place round the circle of 3 (major thirds) and round the circle
  of 4 (minor thirds), the note's number mod 3 and mod 4. Twelve places, each holding one note
  (`pos_noteAt`, `noteAt_pos`): the Chinese remainder theorem for 12 = 3 × 4, 3 and 4 having no
  common factor. A major third up is one step round the circle of 3, a minor third down one step
  round the circle of 4, a fifth both (`steps`). Each pad of the Tonnetz layout (`Pads.tonnetzPad`,
  up-right a major third, up-left a minor third down) lies over the place (a mod 3, b mod 4): the
  pads are the plane, the torus is the plane folded up (`pad_on_torus`).
- **The circles**: the notes of one augmented triad are one circle of 3, those with the same place
  round the circle of 4 (`augmented_circles`): four of them. The notes of one diminished seventh
  are one circle of 4, those with the same place round the circle of 3 (`diminished_circles`):
  three of them. Going round the Cube Dance's ring (`ring`: C+, E♭+, D+, D♭+) is going once round the
  circle of 4, one augmented circle to the next (`ring_round_torus`).
- **The chords**: a major triad is the triangle (a, b), (a + 1, b), (a + 1, b − 1) of its root's
  place (a, b), a minor triad (a, b), (a, b − 1), (a + 1, b − 1) (`triangles`). So the square of
  the four places from a note holds two triads, the major and the minor triad on that note, P of
  each other, their shared fifth the square's diagonal (`squares_hold_P`): 12 squares, 24 triads.
- **A closed surface with no hole but its own** (`sides_two_triads`, `euler`): 12 notes, 36 sides
  (3 from each note: a major third, a minor third, a fifth up), 24 triangles, each side held by two
  triangles; 12 − 36 + 24 = 0, the Euler characteristic of a torus. Round each note its six
  triangles are the PLR cycle of the note (Augmented.lean, `walks`), so the surface has no edge.
- **The cycles as bands**: a P and L cycle is the band of squares between two neighbouring
  augmented circles, once round the circle of 3 (`PL_bands`); a P and R cycle is the band between
  two neighbouring diminished circles, once round the circle of 4 (`PR_bands`). The L and R cycle
  follows the fifths, one step round both circles at a time: twelve steps to come back, four times
  round the circle of 3 and three times round the circle of 4 (`fifths_wind`), a (3, 4) torus knot.

What depends on the 12: all of it. 12 = 3 × 4 with 3 and 4 without a common factor is what makes
the sheet 3 by 4 and every note appear once. On 24 notes (quarter tones) the major and minor thirds
(8 and 6 steps) reach only the 12 even notes: the Tonnetz of 24 notes is two tori, the second a
quarter tone up (`thirds_in_24`). Mathlib's names: `pos` is `ZMod.chineseRemainder` for 3 and 4.

Method: `decide` on the 12 notes, the 24 triads and the 12 places; the pads by `omega`. Compared
with the Python by `scripts/spec_test.py` (`torus.tsv`).
-/

namespace Torus

/-- A note's place on the torus: round the circle of 3 (major thirds) and round the circle of 4
    (minor thirds); the note's number mod 3 and mod 4 (the Python's `torus_position`). -/
def pos (x : PC) : Fin 3 × Fin 4 := (Fin.ofNat 3 x.val, Fin.ofNat 4 x.val)

/-- The note at a place: `a` major thirds up and `b` minor thirds down from C (4a + 9b; the
    Python's `torus_note`). -/
def noteAt (p : Fin 3 × Fin 4) : PC := Fin.ofNat 12 (4 * p.1.val + 9 * p.2.val)

/-- The twelve places, round the circle of 3 first. -/
def places : List (Fin 3 × Fin 4) :=
  (List.range 4).flatMap fun b => (List.range 3).map fun a => (Fin.ofNat 3 a, Fin.ofNat 4 b)

/-- Each place holds one note and each note has one place. -/
theorem pos_noteAt : ∀ a : Fin 3, ∀ b : Fin 4, pos (noteAt (a, b)) = (a, b) := by decide
theorem noteAt_pos : ∀ x : PC, noteAt (pos x) = x := by decide

/-- Twelve places, each once; the notes on them are the twelve notes. -/
theorem places_twelve : places.length = 12 ∧ places.Nodup ∧ (places.map noteAt).isPerm allPCs = true := by decide

/-- A major third up is one step round the circle of 3, a minor third down one step round the circle
    of 4, a fifth up both. -/
theorem steps : ∀ x : PC,
    pos (x + 4) = ((pos x).1 + 1, (pos x).2) ∧ pos (x + 9) = ((pos x).1, (pos x).2 + 1) ∧
      pos (x + 7) = ((pos x).1 + 1, (pos x).2 - 1) := by
  decide

/-- Every pad of the Tonnetz layout, over the whole unbounded grid, lies over the place (a mod 3,
    b mod 4): the grid of pads is the torus unrolled. -/
theorem pad_on_torus (a b : Int) :
    Pads.pcOf (Pads.tonnetzPad a b) = noteAt (Fin.ofNat 3 (a % 3).toNat, Fin.ofNat 4 (b % 4).toNat) := by
  apply Fin.ext
  simp only [Pads.pcOf, Pads.tonnetzPad, Pads.padNote, noteAt, Fin.ofNat]
  omega

/-! ## The circles -/

/-- The notes of the augmented triad on `x` are the circle of 3 through it: the notes with its place
    round the circle of 4. -/
theorem augmented_circles : ∀ x y : PC,
    (Symmetric.augmentedTriad.map (Clock.shift x)).contains y = ((pos y).2 == (pos x).2) := by
  decide

/-- The notes of the diminished seventh on `x` are the circle of 4 through it: the notes with its
    place round the circle of 3. -/
theorem diminished_circles : ∀ x y : PC,
    (Symmetric.diminishedSeventh.map (Clock.shift x)).contains y = ((pos y).1 == (pos x).1) := by
  decide

/-- The Cube Dance's ring, C+, E♭+, D+, D♭+, goes once round the circle of 4, one step down at a time. -/
theorem ring_round_torus : ring.map (fun c => (pos (Fin.ofNat 12 c.1.val)).2) = [0, 3, 2, 1] := by decide

/-! ## The chords -/

/-- The square a triad lies in: its root's place (the Python's `torus_cell`). -/
def cell (t : Triad) : Fin 3 × Fin 4 := pos t.1

/-- A major triad's notes are at (a, b), (a + 1, b), (a + 1, b − 1) from its root's place, a minor
    triad's at (a, b), (a, b − 1), (a + 1, b − 1). -/
theorem triangles : ∀ r : PC, ∀ m : Bool,
    (notes (r, m)).map pos = if m then [pos r, ((pos r).1 + 1, (pos r).2), ((pos r).1 + 1, (pos r).2 - 1)]
      else [pos r, ((pos r).1, (pos r).2 - 1), ((pos r).1 + 1, (pos r).2 - 1)] := by
  decide

/-- Each square holds two triads, the major and the minor one on the note at its corner, P of each
    other: 12 squares, 24 triads. -/
theorem squares_hold_P : ∀ a : Fin 3, ∀ b : Fin 4,
    triads.filter (cell · == (a, b)) = [(noteAt (a, b), true), (noteAt (a, b), false)] ∧
      P (noteAt (a, b), true) = (noteAt (a, b), false) := by
  decide

/-! ## A closed surface: the Euler characteristic -/

/-- The sides of the triangles, three from each note: a major third, a minor third and a fifth up. -/
def sides : List (PC × PC) := allPCs.flatMap fun x => [(x, x + 4), (x, x + 3), (x, x + 7)]

/-- No side twice, either way round; each side is held by exactly two triads; no two notes 3, 4 or 5
    half steps apart (the shorter way) are left without a side. -/
theorem sides_two_triads :
    (sides ++ sides.map fun s => (s.2, s.1)).Nodup ∧
      (∀ s ∈ sides, (triads.filter fun t => (notes t).contains s.1 && (notes t).contains s.2).length = 2) ∧
      ∀ x y : PC, [3, 4, 5].contains (shortestDistance x y) → (sides.contains (x, y) || sides.contains (y, x)) := by
  decide

/-- 12 notes, 36 sides, 24 triangles: 12 − 36 + 24 = 0, the Euler characteristic of a torus. -/
theorem euler : (allPCs.length : Int) - sides.length + triads.length = 0 := by decide

/-! ## The cycles as bands -/

/-- A P and L cycle: the squares with one place round the circle of 4, the band between two augmented
    circles. -/
theorem PL_bands : ∀ r : PC, ∀ m : Bool, ∀ u ∈ triads, (Op.cycle .P .L (r, m)).contains u = ((cell u).2 == (cell (r, m)).2) := by
  decide

/-- A P and R cycle: the squares with one place round the circle of 3, the band between two
    diminished circles. -/
theorem PR_bands : ∀ r : PC, ∀ m : Bool, ∀ u ∈ triads, (Op.cycle .P .R (r, m)).contains u = ((cell u).1 == (cell (r, m)).1) := by
  decide

/-- Up the fifths: every place once in twelve steps, four times round the circle of 3 (12 = 4 × 3)
    and three times round the circle of 4 (12 = 3 × 4). -/
theorem fifths_wind :
    ((List.range 12).map fun k => pos (Fin.ofNat 12 (7 * k))).Nodup ∧
      ((List.range 12).map fun k => (pos (Fin.ofNat 12 (7 * k))).1).count 0 = 4 ∧
      ((List.range 12).map fun k => (pos (Fin.ofNat 12 (7 * k))).2).count 0 = 3 := by
  decide

/-! ## On 24 notes -/

/-- On 24 notes the major and minor thirds (8 and 6 steps) reach, from 0, the 12 even notes only. -/
theorem thirds_in_24 :
    ((List.range 3).flatMap fun a => (List.range 4).map fun b => (Fin.ofNat 24 (8 * a + 18 * b))).isPerm
      ((List.range 12).map fun k => Fin.ofNat 24 (2 * k)) = true := by
  decide

end Torus
