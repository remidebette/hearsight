import MusicSpec.Orders

/-!
# The seven modes of one scale, and a loop read from a home chord

**One formula for the seven modes.** Spread 7 notes as evenly as 12 allow: the note `k` scale steps
above the home note is ⌊(12·k + m) / 7⌋ half steps above it (`spread`, `scaleStep`). The seven
values of `m` give the seven modes, darkest first (`modes_by_brightness`): Locrian, Phrygian,
minor, Dorian, Mixolydian, major, Lydian. Each is the major scale read from another of its notes
(`mode_is_major_from_another_note`), and one more for `m` raises one note by a half step
(`brighter_raises_one_note`). The steps come in two sizes, on 12 notes and on every clock up to 24
(`two_step_sizes`); on 24 the formula gives another scale, of steps of 3 and 4 quarter tones
(`seven_in_24`).

**Its chords.** A chord on each note, from that note, the one two steps up and the one four steps
up: three major, three minor, one diminished (`chords_of_a_mode`), the kind `triad` reads from those
notes (`triad_of_modeChord`). A chord and its notes (`Chord`,
`ChordKind`, `chordNotes`) are defined in `Triads.lean`, where a triad's notes are those of its chord. Each mode holds one tritone
(`one_tritone`), and the diminished chord is the only chord with both its notes
(`diminished_holds_the_tritone`).

**On the line of fifths.** A mode is seven notes in a row when the notes are put a fifth apart
(`mode_is_seven_fifths`), its tritone is the two ends of the row (`tritone_is_the_two_ends`), and
one step brighter moves the row one place up: the flat end is raised and nothing else
(`brighter_raises_the_flat_end`). The seven modes on a home note are the seven rows that hold it.

**Root moves in scale steps.** Between two notes of a mode a root move is strong exactly when they
are 1 or 3 steps apart, up or down, and are not the two notes of the tritone
(`strong_in_scale_steps`). So each chord has two chords a weak move away, the ones a third above
and below, and the two notes of the tritone have each other as a third (`weak_neighbours`).

**What pins a mode.** A set of notes of a mode that holds the home note fits no other mode on that
home note exactly when it holds both notes of the tritone and a note besides them
(`pinned_iff_tritone`); the notes of a chord always bring that third note (`chord_has_a_note_besides`).

**A loop read from a home chord** (`reading`): which chords it rests on, as distances above the
home note, and whether they are chords of the mode; the home chord's role; the root move into the
home chord; how many of its chords come from outside the mode; the modes that hold all its notes.
The loop's chords need not be the mode's. A reading is the same in every key, the home note moved
with the loop (`reading_transposes`), and from another chord of the loop it rests on the same
chords, holds as many chords from outside and fits the same modes (`rests_from_another_chord`,
`reading_from_another_chord`). Those hold for any four chords, which are too many to try: they are
proved from small facts about moving a chord up and about four items in another order. Not proved:
that the home chord keeps its role from another chord of the loop (it does when the loop holds it
once; held twice, it can have two roles, and `reading` gives the first).

What depends on the 12 notes: everything here but `spread` and `two_step_sizes`. In Mathlib's
words: the scale steps are a `ZMod 7`, a mode is an order embedding of it into `ZMod 12`
(`Fin 7 ↪o Fin 12` on one octave), the seven modes are its translates by `ZMod 7`, and the scale is
the image of seven consecutive multiples of the fifth, `fun k : ZMod 12 => 7 * k`.
-/

/-! ## The seven modes -/

/-- `d` notes spread as evenly as a clock of `n` notes allows: the note `k` steps up, for the
    shift `m` (0 to `d` - 1). -/
def spread (n d m k : Nat) : Nat := (n * (k % d) + m) / d

/-- On 12 notes: the distance above the home note of the note `k` scale steps above it, in the mode
    of brightness `m` (0 Locrian, 1 Phrygian, 2 minor, 3 Dorian, 4 Mixolydian, 5 major, 6 Lydian). -/
def scaleStep (m k : Nat) : PC := Fin.ofNat 12 (spread 12 7 m k)

/-- The seven notes of the mode, as distances above its home note. -/
def modeSteps (m : Nat) : List PC := (List.range 7).map (scaleStep m)

def modeName : Nat → String
  | 0 => "Locrian" | 1 => "Phrygian" | 2 => "minor" | 3 => "Dorian" | 4 => "Mixolydian" | 5 => "major"
  | _ => "Lydian"

/-- The formula gives the seven modes, darkest first. -/
theorem modes_by_brightness :
    (List.range 7).map modeSteps =
      [[0, 1, 3, 5, 6, 8, 10], [0, 1, 3, 5, 7, 8, 10], [0, 2, 3, 5, 7, 8, 10], [0, 2, 3, 5, 7, 9, 10],
       [0, 2, 4, 5, 7, 9, 10], [0, 2, 4, 5, 7, 9, 11], [0, 2, 4, 6, 7, 9, 11]] := by decide

/-- The note of the major scale a mode starts on, counted in scale steps: 1 for Dorian (D in C). -/
def majorDegree (m : Nat) : Nat := (3 * m + 6) % 7

/-- Every mode is the major scale read from another of its notes: D Dorian has the notes of C major. -/
theorem mode_is_major_from_another_note : ∀ m k : Fin 7,
    scaleStep m.val k.val
      = scaleStep 5 (k.val + majorDegree m.val) - scaleStep 5 (majorDegree m.val) := by decide

/-- One step brighter raises one note of the scale by a half step and keeps the six others. -/
theorem brighter_raises_one_note : ∀ m : Fin 6,
    ((List.range 7).map fun k => scaleStep (m.val + 1) k - scaleStep m.val k).count 1 = 1 ∧
      ((List.range 7).map fun k => scaleStep (m.val + 1) k - scaleStep m.val k).count 0 = 6 := by decide

/-- Five whole steps and two half steps, in every mode. -/
theorem whole_and_half_steps : ∀ m : Fin 7,
    ((List.range 7).map fun k => scaleStep m.val (k + 1) - scaleStep m.val k).count 2 = 5 ∧
      ((List.range 7).map fun k => scaleStep m.val (k + 1) - scaleStep m.val k).count 1 = 2 := by decide

/-- Seven notes spread over a clock of up to 24 notes: every step is one of two sizes next to each
    other, the last step being the one back to the home note. -/
theorem two_step_sizes : ∀ n : Fin 25, ∀ m k : Fin 7,
    (if k.val = 6 then n.val else spread n.val 7 m.val (k.val + 1)) - spread n.val 7 m.val k.val = n.val / 7 ∨
      (if k.val = 6 then n.val else spread n.val 7 m.val (k.val + 1)) - spread n.val 7 m.val k.val
        = n.val / 7 + 1 := by decide

/-- On 24 notes the formula gives another scale: steps of 3 and 4 quarter tones, no half step. -/
theorem seven_in_24 : (List.range 7).map (spread 24 7 3) = [0, 3, 7, 10, 14, 17, 21] := by decide

/-! ## The chords of a mode -/

/-- The kind of the triad with this third and fifth (those of a mode are among the three: `chords_are_triads`). -/
def kindOf (third fifth : PC) : ChordKind := if third = 4 then .maj else if fifth = 7 then .min else .dim

/-- The chord on the note `k` scale steps above the home note: that note, the one two steps up and
    the one four steps up. Its root is given as a distance above the home note. -/
def modeChord (m k : Nat) : Chord :=
  (scaleStep m k, kindOf (scaleStep m (k + 2) - scaleStep m k) (scaleStep m (k + 4) - scaleStep m k))

def modeChords (m : Nat) : List Chord := (List.range 7).map (modeChord m)

/-- The mode's seven chords on a home note: those on C, each moved up to the home note. -/
def chordsOn (home : PC) (m : Nat) : List Chord := (modeChords m).map (Clock.shiftRoot home)

/-- The two notes of the mode half an octave apart, as distances above the home note. -/
def tritoneNotes (m : Nat) : List PC := (modeSteps m).filter fun x => (modeSteps m).contains (x + 6)

/-- Stacking two scale thirds gives a major, a minor or a diminished triad, nothing else. -/
theorem chords_are_triads : ∀ m k : Fin 7,
    (scaleStep m.val (k.val + 2) - scaleStep m.val k.val, scaleStep m.val (k.val + 4) - scaleStep m.val k.val)
      ∈ [((4 : PC), (7 : PC)), (3, 7), (3, 6)] := by decide

/-- Three major chords, three minor, one diminished, in every mode. -/
theorem chords_of_a_mode : ∀ m : Fin 7,
    ((modeChords m.val).map (·.2)).count .maj = 3 ∧ ((modeChords m.val).map (·.2)).count .min = 3 ∧
      ((modeChords m.val).map (·.2)).count .dim = 1 := by decide

/-- The kind of a mode's chord, read by `triad` from its notes stacked in scale thirds, is the kind
    `modeChord` gives it: D F A in C major is minor either way, B D F diminished. -/
theorem triad_of_modeChord : ∀ m k : Fin 7,
    triad [0, scaleStep m.val (k.val + 2) - scaleStep m.val k.val, scaleStep m.val (k.val + 4) - scaleStep m.val k.val]
      = some (modeChord m.val k.val).2.toKind := by decide

/-- A mode holds one tritone: two notes half an octave apart, and no others. -/
theorem one_tritone : ∀ m : Fin 7, (tritoneNotes m.val).length = 2 := by decide

/-- The diminished chord is the only chord of the mode that holds both notes of the tritone. -/
theorem diminished_holds_the_tritone : ∀ m k : Fin 7,
    ((tritoneNotes m.val).all fun x => (chordNotes (modeChord m.val k.val)).contains x)
      = ((modeChord m.val k.val).2 == .dim) := by decide

/-! ## The scale on the line of fifths -/

/-- The note `j` fifths above the flat end of mode `m`, as a distance above the home note: the
    home note is `6 - m` fifths above that end. D Dorian, from its flat end: F C G D A E B. -/
def fifthsNote (m j : Nat) : PC := Fin.ofNat 12 (7 * (j + m) + 6)

/-- The mode's notes in fifths, from its flat end to its sharp end. -/
def modeFifths (m : Nat) : List PC := (List.range 7).map (fifthsNote m)

/-- A mode is seven notes in a row on the line of fifths, and the home note is one of them: the
    first for Lydian, the last for Locrian. -/
theorem mode_is_seven_fifths : ∀ m : Fin 7,
    (∀ x : PC, (modeSteps m.val).contains x = (modeFifths m.val).contains x) ∧
      fifthsNote m.val (6 - m.val) = 0 := by decide

/-- The tritone is the two ends of those seven notes. -/
theorem tritone_is_the_two_ends : ∀ m : Fin 7, ∀ x : PC,
    (tritoneNotes m.val).contains x = (x == fifthsNote m.val 0 || x == fifthsNote m.val 6) := by decide

/-- One step brighter raises the flat end, and nothing else: the seven notes move one place up the
    line of fifths. From D Dorian to D Mixolydian, F becomes F♯. -/
theorem brighter_raises_the_flat_end : ∀ m : Fin 6, ∀ k : Fin 7,
    scaleStep (m.val + 1) k.val ≠ scaleStep m.val k.val → scaleStep m.val k.val = fifthsNote m.val 0 := by
  decide

/-! ## Root moves in scale steps -/

/-- Between two notes of a mode, the root move is strong exactly when they are 1 or 3 scale steps
    apart, up or down, and are not the two notes of the tritone. Two steps apart, a third, is weak. -/
theorem strong_in_scale_steps : ∀ m j k : Fin 7,
    strong (scaleStep m.val j.val) (scaleStep m.val k.val)
      = (([1, 3, 4, 6] : List Nat).contains ((k.val + 7 - j.val) % 7)
          && scaleStep m.val k.val - scaleStep m.val j.val != 6) := by decide

/-- From a note of a mode, two of the six other notes are a weak move away (the thirds above and
    below), and a third one for the two notes of the tritone: each other. -/
theorem weak_neighbours : ∀ m k : Fin 7,
    ((modeSteps m.val).filter fun x =>
        x != scaleStep m.val k.val && !strong (scaleStep m.val k.val) x).length
      = if (tritoneNotes m.val).contains (scaleStep m.val k.val) then 3 else 2 := by decide

/-! ## The modes a set of notes fits -/

/-- The modes on `home` that hold every note of `heard`, darkest first. -/
def fitsModes (heard : List PC) (home : PC) : List Nat :=
  (List.range 7).filter fun m => heard.all fun x => (modeSteps m).contains (x - home)

/-- The home note and the notes of mode `m` picked by the bits of `s`: bit `k` for the note `k` + 1
    scale steps up. -/
def picked (m s : Nat) : List PC :=
  0 :: ((List.range 6).filter fun k => s.testBit k).map fun k => scaleStep m (k + 1)

/-- A set of notes of a mode that holds the home note fits no other mode on that home note exactly
    when it holds both notes of the tritone and a note besides them. In D Dorian: F and B, with D.
    The third note matters in Lydian and Locrian only, where the home note is one of the two: C and
    F♯ alone are in C Lydian and in C Locrian. -/
theorem pinned_iff_tritone : ∀ m : Fin 7, ∀ s : Fin 64,
    (fitsModes (picked m.val s.val) 0 == [m.val])
      = ((tritoneNotes m.val).all (picked m.val s.val).contains
          && (picked m.val s.val).any fun x => !(tritoneNotes m.val).contains x) := by decide +kernel

/-- A chord has a note outside any tritone, so for the notes of chords the rule is the short one:
    both notes of the tritone. -/
theorem chord_has_a_note_besides : ∀ m k : Fin 7,
    (chordNotes (modeChord m.val k.val)).any fun x => !(tritoneNotes m.val).contains x := by decide

/-! ## A loop read from a home chord -/

inductive Move | same | step | third | fourthOrFifth | tritone
  deriving DecidableEq, Repr

/-- On 12 notes: a root move's name from the distance up (a move down is the move up the rest of
    the octave). -/
def moveOf (d : PC) : Move :=
  if d = 0 then .same
  else if d = 6 then .tritone
  else if d = 5 ∨ d = 7 then .fourthOrFifth
  else if d = 3 ∨ d = 4 ∨ d = 8 ∨ d = 9 then .third
  else .step

def Move.name : Move → String
  | .same => "same root" | .step => "step" | .third => "third" | .fourthOrFifth => "fourth or fifth"
  | .tritone => "tritone"

/-- A move is strong exactly when it is a step, a fourth or a fifth. -/
theorem strong_iff_step_or_fifth : ∀ a b : PC,
    strong a b = (moveOf (b - a) == .step || moveOf (b - a) == .fourthOrFifth) := by decide

/-- What a loop is to a home chord. -/
structure Reading where
  /-- the chords the loop rests on, as distances above the home note, in slot order -/
  rests : List PC
  /-- whether each of them is a chord of the mode; none when the loop rests nowhere -/
  restsInMode : Option Bool
  /-- the home chord's role; none when the loop does not hold it -/
  home : Option Role
  /-- the root move into the home chord; none when the loop does not hold it -/
  wayHome : Option Move
  /-- how many of the loop's chords are not chords of the mode -/
  outside : Nat
  /-- the modes on the home note that hold every note of the loop, darkest first -/
  fits : List Nat
  /-- the mode is the only one that does -/
  pinned : Bool
  deriving DecidableEq, Repr

/-- A loop of four chords, one per slot, read from the home chord of mode `m` on `home`; none when
    the root never moves. -/
def reading (m : Nat) (home : PC) (a b c d : Chord) : Option Reading :=
  match loopKind a.1 b.1 c.1 d.1 with
  | none => none
  | some _ =>
    let loop := [a, b, c, d]
    let own := chordsOn home m
    let homeChord : Chord := (home, (modeChord m 0).2)
    let rests := ((loop.zip (loopRoles a.1 b.1 c.1 d.1)).filter fun p => p.2 == Role.destination).map (·.1)
    -- the first slot that holds the home chord: its role, and the chord before it
    let found : Option (Role × Chord) :=
      match loopRoles a.1 b.1 c.1 d.1 with
      | [ra, rb, rc, rd] =>
        if a == homeChord then some (ra, d) else if b == homeChord then some (rb, a)
        else if c == homeChord then some (rc, b) else if d == homeChord then some (rd, c) else none
      | _ => none
    let fitting := fitsModes (home :: loop.flatMap chordNotes) home
    some { rests := rests.map fun x => x.1 - home
           restsInMode := if rests.isEmpty then none else some (rests.all own.contains)
           home := found.map (·.1)
           wayHome := found.map fun p => moveOf (home - p.2.1)
           outside := (loop.filter fun x => !own.contains x).length
           fits := fitting
           pinned := fitting == [m] }

/-- D Dorian. Dm F C G is a Cascade that rests on Dm, comes home by a fifth and pins the mode.
    Dm B♭ F C borrows B♭ and still rests on Dm, a chord of the mode. -/
theorem dorian_examples :
    reading 3 2 (2, .min) (5, .maj) (0, .maj) (7, .maj)
      = some { rests := [0], restsInMode := some true, home := some .destination,
               wayHome := some .fourthOrFifth, outside := 0, fits := [3], pinned := true } ∧
    reading 3 2 (2, .min) (10, .maj) (5, .maj) (0, .maj)
      = some { rests := [0], restsInMode := some true, home := some .destination,
               wayHome := some .step, outside := 1, fits := [2], pinned := false } := by decide

/-! ## The same in every key -/

/-- A chord moved up by `n` (`Clock.shiftRoot`). -/
def raise (n : PC) (c : Chord) : Chord := Clock.shiftRoot n c

/-- The laws of adding on 12 notes these proofs use: instances of `ClockLaws.lean`. -/
theorem sub_raise : ∀ x h n : PC, (x + n) - (h + n) = x - h := Clock.add_sub_add_right_eq_sub
theorem add_raise : ∀ a t n : PC, a + n + t = a + t + n := fun a t n => Clock.add_right_comm a n t
theorem add_assoc12 : ∀ a b c : PC, a + (b + c) = a + b + c := fun a b c => (Clock.add_assoc a b c).symm
theorem raise_fst (n : PC) (c : Chord) : (raise n c).1 = c.1 + n := rfl

theorem raise_inj (n : PC) (x y : Chord) : raise n x = raise n y ↔ x = y := Clock.shiftRoot_inj n x y

theorem raise_beq (n : PC) (x y : Chord) : (raise n x == raise n y) = (x == y) := by
  apply Bool.eq_iff_iff.mpr
  simp only [beq_iff_eq]
  exact raise_inj n x y

/-- A chord moved up is among chords moved up exactly when it was among them. -/
theorem contains_raise (n : PC) (l : List Chord) (x : Chord) :
    (l.map (raise n)).contains (raise n x) = l.contains x := by
  induction l with
  | nil => rfl
  | cons y ys ih =>
    simp only [List.map_cons, List.contains_cons, ih]
    congr 1
    apply Bool.eq_iff_iff.mpr
    simp only [beq_iff_eq]
    exact raise_inj n x y

theorem chordNotes_raise (n : PC) (c : Chord) : chordNotes (raise n c) = (chordNotes c).map (· + n) := by
  simp only [chordNotes, raise, Clock.shiftRoot, Clock.shift, List.map_cons, List.map_nil, add_raise]

/-- The mode's chords on a home note moved up are its chords, moved up. -/
theorem chordsOn_raise (home n : PC) (m : Nat) : chordsOn (home + n) m = (chordsOn home m).map (raise n) := by
  simp only [chordsOn, List.map_map]
  congr 1
  funext c
  simp only [Function.comp, raise, Clock.shiftRoot, Clock.shift, add_assoc12]

/-- The chords a loop rests on, when every chord is changed the same way: the same ones, changed. -/
theorem rests_map {α β : Type} (f : α → β) (l : List α) (rs : List Role) :
    (((l.map f).zip rs).filter fun p => p.2 == Role.destination).map (·.1)
      = ((((l.zip rs).filter fun p => p.2 == Role.destination).map (·.1))).map f := by
  induction l generalizing rs with
  | nil => simp
  | cons x xs ih =>
    cases rs with
    | nil => simp
    | cons r rs =>
      simp only [List.map_cons, List.zip_cons_cons, List.filter_cons]
      split <;> simp [ih]

/-- Notes moved up fit the same modes on the home note moved up. -/
theorem fits_raise (n home : PC) (l : List PC) :
    fitsModes ((home + n) :: l.map (· + n)) (home + n) = fitsModes (home :: l) home := by
  simp only [fitsModes, List.all_cons, List.all_map, Function.comp_def, sub_raise]

/-- A loop read from a home chord reads the same in every key: move the four chords and the home
    note up by the same distance, and every label is the same. For any four chords. -/
theorem reading_transposes (m : Nat) (n home : PC) (a b c d : Chord) :
    reading m (home + n) (raise n a) (raise n b) (raise n c) (raise n d) = reading m home a b c d := by
  unfold reading
  simp only [raise_fst, loopKind_transposes, loopRoles_transposes]
  cases loopKind a.1 b.1 c.1 d.1 with
  | none => rfl
  | some k =>
    have hl : [raise n a, raise n b, raise n c, raise n d] = [a, b, c, d].map (raise n) := rfl
    have hh : ((home + n, (modeChord m 0).2) : Chord) = raise n (home, (modeChord m 0).2) := rfl
    have hn : ([a, b, c, d].map (raise n)).flatMap chordNotes
        = ([a, b, c, d].flatMap chordNotes).map (· + n) := by
      simp [chordNotes_raise]
    simp only [hl, hh, hn, rests_map, chordsOn_raise, fits_raise, raise_beq, List.map_map, List.all_map,
      List.isEmpty_map, List.filter_map, List.length_map, Function.comp_def, raise_fst, sub_raise,
      contains_raise, loopRoles, roles]
    cases (a == (home, (modeChord m 0).2)) <;> cases (b == (home, (modeChord m 0).2)) <;>
      cases (c == (home, (modeChord m 0).2)) <;> cases (d == (home, (modeChord m 0).2)) <;>
      simp [raise_fst, sub_raise]

/-! ## The same from another chord of the loop -/

/-- The modes that fit do not mind the order the notes are given in. -/
theorem fits_rotates (home : PC) (w x y z : List PC) :
    fitsModes (home :: (x ++ (y ++ (z ++ w)))) home = fitsModes (home :: (w ++ (x ++ (y ++ z)))) home := by
  simp only [fitsModes, List.all_cons, List.all_append, Bool.and_comm, Bool.and_left_comm]

/-- Four items counted from the second one: as many pass a test. -/
theorem count_rotates {α : Type} (p : α → Bool) (a b c d : α) :
    ([b, c, d, a].filter p).length = ([a, b, c, d].filter p).length := by
  cases ha : p a <;> cases hb : p b <;> cases hc : p c <;> cases hd : p d <;> simp [ha, hb, hc, hd]

/-- The chords rested on, the loop read from its second chord: none exactly when there was none,
    and all of them pass a test exactly when all of them did. -/
theorem rests_rotate {α : Type} (p : α → Bool) (r0 r1 r2 r3 : Role) (a b c d : α) :
    ((((([b, c, d, a].zip [r1, r2, r3, r0]).filter fun q => q.2 == Role.destination).map (·.1)).isEmpty
        = ((([a, b, c, d].zip [r0, r1, r2, r3]).filter fun q => q.2 == Role.destination).map (·.1)).isEmpty) ∧
      (((([b, c, d, a].zip [r1, r2, r3, r0]).filter fun q => q.2 == Role.destination).map (·.1)).all p
        = ((([a, b, c, d].zip [r0, r1, r2, r3]).filter fun q => q.2 == Role.destination).map (·.1)).all p)) := by
  cases r0 <;> cases r1 <;> cases r2 <;> cases r3 <;> simp [Bool.and_comm, Bool.and_left_comm]

/-- The same chords are rested on, whatever is then read from each of them. -/
theorem rests_rotate_contains {α β : Type} [BEq β] (f : α → β) (y : β) (r0 r1 r2 r3 : Role) (a b c d : α) :
    (((([b, c, d, a].zip [r1, r2, r3, r0]).filter fun q => q.2 == Role.destination).map (·.1)).map f).contains y
      = (((([a, b, c, d].zip [r0, r1, r2, r3]).filter fun q => q.2 == Role.destination).map (·.1)).map f).contains y := by
  cases r0 <;> cases r1 <;> cases r2 <;> cases r3 <;>
    simp [List.contains_cons, Bool.or_comm, Bool.or_left_comm]

/-- Read from its next chord, a loop rests on the same chords: a distance above the home note is
    among them exactly when it was. For any four chords. -/
theorem rests_from_another_chord (m : Nat) (home y : PC) (a b c d : Chord) :
    (reading m home b c d a).map (fun r => r.rests.contains y)
      = (reading m home a b c d).map (fun r => r.rests.contains y) := by
  unfold reading
  rw [loopKind_rotates]
  cases loopKind a.1 b.1 c.1 d.1 with
  | none => rfl
  | some k =>
    have hr := rests_rotate_contains (fun x : Chord => x.1 - home) y (role (strong d.1 a.1) (strong a.1 b.1))
      (role (strong a.1 b.1) (strong b.1 c.1)) (role (strong b.1 c.1) (strong c.1 d.1))
      (role (strong c.1 d.1) (strong d.1 a.1)) a b c d
    simp only [Option.map_some, loopRoles, roles, hr]

/-- Read from its next chord, a loop still rests in the mode or not, holds as many chords from
    outside, and fits the same modes. For any four chords. -/
theorem reading_from_another_chord (m : Nat) (home : PC) (a b c d : Chord) :
    (reading m home b c d a).map (fun r => (r.restsInMode, r.outside, r.fits, r.pinned))
      = (reading m home a b c d).map (fun r => (r.restsInMode, r.outside, r.fits, r.pinned)) := by
  unfold reading
  rw [loopKind_rotates]
  cases loopKind a.1 b.1 c.1 d.1 with
  | none => rfl
  | some k =>
    have hf := fits_rotates home (chordNotes a) (chordNotes b) (chordNotes c) (chordNotes d)
    have hc := count_rotates (fun x => !(chordsOn home m).contains x) a b c d
    have hr := rests_rotate (chordsOn home m).contains (role (strong d.1 a.1) (strong a.1 b.1))
      (role (strong a.1 b.1) (strong b.1 c.1)) (role (strong b.1 c.1) (strong c.1 d.1))
      (role (strong c.1 d.1) (strong d.1 a.1)) a b c d
    simp only [Option.map_some, Option.some.injEq, Prod.mk.injEq, loopRoles, roles, List.flatMap_cons,
      List.flatMap_nil, List.append_nil, hf, hc, hr.1, hr.2, and_true]
    rfl
