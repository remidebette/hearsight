import MusicSpec.Triads

/-!
# A clock of any size

The rest of the spec is about 12 notes. This file states what does not depend on the 12: the laws of
transposing and mirroring on a clock of `n` notes (`Fin n`), so that they are already proved for 19,
24 or 31 notes to the octave. Then it ties them to the 12-note definitions, and records what changes
on a 24-note clock (quarter tones), where a half step is 2 steps and a fifth 14.

Transposition itself (`shift`, `shiftRoot`) and the laws of adding distances (`add_left_inj`,
`add_sub_add_right_eq_sub`, …) are in `ClockLaws.lean`, which the 12-note files import: their
12-note facts are instances of those laws.

Method: the laws for every `n` are equations in the arithmetic of `Fin n` and are proved by `grind`
(`decide` cannot list the cases of every clock at once). The facts about one clock, 12 or 24, are
proved by `decide`, like the rest of the spec. Limit: only equations are stated for every `n`.
Statements about a clock as a whole (which steps reach every note, how many moves there are) are
proved here for 12 and 24 only; for every `n` they need a theory of divisibility in `Fin n` that
core Lean does not have (Mathlib does: `ZMod`, `DihedralGroup`). One is proved for every `n`, in
whole numbers rather than in `Fin n`, with core Lean's `Nat.gcd`: after how many steps of k the
same note comes back (`comesBack`, n / gcd(n, k): the order of k in `ZMod n`, Mathlib's
`addOrderOf`).
-/

namespace Clock

/-- The mirror of the clock: x ↦ −x. -/
def mirror {n : Nat} [NeZero n] (x : Fin n) : Fin n := 0 - x

/-- The mirror image of `x` through two held notes: h₁ + h₂ − x (the flip of `isFlip`). -/
def flipThrough {n : Nat} [NeZero n] (h₁ h₂ x : Fin n) : Fin n := h₁ + h₂ - x

/-! ## Laws that hold on every clock -/

/-- Transposing twice is transposing by the sum. -/
theorem shift_shift {n : Nat} (a b x : Fin n) : shift a (shift b x) = shift (b + a) x := by
  unfold shift; grind

/-- The mirror undoes itself. -/
theorem mirror_mirror {n : Nat} [NeZero n] (x : Fin n) : mirror (mirror x) = x := by
  unfold mirror; grind

/-- Transposing up then mirroring is mirroring then transposing down: the rule that makes the
    transpositions and mirrors a dihedral group (the symmetries of an n-sided polygon). -/
theorem mirror_shift {n : Nat} [NeZero n] (k x : Fin n) :
    mirror (shift k x) = shift (mirror k) (mirror x) := by
  unfold mirror shift; grind

/-- A flip through two held notes undoes itself. -/
theorem flipThrough_flipThrough {n : Nat} [NeZero n] (h₁ h₂ x : Fin n) :
    flipThrough h₁ h₂ (flipThrough h₁ h₂ x) = x := by
  unfold flipThrough; grind

/-- A flip is the same in every key: transposing the three notes transposes the result. -/
theorem flipThrough_shift {n : Nat} [NeZero n] (k h₁ h₂ x : Fin n) :
    flipThrough (shift k h₁) (shift k h₂) (shift k x) = shift k (flipThrough h₁ h₂ x) := by
  unfold flipThrough shift; grind

/-- Two flips through fixed notes, one after the other, are a transposition of the notes: flipping through
    c and d, then through a and b, moves every note up by a + b − c − d, whatever the note. This is why alternating two flips moves
    a chord by the same step each time round (from a major triad, on 12 notes: P then L a major third down,
    P then R a minor third up, L then R a fifth up; from a minor triad the same steps the other way), and
    why `comesBack` of that step gives a cycle's length. -/
theorem flipThrough_flipThrough_shift {n : Nat} [NeZero n] (a b c d x : Fin n) :
    flipThrough a b (flipThrough c d x) = shift (a + b - c - d) x := by
  unfold flipThrough shift; grind

/-- Three flips one after the other are one flip: through e and f, then c and d, then a and b is
    through a + b − c − d + e and f. So a chain of three flips undoes itself, as one flip does: S, N and
    H (Augmented.lean), on every clock. -/
theorem three_flips_are_a_flip {n : Nat} [NeZero n] (a b c d e f x : Fin n) :
    flipThrough a b (flipThrough c d (flipThrough e f x)) = flipThrough (a + b - c - d + e) f x := by
  unfold flipThrough; grind

/-- A chord mirrored through one note, the same note twice (`flipThrough k k`): a chord of shape (a, b),
    r, r + a, r + a + b, becomes the chord of shape (b, a) on k + k − (r + a + b), its notes in the
    other order. When k is one of its notes, that note stays (k + k − k = k) and the other two move
    the same distance, one each way. On 12 notes the shapes (4, 3) and (3, 4) are major and minor, and
    the mirrors through the root, the third and the fifth of a major triad are N, S and R′
    (Sharing.lean, `corners_are_mirrors`); on 19 notes the same three mirrors turn (6, 5) into (5, 6). -/
theorem mirror_reverses_shape {n : Nat} [NeZero n] (r a b k : Fin n) :
    flipThrough k k (r + a + b) = k + k - (r + a + b) ∧
      flipThrough k k (r + a) = k + k - (r + a + b) + b ∧
      flipThrough k k r = k + k - (r + a + b) + b + a ∧ flipThrough k k k = k := by
  unfold flipThrough; refine ⟨?_, ?_, ?_, ?_⟩ <;> grind

/-- Three equal steps that make the octave come round: moved up by its step, a chord of three notes
    that far apart is itself again, so it is the same chord from each of its notes. On 12 notes the
    augmented triad (steps of 4), on 24 notes steps of 8 (`equal_steps_12_24`). -/
theorem equal_steps_come_round {n : Nat} [NeZero n] (r a : Fin n) (h : a + a + a = 0) : r + a + a + a = r := by
  grind

theorem equal_steps_12_24 : (4 : Fin 12) + 4 + 4 = 0 ∧ (8 : Fin 24) + 8 + 8 = 0 := by decide

/-- A triad of shape (a, b) is root, root + a, root + a + b. Holding the root and the top note and
    flipping the middle one gives the shape (b, a): on 12 notes major (4, 3) becomes minor (3, 4),
    on 19 notes major (6, 5) becomes minor (5, 6). This is P on every clock. -/
theorem parallel_swaps_shape {n : Nat} [NeZero n] (r a b : Fin n) :
    flipThrough r (r + a + b) (r + a) = r + b := by
  unfold flipThrough; grind

/-- A triad of two equal thirds (a, a) is its own parallel: on 24 notes the neutral triad (7, 7),
    whose third lies between the major and the minor one, is neither major nor minor. -/
theorem even_shape_is_own_parallel {n : Nat} [NeZero n] (r a : Fin n) :
    flipThrough r (r + a + a) (r + a) = r + a := parallel_swaps_shape r a a

/-! ## The 12-note spec is the case n = 12 -/

/-- `T` is `shift` on the root: it is defined so (`shiftRoot`). -/
theorem T_is_shift : ∀ k r : PC, ∀ m : Bool, T k (r, m) = (shift k r, m) := fun _ _ _ => rfl

/-- `I` is `mirror` on the root, then down a fifth (the mirrored chord is named by its lowest note). -/
theorem I_is_mirror : ∀ r : PC, ∀ m : Bool, I (r, m) = (mirror r - 7, !m) := by decide

/-- P moves the third of a triad by `flipThrough` its root and fifth. -/
theorem P_is_flipThrough : ∀ r : PC, flipThrough r (r + 7) (r + 4) = r + 3 := by decide

/-- Going up by fifths reaches every one of the 12 notes: the circle of fifths. -/
theorem fifths_reach_all_12 : ∀ x : Fin 12, ∃ m : Fin 12, 7 * m = x := by decide

/-- The Chinese remainder theorem for 12 = 3 × 4, read backwards: a distance is rebuilt from its
    remainders by 3 and by 4. A major third up, 4, is 1 on the 3-clock and 0 on the 4-clock; a minor
    third down, 9, is 0 and 1 (Mathlib: `ZMod.chineseRemainder`). -/
theorem chineseRemainder_12 :
    ∀ x : Fin 12, Fin.ofNat 12 (4 * (x.val % 3) + 9 * (x.val % 4)) = x := by decide

/-! ## How soon a step brings the same note back -/

/-- After how many steps of `k` semitones the same note comes back on a clock of `n` notes: n divided by
    the greatest common divisor of n and k (`comes_back` in hearsight/best_layout.py). A line of pads a
    step of k apart names this many notes before one comes back. -/
def comesBack (n : Nat) (k : Int) : Nat := n / Nat.gcd n k.natAbs

/-- On every clock, that many steps of `k` come back to the same note: they are a whole number of
    octaves. -/
theorem comesBack_returns (n : Nat) (k : Int) : (n : Int) ∣ (comesBack n k : Int) * k := by
  rw [Int.ofNat_dvd_left, Int.natAbs_mul, Int.natAbs_natCast]
  unfold comesBack
  generalize k.natAbs = a
  refine ⟨a / Nat.gcd n a, ?_⟩
  rw [Nat.div_mul_right_comm (Nat.gcd_dvd_left n a), Nat.mul_div_assoc n (Nat.gcd_dvd_right n a)]

/-- And no fewer: any number of steps of `k` that comes back to the same note is a multiple of it. -/
theorem comesBack_least (n : Nat) (k : Int) (m : Nat) (hn : 0 < n) (h : (n : Int) ∣ (m : Int) * k) :
    comesBack n k ∣ m := by
  rw [Int.ofNat_dvd_left, Int.natAbs_mul, Int.natAbs_natCast] at h
  unfold comesBack
  generalize k.natAbs = a at h ⊢
  have hg : 0 < Nat.gcd n a := Nat.gcd_pos_of_pos_left a hn
  have h2 : n ∣ m * Nat.gcd n a := by
    have := Nat.dvd_gcd h (Nat.dvd_mul_left n m)
    rwa [Nat.gcd_mul_left, Nat.gcd_comm] at this
  apply Nat.dvd_of_mul_dvd_mul_right hg
  rwa [Nat.div_mul_cancel (Nat.gcd_dvd_left n a)]

/-- It is at least one step. -/
theorem comesBack_pos (n : Nat) (k : Int) (hn : 0 < n) : 0 < comesBack n k :=
  Nat.div_pos (Nat.le_of_dvd hn (Nat.gcd_dvd_left _ _)) (Nat.gcd_pos_of_pos_left _ hn)

/-- On 12 notes: a fifth (7 or 5) and a half step come back after 12 steps, a major third after 3, a
    minor third (3, or 3 down) after 4, the tritone after 2. On 24 notes a fifth (14) after 12. -/
theorem comes_back_12 :
    comesBack 12 7 = 12 ∧ comesBack 12 5 = 12 ∧ comesBack 12 1 = 12 ∧ comesBack 12 4 = 3 ∧
      comesBack 12 3 = 4 ∧ comesBack 12 (-3) = 4 ∧ comesBack 12 6 = 2 ∧ comesBack 24 14 = 12 := by decide

/-! ## The cycles of two flips, on 12 notes -/

/-- The three cycles, by their two flips, the one taken first first (the Python's `triads.PAIRS`). -/
def flipPairs : List (Op × Op) := [(.P, .L), (.P, .R), (.L, .R)]

/-- How far two flips move C major's root: P then L 8 (a major third down), P then R 3 (a minor third
    up), L then R 7 (a fifth up) (the Python's `triads.moved_by`). -/
def movedBy (x y : Op) : Int := ((run [x, y] (0, true)).1.val : Int)

/-- On 12 notes, two flips one after the other move a major triad's root up by `movedBy` and a minor triad's
    root down by the same step, each keeping its kind: not a transposition of the triads but J. Hook's schritt
    ⟨+, k, −k⟩ ("Uniform Triadic Transformations", JMT 46, 2002, p. 74; L then R is S₇, p. 120 note 15). -/
theorem two_flips_transpose : ∀ p ∈ flipPairs, ∀ r : PC,
    run [p.1, p.2] (r, true) = T (Fin.ofNat 12 (movedBy p.1 p.2).toNat) (r, true) ∧
      run [p.1, p.2] (r, false) = T (0 - Fin.ofNat 12 (movedBy p.1 p.2).toNat) (r, false) := by
  decide

/-- A cycle has twice as many triads as the step two flips make takes to come back to its note: P and
    L 2 × 3, P and R 2 × 4, L and R 2 × 12, from every triad. -/
theorem cycle_length_comesBack : ∀ p ∈ flipPairs, ∀ r : PC, ∀ m : Bool,
    cycleLength p.1 p.2 (r, m) = 2 * comesBack 12 (movedBy p.1 p.2) := by
  decide +kernel

/-- So the 24 triads make 24 / length cycles: 4, 3 and 1. -/
theorem cycles_count : ∀ p ∈ flipPairs,
    (Op.cycles p.1 p.2).length * (2 * comesBack 12 (movedBy p.1 p.2)) = 24 := by
  decide +kernel

/-! ## What changes with 24 notes (quarter tones) -/

/-- The 12 notes sit inside the 24 as the even steps, and adding distances agrees. -/
theorem twelve_inside_24 : ∀ a b : Fin 12,
    Fin.ofNat 24 (2 * (a + b).val) = Fin.ofNat 24 (2 * a.val) + Fin.ofNat 24 (2 * b.val) := by decide

/-- A fifth is 14 of the 24 steps, and going up by fifths reaches only the even steps: the 12 usual
    notes. The 12 quarter-tone notes have a circle of fifths of their own. -/
theorem fifths_reach_half_of_24 : ∀ x : Fin 24, (∃ m : Fin 24, 14 * m = x) ↔ x.val % 2 = 0 := by
  decide

/-- A neutral third is 7 of the 24 steps, and going up by neutral thirds reaches all 24 notes. -/
theorem neutral_thirds_reach_all_24 : ∀ x : Fin 24, ∃ m : Fin 24, 7 * m = x := by decide

/-- The Exquis pads' two diagonals (a minor and a major third: 6 and 8 of the 24 steps) reach only
    the even steps too; so does the sideways half step (2 steps). A 24-note layout needs another
    step. -/
theorem thirds_reach_half_of_24 :
    ∀ x : Fin 24, (∃ u v : Fin 24, 6 * u + 8 * v = x) ↔ x.val % 2 = 0 := by decide +kernel

/-- 24 = 3 × 8: the two small clocks have 3 and 8 places, and the two distances that rebuild a
    position are 16 (a major third down: 1 on the 3-clock, 0 on the 8-clock) and 9 (0 and 1). -/
theorem chineseRemainder_24 :
    ∀ x : Fin 24, Fin.ofNat 24 (16 * (x.val % 3) + 9 * (x.val % 8)) = x := by decide

end Clock
