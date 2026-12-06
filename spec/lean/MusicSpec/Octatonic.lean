import MusicSpec.Pole

/-!
# The diminished seventh chords between the P and R cycles: a ring, and the square antiprism

The spec of the last part of `hearsight/triads.py` (`Diminished`, `DIMINISHED`, `OCTA`, `octa_notes`,
`diminished`, `dim_region`, `dim_region_of`, `dim_ring`, `octa_neighbours`, `octa_steps`, `octa_path`,
`octatonic`, `square_faces`, `edge`, `far`). What Augmented.lean and Pole.lean say of the augmented triads,
the P and L cycles and the octahedron, said here of the diminished seventh chords, the P and R cycles and
the square antiprism. The P and R (octatonic) cycle is B. Hughes's (*Open Music Theory*, "Neo-Riemannian
Triadic Progressions", pp. 512–522); the regions, the ring and the antiprism below are not taken from a
source: they are computed and proved here.

- **The diminished seventh chords** (`Dim`, `dims`, `dimNotes`): four notes a minor third apart, 3 of them,
  C°7, C♯°7, D°7. On the Tonnetz layout four pads in a row straight down-right hold one, and the next line
  over (a major third up) holds the next (`Pads.tonnetz_line_is_diminished`, `Pads.tonnetz_next_dim_line`).
- **Regions** (`dimRegion`): the triads that share two notes with a diminished seventh chord, 8 of them;
  every triad is in exactly one, since every triangle of the Tonnetz has exactly one side of a minor third
  (`one_minor_third`, `dim_regions_split`). Its major triads are those whose dominant seventh is one half
  step from it (raise the root: C7 to C♯°7), its minor triads those whose minor sixth chord is (lower the
  fifth: Cm6 to C°7) (`dim_region_by_one_note`). L stays in a region, P and R leave it
  (`L_stays_PR_leave`): L crosses the line of minor thirds.
- **The ring** (`dimRing`): a region's major triads are those of one P and R cycle, its minor triads those
  of the next, so the three diminished seventh chords join the three cycles into a ring, C°7, D°7, C♯°7,
  each a half step under the one before (`dimRing_order`, `dimRing_joins`).
- **The walk** (`octa`, `octaAdjacent`, `octaNeighbours`, `octaSteps`, `octaPath`): the 27 chords with a
  line for P, for R, and from a triad to the diminished seventh chord of its region: 48 lines, each between
  two chords sharing two notes (`octa_triad_neighbours`, `octa_dim_neighbours`, `octa_lines`). `octaSteps`
  counts the fewest lines by layers; a walk along the lines is never shorter (`octa_walk_at_least`, from
  `octaSteps_step`) and `octaPath` is a walk exactly that long (`octaPath_walks`): so it is the length of
  the shortest way. No two chords are more than 4 lines apart (`octaSteps_le_four`).
- **The square antiprism** (`octaFaces`, `edge`): the eight notes of a P and R cycle, two joined when a
  triad of the cycle holds both or they are a minor third apart on one of its two diminished seventh chords.
  Its faces are the cycle's eight triads and those two chords (`octaFaces_ten`); each note has four edges,
  two on its square and two on the other, 16 in all (`antiprism_edges`): 8 − 16 + 10 = 2, a sphere. The
  major triads of the cycle have their minor third on one square, the minor triads on the other
  (`triangles_between_squares`). P crosses an edge of a fifth, R one of a major third, the squares' edges
  are minor thirds (`band_edges`). The same construction on a P and L cycle, with augmented triads as
  triangles, is the octahedron of Pole.lean: an antiprism of triangles.
- **The far chord** (`far`): four flips either way round the cycle, the triad a tritone away; each note goes
  to the one across its own square, the one note of its square it has no edge to (the half turn round the
  line through the squares' middles), 6 half steps in all, the most between two triads
  (`far_in_cycle`, `far_across_squares`). The half steps round the cycle are 0, 1, 3, 4, 6, 5, 3, 2; no
  chord of the cycle has every note a half step away, as H has in a P and L cycle (`no_pole`). A minor
  third up turns the antiprism a quarter turn, two chords along (`quarter_turn`).

What depends on the 12 notes: the minor third (3), the four of them making the octave, the three chords,
the tritone (6), the pads' steps, and everything proved by `decide`. On a clock of 24 notes the minor
third would be 6 quarter tones and four of them would still make the octave, but there would be six such
chords and the triads would be other chords: `equal_steps_come_round` (Clock.lean) is the law that holds
on every clock.

Method: `decide` on the 24 triads and the 27 chords, the pads by the reduction of `Pads.tonnetz_moved_pc`
as in Augmented.lean. Compared with the Python by `scripts/spec_test.py` (`octatonic.tsv`, `octa.tsv`).
-/

/-! ## The diminished seventh chords and their regions -/

/-- On 12 notes: a diminished seventh chord, named by its note that comes first from C (C, C♯, D): it is
    the same chord from each of its notes (the Python's `Diminished`). -/
abbrev Dim := Fin 3

/-- The three (the Python's `DIMINISHED`). -/
def dims : List Dim := [0, 1, 2]

/-- Its notes from its low note up, a minor third apart: C°7 is C, E♭, F♯, A. -/
def dimNotes (d : Dim) : List PC :=
  [Fin.ofNat 12 d.val, Fin.ofNat 12 d.val + 3, Fin.ofNat 12 d.val + 6, Fin.ofNat 12 d.val + 9]

/-- The diminished seventh chord that holds a note (the Python's `diminished`). -/
def dimOf (x : PC) : Dim := (dims.find? fun d => (dimNotes d).contains x).getD 0

/-- Each note is in exactly one. -/
theorem dimOf_mem : ∀ x : PC, (dims.filter fun d => (dimNotes d).contains x) = [dimOf x] := by decide

/-- How many notes a triad shares with a diminished seventh chord. -/
def sharedWith (t : Triad) (d : Dim) : Nat := ((notes t).filter (dimNotes d).contains).length

/-- The triads sharing two notes with `d`, in `triads`' order (the Python's `dim_region`). -/
def dimRegion (d : Dim) : List Triad := triads.filter fun t => sharedWith t d == 2

/-- The diminished seventh chord whose region holds a triad (the Python's `dim_region_of`). -/
def dimRegionOf (t : Triad) : Dim := (dims.find? fun d => (dimRegion d).contains t).getD 0

/-- C°7's region: Cm, D, E♭m, F, F♯m, A♭, Am, B. -/
theorem dimRegion_C : dimRegion 0 =
    [(0, false), (2, true), (3, false), (5, true), (6, false), (8, true), (9, false), (11, true)] := by decide

/-- Every triad has exactly one pair of notes a minor third apart: its triangle on the Tonnetz has one side
    of a minor third. -/
theorem one_minor_third : ∀ r : PC, ∀ m : Bool,
    (([(0, 1), (0, 2), (1, 2)] : List (Nat × Nat)).filter fun (i, j) =>
      shortestDistance ((notes (r, m)).getD i 0) ((notes (r, m)).getD j 0) == 3).length = 1 := by
  decide

/-- The three regions hold the 24 triads, each once; each has four major and four minor triads; no triad
    shares more than two notes with a diminished seventh chord. -/
theorem dim_regions_split :
    dims.map (fun d => (dimRegion d).length) = [8, 8, 8] ∧ (dims.flatMap dimRegion).Nodup ∧
      (dims.flatMap dimRegion).length = 24 ∧ dims.all (fun d => ((dimRegion d).filter (·.2)).length == 4) ∧
      (triads.all fun t => dims.all fun d => sharedWith t d ≤ 2) := by
  decide

theorem dimRegionOf_mem : ∀ r : PC, ∀ m : Bool, (r, m) ∈ dimRegion (dimRegionOf (r, m)) := by decide

/-- A major triad's region is the diminished seventh chord of its dominant seventh with the root raised a
    half step (C7, C E G B♭, to C♯°7); a minor triad's is that of its minor sixth chord with the fifth lowered
    a half step (Cm6, C E♭ G A, to C°7): one note a half step, and the seventh chord's fourth note. -/
theorem dim_region_by_one_note : ∀ r : PC,
    Pads.samePCs [r + 1, r + 4, r + 7, r + 10] (dimNotes (dimRegionOf (r, true))) ∧
      Pads.samePCs [r, r + 3, r + 6, r + 9] (dimNotes (dimRegionOf (r, false))) := by
  decide

/-- L stays in a region (C and Em share E and G, on C♯°7), P and R leave it. -/
theorem L_stays_PR_leave : ∀ r : PC, ∀ m : Bool,
    dimRegionOf (L (r, m)) = dimRegionOf (r, m) ∧ dimRegionOf (P (r, m)) ≠ dimRegionOf (r, m) ∧
      dimRegionOf (R (r, m)) ≠ dimRegionOf (r, m) := by
  decide

/-! ## The ring of the three P and R cycles -/

/-- Each diminished seventh chord with the P and R cycle from the first major triad of its region, then the
    chord of that cycle's first minor triad, `k` times (the Python's `dim_ring`). -/
def dimRingFrom (d : Dim) : Nat → List (Dim × List Triad)
  | 0 => []
  | k + 1 =>
    let c := Op.cycle .P .R (((dimRegion d).find? (·.2)).getD (0, true))
    (d, c) :: dimRingFrom (dimRegionOf ((c.find? (!·.2)).getD (0, false))) k

/-- The ring from C°7. -/
def dimRing : List (Dim × List Triad) := dimRingFrom 0 3

/-- C°7, D°7, C♯°7, and the fourth step is C°7 again. -/
theorem dimRing_order : dimRing.map (·.1) = [0, 2, 1] ∧ ((dimRingFrom 0 4).getLast?.map (·.1)) = some 0 := by
  decide

/-- Each cycle of the ring has its major triads in the region of its diminished seventh chord and its minor
    triads in the region of the next: the three chords join the three cycles. -/
theorem dimRing_joins : ∀ k : Fin 3,
    sameTriads (((dimRing.getD k.val (0, [])).2).filter (·.2)) ((dimRegion (dimRing.getD k.val (0, [])).1).filter (·.2)) ∧
      sameTriads (((dimRing.getD k.val (0, [])).2).filter (!·.2))
        ((dimRegion (dimRing.getD ((k.val + 1) % 3) (0, [])).1).filter (!·.2)) ∧
      ((dimRing.getD k.val (0, [])).2).length = 8 := by
  decide

/-! ## The walk round the ring -/

/-- A chord of the ring: a major or minor triad, or a diminished seventh chord (the Python's `OctaChord`). -/
abbrev OctaChord := Triad ⊕ Dim

/-- Its notes (the Python's `octa_notes`). -/
def OctaChord.notes : OctaChord → List PC
  | .inl t => _root_.notes t
  | .inr d => dimNotes d

/-- The 27: the 24 triads, then the 3 diminished seventh chords (the Python's `OCTA`). -/
def octa : List OctaChord := triads.map .inl ++ dims.map .inr

theorem mem_octa : ∀ c : OctaChord, c ∈ octa := by
  intro c
  cases c with
  | inl t => exact List.mem_append_left _ (List.mem_map_of_mem (mem_triads t.1 t.2))
  | inr d => exact List.mem_append_right _ (by revert d; decide)

/-- A line of the ring: P or R between two triads, or a triad and the diminished seventh chord it shares two
    notes with. -/
def octaAdjacent : OctaChord → OctaChord → Bool
  | .inl t, .inl u => u == P t || u == R t
  | .inl t, .inr d => sharedWith t d == 2
  | .inr d, .inl t => sharedWith t d == 2
  | .inr _, .inr _ => false

/-- The chords joined to `c`, in `octa`'s order (the Python's `octa_neighbours`). -/
def octaNeighbours (c : OctaChord) : List OctaChord := octa.filter (octaAdjacent c)

/-- From a triad: its P, its R and its diminished seventh chord; every line keeps two notes. -/
theorem octa_triad_neighbours : ∀ r : PC, ∀ m : Bool,
    (octaNeighbours (.inl (r, m))).length = 3 ∧ (octaNeighbours (.inl (r, m))).contains (.inl (P (r, m))) ∧
      (octaNeighbours (.inl (r, m))).contains (.inl (R (r, m))) ∧
      (octaNeighbours (.inl (r, m))).contains (.inr (dimRegionOf (r, m))) ∧
      common (r, m) (P (r, m)) = 2 ∧ common (r, m) (R (r, m)) = 2 := by
  decide

/-- From a diminished seventh chord: its region. -/
theorem octa_dim_neighbours : ∀ d : Dim, octaNeighbours (.inr d) = (dimRegion d).map .inl := by decide

/-- 48 lines: 24 of P and R between triads, 24 from a triad to its diminished seventh chord. -/
theorem octa_lines : (octa.map fun c => (octaNeighbours c).length).sum = 2 * 48 := by decide

/-- The chords at most `k` lines from `a` (with repeats). -/
def octaReach (a : OctaChord) : Nat → List OctaChord
  | 0 => [a]
  | k + 1 => let r := octaReach a k; r ++ (r.flatMap octaNeighbours).filter (!r.contains ·)

/-- The fewest lines from `a` to `b`, counted by layers up to 4 (the Python's `octa_steps`). -/
def octaSteps (a b : OctaChord) : Nat := ((List.range 5).find? fun k => (octaReach a k).contains b).getD 5

/-- No two of the 27 are more than 4 lines apart; zero only from a chord to itself. -/
theorem octaSteps_le_four : ∀ a ∈ octa, ∀ b ∈ octa, octaSteps a b ≤ 4 ∧ (octaSteps a b = 0 ↔ a = b) := by
  decide +kernel

/-- One line changes the count by at most one. -/
theorem octaSteps_step : ∀ a ∈ octa, ∀ b ∈ octa, ∀ c ∈ octa,
    octaAdjacent b c = true → octaSteps a c ≤ octaSteps a b + 1 := by
  decide +kernel

/-- Symmetric. -/
theorem octaSteps_symm : ∀ a ∈ octa, ∀ b ∈ octa, octaSteps a b = octaSteps b a := by decide +kernel

/-- Each two in a row joined by a line. -/
def isOctaWalk : List OctaChord → Bool
  | a :: b :: rest => octaAdjacent a b && isOctaWalk (b :: rest)
  | _ => true

/-- The lines go both ways. -/
theorem octaAdjacent_symm : ∀ a ∈ octa, ∀ b ∈ octa, octaAdjacent a b = octaAdjacent b a := by decide

/-- A walk along the lines from `a` has at least `octaSteps` steps from `a` to its last chord. -/
theorem octa_walk_at_least (a : OctaChord) (w : List OctaChord) (h : isOctaWalk (a :: w) = true) :
    octaSteps a ((a :: w).getLast (List.cons_ne_nil a w)) ≤ w.length := by
  induction w generalizing a with
  | nil =>
    have := ((octaSteps_le_four a (mem_octa a) a (mem_octa a)).2).2 rfl
    simp [this]
  | cons b rest ih =>
    simp only [isOctaWalk, Bool.and_eq_true] at h
    have hb := ih b h.2
    have hl : (a :: b :: rest).getLast (List.cons_ne_nil a _) = (b :: rest).getLast (List.cons_ne_nil b _) :=
      List.getLast_cons (List.cons_ne_nil b rest)
    rw [hl]
    generalize (b :: rest).getLast (List.cons_ne_nil b rest) = z at hb ⊢
    have hba : octaAdjacent b a = true := by
      rw [octaAdjacent_symm b (mem_octa b) a (mem_octa a)]; exact h.1
    have st := octaSteps_step z (mem_octa z) b (mem_octa b) a (mem_octa a) hba
    rw [octaSteps_symm a (mem_octa a) z (mem_octa z), octaSteps_symm b (mem_octa b) z (mem_octa z)] at *
    simp only [List.length_cons]
    omega

/-- The next chord from `c` on a shortest way to `b`: the first neighbour one line nearer. -/
def octaStep (b c : OctaChord) : OctaChord :=
  ((octaNeighbours c).find? fun d => octaSteps d b + 1 == octaSteps c b).getD c

/-- A shortest way from `a` to `b`, both ends included (the Python's `octa_path`). -/
def octaPath (a b : OctaChord) : List OctaChord :=
  (List.range (octaSteps a b + 1)).map fun k => Nat.repeat (octaStep b) k a

/-- Between any two of the 27 chords, `octaPath` starts at the first, ends at the second, and is a walk of
    exactly `octaSteps` steps: with `octa_walk_at_least`, the shortest way round the ring. -/
theorem octaPath_walks : ∀ a ∈ octa, ∀ b ∈ octa,
    (octaPath a b).head? = some a ∧ (octaPath a b).getLast? = some b ∧ isOctaWalk (octaPath a b) = true ∧
      (octaPath a b).length = octaSteps a b + 1 := by
  decide +kernel

/-- From C to Em: C, C♯°7, Em, through the line of minor thirds that L crosses. -/
theorem octaPath_C_Em : octaPath (.inl (0, true)) (.inl (4, false)) = [.inl (0, true), .inr 1, .inl (4, false)] := by
  decide

/-! ## The square antiprism of a P and R cycle -/

/-- Its faces: the chords of the ring whose notes all lie in the eight notes of `t`'s P and R cycle, in
    `octa`'s order (the Python's `square_faces`). -/
def octaFaces (t : Triad) : List OctaChord :=
  let eight := Symmetric.cycleNotes .P .R t
  octa.filter fun c => c.notes.all eight.contains

/-- Two notes of `t`'s cycle joined by an edge: both on a triad of the cycle, or a minor third apart on one
    of its diminished seventh chords (the Python's `edge`). -/
def edge (x y : PC) (t : Triad) : Bool :=
  x != y && (((Op.cycle .P .R t).any fun u => (notes u).contains x && (notes u).contains y) ||
    (dimOf x == dimOf y && shortestDistance x y == 3))

/-- From C: the faces C, Cm, E♭, E♭m, F♯, F♯m, A, Am, C°7 and C♯°7. -/
theorem octaFaces_C : octaFaces (0, true) =
    [.inl (0, true), .inl (0, false), .inl (3, true), .inl (3, false), .inl (6, true), .inl (6, false),
     .inl (9, true), .inl (9, false), .inr 0, .inr 1] := by
  decide

/-- Ten faces: the eight triads of the cycle and two diminished seventh chords, which hold its eight notes
    between them, four each. -/
theorem octaFaces_ten : ∀ r : PC, ∀ m : Bool,
    (octaFaces (r, m)).length = 10 ∧ sameTriads ((octaFaces (r, m)).filterMap Sum.getLeft?) (Op.cycle .P .R (r, m)) ∧
      ((octaFaces (r, m)).filter Sum.isRight).length = 2 ∧ (Symmetric.cycleNotes .P .R (r, m)).length = 8 ∧
      Symmetric.sameNotes (((octaFaces (r, m)).filter Sum.isRight).flatMap OctaChord.notes) (Symmetric.cycleNotes .P .R (r, m)) := by
  decide +kernel

/-- Each of the eight notes has four edges: two to its square's notes a minor third away, two to the other
    square; 16 edges in all, so 8 − 16 + 10 = 2. -/
theorem antiprism_edges : ∀ r : PC, ∀ m : Bool,
    (Symmetric.cycleNotes .P .R (r, m)).all (fun x =>
      ((Symmetric.cycleNotes .P .R (r, m)).filter (edge x · (r, m))).length == 4 &&
        ((Symmetric.cycleNotes .P .R (r, m)).filter (fun y => edge x y (r, m) && dimOf y == dimOf x)).length == 2) ∧
      ((Symmetric.cycleNotes .P .R (r, m)).map fun x => ((Symmetric.cycleNotes .P .R (r, m)).filter (edge x · (r, m))).length).sum = 2 * 16 := by
  decide +kernel

/-- The triangles between the squares: every triad of the cycle has two notes, a minor third, on one square
    and its third note on the other; the major triads have their minor third on one square, the minor triads
    on the other. -/
theorem triangles_between_squares : ∀ r : PC, ∀ m : Bool,
    let c := Op.cycle .P .R (r, m)
    (c.all fun u => sharedWith u (dimRegionOf u) == 2 && (octaFaces (r, m)).contains (.inr (dimRegionOf u))) ∧
      ((c.filter (·.2)).map dimRegionOf).all (· == dimRegionOf (r, true)) ∧
      ((c.filter (!·.2)).map dimRegionOf).all (· == dimRegionOf (r, false)) ∧
      dimRegionOf (r, true) ≠ dimRegionOf (r, false) := by
  decide

/-- How far apart the two notes of a pair are, the shorter way round (0 if not a pair). -/
def pairDistance : List PC → Nat
  | [x, y] => shortestDistance x y
  | _ => 0

/-- The edges of the band: P crosses an edge of a fifth (the two notes it keeps, 5 half steps the shorter way),
    R one of a major third (4); the squares' edges are minor thirds (3). -/
theorem band_edges : ∀ r : PC, ∀ m : Bool,
    pairDistance (held (r, m) (P (r, m))) = 5 ∧ pairDistance (held (r, m) (R (r, m))) = 4 := by
  decide

/-- The far chord of the cycle: the same kind a tritone away (the Python's `far`). -/
def far (t : Triad) : Triad := (t.1 + 6, t.2)

/-- Four flips either way round the cycle; 6 half steps, the most between two triads; the half steps from
    the triad round its cycle are 0, 1, 3, 4, 6, 5, 3, 2. -/
theorem far_in_cycle : ∀ r : PC, ∀ m : Bool,
    (Op.cycle .P .R (r, m)).getD 4 (r, m) = far (r, m) ∧ (Op.cycle .R .P (r, m)).getD 4 (r, m) = far (r, m) ∧
      halfSteps (.inl (r, m)) (.inl (far (r, m))) = 6 ∧
      (Op.cycle .P .R (r, m)).map (fun u => halfSteps (.inl (r, m)) (.inl u)) = [0, 1, 3, 4, 6, 5, 3, 2] := by
  decide

/-- Each note goes to the note across its own square, the one note of its square it has no edge to: the far
    chord is the half turn of the antiprism round the line through its squares' middles, which keeps each
    square. -/
theorem far_across_squares : ∀ r : PC, ∀ m : Bool, ∀ x ∈ Symmetric.cycleNotes .P .R (r, m),
    (dimNotes (dimOf x)).filter (fun y => y != x && !edge x y (r, m)) = [x + 6] ∧
      Pads.samePCs ((notes (r, m)).map (· + 6)) (notes (far (r, m))) := by
  decide +kernel

/-- No chord of a P and R cycle has every note a half step from the triad: the three that do (Pole.lean's
    `allHalfSteps`) lie outside it. -/
theorem no_pole : ∀ r : PC, ∀ m : Bool, (allHalfSteps (r, m)).all (fun u => !(Op.cycle .P .R (r, m)).contains u) := by
  decide

/-- A minor third up is a quarter turn: it takes the cycle to itself, two chords along (from a minor triad the
    cycle walks the other way, so two chords along is a minor third down), and each square to itself. -/
theorem quarter_turn : ∀ r : PC, ∀ m : Bool,
    (Op.cycle .P .R (r, m)).getD 2 (r, m) = (if m then r + 3 else r + 9, m) ∧
      (Op.cycle .P .R (r, m)).all (fun u => (Op.cycle .P .R (r, m)).contains (u.1 + 3, u.2)) ∧
      (Symmetric.cycleNotes .P .R (r, m)).all (fun x => dimOf (x + 3) == dimOf x) := by
  decide

/-! ## On the pads -/

namespace Pads

/-- On the Tonnetz layout four pads in a row straight down-right (each a minor third up) hold a diminished
    seventh chord, for every pad. -/
theorem tonnetz_line_is_diminished : ∀ a b : Int,
    samePCs ((([(0, 0), (0, -1), (0, -2), (0, -3)] : List Step).map fun d => (a + d.1, b + d.2)).map
      (fun p => pcOf (tonnetzPad p.1 p.2))) (dimNotes (dimOf (pcOf (tonnetzPad a b)))) = true := by
  intro a b
  rw [moved_pcs]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

/-- The next line of pads up-right (a major third up) holds the next diminished seventh chord: crossing the
    lines of minor thirds walks the three chords, each strip between two lines one of the P and R cycles. -/
theorem tonnetz_next_dim_line : ∀ a b : Int,
    dimOf (pcOf (tonnetzPad (a + 1) b)) = dimOf (pcOf (tonnetzPad a b)) + 1 := by
  intro a b
  have h : tonnetzPad (a + 1) b = tonnetzPad a b + 4 := by simp only [tonnetzPad, padNote]; omega
  rw [h, pcOf_add]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

end Pads
