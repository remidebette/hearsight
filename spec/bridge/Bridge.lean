import MusicSpec
import KnownResults.Combinatorics.MaximallyEven.Characterisation
import MusicConjectures.Harmony.Loops
import MusicConjectures.Grammar.GreedyParse
import MusicConjectures.Harmony.Pivots
import MusicConjectures.Harmony.LerdahlRegions
import KnownResults.Combinatorics.MaximallyEven.Myhill
import KnownResults.Combinatorics.MaximallyEven.Generated
import Bridge.Flips
import Bridge.VoiceLeading
import Bridge.Uniform
import Bridge.Mirrors
import Bridge.Tours
import Bridge.Regions
import Bridge.Symmetric
import Bridge.Waiting
import Bridge.Jazz

/-!
# Bridge: Hearsight's spec and the general theorems of music-conjectures

`MusicSpec` (core Lean, `spec/lean`) proves most of its facts on 12 notes by `decide`. This second project, with
Mathlib, shows that its definitions are special cases of definitions of music-conjectures, so the general theorems
proved there (most on every note clock) hold for Hearsight's own definitions. Every link, in plain words:

* **Scales** (here). `spread n d m k` (`Scale.lean`), the `k`-th note of the scale of `d` notes on a clock of `n` in
  mode `m`, is Clough and Douthett's J-function `jFun n d m` (`spread_eq_jFun`), so on every clock:
  * the scale is maximally even (`spread_maximallyEven`);
  * its steps take two sizes, `n / d` and `n / d + 1` (`two_step_sizes_every_clock`; `Scale.lean` checks `d = 7`,
    `n < 25` by `decide`);
  * when `n` and `d` share no factor, every interval spanning a number of scale steps comes in exactly two sizes
    (Myhill's property, `spread_myhill`), and the scale is a stack of one generator (`spread_generated`; on 12 notes
    the fifth, `ModeChain.lean`'s windows).
* **Loop shapes** (here). The strong move of `LoopShape.lean` is the strong move of music-conjectures' note clocks
  (`ProgressionClock.strong` with the fifth: `strong_eq_clock`, and `strong_eq` for the 12-note `Progression.strong`).
  So every chord the pile of `ProgressionClock.dep` settles, except by a prolongation or the Lydian II to IV, is
  reached by a strong move (`strong_of_settles`, from `ProgressionClock.settles_strong`, proved on every clock), and the
  chords a loop of four rests on (`ProgressionClock.restsOn`) are the slots Hearsight calls destinations
  (`restsOn_eq_destinations`).
* **The pile of chords left waiting** (`Bridge/Waiting.lean`). Hearsight's pile (`Waiting.lean`, read by the
  sketchpad's What waits) is music-conjectures' pile (`Pile.pileOf`) for its own relation of waiting, on every note
  clock and with or without the pop steps (`waiting_pile_eq`), so a progression's pile closes on one chord `t` exactly
  when `t` derives it by the head-final grammar of those rules (`waiting_greedy_sound`, `waiting_greedy_complete`).
  Its rules before the three jazz moves (`Waiting.baseDep`) are music-conjectures' copy of them on `ZMod n`
  (`WaitingClock.dep`, places read as notes: `dep_eq`, `pile_eq`; `dep_base`: `Waiting.dep` gives a rule exactly when
  they do), and its jazz moves are those of `JazzRules.jazzRel` (`jazz_eq_jazzRel`; each moving the root by its own
  places, `jazz_moves`), so the theorems proved there hold for them on every clock: the same in every key (`pile_shift`,
  `closes_shift`, `resolutions_shift`, and a loop's resolutions from every starting chord, `resolutions_rotate`), each
  rule moving the root by its own number of fifths (`dep_moves`), every settling step but a prolongation and the pop
  II → IV a strong root move (`settles_strong`), and the endings holding exactly when the fifth goes round the clock in
  at least 4 steps but not 5 (`endingsHold_iff_order`, from `WaitingClock.endingsByOrder`), so on 12, 19 and 31 notes
  (`endings_clocks`; the jazz moves do not touch them, `ends_agree`). They are not `ProgressionClock.depRel` (fewer
  qualities; IV and ♭VI before V of any family), so that relation's own theorems are not carried over.
* **Jazz** (`Bridge/Jazz.lean`). The Jazz tab's facts, proved on 12 notes by `decide` in `Shapes.lean`, read as places
  of music-conjectures' chain (`Harmony/JazzClock.lean`, `Harmony/GollinClock.lean`): Hearsight's guide tones of
  Dm7 G7 Cmaj7 are the places of `ProgressionClock.guideTones`, so its ii–V–I follows from it (`guideTones_places`,
  `guide_two_five_one_of_clock`); the Coltrane cycle comes back after three major thirds because the fifth's order
  divides 12 (`coltrane_back_of_three`, from `coltrane_three`), `k` of them on any clock exactly when it divides `4k`
  (`coltrane_returns_places`), not on 19 or 31 notes (`coltrane_open_clocks`); the nine upper structures are
  `ProgressionClock.upperStructures` reordered, only II left on 19 and 31 (`upperStructures_eq`); C7 and Eø7 are
  `GollinClock`'s chords, their three common notes `threeCommon`'s and Eø7 C7's only three-note neighbour
  (`gollin_chords`, `three_common_of_clock`, `threeNeighbours_eq`).
* **Pivot chords** (here). The triads two keys share (`KeyNear.sharedChords`) are counted by music-conjectures'
  general count on the chain of fifths, `Pivots.card_shared` (windows of seven `k` places apart share `7 - w - k`
  placements of a chord of width `w`): `pivots_by_card_shared`, with `k` the places `keyMove` moves the window. The
  same count read round the clock of 12 (`Pivots.shared 12 7`): `pivots_agree`, by `decide`.
* **Lerdahl's regions** (here, a check of data). The distances `KeyNear.lerdahlRegions` prints (Lerdahl 2001) are
  those music-conjectures computes as smallest sums of pivot steps (`ProgressionClock.regionTable`, Lerdahl 1988) for
  23 of the 24 regions; at ♯IV the table prints 30 and the smallest sum is 28 (`lerdahl_printed_computed`).
* **Distances and rotations** (`Bridge/VoiceLeading.lean`). `shortestDistance` (`Pitch.lean`) is
  `VoiceLeading.shortestDistance` on 12 notes (`shortestDistance_eq`). `halfSteps` (`Augmented.lean`), which tries the
  six pairings of two chords' notes, is the best of the three rotations of the notes listed upward
  (`halfSteps_eq_bestRotation`), from `VoiceLeading.rotationsSuffice` (Tymoczko 2011, §4.9), proved on every clock.
* **Flips** (`Bridge/Flips.lean`). `flipSteps` (`Change.lean`) is the distance of music-conjectures' flip graph of
  P, L, R (`flipSteps_eq_dist`), so between two major triads it is twice the steps between their roots on the Tonnetz
  folded onto the clock (`flipSteps_major`, from `FlipDistance.flipGraph_dist_false_false`, proved on every clock and
  for every set of flips), at most 4 (`flipSteps_major_le_four`); between two minor triads twice the steps between
  their fifths (`flipSteps_minor`, from `flipGraph_dist_true_true`), from a major to a minor one an odd number
  (`flipSteps_major_minor`), and never more than 5 (`flipSteps_le_five_of_dist`, from `FlipDistance.flipDist_le_five`).
  So `Triads.lean`'s `every_triad_within_5`, there by `decide` over 364 words, follows from the general theorem
  (`every_triad_within_5_of_dist`: a shortest walk read as a word of P, L, R, from every triad, `exists_word_le_five`).
* **Symmetric scales** (`Bridge/Symmetric.lean`). `Symmetric.lean`'s `keptBy` is membership in the stabiliser of the
  scale's set of notes (`keptBy_iff_mem_stabilizer`), so music-conjectures' modes of limited transposition
  (`LimitedTransposition.lean`, Hook 2023 §6.5) give: `limited_transposition` from `ZMod.limitedTransposition_twelve`
  (`limited_transposition_of_period`); kept by the octave only when the number of distinct notes shares no factor with
  the clock, on every clock (`kept_only_by_zero_of_coprime`), so `seven_note_scales_only_octave` for every set of
  seven notes (`seven_note_scales_only_octave_of_coprime`); `keptBy_add` from the stabiliser being a subgroup
  (`keptBy_add_of_stabilizer`); `stacked_shift_mem` on every clock from `AddAction.stabilizer_le_stabilizer_add`
  (`stacked_shift_mem_of_stabilizer`, a stack being the pointwise sum, `stacked_toFinset`); and a scale holds the copy
  of its dividing chord on `r` exactly when `r` is one of its notes (`holdsCopy_iff_mem`, the general half of
  `chords_held`).
* **Uniform triadic transformations** (`Bridge/Uniform.lean`). Hearsight's `UTT n` (`UTT.lean`) acts on the triads as
  Hook's `UniformTriadic.UTT n`, on every clock (`act_eq`), so Hook's theorem holds for it on every clock: a one-to-one
  map of the triads that does the same in every key is a UTT (`uniform_of_commute`).
* **Mirrors** (`Bridge/Mirrors.lean`). Hearsight's mirrors, transpositions and flips are music-conjectures' (`mirror_eq`,
  `T_eq`, `P_eq`, `L_eq`, `R_eq`), so Hook's centralizer theorem holds for them: a one-to-one map of the 24 triads
  commutes with P, L and R exactly when it is a transposition or a mirror (`commutes_flips_iff`, from
  `NeoRiemannian.centralizer_plrGroup`; `Mirror.lean` proves only that the mirrors commute). On 12 notes.
* **Tours** (`Bridge/Tours.lean`). Hearsight's graph of flips is music-conjectures' graph of P, L, R
  (`flipGraph24_iso`), so it has 62 Hamiltonian cycles (`flips_hamiltonian_cycles`, from
  `NeoRiemannian.card_isHamiltonianCycle_plrGraph`), the count `Tours.lean` leaves to the Python.

* **Regions** (`Bridge/Regions.lean`). Hearsight's test of connection, a search with fuel, is right for every
  touching and every list of pads (`connected_iff`: the pads induce a connected graph). So a region with steps 4 and 3
  is a connected fundamental domain of music-conjectures' note lattice (`isRegion_thirds_iff`; through the six pads,
  `isRegion_pads_iff`, after a mirror of the second step), every region is linked to every other by moves and swaps
  (`regions_linked_thirds`, `regions_linked_pads`, from `Regions.Periodic.mo92966_main` and `allLinked_hex`), and there
  are 747 through the thirds up to moving (`regions_count_thirds`, from `Regions.Sweep.Square.count_twelve`). The 3,487
  through the six pads (`count_twelve_hex`) carries over the same way but is not imported: its module takes 20 minutes.

Not linked, and why: music-conjectures' symmetric chords (`Paths/SymmetricChords.lean`) are about arc-transitive
graphs, a different notion from `Symmetric.lean`'s limited transposition (linked above through
`LimitedTransposition.lean`). `Symmetric.lean`'s strips of pads, `inverse_forms` and the chords a scale lists stay facts of
12 notes checked by `decide`.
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

/-- **Myhill's property on every coprime clock**: when the clock's `n` notes and the scale's `d` share no factor, every
interval spanning a number of scale steps that is not a whole number of turns comes in exactly two sizes (Clough and
Douthett 1991, Def. 1.12 p. 103; `IsMaximallyEven.hasMyhillProperty_iff`). On 12 notes and 7, `Scale.lean`'s seconds
are whole and half steps. -/
theorem spread_myhill (n d m : ℕ) (hd : 0 < d) (hcop : Nat.Coprime n d) : HasMyhillProperty d (jFun n d m) :=
  ((isMaximallyEven_jFun (by exact_mod_cast hd) _ _).hasMyhillProperty_iff (by exact_mod_cast hd)
    (isCyclic_jFun (by exact_mod_cast hd) _ _)).mpr (Int.isCoprime_iff_gcd_eq_one.mpr (by exact_mod_cast hcop))

/-- **Generated on every coprime clock**: Hearsight's scale of `d` notes on a clock of `n` is a stack of one generator
(the fifth, for 7 notes of 12: `ModeChain.lean`'s windows of seven fifths), when `n` and `d` share no factor (Clough
and Douthett 1991, Def. 3.1 p. 144 and Thm 3.1 pp. 148-149; `isGeneratedBy_jFun`). -/
theorem spread_generated (n d m : ℕ) (hd : 0 < d) (hcop : Nat.Coprime n d) :
    ∃ k g, IsGeneratedBy d (jFun n d m) k g ∧ (n : ℤ) ∣ d * g + 1 :=
  isGeneratedBy_jFun (by exact_mod_cast hd) (Int.isCoprime_iff_gcd_eq_one.mpr (by exact_mod_cast hcop)) _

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

/-- Hearsight's strong move is the one of music-conjectures on 12 notes (`Fin 12` and `ZMod 12` are the same
type). -/
theorem strong_eq (a b : PC) :
    strong a b = Progression.strong (show ZMod 12 from a) (show ZMod 12 from b) := by
  revert a b
  show ∀ a b : Fin 12, _
  decide +kernel

/-- Hearsight's strong move is the strong move of music-conjectures' note clocks (`ProgressionClock.strong`, the
places ±1, ±2, ±5 of the chain of a generator, stated for every clock and every generator), on 12 notes with the
fifth. -/
theorem strong_eq_clock (a b : PC) :
    strong a b = ProgressionClock.strong (7 : ZMod 12) (show ZMod 12 from a) (show ZMod 12 from b) := by
  rw [strong_eq, ProgressionClock.strong_twelve]

/-- Every chord the pile settles, except by a prolongation or the Lydian II to IV, is reached by a
strong move in the sense of Hearsight's loop shapes: `ProgressionClock.settles_strong`, proved on every clock and for
every generator, read on 12 notes with the fifth (where `Progression.dep` is `ProgressionClock.dep 7`). -/
theorem strong_of_settles (pop : Bool) (k : ProgressionClock.Key 12) (y x : ProgressionClock.Chord 12)
    (r : Progression.Rule) (h : ProgressionClock.dep (7 : ZMod 12) pop k y x = some r)
    (h0 : r ≠ .prolongation) (h1 : r ≠ .lydianTwoFour) :
    strong (show PC from y.root) (show PC from x.root) = true := by
  rw [strong_eq_clock, ProgressionClock.strong_comm]
  exact ProgressionClock.settles_strong _ pop k y x r h h0 h1

/-- The chords a loop of four rests on, in music-conjectures (`ProgressionClock.restsOn`, stated on every clock: entered
by a strong move, left by a weak one), are the slots Hearsight's loop shapes call destinations (`roles`, on the root
moves out of each slot, round the loop). -/
theorem restsOn_eq_destinations (a b c d : ProgressionClock.Chord 12) :
    ProgressionClock.restsOn (7 : ZMod 12) [a, b, c, d] =
      ([a, b, c, d].zip (roles (strong (show PC from a.root) (show PC from b.root))
        (strong (show PC from b.root) (show PC from c.root)) (strong (show PC from c.root) (show PC from d.root))
        (strong (show PC from d.root) (show PC from a.root)))).filterMap
        (fun p => if p.2 = .destination then some p.1 else none) := by
  rw [strong_eq_clock, strong_eq_clock, strong_eq_clock, strong_eq_clock]
  simp only [ProgressionClock.restsOn, List.length_cons, List.length_nil, List.range_succ, List.range_zero]
  simp only [List.nil_append, List.cons_append, List.filterMap_cons, List.filterMap_nil]
  norm_num [List.getD]
  generalize ProgressionClock.strong (7 : ZMod 12) a.root b.root = s0
  generalize ProgressionClock.strong (7 : ZMod 12) b.root c.root = s1
  generalize ProgressionClock.strong (7 : ZMod 12) c.root d.root = s2
  generalize ProgressionClock.strong (7 : ZMod 12) d.root a.root = s3
  cases s0 <;> cases s1 <;> cases s2 <;> cases s3 <;> simp [roles, role]

/-- Hearsight's pivot chords, counted from the two keys' triads, are music-conjectures' count of shared placements of
    the major, minor and diminished triads on the chain of fifths, for the window moved by `keyMove` (read round the
    clock of 12), for every pair of the 24 keys. -/
theorem pivots_agree : ∀ h : PC, ∀ hm : Bool, ∀ t : PC, ∀ m : Bool,
    (KeyNear.sharedChords h hm t m).length = Pivots.shared 12 7 Pivots.triads ((KeyNear.keyMove h hm t m) % 12).toNat := by
  decide +kernel

/-- **Pivot chords from the general count.** On the chain of fifths without end, windows of seven `k` places apart
share `7 - w - k` placements of a chord of width `w` (`Pivots.card_shared`, for every window, width and distance):
two triads of width 4 (major, minor), one of width 6 (diminished). Hearsight's count of the triads two keys share is
that sum, with `k` the places `keyMove` moves the window (`KeyNear.pivots_by_move` reads it round the clock of 12,
by `decide`). -/
theorem pivots_by_card_shared (h : PC) (hm : Bool) (t : PC) (m : Bool) (s : ℤ) :
    (KeyNear.sharedChords h hm t m).length =
      2 * (Pivots.placements 7 4 s ∩ Pivots.placements 7 4 (s + ((KeyNear.keyMove h hm t m).natAbs : ℕ))).card +
        (Pivots.placements 7 6 s ∩ Pivots.placements 7 6 (s + ((KeyNear.keyMove h hm t m).natAbs : ℕ))).card := by
  rw [Pivots.card_shared, Pivots.card_shared, KeyNear.pivots_by_move]

/-- **Lerdahl's table, printed and computed.** The regional distances `KeyNear.lerdahlRegions` prints (Lerdahl 2001,
Fig. 2.27a p. 69) are the smallest sums of pivot steps music-conjectures computes (`ProgressionClock.regionTable`, after
Lerdahl 1988, Fig. 22a, stated on every clock with a generator) for 23 of the 24 regions; at ♯IV the table prints 30
and the smallest sum is 28 (through ♯iv, then its parallel major). A check of the data, not a general theorem. -/
theorem lerdahl_printed_computed :
    (KeyNear.lerdahlRegions.filter fun r =>
        (ProgressionClock.regionTable (7 : ZMod 12)).getD (2 * r.2.1.val + if r.2.2.1 then 1 else 0) none !=
          some r.2.2.2).map (·.1) = ["♯IV"] := by
  decide +kernel

end Bridge
