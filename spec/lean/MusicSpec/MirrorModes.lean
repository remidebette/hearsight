import MusicSpec.Mirror

/-!
# The modes a mirror lands on, borrowed chords, and sliding a loop along its scale

The spec of `modes.mode_from`, `same_home_mode`, `home_chord_mirror`, `borrowing` and `slide`. A mirror
(`Clock.reflect`, Mirror.lean) sends the notes of a mode to the notes of another; which mode that is depends on
the note it is read from. Three readings, each a fact here:

- **From the image of the home note** (Mirror.lean, `mirror_mode`): the order of brightness read backwards.
- **From the home note itself** (`same_home_modes`): the mirrored scale holds the home note for exactly 7 of the
  12 mirrors, those that swap it with a note x of the scale, and then gives the mode on x read backwards: each of
  the seven modes once. From C major: C ↔ E Ionian, C ↔ B Lydian, C ↔ A Mixolydian, C ↔ D Dorian, C ↔ G Aeolian,
  C ↔ C Phrygian, C ↔ F Locrian; C♯, E♭, F♯, A♭, B♭ no C mode.
- **From the twin of the home chord** (`home_chord_twin`): major ↔ minor, Mixolydian ↔ Dorian, Lydian ↔ Phrygian,
  Locrian ↔ Locrian, whatever the mirror: the twin of a loop in a major key is a loop in a minor key.

The general reason, on every clock (`reflect_of_symmetric`, by `grind`): a set symmetric about a point goes, in
any mirror, to a translate of itself, by the difference of the two mirrors' sums. The major scale is symmetric
about its second note (D for C major, `major_symmetric`), so a mirror sends it to a major scale (`mirror_major`):
from C major the 12 mirrors give the 12 major scales once each, the one swapping a and b the scale on a + b − 4.

**Borrowed chords** (`borrowing`): on a home note, the modes holding a chord's notes are a run of the order of
brightness (`borrowing_run`); a chord is borrowed n steps darker or brighter when the nearest of them is n steps
from the loop's mode. Read from the image of the home note, the mirror negates it, exactly, for every chord,
mirror, home note and mode (`mirror_borrowing`): a pure loop stays pure, a chord borrowed n steps darker becomes
one borrowed n steps brighter. Read from the twin of the home chord (the musical reading: the twin of I v ii iv in
C, under C ↔ G, is i IV ♭VII V in C minor), the same holds for every mode but Locrian and every chord that some mode
on the home note other than Locrian holds (`mirror_borrowing_home_chord`); a chord only Locrian holds can lose its
place (G♭ major in C major, 5 steps darker, has under C ↔ G the twin F♯m, which no mode on C holds), and a pure loop
stays pure in every mode (`mirror_keeps_pure`). Each of the three is proved on C by `decide` and carried to every
home note by moving the notes up (`borrowing_shift`, `reflect_add`).

**Sliding** (`slide`, diatonic transposition): every chord of the loop moves the same number of notes along the
mode's scale. Read from its first chord, a loop slid k steps from the chord on note j reads in the mode on note
j + k (`modeAt`, `mode_at_degree`): slides alone reach all seven modes from any of them
(`slides_reach_every_mode`). The mirror sends the chord on note j to the chord on note 3 − j of the mirrored mode
(`mirror_degree`), so it turns a slide up into a slide down (`mirror_slide`); counted by the note of the major
scale a mode starts on (Scale.lean's `majorDegree`: Ionian 0, Dorian 1, … Locrian 6), a slide adds k and the
home chord's twin is d ↦ 5 − d (`twin_is_reflection`): together the two moves act on the seven modes as the
symmetries of a heptagon (rotations and reflections), and mirrors alone only pair the modes.

What depends on the 12 notes: everything here but `reflect_of_symmetric` (the seven diatonic modes of Scale.lean,
the triads' fifths). The mode pairings are our own computation, not taken from a book.
-/

namespace Clock

/-- On every clock: a set `S` symmetric about `c` (the mirror through `c` keeps it) goes, in the mirror swapping `a`
    and `b`, exactly to `S` moved up by (a + b) − (c + c). Mathlib's words: `Equiv.subLeft (a + b)` applied to a set
    fixed by `Equiv.pointReflection c` is a translate of it. -/
theorem reflect_of_symmetric {n : Nat} [NeZero n] (S : Fin n → Prop) (c a b : Fin n)
    (hS : ∀ x, S x → S (reflect c c x)) (y : Fin n) :
    (∃ x, S x ∧ reflect a b x = y) ↔ S (y - ((a + b) - (c + c))) := by
  constructor
  · intro ⟨x, hx, hy⟩
    have e : y - ((a + b) - (c + c)) = reflect c c x := by subst hy; unfold reflect; grind
    rw [e]; exact hS x hx
  · intro h
    refine ⟨reflect a b y, ?_, reflect_reflect a b y⟩
    have e : reflect c c (y - ((a + b) - (c + c))) = reflect a b y := by unfold reflect; grind
    rw [← e]; exact hS _ h

end Clock

namespace MirrorModes

open Clock

/-- The notes of mode `m` on `home`. -/
def modeNotes (home : PC) (m : Nat) : List PC := (modeSteps m).map (home + ·)

/-- The mode those notes make read from `root`, one of them (the Python's `modes.mode_from`): Dorian for C major from
    D; none when `root` is not one of them. -/
def modeFrom (home : PC) (m : Nat) (root : PC) : Option Nat :=
  if (modeNotes home m).contains root then (fitsModes (modeNotes home m) root).head? else none

/-- The mode on the note `k` scale steps up of mode `m`, by the major scale's note it starts on (Scale.lean's
    `majorDegree`, read back: Ionian 0, Dorian 1, … Locrian 6). -/
def modeAt (m k : Nat) : Nat := (5 * ((majorDegree m + k) % 7) + 5) % 7

/-- Read from its `k`-th note, mode `m`'s notes make `modeAt m k`, the only mode there that holds them. -/
theorem mode_at_degree : ∀ home : PC, ∀ m k : Fin 7, modeFrom home m.val (home + scaleStep m.val k.val) = some (modeAt m.val k.val) := by
  decide +kernel

/-! ## A mirror sends a major scale to a major scale -/

/-- The major scale on C is symmetric about D, its second note. -/
theorem major_symmetric : ∀ x : PC, (modeNotes 0 5).contains x → (modeNotes 0 5).contains (reflect 2 2 x) := by decide +kernel

/-- So the mirror swapping a and b sends the major scale on k to the major scale on a + b − k − 4 (on C, the one
    on a + b − 4): the 12 mirrors give the 12 major scales, once each. -/
theorem mirror_major : ∀ a b k : PC,
    Pads.samePCs ((modeNotes k 5).map (reflect a b)) (modeNotes (a + b - k - 4) 5) = true := by
  intro a b; rw [reflect_fun_sum a b]; generalize a + b = s; revert s; decide +kernel

theorem mirror_major_twelve : ∀ k : PC, (allPCs.map fun s => s - k - 4).Nodup := by decide +kernel

/-! ## The mode on the same home note -/

/-- The mode the mirrored notes of mode `m` on `home` make on `home` itself (the Python's `same_home_mode`): read
    from `home` in the mode they make on the mirrored home note (`Mirror.mirrorMode`). -/
def sameHomeMode (a b home : PC) (m : Nat) : Option Nat :=
  modeFrom (Mirror.mirrorMode a b home m).1 (Mirror.mirrorMode a b home m).2 home

/-- Of the 12 mirrors (the home note swapped with each note x), 7 keep the home note in the scale, and they give the
    seven modes on it once each; they are those that swap it with a note of the scale, the note k scale steps up, and
    give the mode on that note read backwards in brightness (6 − `modeAt`). From C major: C ↔ E Ionian, C ↔ B
    Lydian, C ↔ A Mixolydian, C ↔ D Dorian, C ↔ G minor, C ↔ C Phrygian, C ↔ F Locrian. -/
theorem same_home_modes : ∀ home : PC, ∀ m : Fin 7,
    (allPCs.filterMap fun x => sameHomeMode home x home m.val).length = 7 ∧
      (allPCs.filterMap fun x => sameHomeMode home x home m.val).isPerm (List.range 7) = true ∧
      ∀ k : Fin 7, sameHomeMode home (home + scaleStep m.val k.val) home m.val = some (6 - modeAt m.val k.val) := by
  decide +kernel

theorem same_home_major_C : allPCs.map (fun x => sameHomeMode 0 x 0 5) =
    [some 1, none, some 3, none, some 5, some 0, none, some 2, none, some 4, none, some 6] := by decide +kernel

/-! ## The mode from the twin of the home chord -/

/-- The pairing of the modes by the twin of the home chord: major ↔ minor, Mixolydian ↔ Dorian, Lydian ↔ Phrygian,
    Locrian ↔ Locrian. -/
def twinHomeMode (m : Nat) : Nat := if m = 0 then 0 else 7 - m

/-- The twin's home note and mode (the Python's `home_chord_mirror`): the image of the home chord's fifth, the note
    4 scale steps up, is the root of the twin of the home chord. -/
def homeChordTwin (a b home : PC) (m : Nat) : PC × Nat := (reflect a b (scaleStep m 4 + home), twinHomeMode m)

/-- Whatever the mirror and the home note: the home chord's notes mirrored are the notes of the twin mode's home
    chord on that root, and the mirrored scale read from it is that mode. -/
theorem home_chord_twin : ∀ a b home : PC, ∀ m : Fin 7,
    Pads.samePCs ((chordNotes (shiftRoot home (modeChord m.val 0))).map (reflect a b))
        (chordNotes (shiftRoot (homeChordTwin a b home m.val).1 (modeChord (homeChordTwin a b home m.val).2 0))) = true ∧
      modeFrom (Mirror.mirrorMode a b home m.val).1 (Mirror.mirrorMode a b home m.val).2 (homeChordTwin a b home m.val).1
        = some (homeChordTwin a b home m.val).2 := by
  intro a b; simp only [homeChordTwin, Mirror.mirrorMode, reflect_fun_sum a b]; generalize a + b = s; revert s; decide +kernel

/-- Counted by the major scale's note a mode starts on, the twin of the home chord is a reflection, d ↦ 5 − d. -/
theorem twin_is_reflection : ∀ m : Fin 7, majorDegree (twinHomeMode m.val) = (12 - majorDegree m.val) % 7 := by decide +kernel

/-! ## Borrowed chords -/

/-- A chord in general: the 36 of 12 notes, major, minor and diminished. -/
def allChords : List Chord := allPCs.flatMap fun r => [(r, .maj), (r, .min), (r, .dim)]

/-- How far outside mode `m` on `home` the notes `heard` are borrowed from (the Python's `modes.borrowing`, on a
    chord's notes): 0 when the mode holds them; else the steps, along the order of brightness on `home`, to the
    nearest mode that does, darker negative; none when no mode on `home` holds them. -/
def borrowing (heard : List PC) (home : PC) (m : Nat) : Option Int :=
  match fitsModes heard home with
  | [] => none
  | lo :: rest =>
    if (lo :: rest).contains m then some 0
    else if m < lo then some ((lo : Int) - m) else some ((((lo :: rest).getLast?).getD lo : Int) - m)

/-- The modes on a home note holding a chord's notes are a run of the order of brightness: the nearest is on one side. -/
theorem borrowing_run : ∀ home : PC, ∀ c ∈ allChords,
    fitsModes (chordNotes c) home = List.range' ((fitsModes (chordNotes c) home).headD 0) (fitsModes (chordNotes c) home).length := by
  decide +kernel

/-! The three facts below are proved on C by `decide`, and carried to every home note by moving the notes up: the
    modes notes fit and so their borrowing are the same in every key (`fits_shift`, `borrowing_shift`), and a mirror
    of moved notes is the mirror through C, x ↦ −x, moved by the image of the home note (`reflect_add`). -/

theorem fits_shift (l : List PC) (home n : PC) : fitsModes (l.map (· + n)) (home + n) = fitsModes l home := by
  simp only [fitsModes, List.all_map, Function.comp_def, sub_raise]

theorem borrowing_shift (l : List PC) (home n : PC) (m : Nat) : borrowing (l.map (· + n)) (home + n) m = borrowing l home m := by
  unfold borrowing; rw [fits_shift]

theorem fits_shift0 (l : List PC) (n : PC) : fitsModes (l.map (· + n)) n = fitsModes l 0 := by
  have h := fits_shift l 0 n; rwa [zero_add] at h

theorem shiftRoot_eq_raise (h : PC) (c : Chord) : shiftRoot h c = raise h c := rfl

theorem borrowing_shift0 (l : List PC) (n : PC) (m : Nat) : borrowing (l.map (· + n)) n m = borrowing l 0 m := by
  have h := borrowing_shift l 0 n m; rwa [zero_add] at h

theorem reflect_add (a b y home : PC) : reflect a b (y + home) = reflect 0 0 y + reflect a b home := by
  unfold reflect; grind

/-- A chord's notes, from the home note: the notes of the chord moved down to C, moved back up. -/
theorem notes_shift (home : PC) (c : Chord) : chordNotes c = (chordNotes (c.1 - home, c.2)).map (· + home) := by
  obtain ⟨r, k⟩ := c; simp only [chordNotes, List.map_cons, List.map_nil, List.cons.injEq]; refine ⟨?_, ?_, ?_, trivial⟩ <;> grind

theorem mirrored_shift (a b home : PC) (l : List PC) :
    (l.map (· + home)).map (reflect a b) = (l.map (reflect 0 0)).map (· + reflect a b home) := by
  simp only [List.map_map, Function.comp_def, reflect_add]

theorem mirror_borrowing_C : ∀ r : PC, ∀ m : Fin 7, ∀ k ∈ [ChordKind.maj, .min, .dim],
    borrowing ((chordNotes (r, k)).map (reflect 0 0)) 0 (6 - m.val) = (borrowing (chordNotes (r, k)) 0 m.val).map (- ·) := by
  decide +kernel

/-- Read from the image of the home note, the mirror negates the borrowing, exactly: a pure loop stays pure, a chord
    borrowed n steps darker becomes one borrowed n steps brighter, one no mode holds stays so. -/
theorem mirror_borrowing (a b home : PC) (m : Fin 7) (c : Chord) :
    borrowing ((chordNotes c).map (reflect a b)) (reflect a b home) (6 - m.val) = (borrowing (chordNotes c) home m.val).map (- ·) := by
  rw [notes_shift home c, mirrored_shift, borrowing_shift0, borrowing_shift0]
  obtain ⟨r, k⟩ := c
  cases k <;> exact mirror_borrowing_C _ _ _ (by simp)

theorem mirror_borrowing_home_chord_C : ∀ r : PC, ∀ m : Fin 7, m.val ≠ 0 → ∀ k ∈ [ChordKind.maj, .min, .dim],
    (fitsModes (chordNotes (r, k)) 0).any (· != 0) = true →
      borrowing ((chordNotes (r, k)).map (reflect 0 0)) (reflect 0 0 (scaleStep m.val 4)) (twinHomeMode m.val)
        = (borrowing (chordNotes (r, k)) 0 m.val).map (- ·) := by
  decide +kernel

/-- Read from the twin of the home chord, the same for every mode but Locrian and every chord some mode on the home
    note other than Locrian holds. -/
theorem mirror_borrowing_home_chord (a b home : PC) (m : Fin 7) (hm : m.val ≠ 0) (c : Chord)
    (hc : (fitsModes (chordNotes c) home).any (· != 0) = true) :
    borrowing ((chordNotes c).map (reflect a b)) (homeChordTwin a b home m.val).1 (homeChordTwin a b home m.val).2
      = (borrowing (chordNotes c) home m.val).map (- ·) := by
  rw [notes_shift home c] at hc ⊢
  rw [fits_shift0] at hc
  rw [mirrored_shift, homeChordTwin, reflect_add, borrowing_shift, borrowing_shift0]
  obtain ⟨r, k⟩ := c
  cases k <;> exact mirror_borrowing_home_chord_C _ _ hm _ (by simp) hc

theorem mirror_keeps_pure_C : ∀ m k : Fin 7,
    borrowing ((chordNotes (modeChord m.val k.val)).map (reflect 0 0)) (reflect 0 0 (scaleStep m.val 4)) (twinHomeMode m.val) = some 0 := by
  decide +kernel

/-- And in every mode, Locrian too, the twin of a chord of the mode is a chord of the twin's mode. -/
theorem mirror_keeps_pure (a b home : PC) (m k : Fin 7) :
    borrowing ((chordNotes (shiftRoot home (modeChord m.val k.val))).map (reflect a b)) (homeChordTwin a b home m.val).1
      (homeChordTwin a b home m.val).2 = some 0 := by
  rw [shiftRoot_eq_raise, chordNotes_raise, mirrored_shift, homeChordTwin, reflect_add, borrowing_shift]
  exact mirror_keeps_pure_C m k

/-- I v ii iv in C (C, Gm, Dm, Fm): 0, 1 darker, 0, 3 darker; its twin under C ↔ G, i IV ♭VII V in C minor (Cm, F,
    B♭, G): 0, 1 brighter, 0, 3 brighter. -/
theorem borrowing_example :
    ([(0, .maj), (7, .min), (2, .min), (5, .min)] : List Chord).map (fun c => borrowing (chordNotes c) 0 5) = [some 0, some (-1), some 0, some (-3)] ∧
      ([(0, .min), (5, .maj), (10, .maj), (7, .maj)] : List Chord).map (fun c => borrowing (chordNotes c) 0 2) = [some 0, some 1, some 0, some 3] := by
  decide +kernel

/-! ## Sliding a loop along its scale -/

/-- A chord of mode `m` on `home` moved `k` notes up its scale (the Python's `modes.slide`, chord by chord): the mode's
    chord that many notes up; none for a chord not of the mode. -/
def slide (home : PC) (m k : Nat) (c : Chord) : Option Chord :=
  ((chordsOn home m).idxOf? c).map fun j => (chordsOn home m).getD ((j + k) % 7) (0, .maj)

/-- The chord on note j slides to the chord on note j + k, a chord of the same mode. -/
theorem slide_along : ∀ home : PC, ∀ m j k : Fin 7,
    slide home m.val k.val ((chordsOn home m.val).getD j.val (0, .maj)) = some ((chordsOn home m.val).getD ((j.val + k.val) % 7) (0, .maj)) := by
  decide +kernel

/-- Read from its first chord, a slid loop reads in the mode on the note it slid to: from any mode, some slide reaches
    each of the seven. -/
theorem slides_reach_every_mode : ∀ m target : Fin 7, ∃ k : Fin 7, modeAt m.val k.val = target.val := by decide +kernel

theorem mirror_degree_C : ∀ m j : Fin 7,
    (chordNotes (modeChord m.val j.val)).map (reflect 0 0) = (chordNotes (modeChord (6 - m.val) ((10 - j.val) % 7))).reverse := by
  decide +kernel

/-- The mirror sends the chord on note j of mode m to the chord on note 3 − j of the mirrored mode (on the image of
    the home note), its notes read top down; so a slide by k to a slide by −k. -/
theorem mirror_degree (a b home : PC) (m j : Fin 7) :
    (chordNotes (shiftRoot home (modeChord m.val j.val))).map (reflect a b)
      = (chordNotes (shiftRoot (reflect a b home) (modeChord (6 - m.val) ((10 - j.val) % 7)))).reverse := by
  simp only [shiftRoot_eq_raise, chordNotes_raise]
  rw [mirrored_shift, mirror_degree_C, List.map_reverse]

theorem mirror_slide : ∀ j k : Fin 7, (10 - (j.val + k.val) % 7) % 7 = ((10 - j.val) % 7 + (7 - k.val)) % 7 := by decide +kernel

/-- From Ionian, slides alone reach the seven modes, and a slide then the home chord's twin reaches them too. -/
theorem slides_and_mirrors : ∀ target : Fin 7,
    (∃ k : Fin 7, modeAt 5 k.val = target.val) ∧ ∃ k : Fin 7, twinHomeMode (modeAt 5 k.val) = target.val := by decide +kernel

end MirrorModes
