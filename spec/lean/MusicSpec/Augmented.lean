import MusicSpec.Pads
import MusicSpec.Clock

/-!
# Three more flips, how far apart two triads are, and the augmented triads between the cycles

The spec of the second half of `hearsight/triads.py` (and of `region_triangles`, `band` and `bands` in
`hearsight/pads.py`). Names and rules from Open Music Theory, "Neo-Riemannian Triadic Progressions",
pp. 512–522, and "Mediants", pp. 1142–1146; every fact below is computed and proved here, not taken
from the book.

- **S, N, H** (slide, Nebenverwandt, hexpole): C to C♯ minor, to F minor, to A♭ minor. Each is a chain
  of three of P, L, R (S = L P R, N = R L P, H = P L P, each also read backwards), and no shorter word
  is; each undoes itself; S and N keep one note, H none (`SNH_chains`, `SNH_only_chains`,
  `SNH_involution`, `SNH_keep`).
- **How far apart** two chords of three notes are (`halfSteps`): the fewest half steps their notes
  move in all, each note paired with one of the other chord and moved the shorter way round, the best
  pairing taken (the book's measure of closeness, "the total number of semitones"). On the 28 chords
  of the Cube Dance it is a distance: symmetric, zero only from a chord to itself, never more than
  through a third chord (`halfSteps_symm`, `halfSteps_eq_zero`, `halfSteps_triangle`). P and L cost 1,
  R, S and N 2, H 3 (`flip_costs`); no two chords are more than 6 apart, and the triads 6 from C are
  D, F♯ and B♭ (`halfSteps_le_six`, `farthest_from_C`).
- **The augmented triads** (`Aug`, `augs`, `augNotes`): three notes a major third apart, 4 of them.
  One half step from each lie six triads, its Weitzmann region (`region`): lowering one of its notes
  gives a major triad, raising one a minor triad (`region_by_one_note`); the four regions hold each
  of the 24 triads once (`regions_split`, `regionOf_mem`).
- R, S and N stay inside a region, one half step into its augmented triad and one out; P, L and H
  leave it (`RSN_through_the_hub`, `PLH_leave`); inside a region every major and minor triad are one
  of R, S, N apart (`region_pairs`).
- **The ring**: a region's major triads are those of one P and L cycle, its minor triads those of
  the next, so the four augmented triads join the four cycles into a ring, C+, E♭+, D+, D♭+ (`ring`,
  `ring_joins`, `ring_order`).
- **The Cube Dance** (the book's name, which it credits to Douthett and Steinbach, 1998; read: their
  "Parsimonious Graphs", pp. 253-254 and Fig. 9, the four P(1,0) HexaCycles of pp. 245-247 joined by
  the augmented triads; the name is Krumhansl's, their note 11, p. 262): the 28 chords
  (`dance`) with a line between two chords one half step apart (`neighbours`): from a triad its P, its
  L and its augmented triad, from an augmented triad its region (`triad_neighbours`,
  `aug_neighbours`, `dance_lines`). A walk along the lines is never shorter than `halfSteps`
  (`walk_at_least`, by induction from the triangle inequality), and `dancePath` is a walk exactly
  that long between any two of the 28 (`dancePath_walks`): so `halfSteps` is the length of the
  shortest way along the Cube Dance.
- **Three flips in turn** (`Op.wordCycle`): any order of P, L, R walks the six triads that hold one
  note, the note the first two flips both keep, and comes back after six (`three_flips_round_a_note`);
  from C, P L R walks C, Cm, A♭, Fm, F, Am (`PLR_from_C`), the book's PLR cycle.
- **Mediants** (`mediantGrade`): two triads with roots a third apart share 2, 1 or 0 notes, grade 1,
  2 or 3; grades 1 and 3 change the mode, grade 2 keeps it, and each triad has 2, 4 and 2 of them
  (`mediant_grades`, `mediants_of_each`); H is a mediant of grade 3 (`H_grade_3`).
- **On the pads** (`Pads.regionTriangles`): on the Tonnetz layout three pads in a row up-right hold
  an augmented triad, the six triangles on the three sides from a pad to the fourth pad along that
  line (C, E, G♯ and C again) are its region, the up ones its major triads, and the next line
  down-right holds the next augmented triad of the ring, for every pad of the unbounded grid
  (`tonnetz_line_is_augmented`, `tonnetz_region`, `tonnetz_next_line`). On the device, the most sides
  in a row with their two triangles on it (`Pads.band`, `Pads.bands`): 5 along a row, 8 along a
  diagonal; the tilted Tonnetz 8 along its major thirds, the same region twice, an octave apart, with
  two sides to spare: one line of pads holds one augmented triad (`device_bands`, `settings_bands`).

What depends on the 12 notes: the root moves in `S`, `N`, `H`, the three augmented triads' major
thirds (4) and their number (12 / 3 = 4), and everything proved by `decide`. Two laws behind them hold
on every clock and are in Clock.lean: three flips one after the other are one flip, so S, N and H undo
themselves (`three_flips_are_a_flip`); three equal steps that make the octave come round, so an
augmented triad is the same chord from each of its notes (`equal_steps_come_round`).

Method: `decide` on the 24 triads and the 28 chords (pairs and triples of them), the pads by the
reduction of `Pads.tonnetz_moved_pc`. Compared with the Python by `scripts/spec_test.py`: `more.tsv`,
`halfsteps.tsv` (with the paths), `regions.tsv`, `ring.tsv`, `dance.tsv`, `walks.tsv`, `mediants.tsv`,
`bands.tsv`.
-/

/-! ## Three more flips: S, N, H -/

/-- Slide: keeps the third, moves root and fifth a half step: C → C♯m, C♯m → C. -/
def S (t : Triad) : Triad := if t.2 then (t.1 + 1, false) else (t.1 + 11, true)
/-- Nebenverwandt: keeps one note, moves the other two a half step: C → Fm, Fm → C. -/
def N (t : Triad) : Triad := if t.2 then (t.1 + 5, false) else (t.1 + 7, true)
/-- Hexpole: moves all three notes a half step: C → A♭m, A♭m → C. -/
def H (t : Triad) : Triad := if t.2 then (t.1 + 8, false) else (t.1 + 4, true)

/-- From C major: C♯ minor, F minor, A♭ minor. -/
theorem SNH_from_C : S (0, true) = (1, false) ∧ N (0, true) = (5, false) ∧ H (0, true) = (8, false) := by
  decide

/-- Each is a chain of three flips, read either way: S = L P R = R P L, N = R L P = P L R,
    H = P L P = L P L. -/
theorem SNH_chains : ∀ r : PC, ∀ m : Bool,
    S (r, m) = run [.L, .P, .R] (r, m) ∧ S (r, m) = run [.R, .P, .L] (r, m) ∧
      N (r, m) = run [.R, .L, .P] (r, m) ∧ N (r, m) = run [.P, .L, .R] (r, m) ∧
      H (r, m) = run [.P, .L, .P] (r, m) ∧ H (r, m) = run [.L, .P, .L] (r, m) := by
  decide

/-- The word `w` is the move `f` on every triad. -/
def isWordFor (f : Triad → Triad) (w : List Op) : Bool := triads.all fun t => run w t == f t

/-- Of the 40 words of at most three letters, exactly those two are S, N or H on every triad: none of
    them is one flip or two. -/
theorem SNH_only_chains :
    (wordsUpTo 3).filter (isWordFor S) = [[.R, .P, .L], [.L, .P, .R]] ∧
      (wordsUpTo 3).filter (isWordFor N) = [[.R, .L, .P], [.P, .L, .R]] ∧
      (wordsUpTo 3).filter (isWordFor H) = [[.P, .L, .P], [.L, .P, .L]] := by
  decide +kernel

/-- Each undoes itself. -/
theorem SNH_involution : ∀ r : PC, ∀ m : Bool,
    S (S (r, m)) = (r, m) ∧ N (N (r, m)) = (r, m) ∧ H (H (r, m)) = (r, m) := by
  decide

/-- S and N keep one note, H none: C → C♯m keeps E, C → Fm keeps C. -/
theorem SNH_keep : ∀ r : PC, ∀ m : Bool,
    common (r, m) (S (r, m)) = 1 ∧ common (r, m) (N (r, m)) = 1 ∧ common (r, m) (H (r, m)) = 0 := by
  decide

/-! ## The augmented triads, and the chords of the Cube Dance -/

/-- On 12 notes: an augmented triad, named by its note that comes first from C (C, D♭, D, E♭): it is
    the same chord from each of its notes, so it is not a `Triad` (the Python's `Augmented`). -/
abbrev Aug := Fin 4

/-- The four (the Python's `AUGMENTED`). -/
def augs : List Aug := [0, 1, 2, 3]

/-- Its notes from its low note up, a major third apart: C+ is C, E, G♯. -/
def augNotes (a : Aug) : List PC := [Fin.ofNat 12 a.val, Fin.ofNat 12 a.val + 4, Fin.ofNat 12 a.val + 8]

/-- The augmented triad that holds a note (the Python's `augmented`). -/
def augOf (x : PC) : Aug := (augs.find? fun a => (augNotes a).contains x).getD 0

/-- A chord of the Cube Dance: a major or minor triad, or an augmented one (the Python's `Trichord`). -/
abbrev Trichord := Triad ⊕ Aug

/-- Its notes (the Python's `chord_of`). -/
def Trichord.notes : Trichord → List PC
  | .inl t => _root_.notes t
  | .inr a => augNotes a

/-- The 28: the 24 triads, then the 4 augmented triads (the Python's `DANCE`). -/
def dance : List Trichord := triads.map .inl ++ augs.map .inr

theorem mem_dance : ∀ c : Trichord, c ∈ dance := by
  intro c
  cases c with
  | inl t => exact List.mem_append_left _ (List.mem_map_of_mem (mem_triads t.1 t.2))
  | inr a => exact List.mem_append_right _ (by revert a; decide)

/-! ## How far apart: the half steps the notes move -/

/-- The six ways to pair three notes with three others, as the orders of the second three. -/
def orders3 : List PC → List (List PC)
  | [a, b, c] => [[a, b, c], [a, c, b], [b, a, c], [b, c, a], [c, a, b], [c, b, a]]
  | xs => [xs]

/-- The half steps notes `xs` move to `ys`, paired in order, each the shorter way round. -/
def movesPaired (xs ys : List PC) : Nat := ((xs.zip ys).map fun (x, y) => shortestDistance x y).sum

/-- How far apart two chords of three notes are: the fewest half steps their notes move in all, the best
    pairing taken (the Python's `half_steps`). -/
def halfSteps (a b : Trichord) : Nat := ((orders3 b.notes).map (movesPaired a.notes)).foldl min 36

/-- Symmetric. -/
theorem halfSteps_symm : ∀ a ∈ dance, ∀ b ∈ dance, halfSteps a b = halfSteps b a := by decide +kernel

/-- Zero only from a chord to itself. -/
theorem halfSteps_eq_zero : ∀ a ∈ dance, ∀ b ∈ dance, (halfSteps a b = 0 ↔ a = b) := by decide +kernel

/-- Never more than through a third chord: the triangle inequality, on every triple of the 28. -/
theorem halfSteps_triangle : ∀ a ∈ dance, ∀ b ∈ dance, ∀ c ∈ dance,
    halfSteps a c ≤ halfSteps a b + halfSteps b c := by
  decide +kernel

/-- What each named flip costs, from every triad: P and L 1, R, S and N 2, H 3. -/
theorem flip_costs : ∀ r : PC, ∀ m : Bool,
    halfSteps (.inl (r, m)) (.inl (P (r, m))) = 1 ∧ halfSteps (.inl (r, m)) (.inl (L (r, m))) = 1 ∧
      halfSteps (.inl (r, m)) (.inl (R (r, m))) = 2 ∧ halfSteps (.inl (r, m)) (.inl (S (r, m))) = 2 ∧
      halfSteps (.inl (r, m)) (.inl (N (r, m))) = 2 ∧ halfSteps (.inl (r, m)) (.inl (H (r, m))) = 3 := by
  decide

/-- No two of the 28 chords are more than 6 half steps apart. -/
theorem halfSteps_le_six : ∀ a ∈ dance, ∀ b ∈ dance, halfSteps a b ≤ 6 := by decide +kernel

/-- The triads 6 half steps from C major: D, F♯ and B♭ major; how far each of the 24 is from C. -/
theorem farthest_from_C :
    triads.filter (fun t => halfSteps (.inl (0, true)) (.inl t) == 6) = [(2, true), (6, true), (10, true)] ∧
      triads.map (fun t => halfSteps (.inl (0, true)) (.inl t)) =
        [0, 1, 3, 2, 6, 5, 3, 4, 2, 1, 3, 2, 6, 5, 3, 4, 2, 3, 3, 2, 6, 5, 3, 4] := by
  decide

/-! ## Weitzmann regions -/

/-- The triads one half step from an augmented triad, in `triads`' order (the Python's `region`):
    C+ gives C, C♯m, E, Fm, A♭, Am. -/
def region (a : Aug) : List Triad := triads.filter fun t => halfSteps (.inl t) (.inr a) == 1

/-- The augmented triad whose region holds a triad (the Python's `region_of`). -/
def regionOf (t : Triad) : Aug := (augs.find? fun a => (region a).contains t).getD 0

/-- The augmented triad's notes with note `i` moved by `d` half steps. -/
def moveOne (a : Aug) (i : Nat) (d : PC) : List PC := (augNotes a).set i ((augNotes a).getD i 0 + d)

/-- Lowering one note of an augmented triad gives a major triad, raising one a minor triad, and these
    six are its region, each once. -/
theorem region_by_one_note : ∀ a : Aug,
    let lowered := [0, 1, 2].map fun i => Pads.triadOf (moveOne a i 11)
    let raised := [0, 1, 2].map fun i => Pads.triadOf (moveOne a i 1)
    lowered.all (fun o => o.any (·.2)) ∧ raised.all (fun o => o.any (!·.2)) ∧
      ((lowered ++ raised).filterMap id).Nodup ∧
      (region a).length = 6 ∧ ((lowered ++ raised).filterMap id).all (region a).contains := by
  decide

/-- C+'s region. -/
theorem region_C : region 0 = [(0, true), (1, false), (4, true), (5, false), (8, true), (9, false)] := by decide

/-- The four regions hold the 24 triads, each once; each has three major and three minor triads. -/
theorem regions_split :
    augs.map (fun a => (region a).length) = [6, 6, 6, 6] ∧ (augs.flatMap region).Nodup ∧
      (augs.flatMap region).length = 24 ∧ augs.all (fun a => ((region a).filter (·.2)).length == 3) := by
  decide

theorem regionOf_mem : ∀ r : PC, ∀ m : Bool, (r, m) ∈ region (regionOf (r, m)) := by decide

/-- R, S and N stay in a region, one half step into its augmented triad and one out of it. -/
theorem RSN_through_the_hub : ∀ r : PC, ∀ m : Bool,
    regionOf (R (r, m)) = regionOf (r, m) ∧ regionOf (S (r, m)) = regionOf (r, m) ∧
      regionOf (N (r, m)) = regionOf (r, m) ∧ halfSteps (.inl (r, m)) (.inr (regionOf (r, m))) = 1 := by
  decide

/-- P, L and H leave it. -/
theorem PLH_leave : ∀ r : PC, ∀ m : Bool,
    regionOf (P (r, m)) ≠ regionOf (r, m) ∧ regionOf (L (r, m)) ≠ regionOf (r, m) ∧
      regionOf (H (r, m)) ≠ regionOf (r, m) := by
  decide

/-- Inside a region every major triad and minor triad are R, S or N apart, and two major triads, or two
    minor ones, 2 half steps apart (through the augmented triad). -/
theorem region_pairs : ∀ a : Aug, ((region a).all fun x => (region a).all fun y =>
    (!x.2 || y.2 || y == R x || y == S x || y == N x) && (x == y || x.2 != y.2 || halfSteps (.inl x) (.inl y) == 2)) = true := by
  decide

/-! ## The ring of the four cycles -/

/-- Each augmented triad with the P and L cycle from the first major triad of its region, then the
    augmented triad of that cycle's first minor triad, `k` times (the Python's `ring`). -/
def ringFrom (a : Aug) : Nat → List (Aug × List Triad)
  | 0 => []
  | k + 1 =>
    let c := Op.cycle .P .L (((region a).find? (·.2)).getD (0, true))
    (a, c) :: ringFrom (regionOf ((c.find? (!·.2)).getD (0, false))) k

/-- The ring from C+. -/
def ring : List (Aug × List Triad) := ringFrom 0 4

/-- Two lists of triads hold the same ones. -/
def sameTriads (xs ys : List Triad) : Bool := xs.all ys.contains && ys.all xs.contains

/-- C+, E♭+, D+, D♭+, and the fifth step is C+ again. -/
theorem ring_order : ring.map (·.1) = [0, 3, 2, 1] ∧ ((ringFrom 0 5).getLast?.map (·.1)) = some 0 := by decide

/-- Each cycle of the ring has its major triads in the region of its augmented triad and its minor
    triads in the region of the next: the four augmented triads join the four cycles. -/
theorem ring_joins : ∀ k : Fin 4,
    sameTriads (((ring.getD k.val (0, [])).2).filter (·.2)) ((region (ring.getD k.val (0, [])).1).filter (·.2)) ∧
      sameTriads (((ring.getD k.val (0, [])).2).filter (!·.2))
        ((region (ring.getD ((k.val + 1) % 4) (0, [])).1).filter (!·.2)) ∧
      ((ring.getD k.val (0, [])).2).length = 6 := by
  decide

/-! ## The Cube Dance -/

/-- One half step apart. -/
def adjacent (a b : Trichord) : Bool := halfSteps a b == 1

/-- The chords one half step from `c`, in `dance`'s order (the Python's `neighbours`). -/
def neighbours (c : Trichord) : List Trichord := dance.filter (adjacent c)

/-- From a triad: its P, its L and its augmented triad. -/
theorem triad_neighbours : ∀ r : PC, ∀ m : Bool,
    (neighbours (.inl (r, m))).length = 3 ∧ (neighbours (.inl (r, m))).contains (.inl (P (r, m))) ∧
      (neighbours (.inl (r, m))).contains (.inl (L (r, m))) ∧
      (neighbours (.inl (r, m))).contains (.inr (regionOf (r, m))) := by
  decide

/-- From an augmented triad: its region. -/
theorem aug_neighbours : ∀ a : Aug, neighbours (.inr a) = (region a).map .inl := by decide

/-- 48 lines: 24 of P and L between triads, 24 from a triad to its augmented triad. -/
theorem dance_lines : (dance.map fun c => (neighbours c).length).sum = 2 * 48 := by decide

/-- Each two in a row one half step apart. -/
def isWalk : List Trichord → Bool
  | a :: b :: rest => adjacent a b && isWalk (b :: rest)
  | _ => true

/-- A walk along the Cube Dance's lines from `a`, ending on the last chord of `w`, has at least
    `halfSteps` steps: each step moves one note a half step. -/
theorem walk_at_least (a : Trichord) (w : List Trichord) (h : isWalk (a :: w) = true) :
    halfSteps a ((a :: w).getLast (List.cons_ne_nil a w)) ≤ w.length := by
  induction w generalizing a with
  | nil =>
    have := (halfSteps_eq_zero a (mem_dance a) a (mem_dance a)).2 rfl
    simp [this]
  | cons b rest ih =>
    simp only [isWalk, Bool.and_eq_true] at h
    have hab : halfSteps a b = 1 := by simpa [adjacent] using h.1
    have hb := ih b h.2
    have hl : (a :: b :: rest).getLast (List.cons_ne_nil a _) = (b :: rest).getLast (List.cons_ne_nil b _) :=
      List.getLast_cons (List.cons_ne_nil b rest)
    rw [hl]
    have tri := halfSteps_triangle a (mem_dance a) b (mem_dance b) ((b :: rest).getLast (List.cons_ne_nil b rest))
      (mem_dance _)
    simp only [List.length_cons]
    omega

/-- The next chord from `c` on a shortest way to `b`: the first neighbour one half step nearer. -/
def danceStep (b c : Trichord) : Trichord :=
  ((neighbours c).find? fun d => halfSteps d b + 1 == halfSteps c b).getD c

/-- A shortest way from `a` to `b`, both ends included (the Python's `path`). -/
def dancePath (a b : Trichord) : List Trichord :=
  (List.range (halfSteps a b + 1)).map fun k => Nat.repeat (danceStep b) k a

/-- Between any two of the 28 chords, `dancePath` starts at the first, ends at the second, and is a
    walk of exactly `halfSteps` steps: with `walk_at_least`, the shortest way along the Cube Dance is
    `halfSteps` long. -/
theorem dancePath_walks : ∀ a ∈ dance, ∀ b ∈ dance,
    (dancePath a b).head? = some a ∧ (dancePath a b).getLast? = some b ∧ isWalk (dancePath a b) = true ∧
      (dancePath a b).length = halfSteps a b + 1 := by
  decide +kernel

/-- From C to D: C, Cm, E♭+, E♭, E♭m, D+, D, through two augmented triads. -/
theorem dancePath_C_D : dancePath (.inl (0, true)) (.inl (2, true)) =
    [.inl (0, true), .inl (0, false), .inr 3, .inl (3, true), .inl (3, false), .inr 2, .inl (2, true)] := by
  decide

/-! ## Three flips in turn -/

/-- The triad `k` flips from `t`, using the flips of `w` in turn. -/
def Op.walkWord (w : List Op) (t : Triad) : Nat → Triad
  | 0 => t
  | k + 1 => (w.getD (k % w.length) .P).apply (Op.walkWord w t k)

/-- After how many flips of `w` in turn `t` comes back (0 if not within 24). -/
def wordCycleLength (w : List Op) (t : Triad) : Nat :=
  ((List.range 24).find? fun k => Op.walkWord w t (k + 1) == t).map (· + 1) |>.getD 0

/-- The triads met using the flips of `w` in turn from `t` until it comes back (the Python's `walk`). -/
def Op.wordCycle (w : List Op) (t : Triad) : List Triad :=
  (List.range (wordCycleLength w t)).map (Op.walkWord w t)

/-- The six orders of P, L, R. -/
def flipOrders : List (List Op) :=
  [[.P, .L, .R], [.P, .R, .L], [.L, .P, .R], [.L, .R, .P], [.R, .P, .L], [.R, .L, .P]]

/-- The triads that hold a note (the Python's `holding`). -/
def holding (x : PC) : List Triad := triads.filter fun t => (notes t).contains x

/-- The note the first two flips of `w` both keep from `t` (the Python's `kept_by`). -/
def keptBy (w : List Op) (t : Triad) : PC :=
  let t₁ := (w.getD 0 .P).apply t
  ((held t t₁).filter (held t₁ ((w.getD 1 .P).apply t₁)).contains).getD 0 0

/-- Any order of the three flips walks the six triads that hold one note, the note its first two flips
    both keep, none twice, and comes back after six: from every triad. -/
theorem three_flips_round_a_note : ∀ w ∈ flipOrders, ∀ r : PC, ∀ m : Bool,
    (Op.wordCycle w (r, m)).length = 6 ∧ (Op.wordCycle w (r, m)).Nodup ∧
      sameTriads (Op.wordCycle w (r, m)) (holding (keptBy w (r, m))) = true := by
  decide +kernel

/-- Each note is in six triads. -/
theorem holding_six : ∀ x : PC, (holding x).length = 6 := by decide

/-- From C, P L R walks C, Cm, A♭, Fm, F, Am, the six that hold C (the PLR cycle). -/
theorem PLR_from_C : Op.wordCycle [.P, .L, .R] (0, true) =
    [(0, true), (0, false), (8, true), (5, false), (5, true), (9, false)] ∧ keptBy [.P, .L, .R] (0, true) = 0 := by
  decide

/-! ## Mediants -/

/-- The grade of two triads whose roots are a third apart: 1, 2 or 3 for two, one or no notes in common;
    none for roots not a third apart (the Python's `mediant_grade`). -/
def mediantGrade (a b : Triad) : Option Nat :=
  if ([3, 4, 8, 9] : List PC).contains (b.1 - a.1) then some (3 - common a b) else none

/-- Grades 1 and 3 change the mode, grade 2 keeps it; there is no other. -/
theorem mediant_grades : ∀ a ∈ triads, ∀ b ∈ triads,
    (mediantGrade a b = some 1 → a.2 ≠ b.2) ∧ (mediantGrade a b = some 2 → a.2 = b.2) ∧
      (mediantGrade a b = some 3 → a.2 ≠ b.2) ∧ (mediantGrade a b).all (fun g => 1 ≤ g && g ≤ 3) := by
  decide +kernel

/-- Each triad has 2 mediants of grade 1, 4 of grade 2 and 2 of grade 3. -/
theorem mediants_of_each : ∀ t ∈ triads,
    [1, 2, 3].map (fun g => (triads.filter fun u => mediantGrade t u == some g).length) = [2, 4, 2] := by
  decide +kernel

/-- H gives a mediant of grade 3. -/
theorem H_grade_3 : ∀ r : PC, ∀ m : Bool, mediantGrade (r, m) (H (r, m)) = some 3 := by decide

/-! ## On the pads -/

namespace Pads

/-- Two lists of notes hold the same ones. -/
def samePCs (xs ys : List PC) : Bool := xs.all ys.contains && ys.all xs.contains

/-- The six triangles on the three sides from the starting pad to the fourth pad up-right along that line, as
    offsets: for each side the up triangle (on its right) then the down one (on its left). -/
def regionOffsets : List (List Step) :=
  [[(0, 0), (1, 0), (1, -1)], [(0, 0), (1, 0), (0, 1)], [(1, 0), (2, 0), (2, -1)], [(1, 0), (2, 0), (1, 1)],
   [(2, 0), (3, 0), (3, -1)], [(2, 0), (3, 0), (2, 1)]]

/-- Those six triangles from pad `s` (the Python's `pads.region_triangles`). -/
def regionTriangles (s : Step) : List (List Step) := regionOffsets.map (·.map fun d => (s.1 + d.1, s.2 + d.2))

/-- The pitch classes of pads moved from (a, b), on the Tonnetz layout: the start's plus each offset's. -/
theorem moved_pcs (a b : Int) (ds : List Step) :
    (ds.map fun d => (a + d.1, b + d.2)).map (fun p => pcOf (tonnetzPad p.1 p.2)) =
      ds.map fun d => pcOf (tonnetzPad a b) + pcOf (tonnetzPad d.1 d.2) := by
  induction ds with
  | nil => rfl
  | cons d ds ih => simp only [List.map_cons, ih, tonnetz_moved_pc]

/-- On the Tonnetz layout three pads in a row up-right hold an augmented triad, for every pad. -/
theorem tonnetz_line_is_augmented : ∀ a b : Int,
    samePCs ((([(0, 0), (1, 0), (2, 0)] : List Step).map fun d => (a + d.1, b + d.2)).map (fun p => pcOf (tonnetzPad p.1 p.2)))
      (augNotes (augOf (pcOf (tonnetzPad a b)))) = true := by
  intro a b
  rw [moved_pcs]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

/-- The chord of a triangle of pads on the Tonnetz layout. -/
def tonnetzChord (ps : List Step) : Option Triad := triadOf (ps.map fun p => pcOf (tonnetzPad p.1 p.2))

/-- The six triangles' chords, from the starting pad's note. -/
theorem regionTriangles_pcs (a b : Int) : (regionTriangles (a, b)).map tonnetzChord =
    regionOffsets.map fun ds => triadOf (ds.map fun d => pcOf (tonnetzPad a b) + pcOf (tonnetzPad d.1 d.2)) := by
  simp only [regionTriangles, List.map_map]
  apply List.map_congr_left
  intro ds _
  simp only [Function.comp_def, tonnetzChord]
  rw [moved_pcs]

/-- On the Tonnetz layout, for every pad of the unbounded grid, the six triangles with a side on the three
    pads up-right of it are six different triads, its augmented triad's region: the up triangles major,
    the down ones minor. -/
theorem tonnetz_region : ∀ a b : Int,
    ((regionTriangles (a, b)).map tonnetzChord).all Option.isSome = true ∧
      (((regionTriangles (a, b)).map tonnetzChord).filterMap id).Nodup ∧
      sameTriads (((regionTriangles (a, b)).map tonnetzChord).filterMap id) (region (augOf (pcOf (tonnetzPad a b)))) = true ∧
      (((regionTriangles (a, b)).map tonnetzChord).filterMap id).map (·.2) = [true, false, true, false, true, false] := by
  intro a b
  rw [regionTriangles_pcs]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

/-- The next line of pads down-right holds the next augmented triad of the ring (C+ then E♭+): crossing
    the lines of major thirds walks the ring, each strip between two lines one of its P and L cycles
    (`tonnetz_row_is_cycle`). -/
theorem tonnetz_next_line : ∀ a b : Int, augOf (pcOf (tonnetzPad a (b - 1))) = augOf (pcOf (tonnetzPad a b)) + 3 := by
  intro a b
  have h : tonnetzPad a (b - 1) = tonnetzPad a b + 3 := by simp only [tonnetzPad, padNote]; omega
  rw [h, pcOf_add]
  generalize pcOf (tonnetzPad a b) = x
  revert x
  decide

/-- From C: the six chords of C+'s region, C, Am, E, C♯m, A♭, Fm. -/
theorem tonnetz_region_from_C : (regionTriangles (0, 0)).map tonnetzChord =
    [(0, true), (9, false), (4, true), (1, false), (8, true), (5, false)].map some := by
  decide

/-- The side of `p` to `p + d` and its two triangles are on the device. -/
def fullSide (d p : Step) : Bool :=
  ([(0, 0), d, turn d, unturn d] : List Step).all fun e => onDevice (p.1 + e.1, p.2 + e.2)

/-- How many sides in a row from `p` along `d` have both triangles on the device, up to 61. -/
def bandFrom (d p : Step) : Nat :=
  ((List.range 61).takeWhile fun (k : Nat) => fullSide d (p.1 + k * d.1, p.2 + k * d.2)).length

/-- A fact of the instrument: the most sides in a row along `d` with their two triangles on the device
    (the Python's `pads.band`). -/
def band (d : Step) : Nat := (window.map (bandFrom d)).foldl max 0

/-- 5 along a row, 8 along each diagonal. -/
theorem device_bands : (band (1, -1), band (1, 0), band (0, 1)) = (5, 8, 8) := by decide +kernel

/-- For the player's right, up-right and up-left (steps `ur`, `ul`, the device held turned `t` times): the
    step and the band (the Python's `pads.bands`). -/
def bands (ur ul t : Int) : List (Int × Nat) :=
  forward.map fun d => let e := held (-t) d; (padNote ur ul e.1 e.2, band e)

/-- The eight settings: the tilted Tonnetz has 8 sides in a row along its major thirds (+4), two whole
    regions of 3; held straight 8 too; counter-tilted 5, one region. -/
theorem settings_bands :
    bands 4 3 0 = [(1, 5), (4, 8), (3, 8)] ∧ bands 7 4 1 = [(7, 8), (4, 8), (-3, 5)] ∧
      bands 4 (-3) 0 = [(7, 5), (4, 8), (-3, 8)] ∧ bands (-3) (-7) (-1) = [(7, 8), (4, 5), (-3, 8)] ∧
      bands 1 4 1 = [(1, 8), (4, 8), (3, 5)] ∧ bands 5 (-4) 1 = [(5, 8), (-4, 8), (-9, 5)] ∧
      bands 6 5 0 = [(1, 5), (6, 8), (5, 8)] ∧ bands 3 (-1) (-1) = [(1, 8), (4, 5), (3, 8)] := by
  decide +kernel

end Pads
