import MusicSpec.Pads
import MusicSpec.Clock
import MusicSpec.Keys

/-!
# Symmetric scales: copies of a chord that divides the octave, and their strips of pads

The spec of `SYMMETRIC`, `stacked` and `symmetric` in `hearsight/scales.py`: the scales of the Exquis
app's files in `exquis/scales`. Each is a chord that divides the octave evenly, with copies of it
moved up or down (`stacked`). On 12 notes the augmented triad is three major thirds and the
diminished seventh four minor thirds:

  augmented              the augmented triad and its copy a half step down   C E♭ E G A♭ B
  augmented inverse      the augmented triad and its copy a half step up     C D♭ E F A♭ A
  diminished half-whole  the diminished seventh and its copy a half step up  C D♭ E♭ E G♭ G A B♭
  diminished whole-half  the diminished seventh and its copy a whole step up C D E♭ F G♭ A♭ A B
  Messiaen mode 3        the augmented triad and its copies a half step and a whole step down
                                                                             C D E♭ E G♭ G A♭ B♭ B

What is proved:
- on every clock: a stack of copies of a chord that gives back its own notes when moved up by `t`
  does too (`stacked_shift_mem`): these are Messiaen's modes of limited transposition;
- on 12 notes: the five scales on C (`symmetric_on_C`, the README's "Notes on C"); the copies of the
  chord each holds, and no others: two augmented triads a half step apart (the home note's and the
  one below it, or above it for the inverse), two diminished sevenths a half step or a whole step
  apart, and three of the four augmented triads for mode 3, each a half step from the next, the one
  on the half step above the home note left out (`chords_held`); each scale is itself again moved
  up by its chord's third, once or several times, and by nothing else (`limited_transposition`); the inverse
  forms are the mirror images, and the other forms moved up a half step and a whole step
  (`inverse_forms`);
- on the Tonnetz layout (`Pads.tonnetzPad`), over the whole unbounded grid of pads: the pads that
  hold a note of a scale on the starting pad's note are lines along one of the two third axes, which
  hold one copy of the chord each: the augmented scales lines running up-right (the major-third
  axis), the diminished ones lines running down-right (the minor-third axis). The augmented scale
  is on the lines b ≡ 0 and −1 (mod 4): strips two lines wide with two lines between them, the
  starting pad on its strip's up-left line; the inverse on b ≡ 0 and 1, the starting pad on the
  down-right line. The half-whole diminished on a ≡ 0 and 1 (mod 3): strips two lines wide with one
  line between, the starting pad on the down-left line; the whole-half on a ≡ 0 and −1, the
  starting pad on the up-right line. Mode 3 on b ≡ 0, −1 and −2 (mod 4): strips three lines wide with
  one line between, the starting pad on the up-left edge line (`augmented_strips` and the four
  after it). On the device set to the tilted Tonnetz and held straight, the augmented scale's lines
  are the device's up-left lines with a ≡ 0 and 1 (mod 4) (`augmented_on_device`), which run
  up-right once the device is turned.

**The chords a scale lists** (`scaleTriads`, the Python's `theory.scale_triads` and the live page's
`keyTriads`). A triad is listed when the scale holds its three notes and its third and fifth are two
and four degrees up from its root, by the names of `degreeIn` (`onThirds`), or when it is such a
triad moved by a distance that moves the scale onto itself (`scaleMoves`, by `keptBy`). With six or
eight notes on seven degree numbers, the degrees alone catch only some copies of a symmetric scale's
chords: two of the whole-tone scale's six augmented triads. What is proved: the list is closed under
the scale's moves (`scaleTriads_closed`) and holds only chords of the scale (`scaleTriads_held`), on
any scale; a scale of seven notes has no move but the octave, so nothing is added to its list
(`seven_note_scales_only_octave`, `octave_only_lists_base`); of the program's scales only the whole-tone
and the two diminished ones have another (`program_scales_moves`), and they list every triad they hold:
6, 16 and 16 (`symmetric_scales_list_every_triad`); C blues lists Cm, C°, E♭ and E♭m (`blues_triads`).
Compared with the Python on every set of notes that holds its tonic (`scaletriads.tsv`, 2,048 rows).

Method: `decide` on the 12 notes, and for the pads a reduction: the pitch class of a pad's note in the
Tonnetz layout depends only on a mod 3 and b mod 4 (`tonnetz_pc_mod`, by `omega`), so each strip
statement is 12 cases (`up_right_lines`, `down_right_lines`).

What depends on the 12: everything but `stacked` and `stacked_shift_mem`; for the chords a scale
lists, the kinds' thirds and fifths (`Kind.third`, `Kind.fifth`) and the names of `degreeIn`. The chords are a fact of
the 12-note octave (12 = 3 major thirds = 4 minor thirds), and so is the reduction behind the strips
(12 = 3 × 4: a line along the major-third axis repeats every 3 pads, the pattern of lines every 4).
On 24 notes (quarter tones) the same recipe with every distance doubled gives the same scales on the
even steps (`augmented_in_24`). In Mathlib's words a stack is the pointwise sum `chord + moves` of two
`Finset`s of `ZMod n`, and a symmetric scale is a set fixed by the subgroup its chord generates. The bridge with
Mathlib (`spec/bridge/Bridge/Symmetric.lean`) proves `keptBy` is membership in that stabiliser and derives
`limited_transposition`, `keptBy_add`, `stacked_shift_mem` and `seven_note_scales_only_octave` (on every clock: a size
that shares no factor with it) from music-conjectures' modes of limited transposition (`LimitedTransposition.lean`).
-/

namespace Symmetric

open Pads

/-- A chord and its copies moved up by each of `moves`, one after another, on a clock of `n` notes
    (a note may come twice; Mathlib: the pointwise sum `chord + moves`). -/
def stacked {n : Nat} (chord moves : List (Fin n)) : List (Fin n) :=
  moves.flatMap fun m => chord.map (Clock.shift m)

/-- On every clock: if moving a chord up by `t` gives back its notes, moving a stack of its copies up
    by `t` gives back the stack's notes. -/
theorem stacked_shift_mem {n : Nat} (chord moves : List (Fin n)) (t : Fin n)
    (h : ∀ x ∈ chord, x + t ∈ chord) : ∀ x ∈ stacked chord moves, x + t ∈ stacked chord moves := by
  intro x hx
  simp only [stacked, List.mem_flatMap, List.mem_map, Clock.shift] at hx ⊢
  obtain ⟨m, hm, y, hy, rfl⟩ := hx
  exact ⟨m, hm, y + t, h y hy, Clock.add_right_comm y t m⟩

/-- The notes of a list on a clock of `n` notes, each once, rising. -/
def notesOf {n : Nat} [NeZero n] (xs : List (Fin n)) : List (Fin n) :=
  ((List.range n).map (Fin.ofNat n)).filter xs.contains

/-- A symmetric scale: a chord and the moves of its copies, the chord itself first (a move of 0). -/
structure SymmetricScale where
  chord : List PC
  moves : List PC

/-- The scale's notes above its home note, rising. -/
def SymmetricScale.notes (s : SymmetricScale) : List PC := notesOf (stacked s.chord s.moves)

/-- On 12 notes: the augmented triad, three major thirds (C E G♯). -/
def augmentedTriad : List PC := [0, 4, 8]
/-- On 12 notes: the diminished seventh, four minor thirds (C E♭ G♭ A). -/
def diminishedSeventh : List PC := [0, 3, 6, 9]

/-- Two augmented triads a half step apart, the second below (11 is a half step down). -/
def augmented : SymmetricScale := ⟨augmentedTriad, [0, 11]⟩
/-- Two augmented triads a half step apart, the second above. -/
def augmentedInverse : SymmetricScale := ⟨augmentedTriad, [0, 1]⟩
/-- Two diminished sevenths a half step apart. -/
def diminishedHalfWhole : SymmetricScale := ⟨diminishedSeventh, [0, 1]⟩
/-- Two diminished sevenths a whole step apart. -/
def diminishedWholeHalf : SymmetricScale := ⟨diminishedSeventh, [0, 2]⟩
/-- Three augmented triads, each a half step below the one before. -/
def messiaenThree : SymmetricScale := ⟨augmentedTriad, [0, 11, 10]⟩

/-- The five by the names of `hearsight/scales.py` (`SYMMETRIC`), in its order. -/
def named : List (String × SymmetricScale) :=
  [("augmented", augmented), ("augmented inverse", augmentedInverse),
   ("diminished (half-whole)", diminishedHalfWhole), ("diminished (whole-half)", diminishedWholeHalf),
   ("Messiaen mode 3", messiaenThree)]

/-! ## On 12 notes -/

/-- The five scales on C, as the README of `exquis/` writes them. -/
theorem symmetric_on_C :
    augmented.notes = [0, 3, 4, 7, 8, 11] ∧ augmentedInverse.notes = [0, 1, 4, 5, 8, 9] ∧
      diminishedHalfWhole.notes = [0, 1, 3, 4, 6, 7, 9, 10] ∧
      diminishedWholeHalf.notes = [0, 2, 3, 5, 6, 8, 9, 11] ∧
      messiaenThree.notes = [0, 2, 3, 4, 6, 7, 8, 10, 11] := by decide

/-- Whether every note of `chord` moved up to `r` is in `scale`. -/
def holdsCopy (scale chord : List PC) (r : PC) : Bool := chord.all fun x => scale.contains (x + r)

/-- The copies of its chord each scale holds, by the note they are moved to (the augmented triad on C
    is the one on E and on G♯, so a copy is known by its note mod 4; a diminished seventh by its note
    mod 3): the augmented scale the triads on C and on B, a half step below; the inverse those on C
    and C♯; the half-whole diminished the sevenths on C and C♯; the whole-half those on C and D;
    mode 3 the triads on C, B and B♭, and not the one on C♯. No scale holds another copy. -/
theorem chords_held : ∀ r : PC,
    (holdsCopy augmented.notes augmentedTriad r ↔ r.val % 4 = 0 ∨ r.val % 4 = 3) ∧
      (holdsCopy augmentedInverse.notes augmentedTriad r ↔ r.val % 4 = 0 ∨ r.val % 4 = 1) ∧
      (holdsCopy diminishedHalfWhole.notes diminishedSeventh r ↔ r.val % 3 = 0 ∨ r.val % 3 = 1) ∧
      (holdsCopy diminishedWholeHalf.notes diminishedSeventh r ↔ r.val % 3 = 0 ∨ r.val % 3 = 2) ∧
      (holdsCopy messiaenThree.notes augmentedTriad r ↔ r.val % 4 ≠ 1) := by decide

/-- Whether moving `scale` up by `t` gives back its own notes. -/
def keptBy (scale : List PC) (t : PC) : Bool := scale.all fun x => scale.contains (x + t)

/-- Each scale is itself again moved up by its chord's third (a major third for the augmented scales
    and mode 3, a minor third for the diminished ones), once or several times, and by no other distance. -/
theorem limited_transposition : ∀ t : PC,
    (keptBy augmented.notes t ↔ t.val % 4 = 0) ∧ (keptBy augmentedInverse.notes t ↔ t.val % 4 = 0) ∧
      (keptBy diminishedHalfWhole.notes t ↔ t.val % 3 = 0) ∧
      (keptBy diminishedWholeHalf.notes t ↔ t.val % 3 = 0) ∧
      (keptBy messiaenThree.notes t ↔ t.val % 4 = 0) := by decide

/-- Whether two lists hold the same notes. -/
def sameNotes (xs ys : List PC) : Bool := xs.all ys.contains && ys.all xs.contains

/-- The inverse forms are the mirror images of the others (C E♭ E G A♭ B turned upside down is
    C D♭ E F A♭ A), and also the others moved up: the augmented scale by a half step, the half-whole
    diminished by a whole step. -/
theorem inverse_forms :
    sameNotes augmentedInverse.notes (augmented.notes.map Clock.mirror) = true ∧
      sameNotes augmentedInverse.notes (augmented.notes.map (Clock.shift 1)) = true ∧
      sameNotes diminishedWholeHalf.notes (diminishedHalfWhole.notes.map Clock.mirror) = true ∧
      sameNotes diminishedWholeHalf.notes (diminishedHalfWhole.notes.map (Clock.shift 2)) = true := by
  decide

/-! ## Strips of pads on the Tonnetz layout -/

/-- The pitch class of a pad's note in the Tonnetz layout depends only on a mod 3 and b mod 4: three
    major thirds up-right, or four minor thirds up-left, are an octave (on 12 notes). -/
theorem tonnetz_pc_mod (a b : Int) : pcOf (tonnetzPad a b) = pcOf (tonnetzPad (a % 3) (b % 4)) := by
  apply Fin.ext; simp only [pcOf, tonnetzPad, padNote]; omega

/-- A set of notes whose pads, on the 12 pads with a from 0 to 2 and b from 0 to 3, are the lines
    running up-right (b fixed) with b in `lines`, is on those lines over the whole grid. -/
theorem up_right_lines (S : List PC) (lines : List Int)
    (h : ∀ i : Fin 3, ∀ j : Fin 4, pcOf (tonnetzPad i.val j.val) ∈ S ↔ (j.val : Int) ∈ lines) :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ S ↔ b % 4 ∈ lines := by
  intro a b
  have hi : ((a % 3).toNat : Int) = a % 3 := Int.toNat_of_nonneg (by omega)
  have hj : ((b % 4).toNat : Int) = b % 4 := Int.toNat_of_nonneg (by omega)
  have := h ⟨(a % 3).toNat, by omega⟩ ⟨(b % 4).toNat, by omega⟩
  simp only [hi, hj] at this
  rw [tonnetz_pc_mod]; exact this

/-- The same for the lines running down-right (a fixed) with a in `lines`. -/
theorem down_right_lines (S : List PC) (lines : List Int)
    (h : ∀ i : Fin 3, ∀ j : Fin 4, pcOf (tonnetzPad i.val j.val) ∈ S ↔ (i.val : Int) ∈ lines) :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ S ↔ a % 3 ∈ lines := by
  intro a b
  have hi : ((a % 3).toNat : Int) = a % 3 := Int.toNat_of_nonneg (by omega)
  have hj : ((b % 4).toNat : Int) = b % 4 := Int.toNat_of_nonneg (by omega)
  have := h ⟨(a % 3).toNat, by omega⟩ ⟨(b % 4).toNat, by omega⟩
  simp only [hi, hj] at this
  rw [tonnetz_pc_mod]; exact this

/-- The augmented scale on the starting pad's note is on the lines running up-right with b ≡ 0 or 3
    (mod 4): strips two lines wide (b = −1 and 0, then 3 and 4, …) with two lines between them, the
    starting pad on its strip's up-left line. Each line holds one augmented triad. -/
theorem augmented_strips : ∀ a b : Int, pcOf (tonnetzPad a b) ∈ augmented.notes ↔ b % 4 ∈ [0, 3] :=
  up_right_lines _ _ (by decide)

/-- The augmented inverse: b ≡ 0 or 1 (mod 4), the same strips with the starting pad on the
    down-right line (b = 0 and 1). -/
theorem augmented_inverse_strips :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ augmentedInverse.notes ↔ b % 4 ∈ [0, 1] :=
  up_right_lines _ _ (by decide)

/-- The half-whole diminished scale is on the lines running down-right with a ≡ 0 or 1 (mod 3): strips
    two lines wide (a = 0 and 1) with one line between them, the starting pad on the down-left line.
    Each line holds one diminished seventh. -/
theorem diminished_half_whole_strips :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ diminishedHalfWhole.notes ↔ a % 3 ∈ [0, 1] :=
  down_right_lines _ _ (by decide)

/-- The whole-half diminished: a ≡ 0 or 2 (mod 3), the strips a = −1 and 0, the starting pad on the
    up-right line. -/
theorem diminished_whole_half_strips :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ diminishedWholeHalf.notes ↔ a % 3 ∈ [0, 2] :=
  down_right_lines _ _ (by decide)

/-- Messiaen's mode 3 is on the lines running up-right with b ≡ 0, 2 or 3 (mod 4): strips three lines
    wide (b = −2, −1 and 0) with one line between them, the starting pad on the up-left edge line. -/
theorem messiaen_three_strips :
    ∀ a b : Int, pcOf (tonnetzPad a b) ∈ messiaenThree.notes ↔ b % 4 ∈ [0, 2, 3] :=
  up_right_lines _ _ (by decide)

/-- On the device set to the tilted Tonnetz and held straight, the augmented scale is on the lines the
    device runs up-left (a fixed) with a ≡ 0 or 1 (mod 4); held turned, those run up-right. -/
theorem augmented_on_device : ∀ a b : Int, pcOf (tiltedTonnetzPad a b) ∈ augmented.notes ↔ a % 4 ∈ [0, 1] := by
  intro a b
  rw [tilted_tonnetz_is_tonnetz (a, b), augmented_strips]
  simp only [turn, List.mem_cons, List.mem_nil_iff, or_false]
  omega

/-! ## The chords a scale lists -/

/-- On 12 notes: the third and the fifth of each kind of triad above its root (C E G, C E♭ G,
    C E♭ G♭, C E G♯). -/
def _root_.Kind.third : Kind → PC
  | .maj => 4 | .min => 3 | .dim => 3 | .aug => 4
def _root_.Kind.fifth : Kind → PC
  | .maj => 7 | .min => 7 | .dim => 6 | .aug => 8

/-- The four kinds, in the order the Python lists them (`theory.TRIAD_KINDS`). -/
def kinds : List Kind := [.maj, .min, .dim, .aug]

/-- Every triad: each root (as a distance above the tonic), then each kind. -/
def allTriads : List (PC × Kind) := allPCs.flatMap fun r => kinds.map (r, ·)

/-- Whether the scale holds the triad's three notes. -/
def holds (scale : List PC) (c : PC × Kind) : Bool :=
  scale.contains c.1 && scale.contains (c.1 + c.2.third) && scale.contains (c.1 + c.2.fifth)

/-- How many degrees `b` is above `a` in the scale (by `degreeIn`), counted round the seven numbers. -/
def degreesUp (scale : List PC) (a b : PC) : Nat := ((degreeIn scale b).2 + 7 - (degreeIn scale a).2) % 7

/-- Whether the scale holds the triad with its third and fifth two and four degrees up from its root:
    the base of the list. -/
def onThirds (scale : List PC) (c : PC × Kind) : Bool :=
  holds scale c && degreesUp scale c.1 (c.1 + c.2.third) == 2 && degreesUp scale c.1 (c.1 + c.2.fifth) == 4

/-- The distances that move the scale onto itself (`keptBy`), 0 first. -/
def scaleMoves (scale : List PC) : List PC := allPCs.filter (keptBy scale)

/-- Whether the scale lists the triad: it is a triad of `onThirds` moved by one of the scale's moves
    (0 among them). -/
def listed (scale : List PC) (c : PC × Kind) : Bool := (scaleMoves scale).any fun t => onThirds scale (c.1 - t, c.2)

/-- The triads a scale lists as its chords (the Python's `theory.scale_triads`, the live page's
    `keyTriads`), by root rising from the tonic, then by kind. -/
def scaleTriads (scale : List PC) : List (PC × Kind) := allTriads.filter (listed scale)

theorem mem_allPCs : ∀ x : PC, x ∈ allPCs := by decide

theorem mem_allTriads (c : PC × Kind) : c ∈ allTriads := by
  obtain ⟨r, k⟩ := c
  cases k <;> revert r <;> decide

/-- Two moves that keep a scale make a third: one after the other. -/
theorem keptBy_add (scale : List PC) (u t : PC) (hu : keptBy scale u = true) (ht : keptBy scale t = true) :
    keptBy scale (u + t) = true := by
  simp only [keptBy, List.all_eq_true, List.contains_iff_mem] at hu ht ⊢
  intro x hx
  rw [add_assoc12]
  exact ht _ (hu x hx)

/-- The list is closed under the scale's own moves: a chord listed, moved by a distance that moves
    the scale onto itself, is listed too. -/
theorem scaleTriads_closed (scale : List PC) (c : PC × Kind) (t : PC) (hc : c ∈ scaleTriads scale)
    (ht : keptBy scale t = true) : (c.1 + t, c.2) ∈ scaleTriads scale := by
  simp only [scaleTriads, List.mem_filter, listed, List.any_eq_true, scaleMoves] at hc ⊢
  obtain ⟨u, hu, hbase⟩ := hc.2
  refine ⟨mem_allTriads _, u + t, ⟨mem_allPCs _, keptBy_add scale u t hu.2 ht⟩, ?_⟩
  rw [sub_raise]
  exact hbase

/-- Every chord listed is a chord of the scale: its three notes are in it. -/
theorem scaleTriads_held (scale : List PC) (c : PC × Kind) (hc : c ∈ scaleTriads scale) :
    holds scale c = true := by
  simp only [scaleTriads, List.mem_filter, listed, List.any_eq_true, scaleMoves] at hc
  obtain ⟨u, hu, hbase⟩ := hc.2
  have hk := hu.2
  simp only [keptBy, List.all_eq_true, List.contains_iff_mem] at hk
  simp only [onThirds, holds, Bool.and_eq_true, List.contains_iff_mem] at hbase
  obtain ⟨⟨⟨⟨h1, h3⟩, h5⟩, _⟩, _⟩ := hbase
  have back : ∀ x : PC, c.1 - u + x + u = c.1 + x := fun x => by
    rw [add_raise, Clock.sub_add_cancel]
  simp only [holds, Bool.and_eq_true, List.contains_iff_mem]
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · have := hk _ h1; rwa [Clock.sub_add_cancel] at this
  · have := hk _ h3; rwa [back] at this
  · have := hk _ h5; rwa [back] at this

/-- A scale with no move but the octave lists only the base chords: nothing is added. -/
theorem octave_only_lists_base (scale : List PC) (h : scaleMoves scale = [0]) :
    scaleTriads scale = allTriads.filter (onThirds scale) := by
  have h0 : ∀ x : PC, x - 0 = x := by decide
  unfold scaleTriads
  congr 1
  funext c
  simp only [listed, h, List.any_cons, List.any_nil, Bool.or_false, h0]

/-- A scale of seven notes has no move but the octave (seven is no multiple of the 2, 3, 4, 6 or 12
    notes a move goes round before it comes back), so its list is the base one: for the seven-note
    scales the copies change nothing. Every set of notes is a `mask` below 2 ^ 12. -/
theorem seven_note_scales_only_octave : ∀ hi lo : Fin 64,
    (maskNotes (64 * hi.val + lo.val)).length = 7 → scaleMoves (maskNotes (64 * hi.val + lo.val)) = [0] := by
  decide +kernel

/-- Of the program's scales, only the whole-tone scale and the two diminished ones have a move but
    the octave: by a whole step, and by a minor third. For all the others nothing is added. -/
theorem program_scales_moves :
    ((sevenNoteScales ++ otherSizeScales).filter fun (_, s) => scaleMoves s != [0]).map (fun (n, s) => (n, scaleMoves s)) =
      [("whole tone", [0, 2, 4, 6, 8, 10]), ("diminished (half-whole)", [0, 3, 6, 9]),
       ("diminished (whole-half)", [0, 3, 6, 9])] := by decide +kernel

/-- The whole-tone scale lists its six augmented triads, and the two diminished scales their 16
    triads (4 major, 4 minor, 8 diminished): every triad they hold. The degrees alone, six or eight
    notes on seven numbers, list 2, 8 and 8 of them. -/
theorem symmetric_scales_list_every_triad :
    scaleTriads [0, 2, 4, 6, 8, 10] = allTriads.filter (holds [0, 2, 4, 6, 8, 10]) ∧
      (scaleTriads [0, 2, 4, 6, 8, 10]).length = 6 ∧
      scaleTriads diminishedHalfWhole.notes = allTriads.filter (holds diminishedHalfWhole.notes) ∧
      (scaleTriads diminishedHalfWhole.notes).length = 16 ∧
      scaleTriads diminishedWholeHalf.notes = allTriads.filter (holds diminishedWholeHalf.notes) ∧
      (scaleTriads diminishedWholeHalf.notes).length = 16 ∧
      ((allTriads.filter (onThirds [0, 2, 4, 6, 8, 10])).length,
        (allTriads.filter (onThirds diminishedHalfWhole.notes)).length,
        (allTriads.filter (onThirds diminishedWholeHalf.notes)).length) = (2, 8, 8) := by decide +kernel

/-- C blues (C E♭ F G♭ G B♭), its G♭ a flat fifth, lists Cm, C°, E♭ and E♭m: the four triads it holds. -/
theorem blues_triads :
    scaleTriads [0, 3, 5, 6, 7, 10] = [(0, .min), (0, .dim), (3, .maj), (3, .min)] ∧
      scaleTriads [0, 3, 5, 6, 7, 10] = allTriads.filter (holds [0, 3, 5, 6, 7, 10]) := by decide +kernel

/-! ## The cycles of two flips: their notes, their chords, and the keys along the fifths -/

/-- The notes a cycle of two flips uses, each once, rising from C. -/
def cycleNotes (x y : Op) (t : Triad) : List PC := notesOf ((Op.cycle x y t).flatMap _root_.notes)

/-- A scale's notes moved up to the home note `h`. -/
def scaleOn (s : SymmetricScale) (h : PC) : List PC := s.notes.map (Clock.shift h)

/-- The P and L cycle uses the six notes of the augmented scale on the root of any of its chords, and on
    no other note; the P and R cycle the eight of the half-whole diminished scale, the same way; the L and
    R cycle all twelve. From C: C E♭ E G A♭ B, and C D♭ E♭ E F♯ G A B♭. -/
theorem cycle_notes_are_scales : ∀ r : PC, ∀ m : Bool, ∀ h : PC,
    (sameNotes (cycleNotes .P .L (r, m)) (scaleOn augmented h) = (Op.cycle .P .L (r, m)).any (·.1 == h)) ∧
      (sameNotes (cycleNotes .P .R (r, m)) (scaleOn diminishedHalfWhole h) = (Op.cycle .P .R (r, m)).any (·.1 == h)) ∧
      cycleNotes .L .R (r, m) = allPCs := by
  decide +kernel

/-- A cycle's chords are exactly the major and minor triads whose three notes are all in its notes: no
    other triad fits inside the augmented or the half-whole diminished scale. -/
theorem cycle_chords_inside : ∀ p ∈ Clock.flipPairs, ∀ r : PC, ∀ m : Bool, ∀ t ∈ triads,
    (Op.cycle p.1 p.2 (r, m)).contains t = (_root_.notes t).all (cycleNotes p.1 p.2 (r, m)).contains := by
  decide +kernel

/-- Along the L and R cycle, the six chords from a minor chord on are the six major and minor chords of
    the major key a whole step below its root: Dm F Am C Em G are those of C major. From the minor chord
    the cycle takes R first (from C major, L first, C Em G Bm …), so these are six chords in a row of it.
    Six chords in a row from a major chord are no key's: C Em G Bm D F♯m holds both F♯m and C. -/
theorem fifths_cycle_keys : ∀ r : PC,
    ((List.range 6).map (fun k => (Op.walk .R .L (r, false) k).toChord)).isPerm
      ((chordsOn (r + 10) 5).filter (·.2 != .dim)) = true ∧
    Op.walk .L .R (0, true) 21 = (2, false) := by
  decide +kernel

/-! ## On 24 notes -/

/-- On 24 notes (quarter tones) the augmented triad is three steps of 8, and the augmented scale built
    the same way, its copy two steps down, is the 12-note one on the even steps. -/
theorem augmented_in_24 : notesOf (stacked ([0, 8, 16] : List (Fin 24)) [0, 22]) = [0, 6, 8, 14, 16, 22] := by
  decide

end Symmetric
