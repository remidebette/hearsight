import MusicSpec.Moves

/-!
# Variations: another progression from one you have

A chart (a list of `MoveChord`, each root and bass up from the major home) becomes a new chart by one of the ways the
textbooks give, each a rule of one of three families: ADDING chords in front of a chord of the chart, which stays;
REPLACING a chord by another with the same function; ROTATING a loop. The rules, their sources and their limits are
in the Python (`hearsight/variations.py`), of which `gives`, `varOptions`, `varApply` and `turns` are the copy compared
by scripts/spec_test.py (variations.tsv on pairs of chords, variationcharts.tsv on drawn charts); the words and the
read-back to the finder are Python only.

  adding     applied V7 (`appliedV7`), both the applied ii and V7 (`iiV`), applied ii (`appliedIi`), the two in both
             forms, the ii m7 or ø7 (`gives` the form of the target's mode, `other` the second); the diatonic fifth
             (`diatonicFifth`), the plagal IV (`plagal`), the leading-tone diminished chord (`leadingToneBefore`), IV and
             ♭VI before the key's V (`ivBeforeV`, `flatViBeforeV`), the common-tone diminished seventh
             (`commonToneDim7`); an adding option that gives the chords an earlier one gives at the same place is
             offered once, under the rule listed first (`firstOnly`)
  replacing  the dominant seventh on the same root before a chord a fifth below (`appliedSeventh`), the tritone
             substitute (`tritone`), mode mixture in a major key (`modeMixture`, by degree), the leading-tone chord
             (`leadingTone`), ii for IV (`iiForIv`), the backdoor dominant and ♭VII for V (`flatViiForV`), V for VII in
             a minor key (`vForFlatVii`), the interrupted cadence (`interrupted`), the eleven chord (`eleven`)
  rotating   rotation (`rotation`)

Proved: (a) the chords the adding rules put in front of a chord on any root read back, in a major key, as the applied
chords they were made as, and only the target is left (`adding_reads_back`), and in a minor key the same but where the
applied ii falls on the minor home's minor chord, which is left (`adding_reads_back_minor`); the dominant
substitutions put in place of the V7 of a chord on any root read back as their kind (`replaced_reads_back`); (b) the
tritone rule gives the dominant a tritone away, which holds the first one's third and seventh (`tritone_rule`, from
`tritone_substitute`); (c) the leading-tone chord of a V7 is the diminished seventh on its third
(`leading_tone_rootless`), which is that V7♭9 without its root (`leading_tone_is_v7b9`, from
`diminished_is_rootless`); (d) ii in place of IV holds IV's triad (its seventh), IV's maj7 (its ninth), two of its
notes (the triad) (`ii_holds_iv`); (e) mode mixture lowers the sixth degree (la to le), and IV's sevenths and ninths
also the third (mi to me), V7 only adds le (`mixture_moves`); (f) the common-tone diminished seventh holds the root,
and each other note is a half or whole step from a note of the chord (`common_tone_steps`); (g) a rotation is the
chart turned by one that many times (`rotation_turns`), turning a loop by its length gives it back (`turns_length`),
the applied chords of a loop turn with it on the examples, and not where a chord equals the next round the end, which
is merged only once turned (`loop_rotation_examples`: C G C, as a loop, reads G as V; turned to G C C, the two Cs are
one chord); (h) the interrupted cadence's chord shares two notes or more with the home chord it replaces, in a major
and a minor key (`interrupted_shares_two`); (i) the second form of the applied ii and of the ii-V reads back as the
first (`other_reads_back`, `other_reads_back_minor`, but where the m7 falls on the minor home); (j) the diatonic fifth
above each degree of the key is a degree of the key, 7 half steps up but from the seventh degree, 6
(`diatonic_fifth_degrees`), and the chord it puts in front of a dominant on a degree of the key is that dominant's
applied ii or V (`diatonic_fifth_before_dominant`); (k) the leading-tone diminished chord in front of a major, minor
or dominant chord on any root reads back as an applied dominant (`leading_tone_before_reads_back`); (l) the IV put in
front of a chord holds its root (`plagal_holds_root`); (m) the ladder, a chart
jazzed up one rung at a time (`ladder`, the Jazz tab's figure J3): C Am F G as a loop up its five rungs
(`pop_loop_ladder`), and the seventh chords and ninths it writes hold the chords they came from (`key_seventh_holds`,
`ninth_holds`). And for every chart: no option offered plays a chord twice (a
replacement equal to the chord before or after it, chords added whose first is the chord already before:
`options_never_twice`; `playedTwice` leaves it out). On 12 notes: the distances and degrees of the rules, the tables of
qualities; the order of the options, the places and the rotations are not. The words, the read-back to the finder
(where an adding option changes the chords left, measured in PLAN.md) and the reasons a rule is left out are Python
only.
-/

namespace Variations

open Moves

/-- The rules, in the order `varOptions` lists them. -/
inductive VarRule
  | appliedV7 | iiV | appliedIi | diatonicFifth | plagal | leadingToneBefore | ivBeforeV | flatViBeforeV | commonToneDim7
  | appliedSeventh | tritone | modeMixture | leadingTone | iiForIv | flatViiForV | vForFlatVii | interrupted | eleven
  | rotation
  deriving DecidableEq, Repr

def VarRule.all : List VarRule :=
  [.appliedV7, .iiV, .appliedIi, .diatonicFifth, .plagal, .leadingToneBefore, .ivBeforeV, .flatViBeforeV,
   .commonToneDim7, .appliedSeventh, .tritone, .modeMixture, .leadingTone, .iiForIv, .flatViiForV, .vForFlatVii,
   .interrupted, .eleven, .rotation]

/-- The Python's id (`variations.RuleId`). -/
def VarRule.id : VarRule → String
  | .appliedV7 => "applied-v7" | .appliedIi => "applied-ii" | .iiV => "ii-v" | .commonToneDim7 => "common-tone-dim7"
  | .diatonicFifth => "diatonic-fifth" | .plagal => "plagal" | .leadingToneBefore => "leading-tone-before"
  | .ivBeforeV => "iv-before-v" | .flatViBeforeV => "flat-vi-before-v"
  | .appliedSeventh => "applied-seventh" | .tritone => "tritone" | .modeMixture => "mode-mixture"
  | .leadingTone => "leading-tone" | .iiForIv => "ii-for-iv" | .flatViiForV => "flat-vii-for-v"
  | .vForFlatVii => "v-for-flat-vii" | .interrupted => "interrupted" | .eleven => "eleven" | .rotation => "rotation"

inductive VarGroup | adding | replacing | rotating
  deriving DecidableEq, Repr

def VarRule.group : VarRule → VarGroup
  | .appliedV7 | .appliedIi | .iiV | .commonToneDim7 | .diatonicFifth | .plagal | .leadingToneBefore | .ivBeforeV
  | .flatViBeforeV => .adding
  | .rotation => .rotating
  | _ => .replacing

/-- A rule usable on a chart: the rule, the place of the chord it acts on, the chords it gives (none for a rotation). -/
structure VarOption where
  rule : VarRule
  place : Nat
  gives : List MoveChord
  deriving DecidableEq, Repr

/-- A chord's family. -/
def famOf (c : MoveChord) : Option Family := family c.quality.tones

/-- Whether there is a chord, on the root `r`, of one of the families `fs`. -/
def isOn (c : Option MoveChord) (r : PC) (fs : List Family) : Bool :=
  match c with
  | none => false
  | some c => c.root == r && match famOf c with
    | some f => fs.contains f
    | none => false

/-- On 12 notes: a major chord with no major seventh (a triad, or with a sixth or an added ninth). -/
def plainMajor (c : MoveChord) : Bool := famOf c == some .major && !c.quality.tones.contains 11

/-- The chord as the finder sees it, read from the major home. -/
def seenOf (c : MoveChord) : Seen := (c.root, c.quality.tones, c.bass.getD c.root)

/-- On 12 notes: whether c is the V or V7 of the chord after it, as the finder reads one by c's own notes: a dominant a
    fifth above it, or a plain major chord a fifth above it for which `triadApplies` holds. -/
def vOf (c : MoveChord) (after : Option MoveChord) : Bool :=
  match after with
  | none => false
  | some a => a.root - c.root == 5 && (famOf c == some .dominant || match famOf a with
    | some f => triadApplies (seenOf c) (a.root, f, a.root)
    | none => false)

/-- Whether the chord before c is already its V or V7 (`vOf`): an adding rule is not offered there. -/
def vBefore (before : Option MoveChord) (c : MoveChord) : Bool :=
  match before with
  | some b => vOf b (some c)
  | none => false

/-- The bass of c kept under a chord of quality q on the same root when that chord holds it, else none. -/
def heldBass (c : MoveChord) (q : Quality) : Option PC :=
  match c.bass with
  | some b => if q.tones.contains (b - c.root) then some b else none
  | none => none

/-- A major chord's quality and the minor chord's that takes its place at the same level. -/
def minorOf : Quality → Option Quality
  | .maj => some .min | .maj7 => some .m7 | .maj9 => some .m9 | _ => none

/-- A minor chord's quality and the major chord's that takes its place (VI for i in minor: maj7 at the colour level). -/
def majorOf : Quality → Option Quality
  | .min => some .maj | .m7 => some .maj7 | .m9 => some .maj7 | _ => none

/-- On 12 notes: mode mixture in a major key, by degree (ii, V, IV): the quality there and its minor-mode variant. -/
def mixture (r : PC) (q : Quality) : Option Quality :=
  if r == 2 then match q with
    | .min => some .dim | .m7 => some .m7b5 | _ => none
  else if r == 7 then match q with
    | .dom7 => some .dom7b9 | .dom9 => some .dom7b9 | _ => none
  else if r == 5 then minorOf q
  else none

/-- On 12 notes: the key's seven degrees up from the major home, in the scale's order, with the triad and the seventh
    chord the key has there (a minor key's natural minor has the same notes, so the same chords). -/
def diatonic : List (PC × Quality × Quality) :=
  [(0, .maj, .maj7), (2, .min, .m7), (4, .min, .m7), (5, .maj, .maj7), (7, .maj, .dom7), (9, .min, .m7),
   (11, .dim, .m7b5)]

/-- The degree a diatonic fifth (four scale steps) above a degree of the key; none for a note outside the key. -/
def diatonicFifthOf (r : PC) : Option PC :=
  match diatonic.findIdx? (·.1 == r) with
  | some i => (diatonic[(i + 4) % 7]?).map (·.1)
  | none => none

/-- The key's chord on a degree, a triad or a seventh chord; none off the key. -/
def degreeChord (r : PC) (seventh : Bool) : Option MoveChord :=
  (diatonic.find? (·.1 == r)).map fun (_, t, s) => ⟨r, if seventh then s else t, none⟩

/-- Whether a chord has four notes or more: a rule naming a degree writes a seventh chord before it, else a triad. -/
def seventhOf (c : MoveChord) : Bool := c.quality.tones.length ≥ 4

/-- On 12 notes: what a rule gives on the chord c (the chord before it and the chord after it), the key minor or not;
    none where it is not offered. -/
def gives (rule : VarRule) (minor : Bool) (c : MoveChord) (before after : Option MoveChord) : Option (List MoveChord) :=
  let fam := famOf c
  match rule with
  | .appliedV7 =>
    if fam.isNone || vBefore before c then none else some [⟨c.root + 7, .dom7, none⟩]
  | .appliedIi =>
    let q := if isOn after (c.root + 5) [.minor] then Quality.m7b5 else .m7
    if fam == some .dominant && !isOn before (c.root + 7) [.minor, .halfDiminished] then some [⟨c.root + 7, q, none⟩]
    else none
  | .iiV =>
    let q := if fam == some .minor then Quality.m7b5 else .m7
    if (fam == some .major || fam == some .minor || fam == some .dominant) && !vBefore before c &&
        !isOn before (c.root + 2) [.minor, .halfDiminished] then
      some [⟨c.root + 2, q, none⟩, ⟨c.root + 7, .dom7, none⟩]
    else none
  | .commonToneDim7 =>
    if (fam == some .major || fam == some .dominant) && !isOn before c.root [.diminished] then
      some [⟨c.root, .dim7, none⟩]
    else none
  | .diatonicFifth =>
    if fam.isNone then none
    else match diatonicFifthOf c.root with
      | some r => (degreeChord r (seventhOf c)).map ([·])
      | none => none
  | .plagal =>
    if fam == some .minor then some [⟨c.root + 5, if seventhOf c then .m7 else .min, none⟩]
    else if fam == some .major || fam == some .dominant then
      some [⟨c.root + 5, if seventhOf c then .maj7 else .maj, none⟩]
    else none
  | .leadingToneBefore =>
    if (fam == some .major || fam == some .minor || fam == some .dominant) && !vBefore before c then
      some [⟨c.root + 11, if seventhOf c then .dim7 else .dim, none⟩]
    else none
  | .ivBeforeV =>
    if c.root == (if minor then 4 else 7) && (fam == some .major || fam == some .dominant || fam == some .suspended) then
      (degreeChord (if minor then 2 else 5) (seventhOf c)).map ([·])
    else none
  | .flatViBeforeV =>
    if c.root == (if minor then 4 else 7) && (fam == some .major || fam == some .dominant || fam == some .suspended) then
      if minor then (degreeChord 5 (seventhOf c)).map ([·])
      else some [⟨8, if seventhOf c then .maj7 else .maj, none⟩]
    else none
  | .appliedSeventh =>
    match after with
    | some a => if fam.isSome && fam != some .dominant && a.root - c.root == 5 then
        some [⟨c.root, .dom7, heldBass c .dom7⟩] else none
    | none => none
  | .tritone => if fam == some .dominant then some [⟨c.root + 6, c.quality, none⟩] else none
  | .modeMixture =>
    match mixture c.root c.quality with
    | some q => if minor then none else some [⟨c.root, q, heldBass c q⟩]
    | none => none
  | .leadingTone =>
    if !vOf c after then none
    else if fam == some .dominant then some [⟨c.root + 4, .dim7, none⟩]
    else some [⟨c.root + 4, .dim, some (c.root + 7)⟩]
  | .iiForIv =>
    match minorOf c.quality with
    | some q => if !minor && c.root == 5 && isOn after 7 [.major, .dominant, .suspended] then some [⟨2, q, none⟩]
      else none
    | none => none
  | .flatViiForV =>
    match after with
    | some a =>
      if a.root - c.root != 5 || famOf a != some .major then none
      else if fam == some .dominant then some [⟨a.root - 2, c.quality, none⟩]
      else if !minor && c.root == 7 && a.root == 0 && plainMajor c then some [⟨10, c.quality, none⟩]
      else none
    | none => none
  | .vForFlatVii =>
    if minor && c.root == 7 && plainMajor c && isOn after minorHome [.minor] then some [⟨4, c.quality, none⟩] else none
  | .interrupted =>
    let vRoot : PC := if minor then 4 else 7
    let home : PC := if minor then minorHome else 0
    let toRoot : PC := if minor then 5 else 9
    match (if minor then majorOf c.quality else minorOf c.quality), before with
    | some q, some b =>
      if c.root == home && b.root == vRoot && (famOf b == some .dominant || plainMajor b) then some [⟨toRoot, q, none⟩]
      else none
    | _, _ => none
  | .eleven =>
    if !vOf c after then none
    else if fam == some .dominant then some [⟨c.root + 7, .m7, some c.root⟩]
    else some [⟨c.root + 10, .maj, some c.root⟩]
  | .rotation => none

/-- The second form of a rule on the chord c: the applied ii and the ii-V with the ii of the other quality (m7 for ø7,
    ø7 for m7); none for every other rule. -/
def other (rule : VarRule) (minor : Bool) (c : MoveChord) (before after : Option MoveChord) : Option (List MoveChord) :=
  if rule == .appliedIi || rule == .iiV then
    match gives rule minor c before after with
    | some (ii :: rest) => some (⟨ii.root, if ii.quality == .m7b5 then .m7 else .m7b5, ii.bass⟩ :: rest)
    | _ => none
  else none

/-- Every form a rule gives on the chord c, in order. -/
def forms (rule : VarRule) (minor : Bool) (c : MoveChord) (before after : Option MoveChord) : List (List MoveChord) :=
  (gives rule minor c before after).toList ++ (other rule minor c before after).toList

/-- The chord before chord i and the chord after it; with `loop`, round the end. -/
def around (cs : List MoveChord) (i : Nat) (loop : Bool) : Option MoveChord × Option MoveChord :=
  (if i == 0 then (if loop then cs.getLast? else none) else cs[i - 1]?,
   if i + 1 < cs.length then cs[i + 1]? else if loop then cs.head? else none)

/-- Whether a step would play a chord twice: a replacing rule's chords equal to the chord before or the chord after the
    one they replace (C Am F G as a loop, C replaced by Am), or the first chord an adding rule puts in front equal to
    the chord already before (F G, F put in front of G again). -/
def playedTwice (r : VarRule) (g : List MoveChord) (before after : Option MoveChord) : Bool :=
  match r.group with
  | .replacing => g.any fun x => some x == before || some x == after
  | .adding => g.head?.isSome && g.head? == before
  | .rotating => false

/-- Whether two options are adding ones giving the same chords at the same place. -/
def sameAdding (o p : VarOption) : Bool :=
  o.rule.group == .adding && p.rule.group == .adding && o.place == p.place && o.gives == p.gives

/-- The options without an adding option that gives the chords an earlier adding option gives at the same place: the
    rule listed first, the more specific, keeps them. -/
def firstOnly (os : List VarOption) : List VarOption :=
  os.foldl (fun acc o => if acc.any (sameAdding · o) then acc else acc ++ [o]) []

/-- Every rule at every place of the chart where it can be used, by rule, then by place, then by form; a rotation from
    each chord but the first of a loop. A step that would play a chord twice (`playedTwice`) is left out, and an adding
    option already given by an earlier rule (`firstOnly`). -/
def allOptions (minor loop : Bool) (cs : List MoveChord) : List VarOption :=
  VarRule.all.flatMap fun r => (List.range cs.length).flatMap fun i =>
    if r == .rotation then (if loop && i > 0 then [⟨.rotation, i, []⟩] else [])
    else match cs[i]? with
      | none => []
      | some c =>
        let (b, a) := around cs i loop
        (forms r minor c b a).filterMap fun g => if playedTwice r g b a then none else some ⟨r, i, g⟩

def varOptions (minor loop : Bool) (cs : List MoveChord) : List VarOption :=
  firstOnly (allOptions minor loop cs)

/-- The chart an option gives, with the places of the chords added or put in place (none for a rotation). -/
def varApply (cs : List MoveChord) (o : VarOption) : List MoveChord × List Nat :=
  match o.rule.group with
  | .adding => (cs.take o.place ++ o.gives ++ cs.drop o.place, List.range' o.place o.gives.length)
  | .replacing => (cs.take o.place ++ o.gives ++ cs.drop (o.place + 1), [o.place])
  | .rotating => (cs.drop o.place ++ cs.take o.place, [])

/-! ## (a) The adding rules read back by the finder -/

/-- The chart a rule gives on a chart of one chord, the target ⟨x, q⟩: what it gives, then the target. -/
def onOne (r : VarRule) (minor : Bool) (x : PC) (q : Quality) : Option (List MoveChord) :=
  (gives r minor ⟨x, q, none⟩ none none).map (· ++ [⟨x, q, none⟩])

def dominantQualities : List Quality := Quality.every.filter (family ·.tones == some .dominant)

def iiVTargets : List Quality :=
  Quality.every.filter fun q => [some Family.major, some .minor, some .dominant].contains (family q.tones)

/-- In a major key, for every root and target, each adding rule is offered and the chords it puts in front read back as
    what they were made as, the target alone left: the applied V7 before every quality, the applied ii before every
    dominant one, the ii-V before every major, minor and dominant one. -/
theorem adding_reads_back : ∀ x : PC,
    (Quality.every.all fun q => (onOne .appliedV7 false x q).map (applied ∘ chartOf) == some [some .dominant, none]) &&
    (dominantQualities.all fun q => (onOne .appliedIi false x q).map (applied ∘ chartOf) == some [some .ii, none]) &&
    (iiVTargets.all fun q => (onOne .iiV false x q).map (applied ∘ chartOf) == some [some .ii, some .dominant, none])
      = true := by
  decide

/-- In a minor key the same, but where the applied ii falls on the minor home and is a minor chord: there it is the home
    chord, left (D7's ii Am7, G's ii-V Am7 D7 in A minor). -/
theorem adding_reads_back_minor : ∀ x : PC,
    (Quality.every.all fun q => (onOne .appliedV7 true x q).map (appliedIn true ∘ chartOf) == some [some .dominant, none]) &&
    (dominantQualities.all fun q => (onOne .appliedIi true x q).map (appliedIn true ∘ chartOf) ==
      some [if x + 7 == minorHome then none else some .ii, none]) &&
    (iiVTargets.all fun q => (onOne .iiV true x q).map (appliedIn true ∘ chartOf) ==
      some [if x + 2 == minorHome && family q.tones != some .minor then none else some .ii, some .dominant, none])
      = true := by
  decide

/-- The chart a replacing rule gives on the V7 of a target on x, then the target. -/
def onV (r : VarRule) (x : PC) (q : Quality) : Option (List MoveChord) :=
  (gives r false ⟨x + 7, .dom7, none⟩ none (some ⟨x, q, none⟩)).map (· ++ [⟨x, q, none⟩])

/-- For every root and target (major, minor or dominant; major for the backdoor dominant), the chord a dominant
    substitution puts in place of the target's V7 reads back as its kind: the tritone substitute, the leading-tone
    chord and the eleven chord as an applied dominant (rules 3 and 2), the backdoor dominant. -/
theorem replaced_reads_back : ∀ x : PC,
    (iiVTargets.all fun q => (onV .tritone x q).map (applied ∘ chartOf) == some [some .tritone, none] &&
      (onV .leadingTone x q).map (applied ∘ chartOf) == some [some .dominant, none] &&
      (onV .eleven x q).map (applied ∘ chartOf) == some [some .dominant, none]) &&
    ([Quality.maj, .maj7, .maj9].all fun q => (onV .flatViiForV x q).map (applied ∘ chartOf) == some [some .backdoor, none])
      = true := by
  decide

/-! ## (b) to (f): what the replacing and adding rules write -/

/-- (b) The tritone rule on a dominant seventh on r gives the dominant seventh a tritone away, whose third and minor
    seventh are the first one's seventh and third (`tritone_substitute`). -/
theorem tritone_rule (r : PC) (minor : Bool) (b a : Option MoveChord) :
    gives .tritone minor ⟨r, .dom7, none⟩ b a = some [⟨r + 6, .dom7, none⟩] ∧
      (Quality.dom7.tones.map (r + 6 + ·)).contains (r + 10) ∧ (Quality.dom7.tones.map (r + 6 + ·)).contains (r + 4) := by
  refine ⟨rfl, (tritone_substitute r).1, (tritone_substitute r).2.1⟩

/-- (c) The leading-tone chord of the V7 of a chord on x is the diminished seventh on x's leading note, which is that
    V7 with its ♭9 and without its root (`diminished_is_rootless`); of a V triad, the diminished triad over V's fifth. -/
theorem leading_tone_rootless : ∀ x : PC,
    gives .leadingTone false ⟨x + 7, .dom7, none⟩ none (some ⟨x, .maj, none⟩) = some [⟨x + 7 + 4, .dim7, none⟩] ∧
    gives .leadingTone false ⟨7, .maj, none⟩ none (some ⟨0, .maj, none⟩) = some [⟨11, .dim, some 2⟩] := by
  intro x
  refine ⟨?_, by decide⟩
  revert x
  decide

theorem leading_tone_is_v7b9 (x : PC) :
    sameSet (Quality.dim7.tones.map (x + 7 + 4 + ·)) ((Quality.dom7b9.tones.map (x + 7 + ·)).filter (· != x + 7)) = true :=
  (diminished_is_rootless (x + 7)).2

/-- The notes of a chord. -/
def notesOf (c : MoveChord) : List PC := c.quality.tones.map (c.root + ·)

/-- (d) ii in place of IV, before V: Dm for F, Dm7 for Fmaj7, Dm9 for Fmaj9; Dm7 holds the F triad, Dm9 holds Fmaj7,
    Dm shares two of F's notes (F, A). -/
theorem ii_holds_iv :
    [Quality.maj, .maj7, .maj9].map (fun q => gives .iiForIv false ⟨5, q, none⟩ none (some ⟨7, .dom7, none⟩)) =
      [some [⟨2, .min, none⟩], some [⟨2, .m7, none⟩], some [⟨2, .m9, none⟩]] ∧
    (notesOf ⟨5, .maj, none⟩).all (notesOf ⟨2, .m7, none⟩).contains = true ∧
    (notesOf ⟨5, .maj7, none⟩).all (notesOf ⟨2, .m9, none⟩).contains = true ∧
    ((notesOf ⟨2, .min, none⟩).filter (notesOf ⟨5, .maj, none⟩).contains).length = 2 := by
  decide

/-- The notes a chord loses and gains when it becomes another. -/
def moved (a b : MoveChord) : List PC × List PC :=
  ((notesOf a).filter (!(notesOf b).contains ·), (notesOf b).filter (!(notesOf a).contains ·))

/-- (e) Mode mixture's exact moves, in C: ii, ii7, IV lower la (A, 9) to le (A♭, 8); IV's maj7 and maj9 also mi (E, 4)
    to me (E♭, 3); V9 lowers its ninth la to le; V7 adds le, its ♭9. Nothing is offered in a minor key. -/
theorem mixture_moves :
    [((2 : PC), Quality.min), (2, .m7), (5, .maj), (5, .maj7), (5, .maj9), (7, .dom7), (7, .dom9)].map
      (fun (r, q) => (gives .modeMixture false ⟨r, q, none⟩ none none).map fun g =>
        (g.map (·.quality), moved ⟨r, q, none⟩ (g.headD ⟨r, q, none⟩))) =
      [some ([.dim], [9], [8]), some ([.m7b5], [9], [8]), some ([.min], [9], [8]), some ([.m7], [9, 4], [8, 3]),
       some ([.m9], [9, 4], [8, 3]), some ([.dom7b9], [], [8]), some ([.dom7b9], [9], [8])] ∧
    gives .modeMixture true ⟨2, .m7, none⟩ none none = none := by
  decide

/-- (f) The common-tone diminished seventh of a major or dominant chord on any root: written on that root, it holds the
    root, and each of its other notes is a half or whole step from a note of the chord. -/
theorem common_tone_steps : ∀ x : PC,
    ((Quality.every.filter fun q => family q.tones == some .major || family q.tones == some .dominant).all fun q =>
      gives .commonToneDim7 false ⟨x, q, none⟩ none none == some [⟨x, .dim7, none⟩] &&
      (notesOf ⟨x, .dim7, none⟩).contains x &&
      ((notesOf ⟨x, .dim7, none⟩).all fun n => n == x || (notesOf ⟨x, q, none⟩).any fun t =>
        t - n == 1 || t - n == 2 || n - t == 1 || n - t == 2)) = true := by
  decide

/-! ## (g) Rotation -/

/-- The chart started on its second chord. -/
def rotateOne {α : Type} : List α → List α
  | [] => []
  | a :: as => as ++ [a]

/-- The chart turned by one, k times. -/
def turns {α : Type} : Nat → List α → List α
  | 0, l => l
  | k + 1, l => turns k (rotateOne l)

/-- Turning k times (k at most the length) starts the chart on its chord k. -/
theorem turns_eq {α : Type} : ∀ (k : Nat) (l : List α), k ≤ l.length → turns k l = l.drop k ++ l.take k
  | 0, l, _ => by simp [turns]
  | k + 1, [], h => by simp at h
  | k + 1, a :: as, h => by
    have hk : k ≤ as.length := by simpa using h
    have hl : k ≤ (as ++ [a]).length := by simp; omega
    simp only [turns, rotateOne]
    rw [turns_eq k (as ++ [a]) hl, List.drop_append_of_le_length hk, List.take_append_of_le_length hk]
    simp

/-- A rotation of a chart is the chart turned by one, as many times as its place. -/
theorem rotation_turns (cs : List MoveChord) (k : Nat) (h : k ≤ cs.length) :
    (varApply cs ⟨.rotation, k, []⟩).1 = turns k cs := by
  rw [turns_eq k cs h]
  rfl

/-- A loop turned by its length is itself again. -/
theorem turns_length {α : Type} (l : List α) : turns l.length l = l := by
  rw [turns_eq l.length l (Nat.le_refl _)]
  simp

/-- The applied chords of a loop, turned by k: the loop's turned the same. -/
def turnsWith (k : Nat) (cs : List MoveChord) : Bool :=
  appliedLoop (chartOf (turns k cs)) == turns k (appliedLoop (chartOf cs))

/-- (g) On loops where no chord equals the next, round the end too, the applied chords turn with the loop: the
    examples, at every turn (C Am F G; Dm7 G7 Cmaj7 A7; Cmaj7 A♭7 Gm7 G♭7 Fmaj7 Fm7 B♭7; C Dm7 G7). Where the last chord
    equals the first the loop is merged differently once turned: C G C reads G as V and the last C as nothing, G C C
    reads one C. -/
theorem loop_rotation_examples :
    ([[⟨0, .maj, none⟩, ⟨9, .min, none⟩, ⟨5, .maj, none⟩, ⟨7, .maj, none⟩],
      [⟨2, .m7, none⟩, ⟨7, .dom7, none⟩, ⟨0, .maj7, none⟩, ⟨9, .dom7, none⟩],
      [⟨0, .maj7, none⟩, ⟨8, .dom7, none⟩, ⟨7, .m7, none⟩, ⟨6, .dom7, none⟩, ⟨5, .maj7, none⟩, ⟨5, .m7, none⟩,
       ⟨10, .dom7, none⟩],
      [⟨0, .maj, none⟩, ⟨2, .m7, none⟩, ⟨7, .dom7, none⟩]] : List (List MoveChord)).all
      (fun cs => (List.range cs.length).all fun k => turnsWith k cs) = true ∧
    appliedLoop (chartOf [⟨0, .maj, none⟩, ⟨7, .maj, none⟩, ⟨0, .maj, none⟩]) = [none, some .dominant, none] ∧
    appliedLoop (chartOf (turns 1 [⟨0, .maj, none⟩, ⟨7, .maj, none⟩, ⟨0, .maj, none⟩])) = [some .dominant, none] := by
  decide

/-! ## (h) The interrupted cadence -/

/-- (h) After V, the interrupted cadence puts vi in place of I in a major key (Am for C, Am7 for Cmaj7, Am9 for Cmaj9),
    VI in place of i in a minor key (F for Am, Fmaj7 for Am7 and Am9); each shares two notes or more with the chord it
    replaces. -/
theorem interrupted_shares_two :
    ([Quality.maj, .maj7, .maj9].all fun q =>
      match gives .interrupted false ⟨0, q, none⟩ (some ⟨7, .dom7, none⟩) none with
      | some [g] => g.root == 9 && ((notesOf g).filter (notesOf ⟨0, q, none⟩).contains).length ≥ 2
      | _ => false) &&
    ([Quality.min, .m7, .m9].all fun q =>
      match gives .interrupted true ⟨minorHome, q, none⟩ (some ⟨4, .dom7, none⟩) none with
      | some [g] => g.root == 5 && ((notesOf g).filter (notesOf ⟨minorHome, q, none⟩).contains).length ≥ 2
      | _ => false) = true := by
  decide

/-- The rules' examples, in C: F gives C7 F, Gm7 C7 F, F°7 F and Fm (mode mixture on IV); G7 before C gives D7 G7,
    Dm7 G7, Am7 D7 G7, G°7 G7, and in place of G7: D♭7, G7♭9, B°7, B♭7, Dm7/G; C Am F G gives Dm in place of F. -/
theorem variation_examples :
    (varOptions false false [⟨5, .maj, none⟩]).map (·.rule.id) =
      ["applied-v7", "ii-v", "ii-v", "diatonic-fifth", "plagal", "leading-tone-before", "common-tone-dim7",
       "mode-mixture"] ∧
    (varOptions false false [⟨7, .dom7, none⟩, ⟨0, .maj, none⟩]).filter (·.place == 0) =
      [⟨.appliedV7, 0, [⟨2, .dom7, none⟩]⟩, ⟨.iiV, 0, [⟨9, .m7, none⟩, ⟨2, .dom7, none⟩]⟩,
       ⟨.iiV, 0, [⟨9, .m7b5, none⟩, ⟨2, .dom7, none⟩]⟩, ⟨.appliedIi, 0, [⟨2, .m7, none⟩]⟩,
       ⟨.appliedIi, 0, [⟨2, .m7b5, none⟩]⟩, ⟨.plagal, 0, [⟨0, .maj7, none⟩]⟩, ⟨.leadingToneBefore, 0, [⟨6, .dim7, none⟩]⟩,
       ⟨.ivBeforeV, 0, [⟨5, .maj7, none⟩]⟩, ⟨.flatViBeforeV, 0, [⟨8, .maj7, none⟩]⟩,
       ⟨.commonToneDim7, 0, [⟨7, .dim7, none⟩]⟩, ⟨.tritone, 0, [⟨1, .dom7, none⟩]⟩,
       ⟨.modeMixture, 0, [⟨7, .dom7b9, none⟩]⟩, ⟨.leadingTone, 0, [⟨11, .dim7, none⟩]⟩,
       ⟨.flatViiForV, 0, [⟨10, .dom7, none⟩]⟩, ⟨.eleven, 0, [⟨2, .m7, some 7⟩]⟩] ∧
    (varApply [⟨0, .maj, none⟩, ⟨9, .min, none⟩, ⟨5, .maj, none⟩, ⟨7, .maj, none⟩] ⟨.iiForIv, 2, [⟨2, .min, none⟩]⟩).1 =
      [⟨0, .maj, none⟩, ⟨9, .min, none⟩, ⟨2, .min, none⟩, ⟨7, .maj, none⟩] ∧
    ((varOptions false true [⟨0, .maj, none⟩, ⟨9, .min, none⟩, ⟨5, .maj, none⟩, ⟨7, .maj, none⟩]).any
      (·.rule == .interrupted)) = false ∧
    ((varOptions false false [⟨7, .maj, none⟩, ⟨0, .maj, none⟩]).any (·.rule == .interrupted)) = true ∧
    -- Dm7 G7 Cmaj7: A7 before Dm7, then Em7 (and Em7♭5) before A7, or the ii-V Em7♭5 A7 and Em7 A7 at once
    ((varOptions false false [⟨2, .m7, none⟩, ⟨7, .dom7, none⟩, ⟨0, .maj7, none⟩]).filter
      (fun o => o.place == 0 && (o.rule == .appliedV7 || o.rule == .iiV))).map (·.gives) =
      [[⟨9, .dom7, none⟩], [⟨4, .m7b5, none⟩, ⟨9, .dom7, none⟩], [⟨4, .m7, none⟩, ⟨9, .dom7, none⟩]] ∧
    ((varOptions false false [⟨9, .dom7, none⟩, ⟨2, .m7, none⟩, ⟨7, .dom7, none⟩, ⟨0, .maj7, none⟩]).filter
      (fun o => o.place == 0 && o.rule == .appliedIi)).map (·.gives) = [[⟨4, .m7b5, none⟩], [⟨4, .m7, none⟩]] ∧
    -- before G7 the diatonic fifth would give Dm7, the applied ii's: offered once, as the applied ii
    ((varOptions false false [⟨7, .dom7, none⟩]).filter (·.rule == .diatonicFifth)) = [] ∧
    ((allOptions false false [⟨7, .dom7, none⟩]).filter (·.rule == .diatonicFifth)).map (·.gives) =
      [[⟨2, .m7, none⟩]] := by
  decide

/-- What `firstOnly` keeps was there. -/
theorem mem_firstOnly (os : List VarOption) : ∀ o ∈ firstOnly os, o ∈ os := by
  suffices h : ∀ (acc : List VarOption) (os : List VarOption) (o : VarOption),
      o ∈ os.foldl (fun acc o => if acc.any (sameAdding · o) then acc else acc ++ [o]) acc → o ∈ acc ∨ o ∈ os by
    intro o ho
    rcases h [] os o ho with h | h
    · cases h
    · exact h
  intro acc os
  induction os generalizing acc with
  | nil => intro o h; exact Or.inl h
  | cons p ps ih =>
    intro o h
    simp only [List.foldl_cons] at h
    rcases ih _ o h with h | h
    · split at h
      · exact Or.inl h
      · rcases List.mem_append.mp h with h | h
        · exact Or.inl h
        · simp at h; subst h; exact Or.inr (List.mem_cons_self ..)
    · exact Or.inr (List.mem_cons_of_mem _ h)

/-- For every chart, key and loop: no option plays a chord twice by itself: no replacement equal to the chord before or
    the chord after the one it replaces, no chords added whose first is the chord already before (with the loop,
    round the end). -/
theorem options_never_twice (minor loop : Bool) (cs : List MoveChord) :
    ∀ o ∈ varOptions minor loop cs,
      playedTwice o.rule o.gives (around cs o.place loop).1 (around cs o.place loop).2 = false := by
  intro o h
  have h := mem_firstOnly _ o h
  simp only [allOptions, List.mem_flatMap] at h
  obtain ⟨r, -, i, -, h⟩ := h
  split at h
  · split at h
    · simp at h; subst h; simp [playedTwice, VarRule.group]
    · cases h
  · split at h
    · cases h
    · rename_i c _
      simp only [List.mem_filterMap] at h
      obtain ⟨g, -, h⟩ := h
      split at h
      · cases h
      · cases h; simpa using ‹¬playedTwice r g _ _ = true›

/-! ## (i) The second form of the ii -/

/-- The chart the second form of a rule gives on a chart of one chord, the target ⟨x, q⟩, then the target. -/
def onOneOther (r : VarRule) (minor : Bool) (x : PC) (q : Quality) : Option (List MoveChord) :=
  (other r minor ⟨x, q, none⟩ none none).map (· ++ [⟨x, q, none⟩])

/-- (i) In a major key, the second form of the applied ii (ø7 before every dominant quality, after nothing) and of the
    ii-V (the ii of the other quality) read back as the first: the applied ii, then the applied dominant, the target
    alone left. -/
theorem other_reads_back : ∀ x : PC,
    (dominantQualities.all fun q => (onOneOther .appliedIi false x q).map (applied ∘ chartOf) == some [some .ii, none]) &&
    (iiVTargets.all fun q => (onOneOther .iiV false x q).map (applied ∘ chartOf) == some [some .ii, some .dominant, none])
      = true := by
  decide

/-- (i) In a minor key the same, but where the second form's ii is an m7 on the minor home (the ii-V of a minor chord on
    G, Am7 D7 G in A minor): the home chord, left; its ø7 (Am7♭5 before D7) is read as an applied ii. -/
theorem other_reads_back_minor : ∀ x : PC,
    (dominantQualities.all fun q => (onOneOther .appliedIi true x q).map (appliedIn true ∘ chartOf) == some [some .ii, none]) &&
    (iiVTargets.all fun q => (onOneOther .iiV true x q).map (appliedIn true ∘ chartOf) ==
      some [if x + 2 == minorHome && family q.tones == some .minor then none else some .ii, some .dominant, none])
      = true := by
  decide

/-! ## (j) The diatonic fifth -/

/-- (j) The diatonic fifth above each degree of the key is a degree of the key, 7 half steps up, but from the seventh
    degree (B), where it is 6 (F): the fifth of the key's scale, not always a perfect one. -/
theorem diatonic_fifth_degrees :
    diatonic.all (fun (r, _, _) => match diatonicFifthOf r with
      | some s => diatonic.any (·.1 == s) && s - r == (if r == 11 then 6 else 7)
      | none => false) = true ∧
    allPCs.all (fun n => (diatonicFifthOf n).isSome == diatonic.any (·.1 == n)) = true := by
  decide

/-- (j) Before a dominant on a degree of the key, the diatonic fifth is the dominant's applied ii (a minor or
    half-diminished chord a fifth above: Dm7 before G7, Em7 before A7, Bø7 before E7) or its applied V7 (G7 before C7),
    but before F7 (Cmaj7) and B7 (F, a diminished fifth above); before a seventh chord, a seventh chord. -/
theorem diatonic_fifth_before_dominant :
    (diatonic.map (fun (r, _, _) => (gives .diatonicFifth false ⟨r, .dom7, none⟩ none none).map
      (·.map fun g => (g.root - r, g.quality)))) =
      [some [(7, .dom7)], some [(7, .m7)], some [(7, .m7b5)], some [(7, .maj7)], some [(7, .m7)], some [(7, .m7)],
       some [(6, .maj7)]] := by
  decide

/-! ## (k) The leading-tone diminished chord in front -/

/-- (k) For every root, the leading-tone diminished chord put in front of a major, minor or dominant chord (the
    diminished triad before a triad, the diminished seventh before a seventh chord or more) reads back as an applied
    dominant, through the finder's rule 3, and leaves the target alone. -/
theorem leading_tone_before_reads_back : ∀ x : PC,
    (iiVTargets.all fun q => (onOne .leadingToneBefore false x q).map (applied ∘ chartOf) == some [some .dominant, none])
      = true := by
  decide

/-! ## (l) The plagal IV -/

/-- (l) The IV put in front of a major, minor or dominant chord on any root holds that chord's root (its fifth: F A C
    holds C). -/
theorem plagal_holds_root : ∀ x : PC,
    (iiVTargets.all fun q => match gives .plagal false ⟨x, q, none⟩ none none with
      | some [g] => (notesOf g).contains x && g.root == x + 5
      | _ => false) = true := by
  decide

/-! ## The ladder: a chart jazzed up a rung at a time (the Jazz tab's figure J3) -/

/-- On 12 notes: a triad as the seventh chord on its root: on a degree of the key holding the key's triad there, the
    key's seventh chord (`diatonic`); off the key, a major triad a fifth above the chord after it a dominant seventh,
    another major triad a maj7, a minor triad a m7, a diminished triad a diminished seventh. Any other chord is kept;
    the bass is kept where the new chord holds it. -/
def keySeventh (c : MoveChord) (after : Option MoveChord) : MoveChord :=
  let onKey : Option Quality := match diatonic.find? (·.1 == c.root) with
    | some (_, t, s) => if t == c.quality then some s else none
    | none => none
  let q : Option Quality := match c.quality with
    | .maj => some (onKey.getD (if (after.map fun a => a.root - c.root == 5).getD false then .dom7 else .maj7))
    | .min => some (onKey.getD .m7)
    | .dim => some (onKey.getD .dim7)
    | _ => none
  match q with
  | some q => ⟨c.root, q, heldBass c q⟩
  | none => c

/-- On 12 notes: a maj7, m7 or dominant seventh chord with its ninth added where the key holds it (Cmaj9, Dm9, G9; Em7
    and E7 are kept, their ninth F♯ is off the key). Any other chord is kept. -/
def ninthOf (c : MoveChord) : MoveChord :=
  let q : Option Quality := match c.quality with
    | .maj7 => some .maj9 | .m7 => some .m9 | .dom7 => some .dom9 | _ => none
  match q with
  | some q => if diatonic.any (·.1 == c.root + 2) then ⟨c.root, q, heldBass c q⟩ else c
  | none => c

/-- The places where two charts of the same length differ. -/
def changedPlaces (cs new : List MoveChord) : List Nat :=
  (List.range cs.length).filter fun i => cs[i]? != new[i]?

/-- The ladder's second rung: each chord as `keySeventh`, with the chord after it. -/
def rungSevenths (loop : Bool) (cs : List MoveChord) : List MoveChord :=
  (List.range cs.length).filterMap fun i => cs[i]?.map fun c => keySeventh c (around cs i loop).2

/-- The ii-V put in front of chord i where the rule offers one (its first form) and it plays no chord twice. -/
def iiVAdds (minor loop : Bool) (cs : List MoveChord) (i : Nat) : List MoveChord :=
  match cs[i]? with
  | none => []
  | some c =>
    let (b, a) := around cs i loop
    match gives .iiV minor c b a with
    | some g => if playedTwice .iiV g b a then [] else g
    | none => []

/-- The ladder's third rung, each chord marked added or not: the ii-Vs in front of their chords; in a loop the first
    chord's at the end, in the time of the last. -/
def rungIiVs (minor loop : Bool) (cs : List MoveChord) : List (MoveChord × Bool) :=
  let items := (List.range cs.length).flatMap fun i =>
    (if loop && i == 0 then [] else (iiVAdds minor loop cs i).map (·, true)) ++ cs[i]?.toList.map (·, false)
  items ++ (if loop then (iiVAdds minor loop cs 0).map (·, true) else [])

/-- Chord i, replaced by its tritone substitute when it is a dominant a fifth above the chord after it and the
    substitute plays no chord twice. -/
def tritoneSub (minor loop : Bool) (cs : List MoveChord) (i : Nat) (c : MoveChord) : MoveChord :=
  let (b, a) := around cs i loop
  match gives .tritone minor c b a, a with
  | some g, some x => if x.root - c.root == 5 && !playedTwice .tritone g b a then g.headD c else c
  | _, _ => c

/-- The ladder's fourth rung: every such dominant replaced at once, each against the rung below. -/
def rungTritone (minor loop : Bool) (cs : List MoveChord) : List MoveChord :=
  (List.range cs.length).filterMap fun i => cs[i]?.map (tritoneSub minor loop cs i)

/-- The ladder: the chart, then four rungs, each made from the one below (sevenths, ii-Vs in front, tritone
    substitutes, ninths), with the places added or changed. -/
def ladder (minor loop : Bool) (cs : List MoveChord) : List (List MoveChord × List Nat) :=
  let one := rungSevenths loop cs
  let items := rungIiVs minor loop one
  let two := items.map (·.1)
  let three := rungTritone minor loop two
  let four := three.map ninthOf
  [(cs, []), (one, changedPlaces cs one),
   (two, (List.range items.length).filter fun k => (items[k]?.map (·.2)).getD false),
   (three, changedPlaces two three), (four, changedPlaces three four)]

/-- A chord of the ladder's worked example, in root position. -/
def lc (r : PC) (q : Quality) : MoveChord := ⟨r, q, none⟩

/-- C Am F G as a loop, up the ladder: Cmaj7 Am7 Fmaj7 G7; the ii-Vs Bø7 E7, Gm7 C7, Am7 D7 in front of Am7, Fmaj7
    and G7 (none before Cmaj7: G7 is its V); E7, C7, D7 and G7 by their substitutes B♭7, G♭7, A♭7 and D♭7, a bass
    falling by half steps; then the ninths the key holds. -/
theorem pop_loop_ladder :
    (ladder false true [lc 0 .maj, lc 9 .min, lc 5 .maj, lc 7 .maj]).map (·.1) =
      [[lc 0 .maj, lc 9 .min, lc 5 .maj, lc 7 .maj],
       [lc 0 .maj7, lc 9 .m7, lc 5 .maj7, lc 7 .dom7],
       [lc 0 .maj7, lc 11 .m7b5, lc 4 .dom7, lc 9 .m7, lc 7 .m7, lc 0 .dom7, lc 5 .maj7, lc 9 .m7, lc 2 .dom7,
        lc 7 .dom7],
       [lc 0 .maj7, lc 11 .m7b5, lc 10 .dom7, lc 9 .m7, lc 7 .m7, lc 6 .dom7, lc 5 .maj7, lc 9 .m7, lc 8 .dom7,
        lc 1 .dom7],
       [lc 0 .maj9, lc 11 .m7b5, lc 10 .dom9, lc 9 .m9, lc 7 .m9, lc 6 .dom7, lc 5 .maj9, lc 9 .m9, lc 8 .dom7,
        lc 1 .dom7]] := by
  decide

/-- Every chord the second rung writes holds the chord it came from, on every root, whatever the chord after it. -/
theorem key_seventh_holds : ∀ x d : PC,
    (Quality.every.all fun q => (notesOf (lc x q)).all
      ((notesOf (keySeventh (lc x q) (some (lc (x + d) .maj)))).contains)) = true := by
  decide +kernel

/-- Every chord the top rung writes holds the chord it came from, and a ninth is added only where the key holds it. -/
theorem ninth_holds : ∀ x : PC,
    (Quality.every.all fun q => (notesOf (lc x q)).all ((notesOf (ninthOf (lc x q))).contains) &&
      (ninthOf (lc x q) == lc x q || diatonic.any (·.1 == x + 2))) = true := by
  decide

end Variations
