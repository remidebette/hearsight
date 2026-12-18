import MusicSpec.Torus
import MusicSpec.Scale

/-!
# The mirror ("negative harmony"), with a movable axis

The spec of `pitch.reflect`, `triads.MIRRORS`, `mirror_of`, `mirror`, `mirror_augmented`, `home_mirror`,
`flip_mirror` and `modes.mirror_mode`. A mirror of the clock swaps two notes `a` and `b` and sends every
note `x` to `a + (b − x)` (`Clock.reflect`): the note as far above `a` as `x` is below `b`. It is
J. Hook's inversion Iₙ with n = a + b, x ↦ n − x, whose axis is at n / 2 (*Exploring Musical Spaces*,
2023, p. 191; on a clock of any size, pp. 213-214). The mirror that swaps the home chord's root and
fifth is what is popularly called "negative harmony": in C, C ↔ G, E ↔ E♭, D ↔ F, A ↔ B♭, B ↔ A♭. The
name and that axis, halfway between the key's root and fifth (between E♭ and E in C), are from
P. Wilkinson's new introduction to E. Levy, *A Theory of Harmony* (new ed., SUNY, 2023; read), p. viii
and pp. x-xi; the name is not Levy's (Wilkinson, p. viii, credits it, as far as he understands, to Steve
Coleman). Levy's own mirror, his polarity, is about the tonic itself, x ↦ −x from the home note: it turns
the major scale into the (descending) Phrygian scale on the same tonic (pp. 16-17). His table of the
chords round C sets G and F minor, F and G minor, D and B♭ minor, B♭ and D minor at the same places on
either side (pp. 27-28), and he prints D7, G B D F, beside D F A♭ C (p. 45). That the mirror swapping C
and G exchanges each of these pairs (`levy_pairs_C`), and that it is his mirror followed by a move
up a fifth (`reflect_root_fifth`, on every clock; `negative_harmony_after_polarity` on the triads), is
our computation, not his statement.

**On every clock** (`Fin n`, proved by `grind`): a mirror swaps its two notes (`reflect_left`,
`reflect_right`), undoes itself (`reflect_reflect`), turns every distance round
(`reflect_sub_reflect`), depends only on the sum of its two notes, and two pairs make the same mirror
exactly when their sums are equal (`reflect_sum`, `reflect_eq_iff`), so a clock of n notes has n
mirrors; a mirror after a mirror is a transposition, by the difference of the sums
(`reflect_reflect_shift`); moving up then mirroring is mirroring then moving down
(`reflect_shift`), and a mirror moved up is the mirror of the moved notes (`shift_reflect`: the
conjugate of a mirror by a transposition); a chord of shape (p, q) becomes the chord of shape (q, p)
on the image of its top note (`reflect_reverses_shape`): on 12 notes major to minor, on 19 notes
(6, 5) to (5, 6); the mirror swapping a note and the note k above it is the mirror through the note alone,
then up k (`reflect_root_fifth`). These are Clock.lean's `flipThrough` (`reflect_eq_flipThrough`), named and shaped
after Mathlib: the mirror swapping `a` and `b` is `Equiv.subLeft (a + b)`, and with `a = b`
`Equiv.pointReflection a` (`Equiv.pointReflection_self`, `Equiv.pointReflection_involutive`).

**On 12 notes** (by `decide`, each statement first brought to the sum of the two notes by
`reflect_sum`): the 12 mirrors (`mirrors`, one per sum, six through notes and six between notes);
the mirror of a triad (`mirror`: its notes mirrored, the image of its fifth the new root) is a triad
of the other kind with exactly the mirrored notes (`mirror_notes`), and undoes itself; it commutes
with P, L and R (`mirror_P`, `mirror_L`, `mirror_R`), so with every word of flips (`mirror_run`, by
induction on the word), and with S, N, H and R′; it keeps the half steps between two chords of the
Cube Dance and the notes two triads share (`mirror_halfSteps`, `mirror_common`); each flip at a triad
is the mirror swapping the two notes it keeps (`flip_is_mirror`: J. Hook's contextual inversions,
pp. 120 and 310; the mirrors and the flips commute, each group the other's centralizer, pp. 328-329,
of which only the commuting is proved here; the converse is proved in `spec/bridge`, `Bridge.commutes_flips_iff`); the mirror sends the augmented triads to augmented
triads, the four once each, and a triad's region to its image's (`mirrorAug`, `mirror_augs`,
`mirror_regionOf`); C's negative harmony, chord by chord (`negative_harmony_C`), E. Levy's pairs
round C (`levy_pairs_C`), and on every triad the mirror of the home note and its fifth as the mirror
through the home note, then a fifth up (`negative_harmony_after_polarity`); a mode's notes mirrored
are the notes of the mode of opposite brightness on the mirrored home note, whatever the mirror
(`mirror_mode`: Lydian ↔ Locrian, major ↔ Phrygian, Mixolydian ↔ minor, Dorian ↔ Dorian), so
with the home chord's root and fifth major and minor swap on the same home note, Lydian and
Phrygian, Mixolydian and Dorian (`home_mirror_mode`); on the torus a mirror is a half turn
(`torus_half_turn`), and on the pads of the Tonnetz layout, over the whole unbounded grid, the
mirror swapping the notes of two pads is the half turn of the grid about the middle of the two pads
(`Pads.tonnetz_half_turn`). What the chords' facts depend on: the 24 triads of 12 notes; on another
clock only `reflect_reverses_shape` is stated.
-/

namespace Clock

/-- The mirror of a clock of `n` notes that swaps `a` and `b`: x ↦ a + (b − x) (the Python's
    `pitch.reflect`, `up(a, between(x, b))`). Mathlib: `Equiv.subLeft (a + b)`. -/
def reflect {n : Nat} [NeZero n] (a b x : Fin n) : Fin n := a + (b - x)

/-- It is the flip through `a` and `b` of `Clock.lean`. -/
theorem reflect_eq_flipThrough {n : Nat} [NeZero n] (a b x : Fin n) : reflect a b x = flipThrough a b x := by
  unfold reflect flipThrough; grind

/-- It sends `a` to `b` … -/
theorem reflect_left {n : Nat} [NeZero n] (a b : Fin n) : reflect a b a = b := by
  unfold reflect; grind

/-- … and `b` to `a`. -/
theorem reflect_right {n : Nat} [NeZero n] (a b : Fin n) : reflect a b b = a := by
  unfold reflect; grind

/-- Through one note, the note stays (Mathlib: `Equiv.pointReflection_self`). -/
theorem reflect_self {n : Nat} [NeZero n] (a : Fin n) : reflect a a a = a := reflect_left a a

/-- A mirror undoes itself (Mathlib: `Equiv.pointReflection_involutive`). -/
theorem reflect_reflect {n : Nat} [NeZero n] (a b x : Fin n) : reflect a b (reflect a b x) = x := by
  unfold reflect; grind

/-- It turns every distance round: from the image of `x` up to the image of `y` is from `y` up to `x`
    (`between (reflect a b x) (reflect a b y) = between y x`). -/
theorem reflect_sub_reflect {n : Nat} [NeZero n] (a b x y : Fin n) : reflect a b y - reflect a b x = x - y := by
  unfold reflect; grind

/-- A mirror depends only on the sum of its two notes: it is the one swapping that sum and 0. -/
theorem reflect_sum {n : Nat} [NeZero n] (a b x : Fin n) : reflect a b x = reflect (a + b) 0 x := by
  unfold reflect; grind

/-- The same, as functions, to rewrite a statement about the mirror swapping `a` and `b` into one about a sum. -/
theorem reflect_fun_sum {n : Nat} [NeZero n] (a b : Fin n) : reflect a b = reflect (a + b) 0 :=
  funext (reflect_sum a b)

/-- Two pairs of notes make the same mirror exactly when their sums are equal: so the mirrors of a clock of `n`
    notes are `n`, one for each sum. -/
theorem reflect_eq_iff {n : Nat} [NeZero n] (a b c d : Fin n) :
    (∀ x, reflect a b x = reflect c d x) ↔ a + b = c + d := by
  constructor
  · intro h
    have h0 := h 0
    unfold reflect at h0
    grind
  · intro h x
    rw [reflect_sum a b, reflect_sum c d, h]

/-- A mirror after a mirror is a transposition, by the difference of their sums: the one swapping `c` and `d`,
    then the one swapping `a` and `b`, move every note up by a + b − (c + d). -/
theorem reflect_reflect_shift {n : Nat} [NeZero n] (a b c d x : Fin n) :
    reflect a b (reflect c d x) = shift ((a + b) - (c + d)) x := by
  unfold reflect shift; grind

/-- Moving up by `k` then mirroring is mirroring then moving down by `k`. -/
theorem reflect_shift {n : Nat} [NeZero n] (a b k x : Fin n) : reflect a b (shift k x) = shift (0 - k) (reflect a b x) := by
  unfold reflect shift; grind

/-- A mirror is the same in every key: moved up by `k`, the image is the image by the mirror of the two notes moved
    up (a transposition, a mirror, the transposition back: the mirror of the moved notes). -/
theorem shift_reflect {n : Nat} [NeZero n] (a b k x : Fin n) :
    shift k (reflect a b x) = reflect (shift k a) (shift k b) (shift k x) := by
  unfold reflect shift; grind

/-- A chord of shape (p, q), the notes r, r + p, r + p + q, becomes the chord of shape (q, p) on the image of its top
    note: on 12 notes a major triad (4, 3) becomes a minor one (3, 4) and back, on 19 notes (6, 5) becomes (5, 6). -/
theorem reflect_reverses_shape {n : Nat} [NeZero n] (a b r p q : Fin n) :
    reflect a b (r + p) = reflect a b (r + p + q) + q ∧ reflect a b r = reflect a b (r + p + q) + q + p := by
  unfold reflect; constructor <;> grind

/-- The mirror swapping a note `a` and the note `k` above it is the mirror through `a` alone, then a move up by `k`:
    the mirror swapping the home note and its fifth ("negative harmony") is E. Levy's mirror about the tonic (his
    polarity, *A Theory of Harmony*, 2023, pp. 15-17), then up a fifth. Our computation, on every clock. -/
theorem reflect_root_fifth {n : Nat} [NeZero n] (a k x : Fin n) : reflect a (a + k) x = shift k (reflect a a x) := by
  unfold reflect shift; grind

end Clock

namespace Mirror

open Clock

/-! ## The 12 mirrors -/

/-- On 12 notes, one pair for each mirror: through each note from C to F, and between it and the note a half
    step up (the Python's `triads.MIRRORS`): (C, C), (C, C♯), (C♯, C♯), … (F, F♯). -/
def mirrors : List (PC × PC) :=
  (List.range 6).flatMap fun k => [(Fin.ofNat 12 k, Fin.ofNat 12 k), (Fin.ofNat 12 k, Fin.ofNat 12 k + 1)]

/-- The pair of `mirrors` that makes the same mirror as the one swapping `a` and `b` (the Python's `mirror_of`). -/
def mirrorOf (a b : PC) : PC × PC := (mirrors.find? fun m => reflect m.1 m.2 0 == reflect a b 0).getD (0, 0)

/-- `mirrorOf` sees the two notes only through their sum. -/
theorem mirrorOf_sum (a b : PC) : mirrorOf a b = mirrorOf (a + b) 0 := by
  simp only [mirrorOf, reflect_fun_sum a b]

/-- The 12 mirrors are different, and every pair of notes makes one of them, the one `mirrorOf` gives. -/
theorem mirrors_twelve : mirrors.length = 12 ∧ (mirrors.map fun m => reflect m.1 m.2 0).Nodup ∧
    ∀ a b : PC, mirrorOf a b ∈ mirrors ∧ ∀ x : PC, reflect (mirrorOf a b).1 (mirrorOf a b).2 x = reflect a b x := by
  refine ⟨by decide, by decide, ?_⟩
  intro a b
  rw [mirrorOf_sum, reflect_fun_sum a b]
  generalize a + b = s
  revert s
  decide

/-! ## The mirror of a chord -/

/-- A triad's mirror image (the Python's `triads.mirror`): the image of its fifth is the new root, and the kind
    changes. With C and G: C ↦ Cm, Dm ↦ B♭, G ↦ Fm. -/
def mirror (a b : PC) (t : Triad) : Triad := (reflect a b (t.1 + 7), !t.2)

/-- `mirror` sees the two notes only through their sum. -/
theorem mirror_sum (a b : PC) : mirror a b = mirror (a + b) 0 := by
  funext t; simp only [mirror, reflect_fun_sum a b]

/-- Its notes are the triad's notes mirrored, read the other way (the top note first), and it is of the other
    kind: a mirror sends major triads to minor ones and back. -/
theorem mirror_notes : ∀ a b : PC, ∀ r : PC, ∀ m : Bool,
    (notes (r, m)).map (reflect a b) = (notes (mirror a b (r, m))).reverse ∧ (mirror a b (r, m)).2 = !m := by
  intro a b; rw [mirror_sum, reflect_fun_sum a b]; generalize a + b = s; revert s; decide

/-- The mirror of a triad undoes itself. -/
theorem mirror_mirror : ∀ a b : PC, ∀ r : PC, ∀ m : Bool, mirror a b (mirror a b (r, m)) = (r, m) := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide

/-- The mirror commutes with each flip: the flip of the mirror image is the mirror image of the flip. -/
theorem mirror_P : ∀ a b : PC, ∀ r : PC, ∀ m : Bool, mirror a b (P (r, m)) = P (mirror a b (r, m)) := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide
theorem mirror_L : ∀ a b : PC, ∀ r : PC, ∀ m : Bool, mirror a b (L (r, m)) = L (mirror a b (r, m)) := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide
theorem mirror_R : ∀ a b : PC, ∀ r : PC, ∀ m : Bool, mirror a b (R (r, m)) = R (mirror a b (r, m)) := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide

/-- So with each flip by letter. -/
theorem mirror_apply (a b : PC) (o : Op) (t : Triad) : mirror a b (o.apply t) = o.apply (mirror a b t) := by
  obtain ⟨r, m⟩ := t
  cases o
  · exact mirror_P a b r m
  · exact mirror_L a b r m
  · exact mirror_R a b r m

/-- And with every word of flips, however long: by induction on the word, from the three flips. -/
theorem mirror_run (a b : PC) (w : List Op) : ∀ t : Triad, mirror a b (run w t) = run w (mirror a b t) := by
  induction w with
  | nil => intro t; rfl
  | cons o w ih =>
    intro t
    show mirror a b (run w (o.apply t)) = run w (o.apply (mirror a b t))
    rw [ih, mirror_apply]

/-- And with the three chains S, N, H and with R′. -/
theorem mirror_SNH : ∀ a b : PC, ∀ r : PC, ∀ m : Bool,
    mirror a b (S (r, m)) = S (mirror a b (r, m)) ∧ mirror a b (N (r, m)) = N (mirror a b (r, m)) ∧
      mirror a b (H (r, m)) = H (mirror a b (r, m)) ∧ mirror a b (RPrime (r, m)) = RPrime (mirror a b (r, m)) := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide

/-- An augmented triad's mirror image (the Python's `mirror_augmented`): the augmented triad of its low note's
    image. -/
def mirrorAug (a b : PC) (x : Aug) : Aug := augOf (reflect a b (Fin.ofNat 12 x.val))

theorem mirrorAug_sum (a b : PC) : mirrorAug a b = mirrorAug (a + b) 0 := by
  funext x; simp only [mirrorAug, reflect_fun_sum a b]

/-- A chord of the Cube Dance mirrored: a triad by `mirror`, an augmented triad by `mirrorAug`. -/
def mirrorChord (a b : PC) : Trichord → Trichord
  | .inl t => .inl (mirror a b t)
  | .inr x => .inr (mirrorAug a b x)

theorem mirrorChord_sum (a b : PC) : mirrorChord a b = mirrorChord (a + b) 0 := by
  funext c; cases c <;> simp only [mirrorChord, mirror_sum a b, mirrorAug_sum a b]

/-- The mirror sends each augmented triad to an augmented triad with exactly the mirrored notes, the four once
    each, and a triad's region (its augmented triad, `regionOf`) to the region of its image. -/
theorem mirror_augs : ∀ a b : PC,
    (∀ x : Aug, Pads.samePCs ((augNotes x).map (reflect a b)) (augNotes (mirrorAug a b x)) = true) ∧
      (augs.map (mirrorAug a b)).isPerm augs = true ∧
      ∀ r : PC, ∀ m : Bool, regionOf (mirror a b (r, m)) = mirrorAug a b (regionOf (r, m)) := by
  intro a b; rw [mirror_sum, mirrorAug_sum, reflect_fun_sum a b]; generalize a + b = s; revert s; decide

/-- The mirror keeps how far apart two chords of the Cube Dance are, in half steps. -/
theorem mirror_halfSteps : ∀ a b : PC, ∀ c ∈ dance, ∀ d ∈ dance,
    halfSteps (mirrorChord a b c) (mirrorChord a b d) = halfSteps c d := by
  intro a b; rw [mirrorChord_sum]; generalize a + b = s; revert s; decide +kernel

/-- And how many notes two triads share. -/
theorem mirror_common : ∀ a b : PC, ∀ u ∈ triads, ∀ v ∈ triads, common (mirror a b u) (mirror a b v) = common u v := by
  intro a b; rw [mirror_sum]; generalize a + b = s; revert s; decide +kernel

/-! ## The flips are mirrors that move with the chord -/

/-- At every triad, each flip is the mirror swapping the two notes it keeps (`held`, in the triad's order: the
    Python's `flip_mirror`): P its root and fifth, L a major triad's third and fifth and a minor one's root and
    third, R a major triad's root and third and a minor one's third and fifth. -/
theorem flip_is_mirror : ∀ o ∈ [Op.P, .L, .R], ∀ r : PC, ∀ m : Bool,
    o.apply (r, m) = mirror ((held (r, m) (o.apply (r, m))).getD 0 0) ((held (r, m) (o.apply (r, m))).getD 1 0) (r, m) := by
  decide

/-- So P is the mirror of the home chord, the one swapping its root and fifth (the Python's `home_mirror`). -/
theorem P_is_home_mirror : ∀ r : PC, ∀ m : Bool, P (r, m) = mirror r (r + 7) (r, m) := by decide

/-- C's negative harmony, the mirror swapping C and G: C ↔ Cm, Dm ↔ B♭, Em ↔ A♭, F ↔ Gm, G ↔ Fm, Am ↔ E♭;
    B diminished (B D F) goes to D diminished (D F A♭); G7 (G B D F) to the notes C A♭ F D, F minor sixth. -/
theorem negative_harmony_C :
    [(0, true), (2, false), (4, false), (5, true), (7, true), (9, false)].map (mirror 0 7) =
      [(0, false), (10, true), (8, true), (7, false), (5, false), (3, true)] ∧
      ([11, 2, 5] : List PC).map (reflect 0 7) = [8, 5, 2] ∧ ([7, 11, 2, 5] : List PC).map (reflect 0 7) = [0, 8, 5, 2] := by
  decide

/-- E. Levy's pairs round C (*A Theory of Harmony*, 2023: his table, pp. 27-28, and D7 beside −S7, p. 45) are
    exchanged by the mirror swapping C and G: G ↔ Fm, F ↔ Gm, D ↔ B♭m, B♭ ↔ Dm, and G7 (G B D F) goes to D F A♭ C.
    That the mirror exchanges them is our computation. -/
theorem levy_pairs_C :
    [(7, true), (5, true), (2, true), (10, true)].map (mirror 0 7) = [(5, false), (7, false), (10, false), (2, false)] ∧
      ([7, 11, 2, 5] : List PC).map (reflect 0 7) = [0, 8, 5, 2] := by
  decide

/-- On every triad, the mirror swapping a home note and its fifth is the mirror through the home note alone (E. Levy's
    polarity, *A Theory of Harmony*, 2023, pp. 15-17: C major ↔ F minor about C), then a fifth up: C major goes to
    F minor, then to C minor. Our computation. -/
theorem negative_harmony_after_polarity : ∀ h r : PC, ∀ m : Bool, mirror h (h + 7) (r, m) = T 7 (mirror h h (r, m)) := by
  decide

/-! ## The modes in the mirror -/

/-- Where the mirror sends the mode of brightness `m` on `home` (the Python's `modes.mirror_mode`): the mirrored home
    note, and the brightness read backwards, 6 − m. -/
def mirrorMode (a b home : PC) (m : Nat) : PC × Nat := (reflect a b home, 6 - m)

/-- A mode's notes mirrored are exactly the notes of the mode of opposite brightness on the mirrored home note,
    whatever the mirror: Lydian ↔ Locrian, major ↔ Phrygian, Mixolydian ↔ minor, Dorian ↔ Dorian. -/
theorem mirror_mode : ∀ a b home : PC, ∀ m : Fin 7,
    Pads.samePCs ((modeSteps m.val).map fun d => reflect a b (home + d))
      ((modeSteps (mirrorMode a b home m.val).2).map fun d => (mirrorMode a b home m.val).1 + d) = true := by
  intro a b; simp only [mirrorMode, reflect_fun_sum a b]; generalize a + b = s; revert s; decide

/-- With the home chord's root and fifth, on the same home note: major and minor swap, Lydian and Phrygian,
    Mixolydian and Dorian (the mode of brightness m, 1 to 6, goes to 7 − m). Locrian has no perfect fifth; with the
    fifth of its own chord (B and F for B Locrian) it keeps its notes. -/
theorem home_mirror_mode : ∀ home : PC,
    (∀ m : Fin 7, m.val ≠ 0 → Pads.samePCs ((modeSteps m.val).map fun d => reflect home (home + 7) (home + d))
      ((modeSteps (7 - m.val)).map fun d => home + d) = true) ∧
      Pads.samePCs ((modeSteps 0).map fun d => reflect home (home + 6) (home + d)) ((modeSteps 0).map fun d => home + d) = true := by
  decide

/-! ## On the torus and on the pads: a half turn -/

/-- On the torus (Torus.lean) the mirror is a half turn: the place of a note's image is the place of the first note
    plus the place of the second minus its own, round each circle. -/
theorem torus_half_turn : ∀ a b x : PC,
    (Torus.pos (reflect a b x)).1 = (Torus.pos a).1 + ((Torus.pos b).1 - (Torus.pos x).1) ∧
      (Torus.pos (reflect a b x)).2 = (Torus.pos a).2 + ((Torus.pos b).2 - (Torus.pos x).2) := by
  decide

end Mirror

namespace Pads

/-- On the Tonnetz layout, over the whole unbounded grid of pads: the mirror swapping the notes of pads (i, j) and
    (k, l) sends the note of pad (p, q) to the note of pad (i + k − p, j + l − q), the half turn of the grid about the
    middle of the two pads (a pad itself when they are one, the middle of a side or of two pads otherwise). -/
theorem tonnetz_half_turn (i j k l p q : Int) :
    pcOf (tonnetzPad (i + k - p) (j + l - q)) =
      Clock.reflect (pcOf (tonnetzPad i j)) (pcOf (tonnetzPad k l)) (pcOf (tonnetzPad p q)) := by
  apply Fin.ext
  simp only [pcOf, Clock.reflect, tonnetzPad, padNote, Fin.val_add, Fin.sub_def]
  omega

end Pads
