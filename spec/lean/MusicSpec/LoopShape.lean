import MusicSpec.Triads

/-!
# Loop shapes: strong and weak root moves, roles, kinds (12tone's chord-loop model)

The spec of `hearsight/loop_shape.py`. A loop has four slots, one root each. A root move is strong
when it is a half or whole step, or a 4th or 5th; weak otherwise (a 3rd, the tritone, no move). A
slot's role comes from the move into it and the move out of it (connector, island, signpost,
destination), and the loop's kind from its four moves (Cascade, Disc, all connectors, signpost and
destination, islands). Example: in C G Am F the moves C → G (a 5th), G → Am (a step) and F → C
(a 4th) are strong, Am → F (a 3rd) is weak: C connector, G connector, Am destination, F signpost,
a Cascade that rests on Am.

Method: the statements about moves, roles and kinds are over the 16 patterns of four strong/weak
flags and the 144 root pairs, proved by `decide`. The statements about whole loops of four roots
(20,736 loops, × 12 keys) are not enumerated: `loopKind` sees the roots only through "all four the
same" and the four `strong` flags, so they follow by rewriting with the small facts.

Limit: the proofs are about these definitions. The tie to the Python is `scripts/spec_test.py`,
which compares the tables written by the `tables` executable with `loop_shape.py` on every input
(complete, because the inputs are finite). Chord lists of any lengths (`slots`, `cycle`, the
choice of starting chord in `shape`) are in `ChordList.lean`.
-/

/-- A root move a → b is strong when it is a half or whole step, or a 4th or 5th. -/
def strong (a b : PC) : Bool := ([1, 2, 5, 7, 10, 11] : List PC).contains (b - a)

/-- A move is as strong going up as coming back down (C → G and G → C). -/
theorem strong_symmetric : ∀ a b : PC, strong a b = strong b a := by decide
/-- The same in every key: `strong` sees only the distance from one root to the other, which moving
    both up keeps (`Clock.add_sub_add_right_eq_sub`). -/
theorem strong_transposes : ∀ n a b : PC, strong (a + n) (b + n) = strong a b := by
  intro n a b; simp only [strong, Clock.add_sub_add_right_eq_sub]
/-- The same in the mirror (x ↦ −x). -/
theorem strong_inverts : ∀ a b : PC, strong (0 - a) (0 - b) = strong a b := by decide
/-- Swapping the chromatic circle and the circle of fifths (×7) keeps strong moves strong:
    steps and fifths trade places. -/
theorem strong_fifths_circle : ∀ a b : PC, strong (7 * a) (7 * b) = strong a b := by decide
/-- Weak moves are exactly those inside a cycle of major thirds (3x = 0: C E A♭) or of minor
    thirds (4x = 0: C E♭ F♯ A). -/
theorem weak_iff_thirds_cycle : ∀ a b : PC,
    strong a b = false ↔ (3 * (b - a) = 0 ∨ 4 * (b - a) = 0) := by decide

/-! ## The bridge to P, L, R -/

/-- One P, L or R step always moves the root weakly (C → Cm, C → Em, C → Am). -/
theorem PLR_roots_move_weakly : ∀ r : PC, ∀ m : Bool,
    strong r (P (r, m)).1 = false ∧ strong r (L (r, m)).1 = false ∧ strong r (R (r, m)).1 = false := by
  decide
/-- Two major or minor chords with two notes in common: the root moves weakly (C and Am, C and Em,
    C and Cm, and no other pair has two). -/
theorem two_common_notes_move_weakly : ∀ r s : PC, ∀ m n : Bool,
    common (r, m) (s, n) = 2 → strong r s = false := by decide
/-- The four chromatic mediants LP, PL, RP, PR (C → E, A♭, A, E♭) are weak root moves. -/
theorem mediants_move_weakly : ∀ r : PC,
    strong r (run [.L, .P] (r, true)).1 = false ∧ strong r (run [.P, .L] (r, true)).1 = false ∧
      strong r (run [.R, .P] (r, true)).1 = false ∧ strong r (run [.P, .R] (r, true)).1 = false := by
  decide
/-- LR and RL (C → G, C → F) are strong root moves: two weak steps make a strong one. -/
theorem fifths_move_strongly : ∀ r : PC,
    strong r (run [.L, .R] (r, true)).1 = true ∧ strong r (run [.R, .L] (r, true)).1 = true := by
  decide

/-! ## Roles and kinds -/

inductive Role | connector | island | signpost | destination
  deriving DecidableEq, Repr

/-- A slot's role from the motion into it and out of it. -/
def role (strongIn strongOut : Bool) : Role :=
  match strongIn, strongOut with
  | true, true => .connector
  | false, false => .island
  | false, true => .signpost
  | true, false => .destination

/-- The kind of a loop (not of a chord: that is `ChordKind`). -/
inductive LoopKind | cascade | disc | allConnectors | signpostDestination | islands
  deriving DecidableEq, Repr

/-- The loop's kind from its four moves (out of slot i, into slot i+1). -/
def kind (m0 m1 m2 m3 : Bool) : LoopKind :=
  let k := m0.toNat + m1.toNat + m2.toNat + m3.toNat
  if k = 4 then .allConnectors
  else if k = 2 ∧ m0 = m2 then .signpostDestination
  else if k = 3 then .cascade
  else if k = 2 then .disc
  else .islands

/-- The four slots' roles: slot 1 is entered by the last move and left by the first. -/
def roles (m0 m1 m2 m3 : Bool) : List Role := [role m3 m0, role m0 m1, role m1 m2, role m2 m3]

/-- Every rotation of a list of roles (the same loop read from each slot). -/
def rotations (l : List Role) : List (List Role) :=
  (List.range l.length).map (fun k => l.drop k ++ l.take k)

theorem kind_rotation : ∀ m0 m1 m2 m3 : Bool, kind m1 m2 m3 m0 = kind m0 m1 m2 m3 := by decide
theorem kind_backwards : ∀ m0 m1 m2 m3 : Bool, kind m3 m2 m1 m0 = kind m0 m1 m2 m3 := by decide
/-- Every run of strong moves starts once and ends once. -/
theorem signposts_eq_destinations : ∀ m0 m1 m2 m3 : Bool,
    (roles m0 m1 m2 m3).count .signpost = (roles m0 m1 m2 m3).count .destination := by decide
/-- "Balanced: a connector and a destination, with one island at most." -/
theorem balanced_iff : ∀ m0 m1 m2 m3 : Bool,
    (kind m0 m1 m2 m3 = .cascade ∨ kind m0 m1 m2 m3 = .disc) ↔
      ((roles m0 m1 m2 m3).count .connector ≥ 1 ∧ (roles m0 m1 m2 m3).count .destination = 1
        ∧ (roles m0 m1 m2 m3).count .island ≤ 1) := by decide
/-- "Subdued: two islands or more." -/
theorem subdued_iff : ∀ m0 m1 m2 m3 : Bool,
    kind m0 m1 m2 m3 = .islands ↔ (roles m0 m1 m2 m3).count .island ≥ 2 := by decide
/-- Every Cascade reads signpost, connector, connector, destination from some slot
    (C G Am F read from F). -/
theorem cascade_roles : ∀ m0 m1 m2 m3 : Bool, kind m0 m1 m2 m3 = .cascade →
    roles m0 m1 m2 m3 ∈ rotations [.signpost, .connector, .connector, .destination] := by decide
/-- Every Disc reads destination, island, signpost, connector from some slot (C Am F G). -/
theorem disc_roles : ∀ m0 m1 m2 m3 : Bool, kind m0 m1 m2 m3 = .disc →
    roles m0 m1 m2 m3 ∈ rotations [.destination, .island, .signpost, .connector] := by decide

/-! ## Loops of four roots -/

/-- Whether the four slots hold the same root (a single chord: no loop). -/
def same4 (a b c d : PC) : Bool := a == b && (b == c && c == d)

/-- The roles of the four slots of a loop of four roots. -/
def loopRoles (a b c d : PC) : List Role := roles (strong a b) (strong b c) (strong c d) (strong d a)

/-- The kind of a loop of four roots, one per slot; none when it is a single chord. -/
def loopKind (a b c d : PC) : Option LoopKind :=
  if same4 a b c d then none
  else some (kind (strong a b) (strong b c) (strong c d) (strong d a))

/-- The slots holding a destination, numbered from 1: where the loop rests. -/
def anchors (rs : List Role) : List Nat :=
  ((List.range rs.length).zip rs).filterMap (fun (i, r) => if r = .destination then some (i + 1) else none)

theorem same4_iff {a b c d : PC} : same4 a b c d = true ↔ a = b ∧ b = c ∧ c = d := by
  simp [same4]
theorem same4_transposes (n a b c d : PC) : same4 (a + n) (b + n) (c + n) (d + n) = same4 a b c d := by
  simp only [same4, shift_beq]
theorem same4_rotates (a b c d : PC) : same4 b c d a = same4 a b c d := by
  apply Bool.eq_iff_iff.mpr
  rw [same4_iff, same4_iff]
  constructor
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
theorem same4_backwards (a b c d : PC) : same4 d c b a = same4 a b c d := by
  apply Bool.eq_iff_iff.mpr
  rw [same4_iff, same4_iff]
  constructor
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩
  · rintro ⟨rfl, rfl, rfl⟩; exact ⟨rfl, rfl, rfl⟩

/-- The kind holds in every key: C G Am F and D A Bm G are both Cascades. -/
theorem loopKind_transposes (n a b c d : PC) :
    loopKind (a + n) (b + n) (c + n) (d + n) = loopKind a b c d := by
  simp only [loopKind, same4_transposes, strong_transposes]
/-- The kind holds from any slot: C G Am F and G Am F C are the same loop. -/
theorem loopKind_rotates (a b c d : PC) : loopKind b c d a = loopKind a b c d := by
  unfold loopKind
  rw [same4_rotates a b c d, kind_rotation (strong a b)]
/-- The kind holds backwards: F Am G C has the kind of C G Am F. -/
theorem loopKind_backwards (a b c d : PC) : loopKind d c b a = loopKind a b c d := by
  unfold loopKind
  rw [same4_backwards a b c d, strong_symmetric d c, strong_symmetric c b, strong_symmetric b a,
    strong_symmetric a d, kind_backwards (strong d a) (strong a b) (strong b c) (strong c d),
    ← kind_rotation (strong d a) (strong a b) (strong b c) (strong c d)]

/-! ## The names the Python shows -/

def Role.name : Role → String
  | .connector => "connector" | .island => "island" | .signpost => "signpost"
  | .destination => "destination"

def LoopKind.name : LoopKind → String
  | .cascade => "Cascade" | .disc => "Disc" | .allConnectors => "all connectors"
  | .signpostDestination => "signpost and destination" | .islands => "islands"

/-- The family: balanced (Cascade, Disc), extreme (all connectors, signpost and destination),
    subdued (islands). -/
def LoopKind.family : LoopKind → String
  | .cascade | .disc => "balanced"
  | .allConnectors | .signpostDestination => "extreme"
  | .islands => "subdued"
