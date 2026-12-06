import MusicSpec.Sharing

/-!
# The name of a change of chord

The spec of `hearsight/triads.py`'s `NAMED` and `move_between`, used by `scripts/move_count.py` to count
how often each move is used in chord charts. A change from one major or minor triad to another is named
by the one of the seven moves P, L, R, S, N, H, R′ that leads there, else by the two triads written
from C, the first moved to C ("C G", a fifth up; "Cm B♭", from a minor triad to the major a whole step
down). Sources of the names: P, L, R and S, N, H, Open Music Theory, "Neo-Riemannian Triadic
Progressions", pp. 512–522; R′, R. Morris as quoted by G. Capuzzo (2004), p. 178 (Sharing.lean).

- **The seven are apart** (`named_disjoint`): from a triad no two of them lead to the same triad, so a
  change has at most one of the seven names; each changes the kind and undoes itself
  (`named_change_kind`, `named_involution`), so the same letter names the way back.
- **Seven of twelve** (`named_seven`): of the 12 triads of the other kind, the seven moves reach 7;
  the other 5 (from C: Dm, E♭m, G♭m, B♭m, Bm) have no name of their own.
- **One name for each** (`moveName_distinct`): from a triad the 24 triads get 24 different names, so a
  name and the first triad give back the second; the name is the same in every key
  (`moveName_transpose`), so a name stands for one kind of change.

What depends on the 12 notes: the moves' root steps, the note names (`flatNames`), the 24 triads and
everything proved by `decide`. Compared with the Python by `scripts/spec_test.py` (`movenames.tsv`, on
the 576 ordered pairs of triads).
-/

/-- The seven moves that have a name, in the Python's order (`NAMED`). -/
def namedMoves : List (String × (Triad → Triad)) :=
  [("P", P), ("L", L), ("R", R), ("S", S), ("N", N), ("H", H), ("R′", RPrime)]

/-- On 12 notes: the note names with flats (the Python's `FLAT_NAMES`). -/
def flatNames : List String := ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]

/-- "" for a major triad, "m" for a minor one. -/
def kindMark (major : Bool) : String := if major then "" else "m"

/-- The name of the change from `a` to `b` (the Python's `move_between`): the first of the seven moves
    that leads there, else the two written from C, the first on C. -/
def moveName (a b : Triad) : String :=
  match namedMoves.find? (fun m => m.2 a == b) with
  | some m => m.1
  | none => s!"C{kindMark a.2} {flatNames.getD (b.1 - a.1).val ""}{kindMark b.2}"

/-- From C: Am is R, G is "C G"; from Am, C is R; from Cm, B♭ is "Cm B♭"; from D, A is "C G". -/
theorem moveName_from_C : moveName (0, true) (9, false) = "R" ∧ moveName (0, true) (7, true) = "C G" ∧
    moveName (9, false) (0, true) = "R" ∧ moveName (0, false) (10, true) = "Cm B♭" ∧
    moveName (2, true) (9, true) = "C G" := by
  decide

/-- From a triad, no two of the seven moves lead to the same triad. -/
theorem named_disjoint : ∀ r : PC, ∀ m : Bool, ∀ b ∈ triads,
    (namedMoves.filter fun f => f.2 (r, m) == b).length ≤ 1 := by
  decide

/-- Each of the seven changes the kind. -/
theorem named_change_kind : ∀ r : PC, ∀ m : Bool, namedMoves.all fun f => (f.2 (r, m)).2 == !m := by decide

/-- Each undoes itself: the same letter names the way back. -/
theorem named_involution : ∀ r : PC, ∀ m : Bool, namedMoves.all fun f => f.2 (f.2 (r, m)) == (r, m) := by decide

/-- From every triad the seven reach 7 of the 12 triads of the other kind. -/
theorem named_seven : ∀ r : PC, ∀ m : Bool,
    (triads.filter fun b => namedMoves.any fun f => f.2 (r, m) == b).length = 7 := by
  decide

/-- From every triad the 24 triads get 24 different names. -/
theorem moveName_distinct : ∀ r : PC, ∀ m : Bool, (triads.map (moveName (r, m))).Nodup := by
  decide +kernel

/-- The same name in every key. -/
theorem moveName_transpose : ∀ k r s : PC, ∀ m n : Bool, moveName (T k (r, m)) (T k (s, n)) = moveName (r, m) (s, n) := by
  decide +kernel
