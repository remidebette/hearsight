import MusicSpec.LoopShape

/-!
# Four chords in another order, and where a loop rests

Two questions about a loop of four roots, one per slot (`LoopShape.lean`).

**What can putting the four chords in another order do?** The 24 orders are three loops, each read
from its four chords, forwards and backwards (`orders_are_the_24`, `readings_keep_kind`): with the
first chord kept first, a b c d, a b d c and a c b d. Four chords can be paired up in three ways
(a–b with c–d, a–c with b–d, a–d with b–c), and each pairing holds 0, 1 or 2 strong moves. A loop
makes neighbours of two pairings and leaves the third as its opposite chords (slots 1 and 3, slots
2 and 4), and its kind is decided by the two numbers it uses (`kindOfPairings`, `three_loops`).
Example, C F G Am: C–F with G–Am holds 2 strong moves, C–G with F–Am holds 1, C–Am with F–G holds
1. C F G Am leaves out the second pairing: 2 and 1, a Cascade. C G F Am leaves out the first: 1 and
1, a Disc.

**Where does the loop rest?** In the slots that hold a destination (`anchors`). Reading the loop
one chord later moves every role, and so every resting slot, one slot earlier, and keeps the kind
(`roles_rotation`, `rests_one_slot_earlier`, `loopKind_rotates`). So the kind belongs to the loop,
and the resting slot to the loop and the chord it is read from: a Cascade or a Disc rests once, in
each of the four slots from one of its chords (`balanced_rests_in_each_slot`). The key plays no
part: roles and resting slots are the same in every key (`loopRoles_transposes`), and the home
chord of a key can take each of the four roles (`home_chord_takes_every_role`).

What depends on the 12 notes: only the last section (four different roots fall in 8 of the 10
cases three numbers from 0 to 2 allow). The rule of the pairings does not: `three_orders_of` is
stated for any notes and any way of calling a move strong that is the same in both directions.

In Mathlib's words: a pairing is a perfect matching of the complete graph on the four chords
(`SimpleGraph.IsPerfectMatching`), an order is an `Equiv.Perm (Fin 4)`, and the eight readings of a
loop are the `DihedralGroup 4` inside it, of index 3.
-/

/-! ## The three pairings, and the kind from two of them -/

/-- How many of the two moves a–b and c–d are strong (0, 1 or 2), for any notes and any way `s` of
    calling a move strong. -/
def pairingOf {α : Type} (s : α → α → Bool) (a b c d : α) : Nat := (s a b).toNat + (s c d).toNat

/-- A loop's kind from the strong moves in its two pairings of neighbours: slots 1–2 with 3–4, and
    slots 2–3 with 4–1. -/
def kindOfPairings (p q : Nat) : LoopKind :=
  if p + q = 4 then .allConnectors
  else if p + q = 3 then .cascade
  else if p = 1 ∧ q = 1 then .disc
  else if p + q = 2 then .signpostDestination
  else .islands

/-- The kind sees the four moves only through those two numbers. -/
theorem kind_from_pairings : ∀ m0 m1 m2 m3 : Bool,
    kind m0 m1 m2 m3 = kindOfPairings (m0.toNat + m2.toNat) (m1.toNat + m3.toNat) := by decide

/-- For any notes, and any way of calling a move strong that is the same in both directions: the
    loops a b c d, a b d c and a c b d each use two of the three pairings. -/
theorem three_orders_of {α : Type} (s : α → α → Bool) (sym : ∀ x y, s x y = s y x) (a b c d : α) :
    kind (s a b) (s b c) (s c d) (s d a)
        = kindOfPairings (pairingOf s a b c d) (pairingOf s a d b c) ∧
      kind (s a b) (s b d) (s d c) (s c a)
        = kindOfPairings (pairingOf s a b c d) (pairingOf s a c b d) ∧
      kind (s a c) (s c b) (s b d) (s d a)
        = kindOfPairings (pairingOf s a c b d) (pairingOf s a d b c) := by
  simp only [kind_from_pairings, pairingOf]
  refine ⟨?_, ?_, ?_⟩
  · rw [sym d a, Nat.add_comm (s b c).toNat]
  · rw [sym d c, sym c a, Nat.add_comm (s b d).toNat]
  · rw [sym c b, sym d a, Nat.add_comm (s b c).toNat]

/-- The strong moves in the pairing a–b with c–d, on the 12 notes. -/
def pairing (a b c d : PC) : Nat := pairingOf strong a b c d

/-- The three pairings of four roots: a–b with c–d, a–c with b–d, a–d with b–c. -/
def pairings (a b c d : PC) : List Nat := [pairing a b c d, pairing a c b d, pairing a d b c]

/-- The three loops four roots can make, the first root kept first. Each leaves out one pairing
    (its opposite chords): the second, the third, the first of `pairings`. -/
def threeLoops {α : Type} (a b c d : α) : List (α × α × α × α) := [(a, b, c, d), (a, b, d, c), (a, c, b, d)]

/-- The kind of a loop given as four roots together. -/
def kindAt (o : PC × PC × PC × PC) : Option LoopKind := loopKind o.1 o.2.1 o.2.2.1 o.2.2.2

theorem same4_swaps_end (a b c d : PC) : same4 a b d c = same4 a b c d := by
  apply Bool.eq_iff_iff.mpr
  rw [same4_iff, same4_iff]
  constructor
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
theorem same4_swaps_middle (a b c d : PC) : same4 a c b d = same4 a b c d := by
  apply Bool.eq_iff_iff.mpr
  rw [same4_iff, same4_iff]
  constructor
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩

/-- Four chords, three loops: the kind of each from the two pairings it uses. C F G Am (pairings
    2, 1, 1): C F G Am a Cascade (2 and 1), C F Am G a Cascade (2 and 1), C G F Am a Disc (1 and 1). -/
theorem three_loops (a b c d : PC) (h : same4 a b c d = false) :
    loopKind a b c d = some (kindOfPairings (pairing a b c d) (pairing a d b c)) ∧
      loopKind a b d c = some (kindOfPairings (pairing a b c d) (pairing a c b d)) ∧
      loopKind a c b d = some (kindOfPairings (pairing a c b d) (pairing a d b c)) := by
  have three := three_orders_of strong strong_symmetric a b c d
  simp only [loopKind, same4_swaps_end, same4_swaps_middle, h, pairing]
  exact ⟨congrArg some three.1, congrArg some three.2.1, congrArg some three.2.2⟩

/-! ## The 24 orders are those three loops -/

/-- The eight readings of a loop: from each of its chords, forwards and backwards. -/
def readings {α : Type} (a b c d : α) : List (α × α × α × α) :=
  [(a, b, c, d), (b, c, d, a), (c, d, a, b), (d, a, b, c),
   (d, c, b, a), (c, b, a, d), (b, a, d, c), (a, d, c, b)]

/-- Every order of four chords: the eight readings of each of the three loops. -/
def orders {α : Type} (a b c d : α) : List (α × α × α × α) :=
  (threeLoops a b c d).flatMap fun (w, x, y, z) => readings w x y z

/-- Those are 24 orders, no two the same when the four chords differ: every order there is. -/
theorem orders_are_the_24 :
    (orders (0 : PC) 1 2 3).length = 24 ∧ (orders (0 : PC) 1 2 3).Nodup := by decide

/-- The eight readings of a loop have its kind. -/
theorem readings_keep_kind (a b c d : PC) : ∀ o ∈ readings a b c d, kindAt o = loopKind a b c d := by
  intro o ho
  simp only [readings, List.mem_cons, List.mem_nil_iff, or_false] at ho
  have r1 := loopKind_rotates a b c d
  have r2 := loopKind_rotates b c d a
  have r3 := loopKind_rotates c d a b
  have b0 := loopKind_backwards a b c d
  have b1 := loopKind_rotates d c b a
  have b2 := loopKind_rotates c b a d
  have b3 := loopKind_rotates b a d c
  rcases ho with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> simp only [kindAt]
  · exact r1
  · rw [r2, r1]
  · rw [r3, r2, r1]
  · exact b0
  · rw [b1, b0]
  · rw [b2, b1, b0]
  · rw [b3, b2, b1, b0]

/-- In whatever order four chords are played, the loop has the kind of one of the three. -/
theorem every_order_is_one_of_three (a b c d : PC) :
    ∀ o ∈ orders a b c d, kindAt o ∈ (threeLoops a b c d).map kindAt := by
  intro o ho
  simp only [orders, threeLoops, List.flatMap_cons, List.flatMap_nil, List.append_nil, List.mem_append] at ho
  simp only [threeLoops, List.map_cons, List.map_nil, List.mem_cons, List.mem_nil_iff, or_false, kindAt]
  rcases ho with h | h | h
  · exact Or.inl (readings_keep_kind a b c d o h)
  · exact Or.inr (Or.inl (readings_keep_kind a b d c o h))
  · exact Or.inr (Or.inr (readings_keep_kind a c b d o h))

/-! ## Where the loop rests -/

/-- Read one chord later, the loop has the same roles one slot earlier. -/
theorem roles_rotation : ∀ m0 m1 m2 m3 : Bool,
    roles m1 m2 m3 m0 = (roles m0 m1 m2 m3).drop 1 ++ (roles m0 m1 m2 m3).take 1 := by decide

/-- C G Am F is connector, connector, destination, signpost; G Am F C is connector, destination,
    signpost, connector. -/
theorem loopRoles_rotates (a b c d : PC) :
    loopRoles b c d a = (loopRoles a b c d).drop 1 ++ (loopRoles a b c d).take 1 :=
  roles_rotation (strong a b) (strong b c) (strong c d) (strong d a)

/-- The roles, and so the resting slots, are the same in every key: the key plays no part. -/
theorem loopRoles_transposes (n a b c d : PC) :
    loopRoles (a + n) (b + n) (c + n) (d + n) = loopRoles a b c d := by
  simp only [loopRoles, strong_transposes]

/-- Read one chord later, the loop rests one slot earlier: a rest in slot 1 is then in slot 4. -/
theorem rests_one_slot_earlier : ∀ m0 m1 m2 m3 : Bool,
    (1 ∈ anchors (roles m0 m1 m2 m3) ↔ 4 ∈ anchors (roles m1 m2 m3 m0)) ∧
      ∀ slot ∈ [2, 3, 4],
        slot ∈ anchors (roles m0 m1 m2 m3) ↔ slot - 1 ∈ anchors (roles m1 m2 m3 m0) := by decide

/-- A Cascade or a Disc rests in one slot. -/
theorem balanced_rests_once : ∀ m0 m1 m2 m3 : Bool,
    (kind m0 m1 m2 m3 = .cascade ∨ kind m0 m1 m2 m3 = .disc) →
      (anchors (roles m0 m1 m2 m3)).length = 1 := by decide

/-- Read from each of its four chords, a Cascade or a Disc rests in each of the four slots once:
    C G Am F in slot 3, G Am F C in slot 2, Am F C G in slot 1, F C G Am in slot 4. -/
theorem balanced_rests_in_each_slot : ∀ m0 m1 m2 m3 : Bool,
    (kind m0 m1 m2 m3 = .cascade ∨ kind m0 m1 m2 m3 = .disc) →
      ∀ slot ∈ [1, 2, 3, 4], ((rotations (roles m0 m1 m2 m3)).map anchors).count [slot] = 1 := by
  decide

/-- Signposts and destinations in turn: the loop rests in slots 1 and 3, or in slots 2 and 4. -/
theorem alternating_rests_twice : ∀ m0 m1 m2 m3 : Bool, kind m0 m1 m2 m3 = .signpostDestination →
    anchors (roles m0 m1 m2 m3) = [1, 3] ∨ anchors (roles m0 m1 m2 m3) = [2, 4] := by decide

/-- All connectors: the loop never rests. -/
theorem connectors_never_rest : ∀ m0 m1 m2 m3 : Bool, kind m0 m1 m2 m3 = .allConnectors →
    anchors (roles m0 m1 m2 m3) = [] := by decide

/-- A subdued loop rests once when it has a strong move, and nowhere when it has none. -/
theorem subdued_rests_once_or_never : ∀ m0 m1 m2 m3 : Bool, kind m0 m1 m2 m3 = .islands →
    (anchors (roles m0 m1 m2 m3)).length = m0.toNat + m1.toNat + m2.toNat + m3.toNat ∧
      (anchors (roles m0 m1 m2 m3)).length ≤ 1 := by decide

/-- No move is no strong move: a chord held over two slots is left weakly. -/
theorem strong_self : ∀ a : PC, strong a a = false := by decide

/-- A chord held over slots 1 and 2 (C C G F): the loop cannot rest in slot 2, and rests in slot 1
    exactly when the last chord moves strongly to it. -/
theorem held_chord_rests_at_its_start (a c d : PC) :
    2 ∉ anchors (loopRoles a a c d) ∧ (1 ∈ anchors (loopRoles a a c d) ↔ strong d a = true) := by
  simp only [loopRoles, strong_self]
  cases strong a c <;> cases strong c d <;> cases strong d a <;> decide

/-- A loop that ends on the chord it starts on (C F G C): it cannot rest in slot 1, and rests in
    slot 4 exactly when the third chord moves strongly to it. -/
theorem closed_loop_rests_at_its_end (a b c : PC) :
    1 ∉ anchors (loopRoles a b c a) ∧ (4 ∈ anchors (loopRoles a b c a) ↔ strong c a = true) := by
  simp only [loopRoles, strong_self]
  cases strong a b <;> cases strong b c <;> cases strong c a <;> decide

/-- The home chord of a key can take every role. In C major, C is a destination in C Am F G, a
    connector in C G Am F, a signpost in C F G Am and an island in C Am G Em. -/
theorem home_chord_takes_every_role :
    (loopRoles 0 9 5 7).head? = some .destination ∧ (loopRoles 0 7 9 5).head? = some .connector ∧
      (loopRoles 0 5 7 9).head? = some .signpost ∧ (loopRoles 0 9 7 4).head? = some .island := by
  decide

/-! ## A fact of the 12 notes: eight cases -/

/-- Whether four roots are all different. -/
def different4 (a b c d : PC) : Bool := a != b && a != c && a != d && b != c && b != d && c != d

/-- The three pairings' numbers, smallest first: what the four chords can do, whatever their order. -/
def pairingCase (a b c d : PC) : List Nat :=
  let p := pairing a b c d
  let q := pairing a c b d
  let r := pairing a d b c
  [min p (min q r), p + q + r - min p (min q r) - max p (max q r), max p (max q r)]

theorem pairingCase_transposes (n a b c d : PC) :
    pairingCase (a + n) (b + n) (c + n) (d + n) = pairingCase a b c d := by
  simp only [pairingCase, pairing, pairingOf, strong_transposes]
theorem different4_transposes (n a b c d : PC) :
    different4 (a + n) (b + n) (c + n) (d + n) = different4 a b c d := by
  simp only [different4, bne, shift_beq]
/-- Any four roots are four roots from C, moved up to the first of them. -/
theorem up_from_C : ∀ a x : PC, (x - a) + a = x := fun a x => Clock.sub_add_cancel x a
theorem C_up : ∀ a : PC, 0 + a = a := Clock.zero_add

/-- The eight cases, for the loops whose first root is C (1,728 cases, each worked out). -/
theorem eight_cases_from_C : ∀ b c d : PC, different4 0 b c d = true →
    pairingCase 0 b c d ∈ [[0, 0, 0], [0, 0, 2], [0, 1, 1], [0, 1, 2], [1, 1, 1], [0, 2, 2],
      [1, 1, 2], [1, 2, 2]] := by decide

/-- Four different roots fall in one of eight cases, of the ten that three numbers from 0 to 2
    allow: never one strong pair alone, never all six. -/
theorem eight_cases (a b c d : PC) (h : different4 a b c d = true) :
    pairingCase a b c d ∈ [[0, 0, 0], [0, 0, 2], [0, 1, 1], [0, 1, 2], [1, 1, 1], [0, 2, 2],
      [1, 1, 2], [1, 2, 2]] := by
  have key := eight_cases_from_C (b - a) (c - a) (d - a)
  rw [← different4_transposes a, ← pairingCase_transposes a] at key
  simp only [up_from_C, C_up] at key
  exact key h

/-- Each of the eight cases happens: C E♭ F♯ A, C D♭ E A, C D♭ E♭ A, C D F A, C D♭ E♭ F♯,
    C D E F, C F G A, C D F G. With a root used twice, one strong pair alone happens too
    (C D F♯ F♯). -/
theorem eight_cases_all_occur :
    pairingCase 0 3 6 9 = [0, 0, 0] ∧ pairingCase 0 1 4 9 = [0, 0, 2] ∧
      pairingCase 0 1 3 9 = [0, 1, 1] ∧ pairingCase 0 2 5 9 = [0, 1, 2] ∧
      pairingCase 0 1 3 6 = [1, 1, 1] ∧ pairingCase 0 2 4 5 = [0, 2, 2] ∧
      pairingCase 0 5 7 9 = [1, 1, 2] ∧ pairingCase 0 2 5 7 = [1, 2, 2] ∧
      pairingCase 0 2 6 6 = [0, 0, 1] := by decide

theorem never_all_six_from_C : ∀ b c d : PC, pairingCase 0 b c d ≠ [2, 2, 2] := by decide

/-- No four roots, different or not, are all connectors in every order. -/
theorem never_all_six (a b c d : PC) : pairingCase a b c d ≠ [2, 2, 2] := by
  have key := never_all_six_from_C (b - a) (c - a) (d - a)
  rw [← pairingCase_transposes a] at key
  simp only [up_from_C, C_up] at key
  exact key
