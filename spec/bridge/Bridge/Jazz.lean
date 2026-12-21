import MusicSpec
import MusicConjectures.Harmony.JazzClock
import MusicConjectures.Harmony.GollinClock
import Bridge.Waiting

/-!
# Jazz: Hearsight's guide tones, Coltrane cycle, upper structures and Gollin's flip, read on music-conjectures' chain

The Jazz tab's facts (`MusicSpec/Shapes.lean`) are stated on 12 notes and proved by `decide`. music-conjectures states
them as places on the chain of a generator, on every note clock (`Harmony/JazzClock.lean`, `Harmony/GollinClock.lean`,
namespace `ProgressionClock`). Here, with C at place 0 and the fifth 7 half steps:

* **Guide tones** (`guideTones_places`, `guide_two_five_one_of_clock`): Hearsight's guide tones of Dm7, G7 and Cmaj7
  are the places of `ProgressionClock.guideTones`, so its ii–V–I (`Shapes.guide_two_five_one`: one tone held at each
  move, the other falling a half step) follows from the general theorem, which holds on every clock.
* **Coltrane's cycle** (`coltrane_back_of_three`, `coltrane_returns_places`, `coltrane_open_clocks`): Hearsight's step
  of a major third down is 4 places down the chain; three of them come back (`Shapes.coltrane_homes`) because the
  order of the fifth divides 12 (`ProgressionClock.coltrane_three`); on any clock, `k` of them come back exactly when
  that order divides `4k` (`coltrane_returns`), read with Hearsight's `sameNote`; not on 19 or 31 notes
  (`coltrane_clocks`), which is why `Waiting.coltrane_waits` leaves A♭maj7 waiting there.
* **Upper structures** (`upperStructures_eq`): Hearsight's nine (`Shapes.upperStructures`) are music-conjectures'
  triads of the three scales holding an altered tension, on 12 notes; on 19 and 31 notes only II is left
  (`upperStructures_clocks`).
* **Gollin's three-note flip** (`gollin_chords`, `three_common_of_clock`, `threeNeighbours_eq`): Hearsight's C7 and
  Eø7 are `GollinClock`'s chords; the three notes they share are those of `ProgressionClock.threeCommon`, proved on
  every clock, and Eø7 is C7's only three-note neighbour (`Shapes.one_three_note_flip`, `threeNeighbours_clocks`).

Sources (those of the two files): M. Levine, *The Jazz Theory Book*, Sher Music 1995, ch. 10; M. Levine, *The Jazz
Piano Book*, Sher Music 1989, ch. 14, pp. 109–124; D. Tymoczko, *A Geometry of Music*, Oxford UP 2011, p. 353; E.
Gollin, "Some aspects of three-dimensional *Tonnetze*", *J. Music Theory* 42(2) (1998) 195–205.
-/

namespace Bridge

open ProgressionClock (iv iv_zero)

/-! ## Guide tones -/

/-- Hearsight's guide tones (third, then seventh) of Dm7, G7 and Cmaj7 as places of the chain read on 12 notes,
    written as `ProgressionClock.guideTones` writes them for the roots 2 (D) and 1 (G). -/
theorem guideTones_places :
    Shapes.guideTones (2, "m7") = [iv (7 : ZMod 12) (2 + -3), iv (7 : ZMod 12) (2 - 2)] ∧
    Shapes.guideTones (7, "7") = [iv (7 : ZMod 12) ((2 - 1) + 4), iv (7 : ZMod 12) ((2 - 1) - 2)] ∧
    Shapes.guideTones (0, "maj7") = [iv (7 : ZMod 12) ((1 - 1) + 4), iv (7 : ZMod 12) ((1 - 1) + 5)] := by
  refine ⟨?_, ?_, ?_⟩ <;> rfl

/-- **ii⁷ V⁷ Imaj⁷ in C, from the general theorem**: the third of Dm7 is the seventh of G7, the third of G7 the seventh
    of Cmaj7, and the seventh of Dm7 falls to the third of G7 by `iv 7 5`, a diatonic half step down: the guide tones
    of `Shapes.guide_two_five_one`, from `ProgressionClock.guideTones`, which holds on every clock. -/
theorem guide_two_five_one_of_clock :
    ∃ a b c d e f : ZMod 12, Shapes.guideTones (2, "m7") = [a, b] ∧ Shapes.guideTones (7, "7") = [c, d] ∧
      Shapes.guideTones (0, "maj7") = [e, f] ∧ a = d ∧ c = f ∧ c - b = iv (7 : ZMod 12) 5 := by
  obtain ⟨h1, h2, h3⟩ := guideTones_places
  have g2 := ProgressionClock.guideTones (7 : ZMod 12) 2
  have g1 := ProgressionClock.guideTones (7 : ZMod 12) 1
  refine ⟨_, _, _, _, _, _, h1, h2, h3, g2.2.1, ?_, g2.1⟩
  rw [show (2 : ℤ) - 1 = 1 from rfl]
  exact g1.2.2

/-! ## Coltrane's cycle -/

/-- **The cycle comes back after three steps, from the general theorem**: a major third down, 8 half steps, is 4
    places down the chain, and three of them make the octave because the order of the fifth, 12, divides 12
    (`ProgressionClock.coltrane_three`): Hearsight's `coltrane_homes` on every home note. -/
theorem coltrane_back_of_three (r : PC) : r + 8 + 8 + 8 = r := by
  have h : iv (7 : ZMod 12) (-12) = 0 := (ProgressionClock.coltrane_three (7 : ZMod 12)).2 (by
    rw [show (7 : ZMod 12) = ((7 : ℕ) : ZMod 12) from rfl, ZMod.addOrderOf_coe _ (by norm_num)]; norm_num)
  have e : (8 : PC) + 8 + 8 = show PC from iv (7 : ZMod 12) (-12) := by decide
  rw [add_assoc, add_assoc, ← add_assoc 8, e, h]
  exact add_zero r

/-- **`k` major thirds down come back exactly when the order of the fifth divides `4k`**, on every clock, read with
    Hearsight's `sameNote` (`ProgressionClock.coltrane_returns`). -/
theorem coltrane_returns_places (cl : Waiting.Clock) (k : ℕ) :
    Waiting.sameNote cl (-4 * k) 0 = true ↔ (addOrderOf (cl.g : ZMod cl.n) : ℤ) ∣ 4 * k := by
  rw [sameNote_eq, iv_zero, decide_eq_true_iff]
  exact ProgressionClock.coltrane_returns _ k

/-- **Three major thirds down are the octave on 12 notes and not on 19 or 31** (`ProgressionClock.coltrane_clocks`),
    read with Hearsight's `sameNote`: so `Waiting.coltrane_waits` closes the cycle on 12 notes only. -/
theorem coltrane_open_clocks :
    Waiting.sameNote ⟨12, 7⟩ (-12) 0 = true ∧ Waiting.sameNote ⟨19, 11⟩ (-12) 0 = false ∧
      Waiting.sameNote ⟨31, 18⟩ (-12) 0 = false := by
  obtain ⟨h12, h19, h31⟩ := ProgressionClock.coltrane_clocks
  simp only [sameNote_eq, iv_zero, Nat.cast_ofNat, decide_eq_true_eq, decide_eq_false_iff_not]
  exact ⟨h12, h19, h31⟩

/-! ## Upper structures -/

/-- **Levine's nine upper structures are music-conjectures'**: Hearsight's list (a distance above the dominant's root,
    the shape "" major or "m" minor), read as roots and major or not, is a reordering of
    `ProgressionClock.upperStructures` on 12 notes, which finds them as the triads of the three scales holding an
    altered tension; on 19 and 31 notes only II, a whole step (2 places) up, is left. -/
theorem upperStructures_eq :
    (Shapes.upperStructures.map fun u => (u.2.1.val, u.2.2 == "")).Perm
        (ProgressionClock.upperStructures (7 : ZMod 12)) ∧
      ProgressionClock.upperStructures (11 : ZMod 19) = [((iv (11 : ZMod 19) 2).val, true)] ∧
      ProgressionClock.upperStructures (18 : ZMod 31) = [((iv (18 : ZMod 31) 2).val, true)] := by
  obtain ⟨h12, h19, h31⟩ := ProgressionClock.upperStructures_clocks
  exact ⟨by rw [h12]; decide, h19, h31⟩

/-! ## Gollin's three-note flip -/

/-- Hearsight's C7 and Eø7 are `GollinClock`'s chords on 12 notes: the dominant seventh on 0 and the half-diminished
    seventh on the major third, 4 places up, their notes in the same order. -/
theorem gollin_chords :
    Shapes.notesOf (0, "7") = ProgressionClock.chordOn (7 : ZMod 12) 0 ProgressionClock.dom7Places ∧
      Shapes.notesOf (4, "m7♭5") =
        ProgressionClock.chordOn (7 : ZMod 12) (iv (7 : ZMod 12) 4) ProgressionClock.hdimPlaces := by
  refine ⟨?_, ?_⟩ <;> rfl

/-- **The notes of Eø7, from the general theorem**: E, G, B♭, the third, fifth and seventh of C7, and D, two places up
    (`ProgressionClock.threeCommon`, on every clock). -/
theorem three_common_of_clock :
    Shapes.notesOf (4, "m7♭5") = [iv (7 : ZMod 12) 4, iv (7 : ZMod 12) 1, iv (7 : ZMod 12) (-2), iv (7 : ZMod 12) 2] :=
  gollin_chords.2.trans (ProgressionClock.threeCommon _)

/-- **C7's only three-note neighbour**, Hearsight's (`Shapes.flipsSharing`, `one_three_note_flip`) and
    music-conjectures' (`ProgressionClock.threeNeighbours`, unique on 12, 19, 24, 31 and 53 notes): Eø7. -/
theorem threeNeighbours_eq :
    (Shapes.flipsSharing 3 (0, "7")).map (fun e => (e.1.val, e.2 == "7")) =
      ProgressionClock.threeNeighbours (7 : ZMod 12) := by
  rw [ProgressionClock.threeNeighbours_clocks.1]
  decide

end Bridge
