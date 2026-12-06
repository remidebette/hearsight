import MusicSpec.Scale

/-!
# The chords of a key, and the names of its degrees

**The chords of a key** (`keyChords`, the Python's `modes.key_chords`, what the key trackers count as
the key's chords). A major key's are the major mode's seven. A minor key's are the minor mode's
seven and two more that songs in minor play all the time: the chords its raised seventh, the leading
tone, makes (G♯ in A minor). That raised seventh is harmonic minor (`harmonicMinor`), stated here as
the minor scale with its seventh note a half step higher, not as a list of notes. Of its seven
chords, three hold the raised seventh: the augmented one on its third note (C E G♯ in A minor), no
chord of a key, and the major V and the diminished vii on its fifth and seventh notes (E and G♯
diminished), which the minor mode lacks (`raised_seventh_chords`). So a minor key has nine chords, a
major key seven (`key_chord_counts`).

**Degrees and numerals.** A note is named as a degree of the key's tonic, counted on the major scale
(1 ♭2 2 ♭3 3 4 ♯4 5 ♭6 6 ♭7 7), and a chord by the Roman numeral of its root (I ♭II … ♭VII VII), as
signs and a number (`plainDegree`). With a scale given, a note of a seven-note scale is named by its
step instead: the `k`-th note up from the tonic is degree `k`, with as many flats or sharps as it
lies below or above the major scale's `k`-th note, the natural note of the `k`-th letter above C
(`degreeIn`, `major_is_natural`). In a scale of another size, the note half an octave above the
tonic is a flat fifth, ♭5, when the scale also holds the perfect fourth (heard as a lowered fifth
between the two), and ♯4 otherwise (`half_octave_name`). Every other note, a note outside the
scale, any other note of a scale of another size, or no scale at all keep the plain names
(`degreeIn_differs`, `degreeIn_nil`). So in every
seven-note scale that holds its tonic the notes, rising, are degrees 1 to 7 (`seven_note_degrees`):
Locrian's note half an octave up is its 5th step, ♭5 and not ♯4 (`tritone_name_in_modes`), which
the plain names miss (`plain_locrian_has_two_fourths`). On the program's seven-note scales
(`sevenNoteScales`, the Python's `scales.SCALES`) four names differ from the plain ones: the flat
fifth of Locrian, Locrian dominant and altered, and the altered scale's 4th step, its major third
above the tonic, ♭4 and not 3 (`program_scales_names`). Of its nine scales of other sizes
(`otherSizeScales`), two: the flat fifth of blues and of the whole-half diminished scale
(`other_scales_names`). On other sets of notes the signs may be two or more: a 7th step 9 half
steps up is ♭♭7.

**A scale of seven notes on seven letters** (`spellOnStep`, the first rule of the Python's
`scales.spell`). A letter is a number 0 to 6 (C to B) with a natural note; a note's name is a letter
and the signed distance from that natural note (`NoteName`, `letterName`). The note `k` steps above
the tonic goes on the `k`-th letter above the tonic's, with one flat or sharp at most and never C♭,
F♭, E♯ or B♯ (where that fails, `spell` names the note otherwise, Python only). So the major scale on
each tonic is written as its key signature, sharps only or flats only (`major_scales_on_seven_letters`),
but for the tonic half an octave above C, which needs E♯ or C♭ (`half_octave_major_leaves_one_note`).

**A scale of another size on the letters of its degrees** (`spellOnDegree`). A note of a scale that
has not seven notes goes on the letter of its degree, the number `degreeIn` gives: its plain degree,
or the fifth for the flat fifth of a scale that holds the perfect fourth. Same limits as above. A
seven-note scale is left to `spellOnStep` (`spellOnDegree_seven`), and the two are one rule: a note
of a scale of any size on the letter of its `degreeIn` number (`one_letter_rule`). On C the program's
scales of other sizes read C D E F♯ A♭ B♭ (whole tone), C E♭ F G♭ G B♭ (blues), C D♭ E♭ E F♯ G A B♭
and C D E♭ F G♭ A♭ A B (the diminished ones); two notes share a letter in the blues scales and in
those of eight and nine notes (`other_scales_on_letters`). The blues scale's flat fifth is on the
fifth's letter on every tonic, wherever that needs no double flat (`blues_flat_fifth_on_fifth_letter`).

What depends on the 12 notes: the chord kinds (`kindOf`), the scale steps (`scaleStep`), the raised
seventh as one half step, the names by distance (`plainDegree`), the tritone as 6 and the fourth as
5, the letters' natural notes (`natural`) and the program's scales. What depends on seven letters: a
scale of seven notes, the numbers 1 to 7. Compared with the Python by `scripts/spec_test.py`:
`keys.tsv` (the chords of a major and a minor key, harmonic minor, the program's seven-note scales
and its scales of other sizes), `degrees.tsv` (the name of each of the 12 distances above C, as a
degree and as the numeral of a major chord, with every set of notes as the scale: 4,096 rows, the
first the case of no scale), `letters.tsv` (`letterName` on every note, base name and degree: 1,764 rows) and `spelling.tsv`
(every seven-note scale that holds its tonic, 462, on each of the 12 tonics named with sharps and
with flats: 11,088 rows) and `otherspelling.tsv` (the 1,586 other sets of notes that hold their tonic,
the same way: 38,064 rows).
-/

/-! ## Harmonic minor, and the chords of a key -/

/-- On 12 notes: harmonic minor, the minor scale (brightness 2) with its seventh note raised a half
    step: the note `k` scale steps above the home note, as a distance above it. A minor: A B C D E F G♯. -/
def harmonicMinorStep (k : Nat) : PC := if k % 7 = 6 then scaleStep 2 k + 1 else scaleStep 2 k

/-- The seven notes of harmonic minor, as distances above its home note. -/
def harmonicMinor : List PC := (List.range 7).map harmonicMinorStep

/-- Harmonic minor is 1 2 ♭3 4 5 ♭6 7: the natural minor's notes with 7 for ♭7. -/
theorem harmonic_minor_notes : harmonicMinor = [0, 2, 3, 5, 7, 8, 11] := by decide

/-- The chord of harmonic minor on its note `k`, read as `modeChord` reads a mode's: that note, the
    one two steps up and the one four steps up. Its kind is right on the notes that make a major,
    minor or diminished chord (all but the third note, whose chord is augmented). -/
def harmonicChord (k : Nat) : Chord :=
  (harmonicMinorStep k,
   kindOf (harmonicMinorStep (k + 2) - harmonicMinorStep k) (harmonicMinorStep (k + 4) - harmonicMinorStep k))

/-- The notes of harmonic minor's chord on its note `k`, as distances above the home note. -/
def harmonicChordNotes (k : Nat) : List PC :=
  [harmonicMinorStep k, harmonicMinorStep (k + 2), harmonicMinorStep (k + 4)]

/-- The kind `triad` reads from harmonic minor's chord on its note `k`. -/
def harmonicTriad (k : Nat) : Option Kind :=
  triad ((harmonicChordNotes k).map (· - harmonicMinorStep k))

/-- The two chords a minor key takes from harmonic minor (the Python's `modes.RAISED_SEVENTH`): those
    on its fifth and seventh notes. -/
def raisedSeventh : List Chord := [harmonicChord 4, harmonicChord 6]

/-- The chords of a major or a minor key, roots as distances above the tonic: the mode's seven, and
    for a minor key the two of `raisedSeventh`. -/
def keyChords (minor : Bool) : List Chord := if minor then modeChords 2 ++ raisedSeventh else modeChords 5

/-- Three chords of harmonic minor hold its raised seventh: on its third, fifth and seventh notes.
    The first is augmented (C E G♯ in A minor), no chord of a key; the two others are the major V
    and the diminished vii (E and G♯ diminished), as `triad` reads them too, and the minor mode
    has neither. -/
theorem raised_seventh_chords :
    (List.range 7).filter (fun k => (harmonicChordNotes k).contains 11) = [2, 4, 6] ∧
      harmonicTriad 2 = some .aug ∧
      raisedSeventh = [(7, .maj), (11, .dim)] ∧
      raisedSeventh.map (fun c => some c.2.toKind) = [harmonicTriad 4, harmonicTriad 6] ∧
      raisedSeventh.all (fun c => !(modeChords 2).contains c) := by decide

/-- A major key has seven chords, a minor key nine, all different. -/
theorem key_chord_counts :
    (keyChords false).Nodup ∧ (keyChords false).length = 7 ∧
      (keyChords true).Nodup ∧ (keyChords true).length = 9 := by decide

/-! ## Degrees and numerals -/

/-- On 12 notes: the name of a note by its distance above the tonic, with no scale given, as an
    accidental (−1 flat, 0, 1 sharp) and a number: 1 ♭2 2 ♭3 3 4 ♯4 5 ♭6 6 ♭7 7 (the Python's
    `theory.DEGREES`, and `theory.NUMERALS` for a chord's root: I ♭II II … ♭VII VII). -/
def plainDegree (d : PC) : Int × Nat :=
  match d.val with
  | 0 => (0, 1) | 1 => (-1, 2) | 2 => (0, 2) | 3 => (-1, 3) | 4 => (0, 3) | 5 => (0, 4)
  | 6 => (1, 4) | 7 => (0, 5) | 8 => (-1, 6) | 9 => (0, 6) | 10 => (-1, 7) | _ => (0, 7)

/-- The scale step of a note of a scale of seven notes, counted up from the tonic (1 for the
    tonic), the scale and the note given as distances above the tonic: 5 for G♭ in C Locrian
    (C D♭ E♭ F G♭ A♭ B♭), 4 for F♯ in C Lydian. None for a note outside the scale or a scale of
    another size (the Python's `theory.scale_step`). -/
def stepOf (scale : List PC) (d : PC) : Option Nat :=
  let notes := allPCs.filter scale.contains
  if notes.length = 7 ∧ scale.contains d then some ((notes.filter (· < d)).length + 1) else none

/-- On 12 notes: the note each letter names without an accidental, C D E F G A B. -/
def natural (letter : Nat) : PC :=
  match letter % 7 with
  | 0 => 0 | 1 => 2 | 2 => 4 | 3 => 5 | 4 => 7 | 5 => 9 | _ => 11

/-- The natural notes from C are the major scale: its `k`-th note is the `k`-th letter's. -/
theorem major_is_natural : (List.range 7).map natural = modeSteps 5 := by decide

/-- The name of a note by its distance above the tonic, in a scale (the Python's `theory.degree_in`,
    written out by `theory.degree` and `theory.numeral`): a note of a seven-note scale is the degree
    `k` of its scale step, its signs the distance from the major scale's `k`-th note (`natural`).
    In a scale of another size, the note half an octave above the tonic (6) is a flat fifth (−1, 5)
    when the scale holds it and the perfect fourth (5): between the fourth and the fifth it is heard
    as a lowered fifth. Every other note is named by `plainDegree`. G♭ in C Locrian is ♭5 (−1, 5),
    F♯ in C Lydian ♯4 (1, 4), E in C altered ♭4 (−1, 4), G♭ in C blues ♭5, F♯ in C whole tone ♯4. -/
def degreeIn (scale : List PC) (d : PC) : Int × Nat :=
  match stepOf scale d with
  | some k => (Int.ofNat d.val - Int.ofNat (natural (k - 1)).val, k)
  | none => if d == 6 && scale.contains 6 && scale.contains 5 then (-1, 5) else plainDegree d

/-- With no scale, every note keeps its name. -/
theorem degreeIn_nil : ∀ d : PC, degreeIn [] d = plainDegree d := by decide

/-- Two rules: a name differs from the plain one only for a note of a scale of seven notes, or for
    the note half an octave above the tonic in a scale that holds it and the perfect fourth. -/
theorem degreeIn_differs (scale : List PC) (d : PC) (h : degreeIn scale d ≠ plainDegree d) :
    ((allPCs.filter scale.contains).length = 7 ∧ scale.contains d = true) ∨
      (d = 6 ∧ scale.contains 6 = true ∧ scale.contains 5 = true) := by
  by_cases hc : (allPCs.filter scale.contains).length = 7 ∧ scale.contains d = true
  · exact Or.inl hc
  · have hs : stepOf scale d = none := by simp only [stepOf, hc, ↓reduceIte]
    by_cases hf : (d == 6 && scale.contains 6 && scale.contains 5) = true
    · simp only [Bool.and_eq_true, beq_iff_eq] at hf
      exact Or.inr ⟨hf.1.1, hf.1.2, hf.2⟩
    · exact absurd (show degreeIn scale d = plainDegree d by unfold degreeIn; rw [hs]; simp only [hf]; rfl) h

/-- In a scale of another size than seven that holds the note half an octave above the tonic, that
    note is ♭5 when the scale holds the perfect fourth, and ♯4 when it does not: G♭ in C blues
    (C E♭ F G♭ G B♭), F♯ in C whole tone (C D E F♯ G♯ A♯). -/
theorem half_octave_name (scale : List PC) (h7 : (allPCs.filter scale.contains).length ≠ 7)
    (h6 : scale.contains 6 = true) : degreeIn scale 6 = if scale.contains 5 then (-1, 5) else (1, 4) := by
  have hs : stepOf scale 6 = none := by simp only [stepOf, h7, false_and, ↓reduceIte]
  unfold degreeIn; rw [hs]
  cases h5 : scale.contains 5 <;>
    simp only [h6, beq_self_eq_true, Bool.and_true, Bool.and_false, Bool.false_eq_true, ↓reduceIte] <;> rfl

/-- The notes whose bits are set in `mask` (bit `k` for the distance `k` above the tonic), rising. -/
def maskNotes (mask : Nat) : List PC := allPCs.filter fun x => mask.testBit x.val

/-- In every scale of seven notes that holds its tonic, the notes, rising, are the degrees 1 to 7,
    each with the signs of its distance from the major scale's note of that degree: C D♭ E♭ F♭ G♭ A♭
    B♭ (the altered scale) is 1 ♭2 ♭3 ♭4 ♭5 ♭6 ♭7. Every set of notes is a `mask` below 2 ^ 12, written
    64 · `hi` + `lo` to keep the kernel's search shallow. -/
theorem seven_note_degrees : ∀ hi lo : Fin 64,
    (maskNotes (64 * hi.val + lo.val)).length = 7 → (maskNotes (64 * hi.val + lo.val)).contains 0 = true →
      (maskNotes (64 * hi.val + lo.val)).map (degreeIn (maskNotes (64 * hi.val + lo.val))) =
        ((maskNotes (64 * hi.val + lo.val)).zip (List.range 7)).map
          fun (d, k) => (Int.ofNat d.val - Int.ofNat (natural k).val, k + 1) := by decide +kernel

/-- In each of the seven modes, its notes are named with the numbers 1 to 7, once each and in order:
    C Locrian is 1 ♭2 ♭3 4 ♭5 ♭6 ♭7, C Lydian 1 2 3 ♯4 5 6 7. -/
theorem mode_degrees_are_1_to_7 : ∀ m : Fin 7,
    (modeSteps m.val).map (fun d => (degreeIn (modeSteps m.val) d).2) = [1, 2, 3, 4, 5, 6, 7] := by decide

/-- Of the seven modes, Locrian alone names the tritone ♭5; in Lydian, the only other mode that holds
    it, it is ♯4. -/
theorem tritone_name_in_modes : ∀ m : Fin 7,
    degreeIn (modeSteps m.val) 6 = if m.val = 0 then (-1, 5) else (1, 4) := by decide

/-- Without the scale, Locrian's notes would be named 1 ♭2 ♭3 4 ♯4 ♭6 ♭7: two 4ths and no 5th. -/
theorem plain_locrian_has_two_fourths :
    (modeSteps 0).map (fun d => (plainDegree d).2) = [1, 2, 3, 4, 4, 6, 7] := by decide

/-- On 12 notes: the program's scales of seven notes, as distances above the tonic (the seven-note
    entries of the Python's `scales.SCALES`, compared by `scripts/spec_test.py`): the seven modes,
    then the others in the Python's order. -/
def sevenNoteScales : List (String × List PC) :=
  [5, 3, 1, 6, 4, 2, 0].map (fun m => (modeName m, modeSteps m)) ++
  [("harmonic minor", [0, 2, 3, 5, 7, 8, 11]), ("melodic minor", [0, 2, 3, 5, 7, 9, 11]),
   ("Phrygian dominant", [0, 1, 4, 5, 7, 8, 10]), ("Lydian dominant", [0, 2, 4, 6, 7, 9, 10]),
   ("Mixolydian ♭6", [0, 2, 4, 5, 7, 8, 10]), ("Dorian ♯4", [0, 2, 3, 6, 7, 9, 10]),
   ("harmonic major", [0, 2, 4, 5, 7, 8, 11]), ("double harmonic", [0, 1, 4, 5, 7, 8, 11]),
   ("Hungarian minor", [0, 2, 3, 6, 7, 8, 11]), ("altered", [0, 1, 3, 4, 6, 8, 10]),
   ("Locrian dominant", [0, 1, 4, 5, 6, 8, 10])]

/-- The names a scale changes: each note whose name in the scale is not its plain one, with that
    name, numbered by the scale's place in `sevenNoteScales`. -/
def changedNames : List (Nat × PC × Int × Nat) :=
  (sevenNoteScales.zip (List.range sevenNoteScales.length)).flatMap fun ((_, s), i) =>
    (s.filter fun d => degreeIn s d != plainDegree d).map fun d => (i, d, degreeIn s d)

/-- Of the program's 18 seven-note scales, four notes in three scales are named otherwise than by
    the plain names: the flat fifth of Locrian, altered and Locrian dominant (numbered 6, 16 and 17
    from 0) is ♭5, and the altered scale's 4th step, a major third above the tonic, is ♭4. -/
theorem program_scales_names :
    sevenNoteScales.length = 18 ∧ (sevenNoteScales.map (·.1)).getD 6 "" = "Locrian" ∧
      (sevenNoteScales.map (·.1)).getD 16 "" = "altered" ∧
      (sevenNoteScales.map (·.1)).getD 17 "" = "Locrian dominant" ∧
      changedNames = [(6, 6, -1, 5), (16, 4, -1, 4), (16, 6, -1, 5), (17, 6, -1, 5)] := by decide +kernel

/-- On 12 notes: the program's scales of other sizes than seven, as distances above the tonic (the
    other entries of the Python's `scales.SCALES`, in its order, compared by `scripts/spec_test.py`):
    the minor scale with notes added, the pentatonic and blues scales, the symmetric ones. -/
def otherSizeScales : List (String × List PC) :=
  [("minor + leading tone", [0, 2, 3, 5, 7, 8, 10, 11]), ("minor + raised 6th and 7th", [0, 2, 3, 5, 7, 8, 9, 10, 11]),
   ("major pentatonic", [0, 2, 4, 7, 9]), ("minor pentatonic", [0, 3, 5, 7, 10]), ("blues", [0, 3, 5, 6, 7, 10]),
   ("major blues", [0, 2, 3, 4, 7, 9]), ("whole tone", [0, 2, 4, 6, 8, 10]),
   ("diminished (half-whole)", [0, 1, 3, 4, 6, 7, 9, 10]), ("diminished (whole-half)", [0, 2, 3, 5, 6, 8, 9, 11])]

/-- The names those scales change, as `changedNames` gives them for the seven-note ones. -/
def otherChangedNames : List (Nat × PC × Int × Nat) :=
  (otherSizeScales.zip (List.range otherSizeScales.length)).flatMap fun ((_, s), i) =>
    (s.filter fun d => degreeIn s d != plainDegree d).map fun d => (i, d, degreeIn s d)

/-- Of the program's nine scales of other sizes, two name a note otherwise than by the plain names:
    blues and the whole-half diminished scale (numbered 4 and 8 from 0), which hold the perfect
    fourth and the note half an octave up, name that note ♭5. The whole-tone and half-whole
    diminished scales hold it without the fourth: ♯4. -/
theorem other_scales_names :
    otherSizeScales.length = 9 ∧ (otherSizeScales.map (·.1)).getD 4 "" = "blues" ∧
      (otherSizeScales.map (·.1)).getD 8 "" = "diminished (whole-half)" ∧
      otherChangedNames = [(4, 6, -1, 5), (8, 6, -1, 5)] := by decide +kernel

/-! ## The scale shown in a minor key -/

/-- On 12 notes: the program's scales for a minor key (the Python's `scales.MINOR_FAMILY`, as
    `scales.SCALES` has them): the natural minor, with its leading tone added, with its raised 6th
    and 7th added, harmonic minor and melodic minor, as distances above the tonic. -/
def minorFamily : List (String × List PC) :=
  [("minor", modeSteps 2), ("minor + leading tone", [0, 2, 3, 5, 7, 8, 10, 11]),
   ("minor + raised 6th and 7th", [0, 2, 3, 5, 7, 8, 9, 10, 11]), ("harmonic minor", harmonicMinor),
   ("melodic minor", [0, 2, 3, 5, 7, 9, 11])]

/-- On 12 notes: the role of a note added beside the minor scale, by its distance above the tonic
    (the Python's `theory.note_role` over no chord): 11 the leading tone, 9 the raised 6th. -/
def addedRole (d : PC) : String :=
  if d = 11 then "leading tone" else if d = 9 then "raised 6th" else "other"

/-- The scale shown for the scale `notes` chosen under the name `name`, in a key that is `minor` or
    major, and the notes added beside it (the Python's `scales.shown`): in a minor key, a scale of
    `minorFamily` is shown as the minor mode's seven notes, and its other notes are added; any other
    scale, or any scale in a major key, is shown as it is, nothing added. A minor + leading tone is
    shown A B C D E F G with G♯ added; A harmonic minor too. -/
def shown (minor : Bool) (name : String) (notes : List PC) : List PC × List PC :=
  if minor && (minorFamily.map (·.1)).contains name then
    (modeSteps 2, notes.filter fun d => !(modeSteps 2).contains d)
  else (notes, [])

/-- The form of minor that the notes added beside a minor key's scale lean towards (the Python's
    `scales.leans`): harmonic minor when they are the notes it adds, melodic minor when they are
    melodic minor's, none otherwise. Said beside the key; the scale's name stays "minor". -/
def leans (added : List PC) : Option String :=
  if added.isEmpty then none else
    ((minorFamily.filter fun (n, _) => n == "harmonic minor" || n == "melodic minor").find?
      fun (n, s) => (shown true n s).2 == added).map (·.1)

/-- The family is among the program's scales, with their notes. -/
theorem minor_family_in_program :
    minorFamily.all (fun e => (sevenNoteScales ++ otherSizeScales).contains e) = true := by decide

/-- In a minor key every scale of the family is shown as the minor mode's seven notes, and the notes
    added are, in order, none, the leading tone (11), the raised 6th and the leading tone (9, 11),
    the leading tone, the raised 6th and the leading tone; each with its role. -/
theorem shown_in_minor :
    minorFamily.all (fun (n, s) => (shown true n s).1 == modeSteps 2) = true ∧ (modeSteps 2).length = 7 ∧
      minorFamily.map (fun (n, s) => (shown true n s).2) = [[], [11], [9, 11], [11], [9, 11]] ∧
      (([9, 11] : List PC).map addedRole) = ["raised 6th", "leading tone"] := by decide

/-- Nothing chosen is lost: the notes added are notes of the scale chosen, and the scale shown with
    its added notes holds every note chosen. For the three sets that hold the natural minor, the two
    together are exactly the scale chosen; harmonic and melodic minor, which leave out its 7th (and
    6th), show those as scale notes too. -/
theorem shown_keeps_the_choice :
    minorFamily.all (fun (n, s) => (shown true n s).2.all s.contains &&
      s.all (fun d => (shown true n s).1.contains d || (shown true n s).2.contains d)) = true ∧
      minorFamily.map (fun (n, s) => allPCs.all fun d =>
        s.contains d == ((shown true n s).1.contains d || (shown true n s).2.contains d)) =
        [true, true, true, false, false] := by decide

/-- Every other scale of the program is shown as it is, nothing added, in a minor key as in a major
    one; and in a major key the family too. -/
theorem shown_elsewhere :
    (sevenNoteScales ++ otherSizeScales).all (fun (n, s) =>
      shown false n s == (s, []) && ((minorFamily.map (·.1)).contains n || shown true n s == (s, []))) = true := by
  decide

/-- The added notes lean towards harmonic minor when only the leading tone is added (minor + leading
    tone, harmonic minor), towards melodic minor when the raised 6th is added too (minor + raised 6th
    and 7th, melodic minor), and towards nothing for the natural minor; nothing added elsewhere, so
    nothing leant towards. -/
theorem leans_by_choice :
    minorFamily.map (fun (n, s) => leans (shown true n s).2) =
        [none, some "harmonic minor", some "melodic minor", some "harmonic minor", some "melodic minor"] ∧
      (sevenNoteScales ++ otherSizeScales).all (fun (n, s) => leans (shown false n s).2 == none) = true := by
  decide

/-- The note added as the leading tone is harmonic minor's seventh, a half step under the tonic (as
    `dominant_leading_note` in `Moves.lean` says of the dominant's third), and both chords of
    `raisedSeventh` hold it: the chords listed with a minor key shown with its leading tone. -/
theorem leading_tone_added :
    harmonicMinorStep 6 = 11 ∧ harmonicMinorStep 6 + 1 = 0 ∧ addedRole (harmonicMinorStep 6) = "leading tone" ∧
      (harmonicChordNotes 4).contains (harmonicMinorStep 6) = true ∧
      (harmonicChordNotes 6).contains (harmonicMinorStep 6) = true := by decide

/-! ## A scale of seven notes on seven letters -/

/-- A note's name: a letter (0 for C, 1 for D, … 6 for B) and an accidental in half steps (−1 ♭, 1 ♯). -/
abbrev NoteName := Nat × Int

/-- The note `pc` written on the letter `degree` letters above the name `base` (1 is its own letter;
    the Python's `scales.degree_name`): the accidental is the way from the letter's natural note to
    `pc`, the nearer way round. None where that is more than one half step, or is C♭, F♭, E♯ or B♯.
    D♭ is the 2nd above C, C♯ the 1st; E♭ is the 4th above B, D♯ its 3rd. -/
def letterName (pc : PC) (base : NoteName) (degree : Nat) : Option NoteName :=
  let letter := (base.1 + degree - 1) % 7
  let diff : Int := Int.ofNat (pc - natural letter + 6).val - 6
  if diff < -1 ∨ 1 < diff then none
  else if ([(0, -1), (3, -1), (2, 1), (6, 1)] : List NoteName).contains (letter, diff) then none
  else some (letter, diff)

/-- The note `d` above the tonic in a scale of seven notes, written on the letter of its scale step
    counted from the tonic's name (the first rule of the Python's `scales.spell`): D♭ for the 2nd of
    C double harmonic, E♭ for the 4th of B altered. None for a note outside the scale, a scale of
    another size, or where `letterName` gives none (the Python's `spell` then names it otherwise). -/
def spellOnStep (scale : List PC) (tonic : PC) (tonicName : NoteName) (d : PC) : Option NoteName :=
  (stepOf scale d).bind (letterName (tonic + d) tonicName)

/-- The note `d` above the tonic in a scale that has not seven notes, written on the letter of its
    degree (the number `degreeIn` gives) counted from the tonic's name: in C whole tone, A♭ (♭6) and
    not G♯; in C blues, G♭ (♭5) and not F♯. None for a note outside the scale, a scale of seven notes
    (`spellOnStep` writes those), or where `letterName` gives none (the Python's `spell` then names it
    otherwise). -/
def spellOnDegree (scale : List PC) (tonic : PC) (tonicName : NoteName) (d : PC) : Option NoteName :=
  if (allPCs.filter scale.contains).length ≠ 7 ∧ scale.contains d = true then
    letterName (tonic + d) tonicName (degreeIn scale d).2
  else none

/-- A scale of seven notes is left to `spellOnStep`: the rule for other sizes names none of its notes,
    so their names are as they were before it. -/
theorem spellOnDegree_seven (scale : List PC) (tonic : PC) (tonicName : NoteName) (d : PC)
    (h7 : (allPCs.filter scale.contains).length = 7) : spellOnDegree scale tonic tonicName d = none := by
  simp only [spellOnDegree, h7, ne_eq, not_true_eq_false, false_and, ↓reduceIte]

/-- The two rules are one: in a scale of any size, a note of the scale is written on the letter of its
    `degreeIn` number, the step of a seven-note scale being its degree number (the Python's `spell` is
    written so). -/
theorem one_letter_rule (scale : List PC) (tonic : PC) (tonicName : NoteName) (d : PC) :
    (spellOnStep scale tonic tonicName d).orElse (fun _ => spellOnDegree scale tonic tonicName d) =
      if scale.contains d = true then letterName (tonic + d) tonicName (degreeIn scale d).2 else none := by
  by_cases h7 : (allPCs.filter scale.contains).length = 7 <;> by_cases hm : d ∈ scale <;>
    simp [spellOnStep, spellOnDegree, degreeIn, stepOf, h7, hm, Option.orElse]
  all_goals split <;> simp_all

/-- The program's scales of other sizes on C, as the letter rule writes them (letter 0 for C … 6 for B,
    and the sign): C D E♭ F G A♭ B♭ B (minor + leading tone), C D E♭ F G A♭ A B♭ B (with the raised 6th
    too), C D E G A, C E♭ F G B♭, C E♭ F G♭ G B♭ (blues), C D E♭ E G A (major blues), C D E F♯ A♭ B♭
    (whole tone), C D♭ E♭ E F♯ G A B♭ (half-whole), C D E♭ F G♭ A♭ A B (whole-half). Every note has a
    name, and two notes share a letter in the scales of eight and nine notes and in both blues scales. -/
theorem other_scales_on_letters :
    otherSizeScales.map (fun (_, s) => s.map (spellOnDegree s 0 (0, 0))) =
      [[some (0, 0), some (1, 0), some (2, -1), some (3, 0), some (4, 0), some (5, -1), some (6, -1), some (6, 0)],
       [some (0, 0), some (1, 0), some (2, -1), some (3, 0), some (4, 0), some (5, -1), some (5, 0), some (6, -1),
        some (6, 0)],
       [some (0, 0), some (1, 0), some (2, 0), some (4, 0), some (5, 0)],
       [some (0, 0), some (2, -1), some (3, 0), some (4, 0), some (6, -1)],
       [some (0, 0), some (2, -1), some (3, 0), some (4, -1), some (4, 0), some (6, -1)],
       [some (0, 0), some (1, 0), some (2, -1), some (2, 0), some (4, 0), some (5, 0)],
       [some (0, 0), some (1, 0), some (2, 0), some (3, 1), some (5, -1), some (6, -1)],
       [some (0, 0), some (1, -1), some (2, -1), some (2, 0), some (3, 1), some (4, 0), some (5, 0), some (6, -1)],
       [some (0, 0), some (1, 0), some (2, -1), some (3, 0), some (4, -1), some (5, -1), some (5, 0), some (6, 0)]] := by
  decide +kernel

/-- The letter of a natural note; none for the five others. -/
def letterOf (p : PC) : Option Nat := (List.range 7).find? (natural · = p)

/-- A note's name with a sharp where it has no letter of its own (the Python's `SHARP_NAMES`): C♯. -/
def sharpName (p : PC) : NoteName :=
  match letterOf p with
  | some l => (l, 0)
  | none => ((letterOf (p - 1)).getD 0, 1)

/-- A note's name with a flat where it has no letter of its own (the Python's `FLAT_NAMES`): D♭. -/
def flatName (p : PC) : NoteName :=
  match letterOf p with
  | some l => (l, 0)
  | none => ((letterOf (p + 1)).getD 0, -1)

/-- The name of a major key's tonic: with a flat on D♭ E♭ A♭ B♭ (and F), with a sharp on F♯, the
    others natural. -/
def majorTonicName (t : PC) : NoteName :=
  if ([1, 3, 5, 8, 10] : List PC).contains t then flatName t else sharpName t

/-- The notes of the major scale on `t` that the letter rule names, from its tonic's name. -/
def majorOnLetters (t : PC) : List NoteName := (modeSteps 5).filterMap (spellOnStep (modeSteps 5) t (majorTonicName t))

/-- The major scale on each tonic but the one half an octave above C is written on seven letters,
    with sharps only or flats only: the key signatures, D major with F♯ and C♯, A♭ major with B♭ E♭
    A♭ D♭. -/
theorem major_scales_on_seven_letters : ∀ t : PC, t ≠ 6 →
    (majorOnLetters t).length = 7 ∧ ((majorOnLetters t).all (·.2 ≥ 0) || (majorOnLetters t).all (·.2 ≤ 0)) := by
  decide

/-- Half an octave above C, the rule leaves one note to the fallback whichever way the tonic is
    named: F♯ major needs E♯, G♭ major needs C♭. -/
theorem half_octave_major_leaves_one_note :
    ((modeSteps 5).map (spellOnStep (modeSteps 5) 6 (sharpName 6))).count none = 1 ∧
      ((modeSteps 5).map (spellOnStep (modeSteps 5) 6 (flatName 6))).count none = 1 := by decide

/-- On every tonic, named with a sharp or with a flat, the blues scale's note half an octave up is
    written on the fifth's letter, the tonic's letter + 4, wherever the rule names it (it does not
    where that needs a double flat: B♭♭ for E♭ blues). -/
theorem blues_flat_fifth_on_fifth_letter : ∀ t : PC, ∀ way : Bool,
    let name := if way then flatName t else sharpName t
    ((spellOnDegree [0, 3, 5, 6, 7, 10] t name 6).map (·.1)).all (· = (name.1 + 4) % 7) := by
  decide
