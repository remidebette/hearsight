import MusicSpec.MirrorModes
import MusicSpec.Shapes

/-!
# Keys and modes: the chain of a generator, the modes one note apart, a loop read as a mode or a mixture

The spec of `modes.chain`, `chain_step`, `changed`, `characteristic`, `characteristic_chords`, `relatives` and
`mixture` (the theory guide's page "Keys and modes", docs/keys.html).

**On every clock: a window along a chain.** Take a note, a generator g (a step of the clock) and the notes 0, g,
g + g, … up the chain (`chainNote`). A window is `d` of them in a row, from the `s`-th (`window`). One step along
the chain drops the window's first note and brings one new note at the other end (`window_succ`), the dropped note
moved up by `d` generators (`chainNote_add`); `d` steps move every note of the window up by `d` generators
(`window_shift`). When no fewer than `d` + 1 generators come back to the same note (the window and its next note all
different), the note that leaves is not in the new window and the note that comes was not in the old one: exactly
one note changes (`one_note_changes`). These hold for every clock size `n`, every generator, every window size, by
`grind` and induction: nothing here uses the 12.

**On 12 notes, with the fifth: the seven modes.** The modes are the windows of 7 fifths (`mode_is_window`, Scale.lean's
`modeFifths`): brightness `m` is the window from 6 + `m`. Seven fifths are one half step (`fifth_window_step`) and no
fewer than 12 fifths come back (`fifths_come_back`), so one step brighter raises one note by a half step: the flat
end, and the next step brighter raises the note a fifth above it (`raised_by_fifths`: ♭5, ♭2, ♭6, ♭3, ♭7, 4, from
Locrian to Lydian). On 19 notes (fifth 11), 24 (fifth 14) and 31 (fifth 18), seven fifths are 1, 2 and 2 steps of
the clock (`other_clocks`): the same rule makes their own modes, one note moved by that much.

**Modes apart.** Two modes on one home note differ in exactly as many notes as they are steps apart in brightness,
each by a half step, the brighter one higher (`changed_count`, `changed_half_step`): a chord borrowed n steps darker
brings at most n lowered notes. As sets of notes the same, but Locrian and Lydian, six steps apart, differ in five:
both hold the tritone above the home note, as ♭5 and as ♯4 (`changed_as_sets`).

**The characteristic note** (`characteristic`): the note a mode changes from its neighbour towards the nearer of
major and minor (`nearestReference`): Lydian ♯4, Mixolydian ♭7, Dorian 6, Phrygian ♭2, Locrian ♭5, none for major and
minor (`characteristic_table`); the nearer reference lacks it (`characteristic_not_in_reference`). Its chords
(`characteristicChords`): the mode's chords that hold it, the diminished one left out: one major and one minor in
every mode but major and minor, on every home note (`characteristic_chords_two`). The rule is ours.

**Relative and parallel.** The relative modes are one set of notes read from each of its notes (`relatives`): the
seven modes once each (`relatives_once`). The parallel modes are the seven on one home note.

**A loop read as a mode or a mixture** (`mixture`). A loop is a list of chords, each a list of notes, its root
first; any number of chords, of any size. A mode on the home note holds the loop exactly when it holds each chord
(`pure_iff_each`, for every loop). The loop is read in the mode that holds most of its chords, then most of those on
the home note, then the nearest a preferred mode, then the darkest (`mixtureMode`): it holds at least as many chords
as any mode (`mixture_mode_most`), and a loop some mode holds whole is read in such a mode (`mixture_reads_pure`),
both for every loop. Every other chord is borrowed (MirrorModes.lean's `borrowing`) from the nearest mode that holds
it. The reading is the same on every home note, the notes moved with it (`mixture_shift`). On C: some of the guide's
loops (`mixture_examples`). The modes that hold any set of notes are a run of the order of brightness but for the
sets of the home note and its tritone alone, which only Lydian (as ♯4) and Locrian (as ♭5) hold (`fits_run`): the
order of brightness is a cut of the chain, where it closes up (Locrian a step darker is Lydian a half step lower).

What depends on the 12 notes: everything after the first section (the seven modes of Scale.lean, the triads'
notes), and the run of `fits_run`; what depends on seven notes: the modes. The ranking of `mixtureMode` is a rule of
this program, not a fact of the music. Compared with the Python by scripts/spec_test.py: `chain.tsv`, `modechain.tsv`,
`mixture.tsv`.
-/

namespace ModeChain

open Clock

/-! ## A window along a chain, on every clock -/

/-- The note `k` generators up the chain from the first note (0), on a clock of `n` notes. -/
def chainNote {n : Nat} [NeZero n] (g : Fin n) : Nat → Fin n
  | 0 => 0
  | k + 1 => chainNote g k + g

/-- `d` notes in a row along the chain, from the `s`-th. -/
def window {n : Nat} [NeZero n] (g : Fin n) (d s : Nat) : List (Fin n) := (List.range d).map fun j => chainNote g (s + j)

/-- `a` + `b` generators up is `a` up, then `b` up. -/
theorem chainNote_add {n : Nat} [NeZero n] (g : Fin n) (a b : Nat) : chainNote g (a + b) = chainNote g a + chainNote g b := by
  induction b with
  | zero => simp only [Nat.add_zero, chainNote]; grind
  | succ b ih => rw [← Nat.add_assoc, chainNote, chainNote, ih]; grind

/-- One step along the chain: the window's first note leaves, the note `d` generators above it comes at the end. -/
theorem window_succ {n : Nat} [NeZero n] (g : Fin n) (d s : Nat) :
    window g (d + 1) (s + 1) = (window g (d + 1) s).tail ++ [chainNote g s + chainNote g (d + 1)] := by
  unfold window
  conv => lhs; rw [List.range_succ, List.map_append]
  conv => rhs; rw [List.range_succ_eq_map, List.map_cons, List.tail_cons, List.map_map]
  simp only [List.map_cons, List.map_nil, ← chainNote_add]
  congr 1
  · apply List.map_congr_left; intro j _; simp only [Function.comp]; congr 1; omega
  · congr 2; omega

/-- `d` steps along the chain move every note of a window of `d` up by `d` generators. -/
theorem window_shift {n : Nat} [NeZero n] (g : Fin n) (d s : Nat) :
    window g d (s + d) = (window g d s).map (· + chainNote g d) := by
  unfold window
  rw [List.map_map]
  apply List.map_congr_left; intro j _
  simp only [Function.comp, ← chainNote_add]; congr 1; omega

/-- When none of 1 to `d` generators comes back to the same note, one step changes exactly one note: the one that
    leaves is not in the new window, the one that comes was not in the old. -/
theorem one_note_changes {n : Nat} [NeZero n] (g : Fin n) (d s : Nat) (hd : ∀ j, 0 < j → j ≤ d → chainNote g j ≠ 0) :
    chainNote g s ∉ window g d (s + 1) ∧ chainNote g (s + d) ∉ window g d s := by
  constructor
  · intro h
    simp only [window, List.mem_map, List.mem_range] at h
    obtain ⟨j, hj, he⟩ := h
    have e : s + 1 + j = s + (j + 1) := by omega
    rw [e, chainNote_add g s (j + 1)] at he
    exact hd (j + 1) (by omega) (by omega) (by grind)
  · intro h
    simp only [window, List.mem_map, List.mem_range] at h
    obtain ⟨j, hj, he⟩ := h
    have e : s + d = (s + j) + (d - j) := by omega
    rw [e, chainNote_add g (s + j) (d - j)] at he
    exact hd (d - j) (by omega) (by omega) (by grind)

/-! ## On 12 notes, with the fifth: the seven modes -/

/-- Mode `m`'s notes in fifths from its flat end (Scale.lean's `modeFifths`) are the window of 7 fifths from 6 + `m`. -/
theorem mode_is_window : ∀ m : Fin 7, modeFifths m.val = window (7 : PC) 7 (m.val + 6) := by decide

/-- Seven fifths are a half step. -/
theorem fifth_window_step : chainNote (7 : PC) 7 = 1 := by decide

/-- No fewer than 12 fifths come back to the same note. -/
theorem fifths_come_back : ∀ j : Fin 13, 0 < j.val → chainNote (7 : PC) j.val = 0 → j.val = 12 := by decide

/-- So a step brighter changes exactly one note of the mode, raised a half step. -/
theorem brighter_one_note (s : Nat) :
    chainNote (7 : PC) s ∉ window (7 : PC) 7 (s + 1) ∧ chainNote (7 : PC) (s + 7) ∉ window (7 : PC) 7 s ∧
      chainNote (7 : PC) (s + 7) = chainNote (7 : PC) s + 1 := by
  refine ⟨(one_note_changes 7 7 s ?_).1, (one_note_changes 7 7 s ?_).2, by rw [chainNote_add, fifth_window_step]⟩ <;>
  · intro j h0 h7 e
    have := fifths_come_back ⟨j, by omega⟩ h0 e
    simp only at this; omega

/-- On 19, 24 and 31 notes, with their fifths 11, 14 and 18, seven fifths are 1, 2 and 2 steps of the clock. -/
theorem other_clocks : chainNote (11 : Fin 19) 7 = 1 ∧ chainNote (14 : Fin 24) 7 = 2 ∧ chainNote (18 : Fin 31) 7 = 2 := by
  decide

/-! ## Modes apart -/

/-- The notes that differ between modes `m` and `m'` on one home note, scale step by scale step, as pairs (in `m`,
    in `m'`). -/
def changedSteps (m m' : Nat) : List (PC × PC) := ((modeSteps m).zip (modeSteps m')).filter fun p => p.1 != p.2

/-- Two modes differ in as many notes as they are steps apart in brightness. -/
theorem changed_count : ∀ m m' : Fin 7,
    (changedSteps m.val m'.val).length = (if m.val ≤ m'.val then m'.val - m.val else m.val - m'.val) := by decide

/-- Each by a half step, the brighter mode's note the higher. -/
theorem changed_half_step : ∀ m m' : Fin 7, m.val ≤ m'.val → (changedSteps m.val m'.val).all fun p => p.2 == p.1 + 1 := by
  decide

/-- As sets of notes, the same but for Locrian and Lydian: six steps apart, five notes, both holding the tritone above
    the home note (♭5 and ♯4, on different steps). -/
theorem changed_as_sets : ∀ m m' : Fin 7,
    ((modeSteps m.val).filter fun x => !(modeSteps m'.val).contains x).length
      = (if m.val ≤ m'.val then m'.val - m.val else m.val - m'.val) - (if m.val + m'.val = 6 && (m.val == 0 || m'.val == 0) then 1 else 0) := by
  decide

/-- The note a step brighter from mode `m` raises, as a distance above the home note (in the brighter mode). -/
def raisedNote (m : Nat) : Option PC := ((changedSteps m (m + 1)).head?).map (·.2)

/-- From Locrian to Lydian the steps raise 5, 2, 6, 3, 7 and ♯4 (G, D, A, E, B, F♯ on C): each a fifth above the one
    before. -/
theorem raised_by_fifths : (List.range 6).map raisedNote = [some 7, some 2, some 9, some 4, some 11, some 6] ∧
    ∀ m : Fin 5, raisedNote (m.val + 1) = (raisedNote m.val).map (· + 7) := by decide

/-! ## The characteristic note -/

/-- The nearer of minor (2) and major (5) in brightness. -/
def nearestReference (m : Nat) : Nat := if Int.natAbs ((m : Int) - 2) ≤ Int.natAbs ((m : Int) - 5) then 2 else 5

/-- The note a mode changes from its neighbour towards the nearer reference; none for major and minor. -/
def characteristic (m : Nat) : Option PC :=
  if m = 2 ∨ m = 5 then none
  else ((changedSteps m (if nearestReference m > m then m + 1 else m - 1)).head?).map (·.1)

/-- Locrian ♭5, Phrygian ♭2, Dorian 6, Mixolydian ♭7, Lydian ♯4. -/
theorem characteristic_table :
    (List.range 7).map characteristic = [some 6, some 1, none, some 9, some 10, none, some 6] := by decide

/-- The nearer reference lacks it. -/
theorem characteristic_not_in_reference : ∀ m : Fin 7, ∀ x : PC,
    characteristic m.val = some x → (modeSteps (nearestReference m.val)).contains x = false := by decide

/-- The mode's chords that hold its characteristic note, the diminished one left out. -/
def characteristicChords (home : PC) (m : Nat) : List Chord :=
  match characteristic m with
  | none => []
  | some x => (chordsOn home m).filter fun c => c.2 != .dim && (chordNotes c).contains (home + x)

/-- One major and one minor chord, in every mode but major and minor, on every home note. -/
theorem characteristic_chords_two : ∀ home : PC, ∀ m : Fin 7, m.val ≠ 2 → m.val ≠ 5 →
    (characteristicChords home m.val).map (·.2) = [.maj, .min] ∨ (characteristicChords home m.val).map (·.2) = [.min, .maj] := by
  decide +kernel

/-- On C: Locrian E♭m and G♭, Phrygian D♭ and B♭m, Dorian Dm and F, Mixolydian Gm and B♭, Lydian D and Bm. -/
theorem characteristic_chords_C : (List.range 7).map (characteristicChords 0) =
    [[(3, .min), (6, .maj)], [(1, .maj), (10, .min)], [], [(2, .min), (5, .maj)], [(7, .min), (10, .maj)], [],
     [(2, .maj), (11, .min)]] := by decide

/-! ## Relative modes -/

/-- The mode's notes read from each of them, in the order of its scale: the note and the mode it makes there. -/
def relatives (home : PC) (m : Nat) : List (PC × Option Nat) :=
  (modeSteps m).map fun d => (home + d, MirrorModes.modeFrom home m (home + d))

/-- The seven modes once each. -/
theorem relatives_once : ∀ home : PC, ∀ m : Fin 7,
    ((relatives home m.val).map (·.2)).isPerm ((List.range 7).map some) = true := by decide +kernel

/-! ## A loop read as a mode or a mixture -/

/-- Mode `m` on `home` holds every note of `heard`. -/
def holds (heard : List PC) (home : PC) (m : Nat) : Bool := heard.all fun x => (modeSteps m).contains (x - home)

theorem mem_fits (heard : List PC) (home : PC) (m : Nat) : m ∈ fitsModes heard home ↔ m < 7 ∧ holds heard home m = true := by
  simp [fitsModes, holds]

/-- A mode holds a loop's notes exactly when it holds each chord's: for every loop. -/
theorem pure_iff_each (loop : List (List PC)) (home : PC) (m : Nat) :
    m ∈ fitsModes loop.flatten home ↔ m < 7 ∧ ∀ c ∈ loop, m ∈ fitsModes c home := by
  simp only [mem_fits, holds, List.all_eq_true, List.mem_flatten]
  constructor
  · intro ⟨h7, h⟩; exact ⟨h7, fun c hc => ⟨h7, fun x hx => h x ⟨c, hc, hx⟩⟩⟩
  · intro ⟨h7, h⟩; exact ⟨h7, fun x ⟨c, hc, hx⟩ => (h c hc).2 x hx⟩

/-- How many chords of the loop mode `m` holds. -/
def heldCount (loop : List (List PC)) (home : PC) (m : Nat) : Nat := (loop.filter fun c => holds c home m).length

/-- How many chords rooted on the home note mode `m` holds. -/
def homeCount (loop : List (List PC)) (home : PC) (m : Nat) : Nat :=
  (loop.filter fun c => c.head? == some home && holds c home m).length

/-- How far mode `m` is from mode `p` in brightness. -/
def apart (m p : Nat) : Nat := if m ≤ p then p - m else m - p

/-- Mode `m` is a better reading than `b`: more chords, then more on the home note, then nearer `prefer`. -/
def better (loop : List (List PC)) (home : PC) (prefer m b : Nat) : Bool :=
  heldCount loop home m > heldCount loop home b ||
    (heldCount loop home m == heldCount loop home b &&
      (homeCount loop home m > homeCount loop home b ||
        (homeCount loop home m == homeCount loop home b && apart m prefer < apart b prefer)))

/-- The mode the loop is read in: the best of the seven, the darker on a tie. -/
def mixtureMode (loop : List (List PC)) (home : PC) (prefer : Nat) : Nat :=
  (List.range 7).foldl (fun b m => if better loop home prefer m b then m else b) 0

/-- A loop read on a home note. -/
structure Mixture where
  /-- for each chord, the modes that hold it, darkest first -/
  held : List (List Nat)
  /-- for each mode, how many chords it holds -/
  counts : List Nat
  /-- the modes that hold every chord -/
  pure : List Nat
  /-- the mode it is read in -/
  mode : Nat
  /-- for each chord, the steps it is borrowed from: 0 its own, darker negative; none when no mode holds it -/
  borrowed : List (Option Int)
  /-- for each chord, the nearest mode that holds it -/
  source : List (Option Nat)
  deriving DecidableEq, Repr

def mixture (loop : List (List PC)) (home : PC) (prefer : Nat) : Mixture :=
  let m := mixtureMode loop home prefer
  let b := loop.map fun c => MirrorModes.borrowing c home m
  { held := loop.map fun c => fitsModes c home
    counts := (List.range 7).map (heldCount loop home)
    pure := fitsModes loop.flatten home
    mode := m
    borrowed := b
    source := b.map fun x => x.map fun k => ((m : Int) + k).toNat }

/-- The fold keeps a mode at least as good, by chords held, as the one it started from and as every one it met, and
    below 7 when they all are. -/
theorem fold_best (loop : List (List PC)) (home : PC) (prefer : Nat) (l : List Nat) (b : Nat) :
    heldCount loop home b ≤ heldCount loop home (l.foldl (fun b m => if better loop home prefer m b then m else b) b) ∧
      (∀ m ∈ l, heldCount loop home m ≤ heldCount loop home (l.foldl (fun b m => if better loop home prefer m b then m else b) b)) ∧
      (b < 7 → (∀ m ∈ l, m < 7) → l.foldl (fun b m => if better loop home prefer m b then m else b) b < 7) := by
  induction l generalizing b with
  | nil => simp
  | cons x xs ih =>
    simp only [List.foldl_cons, List.mem_cons, forall_eq_or_imp]
    have step : heldCount loop home b ≤ heldCount loop home (if better loop home prefer x b then x else b) ∧
        heldCount loop home x ≤ heldCount loop home (if better loop home prefer x b then x else b) := by
      unfold better
      split <;> rename_i h <;> simp_all [Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq] <;> omega
    obtain ⟨h1, h2, h3⟩ := ih (if better loop home prefer x b then x else b)
    refine ⟨Nat.le_trans step.1 h1, ⟨Nat.le_trans step.2 h1, h2⟩, fun hb hl => h3 ?_ hl.2⟩
    split
    · exact hl.1
    · exact hb

/-- The mode read holds at least as many of the loop's chords as any mode: for every loop. -/
theorem mixture_mode_most (loop : List (List PC)) (home : PC) (prefer m : Nat) (hm : m < 7) :
    heldCount loop home m ≤ heldCount loop home (mixtureMode loop home prefer) :=
  (fold_best loop home prefer (List.range 7) 0).2.1 m (List.mem_range.mpr hm)

theorem mixture_mode_lt (loop : List (List PC)) (home : PC) (prefer : Nat) : mixtureMode loop home prefer < 7 :=
  (fold_best loop home prefer (List.range 7) 0).2.2 (by decide) (fun _ h => List.mem_range.mp h)

theorem heldCount_le (loop : List (List PC)) (home : PC) (m : Nat) : heldCount loop home m ≤ loop.length :=
  List.length_filter_le _ _

theorem heldCount_full (loop : List (List PC)) (home : PC) (m : Nat) :
    heldCount loop home m = loop.length ↔ ∀ c ∈ loop, holds c home m = true := by
  unfold heldCount
  rw [List.length_filter_eq_length_iff]

/-- A loop that some mode holds whole is read in a mode that holds it whole: for every loop. -/
theorem mixture_reads_pure (loop : List (List PC)) (home : PC) (prefer m : Nat) (hm : m ∈ fitsModes loop.flatten home) :
    mixtureMode loop home prefer ∈ fitsModes loop.flatten home := by
  rw [pure_iff_each] at hm ⊢
  have full : heldCount loop home m = loop.length :=
    (heldCount_full loop home m).mpr fun c hc => ((mem_fits c home m).mp (hm.2 c hc)).2
  have best := mixture_mode_most loop home prefer m hm.1
  have le := heldCount_le loop home (mixtureMode loop home prefer)
  have all := (heldCount_full loop home (mixtureMode loop home prefer)).mp (by omega)
  exact ⟨mixture_mode_lt loop home prefer, fun c hc => (mem_fits c home _).mpr ⟨mixture_mode_lt loop home prefer, all c hc⟩⟩

/-! ## The same on every home note -/

theorem holds_shift (l : List PC) (home n : PC) (m : Nat) : holds (l.map (· + n)) (home + n) m = holds l home m := by
  simp only [holds, List.all_map, Function.comp_def, sub_raise]

theorem heldCount_shift (loop : List (List PC)) (home n : PC) (m : Nat) :
    heldCount (loop.map (·.map (· + n))) (home + n) m = heldCount loop home m := by
  simp only [heldCount, List.filter_map, List.length_map, Function.comp_def, holds_shift]

theorem head_shift (c : List PC) (home n : PC) : ((c.map (· + n)).head? == some (home + n)) = (c.head? == some home) := by
  cases c with
  | nil => rfl
  | cons x xs =>
    simp only [List.map_cons, List.head?_cons]
    apply Bool.eq_iff_iff.mpr
    simp only [beq_iff_eq, Option.some.injEq]
    exact add_left_inj n x home

theorem homeCount_shift (loop : List (List PC)) (home n : PC) (m : Nat) :
    homeCount (loop.map (·.map (· + n))) (home + n) m = homeCount loop home m := by
  simp only [homeCount, List.filter_map, List.length_map, Function.comp_def, holds_shift, head_shift]

theorem better_shift (loop : List (List PC)) (home n : PC) (prefer m b : Nat) :
    better (loop.map (·.map (· + n))) (home + n) prefer m b = better loop home prefer m b := by
  simp only [better, heldCount_shift, homeCount_shift]

theorem mixtureMode_shift (loop : List (List PC)) (home n : PC) (prefer : Nat) :
    mixtureMode (loop.map (·.map (· + n))) (home + n) prefer = mixtureMode loop home prefer := by
  simp only [mixtureMode, better_shift]

/-- Moved to another home note with its notes, a loop reads the same: every field of the reading. -/
theorem mixture_shift (loop : List (List PC)) (home n : PC) (prefer : Nat) :
    mixture (loop.map (·.map (· + n))) (home + n) prefer = mixture loop home prefer := by
  have hc : heldCount (loop.map (·.map (· + n))) (home + n) = heldCount loop home := funext (heldCount_shift loop home n)
  simp only [mixture, mixtureMode_shift, hc, List.map_map, Function.comp_def, MirrorModes.fits_shift,
    MirrorModes.borrowing_shift]
  have hf : (loop.map fun c => c.map (· + n)).flatten = loop.flatten.map (· + n) := by
    simp [List.map_flatten]
  rw [hf, MirrorModes.fits_shift]

/-! ## The guide's loops, on C -/

/-- I ♭VII IV pure Mixolydian; i ♭VI ♭III ♭VII pure minor; I iv in major, iv 3 darker; i IV pure Dorian; ii7 V7 Imaj7
    pure major; I ♭VI ♭VII in Mixolydian, ♭VI 2 darker; I v ii iv in Mixolydian, iv 2 darker; I II IV in major, II
    1 brighter; i ♭II pure Phrygian; I III vi IV in major, III in no mode. Preferring major. -/
theorem mixture_examples :
    ((mixture [[0, 4, 7], [10, 2, 5], [5, 9, 0]] 0 5).pure, (mixture [[0, 4, 7], [10, 2, 5], [5, 9, 0]] 0 5).mode) = ([4], 4) ∧
    ((mixture [[0, 3, 7], [8, 0, 3], [3, 7, 10], [10, 2, 5]] 0 5).pure, (mixture [[0, 3, 7], [8, 0, 3], [3, 7, 10], [10, 2, 5]] 0 5).mode) = ([2], 2) ∧
    (mixture [[0, 4, 7], [5, 8, 0]] 0 5).borrowed = [some 0, some (-3)] ∧ (mixture [[0, 4, 7], [5, 8, 0]] 0 5).mode = 5 ∧
    (mixture [[0, 3, 7], [5, 9, 0]] 0 5).pure = [3] ∧
    (mixture [[2, 5, 9, 0], [7, 11, 2, 5], [0, 4, 7, 11]] 0 5).pure = [5] ∧
    (mixture [[0, 4, 7], [8, 0, 3], [10, 2, 5]] 0 5).borrowed = [some 0, some (-2), some 0] ∧
      (mixture [[0, 4, 7], [8, 0, 3], [10, 2, 5]] 0 5).mode = 4 ∧
    (mixture [[0, 4, 7], [7, 10, 2], [2, 5, 9], [5, 8, 0]] 0 5).borrowed = [some 0, some 0, some 0, some (-2)] ∧
      (mixture [[0, 4, 7], [7, 10, 2], [2, 5, 9], [5, 8, 0]] 0 5).mode = 4 ∧
    (mixture [[0, 4, 7], [2, 6, 9], [5, 9, 0]] 0 5).borrowed = [some 0, some 1, some 0] ∧
    (mixture [[0, 3, 7], [1, 5, 8]] 0 5).pure = [1] ∧
    (mixture [[0, 4, 7], [4, 8, 11], [9, 0, 4], [5, 9, 0]] 0 5).borrowed = [some 0, none, some 0, some 0] := by
  decide

/-- The guide's loops (the Python's `modes.MIXTURE_LOOPS`): their numerals and chords, each a distance above the
    home note and a shape (Shapes.lean). -/
def mixtureLoops : List (String × List (PC × String)) :=
  [("I IV V", [(0, ""), (5, ""), (7, "")]), ("I V vi IV", [(0, ""), (7, ""), (9, "m"), (5, "")]),
   ("I ♭VII IV", [(0, ""), (10, ""), (5, "")]), ("I V IV ♭VII", [(0, ""), (7, ""), (5, ""), (10, "")]),
   ("I iv", [(0, ""), (5, "m")]), ("I ♭VI ♭VII", [(0, ""), (8, ""), (10, "")]),
   ("I v ii iv", [(0, ""), (7, "m"), (2, "m"), (5, "m")]), ("I II IV", [(0, ""), (2, ""), (5, "")]),
   ("i ♭VI ♭III ♭VII", [(0, "m"), (8, ""), (3, ""), (10, "")]), ("i IV", [(0, "m"), (5, "")]),
   ("i ♭II", [(0, "m"), (1, "")]), ("I ♭III IV", [(0, ""), (3, ""), (5, "")]),
   ("I ♭III IV V ♭VII", [(0, ""), (3, ""), (5, ""), (7, ""), (10, "")]),
   ("I II III V VI", [(0, ""), (2, ""), (4, ""), (7, ""), (9, "")]),
   ("I II IV V ♭VII", [(0, ""), (2, ""), (5, ""), (7, ""), (10, "")]),
   ("I ♭III IV ♭VI ♭VII", [(0, ""), (3, ""), (5, ""), (8, ""), (10, "")]),
   ("I II IV V VI", [(0, ""), (2, ""), (5, ""), (7, ""), (9, "")])]

/-- A loop of the guide on a home note, as the notes of its chords. -/
def loopOn (home : PC) (l : List (PC × String)) : List (List PC) := l.map fun c => Shapes.notesOf (home + c.1, c.2)

/-! ## The modes that hold a set of notes -/

/-- The notes picked by the bits of `s` (bit `k` for the note `k` half steps above C). -/
def pickedNotes (s : Nat) : List PC := allPCs.filter fun x => s.testBit x.val

/-- A list of modes is a run of the order of brightness: consecutive numbers. -/
def isRun (l : List Nat) : Bool := l == List.range' (l.headD 0) l.length

/-- On a home note, the modes that hold a set of notes are a run of the order of brightness, but for the home note
    and its tritone alone, or the tritone alone: Locrian (♭5) and Lydian (♯4). For all 4,096 sets (64 × `a` + `b`), on C (every home
    note by `fits_shift`). -/
theorem fits_run : ∀ a b : Fin 64, isRun (fitsModes (pickedNotes (64 * a.val + b.val)) 0) = true ∨
    (fitsModes (pickedNotes (64 * a.val + b.val)) 0 = [0, 6] ∧
      (pickedNotes (64 * a.val + b.val) = [6] ∨ pickedNotes (64 * a.val + b.val) = [0, 6])) := by
  decide +kernel

end ModeChain
