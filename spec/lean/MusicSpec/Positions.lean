import MusicSpec.Pitch

/-!
# Home, and the way out and back: a loop's chords against its home chord (Tagg)

The spec of `positions`, `shuttle` and `positions_line` in `hearsight/loop_shape.py`. The source is
Philip Tagg, *Everyday Tonality II* (2014): the chord positions inside a loop (pp. 414-415, Fig. 67,
and pp. 424-425) and the types of two-chord shuttle (pp. 371-400).

**Positions.** A loop is a cycle of chords, here their roots, one entry per chord (a chord held over
several entries in a row is one chord; lengths play no part). Given the home root:
- a chord on the home root is `home`;
- cut the cycle at its home chords: each stretch of other chords between two home chords (or from
  the home chord round to itself) is an excursion of `k` chords;
  - its first chord is `outgoing`, its last `incoming` (with `k = 1` the same chord: with home, a
    shuttle);
  - the chords between are `medial`; with `k = 2` the last chord is medial and incoming (Tagg's
    note to Fig. 67: in three-chord loops medial and incoming are usually the same chord).
- A chord at two places holds the positions of both (I V IV V: V outgoing and incoming).
- No home chord in the loop: no positions.

`excursion k j` gives the positions of the `j`-th chord (from 0) of an excursion of `k`, `walk` cuts
a list that starts on a home chord, and `positions` reads the cycle from its first home chord and
puts the answer back in the cycle's own order. Nothing here depends on the 12 notes: the roots are
of any type with a test of equality.

**Shuttles.** Two chords, one of them home, by the distance in half steps from the home root up to
the other root (`shuttleAt`, on 12 notes): 1 phrygian, 2 supertonic, 3 and 4 mediantal, 5 plagal, 7
quintal, 8 and 9 submediantal (8 with a minor home chord, the aeolian shuttle), 10 subtonic; the
tritone and 11 have no name. Read from the other chord the distance turns round, so the same two
chords are another shuttle: C home with F is plagal, F home with C quintal (`shuttle_from_other`).

Method. Proved for every list: one entry per chord (`positions_length`), no positions without the
home chord (`positions_without_home`), the same in every key and for any renaming of the roots that
keeps them apart (`positions_map`). Proved by `decide` on every cycle of 1 to 4 chords over four
roots (`Fin 4`) and of 5 chords over three of them, each of the four roots as home (583 cycles;
`smallCycles`): home exactly on the home root, the chord after a home chord (when not home) outgoing
and the chord before it incoming, every chord placed when home is in the loop, reading from another
chord rotates the positions with it, reversing the loop swaps outgoing and incoming once medial is
left out and keeps a chord that is medial alone medial alone, and a chord held one entry longer keeps
its positions. Backwards the medial does not always stay: C F G G backwards is C G G F, where G is
outgoing and F medial and incoming. Limit: those are checked cases, not proofs for every length; a
positions rule that broke only on six chords or more, or on five chords over four roots or more,
would not show here (the table compared with the Python, `positions.tsv`, has the cycles of 2 to 4
chords over five roots; `scripts/theory_props_test.py` checks the same properties in Python on every
cycle of 1 to 5 chords over five roots and of 6 over four). The worked loops of the book are examples.
-/

/-- A chord's place in a loop against its home chord (Tagg's terms). -/
inductive Position | home | outgoing | medial | incoming
  deriving DecidableEq, Repr

def Position.name : Position → String
  | .home => "home" | .outgoing => "outgoing" | .medial => "medial" | .incoming => "incoming"

/-- The positions of the chord at place `j` (from 0) of an excursion of `k` chords away from home:
    the first is outgoing, the last incoming, those between medial, and with two chords the second
    is medial and incoming. -/
def excursion (k j : Nat) : List Position :=
  (if j = 0 then [.outgoing] else []) ++
  (if 0 < j ∧ (j + 1 < k ∨ k = 2) then [.medial] else []) ++
  (if j + 1 = k then [.incoming] else [])

section
variable {α : Type} [DecidableEq α]

/-- Which chord of a stretch each entry holds, counted on from `i`, the entry before being `prev`:
    an entry with the root of the one before is the same chord, held. -/
def chordIndexFrom (prev : α) (i : Nat) : List α → List Nat
  | [] => []
  | x :: xs => let j := if x = prev then i else i + 1; j :: chordIndexFrom x j xs

/-- Which chord of a stretch each entry holds, from 0. -/
def chordIndex : List α → List Nat
  | [] => []
  | x :: xs => 0 :: chordIndexFrom x 0 xs

/-- The positions of each entry of an excursion (a stretch of chords between two home chords). -/
def stretch (s : List α) : List (List Position) :=
  let idx := chordIndex s
  idx.map (excursion (idx.getLast?.getD 0 + 1))

/-- The positions along a list that starts on a home chord: `acc` is the stretch since the last home
    chord, newest first. The stretch still open at the end leads back to the first home chord. -/
def walk (home : α) : List α → List α → List (List Position)
  | acc, [] => stretch acc.reverse
  | acc, x :: xs =>
    if x = home then stretch acc.reverse ++ [.home] :: walk home [] xs else walk home (x :: acc) xs

/-- The positions of each chord of a cycle against the home root, in the cycle's order: read from its
    first home chord; every entry empty when the home root is not in the loop. -/
def positions (cycle : List α) (home : α) : List (List Position) :=
  match cycle.findIdx? (· = home) with
  | none => cycle.map fun _ => []
  | some i => (walk home [] (cycle.rotateLeft i)).rotateRight i

end

/-! ## For every list -/

/-- Reading a list from another place keeps its length (Mathlib's `List.length_rotate`). -/
theorem length_rotateLeft {α : Type} (l : List α) (n : Nat) : (l.rotateLeft n).length = l.length := by
  simp only [List.rotateLeft]
  split
  · rfl
  · have : n % l.length < l.length := Nat.mod_lt _ (by omega)
    simp; omega

theorem length_rotateRight {α : Type} (l : List α) (n : Nat) : (l.rotateRight n).length = l.length := by
  simp only [List.rotateRight]
  split
  · rfl
  · simp

/-- Renaming the roots, then reading from another chord, is reading from it, then renaming (Mathlib's
    `List.map_rotate`). -/
theorem map_rotateLeft {α β : Type} (f : α → β) (l : List α) (n : Nat) :
    (l.map f).rotateLeft n = (l.rotateLeft n).map f := by
  simp only [List.rotateLeft, List.length_map]
  split <;> simp [List.map_drop, List.map_take]

section
variable {α : Type} [DecidableEq α]

theorem chordIndexFrom_length (prev : α) (i : Nat) (s : List α) : (chordIndexFrom prev i s).length = s.length := by
  induction s generalizing prev i with
  | nil => rfl
  | cons x xs ih => simp [chordIndexFrom, ih]

theorem stretch_length (s : List α) : (stretch s).length = s.length := by
  cases s with
  | nil => rfl
  | cons x xs => simp [stretch, chordIndex, chordIndexFrom_length]

theorem walk_length (home : α) (acc xs : List α) : (walk home acc xs).length = acc.length + xs.length := by
  induction xs generalizing acc with
  | nil => simp [walk, stretch_length]
  | cons x xs ih =>
    by_cases h : x = home
    · simp [walk, h, stretch_length, ih]; try omega
    · simp [walk, h, ih]; try omega

/-- One entry per chord. -/
theorem positions_length (cycle : List α) (home : α) : (positions cycle home).length = cycle.length := by
  unfold positions
  split
  · simp
  · simp [length_rotateRight, walk_length, length_rotateLeft]

/-- No home chord in the loop: no positions. -/
theorem positions_without_home (cycle : List α) (home : α) (h : home ∉ cycle) :
    positions cycle home = cycle.map fun _ => [] := by
  unfold positions
  split
  · rfl
  · rename_i i hi
    obtain ⟨hlt, heq, _⟩ := List.findIdx?_eq_some_iff_getElem.mp hi
    have e : cycle[i] = home := of_decide_eq_true heq
    exact absurd (e ▸ List.getElem_mem hlt) h

end

section
variable {α β : Type} [DecidableEq α] [DecidableEq β]

theorem chordIndexFrom_map (f : α → β) (inj : ∀ x y, f x = f y → x = y) (prev : α) (i : Nat) (s : List α) :
    chordIndexFrom (f prev) i (s.map f) = chordIndexFrom prev i s := by
  induction s generalizing prev i with
  | nil => rfl
  | cons x xs ih =>
    have e : (f x = f prev) ↔ (x = prev) := ⟨inj x prev, fun h => h ▸ rfl⟩
    simp [chordIndexFrom, e, ih]

theorem stretch_map (f : α → β) (inj : ∀ x y, f x = f y → x = y) (s : List α) : stretch (s.map f) = stretch s := by
  cases s with
  | nil => rfl
  | cons x xs => simp [stretch, chordIndex, chordIndexFrom_map f inj]

theorem walk_map (f : α → β) (inj : ∀ x y, f x = f y → x = y) (home : α) (acc xs : List α) :
    walk (f home) (acc.map f) (xs.map f) = walk home acc xs := by
  induction xs generalizing acc with
  | nil => simp [walk, ← List.map_reverse, stretch_map f inj]
  | cons x xs ih =>
    have e : (f x = f home) ↔ (x = home) := ⟨inj x home, fun h => h ▸ rfl⟩
    by_cases h : x = home
    · simp only [List.map_cons, walk, h, ite_true, ← List.map_reverse, stretch_map f inj]
      have := ih []
      simp only [List.map_nil] at this
      rw [this]
    · simp only [List.map_cons, walk, e, h, ite_false]
      have := ih (x :: acc)
      simp only [List.map_cons] at this
      exact this

/-- The same in every key, and for any renaming of the roots that keeps different roots apart: the
    positions see only which roots are equal. -/
theorem positions_map (f : α → β) (inj : ∀ x y, f x = f y → x = y) (cycle : List α) (home : α) :
    positions (cycle.map f) (f home) = positions cycle home := by
  have e : ∀ x, decide (f x = f home) = decide (x = home) := fun x => by
    simp only [decide_eq_decide]; exact ⟨inj x home, fun h => h ▸ rfl⟩
  have idx : (cycle.map f).findIdx? (· = f home) = cycle.findIdx? (· = home) := by
    rw [List.findIdx?_map]; congr 1; funext x; simp [Function.comp, e]
  unfold positions
  rw [idx]
  split
  · simp
  · rename_i i _
    rw [map_rotateLeft]
    have := walk_map f inj home [] (cycle.rotateLeft i)
    simp only [List.map_nil] at this
    rw [this]

end

/-- The same in every key: transposing every root and the home root keeps the positions. -/
theorem positions_transpose (cycle : List PC) (home t : PC) :
    positions (cycle.map (· + t)) (home + t) = positions cycle home :=
  positions_map (· + t) (fun x y h => (Clock.add_left_inj t x y).mp h) cycle home

/-! ## On every small cycle -/

/-- Every list of `n` roots of `Fin 4`. -/
def listsOf : Nat → List (List (Fin 4))
  | 0 => [[]]
  | n + 1 => (listsOf n).flatMap fun l => [0, 1, 2, 3].map fun x => (x : Fin 4) :: l

/-- Every list of `n` roots of `Fin 3`, as roots of `Fin 4`. -/
def listsOf3 : Nat → List (List (Fin 4))
  | 0 => [[]]
  | n + 1 => (listsOf3 n).flatMap fun l => [0, 1, 2].map fun x => (x : Fin 4) :: l

/-- Every cycle of 1 to 4 chords over four roots, and of 5 chords over three of them: 583 cycles. -/
def smallCycles : List (List (Fin 4)) := [1, 2, 3, 4].flatMap listsOf ++ listsOf3 5

/-- An entry's positions with outgoing and incoming swapped and medial left out, in the order
    `home, outgoing, incoming`. -/
def swapEnds (ps : List Position) : List Position :=
  [Position.home, .outgoing, .incoming].filter fun p =>
    ps.contains (match p with | .outgoing => .incoming | .incoming => .outgoing | q => q)

/-- An entry's positions with medial left out. -/
def ends (ps : List Position) : List Position := ps.filter (· ≠ .medial)

/-- Home exactly on the home root: an entry holds `home` exactly when its root is the home root, and
    then nothing else. -/
theorem home_exactly : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    ((positions c h).zip c).all (fun (p, x) => if x = h then p == [.home] else !p.contains .home) := by
  decide +kernel

/-- The chord right after a home chord, when it is not home, is outgoing; the chord right before a
    home chord, when it is not home, is incoming (round the cycle). -/
theorem out_after_home_in_before : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    (List.range c.length).all fun i =>
      let n := c.length; let p := positions c h; let j := (i + 1) % n
      (!(c[i]! = h ∧ c[j]! ≠ h) || p[j]!.contains .outgoing) &&
      (!(c[j]! = h ∧ c[i]! ≠ h) || p[i]!.contains .incoming) := by
  decide +kernel

/-- With the home chord in the loop, every chord has a position. -/
theorem every_chord_placed : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    !c.contains h || (positions c h).all (· ≠ []) := by
  decide +kernel

/-- Read from another chord, the positions turn with the loop: each chord keeps its own. -/
theorem positions_rotate : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    (List.range c.length).all fun r => positions (c.rotateLeft r) h = (positions c h).rotateLeft r := by
  decide +kernel

/-- Backwards, the way out is the way back: reversing the loop swaps outgoing and incoming (Tagg,
    pp. 426 and 440-441). -/
theorem positions_reverse : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    (positions c.reverse h).map ends = (positions c h).reverse.map swapEnds := by
  decide +kernel

/-- Backwards, a chord that is medial alone stays medial alone. (A chord medial and incoming, the
    second of two chords away from home, becomes the outgoing one: the medial goes with the second
    chord of two.) -/
theorem positions_reverse_medial : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    (positions c.reverse h).map (· == [.medial]) = (positions c h).reverse.map (· == [.medial]) := by
  decide +kernel

/-- A chord held one entry longer is the same chord: the entry repeated keeps its positions, and the
    others keep theirs. -/
theorem held_chord : ∀ c ∈ smallCycles, ∀ h : Fin 4,
    (List.range c.length).all fun i =>
      positions (c.take (i + 1) ++ c.drop i) h =
        (positions c h).take (i + 1) ++ (positions c h).drop i := by
  decide +kernel

/-! ## The loops of the book, in C (C = 0) -/

/-- I-vi-ii-V (C Am Dm G): vi outgoing, ii medial, V incoming (p. 424). I-vi-IV-V the same with IV
    medial (p. 415). -/
theorem vamps :
    positions [0, 9, 2, 7] (0 : PC) = [[.home], [.outgoing], [.medial], [.incoming]] ∧
    positions [0, 9, 5, 7] (0 : PC) = [[.home], [.outgoing], [.medial], [.incoming]] := by decide

/-- The four loops of I, IV and V (pp. 424-425): in I-IV-V-V, IV outgoing and V medial and incoming;
    in I-V-IV-IV the other way round; in I-V-IV-V, V outgoing and incoming and IV medial; in
    I-IV-V-IV, IV outgoing and incoming and V medial. -/
theorem three_chord_loops :
    positions [0, 5, 7, 7] (0 : PC) = [[.home], [.outgoing], [.medial, .incoming], [.medial, .incoming]] ∧
    positions [0, 7, 5, 5] (0 : PC) = [[.home], [.outgoing], [.medial, .incoming], [.medial, .incoming]] ∧
    positions [0, 7, 5, 7] (0 : PC) = [[.home], [.outgoing], [.medial], [.incoming]] ∧
    positions [0, 5, 7, 5] (0 : PC) = [[.home], [.outgoing], [.medial], [.incoming]] := by decide

/-- I-IV-♭III-I (C F E♭ C): ♭III is incoming, as Tagg has it (p. 448, note 41), and by the rule
    medial too; the two C are one home chord. The same chords read with F as home (V-I-♭VII in F):
    C outgoing, E♭ medial and incoming. -/
theorem flat_three_incoming :
    positions [0, 5, 3, 0] (0 : PC) = [[.home], [.outgoing], [.medial, .incoming], [.home]] ∧
    positions [0, 5, 3, 0] (5 : PC) = [[.medial, .incoming], [.home], [.outgoing], [.medial, .incoming]] := by decide

/-- No home chord: Am F C G read with home D has no positions. -/
theorem no_home_example : positions [9, 5, 0, 7] (2 : PC) = [[], [], [], []] := by decide

/-! ## Shuttles -/

/-- Tagg's types of two-chord shuttle (pp. 371-400). -/
inductive Shuttle | phrygian | supertonic | mediantal | plagal | quintal | submediantal | aeolian | subtonic
  deriving DecidableEq, Repr

def Shuttle.name : Shuttle → String
  | .phrygian => "phrygian" | .supertonic => "supertonic" | .mediantal => "mediantal" | .plagal => "plagal"
  | .quintal => "quintal" | .submediantal => "submediantal" | .aeolian => "aeolian" | .subtonic => "subtonic"

/-- On 12 notes: the type of a shuttle by the distance in half steps from the home root up to the
    other root; `minor` when the home chord is minor (8 is then the aeolian shuttle). None for no
    move, the tritone and 11, which Tagg does not name. -/
def shuttleAt (d : PC) (minor : Bool) : Option Shuttle :=
  match d.val with
  | 1 => some .phrygian
  | 2 => some .supertonic
  | 3 | 4 => some .mediantal
  | 5 => some .plagal
  | 7 => some .quintal
  | 8 => some (if minor then .aeolian else .submediantal)
  | 9 => some .submediantal
  | 10 => some .subtonic
  | _ => none

/-- The shuttle between the home chord and another, by their roots. -/
def shuttle (home other : PC) (minor : Bool) : Option Shuttle := shuttleAt (other - home) minor

/-- The same in every key. -/
theorem shuttle_transposes (home other t : PC) (minor : Bool) :
    shuttle (home + t) (other + t) minor = shuttle home other minor := by
  simp only [shuttle, Clock.add_sub_add_right_eq_sub]

/-- Two different roots always make a shuttle with a name or one of the two Tagg does not name (the
    tritone, 11 half steps up); the same root makes none. -/
theorem shuttle_unnamed : ∀ home other : PC, ∀ minor : Bool,
    shuttle home other minor = none ↔ (other - home).val ∈ [0, 6, 11] := by decide

/-- The other chord as home: C home with F is a plagal shuttle, F home with C a quintal one; and in
    general a supertonic shuttle read from the other chord is subtonic, a submediantal one from a
    major home chord (9 half steps) mediantal, and back. -/
theorem shuttle_from_other : ∀ home other : PC,
    (shuttle home other false = some .plagal ↔ shuttle other home false = some .quintal) ∧
    (shuttle home other false = some .supertonic ↔ shuttle other home false = some .subtonic) ∧
    ((other - home).val = 9 → shuttle other home false = some .mediantal) := by decide

/-- The worked pairs: C with F plagal, F with C quintal; A minor with F aeolian, C with A minor
    submediantal. -/
theorem shuttle_examples :
    shuttle 0 5 false = some .plagal ∧ shuttle 5 0 false = some .quintal ∧
    shuttle 9 5 true = some .aeolian ∧ shuttle 0 9 false = some .submediantal := by decide
