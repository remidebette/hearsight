import MusicSpec.LoopShape

/-!
# Loops as lists of chords: slots, the cycle of a section, the loop while it plays

`LoopShape.lean` is about four roots, one per slot. Music gives chords of any lengths: C for four
beats, G for two, F for two. This file is the spec of what `hearsight/loop_shape.py` does with such
lists, on chords `(root, beats)` with at least one beat each:

  slots      the roots heard in each of four equal parts of the loop (none when its length does not
             split in four)
  cycle      the shortest cycle that repeats to make a section (a section that starts within a chord
             ends within it too)
  shapeOf    the loop's kind, roles and resting slots from one cycle, read from the chord that puts
             the fewest chords two to a slot
  segments   the chords heard so far, from the root shown on each beat
  repeating  how many chords the loop being played has, once the last ones repeat the ones before
  heldChords a cycle with stretches where no chord is shown: each joins the chord before it, one at
             the start the cycle's last chord (`shapeHeld`: the shape of such a cycle)

Method: these are programs on lists, not finite tables, so they are tied to the Python by comparing
answers (`tables`, scripts/spec_test.py): on every list of up to four chords over four roots and
four lengths, on every sequence of up to eight beats over two roots and no chord, and on a few
thousand longer ones drawn by a fixed rule. That is a comparison on many inputs, not on all of
them.

What is proved here, for lists of any length: on four one-beat chords `shapeOf` is `loopKind`
(`shapeOf_four`), so the theorems of `LoopShape.lean` hold for it there; and everything is the same
in every key: the chords heard and the loop found while it plays (`segments_transposes`,
`repeating_transposes`), the slots (`slots_transposes`), the chord the loop is read from and its
whole shape (`shapeOf_transposes`, `kind_in_every_key`), and a cycle held through its silences and its
shape (`heldChords_transposes`, `shapeHeld_transposes`); a cycle with no silence is held as it is
(`heldChords_no_silence`). Not proved: anything about `cycle`, and
that the shape is the same read from another chord or backwards when the chords have uneven
lengths (the property test samples it).
-/

abbrev Chords := List (PC × Nat)

/-! ## Slots -/

/-- Neighbours that are equal, kept once. -/
def dedup : List PC → List PC
  | a :: b :: rest => if a = b then dedup (b :: rest) else a :: dedup (b :: rest)
  | l => l

/-- Each chord with the beat it starts on and the beat it ends before. -/
def spans (chords : Chords) : List (PC × Nat × Nat) :=
  (chords.foldl (fun (acc : List (PC × Nat × Nat) × Nat) c => ((c.1, acc.2, acc.2 + c.2) :: acc.1, acc.2 + c.2))
    ([], 0)).1.reverse

/-- The roots heard in each of `n` equal parts of one cycle, in order, a root that goes on counted
    once; none when there is no chord or the length does not split in `n`. -/
def slots (chords : Chords) (n : Nat := 4) : Option (List (List PC)) :=
  let total := (chords.map (·.2)).foldl (· + ·) 0
  if chords.isEmpty || total == 0 || total % n != 0 then none
  else
    let size := total / n
    some ((List.range n).map fun k =>
      dedup (((spans chords).filter fun (_, s, e) => s / size ≤ k && k ≤ (e - 1) / size).map (·.1)))

/-! ## The cycle of a section -/

/-- Chords of the same root in a row, as one chord. -/
def merge (chords : Chords) : Chords :=
  (chords.foldl (fun (acc : Chords) c => match acc with
    | (r, b) :: rest => if r = c.1 then (r, b + c.2) :: rest else c :: acc
    | [] => [c]) []).reverse

/-- The list is its first `p` chords, repeated. -/
def periodic (l : Chords) (p : Nat) : Bool :=
  l.length % p == 0 && (List.range l.length).all fun i => l[i]? == l[i % p]?

/-- The shortest cycle that repeats to make `chords`; the whole of it if none repeats. A section that
    starts within a chord ends within it: its two ends are then one chord of the cycle, split as
    the section splits it. -/
def cycle (chords : Chords) : Chords :=
  let m := merge chords
  let n := m.length
  match (List.range' 1 (n - 1)).find? (periodic m) with
  | some p => m.take p
  | none =>
    match m.head?, m.getLast? with
    | some (root, first), some (root', last) =>
      if n > 2 && root == root' then
        let joined := (root, last + first) :: (m.drop 1).dropLast
        match (List.range' 1 (n - 2)).find? (periodic joined) with
        | some p => (root, first) :: (joined.take p).drop 1 ++ [(root, last)]
        | none => m
      else m
    | _, _ => m

/-! ## The shape of a loop of chords of any lengths -/

/-- The loop read from its `k`-th chord. -/
def rotate (chords : Chords) (k : Nat) : Chords := chords.drop k ++ chords.take k

/-- How many slots hold two chords or more, and the most chords in one slot. -/
def doubles (s : List (List PC)) : Nat × Nat :=
  ((s.filter (·.length > 1)).length, (s.map List.length).foldl max 0)

/-- The better of the reading kept so far and the loop read from its `k`-th chord: the one with fewer
    slots holding two chords, then with fewer chords in its fullest slot; the one kept wins a tie. -/
def better (chords : Chords) (best : Option ((Nat × Nat) × List (List PC))) (k : Nat) :
    Option ((Nat × Nat) × List (List PC)) :=
  match slots (rotate chords k), best with
  | none, _ => best
  | some s, none => some (doubles s, s)
  | some s, some (d, t) =>
    if (doubles s).1 < d.1 || ((doubles s).1 == d.1 && (doubles s).2 < d.2) then some (doubles s, s) else some (d, t)

/-- The slots of the loop read from the chord that puts the fewest chords two to a slot: the first
    chord, then the last, the one before it, and so on, the earlier in that order winning a tie. -/
def bestSlots (chords : Chords) : Option ((Nat × Nat) × List (List PC)) :=
  (0 :: (List.range (chords.length - 1)).map (chords.length - 1 - ·)).foldl (better chords) none

structure Shape where
  kind : LoopKind
  roles : List Role
  slots : List (List PC)
  anchors : List Nat
  closed : Bool

/-- The root a slot is left by, and the root it is entered by (none for a slot that holds nothing). -/
def leaves (s : List (List PC)) (i : Nat) : Option PC := (s[i]?.getD []).getLast?
def enters (s : List (List PC)) (i : Nat) : Option PC := (s[i]?.getD []).head?

/-- The move from one root to the next is strong; a root that is missing makes no move. -/
def strongMove : Option PC → Option PC → Bool
  | some a, some b => strong a b
  | _, _ => false

/-- All the roots are the same one (or there is none). -/
def oneRoot : List PC → Bool
  | [] => true
  | r :: rest => rest.all (· == r)

/-- The shape from the slots chosen and their count of doubles `d`; none for one root only, or for
    more chords than four slots hold (two chords in more than one slot, three in one). -/
def shapeFrom (d : Nat × Nat) (s : List (List PC)) : Option Shape :=
  if oneRoot s.flatten || d.1 > 1 || d.2 > 2 then none
  else
    let m (i : Nat) : Bool := strongMove (leaves s i) (enters s ((i + 1) % 4))
    let rs := roles (m 0) (m 1) (m 2) (m 3)
    some { kind := kind (m 0) (m 1) (m 2) (m 3), roles := rs, slots := s, anchors := anchors rs,
           closed := enters s 0 == leaves s 3 }

/-- The shape of one cycle, or none: no chord, a length that does not split in four, one root only,
    or more chords than four slots hold. -/
def shapeOf (chords : Chords) : Option Shape :=
  (bestSlots (chords.filter (·.2 > 0))).bind fun (d, s) => shapeFrom d s

/-! ## The loop while it plays -/

/-- A chord heard: its root, the index of its first beat, its beats. -/
abbrev Segment := PC × Nat × Nat

/-- One more beat: the chords heard (the newest first) and the index of the beat to come. The same
    root, or no chord, makes the newest chord a beat longer; another root starts a chord. -/
def hear (acc : List Segment × Nat) (r : Option PC) : List Segment × Nat :=
  match r, acc.1 with
  | none, (root, start, beats) :: rest => ((root, start, beats + 1) :: rest, acc.2 + 1)
  | none, [] => ([], acc.2 + 1)
  | some x, (root, start, beats) :: rest =>
    if x = root then ((root, start, beats + 1) :: rest, acc.2 + 1)
    else ((x, acc.2, 1) :: (root, start, beats) :: rest, acc.2 + 1)
  | some x, [] => ([(x, acc.2, 1)], acc.2 + 1)

/-- The chords heard so far, from the root shown on each beat (oldest first, none for no chord;
    `first` is the index of the first beat). A beat with no chord joins the chord before it. The
    last chord is left out: it may not be over. -/
def segments (roots : List (Option PC)) (first : Nat := 0) : List Segment :=
  ((roots.foldl hear ([], first)).1.drop 1).reverse

/-- The last `p` chords repeat the `p` before them: the same roots, each as long as the first time
    within a beat or a quarter of its length. -/
def repeats (segs : List Segment) (p : Nat) : Bool :=
  2 * p ≤ segs.length &&
    (((segs.drop (segs.length - 2 * p)).take p).zip (segs.drop (segs.length - p))).all fun (x, y) =>
      x.1 == y.1 && 4 * (if x.2.2 ≤ y.2.2 then y.2.2 - x.2.2 else x.2.2 - y.2.2) ≤ max 4 y.2.2

/-- How many chords the loop being played has: the first `p` of `periods` whose last `p` chords
    repeat the `p` before them, or none. -/
def repeating (segs : List Segment) (periods : List Nat := [2, 3, 4, 5, 6, 7, 8]) : Option Nat :=
  periods.find? (repeats segs)

/-! ## Worked examples

One case of each program, checked by the kernel: the functions do say something, and say this. -/

/-- C for four beats, G for two, F for two: the held C fills two slots. -/
theorem held_chord_fills_two_slots : slots [(0, 4), (7, 2), (5, 2)] = some [[0], [0], [7], [5]] := by
  decide +kernel
/-- Nine beats do not split in four. -/
theorem nine_beats_have_no_slots : slots [(0, 4), (7, 2), (5, 3)] = none := by decide +kernel
/-- C G Am F played twice is the cycle C G Am F. -/
theorem cycle_of_two_passes :
    cycle [(0, 4), (7, 4), (9, 4), (5, 4), (0, 4), (7, 4), (9, 4), (5, 4)]
      = [(0, 4), (7, 4), (9, 4), (5, 4)] := by decide +kernel
/-- The same loop heard from the middle of its C, twice: the cycle keeps the C split as the section
    splits it. -/
theorem cycle_from_within_a_chord :
    cycle [(0, 2), (7, 4), (9, 4), (5, 4), (0, 4), (7, 4), (9, 4), (5, 4), (0, 2)]
      = [(0, 2), (7, 4), (9, 4), (5, 4), (0, 2)] := by decide +kernel
/-- C G Am F, four beats each, is a Cascade that rests on Am (slot 3). -/
theorem pop_loop_is_a_cascade :
    (shapeOf [(0, 4), (7, 4), (9, 4), (5, 4)]).map (fun s => (s.kind, s.anchors))
      = some (.cascade, [3]) := by decide +kernel
/-- Read from the middle of its C, the loop has the same kind: the reading starts on the G. -/
theorem shape_from_within_a_chord :
    (shapeOf [(0, 2), (7, 4), (9, 4), (5, 4), (0, 2)]).map (·.kind) = some .cascade := by
  decide +kernel
/-- Two chords heard twice, then a third begun: the loop being played has two chords. -/
theorem two_chord_loop_is_found :
    repeating (segments [some 0, some 0, some 7, some 7, some 0, some 0, some 7, some 7, some 5])
      = some 2 := by decide +kernel
/-- Heard once only, a loop is not found yet. -/
theorem one_pass_is_no_loop :
    repeating (segments [some 0, some 0, some 7, some 7, some 5]) = none := by decide +kernel
/-- The chord still playing is not counted, and a beat with no chord joins the chord before it. -/
theorem last_chord_is_left_out :
    segments [some 0, none, some 7, some 7, some 5] = [(0, 0, 2), (7, 2, 2)] := by decide +kernel

/-! ## On four one-beat chords, the shape is `loopKind` -/

theorem bestSlots_four (a b c d : PC) :
    bestSlots [(a, 1), (b, 1), (c, 1), (d, 1)] = some ((0, 1), [[a], [b], [c], [d]]) := by
  simp [bestSlots, better, rotate, slots, spans, dedup, doubles, List.range, List.range.loop]

/-- Four slots hold one root only exactly when the four roots are the same. -/
theorem oneRoot_iff_same4 : ∀ a b c d : PC, oneRoot [a, b, c, d] = same4 a b c d := by
  intro a b c d
  apply Bool.eq_iff_iff.mpr
  simp only [oneRoot, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true, beq_iff_eq, same4_iff]
  constructor
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩

/-- Four chords of one beat each have the kind `LoopShape.lean` proves things about, so those
    theorems hold for `shapeOf` on such loops. -/
theorem shapeOf_four (a b c d : PC) :
    (shapeOf [(a, 1), (b, 1), (c, 1), (d, 1)]).map (·.kind) = loopKind a b c d := by
  have known : ([(a, 1), (b, 1), (c, 1), (d, 1)] : Chords).filter (·.2 > 0) = [(a, 1), (b, 1), (c, 1), (d, 1)] := by
    simp
  have one := oneRoot_iff_same4 a b c d
  rw [shapeOf, known, bestSlots_four]
  simp only [Option.bind_some, shapeFrom, loopKind]
  cases h : same4 a b c d <;> simp_all [leaves, enters, strongMove]

/-! ## In every key

Moving every chord up by the same distance changes nothing but the names: the same chords are heard,
the same loop is found, the same roots fall in the same slots. -/

/-- A list of chords, `n` higher: each chord moved by `Clock.shiftRoot`. -/
def up (n : PC) (chords : Chords) : Chords := chords.map (Clock.shiftRoot n)

/-- A chord heard, `n` higher (`Clock.shiftRoot`). -/
def Segment.up (n : PC) (s : Segment) : Segment := Clock.shiftRoot n s

/-- `Clock.add_left_inj` on 12 notes. -/
theorem add_right_iff : ∀ n a b : PC, (a + n = b + n) ↔ a = b := Clock.add_left_inj

theorem repeats_transposes (n : PC) (segs : List Segment) (p : Nat) :
    repeats (segs.map (Segment.up n)) p = repeats segs p := by
  simp [repeats, ← List.map_drop, ← List.map_take, List.zip_map, List.all_map, Segment.up, shift_beq,
    Function.comp_def]
  rfl

/-- The loop being played has as many chords in every key. -/
theorem repeating_transposes (n : PC) (segs : List Segment) (periods : List Nat) :
    repeating (segs.map (Segment.up n)) periods = repeating segs periods := by
  have h : repeats (segs.map (Segment.up n)) = repeats segs := funext (repeats_transposes n segs)
  simp [repeating, h]

theorem hear_transposes (n : PC) (acc : List Segment × Nat) (r : Option PC) :
    hear (acc.1.map (Segment.up n), acc.2) (r.map (· + n))
      = ((hear acc r).1.map (Segment.up n), (hear acc r).2) := by
  obtain ⟨l, i⟩ := acc
  cases r with
  | none => cases l <;> simp [hear, Segment.up]
  | some x =>
    cases l with
    | nil => simp [hear, Segment.up]
    | cons s rest =>
      obtain ⟨root, start, beats⟩ := s
      simp only [hear, Option.map_some, List.map_cons, Segment.up, Clock.shiftRoot_eq, add_right_iff]
      split <;> simp [Segment.up]

/-- The same chords are heard in every key, on the same beats. -/
theorem segments_transposes (n : PC) (roots : List (Option PC)) (first : Nat) :
    segments (roots.map (Option.map (· + n))) first = (segments roots first).map (Segment.up n) := by
  have key : ∀ (roots : List (Option PC)) (acc : List Segment × Nat),
      (roots.map (Option.map (· + n))).foldl hear (acc.1.map (Segment.up n), acc.2)
        = (((roots.foldl hear acc).1).map (Segment.up n), (roots.foldl hear acc).2) := by
    intro roots
    induction roots with
    | nil => intro acc; rfl
    | cons r rest ih =>
      intro acc
      simp only [List.map_cons, List.foldl_cons]
      rw [hear_transposes]
      exact ih (hear acc r)
  have h := key roots ([], first)
  simp only [List.map_nil] at h
  simp [segments, h, List.map_reverse]

theorem dedup_transposes (n : PC) : ∀ l : List PC, dedup (l.map (· + n)) = (dedup l).map (· + n)
  | [] => rfl
  | [_] => rfl
  | a :: b :: rest => by
    have ih := dedup_transposes n (b :: rest)
    simp only [List.map_cons] at ih ⊢
    simp only [dedup, add_right_iff]
    split <;> simp [ih]

theorem spans_transposes (n : PC) (chords : Chords) :
    spans (up n chords) = (spans chords).map fun s => (s.1 + n, s.2) := by
  have key : ∀ (chords : Chords) (acc : List (PC × Nat × Nat) × Nat),
      (up n chords).foldl (fun (acc : List (PC × Nat × Nat) × Nat) c => ((c.1, acc.2, acc.2 + c.2) :: acc.1, acc.2 + c.2))
          (acc.1.map (fun s => (s.1 + n, s.2)), acc.2)
        = (((chords.foldl (fun (acc : List (PC × Nat × Nat) × Nat) c => ((c.1, acc.2, acc.2 + c.2) :: acc.1, acc.2 + c.2)) acc).1).map
            (fun s => (s.1 + n, s.2)),
           (chords.foldl (fun (acc : List (PC × Nat × Nat) × Nat) c => ((c.1, acc.2, acc.2 + c.2) :: acc.1, acc.2 + c.2)) acc).2) := by
    intro chords
    induction chords with
    | nil => intro acc; rfl
    | cons c rest ih =>
      intro acc
      simp only [up, List.map_cons, List.foldl_cons] at ih ⊢
      exact ih ((c.1, acc.2, acc.2 + c.2) :: acc.1, acc.2 + c.2)
  have h := key chords ([], 0)
  simp only [List.map_nil] at h
  simp [spans, h, List.map_reverse]

/-- The same roots fall in the same slots in every key. -/
theorem slots_transposes (n : PC) (chords : Chords) (k : Nat) :
    slots (up n chords) k = (slots chords k).map fun s => s.map fun slot => slot.map (· + n) := by
  have beats : (up n chords).map (·.2) = chords.map (·.2) := by simp [up, List.map_map, Function.comp_def]
  have empty : (up n chords).isEmpty = chords.isEmpty := by cases chords <;> simp [up]
  simp only [slots, beats, empty, spans_transposes]
  split
  · rfl
  · simp [List.filter_map, Function.comp_def, List.map_map]
    intro a _
    rw [← dedup_transposes, List.map_map]
    rfl

/-- Slots, `n` higher. -/
def slotsUp (n : PC) (s : List (List PC)) : List (List PC) := s.map fun slot => slot.map (· + n)

/-- A reading of the loop, `n` higher. -/
def readingUp (n : PC) (b : (Nat × Nat) × List (List PC)) : (Nat × Nat) × List (List PC) := (b.1, slotsUp n b.2)

theorem rotate_transposes (n : PC) (chords : Chords) (k : Nat) : rotate (up n chords) k = up n (rotate chords k) := by
  simp [rotate, up, List.map_drop, List.map_take]

theorem doubles_transposes (n : PC) (s : List (List PC)) : doubles (slotsUp n s) = doubles s := by
  simp [doubles, slotsUp, List.filter_map, List.map_map, Function.comp_def]

theorem better_transposes (n : PC) (chords : Chords) (best : Option ((Nat × Nat) × List (List PC))) (k : Nat) :
    better (up n chords) (best.map (readingUp n)) k = (better chords best k).map (readingUp n) := by
  simp only [better, rotate_transposes, slots_transposes]
  cases slots (rotate chords k) with
  | none => rfl
  | some s =>
    have h := doubles_transposes n s
    simp only [slotsUp] at h
    cases best with
    | none => simp [readingUp, slotsUp, h]
    | some b =>
      obtain ⟨d, t⟩ := b
      simp only [Option.map_some, readingUp, h]
      split <;> simp [readingUp, slotsUp]

/-- The loop is read from the same chord in every key. -/
theorem bestSlots_transposes (n : PC) (chords : Chords) :
    bestSlots (up n chords) = (bestSlots chords).map (readingUp n) := by
  have len : (up n chords).length = chords.length := by simp [up]
  have key : ∀ (starts : List Nat) (best : Option ((Nat × Nat) × List (List PC))),
      starts.foldl (better (up n chords)) (best.map (readingUp n))
        = (starts.foldl (better chords) best).map (readingUp n) := by
    intro starts
    induction starts with
    | nil => intro best; rfl
    | cons k rest ih =>
      intro best
      simp only [List.foldl_cons]
      rw [better_transposes]
      exact ih _
  have h := key (0 :: (List.range (chords.length - 1)).map (chords.length - 1 - ·)) none
  simp only [Option.map_none] at h
  simp only [bestSlots, len, h]

theorem oneRoot_transposes (n : PC) : ∀ l : List PC, oneRoot (l.map (· + n)) = oneRoot l
  | [] => rfl
  | r :: rest => by simp [oneRoot, List.all_map, shift_beq, Function.comp_def]

theorem leaves_transposes (n : PC) (s : List (List PC)) (i : Nat) :
    leaves (slotsUp n s) i = (leaves s i).map (· + n) := by
  simp only [leaves, slotsUp, List.getElem?_map]
  cases s[i]? <;> simp [List.getLast?_map]

theorem enters_transposes (n : PC) (s : List (List PC)) (i : Nat) :
    enters (slotsUp n s) i = (enters s i).map (· + n) := by
  simp only [enters, slotsUp, List.getElem?_map]
  cases s[i]? <;> simp [List.head?_map]

theorem strongMove_transposes (n : PC) (a b : Option PC) :
    strongMove (a.map (· + n)) (b.map (· + n)) = strongMove a b := by
  cases a <;> cases b <;> simp [strongMove, strong_transposes]

theorem same_root_transposes (n : PC) (a b : Option PC) : (a.map (· + n) == b.map (· + n)) = (a == b) := by
  cases a <;> cases b <;> simp [shift_beq]

/-- A shape, `n` higher: the same kind, roles and resting slots, on other roots. -/
def Shape.up (n : PC) (sh : Shape) : Shape := { sh with slots := slotsUp n sh.slots }

theorem shapeFrom_transposes (n : PC) (d : Nat × Nat) (s : List (List PC)) :
    shapeFrom d (slotsUp n s) = (shapeFrom d s).map (Shape.up n) := by
  have flat : (slotsUp n s).flatten = s.flatten.map (· + n) := by simp [slotsUp, List.map_flatten]
  simp only [shapeFrom, flat, oneRoot_transposes, leaves_transposes, enters_transposes, strongMove_transposes,
    same_root_transposes]
  split <;> simp [Shape.up]

/-- The shape of a loop is the same in every key, whatever the lengths of its chords: the same kind,
    the same roles, the same resting slots, the same reading, on roots `n` higher. -/
theorem shapeOf_transposes (n : PC) (chords : Chords) :
    shapeOf (up n chords) = (shapeOf chords).map (Shape.up n) := by
  have known : (up n chords).filter (·.2 > 0) = up n (chords.filter (·.2 > 0)) := by
    unfold up; rw [List.filter_map]; rfl
  rw [shapeOf, known, bestSlots_transposes, shapeOf]
  cases bestSlots (chords.filter (·.2 > 0)) with
  | none => rfl
  | some b => simp [readingUp, shapeFrom_transposes]

/-- Its kind is the same in every key: C G Am F and D A Bm G, with chords of any lengths. -/
theorem kind_in_every_key (n : PC) (chords : Chords) :
    (shapeOf (up n chords)).map (·.kind) = (shapeOf chords).map (·.kind) := by
  rw [shapeOf_transposes]
  cases shapeOf chords <;> simp [Shape.up]

/-! ## Stretches of no chord

A cycle as the live modes see it can hold stretches where no chord is shown (a root of none): the
chord before still sounds, so the stretch joins it (`heldChords`, the Python's `loop_shape.held`),
as `segments` joins a beat with no chord. The cycle is a circle, so a stretch at its start is the
end of its last chord, kept first as a chord of its own. -/

/-- A cycle as stretches: a root, or none where no chord is shown, and its beats. -/
abbrev Stretches := List (Option PC × Nat)

/-- The last root shown in the stretches; none when no chord is shown at all. -/
def lastRoot (l : Stretches) : Option PC := (l.filterMap (·.1)).getLast?

/-- One more stretch, on the chords so far (the newest first): a stretch with no chord makes the
    newest chord longer; a root starts a chord, and so does a stretch with no chord before any root,
    as the chord `last` (the cycle's last, still sounding). -/
def holdOn (last : PC) (acc : Chords) (c : Option PC × Nat) : Chords :=
  match c.1, acc with
  | none, (r, b) :: rest => (r, b + c.2) :: rest
  | r, _ => (r.getD last, c.2) :: acc

/-- One cycle with its stretches of no chord joined to the chord before them: C for 2 beats, nothing
    for 2, G for 4 is C for 4 and G for 4; nothing for 2, C for 2, G for 4 is G for 2 (the end of
    the last G), C for 2, G for 4. Stretches of no beats are left out; nothing when no chord is
    shown at all. -/
def heldChords (l : Stretches) : Chords :=
  let timed := l.filter (·.2 > 0)
  match lastRoot timed with
  | none => []
  | some last => (timed.foldl (holdOn last) []).reverse

/-- The shape of a cycle with stretches of no chord (the Python's `loop_shape.shape` given such a
    cycle): the shape of its chords, held through the silence. -/
def shapeHeld (l : Stretches) : Option Shape := shapeOf (heldChords l)

/-- The two examples of `heldChords`: silence after a chord, and silence at the start of the cycle. -/
theorem silence_is_held :
    heldChords [(some 0, 2), (none, 2), (some 7, 4)] = [(0, 4), (7, 4)] ∧
      heldChords [(none, 2), (some 0, 2), (some 7, 4)] = [(7, 2), (0, 2), (7, 4)] := by decide

/-- Stretches, `n` higher. -/
def Stretches.up (n : PC) (l : Stretches) : Stretches := l.map fun c => (c.1.map (· + n), c.2)

theorem lastRoot_transposes (n : PC) (l : Stretches) :
    lastRoot (Stretches.up n l) = (lastRoot l).map (· + n) := by
  have h : (Stretches.up n l).filterMap (·.1) = (l.filterMap (·.1)).map (· + n) := by
    induction l with
    | nil => rfl
    | cons c rest ih =>
      obtain ⟨r, b⟩ := c
      cases r <;> simp_all [Stretches.up]
  simp only [lastRoot, h, List.getLast?_map]

theorem holdOn_transposes (n last : PC) (acc : Chords) (c : Option PC × Nat) :
    holdOn (last + n) (up n acc) (c.1.map (· + n), c.2) = up n (holdOn last acc c) := by
  obtain ⟨r, b⟩ := c
  cases r with
  | none => cases acc <;> simp [holdOn, up]
  | some x => cases acc <;> simp [holdOn, up]

/-- A cycle's chords, held through its silences, are the same in every key. -/
theorem heldChords_transposes (n : PC) (l : Stretches) :
    heldChords (Stretches.up n l) = up n (heldChords l) := by
  have timed : (Stretches.up n l).filter (·.2 > 0) = Stretches.up n (l.filter (·.2 > 0)) := by
    unfold Stretches.up; rw [List.filter_map]; rfl
  have key : ∀ (last : PC) (cs : Stretches) (acc : Chords),
      (Stretches.up n cs).foldl (holdOn (last + n)) (up n acc) = up n (cs.foldl (holdOn last) acc) := by
    intro last cs
    induction cs with
    | nil => intro acc; rfl
    | cons c rest ih =>
      intro acc
      simp only [Stretches.up, List.map_cons, List.foldl_cons] at ih ⊢
      rw [holdOn_transposes]
      exact ih _
  simp only [heldChords, timed, lastRoot_transposes]
  cases lastRoot (l.filter (·.2 > 0)) with
  | none => rfl
  | some last =>
    have h := key last (l.filter (·.2 > 0)) []
    simp only [up, List.map_nil] at h
    simp only [Option.map_some, h, up, List.map_reverse]

/-- A cycle with no silence, every chord at least a beat long, is left as it is. -/
theorem heldChords_no_silence (l : Chords) (h : l.all (·.2 > 0)) :
    heldChords (l.map fun c => (some c.1, c.2)) = l := by
  have timed : (l.map fun c => (some c.1, c.2)).filter (·.2 > 0) = l.map fun c => (some c.1, c.2) := by
    rw [List.filter_eq_self]
    intro c hc
    simp only [List.mem_map] at hc
    obtain ⟨d, hd, rfl⟩ := hc
    simp only [List.all_eq_true] at h
    exact h d hd
  have key : ∀ (last : PC) (cs : Chords) (acc : Chords),
      (cs.map fun c => (some c.1, c.2)).foldl (holdOn last) acc = cs.reverse ++ acc := by
    intro last cs
    induction cs with
    | nil => intro acc; rfl
    | cons c rest ih =>
      intro acc
      simp only [List.map_cons, List.foldl_cons, holdOn, Option.getD_some, ih, List.reverse_cons,
        List.append_assoc, List.singleton_append]
  simp only [heldChords, timed]
  cases hl : lastRoot (l.map fun c => (some c.1, c.2)) with
  | some last => simp only [key, List.append_nil, List.reverse_reverse]
  | none =>
    cases l with
    | nil => rfl
    | cons c rest => simp [lastRoot, List.filterMap_map, Function.comp_def] at hl

/-- The shape of a cycle with stretches of no chord is the same in every key. -/
theorem shapeHeld_transposes (n : PC) (l : Stretches) :
    shapeHeld (Stretches.up n l) = (shapeHeld l).map (Shape.up n) := by
  simp only [shapeHeld, heldChords_transposes, shapeOf_transposes]
