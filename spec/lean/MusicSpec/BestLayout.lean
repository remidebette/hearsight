import MusicSpec.Pads

/-!
# Which layout of the device is best

The spec of `hearsight/best_layout.py`. A layout of the device (the Exquis, `Pads.window`) is two
whole numbers of semitones: `p`, the step up-right ("4st" in the Exquis app), and `q`, the step
up-left ("3st"); pad (a, b) plays `p·a + q·b` (`Pads.padNote`). How the device is held (`Pads.turn`)
does not change which note is on which pad, so it enters no measure: it only decides which way runs
left to right. Four measures of a layout, over the 61 pads:

  range           the highest note minus the lowest (`Pads.span`)
  distinct        how many different notes (`Pads.distinct`)
  complete range  the longest run of semitones in a row that are all on some pad: the range where any
                  melody fits (`complete`)
  hand variety    for each pad, how many of the clock's notes are on the device's pads at most two
                  steps from it (the pad and up to 18 around it), summed over the 61 pads (`hand`)

The first three do not depend on the size of the clock; the hand variety does (`n` notes, 12 here).

What is proved, for all whole numbers p and q:
- the hand variety only depends on p and q round the clock (`hand_mod`), and on 12 notes it is at
  most 670, reached by 16 pairs of steps round the clock (`hand_le_670`, `hand_eq_670_iff`);
- complete range ≤ distinct ≤ 61 (`complete_le_distinct`, `distinct_le_61`);
- steps of more than 20 semitones together (|p| + |q| > 20) leave no 12 semitones in a row on the
  device, so the complete range is at most 11 (`complete_le_11_of_far`): the lemma that reduces
  every other statement to the 841 layouts with |p| + |q| ≤ 20;
- the complete range is 61 exactly for the eight layouts (±5, ±6) and (±6, ±5) (`complete_eq_61_iff`);
- the balance: a complete range over 53 costs the hand (at most 522 of the 670: `hand_le_522_of_long`),
  and with the most notes under the hand (670) the complete range is at most 53, reached exactly by
  the tilted Tonnetz (7, 4), the layout with its thirds swapped (4, 7) and both upside down
  (`complete_le_53_of_hand`, `complete_eq_53_iff`);
- which layouts are a Tonnetz (the three directions up-right, up-left and right a fifth, a major
  third and a minor third, up or down), listed for steps within an octave (`tonnetz_layouts`), and the
  4th-across Tonnetz (5, −4) is the tilted Tonnetz with every direction reversed
  (`fourth_across_reversed`), its triangles still major and minor triads (`fourth_across_up_triangle`,
  `fourth_across_down_triangle`);
- the measures of the layouts named in `hearsight/pads.py` (`named_measures`), and the 4th-across
  Tonnetz's notes: 41 on one pad, 10 on two, none on three (`fourth_across_pads`).

The measures are tied to their meaning both ways: `complete` is a run of that many semitones on the
pads (`run_of_complete`) and every run on the pads is at most `complete` (`run_le_complete`);
`underHand` counts the notes of the clock that some pad within two steps plays (`underHand_eq`). So
the results are said of runs themselves: with 670 notes under the hand no 54 semitones in a row are on
the pads (`no_longer_run`), 54 in a row leave at most 522 (`long_run_costs_hand`), and steps of more
than 20 together leave no 12 in a row (`no_octave_run_of_far`).

Method: the lemma for |p| + |q| > 20 is an argument, for every p and q. Suppose 12 semitones in a
row, n to n + 11, are on pads P₀ … P₁₁. Each step Pᵢ₊₁ − Pᵢ = (x, y) plays one semitone
(p·x + q·y = 1) and stays within the device (|x + y| ≤ 10, |x − y| ≤ 10). Two such steps are the
same: their difference (Δa, Δb) plays nothing, and with k = y·Δa − x·Δb one gets Δa = q·k and
Δb = −p·k, so Δa − Δb = k(p + q) and Δa + Δb = k(q − p); both are at most 20 in size, so k ≠ 0 would
give |p + q| ≤ 20 and |p − q| ≤ 20, that is |p| + |q| ≤ 20 (`same_semitone_step`). So all eleven
steps are one step d, P₁₁ = P₀ + 11·d, and two pads of the device 11·d apart force d = 0, which
plays no semitone. The rest is a computation by the kernel (`decide +kernel`) on the 841 layouts
with |p| + |q| ≤ 20 and on the 144 pairs of steps round the clock, joined to every p and q by
`hand_mod` and that lemma. The ring identities are `grind`'s, the rest `omega`. For the kernel's
sake the notes present are held as the bits of one number (`bits`, `heard`), whose operations it
computes quickly; `mem_of_present` ties a bit back to a note of the list. The file builds in about
70 s, most of it the 144 hand varieties and the complete range of the 841 layouts.

Limits: the device's pads are a fact of the instrument (`Pads.window`); the reach of a hand (two
steps) is a choice of this measure, not a fact about hands.
-/

namespace BestLayout

open Pads

/-! ## The four measures -/

/-- The whole numbers lo, lo + 1, …, lo + k − 1. -/
def ints (lo : Int) (k : Nat) : List Int := (List.range k).map fun (i : Nat) => lo + (i : Int)

theorem mem_ints {lo x : Int} {k : Nat} (h₁ : lo ≤ x) (h₂ : x < lo + k) : x ∈ ints lo k :=
  List.mem_map.mpr ⟨(x - lo).toNat, List.mem_range.mpr (by omega), by omega⟩

/-- The notes of `ns` from `lo` up, as the bits of one number: bit t is set for the note lo + t. (The
    kernel computes with such numbers quickly; a list would be searched note by note.) -/
def bits (ns : List Int) (lo : Int) : Nat :=
  ns.foldl (fun m x => if lo ≤ x then m ||| 1 <<< (x - lo).toNat else m) 0

/-- Whether the note `x` is among those `bits` holds. -/
def present (m : Nat) (lo x : Int) : Bool := decide (lo ≤ x) && m.testBit (x - lo).toNat

/-- How many semitones in a row, from `n` up, are present, counting at most `fuel`. -/
def runFrom (m : Nat) (lo n : Int) : Nat → Nat
  | 0 => 0
  | k + 1 => if present m lo n then runFrom m lo (n + 1) k + 1 else 0

/-- The lowest of the notes (0 for none). -/
def lowest (ns : List Int) : Int := ns.foldl min (ns.headD 0)

/-- The longest run of semitones in a row among `ns`, counted from each note whose half step below is
    not among them, up to `fuel` notes. -/
def longestRun (ns : List Int) (fuel : Nat) : Nat :=
  let lo := lowest ns
  let m := bits ns lo
  ns.foldl (fun best n => if present m lo (n - 1) then best else max best (runFrom m lo n fuel)) 0

/-- The complete range: the longest run of semitones in a row that are all on some pad. A run holds
    at most 61 notes, the device's pads. -/
def complete (p q : Int) : Nat := longestRun (windowNotes p q) 61

/-- How many steps apart two pads are, for the difference between them: the six neighbours are 1
    away, the pads around them 2. -/
def stepsAway (s : Step) : Nat := max (max s.1.natAbs s.2.natAbs) (s.1 + s.2).natAbs

/-- The 19 differences of at most two steps: a pad, its six neighbours, the twelve around them. -/
def withinTwo : List Step :=
  ((ints (-2) 5).flatMap fun a => (ints (-2) 5).map fun b => (a, b)).filter fun s => stepsAway s ≤ 2

/-- The device's pads at most two steps from pad `P`. -/
def nearby (P : Step) : List Step := (withinTwo.map fun s => (P.1 + s.1, P.2 + s.2)).filter onDevice

/-- The notes of a clock of `n` on the device's pads at most two steps from pad `P`, as the bits of
    one number: bit i for the note i steps round the clock from pad 0's. -/
def heard (n : Nat) (p q : Int) (P : Step) : Nat :=
  (nearby P).foldl (fun m R => m ||| 1 <<< (padNote p q R.1 R.2 % (n : Int)).toNat) 0

/-- How many of a clock of `n` notes are under the hand at pad `P`: on the device's pads at most two
    steps away. -/
def underHand (n : Nat) (p q : Int) (P : Step) : Nat := (List.range n).countP fun i => (heard n p q P).testBit i

/-- The hand variety: the notes under the hand at each pad, summed over the 61 pads (the average is
    this over 61). -/
def hand (n : Nat) (p q : Int) : Nat := (window.map (underHand n p q)).sum

/-! ## The hand variety goes round the clock -/

theorem padNote_mod (n : Int) (p q a b : Int) : padNote p q a b % n = padNote (p % n) (q % n) a b % n := by
  have hp := Int.emod_add_ediv_mul p n
  have hq := Int.emod_add_ediv_mul q n
  have e : padNote p q a b = padNote (p % n) (q % n) a b + n * (p / n * a + q / n * b) := by
    simp only [padNote]
    conv => lhs; rw [← hp, ← hq]
    grind
  rw [e, Int.add_mul_emod_self_left]

/-- The hand variety of steps p and q is that of the steps round the clock: p and q mod n. -/
theorem hand_mod (n : Nat) (p q : Int) : hand n p q = hand n (p % n) (q % n) := by
  have h : underHand n p q = underHand n (p % n) (q % n) := by
    funext P
    have e : heard n p q P = heard n (p % n) (q % n) P := by
      simp only [heard]
      congr 1
      funext m R
      rw [padNote_mod n p q R.1 R.2]
    simp only [underHand, e]
  simp only [hand, h]

/-! ## The hand variety on 12 notes -/

/-- On 12 notes: the 16 pairs of steps round the clock with the most notes under the hand. -/
def mostUnderHand : List (Int × Int) :=
  [(1, 4), (3, 4), (3, 8), (4, 1), (4, 3), (4, 7), (4, 9), (5, 8), (7, 4), (8, 3), (8, 5), (8, 9),
    (8, 11), (9, 4), (9, 8), (11, 8)]

/-- On 12 notes, the 144 pairs of steps round the clock: at most 670 notes under the hand, summed
    over the pads, reached by exactly the 16 of `mostUnderHand`. -/
theorem hand_residues :
    ((ints 0 12).all fun r => (ints 0 12).all fun s =>
      (fun h => decide (h ≤ 670) && (decide (h = 670) == mostUnderHand.contains (r, s))) (hand 12 r s)) = true := by
  decide +kernel

/-- A Bool test that agrees with membership: the two say the same. -/
theorem iff_of_beq {P : Prop} [Decidable P] {x : Int × Int} {l : List (Int × Int)}
    (h : (decide P == l.contains x) = true) : P ↔ x ∈ l := by
  rw [← List.contains_iff_mem, ← beq_iff_eq.mp h, decide_eq_true_eq]

theorem hand_residue (p q : Int) :
    hand 12 p q ≤ 670 ∧ (hand 12 p q = 670 ↔ (p % 12, q % 12) ∈ mostUnderHand) := by
  have hr : p % 12 ∈ ints 0 12 := mem_ints (by omega) (by omega)
  have hs : q % 12 ∈ ints 0 12 := mem_ints (by omega) (by omega)
  have h := List.all_eq_true.mp (List.all_eq_true.mp hand_residues _ hr) _ hs
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  have e : hand 12 p q = hand 12 (p % 12) (q % 12) := hand_mod 12 p q
  rw [e]
  exact ⟨h.1, iff_of_beq h.2⟩

/-- On 12 notes, no layout has more than 670 notes under the hand (about 10.98 of 12 a pad). -/
theorem hand_le_670 (p q : Int) : hand 12 p q ≤ 670 := (hand_residue p q).1

/-- And the layouts that reach it are those whose steps round the clock are one of the 16. -/
theorem hand_eq_670_iff (p q : Int) : hand 12 p q = 670 ↔ (p % 12, q % 12) ∈ mostUnderHand :=
  (hand_residue p q).2

/-! ## Complete range ≤ distinct ≤ 61 -/

/-- A bit of `bits` is a note of the list, from `lo` up. -/
theorem testBit_bits (ns : List Int) (lo : Int) (t : Nat) (h : (bits ns lo).testBit t = true) :
    ∃ y ∈ ns, lo ≤ y ∧ (y - lo).toNat = t := by
  suffices key : ∀ (l : List Int) (m₀ : Nat),
      (l.foldl (fun m x => if lo ≤ x then m ||| 1 <<< (x - lo).toNat else m) m₀).testBit t = true →
      m₀.testBit t = true ∨ ∃ y ∈ l, lo ≤ y ∧ (y - lo).toNat = t by
    rcases key ns 0 h with h0 | h0
    · simp at h0
    · exact h0
  intro l
  induction l with
  | nil => intro m₀ h; exact Or.inl h
  | cons x xs ih =>
    intro m₀ h
    rcases ih _ h with h1 | ⟨y, hy, hy'⟩
    · dsimp only at h1
      split at h1
      · rename_i hx
        rw [Nat.testBit_or, Nat.one_shiftLeft, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq] at h1
        rcases h1 with h2 | h2
        · exact Or.inl h2
        · exact Or.inr ⟨x, List.mem_cons_self, hx, h2⟩
      · exact Or.inl h1
    · exact Or.inr ⟨y, List.mem_cons_of_mem _ hy, hy'⟩

/-- A note read as present from `bits` is a note of the list. -/
theorem mem_of_present (ns : List Int) (lo x : Int) (h : present (bits ns lo) lo x = true) : x ∈ ns := by
  simp only [present, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨y, hy, hlo, ht⟩ := testBit_bits ns lo _ h.2
  have : y = x := by omega
  exact this ▸ hy

theorem runFrom_present (m₀ : Nat) (lo : Int) : ∀ (k : Nat) (n : Int) (m : Nat), m ≤ runFrom m₀ lo n k →
    ∀ i : Nat, i < m → present m₀ lo (n + i) = true := by
  intro k
  induction k with
  | zero => intro n m h i hi; simp only [runFrom] at h; omega
  | succ k ih =>
    intro n m h i hi
    simp only [runFrom] at h
    split at h
    · rename_i hn
      cases i with
      | zero => simpa using hn
      | succ j =>
        have := ih (n + 1) (m - 1) (by omega) j (by omega)
        have e : n + ((j + 1 : Nat) : Int) = n + 1 + (j : Int) := by omega
        rw [e]; exact this
    · omega

/-- A longest run of m is a run of m semitones in a row, all among the notes. -/
theorem run_of_longestRun (ns : List Int) (fuel m : Nat) (h : m ≤ longestRun ns fuel) (hm : 0 < m) :
    ∃ n : Int, ∀ i : Nat, i < m → n + i ∈ ns := by
  simp only [longestRun] at h
  suffices key : ∀ (l : List Int) (acc : Nat), m ≤ l.foldl (fun best n =>
      if present (bits ns (lowest ns)) (lowest ns) (n - 1) then best
      else max best (runFrom (bits ns (lowest ns)) (lowest ns) n fuel)) acc →
      m ≤ acc ∨ ∃ n, m ≤ runFrom (bits ns (lowest ns)) (lowest ns) n fuel by
    rcases key _ 0 h with h0 | ⟨n, hn⟩
    · omega
    · exact ⟨n, fun i hi => mem_of_present ns _ _ (runFrom_present _ _ fuel n m hn i hi)⟩
  intro l
  induction l with
  | nil => intro acc h; exact Or.inl h
  | cons x xs ih =>
    intro acc h
    rcases ih _ h with h1 | h1
    · dsimp only at h1
      split at h1
      · exact Or.inl h1
      · rw [Nat.max_def] at h1
        split at h1
        · exact Or.inr ⟨x, h1⟩
        · exact Or.inl h1
    · exact Or.inr h1

/-- A complete range of m is a run of m semitones from one note of the device. -/
theorem run_of_complete (p q : Int) (m : Nat) (h : m ≤ complete p q) (hm : 0 < m) :
    ∃ n : Int, ∀ i : Nat, i < m → n + i ∈ windowNotes p q :=
  run_of_longestRun _ 61 m h hm
theorem length_eraseDups_le : ∀ (l : List Int), l.eraseDups.length ≤ l.length := by
  suffices ∀ (k : Nat) (l : List Int), l.length ≤ k → l.eraseDups.length ≤ l.length from
    fun l => this _ l (Nat.le_refl _)
  intro k
  induction k with
  | zero => intro l h; cases l with
    | nil => simp
    | cons _ _ => simp at h
  | succ k ih => intro l h; cases l with
    | nil => simp
    | cons a as =>
      rw [List.eraseDups_cons]
      simp only [List.length_cons]
      have h1 := List.length_filter_le (fun b => !b == a) as
      have h2 := ih (as.filter fun b => !b == a) (by simp only [List.length_cons] at h; omega)
      omega

/-- No more different notes than pads. -/
theorem distinct_le_61 (p q : Int) : distinct p q ≤ 61 := by
  have h := length_eraseDups_le (windowNotes p q)
  have hw : window.length = 61 := window_pads.1
  simp only [distinct, windowNotes, List.length_map, hw] at h ⊢
  exact h

/-- A run of semitones in a row is that many different notes. -/
theorem complete_le_distinct (p q : Int) : complete p q ≤ distinct p q := by
  rcases Nat.eq_zero_or_pos (complete p q) with h0 | hpos
  · omega
  obtain ⟨n, hn⟩ := run_of_complete p q (complete p q) (Nat.le_refl _) hpos
  have hnd : ((List.range (complete p q)).map fun i : Nat => n + (i : Int)).Nodup :=
    List.Pairwise.map _ (fun a b hab h => hab (by omega)) List.nodup_range
  have hsub : ((List.range (complete p q)).map fun i : Nat => n + (i : Int)) ⊆ (windowNotes p q).eraseDups := by
    intro x hx
    obtain ⟨i, hi, rfl⟩ := List.mem_map.mp hx
    rw [List.mem_eraseDups]
    exact hn i (List.mem_range.mp hi)
  have := List.Nodup.length_le_of_subset hnd hsub
  simp only [List.length_map, List.length_range] at this
  exact this

/-! ## The measures say what they mean

The converse of `run_of_complete` and the meaning of `underHand`: the bits read back. -/

/-- A bit of a number built note by note: when each step sets bit t exactly when it was set or the
    item says so, the result has bit t exactly when the start had it or some item of the list says so. -/
theorem testBit_foldl {α : Type} (g : Nat → α → Nat) (P : α → Nat → Prop)
    (hg : ∀ m x t, (g m x).testBit t = true ↔ m.testBit t = true ∨ P x t) (t : Nat) :
    ∀ (l : List α) (m₀ : Nat), (l.foldl g m₀).testBit t = true ↔ m₀.testBit t = true ∨ ∃ x ∈ l, P x t := by
  intro l
  induction l with
  | nil => intro m₀; simp
  | cons x xs ih =>
    intro m₀
    simp only [List.foldl_cons, ih, hg, List.mem_cons, or_and_right, exists_or, exists_eq_left, or_assoc]

/-- Bit t of `bits` is set exactly for a note lo + t of the list. -/
theorem testBit_bits_iff (ns : List Int) (lo : Int) (t : Nat) :
    (bits ns lo).testBit t = true ↔ ∃ y ∈ ns, lo ≤ y ∧ (y - lo).toNat = t := by
  have h := testBit_foldl (fun m x => if lo ≤ x then m ||| 1 <<< (x - lo).toNat else m)
    (fun y t => lo ≤ y ∧ (y - lo).toNat = t) (by
      intro m x t
      split
      · rename_i hx
        rw [Nat.testBit_or, Nat.one_shiftLeft, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq]
        exact ⟨fun h => h.imp_right fun h => ⟨hx, h⟩, fun h => h.imp_right fun h => h.2⟩
      · rename_i hx
        exact ⟨Or.inl, fun h => h.elim id fun h => absurd h.1 hx⟩) t ns 0
  simpa [bits] using h

/-- The lowest note is at most every note of the list. -/
theorem lowest_le (ns : List Int) (x : Int) (hx : x ∈ ns) : lowest ns ≤ x := by
  suffices key : ∀ (l : List Int) (a : Int), l.foldl min a ≤ a ∧ ∀ y ∈ l, l.foldl min a ≤ y by
    exact (key ns _).2 x hx
  intro l
  induction l with
  | nil => intro a; simp
  | cons y ys ih =>
    intro a
    obtain ⟨h1, h2⟩ := ih (min a y)
    refine ⟨by rw [List.foldl_cons]; omega, fun z hz => ?_⟩
    rw [List.foldl_cons]
    rcases List.mem_cons.mp hz with rfl | hz
    · omega
    · exact h2 z hz

/-- From the lowest note up, `present` reads exactly the notes of the list. -/
theorem present_iff (ns : List Int) (x : Int) : present (bits ns (lowest ns)) (lowest ns) x = true ↔ x ∈ ns := by
  refine ⟨mem_of_present ns _ x, fun hx => ?_⟩
  have hlo := lowest_le ns x hx
  simp only [present, Bool.and_eq_true, decide_eq_true_eq]
  exact ⟨hlo, (testBit_bits_iff ns _ _).mpr ⟨x, hx, hlo, rfl⟩⟩

/-- A run of k present notes from s, with fuel for them, is counted in full. -/
theorem le_runFrom (m₀ : Nat) (lo : Int) : ∀ (fuel : Nat) (s : Int) (k : Nat), k ≤ fuel →
    (∀ i : Nat, i < k → present m₀ lo (s + i) = true) → k ≤ runFrom m₀ lo s fuel := by
  intro fuel
  induction fuel with
  | zero => intro s k hk _; omega
  | succ f ih =>
    intro s k hk h
    cases k with
    | zero => omega
    | succ k =>
      have h0 : present m₀ lo s = true := by simpa using h 0 (by omega)
      have := ih (s + 1) k (by omega) (fun i hi => by
        have e : s + 1 + (i : Int) = s + ((i + 1 : Nat) : Int) := by omega
        rw [e]; exact h (i + 1) (by omega))
      simp only [runFrom, h0, ite_true]
      omega

/-- `longestRun` is at least the run counted from any note whose half step below is absent. -/
theorem runFrom_le_longestRun (ns : List Int) (fuel : Nat) (s : Int) (hs : s ∈ ns)
    (hb : present (bits ns (lowest ns)) (lowest ns) (s - 1) = false) :
    runFrom (bits ns (lowest ns)) (lowest ns) s fuel ≤ longestRun ns fuel := by
  simp only [longestRun]
  generalize bits ns (lowest ns) = m at hb ⊢
  generalize lowest ns = lo at hb ⊢
  suffices key : ∀ (l : List Int) (acc : Nat), acc ≤ l.foldl (fun best n =>
      if present m lo (n - 1) then best else max best (runFrom m lo n fuel)) acc ∧
      (s ∈ l → runFrom m lo s fuel ≤ l.foldl (fun best n =>
      if present m lo (n - 1) then best else max best (runFrom m lo n fuel)) acc) from (key ns 0).2 hs
  intro l
  induction l with
  | nil => intro acc; simp
  | cons x xs ih =>
    intro acc
    rw [List.foldl_cons]
    refine ⟨?_, fun hm => ?_⟩
    · split
      · exact (ih acc).1
      · exact Nat.le_trans (Nat.le_max_left _ _) (ih _).1
    · rcases List.mem_cons.mp hm with rfl | hm
      · simp only [hb, Bool.false_eq_true, ite_false]
        exact Nat.le_trans (Nat.le_max_right _ _) (ih _).1
      · exact (ih _).2 hm

/-- Walking down from a note of the list to the start of its run: a note s at most n, in the list,
    with its half step below absent and every note from s to n present. -/
theorem start_of_run (ns : List Int) : ∀ (d : Nat) (n : Int), (n - lowest ns).toNat = d → n ∈ ns →
    ∃ s : Int, s ≤ n ∧ s ∈ ns ∧ s - 1 ∉ ns ∧ ∀ j : Int, s ≤ j → j ≤ n → j ∈ ns := by
  intro d
  induction d with
  | zero =>
    intro n hd hn
    refine ⟨n, Int.le_refl _, hn, fun h => ?_, fun j h1 h2 => by rw [show j = n by omega]; exact hn⟩
    have := lowest_le ns _ h; have := lowest_le ns _ hn; omega
  | succ d ih =>
    intro n hd hn
    by_cases hb : n - 1 ∈ ns
    · obtain ⟨s, h1, h2, h3, h4⟩ := ih (n - 1) (by have := lowest_le ns _ hn; omega) hb
      refine ⟨s, by omega, h2, h3, fun j hj1 hj2 => ?_⟩
      by_cases e : j = n
      · rw [e]; exact hn
      · exact h4 j hj1 (by omega)
    · exact ⟨n, Int.le_refl _, hn, hb, fun j h1 h2 => by rw [show j = n by omega]; exact hn⟩

/-- k different notes all in a list are no more than its length. -/
theorem run_le_length (ns : List Int) (s : Int) (k : Nat) (h : ∀ i : Nat, i < k → s + i ∈ ns) : k ≤ ns.length := by
  have hnd : ((List.range k).map fun i : Nat => s + (i : Int)).Nodup :=
    List.Pairwise.map _ (fun a b hab h => hab (by omega)) List.nodup_range
  have hsub : ((List.range k).map fun i : Nat => s + (i : Int)) ⊆ ns := by
    intro x hx
    obtain ⟨i, hi, rfl⟩ := List.mem_map.mp hx
    exact h i (List.mem_range.mp hi)
  have := List.Nodup.length_le_of_subset hnd hsub
  simpa using this

/-- The converse of `run_of_longestRun`: a run of m semitones in a row among the notes is at most the
    longest run, when the fuel covers the list. -/
theorem le_longestRun (ns : List Int) (fuel : Nat) (hf : ns.length ≤ fuel) (n : Int) (m : Nat)
    (h : ∀ i : Nat, i < m → n + i ∈ ns) : m ≤ longestRun ns fuel := by
  cases m with
  | zero => omega
  | succ m =>
    have hn : n ∈ ns := by simpa using h 0 (by omega)
    obtain ⟨s, hs1, hs2, hs3, hs4⟩ := start_of_run ns _ n rfl hn
    have hrun : ∀ i : Nat, i < (n - s).toNat + (m + 1) → s + i ∈ ns := by
      intro i hi
      by_cases hi' : s + i ≤ n
      · exact hs4 _ (by omega) hi'
      · have := h (i - (n - s).toNat) (by omega)
        have e : n + ((i - (n - s).toNat : Nat) : Int) = s + i := by omega
        rw [e] at this; exact this
    have hk := run_le_length ns s _ hrun
    have hb : present (bits ns (lowest ns)) (lowest ns) (s - 1) = false := by
      cases e : present (bits ns (lowest ns)) (lowest ns) (s - 1)
      · rfl
      · exact absurd ((present_iff ns _).mp e) hs3
    have h1 := le_runFrom (bits ns (lowest ns)) (lowest ns) fuel s _ (by omega)
      (fun i hi => (present_iff ns _).mpr (hrun i hi))
    have h2 := runFrom_le_longestRun ns fuel s hs2 hb
    omega

/-- The complete range is the longest run: any m semitones in a row on the device's pads are at
    most `complete p q`. -/
theorem run_le_complete (p q n : Int) (m : Nat) (h : ∀ i : Nat, i < m → n + i ∈ windowNotes p q) :
    m ≤ complete p q :=
  le_longestRun _ 61 (by simp [windowNotes, window_pads.1]) n m h

/-- The notes under the hand are what they say: the number of notes i of the clock (0 to n − 1)
    played, round the clock, by some pad at most two steps from P. -/
theorem underHand_eq (n : Nat) (p q : Int) (P : Step) :
    underHand n p q P = (List.range n).countP fun (i : Nat) =>
      decide (∃ R ∈ nearby P, padNote p q R.1 R.2 % (n : Int) = (i : Int)) := by
  simp only [underHand]
  apply List.countP_congr
  intro i hi
  have hin := List.mem_range.mp hi
  have h := testBit_foldl (fun m (R : Step) => m ||| 1 <<< (padNote p q R.1 R.2 % (n : Int)).toNat)
    (fun R t => (padNote p q R.1 R.2 % (n : Int)).toNat = t) (by
      intro m x t
      rw [Nat.testBit_or, Nat.one_shiftLeft, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq]) i (nearby P) 0
  simp only [heard, decide_eq_true_eq]
  rw [h]
  simp only [Nat.zero_testBit, Bool.false_eq_true, false_or]
  constructor
  · rintro ⟨R, hR, e⟩
    exact ⟨R, hR, by have := Int.emod_nonneg (padNote p q R.1 R.2) (by omega : (n : Int) ≠ 0); omega⟩
  · rintro ⟨R, hR, e⟩
    exact ⟨R, hR, by omega⟩

/-! ## Steps far apart leave no octave of semitones in a row -/

theorem le_of_mul_le (k x : Int) (hk : k ≠ 0) (h₁ : -20 ≤ k * x) (h₂ : k * x ≤ 20) : -20 ≤ x ∧ x ≤ 20 := by
  have hm : (k * x).natAbs = k.natAbs * x.natAbs := Int.natAbs_mul k x
  have hk1 : 0 < k.natAbs := Int.natAbs_pos.mpr hk
  have hle : x.natAbs ≤ k.natAbs * x.natAbs := Nat.le_mul_of_pos_left _ hk1
  have hkx : (k * x).natAbs ≤ 20 := by rcases Int.natAbs_eq (k * x) with h | h <;> omega
  rcases Int.natAbs_eq x with h | h <;> omega

/-- Two steps between pads of the device that each play one semitone up are the same step, when the
    layout's steps are more than 20 semitones together. -/
theorem same_semitone_step (p q x y u v : Int) (hpq : 20 < p.natAbs + q.natAbs)
    (h₁ : p * x + q * y = 1) (h₂ : p * u + q * v = 1)
    (bx : -10 ≤ x + y ∧ x + y ≤ 10 ∧ -10 ≤ x - y ∧ x - y ≤ 10)
    (bu : -10 ≤ u + v ∧ u + v ≤ 10 ∧ -10 ≤ u - v ∧ u - v ≤ 10) : x = u ∧ y = v := by
  have ka : u - x = q * (y * (u - x) - x * (v - y)) := by grind
  have kb : v - y = -p * (y * (u - x) - x * (v - y)) := by grind
  generalize y * (u - x) - x * (v - y) = k at ka kb
  by_cases k0 : k = 0
  · subst k0; simp only [Int.mul_zero] at ka kb; omega
  · exfalso
    have e₁ : k * (p + q) = (u - x) - (v - y) := by rw [ka, kb]; grind
    have e₂ : k * (q - p) = (u - x) + (v - y) := by rw [ka, kb]; grind
    have s₁ := le_of_mul_le k (p + q) k0 (by omega) (by omega)
    have s₂ := le_of_mul_le k (q - p) k0 (by omega) (by omega)
    rcases Int.natAbs_eq p with hp | hp <;> rcases Int.natAbs_eq q with hq | hq <;> omega

/-- A pad of the device: its row is 0 to 10 and it is 0 to 10 half pads from the left edge. -/
abbrev OnBoard (a b : Int) : Prop := 0 ≤ a + b ∧ a + b ≤ 10 ∧ 0 ≤ a - b ∧ a - b ≤ 10

/-- A note of the device is on some pad of it. -/
theorem pad_of_note (p q x : Int) (h : x ∈ windowNotes p q) :
    ∃ a b : Int, p * a + q * b = x ∧ OnBoard a b := by
  obtain ⟨P, hP, e⟩ := List.mem_map.mp h
  have hd := List.all_eq_true.mp window_pads.2.2.1 P hP
  simp only [onDevice, Bool.and_eq_true, decide_eq_true_eq] at hd
  exact ⟨P.1, P.2, e, hd.1.1.1, hd.1.1.2, hd.1.2, hd.2⟩

/-- The step from one pad to another, as a semitone. -/
theorem step_note (p q a b c d n : Int) (h₁ : p * a + q * b = n) (h₂ : p * c + q * d = n + 1) :
    p * (c - a) + q * (d - b) = 1 := by
  rw [Int.mul_sub, Int.mul_sub]; omega


/-- Two semitone steps between pads of the device are the same step, when |p| + |q| > 20. -/
theorem same_step (p q : Int) (hpq : 20 < p.natAbs + q.natAbs) (a b c d m a' b' c' d' m' : Int)
    (e₁ : p * a + q * b = m) (e₂ : p * c + q * d = m + 1) (e₃ : p * a' + q * b' = m') (e₄ : p * c' + q * d' = m' + 1)
    (o₁ : OnBoard a b) (o₂ : OnBoard c d) (o₃ : OnBoard a' b') (o₄ : OnBoard c' d') :
    c - a = c' - a' ∧ d - b = d' - b' := by
  unfold OnBoard at o₁ o₂ o₃ o₄
  exact same_semitone_step p q _ _ _ _ hpq (step_note p q a b c d m e₁ e₂) (step_note p q a' b' c' d' m' e₃ e₄)
    (by omega) (by omega)

/-- Along a run of semitones n, n + 1, …, the pad of note n + i is the pad of n and i times the
    step (x, y) that plays a semitone, when |p| + |q| > 20. -/
theorem pads_along_run (p q : Int) (hpq : 20 < p.natAbs + q.natAbs) (n a₀ b₀ x y : Int) (m : Nat)
    (hn : ∀ i : Nat, i < m → n + i ∈ windowNotes p q)
    (e₀ : p * a₀ + q * b₀ = n) (o₀ : OnBoard a₀ b₀) (e₁ : p * (a₀ + x) + q * (b₀ + y) = n + 1)
    (o₁ : OnBoard (a₀ + x) (b₀ + y)) :
    ∀ i : Nat, i < m → ∀ a b : Int, p * a + q * b = n + i → OnBoard a b → a = a₀ + i * x ∧ b = b₀ + i * y := by
  intro i
  induction i with
  | zero =>
    intro _ a b e o
    -- two pads of note n, each a semitone below the pad (a₀ + x, b₀ + y): the same pad
    have s := same_step p q hpq a b (a₀ + x) (b₀ + y) n a₀ b₀ (a₀ + x) (b₀ + y) n (by simpa using e) e₁ e₀ e₁ o o₁ o₀ o₁
    omega
  | succ i ih =>
    intro hi a b e o
    obtain ⟨c, d, ec, oc⟩ : ∃ c d : Int, p * c + q * d = n + i ∧ OnBoard c d := by
      obtain ⟨c, d, ec, h⟩ := pad_of_note p q _ (hn i (by omega))
      exact ⟨c, d, ec, h⟩
    have ⟨hc, hd⟩ := ih (by omega) c d ec oc
    have s := same_step p q hpq c d a b (n + i) a₀ b₀ (a₀ + x) (b₀ + y) n ec (by rw [e]; omega)
      e₀ e₁ oc o o₀ o₁
    have hx : ((i + 1 : Nat) : Int) * x = (i : Int) * x + x := by push_cast; rw [Int.add_mul, Int.one_mul]
    have hy : ((i + 1 : Nat) : Int) * y = (i : Int) * y + y := by push_cast; rw [Int.add_mul, Int.one_mul]
    rw [hx, hy]
    omega

/-- The lemma: if the steps up-right and up-left are more than 20 semitones together (|p| + |q| > 20),
    no 12 semitones in a row are on the device, so the complete range is at most 11. -/
theorem complete_le_11_of_far (p q : Int) (hpq : 20 < p.natAbs + q.natAbs) : complete p q ≤ 11 := by
  apply Nat.le_of_not_lt
  intro h12
  obtain ⟨n, hn⟩ := run_of_complete p q 12 h12 (by omega)
  obtain ⟨a₀, b₀, e₀, o₀⟩ := pad_of_note p q _ (hn 0 (by omega))
  obtain ⟨a₁, b₁, e₁, o₁⟩ := pad_of_note p q _ (hn 1 (by omega))
  obtain ⟨a₁₁, b₁₁, e₁₁, o₁₁⟩ := pad_of_note p q _ (hn 11 (by omega))
  have e₀' : p * a₀ + q * b₀ = n := by simpa using e₀
  have ha : a₀ + (a₁ - a₀) = a₁ := by omega
  have hb : b₀ + (b₁ - b₀) = b₁ := by omega
  have e₁' : p * (a₀ + (a₁ - a₀)) + q * (b₀ + (b₁ - b₀)) = n + 1 := by
    rw [ha, hb]; simpa using e₁
  have o₁' : OnBoard (a₀ + (a₁ - a₀)) (b₀ + (b₁ - b₀)) := by
    rw [ha, hb]; exact o₁
  have h := pads_along_run p q hpq n a₀ b₀ (a₁ - a₀) (b₁ - b₀) 12 hn e₀' o₀ e₁' o₁' 11 (by omega) a₁₁ b₁₁ e₁₁ o₁₁
  unfold OnBoard at o₀ o₁₁
  push_cast at h
  have h1 : a₁ = a₀ ∧ b₁ = b₀ := by omega
  rw [h1.1, h1.2] at e₁
  omega

/-! ## The best layouts -/

/-- The eight layouts with every semitone of their range on a pad and 61 different notes: steps of a
    fourth and a tritone (5 and 6), up or down, either way round. -/
def completeLayouts : List (Int × Int) :=
  [(5, 6), (5, -6), (-5, 6), (-5, -6), (6, 5), (6, -5), (-6, 5), (-6, -5)]

/-- The four layouts with the most notes under the hand and the longest complete range: the tilted
    Tonnetz (7, 4), the same with the thirds swapped (4, 7), and both upside down. -/
def balancedLayouts : List (Int × Int) := [(7, 4), (4, 7), (-7, -4), (-4, -7)]

/-- The 841 layouts whose steps are at most 20 semitones together. -/
def near : List (Int × Int) :=
  (ints (-20) 41).flatMap fun p => ((ints (-20) 41).filter fun q => p.natAbs + q.natAbs ≤ 20).map fun q => (p, q)

theorem mem_near (p q : Int) (h : p.natAbs + q.natAbs ≤ 20) : (p, q) ∈ near := by
  simp only [near, List.mem_flatMap, List.mem_map, List.mem_filter, decide_eq_true_eq, Prod.mk.injEq]
  exact ⟨p, mem_ints (by omega) (by omega), q, ⟨mem_ints (by omega) (by omega), h⟩, rfl, rfl⟩

/-- What is checked on each of the 841: the complete range is 61 exactly for the eight; over 53 it
    leaves at most 522 notes under the hand; with steps among the 16 of the most notes under the hand
    it is at most 53, and 53 exactly for the four. -/
def balanceCheck (p q : Int) : Bool :=
  (fun c => (decide (c = 61) == completeLayouts.contains (p, q)) &&
    (decide (c ≤ 53) || decide (hand 12 (p % 12) (q % 12) ≤ 522)) &&
    (!(mostUnderHand.contains (p % 12, q % 12)) ||
      (decide (c ≤ 53) && (decide (c = 53) == balancedLayouts.contains (p, q))))) (complete p q)

theorem balance_near : near.all (fun l => balanceCheck l.1 l.2) = true := by decide +kernel

theorem balance_at (p q : Int) (h : p.natAbs + q.natAbs ≤ 20) :
    (complete p q = 61 ↔ (p, q) ∈ completeLayouts) ∧ (53 < complete p q → hand 12 (p % 12) (q % 12) ≤ 522) ∧
      ((p % 12, q % 12) ∈ mostUnderHand →
        complete p q ≤ 53 ∧ (complete p q = 53 ↔ (p, q) ∈ balancedLayouts)) := by
  have c := List.all_eq_true.mp balance_near _ (mem_near p q h)
  simp only [balanceCheck, Bool.and_eq_true, Bool.or_eq_true, Bool.not_eq_true', decide_eq_true_eq] at c
  obtain ⟨⟨c₁, c₂⟩, c₃⟩ := c
  refine ⟨iff_of_beq c₁, fun h53 => ?_, fun hm => ?_⟩
  · rcases c₂ with h' | h'
    · omega
    · exact h'
  · rcases c₃ with h' | h'
    · rw [List.contains_iff_mem.mpr hm] at h'
      exact absurd h' (by decide)
    · exact ⟨h'.1, iff_of_beq h'.2⟩

/-- A layout of a list whose steps are all at most 20 semitones together. -/
theorem near_of_mem {l : List (Int × Int)} (hl : l.all (fun s => decide (s.1.natAbs + s.2.natAbs ≤ 20)) = true)
    {p q : Int} (h : (p, q) ∈ l) : p.natAbs + q.natAbs ≤ 20 := by
  simpa using List.all_eq_true.mp hl _ h

/-- Every semitone of a 61-note range: exactly the eight layouts of a fourth and a tritone. -/
theorem complete_eq_61_iff (p q : Int) : complete p q = 61 ↔ (p, q) ∈ completeLayouts := by
  by_cases h : p.natAbs + q.natAbs ≤ 20
  · exact (balance_at p q h).1
  · have := complete_le_11_of_far p q (by omega)
    exact ⟨fun h61 => by omega, fun hm => absurd (near_of_mem (by decide) hm) h⟩

/-- The balance, one way: a complete range longer than 53 leaves at most 522 notes under the hand
    (about 8.56 a pad), against 670 for the best. -/
theorem hand_le_522_of_long (p q : Int) (h : 53 < complete p q) : hand 12 p q ≤ 522 := by
  by_cases hn : p.natAbs + q.natAbs ≤ 20
  · have e : hand 12 p q = hand 12 (p % 12) (q % 12) := hand_mod 12 p q
    rw [e]; exact (balance_at p q hn).2.1 h
  · have := complete_le_11_of_far p q (by omega); omega

/-- The balance, the other way: with the most notes under the hand (670), the complete range is at
    most 53. -/
theorem complete_le_53_of_hand (p q : Int) (h : hand 12 p q = 670) : complete p q ≤ 53 := by
  by_cases hn : p.natAbs + q.natAbs ≤ 20
  · exact ((balance_at p q hn).2.2 ((hand_eq_670_iff p q).mp h)).1
  · have := complete_le_11_of_far p q (by omega); omega

/-- And 53 is reached exactly by the tilted Tonnetz, the same with the thirds swapped, and both upside
    down. -/
theorem complete_eq_53_iff (p q : Int) (h : hand 12 p q = 670) :
    complete p q = 53 ↔ (p, q) ∈ balancedLayouts := by
  by_cases hn : p.natAbs + q.natAbs ≤ 20
  · exact ((balance_at p q hn).2.2 ((hand_eq_670_iff p q).mp h)).2
  · have := complete_le_11_of_far p q (by omega)
    exact ⟨fun h53 => by omega, fun hm => absurd (near_of_mem (by decide) hm) hn⟩

/-! ## The same, said of runs on the pads -/

/-- With the most notes under the hand (670), no run of more than 53 semitones is on the pads. -/
theorem no_longer_run (p q n : Int) (m : Nat) (hh : hand 12 p q = 670)
    (h : ∀ i : Nat, i < m → n + i ∈ windowNotes p q) : m ≤ 53 :=
  Nat.le_trans (run_le_complete p q n m h) (complete_le_53_of_hand p q hh)

/-- A run of 54 semitones on the pads leaves at most 522 notes under the hand. -/
theorem long_run_costs_hand (p q n : Int) (h : ∀ i : Nat, i < 54 → n + i ∈ windowNotes p q) :
    hand 12 p q ≤ 522 :=
  hand_le_522_of_long p q (run_le_complete p q n 54 h)

/-- Steps of more than 20 semitones together: no 12 semitones in a row are all on the pads. -/
theorem no_octave_run_of_far (p q n : Int) (hpq : 20 < p.natAbs + q.natAbs) :
    ¬ ∀ i : Nat, i < 12 → n + i ∈ windowNotes p q := fun h => by
  have := run_le_complete p q n 12 h
  have := complete_le_11_of_far p q hpq
  omega

/-! ## Tonnetz layouts -/

/-- On 12 notes, the interval a step plays, up or down, as pitch classes: a fifth (or a fourth, the
    fifth down), a major third (or a minor sixth), a minor third (or a major sixth). -/
inductive Leg | fifth | majorThird | minorThird
  deriving DecidableEq, Repr

/-- The interval of a step of `x` semitones, if it is one of the three (on 12 notes). -/
def leg (x : Int) : Option Leg :=
  let r := x % 12
  if r == 5 || r == 7 then some .fifth
  else if r == 4 || r == 8 then some .majorThird
  else if r == 3 || r == 9 then some .minorThird
  else none

/-- A layout is a Tonnetz when its three directions, up-right (p), up-left (q) and right (p − q), are
    a fifth, a major third and a minor third, each up or down, in some order: every small triangle
    of pads is then a major or a minor triad. -/
def isTonnetz (p q : Int) : Bool :=
  match leg p, leg q, leg (p - q) with
  | some x, some y, some z => x != y && y != z && x != z
  | _, _, _ => false

/-- The Tonnetz layouts with steps within an octave (|p|, |q| ≤ 12): 48, the 12 pairs of steps round
    the clock each four times. -/
theorem tonnetz_layouts :
    ((ints (-12) 25).flatMap fun p => ((ints (-12) 25).filter fun q => isTonnetz p q).map fun q => (p, q)) =
      [(-9, -5), (-9, -4), (-9, 7), (-9, 8), (-8, -5), (-8, -3), (-8, 7), (-8, 9), (-7, -4), (-7, -3),
        (-7, 8), (-7, 9), (-5, -9), (-5, -8), (-5, 3), (-5, 4), (-4, -9), (-4, -7), (-4, 3), (-4, 5),
        (-3, -8), (-3, -7), (-3, 4), (-3, 5), (3, -5), (3, -4), (3, 7), (3, 8), (4, -5), (4, -3), (4, 7),
        (4, 9), (5, -4), (5, -3), (5, 8), (5, 9), (7, -9), (7, -8), (7, 3), (7, 4), (8, -9), (8, -7),
        (8, 3), (8, 5), (9, -8), (9, -7), (9, 4), (9, 5)] := by
  decide

/-- The tilted Tonnetz (4st 7, 3st 4), the 4th-across Tonnetz (4st 5, 3st −4), the Tonnetz held
    straight and the counter-tilted one are Tonnetz layouts; the Exquis's own and the most chromatic
    layout are not. -/
theorem named_tonnetz :
    isTonnetz 7 4 ∧ isTonnetz 5 (-4) ∧ isTonnetz 4 (-3) ∧ isTonnetz (-3) (-7) ∧ isTonnetz 7 3 ∧
      !isTonnetz 4 3 ∧ !isTonnetz 6 5 := by decide

/-- The 4th-across Tonnetz is the tilted Tonnetz with every direction reversed, as pitch classes: on
    every pad its note is minus the tilted Tonnetz's (5 is −7, −4 is −4, and right, 9, is −3). -/
theorem fourth_across_reversed : ∀ a b : Int, (padNote 5 (-4) a b + padNote 7 4 a b) % 12 = 0 := by
  intro a b; simp only [padNote]; omega

/-- So its triangles are still triads: on the device held straight, the pads (a, b), up-right and
    right of it make the major triad on the up-right one, in inversion (C, F, A: F major). -/
theorem fourth_across_up_triangle : ∀ a b : Int,
    [pcOf (padNote 5 (-4) (a + 1) b), pcOf (padNote 5 (-4) (a + 1) (b - 1)), pcOf (padNote 5 (-4) a b)] =
      chordNotes (pcOf (padNote 5 (-4) (a + 1) b), .maj) := by
  intro a b
  have h1 : padNote 5 (-4) (a + 1) (b - 1) = padNote 5 (-4) (a + 1) b + 4 := by simp only [padNote]; omega
  have h2 : padNote 5 (-4) a b = padNote 5 (-4) (a + 1) b + 7 + (-12) := by simp only [padNote]; omega
  have h12 : pcOf (-12) = 0 := by decide
  rw [h1, h2, pcOf_add, pcOf_add, pcOf_add, h12, Fin.add_zero]
  rfl

/-- And the pads (a, b), right and down-right of it make the minor triad on the right one (C, A, E:
    A minor). -/
theorem fourth_across_down_triangle : ∀ a b : Int,
    [pcOf (padNote 5 (-4) (a + 1) (b - 1)), pcOf (padNote 5 (-4) a b), pcOf (padNote 5 (-4) a (b - 1))] =
      chordNotes (pcOf (padNote 5 (-4) (a + 1) (b - 1)), .min) := by
  intro a b
  have h1 : padNote 5 (-4) a b = padNote 5 (-4) (a + 1) (b - 1) + 3 + (-12) := by simp only [padNote]; omega
  have h2 : padNote 5 (-4) a (b - 1) = padNote 5 (-4) (a + 1) (b - 1) + 7 + (-12) := by simp only [padNote]; omega
  have h12 : pcOf (-12) = 0 := by decide
  rw [h1, h2, pcOf_add, pcOf_add, pcOf_add, pcOf_add, h12, Fin.add_zero, Fin.add_zero]
  rfl

/-! ## The named layouts -/

/-- Range, different notes, complete range and notes under the hand (out of 670) of the layouts named
    in `hearsight/pads.py` and two more: the Exquis's own (4, 3) 40, 41, 41, 670; the tilted Tonnetz
    (7, 4) 70, 61, 53, 670; the Tonnetz held straight (4, −3) as the Exquis; the counter-tilted Tonnetz
    (−3, −7) and the fifth and minor third on the diagonals (7, 3) 70, 57, 43, 668; the tilted Exquis
    (1, 4) 40, 37, 35, 670; the 4th-across Tonnetz (5, −4) 50, 51, 51, 670; the most chromatic (6, 5)
    60, 61, 61, 522; (8, 3) 80, 61, 45, 670, more range than the tilted Tonnetz and a shorter complete
    range. -/
theorem named_measures :
    (span 4 3, distinct 4 3, complete 4 3, hand 12 4 3) = (40, 41, 41, 670) ∧
      (span 7 4, distinct 7 4, complete 7 4, hand 12 7 4) = (70, 61, 53, 670) ∧
      (span 4 (-3), distinct 4 (-3), complete 4 (-3), hand 12 4 (-3)) = (40, 41, 41, 670) ∧
      (span (-3) (-7), distinct (-3) (-7), complete (-3) (-7), hand 12 (-3) (-7)) = (70, 57, 43, 668) ∧
      (span 7 3, distinct 7 3, complete 7 3, hand 12 7 3) = (70, 57, 43, 668) ∧
      (span 1 4, distinct 1 4, complete 1 4, hand 12 1 4) = (40, 37, 35, 670) ∧
      (span 5 (-4), distinct 5 (-4), complete 5 (-4), hand 12 5 (-4)) = (50, 51, 51, 670) ∧
      (span 6 5, distinct 6 5, complete 6 5, hand 12 6 5) = (60, 61, 61, 522) ∧
      (span 8 3, distinct 8 3, complete 8 3, hand 12 8 3) = (80, 61, 45, 670) := by
  decide +kernel

/-- The 4th-across Tonnetz: of its 51 notes, 41 are on one pad and 10 on two, none on three. -/
theorem fourth_across_pads :
    let ns := windowNotes 5 (-4)
    (ns.eraseDups.filter fun x => ns.count x == 1).length = 41 ∧
      (ns.eraseDups.filter fun x => ns.count x == 2).length = 10 ∧
      ns.eraseDups.all (fun x => ns.count x ≤ 2) = true := by
  decide +kernel

end BestLayout