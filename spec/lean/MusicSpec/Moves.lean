import MusicSpec.LoopShape

/-!
# Chord moves: the catalogue, the facts of each move, and finding them in a list of chords

The spec of `hearsight/moves.py`. A chord move is two to four chords players have a name for (the
resolution V → I, the two-five-one, the crying turn III7 → vi). Every root and bass is a distance up
from the *major home*, the tonic of the major scale the key's notes belong to (a minor key's relative
major), so the minor two-five-one is viiø → III7 → vi. Each move is written at three levels: with
triads, with sevenths, with colour notes (`Level`).

  family     what a chord does, from its notes above the root, tested in this order: a major third
             (4) with a minor seventh (10) is a dominant, with a sharp fifth (8) and no fifth (7)
             augmented, else major; a minor third (3) with a fifth is minor, with a flat fifth (6)
             half-diminished with a minor seventh and diminished without; no third and a fifth is
             suspended; anything else has none
  pointHolds a voice the ear follows at a junction: a note of the chord before moving a half step
             to a note of the chord after
  fitsAt     a chord of a chart (root, notes above it, bass) fits position `k` of a move when, at
             some level, the move's chord there has the same root and family, and the same bass when
             it names one; an `exact` move needs the same notes instead of the same family
  find       on a list of chords, successive equal ones merged (a held chord), every move that fits
             from each chord, longest first, then in catalogue order, the chart read by three rules (a
             chord held through its colours, a slash chord with no third as a suspended chord on its
             bass, a diminished chord leading up a half step as a dominant without its root: a part of
             this file); told that the key is minor, also from the minor home, where the resolution,
             the two-five-one and the false ending have a form of their own (`findKey`: a part of its own)
  bassRuns   a description, not a move: three chords or more whose basses each step the same way, a half or
             a whole step (`bassRuns`: the last part)

Proved: every point of the catalogue holds at each level (`points_hold`); why a dominant pulls home
(`dominant_leading_note`, `dominant_seventh_falls`); the tritone substitute shares the dominant's two
tense notes (`tritone_substitute`); the root moves of the two-five-one and of the chain of fifths are
all strong (`two_five_one_strong`, `fifths_chain_strong`) and the count of strong and weak root moves
of every move, the same at each level (`strong_weak_counts`); every move is found in its own chords
(`found_in_itself`); the bass steps down is the bass walks down's first two chords with its half step, and
the walk is found before it in its own chords (`bass_step_begins_walk`, `bass_walk_before_step`,
`bass_step_examples`); every quality of the catalogue has a family, the one listed
(`quality_families`); what the reading rules are about on the notes, that holding a chord through its
colours changes nothing in a chart with none, and their examples; that reading a chart in a major key is the
finder as before, and the minor forms' names, chords, points, root moves and examples; for every chart, that
every junction of a bass run steps its way, that runs are maximal and share no junction, that a chart with no two
junctions in a row stepping the same way has none, and their examples (the last part).

What depends on there being 12 notes: the qualities' notes (`Quality.tones`), the distances `family`
tests, the half step of a point, the strong moves (`strong`), the catalogue's degrees, and the facts
about the dominant and the tritone (7, 4, 10, 6), the steps of a bass run (1, 2). Merging held chords, the order of
the moves found, what a move fits and how runs are cut from the junctions' ways (`runsOf`) do not.

Method: every statement is about the finite catalogue (27 moves × 3 levels, and 3 minor forms) or the 12
notes, proved by `decide`, but `hold_changes_nothing`, proved for every chart by induction, and
`find_key_major` and `findWith_in_catalogue`, for every chart by definition, and the theorems on bass runs, for
every chart by induction on the junctions. Limit: `find` is a
program on lists of any length; its table is a comparison with the Python on the catalogue's own chords
and on lists drawn by a fixed rule (`Tables.lean`), not on all lists. The names of chords and numerals, the reading
of chord names and every word the finder says (the plain words of a junction no move covers, and a bass run's) are
Python only.
-/

namespace Moves

/-! ## Qualities and families -/

/-- The chord qualities of the catalogue (the Python's names: `Quality.name`), two more the tendency tones read
    (`aug`, `dom7s5`: a raised fifth), and the dominant with a lowered fifth charts write (`dom7b5`). -/
inductive Quality
  | maj | min | dim | dom7 | maj7 | m7 | m7b5 | dim7 | m6 | dom9 | dom13 | maj9 | m9 | sus4 | dom7sus4
  | dom7b9 | mMaj7 | aug | dom7s5 | dom7b5
  deriving DecidableEq, Repr

/-- The qualities the catalogue uses. -/
def Quality.all : List Quality :=
  [.maj, .min, .dim, .dom7, .maj7, .m7, .m7b5, .dim7, .m6, .dom9, .dom13, .maj9, .m9, .sus4, .dom7sus4, .dom7b9, .mMaj7]

/-- The catalogue's qualities and the three more: every quality. -/
def Quality.every : List Quality := Quality.all ++ [.aug, .dom7s5, .dom7b5]

def Quality.name : Quality → String
  | .maj => "" | .min => "m" | .dim => "dim" | .dom7 => "7" | .maj7 => "maj7" | .m7 => "m7" | .m7b5 => "m7♭5"
  | .dim7 => "dim7" | .m6 => "m6" | .dom9 => "9" | .dom13 => "13" | .maj9 => "maj9" | .m9 => "m9"
  | .sus4 => "sus4" | .dom7sus4 => "7sus4" | .dom7b9 => "7♭9" | .mMaj7 => "m(maj7)" | .aug => "aug" | .dom7s5 => "7♯5"
  | .dom7b5 => "7♭5"

/-- On 12 notes: a quality's notes above its root, in the Python's order (`pitch.CHORDS`, `pitch.EXTENDED`,
    `moves.QUALITY_TONES`). -/
def Quality.tones : Quality → List PC
  | .maj => [0, 4, 7] | .min => [0, 3, 7] | .dim => [0, 3, 6] | .dom7 => [0, 4, 7, 10] | .maj7 => [0, 4, 7, 11]
  | .m7 => [0, 3, 7, 10] | .m7b5 => [0, 3, 6, 10] | .dim7 => [0, 3, 6, 9] | .m6 => [0, 3, 7, 9]
  | .dom9 => [0, 2, 4, 7, 10] | .dom13 => [0, 4, 7, 9, 10] | .maj9 => [0, 2, 4, 7, 11] | .m9 => [0, 2, 3, 7, 10]
  | .sus4 => [0, 5, 7] | .dom7sus4 => [0, 5, 7, 10] | .dom7b9 => [0, 4, 7, 10, 1] | .mMaj7 => [0, 3, 7, 11]
  | .aug => [0, 4, 8] | .dom7s5 => [0, 4, 8, 10] | .dom7b5 => [0, 4, 6, 10]

/-- What a chord does. -/
inductive Family | major | dominant | minor | halfDiminished | diminished | augmented | suspended
  deriving DecidableEq, Repr

def Family.name : Family → String
  | .major => "major" | .dominant => "dominant" | .minor => "minor" | .halfDiminished => "half-diminished"
  | .diminished => "diminished" | .augmented => "augmented" | .suspended => "suspended"

/-- On 12 notes: a chord's family from its notes above the root, by the tests in the order of the file's
    text; none for a set no test takes (a bass alone, a minor third with no fifth). -/
def family (t : List PC) : Option Family :=
  if t.contains 4 then
    some (if t.contains 10 then .dominant else if t.contains 8 && !t.contains 7 then .augmented else .major)
  else if t.contains 3 then
    if t.contains 7 then some .minor
    else if t.contains 6 then some (if t.contains 10 then .halfDiminished else .diminished)
    else none
  else if t.contains 7 then some .suspended
  else none

/-- Every quality of the catalogue has a family, and these are they: C7♭9 is a dominant, Cm(maj7) minor,
    C7sus4 suspended. -/
theorem quality_families :
    Quality.all.map (fun q => family q.tones) =
      [some .major, some .minor, some .diminished, some .dominant, some .major, some .minor, some .halfDiminished,
       some .diminished, some .minor, some .dominant, some .dominant, some .major, some .minor, some .suspended,
       some .suspended, some .dominant, some .minor] := by decide

/-- `family` sees a chord only through its thirds (3, 4), its fifths (6, 7, 8) and its minor seventh (10):
    two sets of notes that agree on those have the same family (C, Cmaj9 and C6/9 are major). -/
theorem family_sees_six_notes (s t : List PC)
    (h : ∀ x ∈ ([3, 4, 6, 7, 8, 10] : List PC), s.contains x = t.contains x) : family s = family t := by
  have h3 := h 3 (by decide)
  have h4 := h 4 (by decide)
  have h6 := h 6 (by decide)
  have h7 := h 7 (by decide)
  have h8 := h 8 (by decide)
  have h10 := h 10 (by decide)
  simp only [family, h3, h4, h6, h7, h8, h10]

/-! ## The catalogue -/

/-- A chord of a move: root and bass up from the major home (no bass: the root). -/
structure MoveChord where
  root : PC
  quality : Quality
  bass : Option PC := none
  deriving DecidableEq, Repr

/-- At junction `junction` (0 between chords 0 and 1) the note `start` moves a half step to `stop`. -/
structure Point where
  junction : Nat
  start : PC
  stop : PC
  deriving DecidableEq, Repr

inductive Level | tri | sev | col
  deriving DecidableEq, Repr

def Level.name : Level → String
  | .tri => "tri" | .sev => "sev" | .col => "col"

def levels : List Level := [.tri, .sev, .col]

structure Move where
  id : String
  name : String
  jp : String
  group : String
  say : String
  tri : List MoveChord
  sev : List MoveChord
  col : List MoveChord
  points : List Point
  exact : Bool := false

def Move.at (m : Move) : Level → List MoveChord
  | .tri => m.tri | .sev => m.sev | .col => m.col

/-- A move from its roots and basses, the same at the three levels, and each chord's three qualities. -/
def mk (id name jp group say : String) (roots : List (PC × Option PC)) (qs : List (Quality × Quality × Quality))
    (points : List Point) (exact : Bool := false) : Move :=
  let level (f : Quality × Quality × Quality → Quality) : List MoveChord :=
    (roots.zip qs).map fun ((r, b), q) => { root := r, quality := f q, bass := b }
  { id, name, jp, group, say, tri := level (·.1), sev := level (·.2.1), col := level (·.2.2), points, exact }

def pt (j : Nat) (s e : PC) : Point := ⟨j, s, e⟩

open Quality in
def tonic : Quality × Quality × Quality := (maj, maj7, maj9)
open Quality in
def dominant : Quality × Quality × Quality := (maj, dom7, dom9)
open Quality in
def minorChord : Quality × Quality × Quality := (min, m7, m9)

def comingHome := "Coming home"
def secondary := "A dominant for another chord"
def colour := "Colour on the spot"
def bassLines := "Bass lines and passing chords"
def chains := "Famous chains"

def groups : List String := [comingHome, secondary, colour, bassLines, chains]

def resolution := mk "resolution" "The resolution" "ドミナントモーション" comingHome
  "The tense chord leans on home and falls into it: the ear hears “done”."
  [(7, none), (0, none)] [dominant, tonic] [pt 0 11 0]
def twoFiveOne := mk "two-five-one" "Two-five-one" "ツーファイブワン" comingHome
  "One more strong step before home: two pulls in a row make the arrival feel earned."
  [(2, none), (7, none), (0, none)] [minorChord, (.maj, .dom7, .dom13), tonic] [pt 1 11 0]
def amen := mk "amen" "The amen" "アーメン終止" comingHome "Home from the other side: no leading note, a soft settling."
  [(5, none), (0, none)] [tonic, tonic] [pt 0 5 4]
def falseEnding := mk "false-ending" "The false ending" "偽終止" comingHome
  "The dominant promises home and lands next door, on its sad neighbour."
  [(7, none), (9, none)] [dominant, minorChord] [pt 0 11 0]
def noThird : Move :=
  { id := "no-third", name := "Dominant with no third", jp := "", group := comingHome,
    say := "The dominant without its leading note: a soft, open pull home instead of a sharp one.",
    tri := [⟨5, .maj, some 7⟩, ⟨0, .maj, none⟩], sev := [⟨2, .m7, some 7⟩, ⟨0, .maj7, none⟩],
    col := [⟨5, .maj7, some 7⟩, ⟨0, .maj9, none⟩], points := [] }
def susRelease := mk "sus-release" "Held, then let go" "サスフォー" comingHome
  "The dominant holds back its third, then lets it fall into place."
  [(7, none), (7, none)] [(.sus4, .dom7sus4, .dom7sus4), dominant] [pt 0 0 11]
def tritoneSub := mk "tritone-sub" "The tritone substitution" "裏コード" comingHome
  "The dominant's stand-in from a tritone away: the same two tense notes, over a bass that slides a half step down into home."
  [(1, none), (0, none)] [(.dom7, .dom7, .dom9), tonic] [pt 0 1 0]
def backDoor := mk "back-door" "The back door" "" comingHome
  "Home reached from a whole step below, through chords borrowed from minor: warm instead of sharp."
  [(5, none), (10, none), (0, none)] [minorChord, dominant, tonic] [pt 1 5 4]
def aeolianCadence := mk "aeolian-cadence" "The aeolian cadence" "" comingHome
  "Two major chords borrowed from minor step up into a major home, its form with a Picardy third: a bright, heroic arrival."
  [(8, none), (10, none), (0, none)] [(.maj, .maj7, .maj7), dominant, tonic] [pt 1 5 4]
def crying := mk "crying" "The crying turn" "泣きの進行" secondary
  "A major chord from outside the key, whose raised note climbs a half step into the minor chord: a sudden, tearful lift."
  [(4, none), (9, none)] [(.maj, .dom7, .dom7b9), minorChord] [pt 0 8 9]
def twoFiveVi := mk "two-five-vi" "Two-five into vi" "" secondary
  "The crying turn with its own run-up: the two-five-one of the minor key."
  [(11, none), (4, none), (9, none)] [(.dim, .m7b5, .m7b5), (.maj, .dom7, .dom7b9), minorChord] [pt 1 8 9]
def homeDominant := mk "home-dominant" "Home turns dominant" "" secondary
  "Home takes a lowered seventh and turns restless: now it leans into IV."
  [(0, none), (5, none)] [(.dom7, .dom7, .dom9), tonic] [pt 0 10 9]
def twoFiveIv := mk "two-five-iv" "Two-five into IV" "" secondary
  "Home borrows a seventh and becomes a dominant: the music tips forward into IV instead of resting."
  [(7, none), (0, none), (5, none)] [minorChord, dominant, tonic] [pt 1 4 5]
def dominantsDominant := mk "dominants-dominant" "The dominant's dominant" "ドッペルドミナント" secondary
  "A dominant aimed at the dominant: the pull home gets a pull of its own."
  [(2, none), (7, none)] [dominant, dominant] [pt 0 6 7]
def dominantOfIi := mk "dominant-of-ii" "A dominant for ii" "" secondary
  "The vi chord turns major and pushes into ii: a lift where the ear expected calm."
  [(9, none), (2, none)] [(.maj, .dom7, .dom7b9), minorChord] [pt 0 1 2]
def majorMinor := mk "major-minor" "Major turns minor" "" colour
  "Same root, one note sinks a half step: bright turns soft without going anywhere."
  [(2, none), (2, none)] [dominant, minorChord] [pt 0 6 5]
def minorFourth := mk "minor-fourth" "The minor fourth" "サブドミナントマイナー" colour
  "IV darkens to minor; its lowered note sinks a half step into home: bittersweet."
  [(5, none), (5, none), (0, none)] [tonic, (.min, .m6, .m6), tonic] [pt 1 8 7]
def cliche := mk "cliche" "The line inside the chord" "クリシェ" colour
  "The chord stands still while one inner note walks down by half steps."
  [(9, none), (9, none), (9, none), (9, none)]
  [(.min, .min, .min), (.mMaj7, .mMaj7, .mMaj7), (.m7, .m7, .m7), (.m6, .m6, .m6)]
  [pt 0 9 8, pt 1 8 7, pt 2 7 6] (exact := true)
def bassWalks := mk "bass-walks" "The bass walks down" "オンコード" bassLines
  "The bass slides down the scale while the notes above barely move: one smooth singing line."
  [(0, none), (7, some 11), (9, none)] [tonic, dominant, minorChord] [pt 0 0 11]
def passingDim := mk "passing-dim" "The passing diminished" "パッシングディミニッシュ" bassLines
  "A tense chord squeezed between two neighbours: the bass climbs by half steps."
  [(0, none), (1, none), (2, none)] [tonic, (.dim, .dim7, .dim7), minorChord] [pt 0 0 1, pt 1 1 2]
def slideDown := mk "slide-down" "The half-step slide" "" bassLines
  "The whole chord sinks by half steps: everything moves together, nothing resolves."
  [(9, none), (8, none), (7, none)] [minorChord, minorChord, minorChord] [pt 0 9 8, pt 1 8 7]
def twoOfUs := mk "two-of-us" "Just the Two of Us" "丸サ進行" chains
  "IV slips down a half step to a dominant that crowns the minor chord: smooth, wistful, urban."
  [(5, none), (4, none), (9, none)] [tonic, (.maj, .dom7, .dom7b9), minorChord] [pt 0 5 4, pt 1 8 9]
def royalRoad := mk "royal-road" "The royal road" "王道進行" chains
  "Up a step, a drop that dodges home, then a fall of a fifth: J-pop's favourite four chords."
  [(5, none), (7, none), (4, none), (9, none)] [tonic, dominant, (.min, .m7, .m7), minorChord] [pt 2 11 0]
def komuro := mk "komuro" "The Komuro progression" "小室進行" chains
  "Start sad, end home: the minor chord opens the door and the resolution closes it."
  [(9, none), (5, none), (7, none), (0, none)] [minorChord, tonic, dominant, tonic] [pt 2 11 0]
def andalusian := mk "andalusian" "The Andalusian descent" "" chains
  "Four steps down the scale to a major chord that begs to climb back."
  [(9, none), (7, none), (5, none), (4, none)] [minorChord, dominant, tonic, (.maj, .dom7, .dom7b9)]
  [pt 2 5 4, pt 2 9 8]
def fifthsChain := mk "fifths-chain" "The chain of fifths" "" chains
  "Every root falls a fifth: three strong moves in a row, each chord the target of the last."
  [(9, none), (2, none), (7, none), (0, none)] [minorChord, minorChord, (.maj, .dom7, .dom13), tonic] [pt 2 11 0]

/-- Added after the others, kept last (the Python's order): the bass walks down's first two chords. -/
def bassStep := mk "bass-step" "The bass steps down" "" bassLines
  "Home's bass slips a half step down under the dominant: the leading note sings in the bass, and a line begins, wherever it goes next."
  [(0, none), (7, some 11)] [tonic, dominant] [pt 0 0 11]

/-- The catalogue, in the Python's order (`moves.CATALOGUE`). -/
def catalogue : List Move :=
  [resolution, twoFiveOne, amen, falseEnding, noThird, susRelease, tritoneSub, backDoor, aeolianCadence, crying, twoFiveVi,
   homeDominant, twoFiveIv, dominantsDominant, dominantOfIi, majorMinor, minorFourth, cliche, bassWalks, passingDim,
   slideDown, twoOfUs, royalRoad, komuro, andalusian, fifthsChain, bassStep]

/-! ## The facts of a move -/

/-- Whether `x` is a note of the chord: one of its tones or its bass. -/
def MoveChord.has (c : MoveChord) (x : PC) : Bool := c.quality.tones.any (fun i => c.root + i == x) || c.bass == some x

/-- The point's start is a note of the chord before its junction, its end a note of the chord after, a half
    step away (up or down). -/
def pointHolds (m : Move) (l : Level) (p : Point) : Bool :=
  match (m.at l)[p.junction]?, (m.at l)[p.junction + 1]? with
  | some a, some b => a.has p.start && b.has p.stop && (p.stop - p.start == 1 || p.start - p.stop == 1)
  | _, _ => false

/-- Every point of every move holds with triads, with sevenths and with colour notes. -/
theorem points_hold : catalogue.all (fun m => levels.all fun l => m.points.all (pointHolds m l)) = true := by decide

/-- For every note x: the major third of the chord a fifth above x is a half step below x. The dominant
    holds the leading note, which climbs into home. -/
theorem dominant_leading_note : ∀ x : PC, (x + 7) + 4 + 1 = x := by decide

/-- For every note x: the minor seventh of the chord a fifth above x is a half step above the major third
    of the chord on x, and a whole step above its minor third: the dominant's seventh falls into home's
    third, major or minor. -/
theorem dominant_seventh_falls : ∀ x : PC, (x + 7) + 10 = x + 4 + 1 ∧ (x + 7) + 10 = x + 3 + 2 := by decide

/-- The tritone substitute: the dominant seventh chord a tritone away from one on r has as third and minor
    seventh that chord's minor seventh and third (G7 and D♭7 share F and B). -/
theorem tritone_substitute : ∀ r : PC,
    (Quality.dom7.tones.map (r + 6 + ·)).contains (r + 10) ∧ (Quality.dom7.tones.map (r + 6 + ·)).contains (r + 4) ∧
      (r + 6) + 4 = r + 10 ∧ (r + 6) + 10 = r + 4 := by decide

/-- At each junction, the distance up from one root to the next and whether the move is strong. -/
def rootMoves (m : Move) (l : Level) : List (PC × Bool) :=
  let rs := (m.at l).map (·.root)
  (rs.zip rs.tail).map fun (a, b) => (b - a, strong a b)

/-- The number of strong and of weak root moves. -/
def strongWeak (m : Move) (l : Level) : Nat × Nat :=
  ((rootMoves m l).countP (·.2), (rootMoves m l).countP (!·.2))

theorem two_five_one_strong : levels.all (fun l => (rootMoves twoFiveOne l).all (·.2)) = true := by decide
theorem fifths_chain_strong : levels.all (fun l => (rootMoves fifthsChain l).all (·.2)) = true := by decide

/-- The strong and weak root moves of each move, in catalogue order, the same at the three levels: a held
    chord (Held, then let go; Major turns minor; the line inside the chord) moves weakly, the royal road and
    the Komuro progression dodge once by a third, the chains of fifths and the Andalusian descent never. -/
theorem strong_weak_counts :
    catalogue.map (fun m => levels.map (strongWeak m)) =
      ([(1, 0), (2, 0), (1, 0), (1, 0), (1, 0), (0, 1), (1, 0), (2, 0), (2, 0), (1, 0), (2, 0), (1, 0), (2, 0), (1, 0),
        (1, 0), (0, 1), (1, 1), (0, 3), (2, 0), (2, 0), (2, 0), (2, 0), (2, 1), (2, 1), (3, 0), (3, 0), (1, 0)] : List (Nat × Nat)).map
        fun c => [c, c, c] := by decide

/-! ## Fitting and finding -/

/-- A chord of a chart, up from the major home: its root, its notes above the root, its bass (the root when
    none is written). -/
abbrev Seen := PC × List PC × PC

/-- Two lists hold the same notes. -/
def sameSet (a b : List PC) : Bool := a.all b.contains && b.all a.contains

/-- A chart chord fits position `k` of a move when, at some level, the move's chord there has the same root, the
    same bass if it names one, and the same family (the same notes, for an exact move). -/
def fitsAt (m : Move) (k : Nat) (s : Seen) : Bool :=
  levels.any fun l => match (m.at l)[k]? with
    | some c => c.root == s.1 && (match c.bass with | none => true | some b => b == s.2.2) &&
        (if m.exact then sameSet c.quality.tones s.2.1 else family c.quality.tones == family s.2.1)
    | none => false

/-- The same chord: root, notes and bass. -/
def sameChord (a b : Seen) : Bool := a.1 == b.1 && sameSet a.2.1 b.2.1 && a.2.2 == b.2.2

/-- Successive equal chords as one: a chord held. -/
def mergeHeld : List Seen → List Seen
  | a :: b :: rest => if sameChord a b then mergeHeld (b :: rest) else a :: mergeHeld (b :: rest)
  | l => l

/-- The move fits the chords from `start`. -/
def fitsFrom (m : Move) (cs : List Seen) (start : Nat) : Bool :=
  start + m.tri.length ≤ cs.length &&
    (List.range m.tri.length).all fun k => match cs[start + k]? with
      | some s => fitsAt m k s
      | none => false

/-- The catalogue longest first, in catalogue order within a length. -/
def longestFirst : List Move := [4, 3, 2].flatMap fun n => catalogue.filter (·.tri.length == n)

/-- A move's chords at a level, as a chart writes them. -/
def chartOf (cs : List MoveChord) : List Seen := cs.map fun c => (c.root, c.quality.tones, c.bass.getD c.root)

/-- Every move is found in its own chords at each level, from the first. -/
theorem found_in_itself :
    catalogue.all (fun m => levels.all fun l => fitsFrom m (mergeHeld (chartOf (m.at l))) 0) = true := by decide

/-- The bass steps down (I → V/7) is the bass walks down's (I → V/7 → vi) first two chords at every level, with the
    same half step, home's root falling to the leading note in the bass: the walk is its longer form, and nothing
    the walk promises changed when the step was added. -/
theorem bass_step_begins_walk :
    levels.all (fun l => bassStep.at l == (bassWalks.at l).take 2) = true ∧ bassStep.points = bassWalks.points := by
  decide

/-- The catalogue holds moves of two to four chords, each written with as many chords at the three levels. -/
theorem move_lengths :
    catalogue.all (fun m => 2 ≤ m.tri.length && m.tri.length ≤ 4 && m.sev.length == m.tri.length &&
      m.col.length == m.tri.length) = true := by decide

/-! ## Reading a chart: three rules

Rules of reading the chords of a chart, on the finder's side: they add no move and change none. Each chord has
its own reading (root, family, bass) and may have more; every move but an exact one fits a reading.

  rule 1  a chord held while its colour changes is one chord: the chords after one that can be heard as it is
          (the same root, family and bass) hold it (`held`): C7♯9 C7♭9 Fm7 is a dominant on C going to F minor.
          An exact move (the line inside the chord) still sees each chord
  rule 2  a major chord over the note a whole step above its root (F/G), or a minor seventh or half-diminished
          chord over the note a fourth above its root (Dm7/G, Dm7♭5/G), also reads as a suspended chord on its bass
          (`suspendedOnBass`); a suspended chord fits where a move asks for a dominant on its root, unless the move
          has the same root next to it (`fitsReading`)
  rule 3  a diminished triad or seventh chord a half step under the root of the next chord of another root also
          reads as the dominant a major third below its root, over the same bass (`rootlessDominant`): E° → Fm is
          C7/E → Fm

Proved: what each rule is about on the notes, for every root (`diminished_is_rootless`,
`slash_holds_fourth_and_seventh`); that holding changes nothing in a chart where no chord shares a reading
with the next (`hold_changes_nothing`, for every chart); the examples (`reading_examples`). On 12 notes: the
distances of the rules (2, 5, 4, 1). Holding is not.
-/

/-- One way to hear a chord of a chart, for every move but an exact one: root, family, bass. -/
abbrev Reading := PC × Family × PC

/-- On 12 notes: rule 2, a slash chord with no third, a suspended chord on its bass. -/
def suspendedOnBass (s : Seen) : Option Reading :=
  let step := s.2.2 - s.1
  match family s.2.1 with
  | some .major => if step == 2 then some (s.2.2, .suspended, s.2.2) else none
  | some .minor => if s.2.1.contains 10 && step == 5 then some (s.2.2, .suspended, s.2.2) else none
  | some .halfDiminished => if step == 5 then some (s.2.2, .suspended, s.2.2) else none
  | _ => none

/-- On 12 notes: rule 3, a diminished chord leading up a half step (to `next`) is the dominant a major third below
    its root, without that root, over the same bass. -/
def rootlessDominant (s : Seen) (next : Option PC) : Option Reading :=
  if family s.2.1 == some .diminished && next == some (s.1 + 1) then some (s.1 - 4, .dominant, s.2.2) else none

/-- The root of the first chord with another root than `r`. -/
def nextRoot (r : PC) : List Seen → Option PC
  | [] => none
  | s :: rest => if s.1 == r then nextRoot r rest else some s.1

/-- Each chord's readings: its own (none for a chord with no family), then rule 2's and rule 3's. -/
def readingsOf : List Seen → List (List Reading)
  | [] => []
  | s :: rest =>
    ((family s.2.1).toList.map (fun f => (s.1, f, s.2.2)) ++ (suspendedOnBass s).toList ++
      (rootlessDominant s (nextRoot s.1 rest)).toList) :: readingsOf rest

/-- Rule 1: how many of the chords after one heard as `r` can be heard as `r` too, and so hold it. -/
def held (r : Reading) : List (List Reading) → Nat
  | rs :: rest => if rs.contains r then held r rest + 1 else 0
  | [] => 0

/-- Whether the move's chord `k` has a neighbour in the move on the same root (Held, then let go; Major turns
    minor), where the change of the third is the move. -/
def holdsRoot (cs : List MoveChord) (k : Nat) : Bool :=
  let same (i : Nat) : Bool := match cs[i]?, cs[i + 1]? with
    | some a, some b => a.root == b.root
    | _, _ => false
  same k || (k != 0 && same (k - 1))

/-- `fitsAt` on a reading, for a move that is not exact; and a suspended chord fits where the move asks for a
    dominant on its root, unless `holdsRoot`. -/
def fitsReading (m : Move) (k : Nat) (r : Reading) : Bool :=
  levels.any fun l => match (m.at l)[k]? with
    | some c => c.root == r.1 && (match c.bass with | none => true | some b => b == r.2.2) &&
        (family c.quality.tones == some r.2.1 ||
          (r.2.1 == .suspended && family c.quality.tones == some .dominant && !holdsRoot (m.at l) k))
    | none => false

/-- The number of chords that the move's chords `ks` cover from the first of the list, or none: each chord by the
    first of its readings that fits and leads to a fit, with the chords that hold it when `hold`. -/
def run (m : Move) (hold : Bool) : List Nat → List (List Reading) → Option Nat
  | [], _ => some 0
  | _ :: _, [] => none
  | k :: ks, rs :: rest => rs.findSome? fun r =>
      if fitsReading m k r then
        let a := if hold then held r rest else 0
        (run m hold ks (rest.drop a)).map (· + 1 + a)
      else none

/-- Each chord's readings with those of the chord before it (`[]` for the first) and the chords from it on. -/
def withPrev : List Reading → List (List Reading) → List (List Reading × List (List Reading))
  | _, [] => []
  | prev, rs :: rest => (prev, rs :: rest) :: withPrev rs rest

/-- A chord's readings that the chord before it has not, when holding: a move is not looked for from a chord by a
    reading of the chord before it (it was found from there, holding this one). -/
def fresh (hold : Bool) (prev rs : List Reading) : List Reading :=
  if hold then rs.filter (fun r => !prev.contains r) else rs

/-- Every move found, as (id, start, chords covered) on the chords once merged, with or without holding a chord
    through its colours: by start, longest first, then in catalogue order. An exact move is looked for as by
    `fitsFrom`, the others by `run` on the readings. -/
def findWith (hold : Bool) (cs : List Seen) : List (String × Nat × Nat) :=
  let merged := mergeHeld cs
  ((List.range merged.length).zip (withPrev [] (readingsOf merged))).flatMap fun (s, prev, here) =>
    longestFirst.filterMap fun m =>
      if m.exact then (if fitsFrom m merged s then some (m.id, s, m.tri.length) else none)
      else match here with
        | [] => none
        | rs :: rest => (run m hold (List.range m.tri.length) (fresh hold prev rs :: rest)).map fun n => (m.id, s, n)

/-- Every move found in a chart read by the three rules, as (id, start, chords covered) on the chords once
    merged: by start, longest first, then in catalogue order. -/
def find (cs : List Seen) : List (String × Nat × Nat) := findWith true cs

/-- No chord shares a reading with the chord after it: nothing is held. -/
def noHeld : List (List Reading) → Bool
  | a :: b :: rest => !(a.any b.contains) && noHeld (b :: rest)
  | _ => true

/-- Rule 3 on the notes, for every root: a diminished triad is the dominant seventh chord a major third below
    without its root (E G B♭ is C7 without C), a diminished seventh chord its ♭9 without it (E G B♭ D♭, C7♭9). -/
theorem diminished_is_rootless : ∀ x : PC,
    sameSet (Quality.dim.tones.map (x + 4 + ·)) ((Quality.dom7.tones.map (x + ·)).filter (· != x)) = true ∧
      sameSet (Quality.dim7.tones.map (x + 4 + ·)) ((Quality.dom7b9.tones.map (x + ·)).filter (· != x)) = true := by
  decide

/-- Rule 2 on the notes, for every bass b: a major chord on the note a whole step below b, and a minor seventh or
    half-diminished chord on the note a fourth below b, hold the fourth (5) and the minor seventh (10) of b and not
    its third, minor (3) or major (4): F/G, Dm7/G, Dm7♭5/G hold C and F, not B♭ nor B. -/
theorem slash_holds_fourth_and_seventh : ∀ b : PC,
    [(b - 2, Quality.maj), (b - 5, Quality.m7), (b - 5, Quality.m7b5)].all (fun (r, q) =>
      let ns := q.tones.map (r + ·)
      ns.contains (b + 5) && ns.contains (b + 10) && !ns.contains (b + 3) && !ns.contains (b + 4)) = true := by
  decide

/-- The examples of the rules, in C (home 0): Fmaj7 E7♯9 E7♭9 Am7 is Just the Two of Us over four chords and
    G7 G7♭9 C the resolution over three (rule 1); Gm7 Gm7/C Fmaj7 is the two-five into IV and Dm7/G C the
    resolution (rule 2); G♯° Am is the crying turn (rule 3); B° Am, a diminished chord going down, is nothing. -/
theorem reading_examples :
    (find [(5, Quality.maj7.tones, 5), (4, [0, 4, 7, 10, 3], 4), (4, Quality.dom7b9.tones, 4), (9, Quality.m7.tones, 9)]
      ).contains ("two-of-us", 0, 4) = true ∧
    find [(7, Quality.dom7.tones, 7), (7, Quality.dom7b9.tones, 7), (0, Quality.maj.tones, 0)] = [("resolution", 0, 3)] ∧
    (find [(7, Quality.m7.tones, 7), (7, Quality.m7.tones, 0), (5, Quality.maj7.tones, 5)]).contains
      ("two-five-iv", 0, 3) = true ∧
    (find [(2, Quality.m7.tones, 7), (0, Quality.maj.tones, 0)]).contains ("resolution", 0, 2) = true ∧
    find [(8, Quality.dim.tones, 8), (9, Quality.min.tones, 9)] = [("crying", 0, 2)] ∧
    find [(11, Quality.dim.tones, 11), (9, Quality.min.tones, 9)] = [] := by decide

/-- In the walk's own chords, at every level, the walk is found first and the step after it, from the same chord: the
    longer move labels the junction they share. -/
theorem bass_walk_before_step :
    levels.all (fun l => (find (chartOf (bassWalks.at l))).take 2 == [("bass-walks", 0, 3), ("bass-step", 0, 2)]) = true := by
  decide

/-- In C: where the bass steps down from home and goes elsewhere (C G/B E7) the step is found and the walk is not;
    where it does not step down (C G Am, G in root position) neither; a diminished chord leading up to home (C B° C)
    is G7 over B (rule 3), so the bass steps down there too. -/
theorem bass_step_examples :
    find [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (4, Quality.dom7.tones, 4)] = [("bass-step", 0, 2)] ∧
    (find [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 7), (9, Quality.min.tones, 9)]).all
      (fun f => f.1 != "bass-step" && f.1 != "bass-walks") = true ∧
    (find [(0, Quality.maj.tones, 0), (11, Quality.dim.tones, 11), (0, Quality.maj.tones, 0)]).contains
      ("bass-step", 0, 2) = true := by decide

/-- `findSome?` gives the same answer for two functions that agree on the list. -/
theorem findSome?_congr {α β : Type} (f g : α → Option β) :
    ∀ l : List α, (∀ x ∈ l, f x = g x) → l.findSome? f = l.findSome? g
  | [], _ => rfl
  | x :: xs, h => by
    have hx := h x (List.mem_cons_self ..)
    have hxs := findSome?_congr f g xs fun y hy => h y (List.mem_cons_of_mem _ hy)
    simp only [List.findSome?_cons, hx, hxs]

/-- `flatMap` gives the same list for two functions that agree on the list. -/
theorem flatMap_congr {α β : Type} (f g : α → List β) :
    ∀ l : List α, (∀ x ∈ l, f x = g x) → l.flatMap f = l.flatMap g
  | [], _ => rfl
  | x :: xs, h => by
    simp only [List.flatMap_cons, h x (List.mem_cons_self ..),
      flatMap_congr f g xs fun y hy => h y (List.mem_cons_of_mem _ hy)]

/-- With no chord held, holding changes nothing in the search of one move from one chord. -/
theorem run_hold_none (m : Move) :
    ∀ (ks : List Nat) (l : List (List Reading)), noHeld l = true → run m true ks l = run m false ks l
  | [], _, _ => by simp [run]
  | _ :: _, [], _ => by simp [run]
  | k :: ks, rs :: rest, h => by
    simp only [run]
    apply findSome?_congr
    intro r hr
    have hrest : noHeld rest = true := by
      cases rest with
      | nil => rfl
      | cons b more => simp [noHeld] at h; exact h.2
    have h0 : held r rest = 0 := by
      cases rest with
      | nil => rfl
      | cons b more =>
        simp only [noHeld, Bool.and_eq_true, Bool.not_eq_true'] at h
        have hb : b.contains r = false := by
          cases hc : b.contains r with
          | false => rfl
          | true => exact absurd (List.any_eq_true.mpr ⟨r, hr, hc⟩) (by simp [h.1])
        simp only [held, hb, Bool.false_eq_true, ↓reduceIte]
    simp [h0, run_hold_none m ks rest hrest]

/-- Along `withPrev`, each chord's readings and those before it hold nothing. -/
theorem withPrev_noHeld :
    ∀ (prev : List Reading) (l : List (List Reading)), noHeld (prev :: l) = true →
      ∀ p ∈ withPrev prev l, noHeld (p.1 :: p.2) = true
  | _, [], _, _, hp => by simp [withPrev] at hp
  | prev, rs :: rest, h, p, hp => by
    simp only [withPrev, List.mem_cons] at hp
    rcases hp with hp | hp
    · subst hp; exact h
    · exact withPrev_noHeld rs rest (by simp [noHeld] at h; exact h.2) p hp

/-- Holding a chord through its colours changes nothing in a chart where no chord shares a reading with the chord
    after it: the chart is read as without it, for every chart. -/
theorem hold_changes_nothing (cs : List Seen) (h : noHeld (readingsOf (mergeHeld cs)) = true) :
    find cs = findWith false cs := by
  simp only [find, findWith]
  apply flatMap_congr
  intro x hx
  obtain ⟨s, prev, here⟩ := x
  have h0 : noHeld ([] :: readingsOf (mergeHeld cs)) = true := by
    cases hc : readingsOf (mergeHeld cs) with
    | nil => rfl
    | cons a more => rw [hc] at h; simp [noHeld, h]
  have hp := withPrev_noHeld [] _ h0 (prev, here) (List.of_mem_zip hx).2
  congr 1
  funext m
  split
  · rfl
  · cases here with
    | nil => rfl
    | cons rs rest =>
      simp only [noHeld, Bool.and_eq_true, Bool.not_eq_true'] at hp
      have hf : fresh true prev rs = rs := by
        simp only [fresh, ite_true]
        apply List.filter_eq_self.mpr
        intro r hr
        cases hc : prev.contains r with
        | false => rfl
        | true =>
          have : prev.any rs.contains = true :=
            List.any_eq_true.mpr ⟨r, List.mem_of_elem_eq_true hc, List.elem_eq_true_of_mem hr⟩
          rw [hp.1] at this; contradiction
      have hf' : fresh false prev rs = rs := rfl
      show Option.map _ (run m true _ (fresh true prev rs :: rest)) =
        Option.map _ (run m false _ (fresh false prev rs :: rest))
      rw [hf, hf', run_hold_none m _ _ hp.2]

/-! ## The minor home

Told that the key is minor, the finder also reads a chart from the minor home, a minor third below the major home
(`minorHome`: A for C), where three moves of the catalogue have a form of their own, under the names they have
(`minorForms`): the resolution V → i, the two-five-one iiø → V → i, the false ending V → VI. The first two are moves
the catalogue has already, written from the major home and read from vi (`readFrom`): the crying turn III7 → vi and
the two-five into vi viiø → III7 → vi. Where a junction has both readings the minor home's comes first at its start
(`findKey`). Sources (Open Music Theory): "Introduction to Harmony, Cadences, and Phrase Endings" (V-i, the authentic
cadence in minor), "Puff Schemas" (E-Ami a V-i and E-F a V-VI in A minor), "ii-V-I" (ø7-7-mi7 in minor).

Proved: with the key major the finder is the old one (`find_key_major`, `findWith_in_catalogue`); the minor forms
carry the names of moves of the catalogue (`minor_forms_named`) and the textbook's chords (`minor_forms_chords`);
their points hold at the three levels and are their major forms' (`minor_points_hold`); their strong and weak root
moves (`minor_strong_weak`); each is found in its own chords (`minor_found_in_itself`); the examples
(`minor_examples`). On 12 notes: the minor third (3) and the forms' degrees. The minor home a minor third below is
not.
-/

/-- The minor home, as a distance up from the major home: a minor third below it (A for C). -/
def minorHome : PC := 0 - 3

/-- The move `m` read from the note `d` above the major home: its roots, basses and points as distances up from that
    note, under `like`'s id, names, group and sentence (`say` when it is not empty). -/
def readFrom (d : PC) (like m : Move) (say : String := "") : Move :=
  let shift (cs : List MoveChord) : List MoveChord :=
    cs.map fun c => { root := c.root - d, quality := c.quality, bass := c.bass.map (· - d) }
  { id := like.id, name := like.name, jp := like.jp, group := like.group, say := if say.isEmpty then like.say else say,
    tri := shift m.tri, sev := shift m.sev, col := shift m.col,
    points := m.points.map fun p => ⟨p.junction, p.start - d, p.stop - d⟩, exact := m.exact }

/-- The resolution in minor, V → i: the crying turn read from vi. -/
def minorResolution := readFrom minorHome resolution crying
/-- The two-five-one in minor, iiø → V → i: the two-five into vi read from vi. -/
def minorTwoFiveOne := readFrom minorHome twoFiveOne twoFiveVi
/-- The false ending in minor, V → VI: VI is a major chord a half step above V. -/
def minorFalseEnding := mk "false-ending" falseEnding.name falseEnding.jp comingHome
  "The dominant promises home and lands next door, a half step up, on the major chord of the sixth degree."
  [(7, none), (8, none)] [(.maj, .dom7, .dom7b9), (.maj, .maj7, .maj7)] [pt 0 11 0]

/-- The three minor forms, in catalogue order (the Python's `moves.MINOR_FORMS`). -/
def minorForms : List Move := [minorResolution, minorTwoFiveOne, minorFalseEnding]

/-- The minor forms longest first, in catalogue order within a length. -/
def minorLongestFirst : List Move := [4, 3, 2].flatMap fun n => minorForms.filter (·.tri.length == n)

/-- `findWith` with the moves looked for given (longest first). -/
def findWithIn (ms : List Move) (hold : Bool) (cs : List Seen) : List (String × Nat × Nat) :=
  let merged := mergeHeld cs
  ((List.range merged.length).zip (withPrev [] (readingsOf merged))).flatMap fun (s, prev, here) =>
    ms.filterMap fun m =>
      if m.exact then (if fitsFrom m merged s then some (m.id, s, m.tri.length) else none)
      else match here with
        | [] => none
        | rs :: rest => (run m hold (List.range m.tri.length) (fresh hold prev rs :: rest)).map fun n => (m.id, s, n)

/-- `findWith` is `findWithIn` on the catalogue: the old finder, unchanged. -/
theorem findWith_in_catalogue (hold : Bool) (cs : List Seen) : findWith hold cs = findWithIn longestFirst hold cs := rfl

/-- A chord of a chart as distances up from the minor home in place of the major home. -/
def fromMinorHome (s : Seen) : Seen := (s.1 - minorHome, s.2.1, s.2.2 - minorHome)

/-- The minor forms found in a chart read from the minor home, as (id, start, chords covered) on the chords once
    merged. -/
def findMinor (cs : List Seen) : List (String × Nat × Nat) := findWithIn minorLongestFirst true (cs.map fromMinorHome)

/-- Every move found, the key major or minor: in minor, at each start the minor forms found from the minor home
    first, then the catalogue's from the major home; in major, `find`. -/
def findKey (minor : Bool) (cs : List Seen) : List (String × Nat × Nat) :=
  if minor then (List.range (mergeHeld cs).length).flatMap fun s =>
    (findMinor cs).filter (·.2.1 == s) ++ (find cs).filter (·.2.1 == s)
  else find cs

/-- Reading a chart in a major key is the finder as it was, for every chart. -/
theorem find_key_major (cs : List Seen) : findKey false cs = find cs := rfl

/-- No name of our own: each minor form has the id, name, Japanese name and group of a move of the catalogue (the
    resolution, the two-five-one, the false ending). -/
theorem minor_forms_named :
    minorForms.map (fun m => (m.id, m.name, m.jp, m.group)) =
      [resolution, twoFiveOne, falseEnding].map (fun m => (m.id, m.name, m.jp, m.group)) := rfl

/-- The textbook's chords, up from the minor home (in A minor): V → i with triads (E → Am), iiø7 → V7 → i7 with
    sevenths (Bø7 → E7 → Am7: the qualities ø7, 7, mi7), V → VI with triads (E → F). -/
theorem minor_forms_chords :
    minorResolution.tri = [⟨7, .maj, none⟩, ⟨0, .min, none⟩] ∧
    minorTwoFiveOne.sev = [⟨2, .m7b5, none⟩, ⟨7, .dom7, none⟩, ⟨0, .m7, none⟩] ∧
    minorFalseEnding.tri = [⟨7, .maj, none⟩, ⟨8, .maj, none⟩] := by decide

/-- Every point of the minor forms holds with triads, sevenths and colour notes, and each is its major form's: the
    leading note rising a half step to home's root (G♯ → A in A minor), a note of i and of VI. -/
theorem minor_points_hold :
    minorForms.all (fun m => levels.all fun l => m.points.all (pointHolds m l)) = true ∧
      minorForms.map (·.points) = [resolution.points, twoFiveOne.points, falseEnding.points] := by decide

/-- The strong and weak root moves of the minor forms, the same at the three levels: all strong (the false ending's
    root climbs a half step). -/
theorem minor_strong_weak :
    minorForms.map (fun m => levels.map (strongWeak m)) =
      ([(1, 0), (2, 0), (1, 0)] : List (Nat × Nat)).map fun c => [c, c, c] := by decide

/-- A minor form's chords at a level, written up from the major home. -/
def minorChartOf (m : Move) (l : Level) : List Seen :=
  (chartOf (m.at l)).map fun s => (s.1 + minorHome, s.2.1, s.2.2 + minorHome)

/-- Each minor form is found in its own chords at each level, first from the first chord, the key minor. -/
theorem minor_found_in_itself :
    minorForms.all (fun m => levels.all fun l => (findMinor (minorChartOf m l)).head? == some (m.id, 0, m.tri.length) &&
      (findKey true (minorChartOf m l)).head? == some (m.id, 0, m.tri.length)) = true := by decide

/-- In A minor (home C): E7 Am7 is the resolution from A and the crying turn from C, the crying turn alone read in C
    major; E7 Fmaj7 the false ending, nothing in C major; Bø7 E7 Am7 the two-five-one first; G♯°7 Am (rule 3, E7♭9
    over G♯) the resolution. A C major chart read as minor by mistake: G7 Cmaj7 is read as before, and E7 → Am turns
    the resolution. -/
theorem minor_examples :
    findKey true [(4, Quality.dom7.tones, 4), (9, Quality.m7.tones, 9)] = [("resolution", 0, 2), ("crying", 0, 2)] ∧
    find [(4, Quality.dom7.tones, 4), (9, Quality.m7.tones, 9)] = [("crying", 0, 2)] ∧
    findKey true [(4, Quality.dom7.tones, 4), (5, Quality.maj7.tones, 5)] = [("false-ending", 0, 2)] ∧
    find [(4, Quality.dom7.tones, 4), (5, Quality.maj7.tones, 5)] = [] ∧
    findKey true [(11, Quality.m7b5.tones, 11), (4, Quality.dom7.tones, 4), (9, Quality.m7.tones, 9)] =
      [("two-five-one", 0, 3), ("two-five-vi", 0, 3), ("resolution", 1, 2), ("crying", 1, 2)] ∧
    findKey true [(8, Quality.dim7.tones, 8), (9, Quality.min.tones, 9)] = [("resolution", 0, 2), ("crying", 0, 2)] ∧
    findKey true [(7, Quality.dom7.tones, 7), (0, Quality.maj7.tones, 0)] = [("resolution", 0, 2)] ∧
    findKey true [(0, Quality.maj.tones, 0), (4, Quality.dom7.tones, 4), (9, Quality.min.tones, 9)] =
      [("resolution", 1, 2), ("crying", 1, 2)] := by decide

/-! ## A bass line that moves by step

A description of a chart, not a move: no move is added, none changes, and a run is never a label. A *bass run* is
three chords or more in a row, once held chords are merged (`mergeHeld`), whose basses (the bass a chord names,
else its root) each move a half step or a whole step the same way: C G/B Am, the bass C B A, runs down; so does
C E7/B Am. Only maximal runs are listed, as (first chord, number of chords, down), the first chord counted on the
chords once merged (`bassRuns`). A change of direction ends a run (C B C), and so does a bass played twice
(C G/B G7/B Am: B twice) or a leap (C B G A); two chords are no run (C B). No key is used. The bass walks down
(I → V/7 → vi) and the bass steps down (I → V/7) are moves of the catalogue, with their own chords: the walk's
bass is a run, but a run asks for no chord. The words the finder says along a run are Python only
(`moves.plain_by_junction`): this file has no text.

Proved, for every chart: every junction of a run is a step in its direction, and a run has three chords or more
(`bass_run_steps`); runs are maximal, the junctions just before and just after a run do not step its way
(`bass_runs_maximal`); two runs share no junction (`bass_runs_apart`); a chart where no two junctions in a row
step the same way has none (`no_bass_runs`). The examples (`bass_run_examples`). On 12 notes: the half step and
the whole step (1, 2). The rest is not.
-/

/-- On 12 notes: the way the bass moves from `a` to `b`, `some false` up a half step or a whole step, `some true`
    down by one, `none` otherwise (the same note, a leap). -/
def stepDown (a b : PC) : Option Bool :=
  if b - a == 1 || b - a == 2 then some false
  else if a - b == 1 || a - b == 2 then some true
  else none

/-- The way the bass moves at each junction of the chart, once held chords are merged. -/
def bassWays (cs : List Seen) : List (Option Bool) :=
  let bs := (mergeHeld cs).map (·.2.2)
  (bs.zip bs.tail).map fun (a, b) => stepDown a b

/-- How many junctions in a row, from the first, step the way `down`. -/
def sameWay (down : Bool) : List (Option Bool) → Nat
  | w :: rest => if w == some down then sameWay down rest + 1 else 0
  | [] => 0

/-- The runs of a list of junctions' ways: a run begins at a junction that steps a way the junction before it
    does not (or at the first), when the junction after it steps the same way; it lasts while they do. As (first
    chord, number of chords, down). -/
def runsOf (ws : List (Option Bool)) : List (Nat × Nat × Bool) :=
  (List.range ws.length).filterMap fun k => match ws[k]? with
    | some (some d) =>
      let n := sameWay d (ws.drop k)
      if (k == 0 || ws[k - 1]? != some (some d)) && decide (2 ≤ n) then some (k, n + 1, d) else none
    | _ => none

/-- The bass runs of a chart: (first chord, number of chords, down), on the chords once merged. -/
def bassRuns (cs : List Seen) : List (Nat × Nat × Bool) := runsOf (bassWays cs)

theorem sameWay_take (d : Bool) : ∀ l : List (Option Bool), l.take (sameWay d l) = List.replicate (sameWay d l) (some d)
  | [] => rfl
  | w :: rest => by
    by_cases h : w = some d
    · subst h; simp [sameWay, List.replicate_succ, sameWay_take d rest]
    · have : (w == some d) = false := by simpa using h
      simp [sameWay, this]

theorem sameWay_get (d : Bool) : ∀ (l : List (Option Bool)) (j : Nat), j < sameWay d l → l[j]? = some (some d)
  | [], _, h => by simp [sameWay] at h
  | w :: rest, j, h => by
    by_cases hw : w = some d
    · subst hw
      cases j with
      | zero => rfl
      | succ j =>
        simp only [sameWay, beq_self_eq_true, ↓reduceIte] at h
        simpa using sameWay_get d rest j (by omega)
    · have : (w == some d) = false := by simpa using hw
      simp [sameWay, this] at h

theorem sameWay_stop (d : Bool) : ∀ l : List (Option Bool), l[sameWay d l]? ≠ some (some d)
  | [] => by simp
  | w :: rest => by
    by_cases hw : w = some d
    · subst hw; simpa [sameWay] using sameWay_stop d rest
    · have : (w == some d) = false := by simpa using hw
      simpa [sameWay, this] using hw

/-- What a run found is, from the definition: where it begins, its direction, and the condition it met. -/
theorem mem_runsOf {ws : List (Option Bool)} {r : Nat × Nat × Bool} (h : r ∈ runsOf ws) :
    ws[r.1]? = some (some r.2.2) ∧ r.2.1 = sameWay r.2.2 (ws.drop r.1) + 1 ∧ 2 ≤ sameWay r.2.2 (ws.drop r.1) ∧
      (r.1 = 0 ∨ ws[r.1 - 1]? ≠ some (some r.2.2)) := by
  simp only [runsOf, List.mem_filterMap, List.mem_range] at h
  obtain ⟨k, -, hk⟩ := h
  split at hk
  · rename_i d hd
    split at hk
    · rename_i hc
      simp only [Option.some.injEq] at hk
      subst hk
      simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, bne_iff_ne, ne_eq, decide_eq_true_eq] at hc
      exact ⟨hd, rfl, hc.2, hc.1⟩
    · cases hk
  · cases hk

/-- Every junction of a run steps the run's way, and a run has three chords or more: the ways of its junctions are
    `down` repeated, for every chart. -/
theorem bass_run_steps (cs : List Seen) : ∀ r ∈ bassRuns cs,
    ((bassWays cs).drop r.1).take (r.2.1 - 1) = List.replicate (r.2.1 - 1) (some r.2.2) ∧ 3 ≤ r.2.1 := by
  intro r hr
  obtain ⟨-, hn, h2, -⟩ := mem_runsOf hr
  refine ⟨?_, by omega⟩
  rw [hn, Nat.add_sub_cancel]
  exact sameWay_take _ _

/-- Runs are maximal, for every chart: the junction just before a run (if any) and the one just after it (if any)
    do not step its way. -/
theorem bass_runs_maximal (cs : List Seen) : ∀ r ∈ bassRuns cs,
    (r.1 = 0 ∨ (bassWays cs)[r.1 - 1]? ≠ some (some r.2.2)) ∧ (bassWays cs)[r.1 + r.2.1 - 1]? ≠ some (some r.2.2) := by
  intro r hr
  obtain ⟨-, hn, -, hb⟩ := mem_runsOf hr
  refine ⟨hb, ?_⟩
  have := sameWay_stop r.2.2 ((bassWays cs).drop r.1)
  rw [List.getElem?_drop] at this
  have e : r.1 + r.2.1 - 1 = r.1 + sameWay r.2.2 ((bassWays cs).drop r.1) := by omega
  rw [e]
  exact this

/-- Two runs share no junction, for every chart: the later begins at the earlier's last chord or after it (where
    the bass turns, C D E D C, the turning chord ends one run and begins the next). -/
theorem bass_runs_apart (cs : List Seen) : ∀ a ∈ bassRuns cs, ∀ b ∈ bassRuns cs, a.1 < b.1 → a.1 + a.2.1 - 1 ≤ b.1 := by
  intro a ha b hb hab
  obtain ⟨-, hn, -, -⟩ := mem_runsOf ha
  obtain ⟨hbk, -, -, hbb⟩ := mem_runsOf hb
  apply Nat.le_of_not_lt
  intro hlt
  have hlt' : b.1 - a.1 < sameWay a.2.2 ((bassWays cs).drop a.1) := by omega
  have hin := sameWay_get a.2.2 ((bassWays cs).drop a.1) _ hlt'
  rw [List.getElem?_drop, Nat.add_sub_cancel' (Nat.le_of_lt hab), hbk] at hin
  have hd : b.2.2 = a.2.2 := by simpa using hin
  have hprev := sameWay_get a.2.2 ((bassWays cs).drop a.1) (b.1 - 1 - a.1) (by omega)
  rw [List.getElem?_drop, Nat.add_sub_cancel' (by omega)] at hprev
  rcases hbb with h0 | hne
  · omega
  · exact hne (hd ▸ hprev)

/-- A chart where no two junctions in a row step the same way (no three stepwise bass notes in a row) has no run,
    for every chart. -/
theorem no_bass_runs (cs : List Seen)
    (h : ∀ (k : Nat) (d : Bool), ¬ ((bassWays cs)[k]? = some (some d) ∧ (bassWays cs)[k + 1]? = some (some d))) :
    bassRuns cs = [] := by
  apply List.eq_nil_iff_forall_not_mem.mpr
  intro r hr
  obtain ⟨hk, -, h2, -⟩ := mem_runsOf hr
  have h1 := sameWay_get r.2.2 ((bassWays cs).drop r.1) 1 (by omega)
  rw [List.getElem?_drop] at h1
  exact h r.1 r.2.2 ⟨hk, h1⟩

/-- The examples, in C (home 0): C G/B Am and C E7/B Am run down over three chords (C B A), C Dm Em up by whole
    steps, C C♯° Dm up by half steps, C C/B Am down with the line in the bass only (the roots C C A), C G/B G/B Am down too (the chord
    held is merged); none in C G/B (two chords), C G/B G Am (B to G is a leap), C G/B C (the bass turns), C G/B
    G7/B Am (B twice); C Dm Em Dm C is two runs, up then down, sharing E. -/
theorem bass_run_examples :
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (9, Quality.min.tones, 9)] = [(0, 3, true)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (4, Quality.dom7.tones, 11), (9, Quality.min.tones, 9)] = [(0, 3, true)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (2, Quality.min.tones, 2), (4, Quality.min.tones, 4)] = [(0, 3, false)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (1, Quality.dim.tones, 1), (2, Quality.min.tones, 2)] = [(0, 3, false)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (0, Quality.maj.tones, 11), (9, Quality.min.tones, 9)] = [(0, 3, true)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (7, Quality.maj.tones, 11),
      (9, Quality.min.tones, 9)] = [(0, 3, true)] ∧
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11)] = [] ∧
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (7, Quality.maj.tones, 7),
      (9, Quality.min.tones, 9)] = [] ∧
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (0, Quality.maj.tones, 0)] = [] ∧
    bassRuns [(0, Quality.maj.tones, 0), (7, Quality.maj.tones, 11), (7, Quality.dom7.tones, 11),
      (9, Quality.min.tones, 9)] = [] ∧
    bassRuns [(0, Quality.maj.tones, 0), (2, Quality.min.tones, 2), (4, Quality.min.tones, 4), (2, Quality.min.tones, 2),
      (0, Quality.maj.tones, 0)] = [(0, 3, false), (2, 3, true)] := by decide

/-! ## Tendency tones

A description of a chart, not a move, like the bass runs: no move is added or changed, and it is never a label. At
each junction, the tendency tones of the chord before and what the chord after does with each (`tendencies`), from
the chords' notes only: a chart gives chords, not voices, so a tendency tone *resolves* when the next chord holds the
note it would go to, not because a player takes it. Its kinds (`tendencyTones`), by the chord's family and the root
move to the next chord:

  leading note  the major third of a dominant; the minor seventh of a dominant whose root falls a half step, read as
                the tritone substitute of the dominant a tritone away; the root of a diminished chord whose root rises
                a half step (as `rootlessDominant`): up a half step
  seventh       a minor or major seventh of any chord (10, 11), but the substitute's minor seventh; the substitute's
                major third; in a diminished chord with neither seventh the 9 (the diminished seventh): down a half
                step, else a whole step
  ninth         on a dominant, a ninth or a ♭9 (2, 1): the same
  fourth        on a suspended chord (5): down to the next chord's third when the root stays (a half step to a major
                third, a whole step to a minor one); when the root moves, nowhere: it may only stay
  thirteenth    on a dominant (9): a leap down a third (3 or 4 half steps) onto the next chord's root
  raised fifth  on a dominant or augmented chord with no fifth (8): up a half step

What becomes of each, tested in this order: it *resolves* (the first note it is expected to go to that the next chord
holds), it *stays* (the next chord holds the note itself), or it *does not resolve*. Sources (Open Music Theory) and
the words: Python only (`moves.tendencies`).

Proved: a tendency tone is a note of its chord, and where it goes a note of the next one, for every pair of chords
(`tendency_in_chords`); through a root falling a fifth, a minor seventh resolves onto the next chord's third, a half
step down to a major third, a whole step to a minor one, for every pair of chords (`seventh_falls_to_third`,
`seventh_falls_to_minor_third`); the dominant seventh going to the major home chord, triad or major seventh, a fourth
up: the leading note rises a half step, the seventh falls a half step, both resolve (`dominant_tendencies`, beside
`dominant_leading_note` and `dominant_seventh_falls`); the tritone substitute falling a half step gives the same
tendencies as the dominant into the same chord, its two tendency tones the dominant's with leading note and seventh
exchanged (`tritone_tendencies`); a diminished chord's root is a leading note exactly when the next root is a half
step above it (`diminished_leading_note`); a suspended fourth falls onto the third of
the major chord on its root, triad or seventh (`fourth_falls_to_third`); the examples (`tendency_examples`). On 12
notes: the intervals of each kind and the steps; the rest is not.
-/

/-- The kinds of tendency tone, in the order a junction lists them. -/
inductive TendencyKind | leadingNote | seventh | ninth | fourth | thirteenth | raisedFifth
  deriving DecidableEq, Repr

def TendencyKind.name : TendencyKind → String
  | .leadingNote => "leading note" | .seventh => "seventh" | .ninth => "ninth" | .fourth => "fourth"
  | .thirteenth => "thirteenth" | .raisedFifth => "raised fifth"

/-- What the next chord does with a tendency tone. -/
inductive Outcome | resolves | stays | unresolved
  deriving DecidableEq, Repr

def Outcome.name : Outcome → String
  | .resolves => "resolves" | .stays => "stays" | .unresolved => "does not resolve"

/-- A tendency tone at a junction: its kind, the note, what becomes of it, the note it goes to (the one it resolves
    to, itself when it stays, none when it does not resolve). -/
structure Tendency where
  kind : TendencyKind
  note : PC
  outcome : Outcome
  goesTo : Option PC
  deriving DecidableEq, Repr

/-- On 12 notes: the tendency tones a chord may have by its family and the distance `d` up from its root to the next
    chord's root (none when no chord follows), each with a condition, before the chord is asked whether it holds them.
    A dominant falling a half step is the tritone substitute: its minor seventh leads, its major third is the seventh.
    A diminished chord's root leads only when it rises a half step. -/
def tendencyCandidates (t : List PC) (d : Option PC) : List (TendencyKind × PC × Bool) :=
  let f := family t
  let dom := f == some .dominant
  let dim := f == some .diminished
  let sub := dom && d == some 11
  [(.leadingNote, 4, dom && !sub), (.leadingNote, 10, sub), (.leadingNote, 0, dim && d == some 1),
   (.seventh, 4, sub), (.seventh, 10, !sub), (.seventh, 11, true),
   (.seventh, 9, dim && !t.contains 10 && !t.contains 11), (.ninth, 1, dom), (.ninth, 2, dom),
   (.fourth, 5, f == some .suspended), (.thirteenth, 9, dom),
   (.raisedFifth, 8, (dom || f == some .augmented) && !t.contains 7)]

/-- The tendency tones of a chord, from its notes above the root: (kind, interval), those of `tendencyCandidates`
    whose condition holds and that the chord holds. -/
def tendencyTones (t : List PC) (d : Option PC) : List (TendencyKind × PC) :=
  (tendencyCandidates t d).filterMap fun (k, i, c) => if c && t.contains i then some (k, i) else none

/-- Whether `x` is a note of a chart chord: one of its tones or its bass. -/
def seenHas (s : Seen) (x : PC) : Bool := s.2.1.any (fun i => s.1 + i == x) || s.2.2 == x

/-- On 12 notes: where the tendency tone `i` above the root `r` is expected to go in the chord `b`, the likeliest
    first. -/
def expected (k : TendencyKind) (r i : PC) (b : Seen) : List PC :=
  let x := r + i
  match k with
  | .leadingNote | .raisedFifth => [x + 1]
  | .seventh | .ninth => [x - 1, x - 2]
  | .fourth => if b.1 == r then (([4, 3] : List PC).filter b.2.1.contains).map (b.1 + ·) else []
  | .thirteenth => if x - b.1 == 3 || x - b.1 == 4 then [b.1] else []

/-- At a junction, the tendency tones of the chord `a` and what the chord `b` does with each. -/
def tendencies (a b : Seen) : List Tendency :=
  (tendencyTones a.2.1 (some (b.1 - a.1))).map fun (k, i) =>
    match (expected k a.1 i b).find? (seenHas b) with
    | some y => ⟨k, a.1 + i, .resolves, some y⟩
    | none => if seenHas b (a.1 + i) then ⟨k, a.1 + i, .stays, some (a.1 + i)⟩ else ⟨k, a.1 + i, .unresolved, none⟩

/-- For each junction of a chart, once held chords are merged, `tendencies`. -/
def tendenciesByJunction (cs : List Seen) : List (List Tendency) :=
  let m := mergeHeld cs
  (m.zip m.tail).map fun (a, b) => tendencies a b

theorem mem_tendencyTones {t : List PC} {d : Option PC} {p : TendencyKind × PC} (h : p ∈ tendencyTones t d) :
    t.contains p.2 = true := by
  simp only [tendencyTones, List.mem_filterMap] at h
  obtain ⟨⟨k, i, c⟩, -, hp⟩ := h
  split at hp
  · rename_i hc
    simp only [Option.some.injEq] at hp
    subst hp
    simp only [Bool.and_eq_true] at hc
    exact hc.2
  · cases hp

/-- A tendency tone is a note of its chord, and the note it goes to, when it goes to one, a note of the next chord;
    it does not resolve exactly when it goes nowhere. For every pair of chords. -/
theorem tendency_in_chords (a b : Seen) : ∀ t ∈ tendencies a b,
    seenHas a t.note = true ∧ (∀ y, t.goesTo = some y → seenHas b y = true) ∧
      (t.outcome = .unresolved ↔ t.goesTo = none) := by
  intro t ht
  simp only [tendencies, List.mem_map] at ht
  obtain ⟨⟨k, i⟩, hk, rfl⟩ := ht
  have hi := mem_tendencyTones hk
  have ha : seenHas a (a.1 + i) = true := by
    simp only [seenHas, Bool.or_eq_true, List.any_eq_true, beq_iff_eq]
    exact Or.inl ⟨i, by simpa using hi, rfl⟩
  split
  · rename_i y hy
    exact ⟨ha, fun z hz => by cases hz; exact List.find?_some hy, by simp⟩
  · split
    · rename_i hs
      exact ⟨ha, fun z hz => by cases hz; exact hs, by simp⟩
    · exact ⟨ha, by simp, by simp⟩

theorem seventh_tone {t : List PC} (h : t.contains 10 = true) :
    (TendencyKind.seventh, (10 : PC)) ∈ tendencyTones t (some 5) := by
  simp only [tendencyTones, List.mem_filterMap]
  exact ⟨(.seventh, 10, true), by simp [tendencyCandidates], by simpa using h⟩

/-- Through a root falling a fifth (up a fourth), the minor seventh of any chord resolves a half step down onto the
    major third of any next chord that holds one, for every pair of chords: the dominant's seventh into home's third,
    and every link of a chain of fifths. -/
theorem seventh_falls_to_third (a b : Seen) (hr : b.1 = a.1 + 5) (h7 : a.2.1.contains 10 = true)
    (h3 : b.2.1.contains 4 = true) : ⟨.seventh, a.1 + 10, .resolves, some (b.1 + 4)⟩ ∈ tendencies a b := by
  have e : a.1 + 10 - 1 = b.1 + 4 := by rw [hr]; exact (by decide : ∀ x : PC, x + 10 - 1 = x + 5 + 4) a.1
  have hb : seenHas b (b.1 + 4) = true := by
    simp only [seenHas, Bool.or_eq_true, List.any_eq_true, beq_iff_eq]
    exact Or.inl ⟨4, by simpa using h3, rfl⟩
  have hd : b.1 - a.1 = 5 := by rw [hr]; exact (by decide : ∀ x : PC, x + 5 - x = 5) a.1
  simp only [tendencies, List.mem_map]
  refine ⟨(.seventh, 10), hd ▸ seventh_tone h7, ?_⟩
  simp [expected, e, hb]

/-- The same with a minor third: through a root falling a fifth, the minor seventh resolves a whole step down onto the
    minor third of a next chord that holds one and not the note a half step higher (no major third, no such bass). -/
theorem seventh_falls_to_minor_third (a b : Seen) (hr : b.1 = a.1 + 5) (h7 : a.2.1.contains 10 = true)
    (h3 : b.2.1.contains 3 = true) (hn : seenHas b (b.1 + 4) = false) :
    ⟨.seventh, a.1 + 10, .resolves, some (b.1 + 3)⟩ ∈ tendencies a b := by
  have e1 : a.1 + 10 - 1 = b.1 + 4 := by rw [hr]; exact (by decide : ∀ x : PC, x + 10 - 1 = x + 5 + 4) a.1
  have e2 : a.1 + 10 - 2 = b.1 + 3 := by rw [hr]; exact (by decide : ∀ x : PC, x + 10 - 2 = x + 5 + 3) a.1
  have hb : seenHas b (b.1 + 3) = true := by
    simp only [seenHas, Bool.or_eq_true, List.any_eq_true, beq_iff_eq]
    exact Or.inl ⟨3, by simpa using h3, rfl⟩
  have hd : b.1 - a.1 = 5 := by rw [hr]; exact (by decide : ∀ x : PC, x + 5 - x = 5) a.1
  simp only [tendencies, List.mem_map]
  refine ⟨(.seventh, 10), hd ▸ seventh_tone h7, ?_⟩
  simp [expected, e1, e2, hn, hb]

/-- The dominant seventh on x + 7 going to the major chord on x, triad or major seventh: the leading note rises a half
    step to x and the seventh falls a half step to x's third, both resolve, in contrary directions
    (`dominant_leading_note`, `dominant_seventh_falls`); nothing else of the dominant seventh is a tendency tone. For
    every x. -/
theorem dominant_tendencies : ∀ x : PC, ∀ q ∈ [Quality.maj, Quality.maj7],
    tendencies (x + 7, Quality.dom7.tones, x + 7) (x, q.tones, x) =
      [⟨.leadingNote, x + 7 + 4, .resolves, some x⟩, ⟨.seventh, x + 7 + 10, .resolves, some (x + 4)⟩] ∧
    (x + 7 + 4) + 1 = x ∧ (x + 7 + 10) - 1 = x + 4 := by decide

/-- The tritone substitute (the dominant seventh on x + 1, a half step above the next root) gives the same tendencies
    as the dominant seventh on x + 7 into the same chord on x, major, minor, with a major or minor seventh or a
    dominant seventh: the leading note rises to x and the seventh falls to x's third, for every x. Its two tendency tones
    are the dominant's notes, the roles exchanged: the substitute's minor seventh is the leading note, its major third
    the seventh (D♭7: C♭, written B, and F), for every r. -/
theorem tritone_tendencies :
    (∀ x : PC, ∀ q ∈ [Quality.maj, Quality.maj7, Quality.min, Quality.m7, Quality.dom7],
      tendencies (x + 1, Quality.dom7.tones, x + 1) (x, q.tones, x) =
        tendencies (x + 7, Quality.dom7.tones, x + 7) (x, q.tones, x)) ∧
    ∀ r : PC, (tendencyTones Quality.dom7.tones (some 11)).map (fun (k, i) => (k, r + 6 + i)) =
      (tendencyTones Quality.dom7.tones (some 5)).map (fun (k, i) => (k, r + i)) ∧
      tendencyTones Quality.dom7.tones (some 11) = [(.leadingNote, 10), (.seventh, 4)] := by decide

/-- The root of a diminished chord, triad or seventh, is a leading note exactly when the next chord's root is a half
    step above it (vii° → I, not ii° → V), and not when no chord follows; its diminished seventh is a seventh whatever
    follows. -/
theorem diminished_leading_note : ∀ q ∈ [Quality.dim, Quality.dim7],
    (∀ k : PC, ((TendencyKind.leadingNote, (0 : PC)) ∈ tendencyTones q.tones (some k) ↔ k = 1)) ∧
    (TendencyKind.leadingNote, (0 : PC)) ∉ tendencyTones q.tones none ∧
    ∀ d ∈ (none :: (List.finRange 12).map some), (TendencyKind.seventh, (9 : PC)) ∈ tendencyTones Quality.dim7.tones d := by
  decide

/-- A suspended fourth on r falls a half step onto the third of the major chord on r: sus4 to the triad, 7sus4 to the
    dominant seventh (whose seventh stays). For every r. -/
theorem fourth_falls_to_third : ∀ r : PC,
    tendencies (r, Quality.sus4.tones, r) (r, Quality.maj.tones, r) = [⟨.fourth, r + 5, .resolves, some (r + 4)⟩] ∧
    tendencies (r, Quality.dom7sus4.tones, r) (r, Quality.dom7.tones, r) =
      [⟨.seventh, r + 10, .stays, some (r + 10)⟩, ⟨.fourth, r + 5, .resolves, some (r + 4)⟩] := by decide

/-- The examples, in C: G9 → C, the ninth A falls to G; G13 → C, the thirteenth E leaps down to C; G7♯5 → C, the
    raised fifth D♯ rises to E; Caug → F, G♯ rises to A; C♯°7 → Dm, the leading note C♯ rises to D and the diminished
    seventh B♭ falls to A; G7sus4 → C, the fourth C stays (the dominant's eleventh); Gsus4 → Gm, the fourth falls a
    whole step to B♭; C7 → G, nothing resolves; E7♭9 → Am, the ♭9 F falls to E; D♭7 → C, the leading note C♭ (B)
    rises to C and the seventh F falls to E; B° → E, nothing (a ii°, not a vii°); B♭7 → C, the leading note D does
    not resolve; Dm7 → G7 → Cmaj7, junction by junction. -/
theorem tendency_examples :
    tendencies (7, Quality.dom9.tones, 7) (0, Quality.maj.tones, 0) =
      [⟨.leadingNote, 11, .resolves, some 0⟩, ⟨.seventh, 5, .resolves, some 4⟩, ⟨.ninth, 9, .resolves, some 7⟩] ∧
    tendencies (7, Quality.dom13.tones, 7) (0, Quality.maj.tones, 0) =
      [⟨.leadingNote, 11, .resolves, some 0⟩, ⟨.seventh, 5, .resolves, some 4⟩, ⟨.thirteenth, 4, .resolves, some 0⟩] ∧
    tendencies (7, Quality.dom7s5.tones, 7) (0, Quality.maj.tones, 0) =
      [⟨.leadingNote, 11, .resolves, some 0⟩, ⟨.seventh, 5, .resolves, some 4⟩, ⟨.raisedFifth, 3, .resolves, some 4⟩] ∧
    tendencies (0, Quality.aug.tones, 0) (5, Quality.maj.tones, 5) = [⟨.raisedFifth, 8, .resolves, some 9⟩] ∧
    tendencies (1, Quality.dim7.tones, 1) (2, Quality.min.tones, 2) =
      [⟨.leadingNote, 1, .resolves, some 2⟩, ⟨.seventh, 10, .resolves, some 9⟩] ∧
    tendencies (7, Quality.dom7sus4.tones, 7) (0, Quality.maj.tones, 0) =
      [⟨.seventh, 5, .resolves, some 4⟩, ⟨.fourth, 0, .stays, some 0⟩] ∧
    tendencies (7, Quality.sus4.tones, 7) (7, Quality.min.tones, 7) = [⟨.fourth, 0, .resolves, some 10⟩] ∧
    tendencies (0, Quality.dom7.tones, 0) (7, Quality.maj.tones, 7) =
      [⟨.leadingNote, 4, .unresolved, none⟩, ⟨.seventh, 10, .unresolved, none⟩] ∧
    tendencies (4, Quality.dom7b9.tones, 4) (9, Quality.min.tones, 9) =
      [⟨.leadingNote, 8, .resolves, some 9⟩, ⟨.seventh, 2, .resolves, some 0⟩, ⟨.ninth, 5, .resolves, some 4⟩] ∧
    tendencies (1, Quality.dom7.tones, 1) (0, Quality.maj.tones, 0) =
      [⟨.leadingNote, 11, .resolves, some 0⟩, ⟨.seventh, 5, .resolves, some 4⟩] ∧
    tendencies (11, Quality.dim.tones, 11) (4, Quality.maj.tones, 4) = [] ∧
    tendencies (10, Quality.dom7.tones, 10) (0, Quality.maj.tones, 0) =
      [⟨.leadingNote, 2, .unresolved, none⟩, ⟨.seventh, 8, .resolves, some 7⟩] ∧
    tendenciesByJunction [(2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7), (0, Quality.maj7.tones, 0)] =
      [[⟨.seventh, 0, .resolves, some 11⟩],
       [⟨.leadingNote, 11, .resolves, some 0⟩, ⟨.seventh, 5, .resolves, some 4⟩]] := by decide

/-! ## Applied chords

A description of a chart, not a move, like the bass runs and the tendency tones: no move is added or changed, and it
is never a label. For each chord once held chords are merged, whether it is a chord added in front of the chord right
after it, and how (`applied`), from the chords' readings (rules 2 and 3: F/G as G sus, B° before C as G7):

  dominant  the applied dominant of the next chord: a reading a fifth above a reading of the next, of the dominant
            family or suspended, or a plain major triad (no major seventh) when the key says so: it holds a note
            outside the major home's scale, or it is V of the home going to its I (`triadApplies`). A maj7 chord
            never is one
  tritone   the tritone substitute of that dominant: a dominant reading a half step above
  backdoor  the backdoor dominant: a dominant reading a whole step below a major one (♭VII7 → I)
  ii        the applied ii: a minor or half-diminished reading a fifth above a dominant reading of the next chord, or
            above the reading by which the next chord is itself one of the three (`heads`); or a half step above a
            next chord that is a tritone substitute

The first three are tested in that order (`firstKind`), then the ii. With `appliedLoop` the last chord's next is the
first: the chords are read twice in a row and the first pass kept. One pass: each chord against the next only (a chord
applied to a later chord, past chords applied to it: `appliedAcross`, the last part). Sources and words: Python only
(`moves.applied_by_chord`).

Proved: a chart's roles have its length, and its last chord is always left, so a chart with chords never leaves
none (`appliedOn_length`, `applied_last_left`, `applied_some_left`); for one reading of a chord and one of the next,
at most one of the three tests holds, and none for a minor or half-diminished reading, the ii's (`applied_kinds_apart`);
for every root and target of a list, nine shapes of applied chords put in front of a target come out with their roles
and leave only the target (`applied_shapes`); a maj7 chord before the maj7 chord a fourth above is none
(`applied_maj7_fourths`); the roles of the chords from any chord on depend on those chords only, whatever stands in
front (`applied_suffix`, for every chart); the chords left are unchanged by adding chords in front of a target exactly
when every chord added is applied and every chord in front keeps whether it is left (`left_after_insert`, for every
chart; a chord in front may change: G7 before C is applied, before Dm7 G7 C it is left); the examples
(`applied_examples`). On 12 notes: the distances (5, 11, 2, 1), the major scale and V of the home (7); the rest is not.
-/

/-- The kinds of applied chord, the first three tested in this order before the ii. -/
inductive AppliedKind | dominant | tritone | backdoor | ii
  deriving DecidableEq, Repr

def AppliedKind.name : AppliedKind → String
  | .dominant => "applied dominant" | .tritone => "tritone substitute" | .backdoor => "backdoor dominant"
  | .ii => "applied ii"

/-- The kinds tested on a chord and the next alone. -/
def dominantKinds : List AppliedKind := [.dominant, .tritone, .backdoor]

/-- Every family. -/
def Family.all : List Family := [.major, .dominant, .minor, .halfDiminished, .diminished, .augmented, .suspended]

/-- On 12 notes: the major scale up from the major home (`scales.MAJOR_SCALE`). -/
def majorSteps : List PC := [0, 2, 4, 5, 7, 9, 11]

/-- Whether a chord holds a note outside the major home's scale: one of its tones, or its bass. -/
def outsideScale (s : Seen) : Bool := (s.2.2 :: s.2.1.map (s.1 + ·)).any fun x => !majorSteps.contains x

/-- On 12 notes: a plain major triad (the major family, no major seventh) counts as an applied dominant before the
    reading `t` of the next chord only when it holds a note outside the major home's scale or is V of the home (7) going
    to a major I. -/
def triadApplies (a : Seen) (t : Reading) : Bool :=
  family a.2.1 == some .major && !a.2.1.contains 11 &&
    (outsideScale a || (a.1 == 7 && t.1 == 0 && t.2.1 == .major))

/-- On 12 notes: whether the reading `r` of a chord is of the kind before the reading `t` of the next (`tri`:
    `triadApplies` for them), by the distance up from r's root to t's root. -/
def appliedTest (k : AppliedKind) (tri : Bool) (r t : Reading) : Bool :=
  match k with
  | .dominant => t.1 - r.1 == 5 && (r.2.1 == .dominant || r.2.1 == .suspended || (r.2.1 == .major && tri))
  | .tritone => r.2.1 == .dominant && t.1 - r.1 == 11
  | .backdoor => r.2.1 == .dominant && t.1 - r.1 == 2 && t.2.1 == .major
  | .ii => false

/-- The first of the three kinds that a reading of the chord `a` (its readings `ra`) has before a reading of the next
    (`rb`). -/
def firstKind (a : Seen) (ra rb : List Reading) : Option AppliedKind :=
  dominantKinds.find? fun k => ra.any fun r => rb.any fun t => appliedTest k (triadApplies a t) r t

/-- The readings of the chord `b` an applied ii is measured from: those by which it is of its kind `k` before the next
    chord (its readings `rc`), else its dominant readings. -/
def heads (b : Seen) (rb rc : List Reading) : Option AppliedKind → List Reading
  | none => rb.filter (·.2.1 == .dominant)
  | some k => rb.filter fun r => rc.any fun t => appliedTest k (triadApplies b t) r t

/-- On 12 notes: whether a reading of a chord (`ra`) is the applied ii of the next, measured from its `heads` (`hs`),
    the next chord of the kind `kb`. -/
def appliedIi (ra hs : List Reading) (kb : Option AppliedKind) : Bool :=
  ra.any fun r => (r.2.1 == .minor || r.2.1 == .halfDiminished) &&
    hs.any fun h => h.1 - r.1 == 5 || (kb == some .tritone && r.1 - h.1 == 1)

/-- The kind of the chord `a` (its readings `ra`) before the chords after it, each with its readings: none when no
    chord follows. -/
def kindBefore (a : Seen) (ra : List Reading) : List (Seen × List Reading) → Option AppliedKind
  | [] => none
  | (b, rb) :: more =>
    let rc := match more with
      | [] => []
      | (_, r) :: _ => r
    let kb := firstKind b rb rc
    match firstKind a ra rb with
    | some k => some k
    | none => if appliedIi ra (heads b rb rc kb) kb then some .ii else none

/-- Each chord's kind, from the chords after it. -/
def appliedFrom : List (Seen × List Reading) → List (Option AppliedKind)
  | [] => []
  | (a, ra) :: rest => kindBefore a ra rest :: appliedFrom rest

/-- The applied chords of chords already merged: each chord's kind, none for a chord left. -/
def appliedOn (cs : List Seen) : List (Option AppliedKind) := appliedFrom (cs.zip (readingsOf cs))

/-- The applied chords of a chart, held chords merged. -/
def applied (cs : List Seen) : List (Option AppliedKind) := appliedOn (mergeHeld cs)

/-- The same read as a loop: the last chord's next is the first (the chords read twice, the first pass kept). -/
def appliedLoop (cs : List Seen) : List (Option AppliedKind) :=
  let m := mergeHeld cs
  (appliedOn (m ++ m)).take m.length

/-- The indices of the chords left. -/
def leftOf (ks : List (Option AppliedKind)) : List Nat :=
  ((List.range ks.length).zip ks).filterMap fun (i, k) => if k.isNone then some i else none

theorem readingsOf_length : ∀ cs : List Seen, (readingsOf cs).length = cs.length
  | [] => rfl
  | _ :: cs => by simp [readingsOf, readingsOf_length cs]

theorem appliedFrom_length : ∀ l : List (Seen × List Reading), (appliedFrom l).length = l.length
  | [] => rfl
  | (_, _) :: l => by simp [appliedFrom, appliedFrom_length l]

/-- One kind, or none, per chord. -/
theorem appliedOn_length (cs : List Seen) : (appliedOn cs).length = cs.length := by
  simp [appliedOn, appliedFrom_length, readingsOf_length]

/-- A chord's kind comes before the kinds of the chords after it, which depend on those chords only. -/
theorem appliedOn_cons (s : Seen) (cs : List Seen) :
    appliedOn (s :: cs) = kindBefore s ((readingsOf (s :: cs)).headD []) (cs.zip (readingsOf cs)) :: appliedOn cs := by
  simp [appliedOn, readingsOf, appliedFrom]

/-- The last chord of a chart is always left: nothing comes after it to be applied to. -/
theorem applied_last_left : ∀ cs : List Seen, cs ≠ [] → (appliedOn cs).getLast? = some none
  | [], h => absurd rfl h
  | [s], _ => by rw [appliedOn_cons]; rfl
  | s :: t :: rest, _ => by
    rw [appliedOn_cons, List.getLast?_cons, applied_last_left (t :: rest) (List.cons_ne_nil _ _)]
    rfl

/-- So a chart with chords never leaves none. -/
theorem applied_some_left (cs : List Seen) (h : cs ≠ []) : none ∈ appliedOn cs :=
  List.mem_of_getLast? (applied_last_left cs h)

/-- For one reading of a chord and one of the next (every root, every family, the triad's condition either way), at
    most one of the three dominant kinds holds, and none for a minor or half-diminished reading: the ii's. -/
theorem applied_kinds_apart : ∀ r t : PC, (Family.all.all fun fr => Family.all.all fun ft => [true, false].all fun tri =>
    decide ((dominantKinds.filter fun k => appliedTest k tri (r, fr, 0) (t, ft, 0)).length ≤ 1) &&
      (!(fr == .minor || fr == .halfDiminished) || dominantKinds.all fun k => !appliedTest k tri (r, fr, 0) (t, ft, 0)))
      = true := by
  decide

/-- Nine shapes of applied chords before a target on x, as (distance up from x, quality), with their kinds: [V7],
    [ii m7, V7], [iiø7, V7], [♭II7], [ii m7, ♭II7], [♭vi m7, ♭II7], [iv m7, ♭VII7] (a major target), [iii m7, VI7,
    ii m7, V7], [iii m7, ♭III7, ii m7, ♭II7]. -/
def appliedShapes : List (List (PC × Quality) × List AppliedKind) :=
  [([(7, .dom7)], [.dominant]), ([(2, .m7), (7, .dom7)], [.ii, .dominant]),
   ([(2, .m7b5), (7, .dom7)], [.ii, .dominant]), ([(1, .dom7)], [.tritone]), ([(2, .m7), (1, .dom7)], [.ii, .tritone]),
   ([(8, .m7), (1, .dom7)], [.ii, .tritone]), ([(5, .m7), (10, .dom7)], [.ii, .backdoor]),
   ([(4, .m7), (9, .dom7), (2, .m7), (7, .dom7)], [.ii, .dominant, .ii, .dominant]),
   ([(4, .m7), (3, .dom7), (2, .m7), (1, .dom7)], [.ii, .tritone, .ii, .tritone])]

/-- A shape's chords before the target of quality q on x, each in root position. -/
def shapeChart (x : PC) (s : List (PC × Quality)) (q : Quality) : List Seen :=
  s.map (fun (d, q') => (x + d, q'.tones, x + d)) ++ [(x, q.tones, x)]

/-- The targets of the shapes: major, minor and dominant chords; the backdoor dominant's, major ones only. -/
def shapeTargets (ks : List AppliedKind) : List Quality :=
  if ks.contains .backdoor then [.maj, .maj7, .maj9] else [.maj, .maj7, .maj9, .min, .m7, .m9, .m6, .dom7]

/-- For every root and every target, each shape comes out with its kinds and leaves only the target. -/
theorem applied_shapes : ∀ x : PC, (appliedShapes.all fun (s, ks) => (shapeTargets ks).all fun q =>
    appliedOn (shapeChart x s q) == ks.map some ++ [none]) = true := by
  decide

/-- A maj7 chord before the maj7 chord a fourth above is no applied chord (Cmaj7 Fmaj7 is I → IV), nor is any chord of
    a chain of four of them, read as a loop. -/
theorem applied_maj7_fourths : ∀ x : PC,
    appliedOn [(x, Quality.maj7.tones, x), (x + 5, Quality.maj7.tones, x + 5)] = [none, none] ∧
    (appliedLoop ([0, 5, 10, 3].map fun d => (x + d, Quality.maj7.tones, x + d))).all Option.isNone = true := by
  decide

/-- The roles of the chords from any chord on depend on those chords only: chords put in front of a chart change no role
    of its chords. For every chart. -/
theorem applied_suffix : ∀ P Q : List Seen, (appliedOn (P ++ Q)).drop P.length = appliedOn Q
  | [], _ => rfl
  | p :: P, Q => by
    rw [List.cons_append, appliedOn_cons, List.length_cons, List.drop_succ_cons]
    exact applied_suffix P Q

/-- Which chords are left, as a list of `true` (left) and `false` (applied), one per chord. -/
def leftMarks (cs : List Seen) : List Bool := (appliedOn cs).map Option.isNone

theorem leftMarks_length (cs : List Seen) : (leftMarks cs).length = cs.length := by
  simp [leftMarks, appliedOn_length]

theorem leftMarks_split (P Q : List Seen) :
    leftMarks (P ++ Q) = (leftMarks (P ++ Q)).take P.length ++ leftMarks Q := by
  have h := List.take_append_drop P.length (leftMarks (P ++ Q))
  have hd : (leftMarks (P ++ Q)).drop P.length = leftMarks Q := by
    simp only [leftMarks, ← List.map_drop, applied_suffix]
  rw [hd] at h
  exact h.symm

theorem marks_all_applied :
    ∀ (l : List (Option AppliedKind)) (C : List Seen), l.length = C.length →
      (l.map Option.isNone = C.map (fun _ => false) ↔ l.all Option.isSome = true)
  | [], [], _ => by simp
  | [], _ :: _, h => by simp at h
  | _ :: _, [], h => by simp at h
  | k :: l, _ :: C, h => by
    have ih := marks_all_applied l C (by simpa using h)
    cases k <;> simp [ih]

/-- On lists alone: a list of marks `A ++ (l's marks) ++ R` is `A' ++ (all applied) ++ R` exactly when `A = A'` and
    every kind of `l` is some. -/
theorem marks_insert {A A' R : List Bool} {l : List (Option AppliedKind)} {C : List Seen}
    (hA : A.length = A'.length) (hl : l.length = C.length) :
    A ++ (l.map Option.isNone ++ R) = A' ++ ((C.map fun _ => false) ++ R) ↔ l.all Option.isSome = true ∧ A = A' := by
  constructor
  · intro h
    obtain ⟨h1, h2⟩ := List.append_inj h hA
    have h3 := List.append_inj_left h2 (by simp [hl])
    exact ⟨(marks_all_applied l C hl).mp h3, h1⟩
  · rintro ⟨h1, rfl⟩
    rw [(marks_all_applied l C hl).mpr h1]

/-- Putting chords `C` in front of the chords `Q` (a target and what follows it), after the chords `P`: the chords left
    are those left before, with the chords of `C` applied, exactly when every chord of `C` is applied and every chord of
    `P` is left in both charts or applied in both. The roles of `Q` never change (`applied_suffix`); a chord of `P` may
    (G7 before C is applied, before Dm7 G7 C it is left; A7 the other way): the condition on `P` cannot be dropped.
    For every chart. -/
theorem left_after_insert (P C Q : List Seen) :
    leftMarks (P ++ (C ++ Q)) = (leftMarks (P ++ Q)).take P.length ++ (C.map fun _ => false) ++ leftMarks Q ↔
      ((appliedOn (C ++ Q)).take C.length).all Option.isSome = true ∧
        (leftMarks (P ++ (C ++ Q))).take P.length = (leftMarks (P ++ Q)).take P.length := by
  have hP := leftMarks_split P (C ++ Q)
  have hC := leftMarks_split C Q
  have lenP : ((leftMarks (P ++ (C ++ Q))).take P.length).length = ((leftMarks (P ++ Q)).take P.length).length := by
    simp [leftMarks_length]
  have lenC : ((appliedOn (C ++ Q)).take C.length).length = C.length := by simp [appliedOn_length]
  have hCm : (leftMarks (C ++ Q)).take C.length = ((appliedOn (C ++ Q)).take C.length).map Option.isNone := by
    simp [leftMarks, List.map_take]
  have hL : leftMarks (P ++ (C ++ Q)) = (leftMarks (P ++ (C ++ Q))).take P.length ++
      (((appliedOn (C ++ Q)).take C.length).map Option.isNone ++ leftMarks Q) := by
    rw [← hCm, ← hC]; exact hP
  rw [List.append_assoc, marks_insert lenP lenC |>.symm.trans (by rw [← hL])]

/-- The examples, in C (home 0): Cmaj7 Am7 D7 Gm7 C7 Fmaj7 and the same with tritone substitutes, Cmaj7 Am7 A♭7 Gm7
    G♭7 Fmaj7, leave Cmaj7 and Fmaj7; Fm7 B♭7 C, the backdoor dominant with its ii; G7 Am, the false ending, nothing;
    with triads, C Am Dm G C reads only V of the home and its ii, E Am the applied dominant (its G♯), C F nothing; Dm7/G
    C and B° C an applied dominant by rules 2 and 3; Am7 Dm9 D♭7♭5 C, a turnaround's partial tritone substitution;
    C Dm7 G7 as a loop, a ii-V applied to the first chord; G7 C, then G7 Dm7 G7 C (the first G7 left), and A7 C, then
    A7 Dm7 G7 C (A7 applied). -/
theorem applied_examples :
    leftOf (applied [(0, Quality.maj7.tones, 0), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (7, Quality.m7.tones, 7), (0, Quality.dom7.tones, 0), (5, Quality.maj7.tones, 5)]) = [0, 5] ∧
    applied [(0, Quality.maj7.tones, 0), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (7, Quality.m7.tones, 7), (0, Quality.dom7.tones, 0), (5, Quality.maj7.tones, 5)] =
      [none, some .ii, some .dominant, some .ii, some .dominant, none] ∧
    applied [(0, Quality.maj7.tones, 0), (9, Quality.m7.tones, 9), (8, Quality.dom7.tones, 8),
      (7, Quality.m7.tones, 7), (6, Quality.dom7.tones, 6), (5, Quality.maj7.tones, 5)] =
      [none, some .ii, some .tritone, some .ii, some .tritone, none] ∧
    applied [(5, Quality.m7.tones, 5), (10, Quality.dom7.tones, 10), (0, Quality.maj.tones, 0)] =
      [some .ii, some .backdoor, none] ∧
    applied [(7, Quality.dom7.tones, 7), (9, Quality.min.tones, 9)] = [none, none] ∧
    applied [(0, Quality.maj.tones, 0), (9, Quality.min.tones, 9), (2, Quality.min.tones, 2),
      (7, Quality.maj.tones, 7), (0, Quality.maj.tones, 0)] = [none, none, some .ii, some .dominant, none] ∧
    applied [(4, Quality.maj.tones, 4), (9, Quality.min.tones, 9)] = [some .dominant, none] ∧
    applied [(0, Quality.maj.tones, 0), (5, Quality.maj.tones, 5)] = [none, none] ∧
    applied [(2, Quality.m7.tones, 7), (0, Quality.maj.tones, 0)] = [some .dominant, none] ∧
    applied [(11, Quality.dim.tones, 11), (0, Quality.maj.tones, 0)] = [some .dominant, none] ∧
    applied [(9, Quality.m7.tones, 9), (2, Quality.m9.tones, 2), (1, Quality.dom7b5.tones, 1),
      (0, Quality.maj.tones, 0)] = [none, some .ii, some .tritone, none] ∧
    appliedLoop [(0, Quality.maj.tones, 0), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7)] =
      [none, some .ii, some .dominant] ∧
    applied [(7, Quality.dom7.tones, 7), (0, Quality.maj.tones, 0)] = [some .dominant, none] ∧
    applied [(7, Quality.dom7.tones, 7), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)] = [none, some .ii, some .dominant, none] ∧
    applied [(9, Quality.dom7.tones, 9), (0, Quality.maj.tones, 0)] = [none, none] ∧
    applied [(9, Quality.dom7.tones, 9), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)] = [some .dominant, some .ii, some .dominant, none] := by decide

/-! ### The key told minor

With the key minor, a chord of the minor family on the minor home is never an applied ii: in A minor, Am7 D7 is the
home chord going to a dominant on the fourth degree (i → IV), not a ii-V of G. No other chord's kind depends on whether
a chord is an applied ii, so the kind is dropped on that chord alone (`homeLeft`). The Python: `moves._home_left`,
`applied_by_chord(..., minor=True)`.
-/

/-- The kind kept for the chord `s`, the key minor or not: none for an applied ii on the minor home's minor chord. -/
def homeLeft (minor : Bool) (s : Seen) (k : Option AppliedKind) : Option AppliedKind :=
  if minor && k == some .ii && s.1 == minorHome && family s.2.1 == some .minor then none else k

/-- The applied chords of a chart in a key told minor or not, held chords merged. -/
def appliedIn (minor : Bool) (cs : List Seen) : List (Option AppliedKind) :=
  let m := mergeHeld cs
  (m.zip (appliedOn m)).map fun (s, k) => homeLeft minor s k

/-- The same read as a loop. -/
def appliedLoopIn (minor : Bool) (cs : List Seen) : List (Option AppliedKind) :=
  (((mergeHeld cs).zip (appliedLoop cs))).map fun (s, k) => homeLeft minor s k

theorem homeLeft_major (s : Seen) (k : Option AppliedKind) : homeLeft false s k = k := by
  simp [homeLeft]

theorem map_snd_zip {α β : Type} : ∀ (l : List α) (m : List β), m.length ≤ l.length → (l.zip m).map Prod.snd = m
  | _, [], _ => by simp
  | [], _ :: _, h => by simp at h
  | _ :: l, _ :: m, h => by simp [map_snd_zip l m (by simpa using h)]

/-- In a major key nothing changes, for every chart, as a line and as a loop. -/
theorem applied_in_major (cs : List Seen) : appliedIn false cs = applied cs ∧ appliedLoopIn false cs = appliedLoop cs := by
  constructor
  · simp only [appliedIn, homeLeft_major]
    exact map_snd_zip _ _ (by simp [appliedOn_length])
  · simp only [appliedLoopIn, homeLeft_major]
    exact map_snd_zip _ _ (by simp only [appliedLoop, List.length_take]; exact Nat.min_le_left _ _)

/-- In a minor key a chord's kind is the same, or it was an applied ii and is dropped. -/
theorem home_left_only (s : Seen) (k : Option AppliedKind) :
    homeLeft true s k = k ∨ (k = some .ii ∧ homeLeft true s k = none) := by
  unfold homeLeft
  split
  · rename_i h
    right
    refine ⟨?_, rfl⟩
    cases k with
    | none => simp at h
    | some a => cases a <;> simp_all
  · left; rfl

/-- In A minor (home C, the minor home 9): Am7 D7 G is no ii-V of G, Am D7 neither, and Bm7♭5 E7 Am keeps its ii; in C
    major Am7 D7 G is one; Am7 held twice before D7 is dropped as one chord; as a loop, Dm7 G7 Am7 D7 keeps the ii of
    G7 (left itself) and drops Am7's. -/
theorem minor_home_examples :
    appliedIn true [(9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2), (7, Quality.maj.tones, 7)] =
      [none, some .dominant, none] ∧
    appliedIn false [(9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2), (7, Quality.maj.tones, 7)] =
      [some .ii, some .dominant, none] ∧
    appliedIn true [(9, Quality.min.tones, 9), (2, Quality.dom7.tones, 2)] = [none, none] ∧
    appliedIn true [(11, Quality.m7b5.tones, 11), (4, Quality.dom7.tones, 4), (9, Quality.min.tones, 9)] =
      [some .ii, some .dominant, none] ∧
    appliedIn true [(9, Quality.m7.tones, 9), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2)] = [none, none] ∧
    appliedLoopIn true [(2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7), (9, Quality.m7.tones, 9),
      (2, Quality.dom7.tones, 2)] = [some .ii, none, none, none] := by decide

/-! ### A chord applied to a chord that is not next to it

`applied` reads each chord against the next only, once: in C, D7 Dm7 G7 C leaves D7, compared with Dm7 alone. The second
reading (`appliedAcross`) keeps every kind `applied` gives, each with the next chord as its target, and tries a chord it
leaves against the chords its neighbour leads to: the next chord, then the chord that one is applied to, then the chord
that one is applied to, along the chain (`searchAcross`); the first for which a test holds is its target. The tests are
`applied`'s (`kindOn`): one of the three dominant kinds against the candidate's readings, else the applied ii, measured
from the candidate's `heads` with the kind this reading gives it, an applied ii's heads being its dominant readings as
in `applied` (`dominantOf`). Computed from the last chord to the first: each chord's kind and the distance to its target
(`Target`). With the key minor the minor home's minor chord is left (`homeLeft`) before the chords in front read it, so it
ends a chain. As a loop, read twice and the first copy kept, a chord is tried only against the n − 1 chords after it.

Why this shape: every chord between a chord and its target is itself applied, directly or through others, to that
target (`AppliedThrough`, `Nested`), so no two arrows cross. In the grammar of Rohrmeier ("The Syntax of Jazz Harmony",
2020, p. 18), rules (5) and (9) each rewrite a chord into a chord before it and itself; used one after the other on G7
they give D7 Dm7 G7 (this derivation is ours; the Python cites the rules).

Proved: it extends the one pass, for every chart, as a line or a loop, the key minor or not: wherever `applied` gives a
kind, the same kind with the next chord as target (`across_extends`, `across_extends_loop`); for every chart, every
target is later in the chart and every chord strictly between a chord and its target is applied, directly or through
others, to that target (`across_between`, `across_between_line`); the last chord of a line is left
(`across_last_left`); the chords in front change nothing after them (`across_suffix`); with the key major the flag
changes nothing (`across_in_major`); six shapes of chords applied across others before every target on every root
(`across_shapes`); the examples, with what `applied` leaves beside them (`across_examples`). The Python:
`moves.applied_across`, `names_applied_across`; the words are Python only. Nothing here depends on there being 12 notes
but the tests it reuses.
-/

/-- A chord's kind and the distance to the chord it is applied to (1: the next), none for a chord left. -/
abbrev Target := Option (AppliedKind × Nat)

/-- The kind a chord's heads are measured with (`heads`): its kind when it is one of the three dominant kinds, else
    none (an applied ii or a chord left: its dominant readings, as in `applied`). -/
def dominantOf : Target → Option AppliedKind
  | some (.ii, _) => none
  | some (k, _) => some k
  | none => none

/-- The kind of the chord `a` (its readings `ra`) before the chord `b` (its readings `rb`), b being of the kind `kb`
    before a chord with the readings `rc`: one of the three dominant kinds, in their order, else the applied ii. -/
def kindOn (a : Seen) (ra : List Reading) (b : Seen) (rb rc : List Reading) (kb : Option AppliedKind) :
    Option AppliedKind :=
  match firstKind a ra rb with
  | some k => some k
  | none => if appliedIi ra (heads b rb rc kb) kb then some .ii else none

/-- `kindBefore`, the one pass, is `kindOn` against the next chord, the one after it read for its heads. -/
theorem kindBefore_kindOn (a b c : Seen) (ra rb rc : List Reading) (more : List (Seen × List Reading)) :
    kindBefore a ra ((b, rb) :: (c, rc) :: more) = kindOn a ra b rb rc (firstKind b rb rc) := rfl

/-- Whether a distance is allowed: any on a line (`none`), less than n in a loop of n chords. -/
def within : Option Nat → Nat → Bool
  | none, _ => true
  | some n, d => d < n

/-- The readings of the chord at `c` in `rest`, none past the end. -/
def readingsAt (rest : List (Seen × List Reading)) (c : Nat) : List Reading := ((rest[c]?).map Prod.snd).getD []

/-- The readings of the target of the chord at `c` (its target `t`), none for a chord left. -/
def targetReadings (rest : List (Seen × List Reading)) (c : Nat) : Target → List Reading
  | some (_, d) => readingsAt rest (c + d)
  | none => []

/-- The target of the chord `a` (its readings `ra`) tried against the chords `rest` after it, whose targets are `ks`:
    from the candidate at `c` (0: the next chord), the first for which `kindOn` holds, else the chord that candidate is
    applied to; none at a chord left, past the end, or at a distance `w` does not allow. `f` bounds the steps (as many
    as the chords after `a` are enough: each step goes further). -/
def searchAcross (a : Seen) (ra : List Reading) (rest : List (Seen × List Reading)) (ks : List Target)
    (w : Option Nat) : Nat → Nat → Target
  | 0, _ => none
  | f + 1, c =>
    if within w (c + 1) then
      match rest[c]? with
      | none => none
      | some (b, rb) =>
        match kindOn a ra b rb (targetReadings rest c (ks[c]?.getD none)) (dominantOf (ks[c]?.getD none)) with
        | some k => some (k, c + 1)
        | none => match ks[c]?.getD none with
          | some (_, d) => searchAcross a ra rest ks w f (c + d)
          | none => none
    else none

/-- The one pass's kind with the next chord as target, else `searchAcross`. -/
def targetOf (a : Seen) (ra : List Reading) (rest : List (Seen × List Reading)) (ks : List Target) (w : Option Nat) :
    Target :=
  match kindBefore a ra rest with
  | some k => some (k, 1)
  | none => searchAcross a ra rest ks w rest.length 0

/-- The target of the chord `a` before the chords `rest` (their targets `ks`): `targetOf`, then `keep` (the minor home
    left, or nothing changed). -/
def kindAcross (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (a : Seen) (ra : List Reading)
    (rest : List (Seen × List Reading)) (ks : List Target) : Target :=
  match targetOf a ra rest ks w with
  | none => none
  | some (k, d) => (keep a (some k)).map fun k' => (k', d)

/-- Each chord's target, from the last chord to the first. -/
def acrossFrom (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    List (Seen × List Reading) → List Target
  | [] => []
  | (a, ra) :: rest => kindAcross keep w a ra rest (acrossFrom keep w rest) :: acrossFrom keep w rest

/-- On chords already merged, each with its readings. -/
def acrossWith (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (cs : List Seen) :
    List Target :=
  acrossFrom keep w (cs.zip (readingsOf cs))

/-- The second reading on chords already merged. -/
def appliedAcrossOn (cs : List Seen) : List Target := acrossWith (fun _ k => k) none cs

/-- The second reading of a chart, held chords merged. -/
def appliedAcross (cs : List Seen) : List Target := appliedAcrossOn (mergeHeld cs)

/-- The same read as a loop: the chords read twice, the first copy kept, a target less than n chords on. -/
def appliedAcrossLoop (cs : List Seen) : List Target :=
  let m := mergeHeld cs
  (acrossWith (fun _ k => k) (some m.length) (m ++ m)).take m.length

/-- The second reading in a key told minor or not. -/
def appliedAcrossIn (minor : Bool) (cs : List Seen) : List Target := acrossWith (homeLeft minor) none (mergeHeld cs)

/-- The same read as a loop. -/
def appliedAcrossLoopIn (minor : Bool) (cs : List Seen) : List Target :=
  let m := mergeHeld cs
  (acrossWith (homeLeft minor) (some m.length) (m ++ m)).take m.length

/-- The indices of the chords left. -/
def acrossLeft (ks : List Target) : List Nat := leftOf (ks.map fun t => t.map Prod.fst)

theorem acrossFrom_length (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    ∀ l : List (Seen × List Reading), (acrossFrom keep w l).length = l.length
  | [] => rfl
  | (_, _) :: l => by simp [acrossFrom, acrossFrom_length keep w l]

/-- One target, or none, per chord. -/
theorem acrossWith_length (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (cs : List Seen) :
    (acrossWith keep w cs).length = cs.length := by
  simp [acrossWith, acrossFrom_length, readingsOf_length]

/-- A chord's target comes before the targets of the chords after it, which depend on those chords only. -/
theorem acrossWith_cons (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (s : Seen)
    (cs : List Seen) :
    acrossWith keep w (s :: cs) =
      kindAcross keep w s ((readingsOf (s :: cs)).headD []) (cs.zip (readingsOf cs)) (acrossWith keep w cs) ::
        acrossWith keep w cs := by
  simp [acrossWith, readingsOf, acrossFrom]

/-- The chords in front change nothing after them: the targets of the chords from any chord on depend on those chords
    only, for every chart, as a line or in a loop's doubled chords, the key minor or not. -/
theorem across_suffix (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    ∀ P Q : List Seen, (acrossWith keep w (P ++ Q)).drop P.length = acrossWith keep w Q
  | [], _ => rfl
  | p :: P, Q => by
    rw [List.cons_append, acrossWith_cons, List.length_cons, List.drop_succ_cons]
    exact across_suffix keep w P Q

/-- The last chord is always left: nothing comes after it. -/
theorem across_last_left (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    ∀ cs : List Seen, cs ≠ [] → (acrossWith keep w cs).getLast? = some none
  | [], h => absurd rfl h
  | [s], _ => by rw [acrossWith_cons]; rfl
  | s :: t :: rest, _ => by
    rw [acrossWith_cons, List.getLast?_cons, across_last_left keep w (t :: rest) (List.cons_ne_nil _ _)]
    rfl

/-- Where the one pass gives a chord a kind, this reading gives it the same kind (then `keep`) with the next chord as
    target. -/
theorem acrossFrom_extends (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    ∀ (l : List (Seen × List Reading)) (i : Nat) (k : AppliedKind), (appliedFrom l)[i]? = some (some k) →
      ∃ s r, l[i]? = some (s, r) ∧ (acrossFrom keep w l)[i]? = some ((keep s (some k)).map fun k' => (k', 1))
  | [], _, _, h => by simp [appliedFrom] at h
  | (a, ra) :: rest, 0, k, h => by
    simp only [appliedFrom, List.getElem?_cons_zero, Option.some.injEq] at h
    refine ⟨a, ra, rfl, ?_⟩
    simp [acrossFrom, kindAcross, targetOf, h]
  | (a, ra) :: rest, i + 1, k, h => by
    simp only [appliedFrom, List.getElem?_cons_succ] at h
    obtain ⟨s, r, h1, h2⟩ := acrossFrom_extends keep w rest i k h
    exact ⟨s, r, by simpa using h1, by simpa [acrossFrom] using h2⟩

theorem homeLeft_none (minor : Bool) (s : Seen) : homeLeft minor s none = none := by
  simp [homeLeft]

/-- The one pass extended, for every chart read as a line, the key minor or not: where `appliedIn` gives a chord a kind,
    `appliedAcrossIn` gives it the same kind with the next chord as target. -/
theorem acrossWith_extends (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (L : List Seen)
    (i : Nat) (s : Seen) (k : AppliedKind) (hs : L[i]? = some s) (h : (appliedOn L)[i]? = some (some k)) :
    (acrossWith keep w L)[i]? = some ((keep s (some k)).map fun k' => (k', 1)) := by
  obtain ⟨s', r, h1, h2⟩ := acrossFrom_extends keep w (L.zip (readingsOf L)) i k h
  have e : s' = s := by
    have := (List.getElem?_zip_eq_some.mp h1).1
    rw [hs] at this
    exact (Option.some.inj this).symm
  subst e
  exact h2

theorem across_extends (minor : Bool) (cs : List Seen) (i : Nat) (k : AppliedKind) :
    (appliedIn minor cs)[i]? = some (some k) → (appliedAcrossIn minor cs)[i]? = some (some (k, 1)) := by
  intro h
  simp only [appliedIn, List.getElem?_map] at h
  rcases hz : ((mergeHeld cs).zip (appliedOn (mergeHeld cs)))[i]? with _ | ⟨s, ko⟩
  · rw [hz] at h; cases h
  · rw [hz] at h
    simp only [Option.map_some, Option.some.injEq] at h
    cases ko with
    | none => rw [homeLeft_none] at h; cases h
    | some k0 =>
      obtain ⟨hs, ha⟩ := List.getElem?_zip_eq_some.mp hz
      simp only [appliedAcrossIn]
      rw [acrossWith_extends _ _ _ i s k0 hs ha, h]
      rfl

/-- The same for every chart read as a loop. -/
theorem across_extends_loop (minor : Bool) (cs : List Seen) (i : Nat) (k : AppliedKind) :
    (appliedLoopIn minor cs)[i]? = some (some k) → (appliedAcrossLoopIn minor cs)[i]? = some (some (k, 1)) := by
  intro h
  simp only [appliedLoopIn, List.getElem?_map] at h
  rcases hz : ((mergeHeld cs).zip (appliedLoop cs))[i]? with _ | ⟨s, ko⟩
  · rw [hz] at h; cases h
  · rw [hz] at h
    simp only [Option.map_some, Option.some.injEq] at h
    cases ko with
    | none => rw [homeLeft_none] at h; cases h
    | some k0 =>
      obtain ⟨hs, ha⟩ := List.getElem?_zip_eq_some.mp hz
      have hi : i < (mergeHeld cs).length := (List.getElem?_eq_some_iff.mp hs).1
      simp only [appliedLoop, List.getElem?_take, hi, ite_true] at ha
      have hs2 : (mergeHeld cs ++ mergeHeld cs)[i]? = some s := by
        rw [List.getElem?_append_left hi]; exact hs
      simp only [appliedAcrossLoopIn, List.getElem?_take, hi, ite_true]
      rw [acrossWith_extends _ _ _ i s k0 hs2 ha, h]
      rfl

/-- In a major key nothing changes, for every chart, as a line and as a loop. -/
theorem across_in_major (cs : List Seen) :
    appliedAcrossIn false cs = appliedAcross cs ∧ appliedAcrossLoopIn false cs = appliedAcrossLoop cs := by
  have h : homeLeft false = fun _ k => k := by
    funext s k; exact homeLeft_major s k
  simp [appliedAcrossIn, appliedAcrossLoopIn, appliedAcross, appliedAcrossOn, appliedAcrossLoop, h]

/-- The chord `m` is applied, directly or through others, to the chord `t`: by its own target, or through a chord it
    is applied to so. -/
inductive AppliedThrough (ks : List Target) : Nat → Nat → Prop
  | step {i : Nat} {k : AppliedKind} {d : Nat} : ks[i]? = some (some (k, d)) → AppliedThrough ks i (i + d)
  | trans {i j t : Nat} : AppliedThrough ks i j → AppliedThrough ks j t → AppliedThrough ks i t

/-- Every target is later in the chart, and every chord strictly between a chord and its target is applied, directly
    or through others, to that target. -/
def Nested (ks : List Target) : Prop :=
  ∀ i k d, ks[i]? = some (some (k, d)) → 0 < d ∧ i + d < ks.length ∧
    ∀ m, i < m → m < i + d → AppliedThrough ks m (i + d)

theorem appliedThrough_cons {ks : List Target} (x : Target) {m t : Nat} (h : AppliedThrough ks m t) :
    AppliedThrough (x :: ks) (m + 1) (t + 1) := by
  induction h with
  | @step i k d hi =>
    have : (x :: ks)[i + 1]? = some (some (k, d)) := by simpa using hi
    have e : i + d + 1 = i + 1 + d := by omega
    rw [e]; exact .step this
  | trans _ _ ih1 ih2 => exact .trans ih1 ih2

/-- What `searchAcross` finds: a target at least as far as where it starts, inside the chords after, every chord on the
    way applied to it, directly or through others. -/
theorem searchAcross_nested (a : Seen) (ra : List Reading) (rest : List (Seen × List Reading)) (ks : List Target)
    (w : Option Nat) (hn : Nested ks) :
    ∀ f c k x, searchAcross a ra rest ks w f c = some (k, x) →
      ∃ t, x = t + 1 ∧ c ≤ t ∧ t < rest.length ∧ ∀ m, c ≤ m → m < t → AppliedThrough ks m t := by
  intro f
  induction f with
  | zero => intro c k x h; simp [searchAcross] at h
  | succ f ih =>
    intro c k x h
    unfold searchAcross at h
    split at h
    · split at h
      · cases h
      · rename_i b rb hc
        have hcl : c < rest.length := (List.getElem?_eq_some_iff.mp hc).1
        split at h
        · simp only [Option.some.injEq, Prod.mk.injEq] at h
          exact ⟨c, h.2.symm, Nat.le_refl _, hcl, fun m h1 h2 => absurd h2 (by omega)⟩
        · split at h
          · rename_i _ k0 d hkb
            have hks : ks[c]? = some (some (k0, d)) := by
              cases e : ks[c]? with
              | none => rw [e] at hkb; cases hkb
              | some v => rw [e] at hkb; simp only [Option.getD_some] at hkb; rw [hkb]
            obtain ⟨hd, _, hbetw⟩ := hn c k0 d hks
            obtain ⟨t, hx, hct, htl, hall⟩ := ih (c + d) k x h
            refine ⟨t, hx, by omega, htl, ?_⟩
            intro m hm1 hm2
            have reach : ∀ m', c ≤ m' → m' < c + d → AppliedThrough ks m' (c + d) := by
              intro m' h1 h2
              rcases Nat.eq_or_lt_of_le h1 with e | lt
              · subst e; exact .step hks
              · exact hbetw m' lt h2
            by_cases hm : m < c + d
            · rcases Nat.eq_or_lt_of_le hct with e | lt
              · rw [← e]; exact reach m hm1 hm
              · exact .trans (reach m hm1 hm) (hall (c + d) (Nat.le_refl _) lt)
            · exact hall m (by omega) hm2
          · cases h
    · cases h

/-- For every list with its readings, the targets are nested. -/
theorem acrossFrom_nested (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) :
    ∀ l : List (Seen × List Reading), Nested (acrossFrom keep w l)
  | [] => by intro i k d h; simp [acrossFrom] at h
  | (a, ra) :: rest => by
    have ih := acrossFrom_nested keep w rest
    have hl : (acrossFrom keep w rest).length = rest.length := acrossFrom_length keep w rest
    intro i k d h
    simp only [acrossFrom] at h ⊢
    cases i with
    | zero =>
      simp only [List.getElem?_cons_zero, Option.some.injEq] at h
      unfold kindAcross at h
      split at h
      · cases h
      · rename_i k0 d0 ht
        have hd : d0 = d := by
          cases e : keep a (some k0) with
          | none => rw [e] at h; cases h
          | some k1 => rw [e] at h; simp only [Option.map_some, Option.some.injEq, Prod.mk.injEq] at h; exact h.2
        subst hd
        unfold targetOf at ht
        split at ht
        · rename_i k1 hk
          simp only [Option.some.injEq, Prod.mk.injEq] at ht
          obtain ⟨_, rfl⟩ := ht
          have hne : rest ≠ [] := by
            intro e; subst e; simp [kindBefore] at hk
          have : 0 < rest.length := List.length_pos_iff.mpr hne
          refine ⟨by omega, by simp [hl]; omega, fun m h1 h2 => absurd h2 (by omega)⟩
        · obtain ⟨t, hx, _, htl, hall⟩ := searchAcross_nested a ra rest _ w ih _ 0 k0 d0 ht
          subst hx
          refine ⟨by omega, by simp [hl]; omega, ?_⟩
          intro m h1 h2
          obtain ⟨m', rfl⟩ : ∃ m', m = m' + 1 := ⟨m - 1, by omega⟩
          have e : 0 + (t + 1) = t + 1 := by omega
          rw [e]
          exact appliedThrough_cons _ (hall m' (Nat.zero_le _) (by omega))
    | succ i =>
      simp only [List.getElem?_cons_succ] at h
      obtain ⟨hd, hlt, hb⟩ := ih i k d h
      refine ⟨hd, by simp; omega, ?_⟩
      intro m h1 h2
      obtain ⟨m', rfl⟩ : ∃ m', m = m' + 1 := ⟨m - 1, by omega⟩
      have e : i + 1 + d = i + d + 1 := by omega
      rw [e]
      exact appliedThrough_cons _ (hb m' (by omega) (by omega))

/-- For every chart, as a line or in a loop's doubled chords, the key minor or not: every target is later in the chart,
    and every chord strictly between a chord and its target is applied, directly or through others, to that target. -/
theorem across_between (keep : Seen → Option AppliedKind → Option AppliedKind) (w : Option Nat) (cs : List Seen) :
    Nested (acrossWith keep w cs) := acrossFrom_nested keep w _

/-- The same said of a chart read as a line, the key minor or not. -/
theorem across_between_line (minor : Bool) (cs : List Seen) : Nested (appliedAcrossIn minor cs) :=
  across_between _ _ _

/-- Six shapes of chords applied across others before a target on x, as (distance up from x, quality), with each
    chord's kind and distance to its target: [II7, ii m7, V7] (D7 Dm7 G7 before C), [V7, ii m7, V7], [VI7, vi m7, II7,
    ii m7, V7], [♭II7, ii m7, V7], [♭VII7, iv m7, ♭VII7] (a major target), [ii m7, vi m7, II7, V7]. -/
def acrossShapes : List (List (PC × Quality) × List Target) :=
  [([(2, .dom7), (2, .m7), (7, .dom7)], [some (.dominant, 2), some (.ii, 1), some (.dominant, 1)]),
   ([(7, .dom7), (2, .m7), (7, .dom7)], [some (.dominant, 3), some (.ii, 1), some (.dominant, 1)]),
   ([(9, .dom7), (9, .m7), (2, .dom7), (2, .m7), (7, .dom7)],
    [some (.dominant, 2), some (.ii, 1), some (.dominant, 2), some (.ii, 1), some (.dominant, 1)]),
   ([(1, .dom7), (2, .m7), (7, .dom7)], [some (.tritone, 3), some (.ii, 1), some (.dominant, 1)]),
   ([(10, .dom7), (5, .m7), (10, .dom7)], [some (.backdoor, 3), some (.ii, 1), some (.backdoor, 1)]),
   ([(2, .m7), (9, .m7), (2, .dom7), (7, .dom7)], [some (.ii, 3), some (.ii, 1), some (.dominant, 1), some (.dominant, 1)])]

/-- The targets of the shapes: major, minor and dominant chords; the backdoor dominant's, major ones only. -/
def acrossTargets (ks : List Target) : List Quality :=
  if ks.contains (some (.backdoor, 1)) then [.maj, .maj7] else [.maj, .maj7, .min, .m7, .dom7]

/-- For every root and every target, each shape comes out with its kinds and targets and leaves only the target. -/
theorem across_shapes : ∀ x : PC, (acrossShapes.all fun (s, ks) => (acrossTargets ks).all fun q =>
    appliedAcrossOn (shapeChart x s q) == ks ++ [none]) = true := by
  decide

/-- The examples, in C (home 0), each with what `applied` leaves beside it: D7 Dm7 G7 C leaves C (D7 the applied
    dominant of G7, across Dm7; `applied` leaves D7 C); A7 Am7 D7 Dm7 G7 C leaves C (`applied`: A7 D7 C); G7 Dm7 G7 C
    leaves C (the first G7 applied to C, across Dm7 G7; `applied`: G7 C); D♭7 Dm7 G7 C, the tritone substitute across
    Dm7 G7; C D7 E7 Am, nothing new (D7 left: its chain ends at Am, left); as a loop, Dm7 G7 C D7: D7 the applied
    dominant of G7 across Dm7, round the end, and Dm7 G7: G7 is never tried against itself; in A minor, A7 Am7 D7 G: the
    minor home's Am7 left ends the chain, A7 is left, while in C major A7 is the applied dominant of D7, across Am7. -/
theorem across_examples :
    appliedAcross [(2, Quality.dom7.tones, 2), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)] = [some (.dominant, 2), some (.ii, 1), some (.dominant, 1), none] ∧
    acrossLeft (appliedAcross [(2, Quality.dom7.tones, 2), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)]) = [3] ∧
    leftOf (applied [(2, Quality.dom7.tones, 2), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)]) = [0, 3] ∧
    appliedAcross [(9, Quality.dom7.tones, 9), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7), (0, Quality.maj.tones, 0)] =
      [some (.dominant, 2), some (.ii, 1), some (.dominant, 2), some (.ii, 1), some (.dominant, 1), none] ∧
    leftOf (applied [(9, Quality.dom7.tones, 9), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7), (0, Quality.maj.tones, 0)]) = [0, 2, 5] ∧
    appliedAcross [(7, Quality.dom7.tones, 7), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)] = [some (.dominant, 3), some (.ii, 1), some (.dominant, 1), none] ∧
    leftOf (applied [(7, Quality.dom7.tones, 7), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)]) = [0, 3] ∧
    appliedAcross [(1, Quality.dom7.tones, 1), (2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7),
      (0, Quality.maj.tones, 0)] = [some (.tritone, 3), some (.ii, 1), some (.dominant, 1), none] ∧
    appliedAcross [(0, Quality.maj.tones, 0), (2, Quality.dom7.tones, 2), (4, Quality.dom7.tones, 4),
      (9, Quality.min.tones, 9)] = [none, none, some (.dominant, 1), none] ∧
    appliedAcrossLoop [(2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7), (0, Quality.maj.tones, 0),
      (2, Quality.dom7.tones, 2)] = [some (.ii, 1), some (.dominant, 1), none, some (.dominant, 2)] ∧
    appliedAcrossLoop [(2, Quality.m7.tones, 2), (7, Quality.dom7.tones, 7)] = [some (.ii, 1), none] ∧
    appliedAcrossIn true [(9, Quality.dom7.tones, 9), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (7, Quality.maj.tones, 7)] = [none, none, some (.dominant, 1), none] ∧
    appliedAcrossIn false [(9, Quality.dom7.tones, 9), (9, Quality.m7.tones, 9), (2, Quality.dom7.tones, 2),
      (7, Quality.maj.tones, 7)] = [some (.dominant, 2), some (.ii, 1), some (.dominant, 1), none] := by decide

end Moves
