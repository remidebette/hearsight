import MusicSpec.Sharing
import MusicSpec.Symmetric

/-!
# H, the far side of the cycle: the octahedron of a P and L cycle

The spec of the last part of `hearsight/triads.py` (`all_half_steps`, `hexatonic`, `faces`, `joined`,
`opposite`). The name H, hexpole, and the P and L (hexatonic) cycle are B. Hughes's (*Open Music
Theory*, "Neo-Riemannian Triadic Progressions", p. 518); the octahedron below is not taken from a
source: it is computed and proved here.

- **Every note a half step** (`allHalfSteps`): from every triad exactly three triads are reached with
  every note moving one half step, each to a different note: the triad a half step up, the one a half
  step down, and H, the only one of the other kind. From a major triad H takes the root and the third
  down and the fifth up (C to A♭m: C to B, E to E♭, G to A♭), from a minor one the root down and the
  third and the fifth up. They are exactly the triads with no note in common 3 half steps away
  (`all_half_steps_three`, `H_voices`).
- **The leftover notes**: a triad and its H share no note and together are the six notes of its P and
  L cycle (`Symmetric.cycleNotes .P .L`, the augmented scale): H's chord is made of the notes of the
  cycle the triad does not use (`H_leftover`).
- **The octahedron**: the six notes of a P and L cycle, two joined when one of its faces holds both
  (`joined`); its faces (`faces`) are the chords of the Cube Dance whose notes all lie in the six: the
  cycle's six triads and two augmented triads, C+ and E♭+ for C (`faces_eight`). Each note is joined
  to four others and not to one, its `opposite`, which is the one note of the six a half step from it
  (`one_opposite`); each face holds one note of each opposite pair, so the 8 faces are the 8 ways to
  choose (`faces_pick_one`). H sends each note of a triad to its opposite (`H_through_centre`), each face
  to the opposite face, which shares no note with it, and the two augmented triads to each other
  (`opposite_faces`). Seen by its faces it is the Cube Dance's cube: two faces are as many half steps
  apart as the notes they do not share (`faces_distance`), so H is the far corner of the cube, 3 lines
  away, and the far chord of the cycle, three flips either way (`H_far_in_cycle`).
- **A mirror between two notes** (`mirrorSum`): H turns a triad upside down round the middle of the
  half step its lone voice takes (G and A♭ for C), as P and L turn it round the middle of two notes it
  keeps; all three mirror through a point between two notes of the clock, R, S, N and R′ through a note
  (`H_mirror`, `mirrors_between_notes`).
- **On the pads** (`Pads.tonnetz_H_major`, `Pads.tonnetz_H_minor`): on the Tonnetz layout two rows
  straight up is a half step up (`Pads.two_rows_up_fifth_or_half_step`); P moves one note of a triangle
  along that line, H all three, two one way and one the other, and the note that goes up lands on a
  pad three major thirds from the triangle of H's chord: the same note, as the grid closes after three.

What depends on the 12 notes: the half step, the six notes and two augmented triads of a cycle (three
major thirds make the octave), the pads' steps, and everything proved by `decide`. On a clock of 24
notes the point H mirrors through, the middle of a half step, is a note itself, a quarter tone
(`mirrors_between_notes`, in its docstring).

Method: `decide` on the 24 triads, the pads by the reduction of `Pads.tonnetz_moved_pc` as in
Augmented.lean. Compared with the Python by `scripts/spec_test.py` (`pole.tsv`).
-/

/-! ## Every note a half step -/

/-- Some pairing of `t`'s notes with `u`'s moves each one half step. -/
def everyNoteHalfStep (t u : Triad) : Bool :=
  (orders3 (notes u)).any fun ys => ((notes t).zip ys).all fun (x, y) => shortestDistance x y == 1

/-- The triads every note of `t` reaches by one half step, in `triads`' order (the Python's
    `all_half_steps`). -/
def allHalfSteps (t : Triad) : List Triad := triads.filter (everyNoteHalfStep t)

/-- From C: C♯, A♭ minor and B. -/
theorem allHalfSteps_C : allHalfSteps (0, true) = [(1, true), (8, false), (11, true)] := by decide

/-- Three from every triad: a half step up, a half step down, and H, the only one of the other kind;
    exactly the triads with no note in common 3 half steps away. -/
theorem all_half_steps_three : ∀ r : PC, ∀ m : Bool,
    sameTriads (allHalfSteps (r, m)) [(r + 1, m), (r + 11, m), H (r, m)] ∧ (allHalfSteps (r, m)).length = 3 ∧
      (allHalfSteps (r, m)).filter (·.2 != m) = [H (r, m)] ∧
      allHalfSteps (r, m) = triads.filter (fun u => common (r, m) u == 0 && halfSteps (.inl (r, m)) (.inl u) == 3) := by
  decide

/-! ## The octahedron of a P and L cycle -/

/-- Its faces: the chords of the Cube Dance whose notes all lie in the six notes of `t`'s P and L cycle,
    in `dance`'s order (the Python's `faces`). -/
def faces (t : Triad) : List Trichord :=
  let six := Symmetric.cycleNotes .P .L t
  dance.filter fun c => c.notes.all six.contains

/-- Two notes joined on the octahedron of `t`'s cycle: different, and held by one of its faces (the
    Python's `joined`). -/
def joined (x y : PC) (t : Triad) : Bool :=
  x != y && (faces t).any fun f => f.notes.contains x && f.notes.contains y

/-- The note of `t`'s cycle opposite `x`: the one other note not joined to it (the Python's
    `opposite`; `x` itself if there were none). -/
def opposite (x : PC) (t : Triad) : PC :=
  ((Symmetric.cycleNotes .P .L t).find? fun y => y != x && !joined x y t).getD x

/-- From C: the faces C, Cm, E, Em, A♭, A♭m, C+ and E♭+; the opposites of C, E and G are B, E♭ and A♭. -/
theorem faces_C : faces (0, true) =
    [.inl (0, true), .inl (0, false), .inl (4, true), .inl (4, false), .inl (8, true), .inl (8, false), .inr 0, .inr 3] ∧
      (notes (0, true)).map (opposite · (0, true)) = [11, 3, 8] := by
  decide

/-- Eight faces: the six triads of the cycle and two augmented triads. -/
theorem faces_eight : ∀ r : PC, ∀ m : Bool,
    (faces (r, m)).length = 8 ∧ sameTriads ((faces (r, m)).filterMap Sum.getLeft?) (Op.cycle .P .L (r, m)) ∧
      ((faces (r, m)).filter Sum.isRight).length = 2 := by
  decide

/-- Each of the six notes is joined to four and not to one, its opposite: the one note of the six a
    half step from it; the opposite of the opposite is the note again. -/
theorem one_opposite : ∀ r : PC, ∀ m : Bool, ∀ x ∈ Symmetric.cycleNotes .P .L (r, m),
    ((Symmetric.cycleNotes .P .L (r, m)).filter (joined x · (r, m))).length = 4 ∧
      (Symmetric.cycleNotes .P .L (r, m)).filter (fun y => y != x && !joined x y (r, m)) = [opposite x (r, m)] ∧
      (Symmetric.cycleNotes .P .L (r, m)).filter (fun y => shortestDistance x y == 1) = [opposite x (r, m)] ∧
      opposite (opposite x (r, m)) (r, m) = x := by
  decide +kernel

/-- Each face holds exactly one note of each opposite pair, so the 8 faces are the 8 ways to choose one
    note of each pair. -/
theorem faces_pick_one : ∀ r : PC, ∀ m : Bool, ∀ f ∈ faces (r, m), ∀ x ∈ notes (r, m),
    f.notes.contains x != f.notes.contains (opposite x (r, m)) := by
  decide +kernel

/-- H takes each note of a triad to its opposite: from a major triad the root and the third down a half
    step and the fifth up one; from a minor triad the root down, the third and the fifth up. -/
theorem H_through_centre : ∀ r : PC, ∀ m : Bool,
    Pads.samePCs ((notes (r, m)).map (opposite · (r, m))) (notes (H (r, m))) ∧
      (notes (r, m)).map (opposite · (r, m)) = if m then [r + 11, r + 3, r + 8] else [r + 11, r + 4, r + 8] := by
  decide +kernel

/-- Every note of a triad moves one half step to H's chord: root, third and fifth paired with the notes
    of `H_through_centre`. -/
theorem H_voices : ∀ r : PC, ∀ m : Bool, everyNoteHalfStep (r, m) (H (r, m)) = true := by decide

/-- A triad and its H share no note, and together are the six notes of its P and L cycle; H's chord is
    in that cycle. -/
theorem H_leftover : ∀ r : PC, ∀ m : Bool,
    common (r, m) (H (r, m)) = 0 ∧ Symmetric.sameNotes (notes (r, m) ++ notes (H (r, m))) (Symmetric.cycleNotes .P .L (r, m)) ∧
      (Op.cycle .P .L (r, m)).contains (H (r, m)) := by
  decide

/-- The face of the notes opposite a face's notes (the face itself if there were none). -/
def oppositeFace (f : Trichord) (t : Triad) : Trichord :=
  ((faces t).find? fun g => Pads.samePCs g.notes (f.notes.map (opposite · t))).getD f

/-- The notes opposite a face's are a face, which shares no note with it: H's chord for a triad, the
    other augmented triad for an augmented one. -/
theorem opposite_faces : ∀ r : PC, ∀ m : Bool, ∀ f ∈ faces (r, m),
    (faces (r, m)).any (fun g => Pads.samePCs g.notes (f.notes.map (opposite · (r, m)))) ∧
      (f.notes.filter (oppositeFace f (r, m)).notes.contains).length = 0 ∧
      oppositeFace (.inl (r, m)) (r, m) = .inl (H (r, m)) ∧ (oppositeFace f (r, m)).isRight = f.isRight := by
  decide +kernel

/-- The cube: two faces are as many half steps apart as the notes they do not share. Faces sharing a
    side (two notes) are one half step apart, the Cube Dance's lines; opposite faces 3. -/
theorem faces_distance : ∀ r : PC, ∀ m : Bool, ∀ f ∈ faces (r, m), ∀ g ∈ faces (r, m),
    halfSteps f g + (f.notes.filter g.notes.contains).length = 3 := by
  decide +kernel

/-- H's chord is the far chord of the P and L cycle, three flips from the triad either way round; the
    other chords of the cycle are 1, 2, 2 and 1 half steps away. -/
theorem H_far_in_cycle : ∀ r : PC, ∀ m : Bool,
    (Op.cycle .P .L (r, m)).getD 3 (r, m) = H (r, m) ∧ (Op.cycle .L .P (r, m)).getD 3 (r, m) = H (r, m) ∧
      (Op.cycle .P .L (r, m)).map (fun u => halfSteps (.inl (r, m)) (.inl u)) = [0, 1, 2, 3, 2, 1] := by
  decide

/-! ## A mirror between two notes -/

/-- The sum `s` with which `f` turns a triad upside down (each note x to s − x, the notes of `f t`):
    the mirror through the point half way round from 0 to s; none if `f` is no such mirror. -/
def mirrorSum (f : Triad → Triad) (t : Triad) : Option PC :=
  allPCs.find? fun s => Pads.samePCs ((notes t).map (Clock.flipThrough s 0)) (notes (f t))

/-- H turns a major triad upside down round the middle of its fifth and the note a half step above (G
    and A♭ for C), a minor triad round the middle of its root and the note a half step below: the half
    step its lone voice takes, the one that goes the other way. -/
theorem H_mirror : ∀ r : PC,
    Pads.samePCs ((notes (r, true)).map (Clock.flipThrough (r + 7) (r + 8))) (notes (H (r, true))) ∧
      Pads.samePCs ((notes (r, false)).map (Clock.flipThrough (r + 11) r)) (notes (H (r, false))) := by
  decide

/-- P, L and H (the three moves of a P and L cycle that change the kind) are mirrors through a point
    between two notes of the clock: their sum is odd. R, S, N and R′ mirror through a note: their sum is
    even. On a clock of 24 notes every distance doubles, so the sum of P, L and H is even there too and
    their point is a note, a quarter tone. -/
theorem mirrors_between_notes : ∀ r : PC, ∀ m : Bool,
    ([P, L, H].all fun f => (mirrorSum f (r, m)).any (·.val % 2 == 1)) ∧
      ([R, S, N, RPrime].all fun f => (mirrorSum f (r, m)).any (·.val % 2 == 0)) := by
  decide

/-! ## On the pads -/

namespace Pads

/-- The pads at offsets `ds` from pad `s`. -/
def movedFrom (s : Step) (ds : List Step) : List Step := ds.map fun d => (s.1 + d.1, s.2 + d.2)

/-- On the Tonnetz layout, for every pad of the unbounded grid, the up triangle on it (a major triad:
    root, third, fifth at offsets (0, 0), (1, 0), (1, −1)): P moves its third two rows straight down, to
    (0, −1); H moves its root and its third two rows straight down, to (−1, −1) and (0, −1), and its
    fifth two rows straight up, to (2, 0). The pad (2, 0) holds the same note as (−1, 0), three major
    thirds to its left, and (−1, 0), (−1, −1), (0, −1) is the down triangle of H's chord. -/
theorem tonnetz_H_major : ∀ a b : Int,
    (tonnetzChord (movedFrom (a, b) [(0, 0), (1, 0), (1, -1)])).map P = tonnetzChord (movedFrom (a, b) [(0, 0), (0, -1), (1, -1)]) ∧
      (tonnetzChord (movedFrom (a, b) [(0, 0), (1, 0), (1, -1)])).map H = tonnetzChord (movedFrom (a, b) [(-1, -1), (0, -1), (2, 0)]) ∧
      (tonnetzChord (movedFrom (a, b) [(0, 0), (1, 0), (1, -1)])).map H = tonnetzChord (movedFrom (a, b) [(-1, 0), (-1, -1), (0, -1)]) ∧
      ((movedFrom (a, b) [(2, 0), (-1, 0)]).map fun p => pcOf (tonnetzPad p.1 p.2)).Pairwise (· = ·) := by
  intro a b
  simp only [movedFrom, tonnetzChord, moved_pcs]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

/-- The down triangle on every pad (a minor triad: root, third, fifth at (0, 0), (0, −1), (1, −1)): H
    moves its root two rows straight down, to (−1, −1), and its third and its fifth two rows straight up,
    to (1, 0) and (2, 0); (−1, −1) holds the same note as (2, −1), and (1, 0), (2, 0), (2, −1) is the
    up triangle of H's chord. -/
theorem tonnetz_H_minor : ∀ a b : Int,
    (tonnetzChord (movedFrom (a, b) [(0, 0), (0, -1), (1, -1)])).map H = tonnetzChord (movedFrom (a, b) [(-1, -1), (1, 0), (2, 0)]) ∧
      (tonnetzChord (movedFrom (a, b) [(0, 0), (0, -1), (1, -1)])).map H = tonnetzChord (movedFrom (a, b) [(1, 0), (2, 0), (2, -1)]) ∧
      ((movedFrom (a, b) [(-1, -1), (2, -1)]).map fun p => pcOf (tonnetzPad p.1 p.2)).Pairwise (· = ·) := by
  intro a b
  simp only [movedFrom, tonnetzChord, moved_pcs]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

end Pads
