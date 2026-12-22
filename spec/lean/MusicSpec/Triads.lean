import MusicSpec.Pitch

/-!
# Triads and the neo-Riemannian moves P, L, R

A triad is stored as (root, is major): C major is `(0, true)`, A minor `(9, false)`; there are 24.
P (parallel), L (leading-tone exchange) and R (relative) each keep two notes of a triad and move the
third: from C major, P gives C minor, L gives E minor, R gives A minor. Transposition `T` and
inversion `I` are the other way to move triads around (the T/I group).

Words of moves are read left to right: `LP` is L first, then P (`run [.L, .P]`).

A chord in general is a root and a kind, major, minor or diminished (`Chord`, `ChordKind`, the
Python's `modes.TriadKind`), and its notes are `chordNotes`. A triad is the major or minor chord on its
root (`Triad.toChord`), and its `notes` are that chord's notes: the notes of a chord are defined
once. What depends on the 12 notes: the third and fifth of each kind, in semitones.

The other way round, a chord's kind is read from its notes (`triad`, the Python's `pitch.triad`): from
the thirds and fifths among them, with the augmented triad as a fourth kind (`Kind`). It gives back the
kind of every chord from its notes (`triad_of_chordNotes`) and sees nothing but the thirds and fifths
(`triad_third_and_fifth`); it is compared with the Python on all 4,096 sets of distances
(`triads.tsv`). What depends on the 12 notes there: the distances 3, 4, 6, 7, 8.

Alternating two flips walks a closed path, a cycle (`Op.cycle`, the list; `cycleLength`, its length):
P and L 6 triads, P and R 8, L and R 24, from every triad and none twice, and the 24 triads split into
4, 3 and 1 such cycles (`Op.cycles`). Clock.lean says why: on the notes two flips are a transposition;
on the triads they move a major root up by k and a minor root down by k (`two_flips_transpose`: J. Hook's
schritt, "Uniform Triadic Transformations", JMT 46, 2002, pp. 74 and 120 note 15, and UTT.lean). Symmetric.lean
which notes and chords each cycle holds, Pads.lean that a row of triangles on the Tonnetz layout is one.

Method: every statement is over the 24 triads (times 12 transpositions at most) or over the words
of at most 5 letters, and is proved by `decide`. Limit: these are facts about the definitions below.
`P`, `L`, `R` and `notes` are compared with `hearsight/triads.py` on the 24 triads by
`scripts/spec_test.py` (the table `flips.tsv`); `Op.cycle` from every triad with each of the three pairs
of flips (`cycles.tsv`), `Op.cycles` (`cyclesplit.tsv`), and `held` and `leaving` on every pair of
triads (`kept.tsv`) too. The other definitions (`T`, `I`, `common`, `moves`, `isFlip`, the words) have no
Python copy yet.
-/

/-! ## Chords and their notes -/

/-- A chord's kind: major, minor or diminished (the Python's `modes.TriadKind`; with the augmented
    triad, `Kind` below). -/
inductive ChordKind | maj | min | dim
  deriving DecidableEq, Repr

/-- A chord: its root and its kind. -/
abbrev Chord := PC × ChordKind

/-- On 12 notes: a triad's third and fifth above its root. -/
def ChordKind.third : ChordKind → PC
  | .maj => 4
  | _ => 3
def ChordKind.fifth : ChordKind → PC
  | .dim => 6
  | _ => 7

def ChordKind.name : ChordKind → String
  | .maj => "maj" | .min => "min" | .dim => "dim"

/-- Root, third, fifth: C major is C E G, B diminished is B D F. -/
def chordNotes (c : Chord) : List PC := [c.1, c.1 + c.2.third, c.1 + c.2.fifth]

/-! ## A chord's kind, read from its notes -/

/-- What a chord's third and fifth make (the Python's `pitch.Kind`): the kinds of `ChordKind` and
    the augmented triad, whose fifth is raised (C E G♯). -/
inductive Kind | maj | min | dim | aug
  deriving DecidableEq, Repr

def Kind.name : Kind → String
  | .maj => "maj" | .min => "min" | .dim => "dim" | .aug => "aug"

/-- A chord's kind among the four. -/
def ChordKind.toKind : ChordKind → Kind
  | .maj => .maj | .min => .min | .dim => .dim

/-- On 12 notes: what a chord's third and fifth make, from its notes as distances above the root
    (the Python's `pitch.triad`). Major with a major third (4), augmented if it also has a raised
    fifth (8) and no fifth (7); minor with a minor third (3), diminished if it also has a flat fifth
    (6) and no fifth; none without a third (C sus4 is 0 5 7). Other notes do not count: C maj7♯11
    (0 4 6 7 11) is major, C half-diminished (0 3 6 10) diminished. -/
def triad (tones : List PC) : Option Kind :=
  if tones.contains 4 then some (if tones.contains 8 && !tones.contains 7 then .aug else .maj)
  else if tones.contains 3 then some (if tones.contains 6 && !tones.contains 7 then .dim else .min)
  else none

/-- A chord's notes, read back as distances above its root, give its kind: C E G is major, B D F
    diminished. -/
theorem triad_of_chordNotes (r : PC) (k : ChordKind) :
    triad ((chordNotes (r, k)).map (· - r)) = some k.toKind := by
  cases k <;> revert r <;> decide

/-- `triad` sees a chord only through its thirds (3, 4) and its fifths (6, 7, 8): two sets of notes
    that agree on those have the same kind, whatever else they hold (C, C7 and Cmaj9 are major). -/
theorem triad_third_and_fifth (s t : List PC)
    (h : ∀ x ∈ ([3, 4, 6, 7, 8] : List PC), s.contains x = t.contains x) : triad s = triad t := by
  have h3 := h 3 (by decide)
  have h4 := h 4 (by decide)
  have h6 := h 6 (by decide)
  have h7 := h 7 (by decide)
  have h8 := h 8 (by decide)
  simp only [triad, h3, h4, h6, h7, h8]

/-- Two examples of other notes not counting: C maj7♯11 is major, C sus4 has no kind. -/
theorem triad_examples : triad [0, 4, 6, 7, 11] = some .maj ∧ triad [0, 5, 7] = none ∧
    triad [0, 3, 6, 10] = some .dim ∧ triad [0, 4, 8] = some .aug := by decide

/-! ## Triads -/

abbrev Triad := PC × Bool

/-- A triad as a chord: (root, true) is the major chord on the root, (root, false) the minor one. -/
def Triad.toChord (t : Triad) : Chord := (t.1, if t.2 then .maj else .min)

def P (t : Triad) : Triad := (t.1, !t.2)
def L (t : Triad) : Triad := if t.2 then (t.1 + 4, false) else (t.1 + 8, true)
def R (t : Triad) : Triad := if t.2 then (t.1 + 9, false) else (t.1 + 3, true)

/-- Root, third, fifth: the notes of the triad as a chord. -/
def notes (t : Triad) : List PC := chordNotes (Triad.toChord t)

/-- A triad's notes are root, the major or minor third, and the fifth: the 12-note reading of
    `notes`, as it was first written. -/
theorem notes_eq : ∀ t : Triad, notes t = [t.1, t.1 + (if t.2 then 4 else 3), t.1 + 7] := by
  intro ⟨_, m⟩; cases m <;> rfl

/-- Transposition by `n` semitones (`Clock.shiftRoot`: the root moves, major stays major) and
    inversion (x ↦ −x): the T/I group's generators. -/
def T (n : PC) (t : Triad) : Triad := Clock.shiftRoot n t
def I (t : Triad) : Triad := (0 - t.1 - 7, !t.2)

/-- The notes of `a` that `b` keeps. -/
def held (a b : Triad) : List PC := (notes a).filter (fun x => (notes b).contains x)
/-- The notes of `a` that `b` drops. -/
def leaving (a b : Triad) : List PC := (notes a).filter (fun x => !(notes b).contains x)

/-- How many notes two triads share. -/
def common (a b : Triad) : Nat := (held a b).length

/-- How far each dropped note of `a` is from each new note of `b`, in semitones. -/
def moves (a b : Triad) : List Nat := (leaving a b).flatMap (fun x => (leaving b a).map (shortestDistance x))

/-- The change `a → b` is a flip: two notes stay, and the one that moves goes to its mirror image
    through them (new = held₁ + held₂ − old). -/
def isFlip (a b : Triad) : Bool :=
  match held a b, leaving a b, leaving b a with
  | [h₁, h₂], [x], [y] => y == h₁ + h₂ - x
  | _, _, _ => false

/-! ## Each move undoes itself, keeps two notes, moves one -/

theorem P_involution : ∀ r : PC, ∀ m : Bool, P (P (r, m)) = (r, m) := by decide
theorem L_involution : ∀ r : PC, ∀ m : Bool, L (L (r, m)) = (r, m) := by decide
theorem R_involution : ∀ r : PC, ∀ m : Bool, R (R (r, m)) = (r, m) := by decide

/-- I really is the mirror x ↦ −x on the notes (read downward): C major {C, E, G} becomes F minor. -/
theorem I_mirrors_notes : ∀ r : PC, ∀ m : Bool,
    (notes (r, m)).map (fun x => 0 - x) = (notes (I (r, m))).reverse := by decide

/-- Each of P, L, R keeps two notes: the new triad shares exactly two pitch classes. -/
theorem PLR_keep_two : ∀ r : PC, ∀ m : Bool,
    common (r, m) (P (r, m)) = 2 ∧ common (r, m) (L (r, m)) = 2 ∧ common (r, m) (R (r, m)) = 2 := by
  decide

/-- Each of P, L, R moves exactly one note, P and L by a semitone, R by a whole tone:
    C → Cm moves E to E♭, C → Em moves C to B, C → Am moves G to A. -/
theorem PLR_move_one_note : ∀ r : PC, ∀ m : Bool,
    moves (r, m) (P (r, m)) = [1] ∧ moves (r, m) (L (r, m)) = [1] ∧ moves (r, m) (R (r, m)) = [2] := by
  decide

/-- P, L, R are flips: the note that moves is mirrored through the two that stay. For P the held
    notes are root and fifth, for major and minor triads alike. -/
theorem P_is_flip : ∀ r : PC, ∀ m : Bool,
    (notes (r, m)).map (fun x => (r + (r + 7)) - x) = (notes (P (r, m))).reverse := by decide
/-- R on a major triad holds root and third (C, E): G goes to A. -/
theorem R_is_flip_major : ∀ r : PC,
    (notes (r, true)).map (fun x => (r + (r + 4)) - x) = (notes (R (r, true))).reverse := by decide
/-- L on a major triad holds third and fifth (E, G): C goes to B. -/
theorem L_is_flip_major : ∀ r : PC,
    (notes (r, true)).map (fun x => ((r + 4) + (r + 7)) - x) = (notes (L (r, true))).reverse := by
  decide
/-- R on a minor triad holds third and fifth (E♭, G in Cm): C goes to B♭, giving E♭ major. -/
theorem R_is_flip_minor : ∀ r : PC,
    (notes (r, false)).map (fun x => ((r + 3) + (r + 7)) - x) = (notes (R (r, false))).reverse := by
  decide
/-- L on a minor triad holds root and third (C, E♭ in Cm): G goes to A♭, giving A♭ major. -/
theorem L_is_flip_minor : ∀ r : PC,
    (notes (r, false)).map (fun x => (r + (r + 3)) - x) = (notes (L (r, false))).reverse := by decide
/-- The same in general: for every triad and each of P, L, R, the new note is held₁ + held₂ − old. -/
theorem PLR_are_flips : ∀ r : PC, ∀ m : Bool,
    isFlip (r, m) (P (r, m)) ∧ isFlip (r, m) (L (r, m)) ∧ isFlip (r, m) (R (r, m)) := by decide

/-- P, L, R do not depend on the key: they commute with every transposition and with inversion,
    so "R" is the same change from C major (to Am) as from G major (to Em). -/
theorem PLR_commute_T : ∀ n r : PC, ∀ m : Bool,
    P (T n (r, m)) = T n (P (r, m)) ∧ L (T n (r, m)) = T n (L (r, m)) ∧
      R (T n (r, m)) = T n (R (r, m)) := by
  decide
theorem PLR_commute_I : ∀ r : PC, ∀ m : Bool,
    P (I (r, m)) = I (P (r, m)) ∧ L (I (r, m)) = I (L (r, m)) ∧ R (I (r, m)) = I (R (r, m)) := by
  decide

/-! ## Words of moves -/

inductive Op | P | L | R
  deriving DecidableEq, Repr

def Op.apply (o : Op) (t : Triad) : Triad :=
  match o with
  | .P => _root_.P t
  | .L => _root_.L t
  | .R => _root_.R t

/-- Apply a word of moves, left to right. -/
def run (w : List Op) (t : Triad) : Triad := w.foldl (fun s o => o.apply s) t

/-- A fifth up is L then R; a fifth down is R then L (from a major triad: C → G, C → F). -/
theorem fifth_up_is_LR : ∀ r : PC, R (L (r, true)) = (r + 7, true) := by decide
theorem fifth_down_is_RL : ∀ r : PC, L (R (r, true)) = (r + 5, true) := by decide

/-- The chromatic mediants, major to major: LP is a major third up (C → E). -/
theorem LP_major_third_up : ∀ r : PC, run [.L, .P] (r, true) = (r + 4, true) := by decide
/-- PL is a major third down (C → A♭). -/
theorem PL_major_third_down : ∀ r : PC, run [.P, .L] (r, true) = (r + 8, true) := by decide
/-- RP is a minor third down (C → A). -/
theorem RP_minor_third_down : ∀ r : PC, run [.R, .P] (r, true) = (r + 9, true) := by decide
/-- PR is a minor third up (C → E♭). -/
theorem PR_minor_third_up : ∀ r : PC, run [.P, .R] (r, true) = (r + 3, true) := by decide

/-! ## Cycles and distances -/

/-- Alternate `x` and `y` from `t`, `x` first, and count the triads visited until `t` comes back
    (0 if it has not come back within 24 steps). -/
def cycleLength (x y : Op) (t : Triad) : Nat := go t 0 24
where
  go (s : Triad) (n : Nat) : Nat → Nat
    | 0 => 0
    | fuel + 1 =>
      let s' := (if n % 2 = 0 then x else y).apply s
      if s' = t then n + 1 else go s' (n + 1) fuel

/-- Alternating P and L returns after 6 triads, and not before: C, Cm, A♭, A♭m, E, Em
    (the hexatonic cycle). -/
theorem PL_cycle : ∀ r : PC, ∀ m : Bool, cycleLength .P .L (r, m) = 6 := by decide +kernel
/-- Alternating P and R returns after 8 triads: C, Cm, E♭, E♭m, F♯, F♯m, A, Am (the octatonic cycle). -/
theorem PR_cycle : ∀ r : PC, ∀ m : Bool, cycleLength .P .R (r, m) = 8 := by decide +kernel
/-- Alternating L and R returns after 24 triads: C, Em, G, Bm, D, … every triad once. -/
theorem LR_cycle : ∀ r : PC, ∀ m : Bool, cycleLength .L .R (r, m) = 24 := by decide +kernel

/-! ## The cycles as lists

    The triads a cycle visits, in order (the Python's `triads.cycle` and `cycles`); the notes two
    neighbours keep and the note that goes are `held` and `leaving` above. Why the lengths are 6, 8
    and 24 (two flips move a triad by a third or a fifth, `comesBack`) is in Clock.lean; the cycles'
    notes and chords, and the keys in the L and R cycle, in Symmetric.lean; the rows of triangles
    on the pads that are cycles, in Pads.lean. -/

/-- The 24 triads, by root from C, the major one first (the Python's `TRIADS`). -/
def triads : List Triad := allPCs.flatMap fun r => [(r, true), (r, false)]

/-- The triad `k` flips from `t`, alternating `x` and `y`, `x` first. -/
def Op.walk (x y : Op) (t : Triad) : Nat → Triad
  | 0 => t
  | k + 1 => (if k % 2 = 0 then x else y).apply (Op.walk x y t k)

/-- The triads met alternating `x` and `y` from `t`, `x` first, until `t` comes back, `t` not listed
    again (the Python's `triads.cycle`). -/
def Op.cycle (x y : Op) (t : Triad) : List Triad := (List.range (cycleLength x y t)).map (Op.walk x y t)

/-- The 24 triads split into the cycles of `x` and `y`: each cycle from the first triad of `triads` not
    met yet (the Python's `triads.cycles`). -/
def Op.cycles (x y : Op) : List (List Triad) :=
  triads.foldl (fun split t => if split.any (·.contains t) then split else split ++ [Op.cycle x y t]) []

/-- Every triad is in the list. -/
theorem mem_triads : ∀ r : PC, ∀ m : Bool, (r, m) ∈ triads := by decide

/-- A cycle as a list has `cycleLength` triads. -/
theorem cycle_length (x y : Op) (t : Triad) : (Op.cycle x y t).length = cycleLength x y t := by
  simp only [Op.cycle, List.length_map, List.length_range]

/-- From every triad, the three cycles have 6, 8 and 24 triads, none twice, and the next flip after
    the last brings back the first. -/
theorem cycles_from_every_triad : ∀ r : PC, ∀ m : Bool,
    (Op.cycle .P .L (r, m)).length = 6 ∧ (Op.cycle .P .L (r, m)).Nodup ∧ Op.walk .P .L (r, m) 6 = (r, m) ∧
      (Op.cycle .P .R (r, m)).length = 8 ∧ (Op.cycle .P .R (r, m)).Nodup ∧ Op.walk .P .R (r, m) 8 = (r, m) ∧
      (Op.cycle .L .R (r, m)).length = 24 ∧ (Op.cycle .L .R (r, m)).Nodup ∧ Op.walk .L .R (r, m) 24 = (r, m) := by
  decide +kernel

/-- From C major: P and L give C, Cm, A♭, A♭m, E, Em; P and R C, Cm, E♭, E♭m, F♯, F♯m, A, Am; L and R
    start C, Em, G, Bm, D, F♯m, up the circle of fifths. -/
theorem cycles_from_C :
    Op.cycle .P .L (0, true) = [(0, true), (0, false), (8, true), (8, false), (4, true), (4, false)] ∧
      Op.cycle .P .R (0, true) = [(0, true), (0, false), (3, true), (3, false), (6, true), (6, false), (9, true), (9, false)] ∧
      (Op.cycle .L .R (0, true)).take 6 = [(0, true), (4, false), (7, true), (11, false), (2, true), (6, false)] := by
  decide

/-- The 24 triads split into 4 cycles of P and L, 3 of P and R, 1 of L and R: each triad in exactly one. -/
theorem cycles_split :
    (Op.cycles .P .L).map List.length = [6, 6, 6, 6] ∧ (Op.cycles .P .L).flatten.Nodup ∧
      (Op.cycles .P .R).map List.length = [8, 8, 8] ∧ (Op.cycles .P .R).flatten.Nodup ∧
      (Op.cycles .L .R).map List.length = [24] ∧ (Op.cycles .L .R).flatten.Nodup ∧
      triads.length = 24 ∧ triads.Nodup := by
  decide +kernel

/-- Every word of exactly `n` letters in P, L, R. -/
def words : Nat → List (List Op)
  | 0 => [[]]
  | n + 1 => (words n).flatMap (fun w => [Op.P :: w, Op.L :: w, Op.R :: w])

/-- Every word of at most `n` letters (364 for `n = 5`). -/
def wordsUpTo (n : Nat) : List (List Op) := (List.range (n + 1)).flatMap words

/-- Every triad is reached from C major by a word of at most 5 letters (`spec/bridge/Bridge/Flips.lean` derives it,
    from every triad, from music-conjectures' `flipDist_le_five`: `every_triad_within_5_of_dist`). -/
theorem every_triad_within_5 : ∀ r : PC, ∀ m : Bool,
    (wordsUpTo 5).any (fun w => run w (0, true) == (r, m)) := by decide +kernel

/-- B♭ minor needs all 5: PLRLR reaches it (C → Cm → A♭ → Fm → D♭ → B♭m), no shorter word does. -/
theorem Bbm_needs_5 : run [.P, .L, .R, .L, .R] (0, true) = (10, false) ∧
    (wordsUpTo 4).all (fun w => run w (0, true) != (10, false)) := by decide +kernel
