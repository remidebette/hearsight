import MusicSpec
import KnownResults.Combinatorics.MaximallyEven.Characterisation
import MusicConjectures.Harmony.Loops
import MusicConjectures.Grammar.GreedyParse
import MusicConjectures.Harmony.Pivots

/-!
# Bridge: Hearsight's spec and the general theorems of music-conjectures

A test of Mathlib in `MusicSpec`: two of its definitions are shown to be special cases of
definitions proved on in music-conjectures, so the general theorems there apply to them.

* **Scales.** `spread n d m k` (`MusicSpec/Scale.lean`), the `k`-th note of the scale of `d` notes on a
  clock of `n` in mode `m`, is Clough and Douthett's J-function `jFun n d m` (`spread_eq_jFun`), so the
  scale is maximally even on every clock (`spread_maximallyEven`). Its steps take two sizes, `n / d` and
  `n / d + 1`, on every clock and for every number of notes (`two_step_sizes_every_clock`): `Scale.lean`
  checks this for `d = 7` and `n < 25` (`two_step_sizes`, by `decide`).
* **Loop shapes.** The strong move of `MusicSpec/LoopShape.lean` is `Progression.strong`
  (`strong_eq`), so every chord the pile of `MusicConjectures/Progression.lean` settles, except by a
  prolongation or the Lydian II to IV, is reached by a strong move (`strong_of_settles`, from
  `Progression.settles_strong`).
* **The pile of chords left waiting.** Hearsight's pile (`MusicSpec/Waiting.lean`, read by the sketchpad's What waits)
  is music-conjectures' pile (`Pile.pileOf`) for its own relation of waiting, on every note clock and with or without
  the pop steps (`waiting_pile_eq`). So the general theorems of `GreedyParse.lean` hold for Hearsight's rules as they
  are: a progression's pile closes on one chord `t` exactly when `t` derives it by the head-final grammar of those
  rules (`waiting_greedy_sound`, `waiting_greedy_complete`). Hearsight's rules are not music-conjectures'
  `ProgressionClock.depRel` (fewer qualities; IV and ♭VI before V of any family), so the theorems about those rules'
  endings are not carried over here.
* **Pivot chords.** The triads two keys share (`KeyNear.sharedChords`, Other keys' pivot chords) are as many as
  music-conjectures' count of placements two windows of seven fifths share (`Pivots.shared` on the clock of 12, the
  window moved by `KeyNear.keyMove`): `pivots_agree`. Its general count, `Pivots.card_shared`, says why: a chord of
  width `w` on the chain of fifths lies at `7 - w - k` places of both windows `k` places apart.
-/

namespace Bridge

open MaximallyEven

/-- Hearsight's scale formula is the J-function of Clough and Douthett. -/
theorem spread_eq_jFun (n d m k : ℕ) (hk : k < d) :
    (spread n d m k : ℤ) = jFun n d m k := by
  simp only [spread, jFun, Nat.mod_eq_of_lt hk]
  push_cast
  rfl

/-- Hearsight's scales are maximally even, on every clock, for every number of notes. -/
theorem spread_maximallyEven (n d m : ℕ) (hd : 0 < d) :
    IsMaximallyEven (jFun n d m) ∧ ∀ k < d, (spread n d m k : ℤ) = jFun n d m k :=
  ⟨isMaximallyEven_jFun (by exact_mod_cast hd) _ _, fun k hk => spread_eq_jFun n d m k hk⟩

/-- Adding `n` to a number raises its quotient by `d` by `n / d` or `n / d + 1`. -/
theorem add_div_cases (a n d : ℕ) (hd : 0 < d) :
    (a + n) / d = a / d + n / d ∨ (a + n) / d = a / d + n / d + 1 := by
  rw [Nat.add_div hd]
  split <;> simp

/-- **Two step sizes on every clock.** The scale of `d` notes on a clock of `n`, in every mode
`m < d`, steps by `n / d` or `n / d + 1`, the last step going round to the clock's `n`. -/
theorem two_step_sizes_every_clock (n d m k : ℕ) (hm : m < d) (hk : k < d) :
    (if k + 1 = d then n else spread n d m (k + 1)) - spread n d m k = n / d ∨
      (if k + 1 = d then n else spread n d m (k + 1)) - spread n d m k = n / d + 1 := by
  have hd : 0 < d := by omega
  have next : (if k + 1 = d then n else spread n d m (k + 1)) = (n * k + m + n) / d := by
    split
    · rename_i h
      have : n * k + m + n = m + n * d := by subst h; ring
      rw [this, Nat.add_mul_div_right _ _ hd, Nat.div_eq_of_lt hm, Nat.zero_add]
    · rename_i h
      simp only [spread, Nat.mod_eq_of_lt (show k + 1 < d by omega)]
      congr 1; ring
  have here : spread n d m k = (n * k + m) / d := by simp only [spread, Nat.mod_eq_of_lt hk]
  rw [next, here]
  rcases add_div_cases (n * k + m) n d hd with h | h <;> rw [h] <;>
    generalize (n * k + m) / d = x <;> generalize n / d = y <;> omega

/-- Hearsight's strong move is the one of music-conjectures (`Fin 12` and `ZMod 12` are the same
type). -/
theorem strong_eq (a b : PC) :
    strong a b = Progression.strong (show ZMod 12 from a) (show ZMod 12 from b) := by
  revert a b
  show ∀ a b : Fin 12, _
  decide +kernel

/-- Every chord the pile settles, except by a prolongation or the Lydian II to IV, is reached by a
strong move in the sense of Hearsight's loop shapes. -/
theorem strong_of_settles (pop : Bool) (k : Progression.Key) (y x : Progression.Chord)
    (r : Progression.Rule) (h : Progression.dep pop k y x = some r)
    (h0 : r ≠ .prolongation) (h1 : r ≠ .lydianTwoFour) :
    strong (show PC from y.root) (show PC from x.root) = true := by
  rw [strong_eq]
  exact Progression.settles_strong pop k y x r h h0 h1

/-- Hearsight's relation of waiting, as the Boolean relation `Pile` reads. -/
def waits (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (y x : Waiting.Chord) : Bool :=
  (Waiting.dep cl y x k pop).isSome

/-- One chord read by Hearsight's pile is one step of music-conjectures' pile. -/
theorem push_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (x : Waiting.Chord) (st : List Waiting.Chord) :
    Waiting.push cl k pop x st = Pile.step (waits cl k pop) st x := by
  induction st with
  | nil => rfl
  | cons y rest ih =>
    simp only [Waiting.push, Pile.step, Pile.settle, waits]
    split <;> simp_all [Pile.step]

/-- **The same pile.** Reading a progression chord by chord with Hearsight's `push` gives `Pile.pileOf`. -/
theorem waiting_pile_eq (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (cs : List Waiting.Chord) :
    cs.foldl (fun p x => Waiting.push cl k pop x p) [] = Pile.pileOf (waits cl k pop) cs := by
  simp only [Pile.pileOf, push_eq]

/-- **Sound.** If Hearsight's pile reads a progression down to the one chord `t`, `t` derives it. -/
theorem waiting_greedy_sound (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) {t : Waiting.Chord}
    {cs : List Waiting.Chord} (h : cs.foldl (fun p x => Waiting.push cl k pop x p) [] = [t]) :
    Pile.Derives (waits cl k pop) t cs :=
  Pile.greedy_sound _ (by rwa [waiting_pile_eq] at h)

/-- **Complete.** Whatever `t` derives, Hearsight's pile reads down to `[t]`. -/
theorem waiting_greedy_complete (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) {t : Waiting.Chord}
    {cs : List Waiting.Chord} (d : Pile.Derives (waits cl k pop) t cs) :
    cs.foldl (fun p x => Waiting.push cl k pop x p) [] = [t] := by
  rw [waiting_pile_eq]; exact Pile.greedy_complete _ d

/-- Hearsight's pivot chords, counted from the two keys' triads, are music-conjectures' count of shared placements of
    the major, minor and diminished triads on the chain of fifths, for the window moved by `keyMove` (read round the
    clock of 12), for every pair of the 24 keys. -/
theorem pivots_agree : ∀ h : PC, ∀ hm : Bool, ∀ t : PC, ∀ m : Bool,
    (KeyNear.sharedChords h hm t m).length = Pivots.shared 12 7 Pivots.triads ((KeyNear.keyMove h hm t m) % 12).toNat := by
  decide +kernel

end Bridge
