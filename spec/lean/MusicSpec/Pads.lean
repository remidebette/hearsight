import MusicSpec.LoopShape
import MusicSpec.Lattice

/-!
# The pads in two note layouts: the Exquis's own and the Tonnetz layout

The spec of `hearsight/pads.py`. A pad is reached from a starting pad by `a` steps up-right and `b`
steps up-left (negative for the other way); the pad to the right is one step up-right and one
down-left, (a + 1, b − 1), and the pad two rows straight up is (a + 1, b + 1). A layout gives the
two steps in semitones, and the pad (a, b) holds the note `up-right × a + up-left × b` above the
starting pad's:

  Exquis layout   up-right +4 (a major third), up-left +3 (a minor third): right +1, two rows up +7
  Tonnetz layout  up-right +4, up-left −3 (a minor third down): right +7, two rows up +1

These four numbers are a fact of the 12-note octave; the on-screen Exquis of the live page and the guides has
them in its own table (`PAD_LAYOUTS` in hearsight/webui/exquis_view.js), and `Lattice.lean` counts the same
Tonnetz in fifths and major thirds.

What is proved:
- the steps of the table, from every pad;
- a slanted mirror: the note on (a, b) in one layout is on (a, −b) in the other (it keeps its place
  along the major-third diagonal and crosses it along the minor-third one);
- times seven: pad for pad, as pitch classes, the Tonnetz layout's note is 7 times the Exquis
  layout's, so the same pads read as roots make loops of the same kind (`strong_fifths_circle`);
- three pads that all touch are an up or a down triangle; in the Tonnetz layout these are a major
  and a minor triad, in the Exquis layout no major, minor or diminished chord.

A chord's shape on the pads (one pad per chord tone, the nearest the root) is defined here too
(`nearestPad`), with the pad nearest the starting one that holds a note in any octave
(`nearestCopy`), and compared with the Python by `scripts/spec_test.py` (`pads.tsv`).

The layouts are the pads as the player sees them. On the device (the Exquis: 61 pads in 11 rows,
`window`, a fact of the instrument) a layout is a setting, the steps up-right and up-left of the
device held straight, and a way of holding it. The Tonnetz layout is played with the device turned
60° clockwise (`turn`), set to 7 up-right and 4 up-left: the tilted Tonnetz. Proved about them:
- the turn sends up-right to right and up-left to up-right, keeps distances, and six turns are none;
- the window has 61 pads, every pad of the device is in it, and turned it shows rows of 1 to 11 to 1;
- through the turn the tilted Tonnetz is the Tonnetz layout, and so is the counter-tilted one through
  the counter-turn; the tilted Exquis is the Exquis layout, and so is the counter-tilted Exquis through
  the counter-turn;
- the range of each setting over the window: the tilted Tonnetz runs from pad 0 up 70 semitones to
  pad 60, 61 different notes, each on one pad; the Exquis and the untilted Tonnetz 40 semitones with
  repeats; the counter-tilted Tonnetz 70 but 57 notes; the tilted Exquis 40; the counter-tilted
  Exquis 30;
- the room of each setting: a row of the device holds 6 pads and each diagonal 11 (`line`), and each
  direction the player sees (right, up-right, up-left) has its step and its longest line (`room`): the
  tilted Tonnetz's minor thirds are on lines of 6, its fifths and major thirds on 11; on the Tonnetz
  layout the same note is three pads up-right an octave up and four up-left an octave down.
`window.tsv` compares the window, the turn and each setting's notes with the Python, `room.tsv` each
setting's room.

Method: the statements about pads are for all integers a and b, proved by `omega` from the two
linear maps; the statements about notes reduce them to pitch classes (`pcOf`) and use the 12-note
facts of `LoopShape.lean`, or `decide` on the 12 notes and 36 chords. The six neighbours of a pad
and the triangles they make are a finite check (`decide`). Limit: the layouts are given here, not
read from the device; the nearest pad is searched within 8 steps each way (more than any distance
within an octave needs: the farthest nearest pad is 3 steps away). The window and the ranges are a
finite check (`decide`); the turn and the settings are for every pad, by `omega` (`grind` for the
distance, which squares).
-/

namespace Pads

/-- The note on pad (a, b) of a layout whose steps up-right and up-left are `ur` and `ul`, in
    semitones above the starting pad's note. -/
def padNote (ur ul a b : Int) : Int := ur * a + ul * b

/-- On 12 notes: the Exquis's own layout, up-right a major third, up-left a minor third. -/
def exquisPad (a b : Int) : Int := padNote 4 3 a b
/-- On 12 notes: the Tonnetz layout, up-right a major third, up-left a minor third down. -/
def tonnetzPad (a b : Int) : Int := padNote 4 (-3) a b

/-! ## The steps, from every pad -/

/-- Up-right is a major third in both layouts. -/
theorem up_right_major_third : ∀ a b : Int,
    exquisPad (a + 1) b = exquisPad a b + 4 ∧ tonnetzPad (a + 1) b = tonnetzPad a b + 4 := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- Up-left is a minor third up in the Exquis layout and down in the Tonnetz layout. -/
theorem up_left_minor_third : ∀ a b : Int,
    exquisPad a (b + 1) = exquisPad a b + 3 ∧ tonnetzPad a (b + 1) = tonnetzPad a b - 3 := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- The pad to the right: a half step (4 − 3) in the Exquis layout, a fifth (4 + 3) in the Tonnetz one. -/
theorem right_half_step_or_fifth : ∀ a b : Int,
    exquisPad (a + 1) (b - 1) = exquisPad a b + 1 ∧ tonnetzPad (a + 1) (b - 1) = tonnetzPad a b + 7 := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- Two rows straight up: a fifth (4 + 3) in the Exquis layout, a half step (4 − 3) in the Tonnetz one. -/
theorem two_rows_up_fifth_or_half_step : ∀ a b : Int,
    exquisPad (a + 1) (b + 1) = exquisPad a b + 7 ∧ tonnetzPad (a + 1) (b + 1) = tonnetzPad a b + 1 := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega

/-- The Exquis layout is `Lattice.lean`'s pad (u up-left, v up-right) with the axes named the other way. -/
theorem exquisPad_is_exquis : ∀ a b : Int, exquisPad a b = exquis b a := by
  intro a b; simp only [exquisPad, padNote, exquis]; omega
/-- The Tonnetz layout is `Lattice.lean`'s Tonnetz: the pad (a, b) is −b fifths and a + b major thirds. -/
theorem tonnetzPad_is_tonnetz : ∀ a b : Int, tonnetzPad a b = tonnetz (-b) (a + b) := by
  intro a b; simp only [tonnetzPad, padNote, tonnetz]; omega

/-! ## A slanted mirror -/

/-- The note on (a, b) in the Tonnetz layout is on (a, −b) in the Exquis layout: it slides along the
    minor-third diagonal to the other side of the major-third diagonal. -/
theorem slanted_mirror : ∀ a b : Int, tonnetzPad a b = exquisPad a (-b) := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- And back: the mirror undoes itself. -/
theorem slanted_mirror_back : ∀ a b : Int, exquisPad a b = tonnetzPad a (-b) := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- The notes on the major-third diagonal through the starting pad stay where they are. -/
theorem diagonal_stays : ∀ a : Int, tonnetzPad a 0 = exquisPad a 0 := by
  intro a; simp only [exquisPad, tonnetzPad, padNote]; omega
/-- A rigid mirror across that diagonal would send up-left to the right: the layout it gives has
    up-right +4, up-left +1 and so right +3, which is neither of the two. -/
theorem rigid_mirror_layout : ∀ a b : Int, exquisPad (a + b) (-b) = padNote 4 1 a b := by
  intro a b; simp only [exquisPad, padNote]; omega

/-! ## Notes on the pads, and times seven -/

/-- A number of semitones as a pitch class (on 12 notes). -/
def pcOf (x : Int) : PC := ⟨(x % 12).toNat, by omega⟩

theorem pcOf_add (x y : Int) : pcOf (x + y) = pcOf x + pcOf y := by
  apply Fin.ext; simp only [pcOf, Fin.val_add]; omega

/-- Seven half steps up, counted as pitch classes: going round the circle of fifths. -/
theorem pcOf_seven_times (x : Int) : pcOf (7 * x) = 7 * pcOf x := by
  apply Fin.ext; simp only [pcOf, Fin.val_mul]; show _ = 7 * _ % 12; omega

/-- In semitones: 7 times the Exquis layout's note is the Tonnetz layout's, plus two octaves for each
    row climbed. -/
theorem seven_times_in_semitones : ∀ a b : Int, 7 * exquisPad a b = tonnetzPad a b + 24 * (a + b) := by
  intro a b; simp only [exquisPad, tonnetzPad, padNote]; omega

/-- Pad for pad, counted from the same starting pad and as pitch classes, the Tonnetz layout's note is
    7 times the Exquis layout's. -/
theorem tonnetz_is_seven_times_exquis : ∀ a b : Int, pcOf (tonnetzPad a b) = 7 * pcOf (exquisPad a b) := by
  intro a b
  rw [← pcOf_seven_times, seven_times_in_semitones, pcOf_add]
  have h : pcOf (24 * (a + b)) = 0 := by apply Fin.ext; simp only [pcOf]; show _ = 0; omega
  rw [h, Fin.add_zero]

/-- What times seven does to each distance: the half step and the fifth trade places, the major third,
    the whole step and the tritone stay, the minor third turns round (3 becomes 9). -/
theorem seven_times_distances :
    (7 : PC) * 1 = 7 ∧ (7 : PC) * 7 = 1 ∧ (7 : PC) * 4 = 4 ∧ (7 : PC) * 3 = 9 ∧ (7 : PC) * 2 = 2 ∧
      (7 : PC) * 6 = 6 := by decide
/-- Times seven twice is no change: going back is times seven again. -/
theorem seven_times_twice : ∀ x : PC, 7 * (7 * x) = x := by decide

/-! ## The same pads, the same kind of loop -/

/-- Times seven keeps two notes equal or different. -/
theorem seven_times_beq : ∀ x y : PC, (7 * x == 7 * y) = (x == y) := by decide

theorem same4_seven_times (a b c d : PC) : same4 (7 * a) (7 * b) (7 * c) (7 * d) = same4 a b c d := by
  simp only [same4, seven_times_beq]

/-- A loop of four roots, each taken seven times (the chromatic circle and the circle of fifths
    swapped), has the same kind. -/
theorem loopKind_seven_times (a b c d : PC) :
    loopKind (7 * a) (7 * b) (7 * c) (7 * d) = loopKind a b c d := by
  simp only [loopKind, same4_seven_times, strong_fifths_circle]

/-- The same four pads, read as the roots of a loop, give a loop of the same kind in both layouts
    (counted from the same starting pad: C G A F on the Exquis layout are C D♭ E♭ B on the Tonnetz one,
    and both are Cascades). -/
theorem same_pads_same_loop_kind (p q r s : Int × Int) :
    loopKind (pcOf (tonnetzPad p.1 p.2)) (pcOf (tonnetzPad q.1 q.2)) (pcOf (tonnetzPad r.1 r.2))
        (pcOf (tonnetzPad s.1 s.2)) =
      loopKind (pcOf (exquisPad p.1 p.2)) (pcOf (exquisPad q.1 q.2)) (pcOf (exquisPad r.1 r.2))
        (pcOf (exquisPad s.1 s.2)) := by
  simp only [tonnetz_is_seven_times_exquis, loopKind_seven_times]

/-! ## Three pads that touch -/

/-- A step between pads, as (up-right, up-left) counts. -/
abbrev Step := Int × Int

def Step.minus (u v : Step) : Step := (u.1 - v.1, u.2 - v.2)

/-- The six pads that touch a pad: right, up-right, up-left, left, down-left, down-right. -/
def neighbours : List Step := [(1, -1), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1)]
/-- The triangle pointing up: a pad, the pad up-right of it and the pad to its right. -/
def upTriangle : List Step := [(0, 0), (1, 0), (1, -1)]
/-- The triangle pointing down: a pad, the pad to its right and the pad down-right of it. -/
def downTriangle : List Step := [(0, 0), (1, -1), (0, -1)]

/-- Three pads that all touch (a pad and two of its neighbours that touch each other) are a triangle
    pointing up or down, read from one of its three pads. -/
theorem touching_pads_are_triangles :
    (neighbours.all fun u => neighbours.all fun v =>
      !(neighbours.contains (Step.minus v u)) ||
        ([(0, 0), u, v].any fun q =>
          ([(0, 0), u, v].all fun x => upTriangle.contains (Step.minus x q)) ||
            ([(0, 0), u, v].all fun x => downTriangle.contains (Step.minus x q)))) = true := by decide

/-- In the Tonnetz layout the triangle pointing up is the major triad on its first pad (C, E up-right,
    G right). -/
theorem tonnetz_up_triangle_is_major : ∀ a b : Int,
    [pcOf (tonnetzPad a b), pcOf (tonnetzPad (a + 1) b), pcOf (tonnetzPad (a + 1) (b - 1))] =
      chordNotes (pcOf (tonnetzPad a b), .maj) := by
  intro a b
  have h1 : tonnetzPad (a + 1) b = tonnetzPad a b + 4 := by simp only [tonnetzPad, padNote]; omega
  have h2 : tonnetzPad (a + 1) (b - 1) = tonnetzPad a b + 7 := by simp only [tonnetzPad, padNote]; omega
  rw [h1, h2, pcOf_add, pcOf_add]
  rfl

/-- And the triangle pointing down is the minor triad on its first pad (C, E♭ down-right, G right). -/
theorem tonnetz_down_triangle_is_minor : ∀ a b : Int,
    [pcOf (tonnetzPad a b), pcOf (tonnetzPad a (b - 1)), pcOf (tonnetzPad (a + 1) (b - 1))] =
      chordNotes (pcOf (tonnetzPad a b), .min) := by
  intro a b
  have h1 : tonnetzPad a (b - 1) = tonnetzPad a b + 3 := by simp only [tonnetzPad, padNote]; omega
  have h2 : tonnetzPad (a + 1) (b - 1) = tonnetzPad a b + 7 := by simp only [tonnetzPad, padNote]; omega
  rw [h1, h2, pcOf_add, pcOf_add]
  rfl

/-- No major, minor or diminished chord holds two notes a half step apart. -/
theorem chord_has_no_half_step : ∀ c : Chord, ∀ x : PC, ¬ (x ∈ chordNotes c ∧ x + 1 ∈ chordNotes c) := by
  intro ⟨r, k⟩ x
  cases k <;> revert r x <;> decide

/-- In the Exquis layout both triangles hold a pad and the pad to its right, a half step apart, so no
    three pads that touch are a major, minor or diminished chord. -/
theorem exquis_triangle_is_no_chord : ∀ a b : Int, ∀ c : Chord,
    ¬ (pcOf (exquisPad a b) ∈ chordNotes c ∧ pcOf (exquisPad (a + 1) (b - 1)) ∈ chordNotes c) := by
  intro a b c
  have h : exquisPad (a + 1) (b - 1) = exquisPad a b + 1 := by simp only [exquisPad, padNote]; omega
  rw [h, pcOf_add]
  exact chord_has_no_half_step c _

/-! ## A chord's shape: the nearest pad holding each note -/

/-- How far a pad is from the starting pad on the hexagonal grid: the square of the straight-line
    distance, in pad widths (the two diagonals are 60° apart). The six neighbours are at 1, the pad two
    rows up at 3. -/
def distance (p : Step) : Int := p.1 * p.1 + p.1 * p.2 + p.2 * p.2

/-- Whether pad `p` comes before pad `q`: nearer, then higher (more rows up), then further right. -/
def before (p q : Step) : Bool :=
  distance p < distance q ||
    (distance p == distance q &&
      (p.1 + p.2 > q.1 + q.2 || (p.1 + p.2 == q.1 + q.2 && p.1 - p.2 > q.1 - q.2)))

/-- The pads searched: 8 steps each way. -/
def searched : List Step :=
  let r := (List.range 17).map fun (i : Nat) => Int.ofNat i - 8
  r.flatMap fun a => r.map fun b => (a, b)

/-- The first of a list of pads by `before`. -/
def first (ps : List Step) : Option Step :=
  ps.foldl (fun best p => match best with
    | none => some p
    | some q => if before p q then some p else some q) none

/-- The pad nearest the starting pad that holds the note exactly `d` semitones above it: where a chord
    tone `d` above the root goes in a chord's shape. -/
def nearestPad (ur ul d : Int) : Option Step := first (searched.filter fun p => padNote ur ul p.1 p.2 == d)

/-- The pad nearest the starting pad that holds the note `d` semitones above it in any octave: where a
    chord's root goes, from the home note's pad. -/
def nearestCopy (ur ul d : Int) : Option Step :=
  first (searched.filter fun p => (padNote ur ul p.1 p.2 - d) % 12 == 0)

/-- The shapes of a major and a minor triad (root, third, fifth) in the Tonnetz layout: the triangles
    pointing up and down. -/
theorem tonnetz_triad_shapes :
    (nearestPad 4 (-3) 4, nearestPad 4 (-3) 3, nearestPad 4 (-3) 7) = (some (1, 0), some (0, -1), some (1, -1)) := by
  decide
/-- In the Exquis layout: the major third up-right, the minor third up-left, the fifth two rows up. -/
theorem exquis_triad_shapes :
    (nearestPad 4 3 4, nearestPad 4 3 3, nearestPad 4 3 7) = (some (1, 0), some (0, 1), some (1, 1)) := by
  decide

/-! ## The device, and how it is held -/

/-- Where the player sees a pad when the device is held turned 60° clockwise: the device's up-right
    becomes the player's right, its up-left the player's up-right. -/
def turn (p : Step) : Step := (p.1 + p.2, -p.1)
/-- The turn undone: the device held turned 60° counter-clockwise. -/
def unturn (p : Step) : Step := (-p.2, p.1 + p.2)

/-- Up-right becomes right, up-left becomes up-right, right becomes down-right. -/
theorem turn_directions :
    turn (1, 0) = (1, -1) ∧ turn (0, 1) = (1, 0) ∧ turn (1, -1) = (0, -1) := by decide
theorem unturn_turn : ∀ p : Step, unturn (turn p) = p := by
  intro ⟨a, b⟩; simp only [turn, unturn, Prod.mk.injEq]; omega
theorem turn_unturn : ∀ p : Step, turn (unturn p) = p := by
  intro ⟨a, b⟩; simp only [turn, unturn, Prod.mk.injEq]; omega
/-- Six turns of 60° are a full turn: no change. -/
theorem turn_six_times : ∀ p : Step, turn (turn (turn (turn (turn (turn p))))) = p := by
  intro ⟨a, b⟩; simp only [turn, Prod.mk.injEq]; omega
/-- A turn keeps the distance between pads. -/
theorem turn_keeps_distance : ∀ p : Step, distance (turn p) = distance p := by
  intro ⟨a, b⟩; simp only [turn, distance]; grind

/-- A fact of the instrument (the Exquis): its pads, counted from the bottom-left one (pad 0), are
    those whose row a + b is 0 to 10 and that are a − b half pads (0 to 10) right of the left edge. -/
def onDevice (p : Step) : Bool := 0 ≤ p.1 + p.2 && p.1 + p.2 ≤ 10 && 0 ≤ p.1 - p.2 && p.1 - p.2 ≤ 10

/-- The device's pads in the order of their numbers: 11 rows from the bottom, alternately 6 and 5 pads
    (x half pads from the left edge, x and the row both even or both odd), each row left to right. -/
def window : List Step :=
  (List.range 11).flatMap fun (r : Nat) => ((List.range 11).filter fun (x : Nat) => (x + r) % 2 == 0).map
    fun (x : Nat) => (((x + r) / 2 : Nat), ((r : Int) - x) / 2)

/-- 61 pads, all different, all on the device; pad 0 is (0, 0) and pad 60, the top-right one, (10, 0). -/
theorem window_pads :
    window.length = 61 ∧ window.Nodup ∧ window.all onDevice = true ∧
      window.head? = some (0, 0) ∧ window.getLast? = some (10, 0) := by decide
/-- And every pad of the device is in the window. -/
theorem onDevice_in_window : ∀ p : Step, onDevice p = true → p ∈ window := by
  intro ⟨a, b⟩ h
  simp only [onDevice, Bool.and_eq_true, decide_eq_true_eq] at h
  simp only [window, List.mem_flatMap, List.mem_range, List.mem_map, List.mem_filter, beq_iff_eq,
    Prod.mk.injEq]
  refine ⟨(a + b).toNat, by omega, (a - b).toNat, ⟨by omega, by omega⟩, by omega, by omega⟩

/-- Held turned, the player sees the window as rows of 1, 3, 5, 7, 9, 11, 9, 7, 5, 3 and 1 pads (rows
    5 below to 5 above the long one, the 11 pads from pad 0 to pad 60). -/
theorem turned_rows :
    (List.range 11).map (fun (k : Nat) => (window.filter fun p =>
      (turn p).1 + (turn p).2 == (k : Int) - 5).length) = [1, 3, 5, 7, 9, 11, 9, 7, 5, 3, 1] := by decide

/-! ## The settings on the device

    A setting gives the device's steps up-right ("4st" in the Exquis app) and up-left ("3st"), the
    device held straight; these numbers are a fact of the 12-note octave. -/

/-- The tilted Tonnetz: 4st 7, 3st 4, the device held turned 60° clockwise. -/
def tiltedTonnetzPad (a b : Int) : Int := padNote 7 4 a b
/-- The counter-tilted Tonnetz: 4st −3, 3st −7, the device held turned 60° counter-clockwise. -/
def counterTonnetzPad (a b : Int) : Int := padNote (-3) (-7) a b
/-- The tilted Exquis: 4st 1, 3st 4, the device held turned 60° clockwise. -/
def tiltedExquisPad (a b : Int) : Int := padNote 1 4 a b
/-- The counter-tilted Exquis: 4st 3, 3st −1, the device held turned 60° counter-clockwise. -/
def counterExquisPad (a b : Int) : Int := padNote 3 (-1) a b

/-- Through the turn, the tilted Tonnetz is the Tonnetz layout on every pad. -/
theorem tilted_tonnetz_is_tonnetz : ∀ p : Step, tiltedTonnetzPad p.1 p.2 = tonnetzPad (turn p).1 (turn p).2 := by
  intro ⟨a, b⟩; simp only [tiltedTonnetzPad, tonnetzPad, padNote, turn]; omega
/-- Through the counter-turn, so is the counter-tilted Tonnetz. -/
theorem counter_tonnetz_is_tonnetz : ∀ p : Step, counterTonnetzPad p.1 p.2 = tonnetzPad (unturn p).1 (unturn p).2 := by
  intro ⟨a, b⟩; simp only [counterTonnetzPad, tonnetzPad, padNote, unturn]; omega
/-- Through the turn, the tilted Exquis is the Exquis layout. -/
theorem tilted_exquis_is_exquis : ∀ p : Step, tiltedExquisPad p.1 p.2 = exquisPad (turn p).1 (turn p).2 := by
  intro ⟨a, b⟩; simp only [tiltedExquisPad, exquisPad, padNote, turn]; omega
/-- Through the counter-turn, the counter-tilted Exquis is the Exquis layout. -/
theorem counter_exquis_is_exquis : ∀ p : Step, counterExquisPad p.1 p.2 = exquisPad (unturn p).1 (unturn p).2 := by
  intro ⟨a, b⟩; simp only [counterExquisPad, exquisPad, padNote, unturn]; omega
/-- The untilted Tonnetz (the device held straight) is the Tonnetz layout with no turn. -/
theorem straight_tonnetz_is_tonnetz : ∀ a b : Int, padNote 4 (-3) a b = tonnetzPad a b := by
  intro a b; rfl
/-- On the device held straight, the tilted Tonnetz goes up a minor third to the pad on the right. -/
theorem tilted_tonnetz_right_minor_third : ∀ a b : Int, tiltedTonnetzPad (a + 1) (b - 1) = tiltedTonnetzPad a b + 3 := by
  intro a b; simp only [tiltedTonnetzPad, padNote]; omega

/-- The notes of the device's pads, pad 0 to pad 60, for the steps `ur` up-right and `ul` up-left. -/
def windowNotes (ur ul : Int) : List Int := window.map fun p => padNote ur ul p.1 p.2
/-- How many semitones from the lowest pad to the highest. -/
def span (ur ul : Int) : Int :=
  let ns := windowNotes ur ul
  ns.foldl max (ns.headD 0) - ns.foldl min (ns.headD 0)
/-- How many different notes the pads play. -/
def distinct (ur ul : Int) : Nat := (windowNotes ur ul).eraseDups.length

/-- The tilted Tonnetz: pad 0 is the lowest note and pad 60, 70 semitones up, the highest; between them
    every pad plays a note of its own (61 notes, each on one pad). -/
theorem tilted_tonnetz_range :
    window.all (fun p => 0 ≤ tiltedTonnetzPad p.1 p.2 && tiltedTonnetzPad p.1 p.2 ≤ 70) = true ∧
      tiltedTonnetzPad 0 0 = 0 ∧ tiltedTonnetzPad 10 0 = 70 ∧ (windowNotes 7 4).Nodup := by decide
/-- The range and the number of different notes of each setting: the Exquis and the untilted Tonnetz
    40 semitones, 41 notes (so some on two pads); the tilted Tonnetz 70 and 61; the counter-tilted
    Tonnetz 70 but 57; the tilted Exquis 40 and 37. -/
theorem settings_ranges :
    (span 4 3, distinct 4 3) = (40, 41) ∧ (span 4 (-3), distinct 4 (-3)) = (40, 41) ∧
      (span 7 4, distinct 7 4) = (70, 61) ∧ (span (-3) (-7), distinct (-3) (-7)) = (70, 57) ∧
      (span 1 4, distinct 1 4) = (40, 37) := by decide +kernel
/-- The counter-tilted Exquis: 30 semitones, 29 different notes. -/
theorem counter_exquis_range : (span 3 (-1), distinct 3 (-1)) = (30, 29) := by decide +kernel

/-! ## The room along each direction

    How long a straight line of pads each direction the player sees has, and the step a pad makes along
    it: where a walk of chords along one direction runs out of pads. -/

/-- How many pads of the device are met from pad `p` going the step `d` at a time, `p` itself first, up
    to 61 steps (the device has no hollow, so they are in a row). -/
def rayLength (d p : Step) : Nat :=
  ((List.range 61).filter fun (i : Nat) => onDevice (p.1 + i * d.1, p.2 + i * d.2)).length
/-- A fact of the instrument: the longest straight line of the device's pads along the step `d`, the
    device held straight. -/
def line (d : Step) : Nat := (window.map (rayLength d)).foldl max 0

/-- A row of the device holds 6 pads; each diagonal 11 (pad 0 to pad 60 up-right, the bottom-right pad
    to the top-left one up-left). -/
theorem device_lines : (line (1, -1), line (1, 0), line (0, 1)) = (6, 11, 11) := by decide +kernel

/-- Where the player sees a pad with the device held turned `t` times 60° clockwise (counter-clockwise
    when `t` is negative). -/
def held (t : Int) (p : Step) : Step :=
  if 0 ≤ t then Nat.repeat turn t.toNat p else Nat.repeat unturn t.natAbs p

/-- The three directions the player looks along: right, up-right, up-left. -/
def forward : List Step := [(1, -1), (1, 0), (0, 1)]

/-- The room a setting gives (steps `ur` up-right and `ul` up-left, the device held turned `t` times):
    for each of the player's right, up-right and up-left, the step in semitones a pad makes that way and
    the longest line of pads along it. The device's direction seen as `d` is `d` turned back, `held (-t)`. -/
def room (ur ul t : Int) : List (Int × Nat) :=
  forward.map fun d => let e := held (-t) d; (padNote ur ul e.1 e.2, line e)

/-- Turning back is the turn undone: what is seen along `held (-t) d`, held turned `t` times, is `d`. -/
theorem held_back : ∀ p : Step, held 1 (held (-1) p) = p ∧ held (-1) (held 1 p) = p := by
  intro p; simp only [held]; exact ⟨turn_unturn p, unturn_turn p⟩

/-- The room of each setting, as (step, pads) for right, up-right, up-left. The tilted Tonnetz has its
    fifths (+7) and major thirds (+4) on lines of 11 pads, its minor thirds (−3) on 6; held straight, the
    fifths are on 6; counter-tilted, the major thirds. The Exquis has its half steps on 6, its thirds on
    11; the tilted Exquis its minor thirds on 6, the counter-tilted one its major thirds; the 4th-across
    Tonnetz its major sixths down (−9) on 6; the most chromatic its half steps on 6. -/
theorem settings_room :
    room 4 3 0 = [(1, 6), (4, 11), (3, 11)] ∧ room 7 4 1 = [(7, 11), (4, 11), (-3, 6)] ∧
      room 4 (-3) 0 = [(7, 6), (4, 11), (-3, 11)] ∧ room (-3) (-7) (-1) = [(7, 11), (4, 6), (-3, 11)] ∧
      room 1 4 1 = [(1, 11), (4, 11), (3, 6)] ∧ room 5 (-4) 1 = [(5, 11), (-4, 11), (-9, 6)] ∧
      room 6 5 0 = [(1, 6), (6, 11), (5, 11)] ∧ room 3 (-1) (-1) = [(1, 11), (4, 6), (3, 11)] := by
  decide +kernel

/-- On the Tonnetz layout three pads up-right are an octave up and four pads up-left an octave down, so
    the same note name is on a pad (a + 3, b − 4) two octaves above (a, b): from E, the G♯ major triangle
    one pad up-right (+4) and the one rooted on pad (−2, 4), 20 half steps below, are the same chord two
    octaves apart. -/
theorem tonnetz_octave_steps : ∀ a b : Int,
    tonnetzPad (a + 3) b = tonnetzPad a b + 12 ∧ tonnetzPad a (b + 4) = tonnetzPad a b - 12 ∧
      tonnetzPad (a + 3) (b - 4) = tonnetzPad a b + 24 := by
  intro a b; simp only [tonnetzPad, padNote]; omega
/-- The example: pad (1, 0) is 4 half steps up, pad (−2, 4) 20 down. -/
theorem tonnetz_near_and_far : tonnetzPad 1 0 = 4 ∧ tonnetzPad (-2) 4 = -20 := by decide

/-! ## Rows of triangles

    Between two neighbouring lines of pads along a direction `d`, the pads zigzag: `s`, `s + e`,
    `s + d`, `s + d + e`, `s + 2d`, … with `e` the direction 60° from `d` on either side (`turn d` or
    `unturn d`). Each three pads in a row touch, so they are a triangle, and each triangle shares a side
    with the next. How many such triangles fit on the device, and, on the Tonnetz layout, which chords
    they are: the cycles of two flips (Triads.lean). -/

/-- The `k`-th pad of the zigzag from `s` along `d`, on the side `e`. -/
def zigzag (s d e : Step) (k : Nat) : Step := (s.1 + (k / 2 : Nat) * d.1 + (k % 2 : Nat) * e.1, s.2 + (k / 2 : Nat) * d.2 + (k % 2 : Nat) * e.2)

/-- How many pads of the zigzag are on the device before the first that is not, up to 122. -/
def zigzagLength (s d e : Step) : Nat :=
  ((List.range 122).takeWhile fun k => onDevice (zigzag s d e k)).length

/-- A fact of the instrument: the most triangles in a row between two neighbouring lines of the device's
    pads along `d`, the device held straight: two fewer than the longest zigzag, from any pad, on either
    side. -/
def strip (d : Step) : Nat :=
  (window.flatMap fun s => [turn d, unturn d].map fun e => zigzagLength s d e - 2).foldl max 0

/-- 9 triangles along a row (a row of 6 with a row of 5), 17 along each diagonal (two neighbouring
    diagonals). -/
theorem device_strips : (strip (1, -1), strip (1, 0), strip (0, 1)) = (9, 17, 17) := by decide +kernel

/-- The most triangles in a row a setting gives (steps `ur`, `ul`, the device held turned `t` times)
    along the player's right, up-right and up-left, with the step a pad makes that way. -/
def strips (ur ul t : Int) : List (Int × Nat) :=
  forward.map fun d => let e := held (-t) d; (padNote ur ul e.1 e.2, strip e)

/-- The eight settings: the tilted Tonnetz has 17 triangles in a row along its fifths and its major
    thirds, 9 along its minor thirds; held straight, 9 along the fifths; counter-tilted, 9 along the
    major thirds. -/
theorem settings_strips :
    strips 4 3 0 = [(1, 9), (4, 17), (3, 17)] ∧ strips 7 4 1 = [(7, 17), (4, 17), (-3, 9)] ∧
      strips 4 (-3) 0 = [(7, 9), (4, 17), (-3, 17)] ∧ strips (-3) (-7) (-1) = [(7, 17), (4, 9), (-3, 17)] ∧
      strips 1 4 1 = [(1, 17), (4, 17), (3, 9)] ∧ strips 5 (-4) 1 = [(5, 17), (-4, 17), (-9, 9)] ∧
      strips 6 5 0 = [(1, 9), (6, 17), (5, 17)] ∧ strips 3 (-1) (-1) = [(1, 17), (4, 9), (3, 17)] := by
  decide +kernel

/-- The major or minor triad whose notes are the three given, if any. -/
def triadOf (xs : List PC) : Option Triad :=
  triads.find? fun t => (_root_.notes t).all xs.contains && xs.all (_root_.notes t).contains

/-- The chord of the `k`-th triangle of a zigzag on the Tonnetz layout: its pads `k`, `k + 1`, `k + 2`. -/
def rowTriad (s d e : Step) (k : Nat) : Option Triad :=
  triadOf ([k, k + 1, k + 2].map fun i => let p := zigzag s d e i; pcOf (tonnetzPad p.1 p.2))

/-- Each direction of the pads with each of its two sides, and the two flips a row of triangles takes
    there, the first from the first triangle: along the fifths (right, left) L and R, along the major
    thirds (up-right, down-left) P and L, along the minor thirds (up-left, down-right) P and R, the one
    taken first depending on the side. -/
def rowFlips : List (Step × Step × Op × Op) :=
  [((1, -1), turn (1, -1), .R, .L), ((1, -1), unturn (1, -1), .L, .R),
   ((1, 0), turn (1, 0), .L, .P), ((1, 0), unturn (1, 0), .P, .L),
   ((0, 1), turn (0, 1), .P, .R), ((0, 1), unturn (0, 1), .R, .P),
   ((-1, 1), turn (-1, 1), .R, .L), ((-1, 1), unturn (-1, 1), .L, .R),
   ((-1, 0), turn (-1, 0), .L, .P), ((-1, 0), unturn (-1, 0), .P, .L),
   ((0, -1), turn (0, -1), .P, .R), ((0, -1), unturn (0, -1), .R, .P)]

/-- On the Tonnetz layout, a pad moved by (u, v) is the pad's pitch class plus the pitch class of (u, v). -/
theorem tonnetz_moved_pc (a b u v : Int) :
    pcOf (tonnetzPad (a + u) (b + v)) = pcOf (tonnetzPad a b) + pcOf (tonnetzPad u v) := by
  rw [← pcOf_add]; congr 1; simp only [tonnetzPad, padNote]; omega

/-- The step, in pitch classes: the first triangle (x, x + e, x + d) is a triad, flipping it by the first
    flip gives the second (x + e, x + d, x + d + e), and flipping that by the second flip gives the first
    one moved along by `d`: on every note x. -/
theorem row_step_pc : ∀ c ∈ rowFlips, ∀ x : PC,
    (triadOf [x, x + pcOf (tonnetzPad c.2.1.1 c.2.1.2), x + pcOf (tonnetzPad c.1.1 c.1.2)]).isSome ∧
      triadOf [x + pcOf (tonnetzPad c.2.1.1 c.2.1.2), x + pcOf (tonnetzPad c.1.1 c.1.2),
          x + pcOf (tonnetzPad c.1.1 c.1.2) + pcOf (tonnetzPad c.2.1.1 c.2.1.2)] =
        (triadOf [x, x + pcOf (tonnetzPad c.2.1.1 c.2.1.2), x + pcOf (tonnetzPad c.1.1 c.1.2)]).map c.2.2.1.apply ∧
      triadOf [x + pcOf (tonnetzPad c.1.1 c.1.2), x + pcOf (tonnetzPad c.1.1 c.1.2) + pcOf (tonnetzPad c.2.1.1 c.2.1.2),
          x + pcOf (tonnetzPad c.1.1 c.1.2) + pcOf (tonnetzPad c.1.1 c.1.2)] =
        (triadOf [x + pcOf (tonnetzPad c.2.1.1 c.2.1.2), x + pcOf (tonnetzPad c.1.1 c.1.2),
          x + pcOf (tonnetzPad c.1.1 c.1.2) + pcOf (tonnetzPad c.2.1.1 c.2.1.2)]).map c.2.2.2.apply := by
  decide +kernel

/-- The pitch class of the pad `j` steps of `d` from `s`, on the Tonnetz layout. -/
def linePC (s d : Step) (j : Nat) : PC := pcOf (tonnetzPad (s.1 + j * d.1) (s.2 + j * d.2))

theorem linePC_succ (s d : Step) (j : Nat) : linePC s d (j + 1) = linePC s d j + pcOf (tonnetzPad d.1 d.2) := by
  simp only [linePC]
  rw [← tonnetz_moved_pc]
  congr 1; simp only [tonnetzPad, padNote]; push_cast; grind

/-- A pad of the zigzag: the pad of its line, and `e` more on the odd ones. -/
theorem zigzag_pc (s d e : Step) (i : Nat) :
    pcOf (tonnetzPad (zigzag s d e i).1 (zigzag s d e i).2) =
      linePC s d (i / 2) + (if i % 2 = 0 then 0 else pcOf (tonnetzPad e.1 e.2)) := by
  simp only [zigzag, linePC]
  rcases Nat.mod_two_eq_zero_or_one i with h | h
  · have z : ((0 : Nat) : Int) = 0 := rfl
    simp only [h, z, Int.zero_mul, Int.add_zero, ite_true, Fin.add_zero]
  · have o : ((1 : Nat) : Int) = 1 := rfl
    simp only [h, o, Int.one_mul, Nat.one_ne_zero, ite_false]
    exact tonnetz_moved_pc _ _ _ _

/-- The triangles of a row, even and odd, in pitch classes. -/
theorem rowTriad_even (s d e : Step) (j : Nat) :
    rowTriad s d e (2 * j) = triadOf [linePC s d j, linePC s d j + pcOf (tonnetzPad e.1 e.2),
      linePC s d j + pcOf (tonnetzPad d.1 d.2)] := by
  have a0 : 2 * j / 2 = j := by omega
  have a1 : (2 * j + 1) / 2 = j := by omega
  have a2 : (2 * j + 2) / 2 = j + 1 := by omega
  have b0 : 2 * j % 2 = 0 := by omega
  have b1 : (2 * j + 1) % 2 = 1 := by omega
  have b2 : (2 * j + 2) % 2 = 0 := by omega
  simp only [rowTriad, List.map_cons, List.map_nil, zigzag_pc, a0, a1, a2, b0, b1, b2, linePC_succ, ite_true,
    Nat.one_ne_zero, ite_false, Fin.add_zero]

theorem rowTriad_odd (s d e : Step) (j : Nat) :
    rowTriad s d e (2 * j + 1) = triadOf [linePC s d j + pcOf (tonnetzPad e.1 e.2),
      linePC s d j + pcOf (tonnetzPad d.1 d.2),
      linePC s d j + pcOf (tonnetzPad d.1 d.2) + pcOf (tonnetzPad e.1 e.2)] := by
  have a1 : (2 * j + 1) / 2 = j := by omega
  have a2 : (2 * j + 1 + 1) / 2 = j + 1 := by omega
  have a3 : (2 * j + 1 + 2) / 2 = j + 1 := by omega
  have b1 : (2 * j + 1) % 2 = 1 := by omega
  have b2 : (2 * j + 1 + 1) % 2 = 0 := by omega
  have b3 : (2 * j + 1 + 2) % 2 = 1 := by omega
  simp only [rowTriad, List.map_cons, List.map_nil, zigzag_pc, a1, a2, a3, b1, b2, b3, linePC_succ, ite_true,
    Nat.one_ne_zero, ite_false, Fin.add_zero]

/-- On the Tonnetz layout, a row of triangles between two neighbouring lines of pads is a cycle of two
    flips, for every pad of the unbounded grid, along every direction, on either side, as far as the row
    goes: each triangle is a triad, and the next is it flipped by the row's two flips in turn (`rowFlips`).
    Along the fifths the L and R cycle, along the major thirds P and L, along the minor thirds P and R. -/
theorem tonnetz_row_is_cycle : ∀ c ∈ rowFlips, ∀ a b : Int, ∀ k : Nat,
    (rowTriad (a, b) c.1 c.2.1 k).isSome ∧
      rowTriad (a, b) c.1 c.2.1 (k + 1) =
        (rowTriad (a, b) c.1 c.2.1 k).map (if k % 2 = 0 then c.2.2.1 else c.2.2.2).apply := by
  intro c hc a b k
  obtain ⟨j, rfl | rfl⟩ : ∃ j, k = 2 * j ∨ k = 2 * j + 1 := ⟨k / 2, by omega⟩
  · obtain ⟨h1, h2, _⟩ := row_step_pc c hc (linePC (a, b) c.1 j)
    have b0 : 2 * j % 2 = 0 := by omega
    rw [rowTriad_odd, rowTriad_even, b0]; simp only [↓reduceIte]
    exact ⟨h1, h2⟩
  · obtain ⟨h1, h2, h3⟩ := row_step_pc c hc (linePC (a, b) c.1 j)
    have b1 : (2 * j + 1) % 2 = 1 := by omega
    have e2 : 2 * j + 1 + 1 = 2 * (j + 1) := by omega
    rw [e2, rowTriad_even, rowTriad_odd, b1, linePC_succ]; simp only [Nat.one_ne_zero, ↓reduceIte]
    refine ⟨?_, h3⟩
    rw [h2, Option.isSome_map]
    exact h1

/-- From C on pad (0, 0), the row up-right with its first triangle C major (C, G right, E up-right): C, Em, E,
    A♭m, A♭, Cm, C, … the P and L cycle taken L first; to the right with C major first, L and R up the fifths. -/
theorem tonnetz_rows_from_C :
    (List.range 7).map (rowTriad (0, 0) (1, 0) (turn (1, 0))) =
      [(0, true), (4, false), (4, true), (8, false), (8, true), (0, false), (0, true)].map some ∧
    (List.range 5).map (rowTriad (0, 0) (1, -1) (unturn (1, -1))) =
      [(0, true), (4, false), (7, true), (11, false), (2, true)].map some := by
  decide

end Pads
