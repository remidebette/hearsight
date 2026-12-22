import MusicSpec.LineOfFifths

/-!
# How near is another key: three measures side by side

The copy of `hearsight/modes.py` (`key_scale`, `key_parent`, `key_move`, `shared_notes`, `LERDAHL_REGIONS`,
`lerdahl_distance`, `KK_QUOTED`, `COHN_LERDAHL`, `kk_correlation`, `shared_chords`) shown by `docs/keys.html`, "How near is another
key?". Three measures, never merged into one:

* the line of fifths (ours): how many places a key's window of seven notes moves on the line from the home key's
  (`keyMove`), and how many notes the two scales share (`sharedNotes`); a minor key has the notes of the major key a
  minor third up (`keyParent_same_notes`), so the relative keys do not move;
* F. Lerdahl's regional distances as printed (Tonal Pitch Space, Oxford University Press 2001, Fig. 2.27a, p. 69;
  read), from a major key only, since he prints no such table from a minor one (`lerdahlRegions`): nothing here
  computes his δ, the table is the printed numbers;
* C. Krumhansl and E. Kessler's correlations between key profiles (1982) as R. Cohn quotes them in his review of
  Lerdahl (Music Theory Spectrum 29(1) 2007, Example 2, p. 111, after Krumhansl 1990, p. 38): second hand, five
  numbers from C major (`kkQuoted`). From a minor key the same three pairs are read the other way
  (`kkCorrelation`), as a correlation is the same both ways.

Proved: a minor key and its relative major have the same notes; the notes shared are 7 less the places the window
moves, but never fewer than 2 (`shared_by_move`); they share 7, 4, 2, then no triads (`pivots_by_move`); Lerdahl's table names each of the 24 keys once
(`lerdahl_every_key`), its nearest keys are the parallel minor, IV, V and vi at 7 (`lerdahl_nearest`; his p. 64
names the same), and Cohn's Lerdahl column is the same as p. 69 (`cohn_agrees_lerdahl`). What depends on the 12
notes: everything here (the modes, the window of 12 on the line, Lerdahl's and Cohn's tables).
-/

namespace KeyNear

open Clock LineOfFifths

/-- The seven notes of the key on `t`: the major scale, or natural minor (the Aeolian mode). -/
def keyScale (t : PC) (minor : Bool) : List PC := (modeSteps (if minor then 2 else 5)).map (t + ·)

/-- The tonic of the major key with the same notes: itself, or a minor key's third. -/
def keyParent (t : PC) (minor : Bool) : PC := if minor then t + 3 else t

/-- A minor key has the notes of its relative major (A minor and C major). -/
theorem keyParent_same_notes : ∀ t : PC, ∀ minor : Bool, ∀ x : PC,
    (keyScale t minor).contains x = (keyScale (keyParent t minor) false).contains x := by decide

/-- How many places the key's window of seven moves on the line of fifths from the home key's: the fifths between
    their major keys, -5 (flat side) to +6 (a tritone apart is +6). -/
def keyMove (h : PC) (hm : Bool) (t : PC) (m : Bool) : Int :=
  (linePos (7 : PC) (-5) (keyParent t m - keyParent h hm)).getD 0

/-- How many notes the two keys' scales share. -/
def sharedNotes (h : PC) (hm : Bool) (t : PC) (m : Bool) : Nat :=
  ((keyScale h hm).filter fun x => (keyScale t m).contains x).length

/-- Two keys share 7 notes less the places the window moves, but at least 2: at five and six places apart the
    windows of seven meet again round the other side of the clock of 12 (C major and F♯ major share B and F). -/
theorem shared_by_move : ∀ h : PC, ∀ hm : Bool, ∀ t : PC, ∀ m : Bool,
    (sharedNotes h hm t m : Int) = max (7 - (keyMove h hm t m).natAbs) 2 := by decide +kernel

/-- The pivot chords: the triads of the home key that are also triads of the other key, in the home key's order. -/
def sharedChords (h : PC) (hm : Bool) (t : PC) (m : Bool) : List Chord :=
  (chordsOn h (if hm then 2 else 5)).filter fun c => (chordsOn t (if m then 2 else 5)).contains c

/-- **Pivot chords.** Two keys share 7 triads when the window does not move (the relative key), 4 when it moves one
    place, 2 at two places, none further: `2 (3 - k) + (1 - k)` at `k` places (subtraction stopping at 0), two
    placements of the major and of the minor triad, one of the diminished, fewer by one each place
    (music-conjectures' `Pivots.card_shared`, on the chain without end; here on the clock of 12, where the windows
    meeting again round the other side, at five and six places, share notes but no triad). -/
theorem pivots_by_move : ∀ h : PC, ∀ hm : Bool, ∀ t : PC, ∀ m : Bool,
    (sharedChords h hm t m).length = 2 * (3 - (keyMove h hm t m).natAbs) + (1 - (keyMove h hm t m).natAbs) := by
  decide +kernel

/-- Lerdahl's Δ from I to each of the 24 regions, as Fig. 2.27a (p. 69) prints them, in its order: his numeral, the
    tonic's distance above I, minor, Δ. -/
def lerdahlRegions : List (String × PC × Bool × Nat) :=
  [("I", 0, false, 0), ("i", 0, true, 7), ("♭II", 1, false, 23), ("♯i", 1, true, 23), ("II", 2, false, 14),
   ("ii", 2, true, 10), ("♭III", 3, false, 14), ("♭iii", 3, true, 21), ("III", 4, false, 16), ("iii", 4, true, 9),
   ("IV", 5, false, 7), ("iv", 5, true, 14), ("♯IV", 6, false, 30), ("♯iv", 6, true, 21), ("V", 7, false, 7),
   ("v", 7, true, 14), ("♭VI", 8, false, 16), ("♭vi", 8, true, 23), ("VI", 9, false, 14), ("vi", 9, true, 7),
   ("♭VII", 10, false, 14), ("♭vii", 10, true, 21), ("VII", 11, false, 23), ("vii", 11, true, 16)]

/-- The table names each of the 24 keys once. -/
theorem lerdahl_every_key : ∀ d : PC, ∀ m : Bool,
    (lerdahlRegions.filter fun r => r.2.1 == d && r.2.2.1 == m).length = 1 := by decide

/-- Its nearest keys, after I itself, are i, IV, V and vi, all at 7 (the regions his p. 64 names as nearest). -/
theorem lerdahl_nearest :
    (lerdahlRegions.filter fun r => r.2.2.2 != 0).foldl (fun a r => min a r.2.2.2) 100 = 7 ∧
    (lerdahlRegions.filter fun r => r.2.2.2 == 7).map (·.1) = ["i", "IV", "V", "vi"] := by decide

/-- Lerdahl's Δ from a major home key, as printed; none from a minor home key (he prints no such table). -/
def lerdahlDistance (h : PC) (hm : Bool) (t : PC) (m : Bool) : Option Nat :=
  if hm then none else (lerdahlRegions.find? fun r => r.2.1 == t - h && r.2.2.1 == m).map (·.2.2.2)

/-- The correlations Cohn quotes from C major (p. 111), in thousandths: the tonic's distance above the major home,
    minor, r × 1000. Second hand. -/
def kkQuoted : List (PC × Bool × Nat) := [(7, false, 591), (5, false, 591), (9, true, 651), (0, true, 511), (4, true, 536)]

/-- Lerdahl's column of Cohn's Example 2 (p. 111), for the same keys. -/
def cohnLerdahl : List (PC × Bool × Nat) := [(7, false, 7), (5, false, 7), (9, true, 7), (0, true, 7), (4, true, 9)]

/-- Cohn's two columns are about the same five keys. -/
theorem cohn_same_keys : kkQuoted.map (fun q => (q.1, q.2.1)) = cohnLerdahl.map (fun q => (q.1, q.2.1)) := by decide

/-- Cohn's Lerdahl column (p. 111) is the one Lerdahl prints on p. 69. -/
theorem cohn_agrees_lerdahl : cohnLerdahl.all (fun q => lerdahlDistance 0 false q.1 q.2.1 == some q.2.2) = true := by
  decide

/-- Krumhansl and Kessler's correlation where Cohn quotes it: from a major home, by the key's place above it; from a
    minor home, a major key read the other way (the minor home's place above it); none elsewhere. -/
def kkCorrelation (h : PC) (hm : Bool) (t : PC) (m : Bool) : Option Nat :=
  if !hm then (kkQuoted.find? fun q => q.1 == t - h && q.2.1 == m).map (·.2.2)
  else if m then none
  else (kkQuoted.find? fun q => q.1 == h - t && q.2.1).map (·.2.2)

/-- Read either way, a quoted correlation is the same: from C major to A minor and from A minor to C major. -/
theorem kk_both_ways : ∀ h t : PC, kkCorrelation h false t true = kkCorrelation t true h false := by decide

end KeyNear
