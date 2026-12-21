import MusicSpec
import KnownResults.Combinatorics.VoiceLeading.Rotations

/-!
# Voice leading: Hearsight's distances and the rotations that suffice

* **The shortest distance.** `shortestDistance` (`MusicSpec/Pitch.lean`, the shorter way round the clock) is
  music-conjectures' `VoiceLeading.shortestDistance` on 12 notes (`shortestDistance_eq`), which is stated on every
  clock (`(y - x).valMinAbs.natAbs` on `ZMod n`).
* **Three rotations suffice.** `halfSteps` (`MusicSpec/Augmented.lean`) tries the six ways (`orders3`) to pair the
  notes of two chords of three notes. music-conjectures proves on every clock (D. Tymoczko, *A Geometry of Music*,
  2011, §4.9, pp. 145-146: `VoiceLeading.rotationsSuffice`, read on sorted triples by
  `rotationsSufficeTriads_eq_true`) that the three pairings without crossings are enough. So Hearsight's distance is
  the best of three rotations of the notes listed upward (`halfSteps_eq_bestRotation`), for the 28 chords of the
  Cube Dance; the six-way search is the same number, and nothing there is lost by trying three.
-/

namespace Bridge

/-- Hearsight's shortest distance is music-conjectures' on 12 notes. -/
theorem shortestDistance_eq (x y : PC) :
    shortestDistance x y = VoiceLeading.shortestDistance (show ZMod 12 from x) (show ZMod 12 from y) := by
  revert x y
  decide +kernel

/-- Three numbers in order, lowest first. -/
def sort3 (a b c : ℕ) : ℕ × ℕ × ℕ :=
  if a ≤ b then (if b ≤ c then (a, b, c) else if a ≤ c then (a, c, b) else (c, a, b))
  else (if a ≤ c then (b, a, c) else if b ≤ c then (b, c, a) else (c, b, a))

/-- The notes of a chord of the Cube Dance, listed upward from the lowest (as numbers 0 to 11). -/
def sortedNotes (c : Trichord) : ℕ × ℕ × ℕ :=
  match c.notes with
  | [a, b, c] => sort3 a.val b.val c.val
  | _ => (0, 0, 0)

/-- The best of all six pairings, on the sorted notes: the three rotations and the three crossed orders. -/
def bestOfSix (a b : ℕ × ℕ × ℕ) : ℕ :=
  ((b :: (b.2.1, b.2.2, b.1) :: (b.2.2, b.1, b.2.1) :: VoiceLeading.crossedOrders b).map
    (VoiceLeading.size3 12 a)).foldl min 36

/-- Hearsight's six-way search is the best of all six pairings of the sorted notes (the kernel, on the 28 × 28 pairs). -/
theorem halfSteps_eq_bestOfSix : ∀ a ∈ dance, ∀ b ∈ dance, halfSteps a b = bestOfSix (sortedNotes a) (sortedNotes b) := by
  decide +kernel

theorem sorted_mem : ∀ a ∈ dance, (sortedNotes a) ∈ VoiceLeading.triads 12 := by decide +kernel

/-- The best of six is the best of three once no crossed order beats the best rotation. -/
theorem bestOfSix_eq {a b : ℕ × ℕ × ℕ} (h : ∀ c ∈ VoiceLeading.crossedOrders b,
    VoiceLeading.bestRotation 12 a b ≤ VoiceLeading.size3 12 a c) (h36 : VoiceLeading.bestRotation 12 a b ≤ 36) :
    bestOfSix a b = VoiceLeading.bestRotation 12 a b := by
  obtain ⟨x, y, z⟩ := b
  have h2 := h (x, z, y) (by simp [VoiceLeading.crossedOrders])
  have h3 := h (y, x, z) (by simp [VoiceLeading.crossedOrders])
  have h4 := h (z, y, x) (by simp [VoiceLeading.crossedOrders])
  simp only [bestOfSix, VoiceLeading.crossedOrders, List.map_cons, List.map_nil, List.foldl_cons,
    List.foldl_nil] at h2 h3 h4 ⊢
  simp only [VoiceLeading.bestRotation] at h2 h3 h4 h36 ⊢
  omega

theorem bestRotation_le : ∀ a ∈ dance, ∀ b ∈ dance, VoiceLeading.bestRotation 12 (sortedNotes a) (sortedNotes b) ≤ 36 := by
  decide +kernel

/-- **Three rotations suffice for Hearsight's half steps**: between two chords of the Cube Dance, the fewest half steps
    the notes move is the best of the three rotations of the notes listed upward. From music-conjectures'
    `rotationsSufficeTriads_eq_true`, proved on every clock by `rotationsSuffice`. -/
theorem halfSteps_eq_bestRotation (a b : Trichord) :
    halfSteps a b = VoiceLeading.bestRotation 12 (sortedNotes a) (sortedNotes b) := by
  have ha := mem_dance a
  have hb := mem_dance b
  rw [halfSteps_eq_bestOfSix a ha b hb]
  refine bestOfSix_eq (fun c hc => ?_) (bestRotation_le a ha b hb)
  have h := VoiceLeading.rotationsSufficeTriads_eq_true 12
  simp only [VoiceLeading.rotationsSufficeTriads, VoiceLeading.rotationsSufficeFrom, List.all_eq_true,
    decide_eq_true_eq] at h
  exact h _ (sorted_mem a ha) _ (sorted_mem b hb) c hc

end Bridge
