import MusicSpec.Blues

/-!
# Chords left waiting, on any note clock whose fifth makes a chain

The spec of `hearsight/waiting.py` (the sketchpad's panel "What waits", docs/sketch.html).

**Places, not notes.** A chord's root is a place on the chain of fifths from C (`Chord.place`: a fifth up is 1, a
fourth −1, a whole step 2, a major third 4, a minor third −3, the leading tone's half step 5, ♭II's −5, a minor seventh
−2, a major sixth 3, ♭VI −4, the tritone 6, the chromatic half step 7). On a clock of `n` notes whose fifth is `g` steps, the place `p` is the note
`p·g` (`note`), and two places are the same note when `(a − b)·g` is a whole number of octaves (`sameNote`). Every rule
below compares places as differences, never as notes from C: so each holds the same in every key
(`dep_shift`, for every clock and every fifth), and C♯ (place 7) and D♭ (−5), one note on 12, are two on 19 and 31.

**Which chord waits for which** (`dep`; Rohrmeier, "The Syntax of Jazz Harmony", Music Theory and Analysis 7(1),
2020, rules (1)-(13), pp. 16-19), tried in this order: the same root and family (prolongs); a fifth above, major-like
and not a major seventh (V/X); a fifth above, both chords in the mode (a diatonic fifth); a leading tone below,
diminished (vii°/X); a fifth above, minor (ii before V); a ♭II above, a dominant seventh, the later chord no seventh
(tritone substitute); IV or ♭VI of the key before a major-like V. With `pop`, five steps of pop and rock harmony
(Open Music Theory, version 2, "Modal Schemas" after Spicer 2017, pp. 605-643): IV → I, ♭VII → I, ♭VI → ♭VII,
II → IV, ♭VII → IV. Then, always, three jazz moves (`jazz`), as music-conjectures adds them after its rules
(`JazzRules.jazzRel`): a diminished seventh a tritone above a major-like chord (passing °7: ♯iv°7 → I; M. Levine,
*The Jazz Theory Book*, Sher Music 1995, ch. 10; Rohrmeier 2020 reads diminished chords as passing chords); a dominant
seventh a half step above a dominant seventh, either half step, −5 or 7 places (B♭7 → A7, A7 → A♭7: the descending
blues, Levine, ch. 10, Fig. 10-9, p. 228; D. Tymoczko, *A Geometry of Music*, Oxford UP 2011, §10.6, pp. 374-377); a
major seventh a major third above a major seventh (the keys of Coltrane's changes, C → A♭ → E → C; D. Demsey,
"Chromatic third relations in the music of John Coltrane", *Annual Review of Jazz Studies* 5, 1991).

**The pile** (`push`, `piles`): each new chord takes off the top every chord it settles, then goes on top
(`piles_top`: the chord just read is always on top). What waits (`waiting`) is the pile less a tonic chord at its
bottom and one on its top.

**A loop's ring** (`ring`): each chord to the next and the last back to the first, settled, held or moved on.
Its home (`home`) is the best of a score (`homeScore2`, in half points), a heuristic of this program and not a rule of
the sources: 3 for each step into the tonic by V/X, vii°/X or a tritone substitute, 1 for any other settling step, ½
for each chord of the mode and each on the tonic, −1 for each chord outside the mode, 1 when the last chord is not the
tonic and can wait for it, −1½ for a mode other than major and minor.

**Endings** (`ending`; Open Music Theory, version 2, pp. 386-387, 440-444): authentic, plagal, ♭VII → I, ♭VI → I, half,
Phrygian half, deceptive, ending on IV or on vi.

On 12, 19 and 31 notes (fifths of 7, 11 and 18 steps) the cadence ii⁷ V⁷ I closes, and a loop ii⁷ V⁷ Imaj⁷ reads the
same ring (`examples`). The pile is the music-conjectures project's general pile (`Pile.pileOf`) for this relation, so
it closes on a chord exactly when the head-final grammar of these rules derives the progression from it: proved with
Mathlib in `spec/bridge/Bridge/Waiting.lean` (`waiting_greedy_sound`, `waiting_greedy_complete`). music-conjectures
states these rules again on `ZMod n` (`WaitingClock.dep`); the bridge proves they are these (`dep_eq`, on `baseDep`,
the rules before the jazz moves), that the jazz moves are its `JazzRules.jazzRel`'s (`jazz_eq_jazzRel`), and carries
its results over to `dep`: the same in every key, each settling step but a prolongation and the pop II → IV a strong root
move (`settles_strong`), and the endings below holding exactly when the fifth goes round the clock in at least 4 steps
but not 5 (`endingsHold_iff_order`). Its rules on the chain (ProgressionClock, a larger set) are not these. Compared with the Python by scripts/spec_test.py: `waitdep.tsv`,
`waitpile.tsv`, `waitring.tsv`, `waitending.tsv`, `waitnames.tsv`.

**Jazz forms** (`jazz_blues_closes`, `bird_blues_waits`, `minor_blues_closes`, `coltrane_waits`): the Blues tab's
twelve-bar forms (`Blues.bluesForms`) and the Coltrane changes (`Shapes.coltraneCycle`), written on 12 notes and read
as places (`placeOf`, the Python's `place_of`), then on 12, 19 and 31 notes. With the pop steps the jazz blues closes on
all three (its IV7 → I7 is the pop step IV → I, its ♯iv°7 the passing °7); the minor blues closes too, on its i7 (the
tonic is any chord on the tonic's root); the descending blues leaves iiø7 (no rule lets a half-diminished chord wait
for the V7 a fifth below) and its vi7 (a ii7 before the tritone substitute of its V7) waiting, its falling dominants
settled by the half-step move. The Coltrane cycle closes on 12 notes only: on 19 and 31 A♭ → E is 8 places, a
diminished fourth, not a major third, and A♭maj7 stays waiting; the form's opening ii7 waits on every clock, its V7
replaced by the cycle.

What depends on there being 12 notes: the letters' seven (`name`) and the forms' spelling (`placeOf`).
-/

namespace Waiting

/-! ## Places and note clocks -/

/-- A note clock: `n` notes, a fifth of `g` steps. -/
structure Clock where
  n : Nat
  g : Nat
deriving DecidableEq, Repr

/-- The note clocks the sketchpad plays: 12, 19 and 31 notes (meantone fifths: 7, 11 and 18 steps). -/
def clocks : List Clock := [⟨12, 7⟩, ⟨19, 11⟩, ⟨31, 18⟩]

/-- The note at place `p` on the chain of fifths, as steps above place 0. -/
def note (c : Clock) (p : Int) : Int := p * c.g % c.n

/-- Two places are the same note on the clock: their distance is a whole number of octaves. -/
def sameNote (c : Clock) (a b : Int) : Bool := (a - b) * c.g % c.n == 0

/-- Places of rules: a fifth, a fourth, the leading tone, ♭II, ♭VI. -/
def fifth : Int := 1
def fourth : Int := -1
def leadingTone : Int := 5
def flatTwo : Int := -5
def flatSix : Int := -4
/-- Places of the jazz moves: a tritone, a major third, the chromatic half step (A → A♭ is 7 places down the chain). -/
def tritone : Int := 6
def majorThird : Int := 4
def chromaticHalfStep : Int := 7

/-! ## Chords and keys -/

inductive Family | maj | min | dim
deriving DecidableEq, Repr

inductive Seventh | none | dom | maj7 | m7 | half | dim7
deriving DecidableEq, Repr

/-- A family's notes as places from its root: root, third, fifth. -/
def Family.places : Family → List Int
  | .maj => [0, 4, 1]
  | .min => [0, -3, 1]
  | .dim => [0, -3, -6]

def Family.name : Family → String
  | .maj => "maj" | .min => "min" | .dim => "dim"

def Seventh.name : Seventh → String
  | .none => "" | .dom => "7" | .maj7 => "maj7" | .m7 => "m7" | .half => "ø7" | .dim7 => "°7"

/-- A chord: its root as a place from C, its family, its seventh. -/
structure Chord where
  place : Int
  family : Family
  seventh : Seventh := .none
deriving DecidableEq, Repr

def Chord.majorLike (c : Chord) : Bool := c.family == .maj
def Chord.dominant (c : Chord) : Bool := c.family == .maj && c.seventh == .dom

inductive Mode | lydian | major | mixolydian | dorian | minor | phrygian
deriving DecidableEq, Repr

def modes : List Mode := [.lydian, .major, .mixolydian, .dorian, .minor, .phrygian]

/-- The lowest of the mode's seven places on the chain, from its tonic. -/
def Mode.low : Mode → Int
  | .lydian => 0 | .major => -1 | .mixolydian => -2 | .dorian => -3 | .minor => -4 | .phrygian => -5

def Mode.tonicFamily : Mode → Family
  | .lydian | .major | .mixolydian => .maj
  | .dorian | .minor | .phrygian => .min

def Mode.name : Mode → String
  | .lydian => "lydian" | .major => "major" | .mixolydian => "mixolydian" | .dorian => "dorian"
  | .minor => "minor" | .phrygian => "phrygian"

/-- A key: its tonic as a place from C, its mode. -/
structure Key where
  tonic : Int
  mode : Mode
deriving DecidableEq, Repr

def Key.tonicChord (k : Key) : Chord := ⟨k.tonic, k.mode.tonicFamily, .none⟩

/-- Every note of the chord's triad is in the key's mode. -/
def inMode (cl : Clock) (c : Chord) (k : Key) : Bool :=
  c.family.places.all fun p => (List.range 7).any fun q => sameNote cl (c.place - k.tonic + p) (k.mode.low + q)

/-- The chord's root is the key's tonic. -/
def isTonic (cl : Clock) (c : Chord) (k : Key) : Bool := sameNote cl (c.place - k.tonic) 0

/-! ## Which chord waits for which -/

inductive Rule
  | prolongs | applied | diatonicFifth | leadingTone | iiV | tritoneSub | ivV | flatSixV
  | plagal | flatSevenI | flatSixFlatSeven | twoFour | flatSevenFour
deriving DecidableEq, Repr

def Rule.name : Rule → String
  | .prolongs => "prolongs" | .applied => "V/X" | .diatonicFifth => "diatonic fifth" | .leadingTone => "vii°/X"
  | .iiV => "ii before V" | .tritoneSub => "tritone sub" | .ivV => "IV → V" | .flatSixV => "♭VI → V"
  | .plagal => "plagal" | .flatSevenI => "♭VII → I" | .flatSixFlatSeven => "♭VI → ♭VII" | .twoFour => "II → IV"
  | .flatSevenFour => "♭VII → IV"

/-- The rules settled by a V/X, a vii°/X or a tritone substitute: the cadential ones. -/
def Rule.cadential : Rule → Bool
  | .applied | .leadingTone | .tritoneSub => true
  | _ => false

/-- The pop steps: from where, to where (places from the tonic), and the rule. -/
def popSteps : List (Int × Int × Rule) :=
  [(-1, 0, .plagal), (-2, 0, .flatSevenI), (-4, -2, .flatSixFlatSeven), (2, -1, .twoFour), (-2, -1, .flatSevenFour)]

/-- A move of waiting: one of the rules above, or one of the three jazz moves (as music-conjectures' `JazzRule`). -/
inductive Move
  | base (r : Rule)
  | passingDim | halfStepDom | majorThirdKeys
deriving DecidableEq, Repr

def Move.name : Move → String
  | .base r => r.name | .passingDim => "passing °7" | .halfStepDom => "half-step V7" | .majorThirdKeys => "major-third keys"

/-- The cadential moves: the cadential rules. -/
def Move.cadential : Move → Bool
  | .base r => r.cadential
  | _ => false

/-- The three jazz moves, `d` the root of `y` above the root of `x` (music-conjectures, `JazzRules.jazzRel`): a
    diminished seventh a tritone above a major-like chord, a dominant seventh a half step above a dominant seventh
    (either half step), a major seventh a major third above a major seventh. -/
def jazz (cl : Clock) (d : Int) (y x : Chord) : Option Move :=
  if y.seventh == .dim7 && sameNote cl d tritone && x.majorLike then some .passingDim
  else if y.dominant && x.dominant && (sameNote cl d flatTwo || sameNote cl d chromaticHalfStep) then some .halfStepDom
  else if y.seventh == .maj7 && x.seventh == .maj7 && sameNote cl d majorThird then some .majorThirdKeys
  else none

/-- The rules above and, with `pop`, the pop steps (music-conjectures states these again: `WaitingClock.dep`). -/
def baseDep (cl : Clock) (y x : Chord) (k : Key) (pop : Bool) : Option Rule :=
  let d := y.place - x.place
  let ry := y.place - k.tonic
  let rx := x.place - k.tonic
  if sameNote cl d 0 && y.family == x.family then some .prolongs
  else if sameNote cl d fifth && y.majorLike && y.seventh != .maj7 then some .applied
  else if sameNote cl d fifth && inMode cl y k && inMode cl x k then some .diatonicFifth
  else if sameNote cl d leadingTone && y.family == .dim then some .leadingTone
  else if sameNote cl d fifth && y.family == .min then some .iiV
  else if sameNote cl d flatTwo && y.dominant && x.seventh == .none then some .tritoneSub
  else if sameNote cl rx fifth && x.majorLike && sameNote cl ry fourth then some .ivV
  else if sameNote cl rx fifth && x.majorLike && sameNote cl ry flatSix then some .flatSixV
  else if pop then (popSteps.find? fun (a, b, _) => sameNote cl ry a && sameNote cl rx b).map (·.2.2)
  else none

/-- The rule by which `y` waits for, and is settled by, the later chord `x`: the rules above, the pop steps with
    `pop`, then the jazz moves. -/
def dep (cl : Clock) (y x : Chord) (k : Key) (pop : Bool) : Option Move :=
  ((baseDep cl y x k pop).map .base).orElse fun _ => jazz cl (y.place - x.place) y x

/-! ## The pile -/

/-- One chord read: it takes off the top (the head of the list) every chord it settles, then goes on top. -/
def push (cl : Clock) (k : Key) (pop : Bool) (x : Chord) : List Chord → List Chord
  | [] => [x]
  | y :: rest => if (dep cl y x k pop).isSome then push cl k pop x rest else x :: y :: rest

/-- The pile after each chord, top first. -/
def piles (cl : Clock) (k : Key) (pop : Bool) (cs : List Chord) : List (List Chord) :=
  (cs.foldl (fun (acc : List Chord × List (List Chord)) x =>
    let p := push cl k pop x acc.1
    (p, acc.2 ++ [p])) ([], [])).2

/-- How many chords of a pile (top first) wait: less a tonic at the bottom and one on top. -/
def waiting (cl : Clock) (k : Key) (p : List Chord) : Nat :=
  let bottom := match p.getLast? with
    | some c => if isTonic cl c k then 1 else 0
    | none => 0
  let top := match p with
    | c :: _ :: _ => if isTonic cl c k then 1 else 0
    | _ => 0
  p.length - bottom - top

/-! ## A loop -/

/-- Each chord with the next, the last with the first. -/
def steps (loop : List Chord) : List (Chord × Chord) := loop.zip (loop.drop 1 ++ loop.take 1)

/-- A loop's ring: the rule of each step, or none. -/
def ring (cl : Clock) (k : Key) (pop : Bool) (loop : List Chord) : List (Option Move) :=
  (steps loop).map fun (c, d) => dep cl c d k pop

/-- How strongly a loop leans towards `k`, in half points (the module's heuristic). -/
def homeScore2 (cl : Clock) (k : Key) (pop : Bool) (loop : List Chord) : Int :=
  let stepScore : Chord × Chord → Int := fun (c, d) =>
    (match dep cl c d k pop with
     | some r => if r.cadential && isTonic cl d k then 6 else 2
     | none => 0)
    + (if inMode cl c k then 1 else -2) + (if isTonic cl c k then 1 else 0)
  let seam : Int := match loop.getLast? with
    | some c => if !isTonic cl c k && (dep cl c k.tonicChord k pop).isSome then 2 else 0
    | none => 0
  ((steps loop).map stepScore).foldl (· + ·) 0 + seam - (if k.mode == .major || k.mode == .minor then 0 else 3)

/-- The tonics tried for a loop's home: −7 to 7 places from C. -/
def tonics : List Int := (List.range 15).map fun (i : Nat) => (i : Int) - 7

/-- The key a loop leans towards: the best score over every tonic and mode, ties to the tonic `prefer`, then the
    first found. -/
def home (cl : Clock) (pop : Bool) (prefer : Int) (loop : List Chord) : Key × Int :=
  let keys := tonics.flatMap fun t => modes.map fun m => (⟨t, m⟩ : Key)
  keys.foldl (fun (best : Key × Int) k =>
    let s := homeScore2 cl k pop loop
    if s > best.2 || (s == best.2 && k.tonic == prefer && best.1.tonic != prefer) then (k, s) else best)
    (⟨-7, .lydian⟩, homeScore2 cl ⟨-7, .lydian⟩ pop loop)

/-! ## Endings -/

/-- The ending of a phrase whose last two chords are `a` and `b`. -/
def ending (cl : Clock) (a b : Chord) (k : Key) : Option String :=
  let ra := a.place - k.tonic
  let rb := b.place - k.tonic
  let at_ := sameNote cl
  if at_ rb 0 then
    ([(1, "authentic"), (5, "authentic (vii°)"), (-1, "plagal"), (-2, "♭VII → I"), (-4, "♭VI → I")] : List (Int × String))
      |>.find? (fun (p, _) => at_ ra p) |>.map (·.2)
  else if at_ rb 1 then some (if at_ ra (-4) && a.family == .min then "Phrygian half" else "half")
  else if at_ ra 1 && (at_ rb 3 || at_ rb (-4)) then some "deceptive"
  else if at_ rb (-1) then some "ends on IV"
  else if at_ rb 3 then some "ends on vi"
  else none

/-! ## Names from places -/

/-- A note's name from its place: the letter on the chain F C G D A E B, a ♯ for each seven places past B, a ♭ for
    each seven before F. Depends on the seven letters. -/
def name (p : Int) : String :=
  let k := p + 1
  let letter := "FCGDAEB".toList[(k % 7).toNat]!
  let s := k / 7
  letter.toString ++ (if s > 0 then "".pushn '♯' s.toNat else "".pushn '♭' (-s).toNat)

/-! ## The same in every key -/

def Chord.shift (t : Int) (c : Chord) : Chord := { c with place := c.place + t }
def Key.shift (t : Int) (k : Key) : Key := { k with tonic := k.tonic + t }

private theorem sub_shift (a b t : Int) : a + t - (b + t) = a - b := by omega

/-- Transposing both chords and the key by the same places changes no rule, on every clock and with every fifth. -/
theorem dep_shift (cl : Clock) (y x : Chord) (k : Key) (pop : Bool) (t : Int) :
    dep cl (y.shift t) (x.shift t) (k.shift t) pop = dep cl y x k pop := by
  simp only [dep, baseDep, jazz, inMode, Chord.shift, Key.shift, Chord.majorLike, Chord.dominant, sub_shift]
  rfl

/-- The chord just read is always on top of the pile. -/
theorem push_top (cl : Clock) (k : Key) (pop : Bool) (x : Chord) (p : List Chord) :
    (push cl k pop x p).head? = some x := by
  induction p with
  | nil => rfl
  | cons y rest ih => unfold push; split <;> simp_all

/-! ## On 12, 19 and 31 notes -/

/-- ii⁷ V⁷ I in C: the pile closes on C alone on all three clocks; ii⁷ V⁷ Imaj⁷ as a loop: a diatonic fifth, an
    applied dominant, then a move on. -/
theorem examples :
    clocks.all (fun cl =>
      (piles cl ⟨0, .major⟩ false [⟨0, .maj, .none⟩, ⟨2, .min, .m7⟩, ⟨1, .maj, .dom⟩, ⟨0, .maj, .none⟩]).getLast?
        == some [⟨0, .maj, .none⟩]
      && ring cl ⟨0, .major⟩ false [⟨2, .min, .m7⟩, ⟨1, .maj, .dom⟩, ⟨0, .maj, .maj7⟩]
        == [some (.base .diatonicFifth), some (.base .applied), none]) = true := by decide

/-! ## Jazz forms -/

/-- A note of 12 read as a place on the chain of fifths from C, from ♭II (−5) to ♯IV (6): the spelling a key on C gives
    it (the Python's `place_of`). Depends on there being 12 notes. -/
def placeOf (p : PC) : Int :=
  (((List.range 12).map fun (i : Nat) => (i : Int) - 5).find? fun q => note ⟨12, 7⟩ q == (p.val : Int)).getD 0

/-- A shape of `shapes.py` as a family and a seventh (`waiting.QUALITY`), none for those the rules cannot read. -/
def shapeKind : String → Option (Family × Seventh)
  | "" => some (.maj, .none) | "7" => some (.maj, .dom) | "maj7" => some (.maj, .maj7) | "m" => some (.min, .none)
  | "m7" => some (.min, .m7) | "dim" => some (.dim, .none) | "m7♭5" => some (.dim, .half) | "dim7" => some (.dim, .dim7)
  | _ => none

/-- Chords of 12 notes, distances above C, read as places. -/
def readShaped (cs : List Shapes.Shaped) : List Chord :=
  cs.filterMap fun c => (shapeKind c.2).map fun (f, s) => ⟨placeOf c.1, f, s⟩

/-- A twelve-bar form of the Blues tab on C, bar after bar, then the next chorus's first chord. -/
def chorus (form : String) : List Chord :=
  let cs := readShaped (((Blues.bluesForms.find? (·.1 == form)).map (·.2.flatten)).getD [])
  cs ++ cs.take 1

/-- The pile after the last chord, top first. -/
def lastPile (cl : Clock) (k : Key) (pop : Bool) (cs : List Chord) : Option (List Chord) := (piles cl k pop cs).getLast?

/-- The jazz blues in C closes on 12, 19 and 31 notes with the pop steps, C7 alone left (its F♯°7 settled by the passing
    °7); without them its F7 waits (F7 → C7 is the pop step IV → I). -/
theorem jazz_blues_closes :
    clocks.all (fun cl => lastPile cl ⟨0, .major⟩ true (chorus "Jazz blues") == some [⟨0, .maj, .dom⟩]
      && lastPile cl ⟨0, .major⟩ false (chorus "Jazz blues") == some [⟨0, .maj, .dom⟩, ⟨-1, .maj, .dom⟩]) = true := by
  decide

/-- The descending blues in C, with or without the pop steps, on 12, 19 and 31 notes: its falling dominants settle
    (B♭7 → A7 and A7 → A♭7 by the half-step move, A♭7 → G7 as ♭VI → V), and Bø7 and Am7 wait under Cmaj7 (Bø7 → E7 and Am7 → A♭7 are no rule). -/
theorem bird_blues_waits :
    clocks.all (fun cl => [false, true].all fun pop => lastPile cl ⟨0, .major⟩ pop (chorus "Bird blues") ==
      some [⟨0, .maj, .maj7⟩, ⟨3, .min, .m7⟩, ⟨5, .dim, .half⟩, ⟨0, .maj, .maj7⟩]) = true := by
  decide

/-- The minor blues in C minor closes on its Cm7 with the pop steps, on 12, 19 and 31 notes; without them its Fm7
    waits (Fm7 → Cm7 is the pop step iv → i). No jazz move is used. -/
theorem minor_blues_closes :
    clocks.all (fun cl => lastPile cl ⟨0, .minor⟩ true (chorus "Minor blues") == some [⟨0, .min, .m7⟩]
      && lastPile cl ⟨0, .minor⟩ false (chorus "Minor blues") == some [⟨0, .min, .m7⟩, ⟨-1, .min, .m7⟩]) = true := by
  decide

/-- The Coltrane changes in C (Dm7 E♭7 A♭maj7 B7 Emaj7 G7 Cmaj7), with or without the pop steps: from E♭7 on, the cycle
    closes on 12 notes (A♭maj7 → Emaj7 → Cmaj7, major-third keys) and leaves A♭maj7 waiting on 19 and 31, where
    A♭ → E is a diminished fourth; the opening Dm7 waits on every clock. -/
theorem coltrane_waits :
    [false, true].all (fun pop =>
      lastPile ⟨12, 7⟩ ⟨0, .major⟩ pop (readShaped (Shapes.coltraneCycle 0)) ==
          some [⟨0, .maj, .maj7⟩, ⟨2, .min, .m7⟩]
        && lastPile ⟨12, 7⟩ ⟨0, .major⟩ pop (readShaped (Shapes.coltraneCycle 0) |>.drop 1) == some [⟨0, .maj, .maj7⟩]
        && [(⟨19, 11⟩ : Clock), ⟨31, 18⟩].all fun cl =>
          lastPile cl ⟨0, .major⟩ pop (readShaped (Shapes.coltraneCycle 0)) ==
              some [⟨0, .maj, .maj7⟩, ⟨-4, .maj, .maj7⟩, ⟨2, .min, .m7⟩]
            && lastPile cl ⟨0, .major⟩ pop (readShaped (Shapes.coltraneCycle 0) |>.drop 1) ==
              some [⟨0, .maj, .maj7⟩, ⟨-4, .maj, .maj7⟩]) = true := by
  decide

end Waiting
