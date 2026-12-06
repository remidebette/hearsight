import MusicSpec.Augmented

/-!
# The chords that share a note: R′, and the twelve round a triad

The spec of the third part of `hearsight/triads.py` (`R_prime`, `R_PRIME_CHAIN`, `CORNERS`, `TWO_FLIPS`,
`Sharing`, `sharing`). Sources: D. Kopp, *Chromatic Transformations in Nineteenth-Century Music*
(Cambridge University Press, 2002), ch. 7, pp. 165–191: harmony built on chords that share a note, and a
move with no note in common as two moves through a chord between (pp. 176–179). R′ and the primed names:
R. Morris, "Voice-Leading Spaces", *Music Theory Spectrum* 20/2 (1998), p. 186, as quoted by
G. Capuzzo, *Music Theory Spectrum* 26/2 (2004), p. 178 and note 11 (Morris's article not read): L′ is
N, P′ is S, and R′ (C to G minor) is L R P or P R L. Every fact below is computed and proved here.

- **R′** (`RPrime`): keeps the fifth of a major triad and the root of a minor one, moves the two other
  notes a whole step and changes the mode: C to Gm, Gm to C, Am to D (`RPrime_from_C`). It is the chain
  L R P, and P R L, and no shorter word is (`RPrime_chains`, `RPrime_only_chains`); it undoes itself
  (`RPrime_involution`); it keeps exactly one note (`RPrime_keeps`); its half steps are 4, where S and N
  move 2 (`RPrime_half_steps`); it leaves the Weitzmann region that S and N stay in
  (`RPrime_leaves_region`).
- **The three corners** N, S, R′ are the mirrors of a triad through its root, its third and its fifth
  (of a minor triad: its fifth, its third, its root; `corners_are_mirrors`), the 12-note case of
  `Clock.mirror_reverses_shape`, which holds on every clock.
- **The twelve** (`sharing`): the triads that share at least one note with a triad, on the Tonnetz the
  12 triangles that touch its own: P, L, R by a side (two notes kept), then for its root, third and
  fifth in turn the three triads keeping that note alone, the one of the other mode first, then the two
  of the same mode in `triads`' order. Each is named (`ShareName`) by the move that reaches it: P, L, R;
  N, S, R′; or a word of two different flips (`LR`: L then R). 12 entries, 3 keeping two notes and 9
  one (`sharing_counts`); exactly the triads other than the triad itself with a note in common, each
  once (`sharing_complete`); every name true, the 12 names each once (`sharing_names`); symmetric
  (`sharing_symm`); H's chord, which keeps no note, never among them (`H_not_sharing`).

What depends on the 12 notes: R′'s root moves (7 and 5), the 24 triads, the two-flip words landing on
triads that keep one note, and everything proved by `decide`. On every clock (Clock.lean): R′ is a chain
of three flips, so it undoes itself (`three_flips_are_a_flip`); a mirror through one note of a chord keeps
that note and reverses the chord's shape (`mirror_reverses_shape`).

Method: the definition of `sharing` is not the Python's (which applies the twelve named moves and sorts
them): it filters the 24 triads by the notes they keep, and finds the names after. So the comparison by
`scripts/spec_test.py` (`rprime.tsv`, `sharing.tsv`) checks one construction against the other. `decide`
on the 24 triads and their 576 pairs.
-/

/-! ## R′ -/

/-- R′ ("R prime"): keeps the fifth of a major triad (the root of a minor one), moves the two other
    notes a whole step and changes the mode: C → Gm (C down to B♭, E down to D), Gm → C (the Python's
    `R_prime`). R. Morris, "Voice-Leading Spaces", Music Theory Spectrum 20/2 (1998), p. 186, as quoted
    by G. Capuzzo, Music Theory Spectrum 26/2 (2004), p. 178 and note 11 (Morris's article not read). -/
def RPrime (t : Triad) : Triad := if t.2 then (t.1 + 7, false) else (t.1 + 5, true)

/-- From C major: G minor; from G minor: C; from A minor: D. -/
theorem RPrime_from_C : RPrime (0, true) = (7, false) ∧ RPrime (7, false) = (0, true) ∧ RPrime (9, false) = (2, true) := by
  decide

/-- A chain of three flips, read either way: R′ = L R P = P R L (the Python's `R_PRIME_CHAIN`). -/
theorem RPrime_chains : ∀ r : PC, ∀ m : Bool,
    RPrime (r, m) = run [.L, .R, .P] (r, m) ∧ RPrime (r, m) = run [.P, .R, .L] (r, m) := by
  decide

/-- Of the 40 words of at most three letters, exactly those two are R′ on every triad: it is not one
    flip or two. -/
theorem RPrime_only_chains : (wordsUpTo 3).filter (isWordFor RPrime) = [[.L, .R, .P], [.P, .R, .L]] := by
  decide +kernel

/-- It undoes itself. -/
theorem RPrime_involution : ∀ r : PC, ∀ m : Bool, RPrime (RPrime (r, m)) = (r, m) := by decide

/-- It changes the mode. -/
theorem RPrime_changes_mode : ∀ r : PC, ∀ m : Bool, (RPrime (r, m)).2 = !m := by decide

/-- It keeps exactly one note: the fifth of a major triad, the root of a minor one. -/
theorem RPrime_keeps : ∀ r : PC,
    held (r, true) (RPrime (r, true)) = [r + 7] ∧ held (r, false) (RPrime (r, false)) = [r] := by
  decide

/-- Its notes move 4 half steps in all (S and N move 2, `flip_costs`). -/
theorem RPrime_half_steps : ∀ r : PC, ∀ m : Bool, halfSteps (.inl (r, m)) (.inl (RPrime (r, m))) = 4 := by
  decide

/-- It leaves the Weitzmann region that R, S and N stay in (`RSN_through_the_hub`). -/
theorem RPrime_leaves_region : ∀ r : PC, ∀ m : Bool, regionOf (RPrime (r, m)) ≠ regionOf (r, m) := by
  decide

/-! ## The three corners are mirrors -/

/-- A triad's notes mirrored through one note (`Clock.flipThrough k k`). -/
def mirrorAt (k : PC) (t : Triad) : List PC := (notes t).map (Clock.flipThrough k k)

/-- N, S and R′ are the mirrors of a major triad through its root, its third and its fifth, and of a
    minor triad through its fifth, its third and its root: each keeps the note it mirrors through and no
    other. The 12-note case of `Clock.mirror_reverses_shape`. -/
theorem corners_are_mirrors : ∀ r : PC, ∀ m : Bool,
    Pads.samePCs (mirrorAt ((notes (r, m)).getD 0 0) (r, m)) (notes ((if m then N else RPrime) (r, m))) ∧
      Pads.samePCs (mirrorAt ((notes (r, m)).getD 1 0) (r, m)) (notes (S (r, m))) ∧
      Pads.samePCs (mirrorAt ((notes (r, m)).getD 2 0) (r, m)) (notes ((if m then RPrime else N) (r, m))) := by
  decide

/-! ## The twelve that share a note -/

/-- The name of a move to a triad sharing a note: a flip (P, L, R), N, S, R′, or a word of two flips
    (the Python's names: "P", "N", "R′", "LR"). -/
inductive ShareName | flip (o : Op) | N | S | RPrime | two (a b : Op)
  deriving DecidableEq, Repr

/-- The move a name stands for. -/
def ShareName.move : ShareName → Triad → Triad
  | .flip o => o.apply
  | .N => _root_.N
  | .S => _root_.S
  | .RPrime => _root_.RPrime
  | .two a b => run [a, b]

/-- The twelve names: the three flips, the three corners (the Python's `CORNERS`), the six words of two
    different flips (`TWO_FLIPS`), in the Python's order. -/
def shareNames : List ShareName :=
  [.flip .P, .flip .L, .flip .R, .N, .S, .RPrime,
    .two .P .L, .two .P .R, .two .L .P, .two .L .R, .two .R .P, .two .R .L]

/-- A triad sharing a note with another (the Python's `Sharing`): the triad, the notes of the other it
    keeps in that one's order, and its name. -/
structure Sharing where
  triad : Triad
  kept : List PC
  name : ShareName
  deriving DecidableEq, Repr

/-- The first of the twelve names whose move takes `t` to `u` (P if none: never, `sharing_names`). -/
def nameOf (t u : Triad) : ShareName := ((shareNames.find? fun n => n.move t == u).getD (.flip .P))

/-- The triads keeping note `x` of `t` and no other: the one of the other mode first, then those of the
    same mode in `triads`' order. -/
def keepingOnly (t : Triad) (x : PC) : List Sharing :=
  let keep := triads.filter fun u => held t u == [x]
  (keep.filter (·.2 != t.2) ++ keep.filter (·.2 == t.2)).map fun u => ⟨u, [x], nameOf t u⟩

/-- The triads that share a note with `t`, in the Python's order (`sharing`): the three that keep two
    notes, P, L, R, then for its root, third and fifth in turn those that keep that note alone. -/
def sharing (t : Triad) : List Sharing :=
  [Op.P, .L, .R].map (fun o => ⟨o.apply t, held t (o.apply t), .flip o⟩) ++ (notes t).flatMap (keepingOnly t)

/-- From C: Cm P, Em L, Am R; keeping C: Fm N, F RL, A♭ PL; keeping E: C♯m S, E LP, A RP; keeping G:
    Gm R′, E♭ PR, G LR. -/
theorem sharing_C : sharing (0, true) =
    [⟨(0, false), [0, 7], .flip .P⟩, ⟨(4, false), [4, 7], .flip .L⟩, ⟨(9, false), [0, 4], .flip .R⟩,
      ⟨(5, false), [0], .N⟩, ⟨(5, true), [0], .two .R .L⟩, ⟨(8, true), [0], .two .P .L⟩,
      ⟨(1, false), [4], .S⟩, ⟨(4, true), [4], .two .L .P⟩, ⟨(9, true), [4], .two .R .P⟩,
      ⟨(7, false), [7], .RPrime⟩, ⟨(3, true), [7], .two .P .R⟩, ⟨(7, true), [7], .two .L .R⟩] := by
  decide

/-- Twelve, from every triad: 3 keeping two notes, 9 keeping one, and the notes kept are those the two
    triads share. -/
theorem sharing_counts : ∀ r : PC, ∀ m : Bool,
    (sharing (r, m)).length = 12 ∧ ((sharing (r, m)).filter (·.kept.length == 2)).length = 3 ∧
      ((sharing (r, m)).filter (·.kept.length == 1)).length = 9 ∧
      (sharing (r, m)).all (fun s => s.kept == held (r, m) s.triad) := by
  decide

/-- Complete and sound: a triad is among `t`'s twelve exactly when it is not `t` and shares a note with
    it, and none is there twice. -/
theorem sharing_complete : ∀ t ∈ triads, ((sharing t).map (·.triad)).Nodup ∧
    ∀ u ∈ triads, (sharing t).any (·.triad == u) = (u != t && 1 ≤ common t u) := by
  decide +kernel

/-- Every name is true (its move takes the triad to the entry's), and the twelve names are there each
    once. -/
theorem sharing_names : ∀ r : PC, ∀ m : Bool,
    (sharing (r, m)).all (fun s => s.name.move (r, m) == s.triad) ∧ ((sharing (r, m)).map (·.name)).Nodup ∧
      shareNames.all (fun n => (sharing (r, m)).any (·.name == n)) := by
  decide

/-- Symmetric: `u` is among `t`'s twelve exactly when `t` is among `u`'s. -/
theorem sharing_symm : ∀ t ∈ triads, ∀ u ∈ triads,
    (sharing t).any (·.triad == u) = (sharing u).any (·.triad == t) := by
  decide +kernel

/-- H's chord keeps no note and is never among them. -/
theorem H_not_sharing : ∀ r : PC, ∀ m : Bool, (sharing (r, m)).all (·.triad != H (r, m)) := by decide
