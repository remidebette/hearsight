import MusicSpec.ModeChain

/-!
# The line of fifths: where a loop's notes lie, how wide, and their centre of gravity

The spec of `modes.line_position`, `line_low`, `line_span`, `line_centre`, `line_windows`, `line_outside` and
`line_reading` (the theory guide's page "Keys and modes", docs/keys.html). After D. Temperley, "Scalar Shift in Popular
Music", Music Theory Online 17(4) (2011): the notes of a song section laid on the line of fifths, measured from the home
note ([3.2]-[3.3]); what matters is the span and its mean position, its "center of gravity" ([3.5]); the union of major
and minor, the "supermode", is ten adjacent positions, ♭6 to 7 ([2.2]). Temperley's line keeps spellings apart (F♯ is
not G♭); here notes are pitch classes, so the line wraps round the clock, and where each note is put is our rule.

**On every clock: positions on the line.** With a generator g, the note `k` generators above the home note (`k` of
any sign) is `lineNote g k`; `n` generators on (the clock's size) it is the same note (`lineNote_period`). The position
of a note in the window of `n` positions from `low` is the first `k` there that reaches it (`linePos`): a position of
the note, in the window (`linePos_spec`); none when the generator does not reach it (on 24 notes the fifth, 14, reaches
the 12 even notes only). A window of `d` positions from `s` has the sum of its positions `windowSum s d`; one step along
adds `d` (`windowSum_succ`), so the mean position, its centre of gravity, rises by exactly one at each step and the
windows are strictly ordered by it (`windowSum_lt`); two windows of `d` that overlap or touch make one run of positions
(`window_union`). All by `omega` and induction: nothing here uses the 12 or the fifth.

**On 12 notes, with the fifth.** The window used is one of the three that hold the ten positions of major and minor,
♭VI (-4) to VII (+5): -6 to +5, -5 to +6 or -4 to +7, where only ♭II (-5, or ♯I at +7) and ♯IV (+6, or ♭V at -6)
move, or a fourth, -3 to +8, where ♭VI is read as ♯V (+8) (`lows`). It is the one giving the narrowest span, then the
nearest -5 to +6 (♭II to ♯IV, the strip of the page), then the flatter (`low12`): the fourth only when it is strictly
narrower than the three, as for the G♯ of III with B or C♯ and nothing flatter than ♭III (the pentatonic-triad
structure I II III V VI, whose cross-relations 1/♯1 and 5/♯5 N. Biamonte lists, "Triadic Modal and Pentatonic Patterns
in Rock Music", Music Theory Spectrum 32(2) 2010, Example 20 p. 105). Our rule. Then:
- the seven modes are the seven windows of 7 that hold the home note, from Locrian (-6 to 0) to Lydian (0 to +6), and
  their centres of gravity are -3 to +3, one apart, Lydian highest (`mode_positions`, `mode_centres`);
- major and minor together are ten adjacent positions, -4 to +5 (`supermode_ten`);
- a set of notes with the home note fits a mode on it exactly when its span is at most 7 positions wide
  (`fits_iff_span`), and the modes it fits are the windows of 7 that hold its span (`fits_windows`), but for the
  tritone alone, with or without the home note, which Locrian and Lydian both hold and which is placed in one of
  them (the same two sets as `ModeChain.fits_run`); a set whose span lies in -4 to +5 lies in major and minor together
  (`supermode_of_span`), and a set of major and minor's notes spans -4 to +5 but when it is read with ♭VI as ♯V
  (`span_of_supermode`: 32 sets, A♭ with B and nothing flatter). For all 4,096 sets on C; on every home note the same,
  the notes moved with it (`lineReading_shift`).
- A loop (`lineReading`): the mode it is read in (`ModeChain.mixtureMode`), each chord's notes as positions, placed to
  agree with that mode (`readingLow`: the fewest notes outside its window, then as above), the span and centre of
  gravity of all its notes, the modes it fits (the windows of 7 holding its span), the notes outside the mode's window
  with their side and distance (`outsideOf`: negative on the flat side), and whether it stays in major and minor
  together; its roots when they fill a stretch of the line with no gap, three or more (`rootRun`), and the degrees it
  holds in two forms, seven places apart (`twoForms`: the same degree, one a sharp more, on every clock:
  `twoForms_degree`). On C: the guide's loops (`line_examples`), the five pentatonic-triad structures five roots in a
  row with Biamonte's cross-relations (`pentatonic_examples`, her Examples 20 and 21, p. 105). The verdict and its
  words are the page's.

What depends on the 12 notes: the windows `lows` and the ten positions, the seven modes as windows (Scale.lean, by
`ModeChain.mode_is_window`). Compared with the Python by scripts/spec_test.py: `line.tsv`, `linereading.tsv`.
-/

namespace LineOfFifths

open Clock ModeChain

/-! ## On every clock: positions on the line -/

/-- The note `k` generators above the home note (0) on the line of a generator `g`, `k` of any sign. -/
def lineNote {n : Nat} [NeZero n] (g : Fin n) (k : Int) : Fin n := chainNote g (k % (n : Int)).toNat

/-- `n` generators on, the same note: the line wraps round the clock. -/
theorem lineNote_period {n : Nat} [NeZero n] (g : Fin n) (k : Int) : lineNote g (k + n) = lineNote g k := by
  simp only [lineNote, Int.add_emod_right]

/-- The position of the note `d` above the home note in the window of `n` positions from `low`: the first there
    whose note it is; none when the generator does not reach it. -/
def linePos {n : Nat} [NeZero n] (g : Fin n) (low : Int) (d : Fin n) : Option Int :=
  ((List.range n).find? fun (j : Nat) => lineNote g (low + (j : Int)) == d).map fun (j : Nat) => low + (j : Int)

/-- A position found is a position of the note, in the window. -/
theorem linePos_spec {n : Nat} [NeZero n] (g : Fin n) (low : Int) (d : Fin n) (k : Int) (h : linePos g low d = some k) :
    lineNote g k = d ∧ low ≤ k ∧ k < low + n := by
  unfold linePos at h
  cases hf : (List.range n).find? (fun (j : Nat) => lineNote g (low + (j : Int)) == d) with
  | none => simp [hf] at h
  | some j =>
    simp only [hf, Option.map_some, Option.some.injEq] at h
    have hm := List.mem_of_find?_eq_some hf
    have hp := List.find?_some hf
    simp only [List.mem_range, beq_iff_eq] at hm hp
    subst h
    exact ⟨hp, by omega, by omega⟩

/-- The sum of the positions of the window of `d` from `s`. -/
def windowSum (s : Int) (d : Nat) : Int := ((List.range d).map fun (j : Nat) => s + (j : Int)).sum

/-- One step along adds `d`: the mean position rises by one. -/
theorem windowSum_succ (s : Int) (d : Nat) : windowSum (s + 1) d = windowSum s d + d := by
  induction d with
  | zero => simp [windowSum]
  | succ d ih =>
    simp only [windowSum, List.range_succ, List.map_append, List.sum_append, List.map_cons, List.map_nil,
      List.sum_cons, List.sum_nil] at ih ⊢
    omega

/-- So the windows are strictly ordered by their centre of gravity, the further sharp the higher. -/
theorem windowSum_lt (s : Int) (d : Nat) (hd : 0 < d) : windowSum s d < windowSum (s + 1) d := by
  rw [windowSum_succ]; omega

/-- Two windows of `d` that overlap or touch make one run of positions, from the first's start to the second's end. -/
theorem window_union (s s' k : Int) (d : Nat) (h₁ : s ≤ s') (h₂ : s' ≤ s + d) :
    ((s ≤ k ∧ k < s + d) ∨ (s' ≤ k ∧ k < s' + d)) ↔ (s ≤ k ∧ k < s' + d) := by
  omega

/-- The positions of the home note (0) and of the notes `ds` above it, in the window from `low`. -/
def placeIn {n : Nat} [NeZero n] (g : Fin n) (low : Int) (ds : List (Fin n)) : List Int :=
  0 :: (ds.filter (· != 0)).filterMap (linePos g low)

/-- The lowest and highest of positions, with the home note's 0. -/
def spanOf (ks : List Int) : Int × Int := (ks.foldl min 0, ks.foldl max 0)

def widthOf (ks : List Int) : Int := (spanOf ks).2 - (spanOf ks).1

/-- The window `l` places `ds` better than `b`: a narrower span, then nearer `pref`, then lower. -/
def betterLow {n : Nat} [NeZero n] (g : Fin n) (pref : Int) (ds : List (Fin n)) (l b : Int) : Bool :=
  widthOf (placeIn g l ds) < widthOf (placeIn g b ds) ||
    (widthOf (placeIn g l ds) == widthOf (placeIn g b ds) &&
      ((l - pref).natAbs < (b - pref).natAbs || ((l - pref).natAbs == (b - pref).natAbs && l < b)))

/-- The window used, among `lows`: the best by `betterLow`. -/
def lineLow {n : Nat} [NeZero n] (g : Fin n) (lows : List Int) (pref : Int) (ds : List (Fin n)) : Int :=
  lows.foldl (fun b l => if betterLow g pref ds l b then l else b) (lows.headD pref)

/-- The scale degree at position `k` of the line from the home note, spelled along the line: from -1 to +5 the plain
    degrees IV I V II VI III VII (a fifth is four steps of a seven-note scale), a sharp more every seven positions up
    and a flat more every seven down. A fact of seven-note scales, not of the clock. -/
def lineDegree (k : Int) : String :=
  let acc := (k + 1) / 7
  (if acc ≥ 0 then String.join (List.replicate acc.toNat "♯") else String.join (List.replicate (-acc).toNat "♭")) ++
    ["I", "II", "III", "IV", "V", "VI", "VII"].getD (4 * k % 7).toNat "?"

/-- The strip of the page, -6 to +7. -/
theorem strip_degrees : (List.range 14).map (fun (j : Nat) => lineDegree ((j : Int) - 6)) =
    ["♭V", "♭II", "♭VI", "♭III", "♭VII", "IV", "I", "V", "II", "VI", "III", "VII", "♯IV", "♯I"] := by decide +kernel

/-! ## On 12 notes, with the fifth -/

/-- The three windows of 12 positions that hold the ten of major and minor, -4 to +5, and the one that reads ♭VI as
    ♯V, -3 to +8: last, so that it is taken only when strictly narrower. -/
def lows : List Int := [-6, -5, -4, -3]

/-- The strip's own window: ♭II (-5) to ♯IV (+6). -/
def pref : Int := -5

def low12 (ds : List PC) : Int := lineLow (7 : PC) lows pref ds

/-- The distinct positions of the home note and `ds`, in the window from `low`, low to high (positions on 12 notes
    are within -12 to +12); `place12` in the window used. -/
def placed12 (low : Int) (ds : List PC) : List Int :=
  ((List.range 25).map fun (j : Nat) => (j : Int) - 12).filter (placeIn (7 : PC) low ds).contains

def place12 (ds : List PC) : List Int := placed12 (low12 ds) ds

/-- The span (lowest, highest), the sum and the number of the positions of `ds` with the home note: the centre of
    gravity is the sum over the number. -/
def lineFacts (ds : List PC) : Int × Int × Int × Nat :=
  let ks := place12 ds
  ((spanOf ks).1, (spanOf ks).2, ks.sum, ks.length)

/-- The modes (by brightness, Scale.lean) whose window of 7, from `m` - 6 to `m`, holds the positions `lo` to `hi`. -/
def windowsHolding (lo hi : Int) : List Nat := (List.range 7).filter fun (m : Nat) => decide ((m : Int) - 6 ≤ lo ∧ hi ≤ (m : Int))

/-- The positions of `ks` outside mode `m`'s window, each with how far past its end: negative past the flat end. -/
def outsideOf (ks : List Int) (m : Nat) : List (Int × Int) :=
  ks.filterMap fun k => if k < (m : Int) - 6 then some (k, k - ((m : Int) - 6)) else if k > m then some (k, k - m) else none

/-- The window a loop read in mode `m` is placed in, among `lows`: the fewest of its positions outside `m`'s window,
    then as `lineLow` (so the tritone of a loop read in Locrian goes to -6, in Lydian to +6). -/
def readingLow (ds : List PC) (m : Nat) : Int :=
  lows.foldl (fun b l =>
    if (outsideOf (placed12 l ds) m).length < (outsideOf (placed12 b ds) m).length ||
        ((outsideOf (placed12 l ds) m).length == (outsideOf (placed12 b ds) m).length && betterLow (7 : PC) pref ds l b)
    then l else b) (lows.headD pref)

/-- Major and minor together: -4 to +5. -/
def supermode : Int × Int := (-4, 5)

/-- The seven modes are the seven windows of 7 that hold the home note: mode `m` from `m` - 6 to `m`. -/
theorem mode_positions : ∀ m : Fin 7, place12 (modeSteps m.val) = (List.range 7).map fun (j : Nat) => (m.val : Int) - 6 + (j : Int) := by
  decide

/-- Their centres of gravity, the sum of the seven positions over 7, are -3 to +3: Locrian -3, Phrygian -2, minor -1,
    Dorian 0, Mixolydian +1, major +2, Lydian +3. -/
theorem mode_centres : (List.range 7).map (fun (m : Nat) => lineFacts (modeSteps m)) =
    (List.range 7).map fun (m : Nat) => ((m : Int) - 6, (m : Int), 7 * ((m : Int) - 3), 7) := by
  decide

/-- Major and minor together are ten adjacent positions, ♭VI to VII. -/
theorem supermode_ten : place12 (modeSteps 5 ++ modeSteps 2) = (List.range 10).map fun (j : Nat) => (j : Int) - 4 := by decide +kernel

/-- The facts below for one set of notes on C, picked by the bits of `s` (`ModeChain.pickedNotes`): it fits a
    mode exactly when its span is at most 7 positions wide; the modes it fits are the windows of 7 holding its span,
    but for the tritone alone, with or without the home note (Locrian and Lydian both hold it, and it is placed in one
    of them); a span in -4 to +5 is notes of major and minor together, and notes of major and minor together span -4
    to +5 unless they are read in the window that makes ♭VI ♯V. -/
def spanFacts (s : Nat) : Bool :=
  let S := pickedNotes s
  let f := lineFacts S
  let both := S.all (fun x => (modeSteps 5).contains x || (modeSteps 2).contains x)
  let within := decide (supermode.1 ≤ f.1 ∧ f.2.1 ≤ supermode.2)
  ((fitsModes S 0).isEmpty == !decide (f.2.1 - f.1 ≤ 6)) &&
    (fitsModes S 0 == windowsHolding f.1 f.2.1 || S == [6] || S == [0, 6]) &&
    (!within || both) && (!both || within || low12 S == -3)

/-- They hold for all 4,096 sets of notes on C (on every home note by `lineReading_shift`), checked 256 at a time. -/
theorem span_facts_0 : (List.range' 0 256).all spanFacts = true := by decide +kernel
theorem span_facts_1 : (List.range' 256 256).all spanFacts = true := by decide +kernel
theorem span_facts_2 : (List.range' 512 256).all spanFacts = true := by decide +kernel
theorem span_facts_3 : (List.range' 768 256).all spanFacts = true := by decide +kernel
theorem span_facts_4 : (List.range' 1024 256).all spanFacts = true := by decide +kernel
theorem span_facts_5 : (List.range' 1280 256).all spanFacts = true := by decide +kernel
theorem span_facts_6 : (List.range' 1536 256).all spanFacts = true := by decide +kernel
theorem span_facts_7 : (List.range' 1792 256).all spanFacts = true := by decide +kernel
theorem span_facts_8 : (List.range' 2048 256).all spanFacts = true := by decide +kernel
theorem span_facts_9 : (List.range' 2304 256).all spanFacts = true := by decide +kernel
theorem span_facts_10 : (List.range' 2560 256).all spanFacts = true := by decide +kernel
theorem span_facts_11 : (List.range' 2816 256).all spanFacts = true := by decide +kernel
theorem span_facts_12 : (List.range' 3072 256).all spanFacts = true := by decide +kernel
theorem span_facts_13 : (List.range' 3328 256).all spanFacts = true := by decide +kernel
theorem span_facts_14 : (List.range' 3584 256).all spanFacts = true := by decide +kernel
theorem span_facts_15 : (List.range' 3840 256).all spanFacts = true := by decide +kernel

theorem span_facts (s : Nat) (hs : s < 4096) : spanFacts s = true := by
  have h16 : s / 256 < 16 := by omega
  match hk : s / 256 with
  | 0 => exact List.all_eq_true.mp span_facts_0 s (List.mem_range'_1.mpr (by omega))
  | 1 => exact List.all_eq_true.mp span_facts_1 s (List.mem_range'_1.mpr (by omega))
  | 2 => exact List.all_eq_true.mp span_facts_2 s (List.mem_range'_1.mpr (by omega))
  | 3 => exact List.all_eq_true.mp span_facts_3 s (List.mem_range'_1.mpr (by omega))
  | 4 => exact List.all_eq_true.mp span_facts_4 s (List.mem_range'_1.mpr (by omega))
  | 5 => exact List.all_eq_true.mp span_facts_5 s (List.mem_range'_1.mpr (by omega))
  | 6 => exact List.all_eq_true.mp span_facts_6 s (List.mem_range'_1.mpr (by omega))
  | 7 => exact List.all_eq_true.mp span_facts_7 s (List.mem_range'_1.mpr (by omega))
  | 8 => exact List.all_eq_true.mp span_facts_8 s (List.mem_range'_1.mpr (by omega))
  | 9 => exact List.all_eq_true.mp span_facts_9 s (List.mem_range'_1.mpr (by omega))
  | 10 => exact List.all_eq_true.mp span_facts_10 s (List.mem_range'_1.mpr (by omega))
  | 11 => exact List.all_eq_true.mp span_facts_11 s (List.mem_range'_1.mpr (by omega))
  | 12 => exact List.all_eq_true.mp span_facts_12 s (List.mem_range'_1.mpr (by omega))
  | 13 => exact List.all_eq_true.mp span_facts_13 s (List.mem_range'_1.mpr (by omega))
  | 14 => exact List.all_eq_true.mp span_facts_14 s (List.mem_range'_1.mpr (by omega))
  | 15 => exact List.all_eq_true.mp span_facts_15 s (List.mem_range'_1.mpr (by omega))
  | k + 16 => omega

/-- So, for each set: it fits a mode on C exactly when its span is at most 7 positions wide. -/
theorem fits_iff_span (s : Nat) (hs : s < 4096) :
    (fitsModes (pickedNotes s) 0).isEmpty = !decide ((lineFacts (pickedNotes s)).2.1 - (lineFacts (pickedNotes s)).1 ≤ 6) := by
  have h := span_facts s hs
  simp only [spanFacts, Bool.and_eq_true, beq_iff_eq] at h
  exact h.1.1.1

/-- The modes it fits are the windows of 7 holding its span, but for the tritone alone. -/
theorem fits_windows (s : Nat) (hs : s < 4096) :
    fitsModes (pickedNotes s) 0 = windowsHolding (lineFacts (pickedNotes s)).1 (lineFacts (pickedNotes s)).2.1 ∨
      pickedNotes s = [6] ∨ pickedNotes s = [0, 6] := by
  have h := span_facts s hs
  simp only [spanFacts, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at h
  rcases h.1.1.2 with (h | h) | h
  · exact Or.inl h
  · exact Or.inr (Or.inl h)
  · exact Or.inr (Or.inr h)

/-- Two steps of Boolean reasoning the next two theorems use. -/
theorem bool_imp {a b : Bool} (h : (!a || b) = true) (ha : a = true) : b = true := by
  cases a <;> cases b <;> simp_all

theorem bool_or_false {a b : Bool} (h : (a || b) = true) (hb : b = false) : a = true := by
  cases a <;> cases b <;> simp_all

/-- A span in -4 to +5 is notes of major and minor together. -/
theorem supermode_of_span (s : Nat) (hs : s < 4096)
    (h₁ : supermode.1 ≤ (lineFacts (pickedNotes s)).1) (h₂ : (lineFacts (pickedNotes s)).2.1 ≤ supermode.2) :
    (pickedNotes s).all (fun x => (modeSteps 5).contains x || (modeSteps 2).contains x) = true := by
  have h := span_facts s hs
  simp only [spanFacts, Bool.and_eq_true] at h
  exact bool_imp h.1.2 (decide_eq_true ⟨h₁, h₂⟩)

/-- Notes of major and minor together span -4 to +5, unless they are read with ♭VI as ♯V (window -3). -/
theorem span_of_supermode (s : Nat) (hs : s < 4096)
    (hb : (pickedNotes s).all (fun x => (modeSteps 5).contains x || (modeSteps 2).contains x) = true)
    (hl : low12 (pickedNotes s) ≠ -3) :
    supermode.1 ≤ (lineFacts (pickedNotes s)).1 ∧ (lineFacts (pickedNotes s)).2.1 ≤ supermode.2 := by
  have h := span_facts s hs
  simp only [spanFacts, Bool.and_eq_true] at h
  have hl' : (low12 (pickedNotes s) == -3) = false := by simpa using hl
  exact of_decide_eq_true (bool_imp (bool_or_false h.2 hl') hb)

/-! ## A loop on the line -/

/-- The roots' places (each chord's first position) when they fill a stretch of the line with no gap, three or more:
    (lowest, highest). Our threshold: two roots side by side are any fifth. -/
def rootRun (chords : List (List (Option Int))) : Option (Int × Int) :=
  let rs := (chords.filterMap fun c => c.head?.bind id).eraseDups
  let lo := rs.foldl min (rs.headD 0)
  let hi := rs.foldl max (rs.headD 0)
  if 3 ≤ rs.length ∧ (rs.length : Int) = hi - lo + 1 then some (lo, hi) else none

/-- The pairs of positions seven apart among `ks`, low to high: one degree in two forms. -/
def twoForms (ks : List Int) : List (Int × Int) := (ks.filter fun k => ks.contains (k + 7)).map fun k => (k, k + 7)

/-- Seven places apart on the line is the same degree of a seven-note scale with one sharp more (`lineDegree`: the same
    numeral, `(k + 1) / 7` one more), on every clock. -/
theorem twoForms_degree (k : Int) : 4 * (k + 7) % 7 = 4 * k % 7 ∧ (k + 7 + 1) / 7 = (k + 1) / 7 + 1 := by
  omega

/-- A loop read on the line of fifths. -/
structure LineReading where
  /-- the window used -/
  low : Int
  /-- each chord's notes as positions -/
  chords : List (List (Option Int))
  /-- the lowest and highest position of all its notes and the home note -/
  lo : Int
  hi : Int
  /-- the sum and number of the distinct positions: the centre of gravity is their quotient -/
  sum : Int
  count : Nat
  /-- the modes whose window holds the span -/
  fits : List Nat
  /-- the mode it is read in (`ModeChain.mixtureMode`) -/
  mode : Nat
  /-- the positions outside that mode's window, with how far past its end -/
  outside : List (Int × Int)
  /-- whether the span lies in major and minor together -/
  inSupermode : Bool
  /-- the roots' places when they are a run of the line -/
  roots : Option (Int × Int)
  /-- the degrees in two forms, seven places apart -/
  forms : List (Int × Int)
  deriving DecidableEq, Repr

def lineReading (loop : List (List PC)) (home : PC) (prefer : Nat) : LineReading :=
  let ds := loop.flatten.map (· - home)
  let m := mixtureMode loop home prefer
  let low := readingLow ds m
  let ks := placed12 low ds
  let lo := (spanOf ks).1
  let hi := (spanOf ks).2
  let chords := loop.map fun c => c.map fun x => linePos (7 : PC) low (x - home)
  { low := low, chords := chords, lo := lo, hi := hi,
    sum := ks.sum, count := ks.length, fits := windowsHolding lo hi, mode := m, outside := outsideOf ks m,
    inSupermode := decide (supermode.1 ≤ lo ∧ hi ≤ supermode.2), roots := rootRun chords, forms := twoForms ks }

/-- Moved to another home note with its notes, a loop reads the same on the line. -/
theorem lineReading_shift (loop : List (List PC)) (home n : PC) (prefer : Nat) :
    lineReading (loop.map (·.map (· + n))) (home + n) prefer = lineReading loop home prefer := by
  have hd : ((loop.map (·.map (· + n))).flatten.map (· - (home + n))) = loop.flatten.map (· - home) := by
    simp [List.map_flatten, List.map_map, Function.comp_def, sub_raise]
  simp only [lineReading, hd, mixtureMode_shift, List.map_map, Function.comp_def, sub_raise]

/-- On C, preferring major: I IV V fits major alone, centre of gravity +2 (14 / 7); I ♭VII IV fits Mixolydian; I iv is
    major with A♭ three past its flat end; I ♭VI ♭VII is read in Mixolydian with A♭ and E♭ two and one past its flat
    end, inside major and minor; I ♭III IV, both thirds, is major with E♭ and B♭ past its flat end; i ♭II fits Phrygian,
    D♭ at -5, outside major and minor. -/
theorem line_examples :
    ((lineReading [[0, 4, 7], [5, 9, 0], [7, 11, 2]] 0 5).fits, (lineReading [[0, 4, 7], [5, 9, 0], [7, 11, 2]] 0 5).sum,
      (lineReading [[0, 4, 7], [5, 9, 0], [7, 11, 2]] 0 5).count) = ([5], 14, 7) ∧
    (lineReading [[0, 4, 7], [10, 2, 5], [5, 9, 0]] 0 5).fits = [4] ∧
    ((lineReading [[0, 4, 7], [5, 8, 0]] 0 5).mode, (lineReading [[0, 4, 7], [5, 8, 0]] 0 5).outside) = (5, [(-4, -3)]) ∧
    ((lineReading [[0, 4, 7], [8, 0, 3], [10, 2, 5]] 0 5).mode, (lineReading [[0, 4, 7], [8, 0, 3], [10, 2, 5]] 0 5).outside,
      (lineReading [[0, 4, 7], [8, 0, 3], [10, 2, 5]] 0 5).inSupermode) = (4, [(-4, -2), (-3, -1)], true) ∧
    ((lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0]] 0 5).mode, (lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0]] 0 5).outside)
      = (5, [(-3, -2), (-2, -1)]) ∧
    ((lineReading [[0, 3, 7], [1, 5, 8]] 0 5).fits, (lineReading [[0, 3, 7], [1, 5, 8]] 0 5).lo,
      (lineReading [[0, 3, 7], [1, 5, 8]] 0 5).inSupermode) = ([1], -5, false) := by
  decide +kernel

/-- The five pentatonic-triad structures on C (major triads on the notes of a pentatonic scale, the home note on each
    of its five notes: N. Biamonte 2010, Example 20 p. 105), preferring major: each is five roots in a row on the line
    holding I, as on her circle of fifths (Example 21, p. 105): ♭III to V, I to III, ♭VII to II, ♭VI to I, IV to VI;
    and each holds two degrees in two forms, her cross-relations: ♭3/3 and ♭7/7, 1/♯1 and 5/♯5, 4/♯4 and ♭7/7, ♭3/3
    and ♭6/6, 1/♯1 and 4/♯4. The second is read with ♭VI as ♯V (the window -3), so its G♯ is the ♯5. -/
theorem pentatonic_examples :
    ((lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0], [7, 11, 2], [10, 2, 5]] 0 5).roots,
      (lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0], [7, 11, 2], [10, 2, 5]] 0 5).forms) = (some (-3, 1), [(-3, 4), (-2, 5)]) ∧
    ((lineReading [[0, 4, 7], [2, 6, 9], [4, 8, 11], [7, 11, 2], [9, 1, 4]] 0 5).roots,
      (lineReading [[0, 4, 7], [2, 6, 9], [4, 8, 11], [7, 11, 2], [9, 1, 4]] 0 5).forms,
      (lineReading [[0, 4, 7], [2, 6, 9], [4, 8, 11], [7, 11, 2], [9, 1, 4]] 0 5).low) = (some (0, 4), [(0, 7), (1, 8)], -3) ∧
    ((lineReading [[0, 4, 7], [2, 6, 9], [5, 9, 0], [7, 11, 2], [10, 2, 5]] 0 5).roots,
      (lineReading [[0, 4, 7], [2, 6, 9], [5, 9, 0], [7, 11, 2], [10, 2, 5]] 0 5).forms) = (some (-2, 2), [(-2, 5), (-1, 6)]) ∧
    ((lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0], [8, 0, 3], [10, 2, 5]] 0 5).roots,
      (lineReading [[0, 4, 7], [3, 7, 10], [5, 9, 0], [8, 0, 3], [10, 2, 5]] 0 5).forms) = (some (-4, 0), [(-4, 3), (-3, 4)]) ∧
    ((lineReading [[0, 4, 7], [2, 6, 9], [5, 9, 0], [7, 11, 2], [9, 1, 4]] 0 5).roots,
      (lineReading [[0, 4, 7], [2, 6, 9], [5, 9, 0], [7, 11, 2], [9, 1, 4]] 0 5).forms) = (some (-1, 3), [(-1, 6), (0, 7)]) := by
  decide +kernel

/-- The five pentatonic-triad structures in Biamonte's order (the Python's `modes.PENTATONIC_TRIADS`): a name, then the
    numerals of one of the guide's loops (`ModeChain.mixtureLoops`). -/
def pentatonicTriads : List (String × String) :=
  [("Pentatonic 1 (minor)", "I ♭III IV V ♭VII"), ("Pentatonic 2 (major)", "I II III V VI"),
   ("Pentatonic 3", "I II IV V ♭VII"), ("Pentatonic 4", "I ♭III IV ♭VI ♭VII"), ("Pentatonic 5", "I II IV V VI")]

/-- Each names one of the guide's loops, all five major triads, the home chord first. -/
theorem pentatonicTriads_named : pentatonicTriads.all (fun p => (mixtureLoops.find? (·.1 == p.2)).any fun l =>
    l.2.length == 5 && l.2.all (·.2 == "") && l.2.head? == some (0, "")) = true := by decide

/-! ## The guide's pairs of loops -/

/-- The pairs of the page's "compare with" (the Python's `modes.SECTION_PAIRS`): a name, then the numerals of two of
    the guide's loops (`ModeChain.mixtureLoops`), a verse and a chorus. Generic progressions, not songs. -/
def sectionPairs : List (String × String × String) :=
  [("Mixolydian verse, major chorus", "I ♭VII IV", "I IV V"),
   ("rarer: major verse, flat-side chorus", "I IV V", "I ♭VI ♭VII"),
   ("minor verse, major chorus", "i ♭VI ♭III ♭VII", "I V vi IV")]

/-- Each names two of the guide's loops. -/
theorem sectionPairs_named : sectionPairs.all (fun p => (mixtureLoops.map (·.1)).contains p.2.1 &&
    (mixtureLoops.map (·.1)).contains p.2.2) = true := by decide

end LineOfFifths
