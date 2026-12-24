import MusicSpec.Shapes
import MusicSpec.Keys

/-!
# The blues: twelve-bar forms and the blues scale over the changes

The spec of the blues part of `hearsight/shapes.py` (`BLUES_FORMS`, `blues_scale`, `blue_notes`), which the guide's
Blues tab (docs/blues.html) draws. On 12 notes (namespace `Blues`, by `decide`):

- the forms (`bluesForms`): twelve bars each, one or two chords a bar (`forms_twelve_bars`); in the basic blues and the
  quick change every chord is a dominant seventh (`plain_blues_dominant`), and in the minor blues every chord is a
  minor or a dominant seventh, V a dominant (`minor_blues_shapes`);
- each note of a blues scale over a chord (`blueNotes`): a note of the chord, a note a half step from one of its notes
  either way (it rubs), or a tension; over C7, F7 and G7 in C (`blue_notes_from_C`), and on every home note the same
  moved up (`blue_notes_shift`); the blues scale's ♭3 rubs against I7's major third, on every home note
  (`blue_third_rubs`).

Sources: M. Levine, *The Jazz Theory Book*, Sher Music, 1995, ch. 10: the basic blues Fig. 10-2, p. 221, the quick
change Fig. 10-3, p. 221, the bebop blues Fig. 10-4, p. 222, the minor blues Fig. 10-5, p. 224, the descending blues
Fig. 10-9, p. 228, the blues scale Fig. 10-1, p. 219; the jazz blues after M. J. Steedman, "A Generative Grammar for
Jazz Chord Sequences", *Music Perception* 2(1), 1984, rules 0-3 and 6, pp. 61-68. Which notes rub is our rule.
-/

namespace Blues

open Shapes

/-- The twelve-bar forms (the Python's `shapes.BLUES_FORMS`, in its order): a name and twelve bars, each its chords as
    a distance above the home note and a shape. On 12 notes. -/
def bluesForms : List (String × List (List Shaped)) :=
  [("Basic blues", [[(0, "7")], [(0, "7")], [(0, "7")], [(0, "7")], [(5, "7")], [(5, "7")], [(0, "7")], [(0, "7")],
     [(7, "7")], [(5, "7")], [(0, "7")], [(0, "7")]]),
   ("Quick change", [[(0, "7")], [(5, "7")], [(0, "7")], [(0, "7")], [(5, "7")], [(5, "7")], [(0, "7")], [(0, "7")],
     [(7, "7")], [(5, "7")], [(0, "7")], [(7, "7")]]),
   ("Minor blues", [[(0, "m7")], [(0, "m7")], [(0, "m7")], [(0, "7")], [(5, "m7")], [(5, "m7")], [(0, "m7")],
     [(0, "m7")], [(8, "7")], [(7, "7")], [(0, "m7")], [(7, "7")]]),
   ("Jazz blues", [[(0, "7")], [(5, "7")], [(0, "7")], [(7, "m7"), (0, "7")], [(5, "7")], [(6, "dim7")], [(0, "7")],
     [(9, "7")], [(2, "m7")], [(7, "7")], [(0, "7"), (9, "7")], [(2, "m7"), (7, "7")]]),
   ("Bebop blues", [[(0, "7")], [(5, "7")], [(0, "7")], [(1, "m7"), (6, "7")], [(5, "7")], [(5, "m7"), (10, "7")],
     [(4, "m7"), (9, "m7")], [(3, "m7"), (8, "7")], [(2, "m7")], [(7, "7")], [(0, "7"), (9, "7")], [(2, "m7"), (7, "7")]]),
   ("Bird blues", [[(0, "maj7")], [(11, "m7♭5"), (4, "7")], [(9, "m7"), (8, "7")], [(7, "m7"), (0, "7")], [(5, "7")],
     [(5, "m7"), (10, "7")], [(4, "m7"), (9, "7")], [(3, "m7"), (8, "7")], [(2, "m7")], [(7, "7")], [(0, ""), (9, "7")],
     [(2, "m7"), (7, "7")]])]

/-- A form's bars on the home note `t` (`shapes.blues_bars`). -/
def bluesBars (bars : List (List Shaped)) (t : PC) : List (List Shaped) :=
  bars.map fun b => b.map fun c => (t + c.1, c.2)

/-- Every form has twelve bars, each of one or two chords. -/
theorem forms_twelve_bars :
    bluesForms.all (fun f => f.2.length == 12 && f.2.all fun b => b.length == 1 || b.length == 2) = true := by
  decide

/-- The basic blues and the quick change are dominant sevenths only. -/
theorem plain_blues_dominant : (bluesForms.take 2).all (fun f => f.2.all (·.all (·.2 == "7"))) = true := by
  decide

/-- The minor blues: minor sevenths and dominant sevenths only, and the chord on the fifth a dominant. -/
theorem minor_blues_shapes :
    ((bluesForms.getD 2 ("", [])).2.all (·.all fun c => c.2 == "m7" || c.2 == "7")) = true ∧
      ((bluesForms.getD 2 ("", [])).2.all (·.all fun c => c.1 != 7 || c.2 == "7")) = true := by
  decide

/-- A blues scale on the home note `t` (`shapes.blues_scale`), by its name among the program's scales
    (`otherSizeScales`: "blues" 1 ♭3 4 ♯4 5 ♭7, "major blues" 1 2 ♭3 3 5 6), upwards from `t`. -/
def bluesScale (t : PC) (n : String) : List PC :=
  (((otherSizeScales.find? (·.1 == n)).map (·.2)).getD []).map (t + ·)

/-- A note's role over a chord: "chord" when the chord holds it, "rub" when a half step from one of its notes either
    way, else "tension". -/
def blueRole (c : Shaped) (x : PC) : String :=
  if (notesOf c).contains x then "chord"
  else if (notesOf c).any (fun h => x - h == 1 || h - x == 1) then "rub" else "tension"

/-- Each note of a scale over a chord, in the scale's order, with its role (`shapes.blue_notes`). -/
def blueNotes (c : Shaped) (scale : List PC) : List (PC × String) := scale.map fun x => (x, blueRole c x)

/-- Over C7, F7 and G7, the C blues scale C E♭ F F♯ G B♭: C7 holds C G B♭, and E♭ F F♯ rub; F7 holds C E♭ F, G is a
    tension, F♯ and B♭ rub; G7 holds F and G, and C E♭ F♯ B♭ rub. -/
theorem blue_notes_from_C :
    [0, 5, 7].map (fun d => blueNotes (d, "7") (bluesScale 0 "blues")) =
      [[(0, "chord"), (3, "rub"), (5, "rub"), (6, "rub"), (7, "chord"), (10, "chord")],
       [(0, "chord"), (3, "chord"), (5, "chord"), (6, "rub"), (7, "tension"), (10, "rub")],
       [(0, "rub"), (3, "rub"), (5, "chord"), (6, "rub"), (7, "chord"), (10, "rub")]] := by
  decide

/-- On every home note, both blues scales over its I7, IV7 and V7 are those over C's moved up. -/
theorem blue_notes_shift : ∀ r : PC, ["blues", "major blues"].all (fun n => [(0 : PC), 5, 7].all fun d =>
    blueNotes (r + d, "7") (bluesScale r n) == (blueNotes (d, "7") (bluesScale 0 n)).map fun p => (r + p.1, p.2)) = true := by
  decide

/-- The blue third: on every home note, the blues scale's ♭3 rubs a half step below the major third of I7. -/
theorem blue_third_rubs : ∀ r : PC,
    (bluesScale r "blues").contains (r + 3) ∧ (notesOf (r, "7")).contains (r + 3 + 1) ∧ blueRole (r, "7") (r + 3) = "rub" := by
  decide

end Blues
