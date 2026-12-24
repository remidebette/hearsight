import MusicSpec
import MusicConjectures.Grammar.GreedyParse
import MusicConjectures.Harmony.WaitingClockEndings
import MusicConjectures.Harmony.JazzRules

/-!
# Waiting: Hearsight's rules of waiting are music-conjectures' `WaitingClock.dep`, on every note clock

`Waiting.dep` (`MusicSpec/Waiting.lean`, the sketchpad's "What waits") puts a chord's root at a place of the chain of
fifths (an integer) and compares places on a clock of `n` notes with a fifth of `g` steps (`sameNote`).
music-conjectures' `WaitingClock.dep` is a copy of those rules with roots read as notes of `ZMod n` (the place `p` is
the note `iv g p`, `readChord`). Here:

* **The same pile** (`waiting_pile_eq`): Hearsight's `push`, folded, is `Pile.pileOf` for its own relation, so the pile
  closes on a chord exactly when the head-final grammar of the rules derives the progression from it
  (`waiting_greedy_sound`, `waiting_greedy_complete`).
* **The same rules** (`dep_eq`): read on the clock, every rule of `Waiting.baseDep` (the rules and the pop steps,
  before the jazz moves) is the rule of `WaitingClock.dep`, on every clock, with or without the pop steps; so the
  relations agree (`waits_eq`) and so do the piles (`pile_eq`). `Waiting.dep` tries them first, then the three jazz
  moves (`dep_base`: it gives a rule exactly when `baseDep` does).
* **The jazz moves are music-conjectures' `JazzRules`** (`jazz_eq_jazzRel`): where the rules of `depRel` give none,
  `ProgressionClock.jazzRel` (hence `jazzDep`, which reads a chord's root above the next) gives the passing diminished
  seventh, the half-step dominant or the major-third key exactly when Hearsight's `Waiting.jazz` does, on every clock
  and for the eight kinds of chord the rules read; each moves the root by its own places, a tritone, a half step either
  way, a major third (`jazz_moves`).
* **Carried over**, restated with Hearsight's types:
  * the rules hold the same in every key (`baseDep_shift_of_onIntervals`, from `WaitingClock.onIntervals`, and with the
    jazz moves `dep_shift_of_onIntervals`; Hearsight's `dep_shift` proves it directly), so the pile commutes with
    transposition (`pile_shift`), a progression closes in every key alike (`closes_shift`), and a loop has as many
    resolutions in every key (`resolutions_shift`) and from every starting chord (`resolutions_rotate`);
  * each rule moves the root by its own number of fifths (`dep_moves`, from `WaitingClock.stepsBy`), so every settling
    step by a rule but a prolongation and the pop II → IV is a strong root move of 12tone's: ±1, ±2 or ±5 fifths
    (`settles_strong`, from `WaitingClock.settles_strong`); the jazz moves are not all strong (a tritone, a major
    third);
  * the endings (Open Music Theory, version 2, pp. 386-387, 440-444): ii⁷ V⁷ I, the plagal, Mixolydian, Aeolian and
    Lydian endings close, the half and the deceptive cadences leave chords waiting, and IV–I needs the pop steps
    (`endingsHold`), on a clock exactly when its fifth goes round it in at least 4 steps but not 5
    (`endingsHold_iff_order`, from `WaitingClock.endingsByOrder`); so on the sketchpad's 12, 19 and 31 notes, where
    the fifth goes round in 12, 19 and 31 steps (`endings_clocks`). The jazz moves do not touch them: their chords
    hold no diminished or major seventh and one dominant (`ends_agree`).
-/

namespace Bridge

open ProgressionClock (iv iv_sub iv_add iv_zero)

/-! ## The same pile -/

/-- Hearsight's relation of waiting, as the Boolean relation `Pile` reads. -/
def waits (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (y x : Waiting.Chord) : Bool :=
  (Waiting.dep cl y x k pop).isSome

/-- One chord read by Hearsight's pile is one step of music-conjectures' pile. -/
theorem push_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (x : Waiting.Chord) (st : List Waiting.Chord) :
    Waiting.push cl k pop x st = Pile.step (waits cl k pop) st x := by
  induction st with
  | nil => rfl
  | cons y rest ih =>
    simp only [Waiting.push, Pile.step, Pile.settle, waits]
    split <;> simp_all [Pile.step]

/-- **The same pile.** Reading a progression chord by chord with Hearsight's `push` gives `Pile.pileOf`. -/
theorem waiting_pile_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (cs : List Waiting.Chord) :
    cs.foldl (fun p x => Waiting.push cl k pop x p) [] = Pile.pileOf (waits cl k pop) cs := by
  simp only [Pile.pileOf, push_eq]

/-- **Sound.** If Hearsight's pile reads a progression down to the one chord `t`, `t` derives it. -/
theorem waiting_greedy_sound (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) {t : Waiting.Chord}
    {cs : List Waiting.Chord} (h : cs.foldl (fun p x => Waiting.push cl k pop x p) [] = [t]) :
    Pile.Derives (waits cl k pop) t cs :=
  Pile.greedy_sound _ (by rwa [waiting_pile_eq] at h)

/-- **Complete.** Whatever `t` derives, Hearsight's pile reads down to `[t]`. -/
theorem waiting_greedy_complete (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) {t : Waiting.Chord}
    {cs : List Waiting.Chord} (d : Pile.Derives (waits cl k pop) t cs) :
    cs.foldl (fun p x => Waiting.push cl k pop x p) [] = [t] := by
  rw [waiting_pile_eq]; exact Pile.greedy_complete _ d

/-! ## The same rules, read on the clock -/



def famOf : Waiting.Family → WaitingClock.Family
  | .maj => .maj | .min => .min | .dim => .dim

def sevOf : Waiting.Seventh → WaitingClock.Seventh
  | .none => .none | .dom => .dom | .maj7 => .maj7 | .m7 => .m7 | .half => .half | .dim7 => .dim7

def modeOf : Waiting.Mode → WaitingClock.Mode
  | .lydian => .lydian | .major => .major | .mixolydian => .mixolydian | .dorian => .dorian
  | .minor => .minor | .phrygian => .phrygian

def ruleOf : Waiting.Rule → WaitingClock.Rule
  | .prolongs => .prolongs | .applied => .applied | .diatonicFifth => .diatonicFifth
  | .leadingTone => .leadingTone | .iiV => .iiV | .tritoneSub => .tritoneSub | .ivV => .ivV
  | .flatSixV => .flatSixV | .plagal => .plagal | .flatSevenI => .flatSevenI
  | .flatSixFlatSeven => .flatSixFlatSeven | .twoFour => .twoFour | .flatSevenFour => .flatSevenFour

/-- A chord of Hearsight's spec, its place read as a note of the clock. -/
def readChord (cl : Waiting.Clock) (c : Waiting.Chord) : WaitingClock.Chord cl.n :=
  ⟨iv (cl.g : ZMod cl.n) c.place, famOf c.family, sevOf c.seventh⟩

def readKey (cl : Waiting.Clock) (k : Waiting.Key) : WaitingClock.Key cl.n :=
  ⟨iv (cl.g : ZMod cl.n) k.tonic, modeOf k.mode⟩

theorem sameNote_eq (cl : Waiting.Clock) (a b : ℤ) :
    Waiting.sameNote cl a b = decide (iv (cl.g : ZMod cl.n) a = iv (cl.g : ZMod cl.n) b) := by
  have := WaitingClock.iv_natCast_eq_iff cl.n cl.g a b
  simp only [Waiting.sameNote]
  by_cases h : iv (cl.g : ZMod cl.n) a = iv (cl.g : ZMod cl.n) b <;> simp_all

theorem famOf_beq (a b : Waiting.Family) : (famOf a == famOf b) = (a == b) := by
  cases a <;> cases b <;> rfl

theorem inMode_eq (cl : Waiting.Clock) (c : Waiting.Chord) (k : Waiting.Key) :
    Waiting.inMode cl c k = WaitingClock.inMode (cl.g : ZMod cl.n) (readChord cl c) (readKey cl k) := by
  obtain ⟨p, f, s⟩ := c
  obtain ⟨t, m⟩ := k
  cases f <;> cases m <;>
    simp [Waiting.inMode, WaitingClock.inMode, readChord, readKey, famOf, modeOf, sameNote_eq,
      Waiting.Family.places, WaitingClock.Family.places, Waiting.Mode.low, WaitingClock.Mode.low,
      iv_sub, iv_add]

theorem famOf_beq_dim (a : Waiting.Family) : (famOf a == .dim) = (a == .dim) := by cases a <;> rfl
theorem famOf_beq_min (a : Waiting.Family) : (famOf a == .min) = (a == .min) := by cases a <;> rfl
theorem sevOf_bne_maj7 (a : Waiting.Seventh) : (sevOf a != .maj7) = (a != .maj7) := by
  cases a <;> rfl
theorem sevOf_beq_none (a : Waiting.Seventh) : (sevOf a == .none) = (a == .none) := by
  cases a <;> rfl
theorem majorLike_eq (cl : Waiting.Clock) (c : Waiting.Chord) :
    (readChord cl c).majorLike = c.majorLike := by
  obtain ⟨p, f, s⟩ := c; cases f <;> rfl
theorem dominant_eq (cl : Waiting.Clock) (c : Waiting.Chord) :
    (readChord cl c).dominant = c.dominant := by
  obtain ⟨p, f, s⟩ := c; cases f <;> cases s <;> rfl

theorem popSteps_eq :
    WaitingClock.popSteps = Waiting.popSteps.map fun t => (t.1, t.2.1, ruleOf t.2.2) := rfl

theorem pop_eq (f : ℤ → ℤ → Bool) :
    ((Waiting.popSteps.find? fun (a, b, _) => f a b).map (·.2.2)).map ruleOf =
      (WaitingClock.popSteps.find? fun (a, b, _) => f a b).map (·.2.2) := by
  simp only [Waiting.popSteps, WaitingClock.popSteps, List.find?]
  cases f (-1) 0 <;> cases f (-2) 0 <;> cases f (-4) (-2) <;> cases f 2 (-1) <;>
    cases f (-2) (-1) <;> rfl

/-- **Hearsight's `Waiting.baseDep` is `WaitingClock.dep`**, on every clock, read with the fifth. -/
theorem dep_eq (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) :
    (Waiting.baseDep cl y x k pop).map ruleOf =
      WaitingClock.dep (cl.g : ZMod cl.n) pop (readKey cl k) (readChord cl y) (readChord cl x) := by
  simp only [Waiting.baseDep, WaitingClock.dep, inMode_eq, WaitingClock.isAt, sameNote_eq,
    majorLike_eq, dominant_eq]
  simp only [readChord, readKey, iv_sub, Waiting.fifth, Waiting.fourth, Waiting.leadingTone,
    Waiting.flatTwo, Waiting.flatSix, famOf_beq, famOf_beq_dim, famOf_beq_min, sevOf_bne_maj7,
    sevOf_beq_none]
  simp only [apply_ite (Option.map ruleOf), Option.map_some, Option.map_none, ruleOf]
  repeat' (first | rfl | exact pop_eq (fun a b =>
    decide (iv (cl.g : ZMod cl.n) (y.place - k.tonic) = iv (cl.g : ZMod cl.n) a) &&
      decide (iv (cl.g : ZMod cl.n) (x.place - k.tonic) = iv (cl.g : ZMod cl.n) b)) |
    refine ite_congr rfl (fun _ => ?_) (fun _ => ?_))

theorem waits_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (y x : Waiting.Chord) :
    WaitingClock.waits (cl.g : ZMod cl.n) pop (readKey cl k) (readChord cl y) (readChord cl x) =
      (Waiting.baseDep cl y x k pop).isSome := by
  rw [WaitingClock.waits, ← dep_eq, Option.isSome_map]

/-- Hearsight's pile without the jazz moves, read on the clock, is `WaitingClock.pileOf`. -/
theorem pile_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (cs : List Waiting.Chord) :
    WaitingClock.pileOf (cl.g : ZMod cl.n) pop (readKey cl k) (cs.map (readChord cl)) =
      (Pile.pileOf (fun y x => (Waiting.baseDep cl y x k pop).isSome) cs).map (readChord cl) :=
  Pile.pileOf_map _ _ _ (waits_eq cl k pop) cs

/-- **`Waiting.dep` gives a rule exactly when `baseDep` does**: the jazz moves come after, and are no rule. -/
theorem dep_base (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) (r : Waiting.Rule) :
    Waiting.dep cl y x k pop = some (.base r) ↔ Waiting.baseDep cl y x k pop = some r := by
  unfold Waiting.dep
  cases Waiting.baseDep cl y x k pop with
  | some r0 => simp [Option.orElse]
  | none =>
    simp only [Option.map_none, Option.orElse, reduceCtorEq, iff_false]
    unfold Waiting.jazz
    split_ifs <;> simp

/-- A jazz move comes from `Waiting.jazz`. -/
theorem dep_jazz (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) (m : Waiting.Move)
    (hm : ∀ r, m ≠ .base r) (h : Waiting.dep cl y x k pop = some m) : Waiting.jazz cl (y.place - x.place) y x = some m := by
  unfold Waiting.dep at h
  cases hb : Waiting.baseDep cl y x k pop with
  | some r0 => rw [hb] at h; simp [Option.orElse] at h; exact absurd h.symm (hm r0)
  | none => rw [hb] at h; simpa [Option.orElse] using h

/-- **Each jazz move moves the root by its own places**, on every clock: the passing diminished seventh a tritone
    (6), the half-step dominant ♭II's −5 or the chromatic half step's 7, the major-third key 4. -/
theorem jazz_moves (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) :
    (Waiting.dep cl y x k pop = some .passingDim → Waiting.sameNote cl (y.place - x.place) 6 = true) ∧
    (Waiting.dep cl y x k pop = some .halfStepDom →
      Waiting.sameNote cl (y.place - x.place) (-5) = true ∨ Waiting.sameNote cl (y.place - x.place) 7 = true) ∧
    (Waiting.dep cl y x k pop = some .majorThirdKeys → Waiting.sameNote cl (y.place - x.place) 4 = true) := by
  refine ⟨fun h => ?_, fun h => ?_, fun h => ?_⟩ <;>
  · have hj := dep_jazz cl y x k pop _ (by intro r; exact nofun) h
    unfold Waiting.jazz at hj
    split_ifs at hj with h1 h2 h3 <;> simp_all [Waiting.tritone, Waiting.flatTwo, Waiting.chromaticHalfStep,
      Waiting.majorThird]

/-- The kinds of chord the rules read: a family and one of its sevenths. -/
def kinds : List (Waiting.Family × Waiting.Seventh) :=
  [(.maj, .none), (.maj, .dom), (.maj, .maj7), (.min, .none), (.min, .m7), (.dim, .none), (.dim, .half), (.dim, .dim7)]

/-- A kind of chord as a quality of music-conjectures' `Progression` (the other pairs, which `kinds` leaves out, by
    their family). -/
def qualOf : Waiting.Family → Waiting.Seventh → Progression.Quality
  | .maj, .dom => .dom7 | .maj, .maj7 => .maj7 | .min, .m7 => .min7 | .dim, .half => .hdim | .dim, .dim7 => .dim7
  | .maj, _ => .maj | .min, _ => .min | .dim, _ => .dim

/-- A jazz move as a rule of `JazzRules` (`Waiting.jazz` gives no other move). -/
def jazzRuleOf : Waiting.Move → ProgressionClock.JazzRule
  | .passingDim => .passingDiminished | .halfStepDom => .halfStepDominant | .majorThirdKeys => .majorThirdKeys
  | .base _ => .passingDiminished

/-- **Hearsight's jazz moves are `JazzRules.jazzRel`'s**, on every clock: where the rules of
    `ProgressionClock.depRel` give none, `jazzRel` names the move `Waiting.jazz` names, for the kinds of chord the
    rules read (`jazzDep` is `jazzRel` on chords, `d` the root of `y` above the root of `x`). -/
theorem jazz_eq_jazzRel (cl : Waiting.Clock) (m : Progression.Mode) (ry rx : ZMod cl.n) (y x : Waiting.Chord)
    (hy : (y.family, y.seventh) ∈ kinds) (hx : (x.family, x.seventh) ∈ kinds)
    (h : ProgressionClock.depRel (cl.g : ZMod cl.n) true m (iv (cl.g : ZMod cl.n) (y.place - x.place)) ry rx
      (qualOf y.family y.seventh) (qualOf x.family x.seventh) = none) :
    ProgressionClock.jazzRel (cl.g : ZMod cl.n) m (iv (cl.g : ZMod cl.n) (y.place - x.place)) ry rx
      (qualOf y.family y.seventh) (qualOf x.family x.seventh) =
      (Waiting.jazz cl (y.place - x.place) y x).map jazzRuleOf := by
  rw [ProgressionClock.jazzRel, h]
  obtain ⟨py, fy, sy⟩ := y
  obtain ⟨px, fx, sx⟩ := x
  simp only [kinds, List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false] at hy hx
  rcases hy with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;>
    rcases hx with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ |
      ⟨rfl, rfl⟩ <;>
    simp [Waiting.jazz, qualOf, sameNote_eq, Progression.Quality.family, Waiting.tritone, Waiting.flatTwo,
      Waiting.chromaticHalfStep, Waiting.majorThird, Waiting.Chord.dominant, Waiting.Chord.majorLike, jazzRuleOf,
      apply_ite (Option.map jazzRuleOf)]

/-! ## Carried over: the same in every key -/

theorem ruleOf_injective : Function.Injective ruleOf := by
  intro a b h; cases a <;> cases b <;> first | rfl | cases h

theorem map_ruleOf_inj {a b : Option Waiting.Rule} (h : a.map ruleOf = b.map ruleOf) : a = b := by
  cases a <;> cases b <;> simp_all [ruleOf_injective.eq_iff]

theorem readChord_shift (cl : Waiting.Clock) (t : ℤ) (c : Waiting.Chord) :
    readChord cl (c.shift t) = iv (cl.g : ZMod cl.n) t +ᵥ readChord cl c := by
  simp only [readChord, Waiting.Chord.shift, HVAdd.hVAdd, VAdd.vadd, iv_add, add_comm t]

theorem readKey_shift (cl : Waiting.Clock) (t : ℤ) (k : Waiting.Key) :
    readKey cl (k.shift t) = iv (cl.g : ZMod cl.n) t +ᵥ readKey cl k := by
  simp only [readKey, Waiting.Key.shift, HVAdd.hVAdd, VAdd.vadd, iv_add, add_comm t]

/-- **The rules hold the same in every key**, on every clock: `WaitingClock.onIntervals` read on Hearsight's places
    (Hearsight's own `Waiting.dep_shift`, proved there directly). -/
theorem baseDep_shift_of_onIntervals (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool)
    (t : ℤ) : Waiting.baseDep cl (y.shift t) (x.shift t) (k.shift t) pop = Waiting.baseDep cl y x k pop := by
  apply map_ruleOf_inj
  rw [dep_eq, dep_eq, readChord_shift, readChord_shift, readKey_shift]
  exact WaitingClock.onIntervals _ pop _ _ _ _

/-- With the jazz moves too, which read only the distance of the roots. -/
theorem dep_shift_of_onIntervals (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) (t : ℤ) :
    Waiting.dep cl (y.shift t) (x.shift t) (k.shift t) pop = Waiting.dep cl y x k pop := by
  rw [Waiting.dep, Waiting.dep, baseDep_shift_of_onIntervals]
  have e : (y.shift t).place - (x.shift t).place = y.place - x.place := by simp [Waiting.Chord.shift]
  rw [e]
  rfl

/-- Moving Hearsight's chords along the chain of fifths, as an action of the integers. -/
instance : AddAction ℤ Waiting.Chord where
  vadd t c := c.shift t
  zero_vadd c := by cases c; simp [HVAdd.hVAdd, Waiting.Chord.shift]
  add_vadd s t c := by cases c; simp [HVAdd.hVAdd, Waiting.Chord.shift]; omega

instance : AddAction ℤ Waiting.Key where
  vadd t k := k.shift t
  zero_vadd k := by cases k; simp [HVAdd.hVAdd, Waiting.Key.shift]
  add_vadd s t k := by cases k; simp [HVAdd.hVAdd, Waiting.Key.shift]; omega

theorem onIntervals (cl : Waiting.Clock) (pop : Bool) :
    Pile.OnIntervals ℤ fun k y x => Waiting.dep cl y x k pop :=
  fun t k y x => dep_shift_of_onIntervals cl y x k pop t

/-- **The pile commutes with transposition**, on every clock (`Pile.pileOf_vadd`). -/
theorem pile_shift (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (t : ℤ) (cs : List Waiting.Chord) :
    (cs.map (·.shift t)).foldl (fun p x => Waiting.push cl (k.shift t) pop x p) [] =
      (cs.foldl (fun p x => Waiting.push cl k pop x p) []).map (·.shift t) := by
  rw [waiting_pile_eq, waiting_pile_eq]
  exact Pile.pileOf_vadd (onIntervals cl pop) t k cs

/-- **A progression closes in every key alike**: its pile is the tonic chord alone exactly when the transposed
    progression's pile is the transposed tonic chord, on every clock. -/
theorem closes_shift (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (t : ℤ) (cs : List Waiting.Chord) :
    (cs.map (·.shift t)).foldl (fun p x => Waiting.push cl (k.shift t) pop x p) [] = [(k.shift t).tonicChord] ↔
      cs.foldl (fun p x => Waiting.push cl k pop x p) [] = [k.tonicChord] := by
  rw [waiting_pile_eq, waiting_pile_eq]
  exact Pile.closes_vadd (onIntervals cl pop) Waiting.Key.tonicChord (fun _ _ => rfl) t k cs

/-- How many steps of a loop settle the chord before them, round the loop (the settled steps of Hearsight's `ring`,
    the same chord held left out). -/
def resolutions (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (l : List Waiting.Chord) : ℕ :=
  Pile.resolutions (fun k y x => Waiting.dep cl y x k pop) k l

/-- **A loop's resolutions do not depend on where it starts.** -/
theorem resolutions_rotate (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (l : List Waiting.Chord) (m : ℕ) :
    resolutions cl k pop (l.rotate m) = resolutions cl k pop l :=
  Pile.resolutions_rotate _ k l m

/-- **A loop has as many resolutions in every key**, on every clock. -/
theorem resolutions_shift (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (t : ℤ) (l : List Waiting.Chord) :
    resolutions cl (k.shift t) pop (l.map (·.shift t)) = resolutions cl k pop l :=
  Pile.resolutions_vadd (onIntervals cl pop) t k l

/-! ## Carried over: the moves of the root -/

/-- **Each rule moves the root by its own number of fifths** (`WaitingClock.ruleMove`: V/X, the diatonic fifth and
    ii → V one, vii°/X five, the tritone substitute and ♭VI → V minus five, …), as places on the clock. -/
theorem dep_moves (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) (r : Waiting.Rule)
    (h' : Waiting.dep cl y x k pop = some (.base r)) :
    Waiting.sameNote cl (y.place - x.place) (WaitingClock.ruleMove (ruleOf r)) = true := by
  have h := (dep_base cl y x k pop r).1 h'
  have hs := WaitingClock.stepsBy (cl.g : ZMod cl.n) pop (readKey cl k) (readChord cl y) (readChord cl x) (ruleOf r)
    (by beta_reduce; rw [← dep_eq, h]; rfl)
  rw [sameNote_eq, decide_eq_true_iff, ← iv_sub]
  exact hs

/-- **Settling steps are strong root moves**: but for a prolongation and the pop II → IV, a chord settled by the next
    one is ±1, ±2 or ±5 fifths from it on the clock (12tone's strong moves; `WaitingClock.settles_strong`). -/
theorem settles_strong (cl : Waiting.Clock) (y x : Waiting.Chord) (k : Waiting.Key) (pop : Bool) (r : Waiting.Rule)
    (h' : Waiting.dep cl y x k pop = some (.base r)) (h0 : r ≠ .prolongs) (h1 : r ≠ .twoFour) :
    ∃ m ∈ ([1, -1, 2, -2, 5, -5] : List ℤ), Waiting.sameNote cl (y.place - x.place) m = true := by
  have h := (dep_base cl y x k pop r).1 h'
  have hs := WaitingClock.settles_strong (cl.g : ZMod cl.n) pop (readKey cl k) (readChord cl y) (readChord cl x)
    (ruleOf r) (by rw [← dep_eq, h]; rfl) (by cases r <;> simp_all [ruleOf]) (by cases r <;> simp_all [ruleOf])
  simp only [ProgressionClock.strong, List.contains_iff_mem, List.mem_map] at hs
  obtain ⟨m, hm, e⟩ := hs
  refine ⟨m, hm, ?_⟩
  rw [sameNote_eq, decide_eq_true_iff, ← iv_sub]
  exact e.symm

/-! ## Carried over: the endings, by the order of the fifth -/

/-- The pile in C major. -/
def pileC (cl : Waiting.Clock) (pop : Bool) (cs : List Waiting.Chord) : List Waiting.Chord :=
  cs.foldl (fun p x => Waiting.push cl ⟨0, .major⟩ pop x p) []

/-- The chords of the endings, in C: places on the chain of fifths. -/
def cC : Waiting.Chord := ⟨0, .maj, .none⟩
def cDm7 : Waiting.Chord := ⟨2, .min, .m7⟩
def cG7 : Waiting.Chord := ⟨1, .maj, .dom⟩
def cF : Waiting.Chord := ⟨-1, .maj, .none⟩
def cBb : Waiting.Chord := ⟨-2, .maj, .none⟩
def cAb : Waiting.Chord := ⟨-4, .maj, .none⟩
def cD : Waiting.Chord := ⟨2, .maj, .none⟩
def cG : Waiting.Chord := ⟨1, .maj, .none⟩
def cAm : Waiting.Chord := ⟨3, .min, .none⟩

/-- The chords of the endings. -/
def endChords : List Waiting.Chord := [cC, cDm7, cG7, cF, cBb, cAb, cD, cG, cAm]

/-- Settling with two relations that agree on a set of chords, from a pile of them, is the same, and leaves a pile of
    them. -/
theorem settle_congr {α : Type} (r₁ r₂ : α → α → Bool) (S : List α) (h : ∀ y ∈ S, ∀ x ∈ S, r₁ y x = r₂ y x)
    (x : α) (hx : x ∈ S) : ∀ st : List α, (∀ y ∈ st, y ∈ S) →
      Pile.settle r₁ x st = Pile.settle r₂ x st ∧ ∀ y ∈ Pile.settle r₁ x st, y ∈ S
  | [], _ => ⟨rfl, by simp [Pile.settle]⟩
  | y :: st, hst => by
    have hy : y ∈ S := hst y (by simp)
    have hst' : ∀ z ∈ st, z ∈ S := fun z hz => hst z (by simp [hz])
    simp only [Pile.settle, h y hy x hx]
    split
    · exact settle_congr r₁ r₂ S h x hx st hst'
    · exact ⟨rfl, hst⟩

/-- **Two relations that agree on the chords read make the same pile.** -/
theorem pileOf_congr {α : Type} (r₁ r₂ : α → α → Bool) (S : List α) (h : ∀ y ∈ S, ∀ x ∈ S, r₁ y x = r₂ y x)
    (cs : List α) (hcs : ∀ c ∈ cs, c ∈ S) : Pile.pileOf r₁ cs = Pile.pileOf r₂ cs := by
  unfold Pile.pileOf
  suffices e : ∀ (cs st : List α), (∀ c ∈ cs, c ∈ S) → (∀ y ∈ st, y ∈ S) →
      cs.foldl (Pile.step r₁) st = cs.foldl (Pile.step r₂) st from e cs [] hcs (by simp)
  intro cs
  induction cs with
  | nil => intro _ _ _; rfl
  | cons c cs ih =>
    intro st hcs hst
    have hc : c ∈ S := hcs c (by simp)
    obtain ⟨e, hsub⟩ := settle_congr r₁ r₂ S h c hc st hst
    simp only [List.foldl_cons, Pile.step]
    rw [← e]
    apply ih
    · exact fun z hz => hcs z (by simp [hz])
    · intro z hz
      simp only [List.mem_cons] at hz
      rcases hz with rfl | hz
      · exact hc
      · exact hsub z hz

/-- Where `y` and `x` are one chord, or no jazz move joins them, Hearsight's relation is that of `baseDep`. -/
theorem waits_eq_base_of (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (y x : Waiting.Chord)
    (h : y = x ∨ Waiting.jazz cl (y.place - x.place) y x = none) :
    waits cl k pop y x = (Waiting.baseDep cl y x k pop).isSome := by
  rcases h with rfl | h
  · have e : Waiting.baseDep cl y y k pop = some .prolongs := by simp [Waiting.baseDep, Waiting.sameNote]
    simp [waits, Waiting.dep, e, Option.orElse]
  · simp only [waits, Waiting.dep, h]
    cases Waiting.baseDep cl y x k pop <;> rfl

/-- **The jazz moves do not touch the endings**: among their chords Hearsight's relation is that of `baseDep`. -/
theorem ends_agree (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) :
    ∀ y ∈ endChords, ∀ x ∈ endChords, waits cl k pop y x = (Waiting.baseDep cl y x k pop).isSome := by
  intro y hy x hx
  apply waits_eq_base_of
  simp only [endChords, List.mem_cons, List.not_mem_nil, or_false] at hy hx
  rcases hy with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    first
    | exact Or.inl rfl
    | exact Or.inr (by simp [Waiting.jazz, cC, cDm7, cG7, cF, cBb, cAb, cD, cG, cAm, Waiting.Chord.dominant,
        Waiting.Chord.majorLike])

/-- **The endings, with Hearsight's pile** (`WaitingClock.endingsHold` restated): in C major, ii⁷ V⁷ I closes, and
    with the pop steps the plagal (IV–I), Mixolydian (♭VII–I), Aeolian (♭VI–♭VII–I) and Lydian (II–IV–I) endings;
    the half cadence leaves G waiting and the deceptive one Am and G⁷ (the pile less C, its chords read as notes of
    the clock); without the pop steps IV–I does not close. -/
def endingsHold (cl : Waiting.Clock) : Prop :=
  pileC cl false [cC, cDm7, cG7, cC] = [cC] ∧ pileC cl true [cC, cF, cC] = [cC] ∧
    pileC cl true [cC, cF, cBb, cC] = [cC] ∧ pileC cl true [cC, cAb, cBb, cC] = [cC] ∧
    pileC cl true [cC, cD, cF, cC] = [cC] ∧
    ((pileC cl true [cC, cF, cG]).map (readChord cl)).filter (· ≠ readChord cl cC) = [readChord cl cG] ∧
    ((pileC cl true [cC, cG7, cAm]).map (readChord cl)).filter (· ≠ readChord cl cC) =
      [readChord cl cAm, readChord cl cG7] ∧
    pileC cl false [cC, cF, cC] ≠ [cC]

theorem readKey_C (cl : Waiting.Clock) : readKey cl ⟨0, .major⟩ = ⟨0, .major⟩ := by
  simp [readKey, modeOf, iv_zero]

theorem readChord_C (cl : Waiting.Clock) : readChord cl cC = (⟨0, .major⟩ : WaitingClock.Key cl.n).tonicChord := by
  simp [readChord, cC, famOf, sevOf, iv_zero, WaitingClock.Key.tonicChord, WaitingClock.Mode.tonicFamily]

theorem pileC_map (cl : Waiting.Clock) (pop : Bool) (cs : List Waiting.Chord) (hcs : ∀ c ∈ cs, c ∈ endChords) :
    (pileC cl pop cs).map (readChord cl) =
      WaitingClock.pileOf (cl.g : ZMod cl.n) pop ⟨0, .major⟩ (cs.map (readChord cl)) := by
  rw [pileC, waiting_pile_eq, pileOf_congr _ (fun y x => (Waiting.baseDep cl y x ⟨0, .major⟩ pop).isSome) endChords
    (ends_agree cl _ pop) cs hcs, ← readKey_C, pile_eq]

/-- The chord just read is on top of the pile. -/
theorem pileC_head (cl : Waiting.Clock) (pop : Bool) (cs : List Waiting.Chord) (x : Waiting.Chord) :
    (pileC cl pop (cs ++ [x])).head? = some x := by
  rw [pileC, List.foldl_append, List.foldl_cons, List.foldl_nil]
  exact Waiting.push_top _ _ _ _ _

/-- A progression ending on C closes with Hearsight's pile exactly when its chords, read on the clock, close with
    `WaitingClock`'s. -/
theorem closes_iff (cl : Waiting.Clock) (pop : Bool) (cs : List Waiting.Chord) (hcs : ∀ c ∈ cs ++ [cC], c ∈ endChords) :
    pileC cl pop (cs ++ [cC]) = [cC] ↔
      WaitingClock.Closes (cl.g : ZMod cl.n) pop ⟨0, .major⟩ ((cs ++ [cC]).map (readChord cl)) := by
  rw [WaitingClock.Closes, ← pileC_map cl pop _ hcs, ← readChord_C]
  constructor
  · intro h; rw [h]; rfl
  · intro h
    have hh := pileC_head cl pop cs cC
    obtain ⟨c, hc⟩ : ∃ c, pileC cl pop (cs ++ [cC]) = [c] := by
      rcases hp : pileC cl pop (cs ++ [cC]) with _ | ⟨c, _ | ⟨d, rest⟩⟩ <;> rw [hp] at h <;> simp at h
      exact ⟨c, rfl⟩
    rw [hc] at hh ⊢
    simp only [List.head?_cons, Option.some.injEq] at hh
    rw [hh]

theorem leftOpen_eq (cl : Waiting.Clock) (pop : Bool) (cs : List Waiting.Chord) (hcs : ∀ c ∈ cs, c ∈ endChords) :
    WaitingClock.leftOpen (cl.g : ZMod cl.n) pop ⟨0, .major⟩ (cs.map (readChord cl)) =
      ((pileC cl pop cs).map (readChord cl)).filter (· ≠ readChord cl cC) := by
  rw [WaitingClock.leftOpen, ← pileC_map cl pop _ hcs, readChord_C]

/-- **Hearsight's endings are `WaitingClock`'s**, on every clock. -/
theorem endingsHold_iff (cl : Waiting.Clock) :
    endingsHold cl ↔ WaitingClock.endingsHold (cl.g : ZMod cl.n) := by
  have c1 := closes_iff cl false [cC, cDm7, cG7] (by decide)
  have c2 := closes_iff cl true [cC, cF] (by decide)
  have c3 := closes_iff cl true [cC, cF, cBb] (by decide)
  have c4 := closes_iff cl true [cC, cAb, cBb] (by decide)
  have c5 := closes_iff cl true [cC, cD, cF] (by decide)
  have c6 := closes_iff cl false [cC, cF] (by decide)
  have l1 := leftOpen_eq cl true [cC, cF, cG] (by decide)
  have l2 := leftOpen_eq cl true [cC, cG7, cAm] (by decide)
  simp only [List.cons_append, List.nil_append] at c1 c2 c3 c4 c5 c6
  rw [endingsHold, ne_eq, c1, c2, c3, c4, c5, c6, ← l1, ← l2]
  exact Iff.rfl

/-- **The endings hold exactly when the fifth goes round the clock in at least 4 steps, and not in 5**
    (`WaitingClock.endingsByOrder`): on a clock where five fifths make the octave, V–vi reads as ♭VI–♭VII and the
    pop step ♭VI → ♭VII settles V after the deceptive cadence. -/
theorem endingsHold_iff_order (cl : Waiting.Clock) [NeZero cl.n] :
    endingsHold cl ↔ 4 ≤ addOrderOf (cl.g : ZMod cl.n) ∧ addOrderOf (cl.g : ZMod cl.n) ≠ 5 :=
  (endingsHold_iff cl).trans (WaitingClock.endingsByOrder cl.n _)

/-- On the sketchpad's clocks of 12, 19 and 31 notes, with fifths of 7, 11 and 18 steps, the fifth goes round in 12,
    19 and 31 steps, so the endings hold (`WaitingClock.endings_clocks` checks them by `decide`). -/
theorem endings_clocks : ∀ cl ∈ Waiting.clocks, endingsHold cl := by
  simp only [Waiting.clocks, List.mem_cons, List.not_mem_nil, or_false]
  rintro cl (rfl | rfl | rfl)
  · have : NeZero (⟨12, 7⟩ : Waiting.Clock).n := ⟨by decide⟩
    rw [endingsHold_iff_order]
    show 4 ≤ addOrderOf ((7 : ℕ) : ZMod 12) ∧ addOrderOf ((7 : ℕ) : ZMod 12) ≠ 5
    rw [ZMod.addOrderOf_coe _ (by norm_num)]; norm_num
  · have : NeZero (⟨19, 11⟩ : Waiting.Clock).n := ⟨by decide⟩
    rw [endingsHold_iff_order]
    show 4 ≤ addOrderOf ((11 : ℕ) : ZMod 19) ∧ addOrderOf ((11 : ℕ) : ZMod 19) ≠ 5
    rw [ZMod.addOrderOf_coe _ (by norm_num)]; norm_num
  · have : NeZero (⟨31, 18⟩ : Waiting.Clock).n := ⟨by decide⟩
    rw [endingsHold_iff_order]
    show 4 ≤ addOrderOf ((18 : ℕ) : ZMod 31) ∧ addOrderOf ((18 : ℕ) : ZMod 31) ≠ 5
    rw [ZMod.addOrderOf_coe _ (by norm_num)]; norm_num

end Bridge
