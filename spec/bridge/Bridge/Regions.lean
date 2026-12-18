import MusicSpec
import MusicConjectures.Regions.PadsAndTriads
import MusicConjectures.Regions.SweepSquare

/-!
# Regions: Hearsight's one-octave regions are music-conjectures' connected fundamental domains

`MusicSpec/Regions.lean` tests whether a set of pads is in one piece by a search with fuel (`connected`: rounds of
pads touching the pads added the round before, `reach`, at most as many rounds as there are pads). Here the search is
proved right, for both touchings and every list of pads: it says yes exactly when the pads, as vertices of the graph
of touching pads (`touchGraph`, Mathlib's `SimpleGraph`), induce a connected graph (`connected_iff`). The proof keeps
three facts through the rounds: every pad reached is reached by touching pads of the set, the pads not in the last
round have all their touching pads of the set already reached, and each round that adds nothing ends the search,
while each round that adds something adds at least one new pad, so the fuel never runs out first.

Then a region (`isRegion`: as many pads as notes, every note once, in one piece) is a connected fundamental domain of
music-conjectures (`FundamentalDomains.IsConnectedDomain`, the question of D. Feldman, MathOverflow 92966, 2012), on
12 notes with the steps 4 and 3, the pads read as points of `ℤ²`:

* touching by thirds is the square grid `FundamentalDomains.grid 2`, the pad `(a, b)` the point `(a, b)`
  (`isRegion_thirds_iff`);
* touching as hexagonal pads is `Regions.Periodic.hexGrid`, whose third direction is `(1, 1)` where Hearsight's is
  `(1, -1)`: the pad `(a, b)` is the point `(a, -b)`, a mirror, which turns the Tonnetz layout (steps 4 and −3) into
  the steps 4 and 3 (`isRegion_pads_iff`); the Exquis layout has the same regions (`tonnetz_exquis_same_regions`).

So the general theorems carry over, stated with Hearsight's own `isRegion`:

* **R. Bacher's swaps link all regions** (his answer to MathOverflow 92966, 2012, proved in music-conjectures for
  every subgroup of finite index of `ℤⁿ`, `Regions.Periodic.allLinked_grid` and `mo92966_main`, and for the
  hexagonal pads, `allLinked_hex`): any two regions are joined by steps, each a move by pads holding the same note or
  one pad of the region swapped for another (`swap`), through regions (`regions_linked_thirds`,
  `regions_linked_pads`);
* **747 regions by thirds, up to moving** (`regions_count_thirds`, from `Regions.Sweep.Square.count_twelve`). The
  hexagonal count, 3487 (`TwelveHex.count_twelve_hex`), is carried over the same way by `isRegion_pads_iff`; it is not
  imported here, its proof takes about 20 minutes and 18 GB.
-/

namespace Bridge

open Regions (Pad Touching nextRound reach connected isRegion noteAt)
open FundamentalDomains (grid)
open NoteGrid (toV noteHom noteLattice)

/-! ## Lists as sets -/

theorem pad_add_eq (p q : Pad) : Regions.Pad.add p q = p + q := rfl

theorem contains_iff (l : List Pad) (p : Pad) : l.contains p = true ↔ p ∈ l := by
  simp

theorem mem_dedup (p : Pad) (l : List Pad) : p ∈ Regions.dedup l ↔ p ∈ l := by
  induction l with
  | nil => simp [Regions.dedup]
  | cons q l ih =>
    simp only [Regions.dedup]
    split
    · rename_i h
      rw [contains_iff] at h
      rw [ih]
      constructor
      · exact List.mem_cons_of_mem q
      · intro hp
        rcases List.mem_cons.mp hp with rfl | hp
        · exact h
        · exact hp
    · simp [ih]

theorem nodup_dedup (l : List Pad) : (Regions.dedup l).Nodup := by
  induction l with
  | nil => simp [Regions.dedup]
  | cons q l ih =>
    simp only [Regions.dedup]
    split
    · exact ih
    · rename_i h
      rw [contains_iff] at h
      exact List.nodup_cons.mpr ⟨by rwa [mem_dedup], ih⟩

theorem mem_nextRound (t : Touching) (cells seen front : List Pad) (q : Pad) :
    q ∈ nextRound t cells seen front ↔ (∃ p ∈ front, ∃ v ∈ t.steps, q = p + v) ∧ q ∈ cells ∧ q ∉ seen := by
  simp only [nextRound, mem_dedup, List.mem_filter, List.mem_flatMap, List.mem_map, Bool.and_eq_true,
    contains_iff, Bool.not_eq_true', pad_add_eq]
  constructor
  · rintro ⟨⟨p, hp, v, hv, rfl⟩, h1, h2⟩
    refine ⟨⟨p, hp, v, hv, rfl⟩, h1, ?_⟩
    simpa using h2
  · rintro ⟨⟨p, hp, v, hv, rfl⟩, h1, h2⟩
    refine ⟨⟨p, hp, v, hv, rfl⟩, h1, ?_⟩
    simpa using h2

/-! ## The search is right -/

/-- A property kept along the edges of a graph holds at the end of every walk. -/
theorem reachable_closed {W : Type*} {G : SimpleGraph W} (P : W → Prop) (hP : ∀ x y, G.Adj x y → P x → P y)
    {x y : W} (h : G.Reachable x y) (hx : P x) : P y := by
  obtain ⟨w⟩ := h
  induction w with
  | nil => exact hx
  | cons h _ ih => exact ih (hP _ _ h hx)

section Search

variable {V : Type*} (H : SimpleGraph V) (e : Pad → V) (t : Touching)

/-- `p` is reached from `c` through the pads of `cs`, seen in `H` through `e`. -/
def Linked (cs : List Pad) (c p : Pad) : Prop :=
  ∀ (h1 : e c ∈ e '' {x | x ∈ cs}) (h2 : e p ∈ e '' {x | x ∈ cs}),
    (H.induce (e '' {x | x ∈ cs})).Reachable ⟨e c, h1⟩ ⟨e p, h2⟩

variable {H e t}

/-- **The rounds of the search.** Started from pads of `cs` that are all reached, with the pads outside the last
round closed (their touching pads of `cs` already seen), each pad once, and more fuel than pads left to see: the
pads it returns are reached, closed, and include those it started from. -/
theorem reach_spec (hadj : ∀ p q, H.Adj (e p) (e q) ↔ ∃ v ∈ t.steps, q = p + v) (cs : List Pad) (c : Pad) :
    ∀ (k : ℕ) (seen front : List Pad), (∀ p ∈ seen, p ∈ cs) → (∀ p ∈ seen, Linked H e cs c p) →
      front ⊆ seen → (∀ p ∈ seen, p ∉ front → ∀ v ∈ t.steps, p + v ∈ cs → p + v ∈ seen) →
      seen.Nodup → cs.length < seen.length + k →
      (∀ p ∈ reach t cs k seen front, p ∈ cs ∧ Linked H e cs c p) ∧
      (∀ p ∈ reach t cs k seen front, ∀ v ∈ t.steps, p + v ∈ cs → p + v ∈ reach t cs k seen front) ∧
      seen ⊆ reach t cs k seen front := by
  intro k
  induction k with
  | zero =>
    intro seen front hsub _ _ _ hnd hlen
    have := (List.subperm_of_subset hnd hsub).length_le
    omega
  | succ k ih =>
    intro seen front hsub hlk hfs hcl hnd hlen
    simp only [reach]
    split
    · rename_i hempty
      refine ⟨fun p hp => ⟨hsub p hp, hlk p hp⟩, ?_, fun _ h => h⟩
      intro p hp v hv hq
      by_contra hns
      by_cases hpf : p ∈ front
      · have hin : p + v ∈ nextRound t cs seen front :=
          (mem_nextRound _ _ _ _ _).2 ⟨⟨p, hpf, v, hv, rfl⟩, hq, hns⟩
        rw [List.isEmpty_iff] at hempty
        rw [hempty] at hin
        simp at hin
      · exact hns (hcl p hp hpf v hv hq)
    · rename_i hne
      have hnew := mem_nextRound t cs seen front
      obtain ⟨h1, h2, h3⟩ := ih (seen ++ nextRound t cs seen front) (nextRound t cs seen front)
        (by
          intro p hp
          rcases List.mem_append.mp hp with hp | hp
          · exact hsub p hp
          · exact ((hnew p).1 hp).2.1)
        (by
          intro p hp
          rcases List.mem_append.mp hp with hp | hp
          · exact hlk p hp
          · obtain ⟨⟨q, hq, v, hv, rfl⟩, hpc, -⟩ := (hnew _).1 hp
            intro hc1 hc2
            have hq2 : e q ∈ e '' {x | x ∈ cs} := ⟨q, hsub q (hfs hq), rfl⟩
            refine (hlk q (hfs hq) hc1 hq2).trans (SimpleGraph.Adj.reachable ?_)
            exact (hadj q (q + v)).2 ⟨v, hv, rfl⟩)
        (fun p hp => List.mem_append_right _ hp)
        (by
          intro p hp hpn v hv hq
          rcases List.mem_append.mp hp with hp | hp
          · by_cases hpf : p ∈ front
            · by_cases hs : p + v ∈ seen
              · exact List.mem_append_left _ hs
              · exact List.mem_append_right _ ((hnew _).2 ⟨⟨p, hpf, v, hv, rfl⟩, hq, hs⟩)
            · exact List.mem_append_left _ (hcl p hp hpf v hv hq)
          · exact absurd hp hpn)
        (by
          refine List.nodup_append.mpr ⟨hnd, nodup_dedup _, ?_⟩
          intro a ha b hb hab
          subst hab
          exact ((hnew a).1 hb).2.2 ha)
        (by
          have : 0 < (nextRound t cs seen front).length := by
            cases hn : nextRound t cs seen front with
            | nil => simp [hn] at hne
            | cons _ _ => simp
          simp only [List.length_append]
          omega)
      exact ⟨h1, h2, fun p hp => h3 (List.mem_append_left _ hp)⟩

/-- **The search is right**, for a graph `H` whose edges from a pad are the touching steps, read through a one-to-one
`e`: `connected` says yes exactly when the pads induce a connected graph in `H`. -/
theorem connected_iff_of (he : Function.Injective e) (hadj : ∀ p q, H.Adj (e p) (e q) ↔ ∃ v ∈ t.steps, q = p + v)
    (cells : List Pad) : connected t cells = true ↔ (H.induce (e '' {p | p ∈ cells})).Connected := by
  have hS : e '' {p | p ∈ cells} = e '' {p | p ∈ Regions.dedup cells} := by
    ext x; simp [mem_dedup]
  rw [hS]
  unfold connected
  have hnd := nodup_dedup cells
  generalize Regions.dedup cells = cs at hnd ⊢
  cases cs with
  | nil =>
    simp only [Bool.false_eq_true, false_iff]
    intro h
    obtain ⟨⟨x, hx⟩⟩ := h.nonempty
    simp at hx
  | cons c rest =>
    simp only
    have hc : c ∈ c :: rest := List.mem_cons_self
    obtain ⟨hsound, hclosed, hsub⟩ := reach_spec hadj (c :: rest) c (c :: rest).length [c] [c]
      (by simp) (by
        intro p hp h1 h2
        obtain rfl := List.mem_singleton.mp hp
        rfl)
      (fun _ h => h) (fun p hp hpf => absurd hp hpf) (List.nodup_singleton c) (by simp)
    generalize reach t (c :: rest) (c :: rest).length [c] [c] = r at hsound hclosed hsub
    have hc1 : e c ∈ e '' {x | x ∈ c :: rest} := ⟨c, hc, rfl⟩
    constructor
    · intro hall
      rw [SimpleGraph.connected_iff]
      refine ⟨?_, ⟨⟨e c, hc1⟩⟩⟩
      have hr : ∀ (y : e '' {x | x ∈ c :: rest}),
          (H.induce (e '' {x | x ∈ c :: rest})).Reachable ⟨e c, hc1⟩ y := by
        rintro ⟨_, p, hp, rfl⟩
        have hpr : p ∈ r := by
          have := List.all_eq_true.mp hall p hp
          simpa using this
        exact (hsound p hpr).2 hc1 _
      intro x y
      exact (hr x).symm.trans (hr y)
    · intro hconn
      apply List.all_eq_true.mpr
      intro q hq
      rw [contains_iff]
      have hP := reachable_closed (G := H.induce (e '' {x | x ∈ c :: rest}))
        (fun y => ∃ p ∈ r, e p = y.1) (by
          intro x y hxy hx
          obtain ⟨p, hp, hpe⟩ := hx
          obtain ⟨q', hq', hy'⟩ := y.2
          have hA : H.Adj (e p) (e q') := by
            have h0 : H.Adj x.1 y.1 := hxy
            rwa [← hpe, ← hy'] at h0
          obtain ⟨v, hv, rfl⟩ := (hadj p q').1 hA
          exact ⟨p + v, hclosed p hp v hv hq', hy'⟩)
        (hconn.preconnected ⟨e c, hc1⟩ ⟨e q, q, hq, rfl⟩) ⟨c, hsub (List.mem_singleton_self c), rfl⟩
      obtain ⟨p, hp, hpe⟩ := hP
      rwa [← he hpe]

end Search

/-- The graph of touching pads: two pads touch when one is the other moved by one of the steps of `t`. -/
def touchGraph (t : Touching) : SimpleGraph Pad :=
  SimpleGraph.fromRel fun p q => ∃ v ∈ t.steps, q = p + v

/-- The steps of both touchings go both ways, and none stays in place. -/
theorem steps_neg (t : Touching) : ∀ v ∈ t.steps, -v ∈ t.steps ∧ v ≠ 0 := by
  cases t <;> decide

theorem touchGraph_adj (t : Touching) (p q : Pad) : (touchGraph t).Adj p q ↔ ∃ v ∈ t.steps, q = p + v := by
  simp only [touchGraph, SimpleGraph.fromRel_adj, ne_eq]
  constructor
  · rintro ⟨-, h | ⟨v, hv, rfl⟩⟩
    · exact h
    · exact ⟨-v, (steps_neg t v hv).1, by simp⟩
  · rintro ⟨v, hv, rfl⟩
    refine ⟨fun h => (steps_neg t v hv).2 ?_, Or.inl ⟨v, hv, rfl⟩⟩
    simpa using h.symm

/-- **The search with fuel is right**, for both touchings and every list of pads: `connected t cells` exactly when
the pads induce a connected graph of touching pads. -/
theorem connected_iff (t : Touching) (cells : List Pad) :
    connected t cells = true ↔ ((touchGraph t).induce {p | p ∈ cells}).Connected := by
  rw [connected_iff_of (H := touchGraph t) (e := id) Function.injective_id (touchGraph_adj t), Set.image_id]

/-! ## Regions are connected fundamental domains -/

section Domains

open Pointwise

/-- A one-to-one map of the pads onto the points of `ℤ²` that keeps sums, whose steps from each pad are the
touching steps of `t` in the graph `G`, and whose notes (steps `sa`, `sb` on `m` notes) are Hearsight's (steps `s`). -/
structure Chart (m : ℕ) (s : Int × Int) (t : Touching) (G : SimpleGraph (Fin 2 → ℤ)) (sa sb : ℤ) where
  e : Pad ≃+ (Fin 2 → ℤ)
  adj : ∀ p x, G.Adj (e p) x ↔ ∃ v ∈ t.steps, x = e (p + v)
  note : ∀ p q, noteAt m s p = noteAt m s q ↔ noteHom m sa sb (e p) = noteHom m sa sb (e q)

variable {m : ℕ} {s : Int × Int} {t : Touching} {G : SimpleGraph (Fin 2 → ℤ)} {sa sb : ℤ}

theorem Chart.adj' (c : Chart m s t G sa sb) (p q : Pad) : G.Adj (c.e p) (c.e q) ↔ ∃ v ∈ t.steps, q = p + v := by
  rw [c.adj]
  simp only [c.e.injective.eq_iff]

theorem coe_toFinset_map (e : Pad ≃+ (Fin 2 → ℤ)) (cells : List Pad) :
    (((cells.map e).toFinset : Finset (Fin 2 → ℤ)) : Set (Fin 2 → ℤ)) = e '' {p | p ∈ cells} := by
  ext x; simp

/-- Every note once on as many pads as notes is a fundamental domain of the pads holding the note of the first. -/
theorem notes_iff [NeZero m] (c : Chart m s t G sa sb) (hsurj : Function.Surjective (noteHom m sa sb))
    (cells : List Pad) :
    ((Regions.dedup cells).length = m ∧ ((Regions.dedup cells).map (noteAt m s)).Nodup) ↔
      FundamentalDomains.IsFundamentalDomain (noteLattice m sa sb) (cells.map c.e).toFinset := by
  rw [noteLattice, NoteGrid.isFundamentalDomain_ker_iff _ hsurj, ZMod.card]
  have hset : (cells.map c.e).toFinset = ((Regions.dedup cells).map c.e).toFinset := by
    ext x; simp [mem_dedup]
  have hcard : ((cells.map c.e).toFinset).card = (Regions.dedup cells).length := by
    rw [hset, List.toFinset_card_of_nodup ((nodup_dedup cells).map c.e.injective), List.length_map]
  rw [hcard, List.nodup_map_iff_inj_on (nodup_dedup cells), and_comm]
  refine and_congr_left' ⟨fun h => ?_, fun h x hx y hy hxy => ?_⟩
  · rintro _ hx _ hy hxy
    simp only [List.coe_toFinset, List.mem_map, Set.mem_ofPred_eq] at hx hy
    obtain ⟨x, hx, rfl⟩ := hx
    obtain ⟨y, hy, rfl⟩ := hy
    rw [h x ((mem_dedup _ _).2 hx) y ((mem_dedup _ _).2 hy) ((c.note x y).2 hxy)]
  · refine c.e.injective (h ?_ ?_ ((c.note x y).1 hxy)) <;> rw [Finset.mem_coe, List.mem_toFinset]
    · exact List.mem_map_of_mem ((mem_dedup _ _).1 hx)
    · exact List.mem_map_of_mem ((mem_dedup _ _).1 hy)

/-- **A region is a connected fundamental domain**, through a chart. -/
theorem isRegion_iff_of [NeZero m] (c : Chart m s t G sa sb) (hsurj : Function.Surjective (noteHom m sa sb))
    (cells : List Pad) :
    isRegion m s t cells = true ↔ NoteGrid.IsDomainOf G m sa sb (cells.map c.e).toFinset := by
  unfold isRegion
  simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq]
  rw [connected_iff_of c.e.injective c.adj', NoteGrid.IsDomainOf, ← notes_iff c hsurj, coe_toFinset_map]
  have hS : c.e '' {p | p ∈ Regions.dedup cells} = c.e '' {p | p ∈ cells} := by
    ext x; simp [mem_dedup]
  rw [hS]

/-- The pad `(a, b)` is the point `(a, b)`. -/
def straight : Pad ≃+ (Fin 2 → ℤ) where
  toFun := toV
  invFun v := (v 0, v 1)
  left_inv _ := rfl
  right_inv := NoteGrid.toV_surjective
  map_add' := NoteGrid.toV_add

/-- The pad `(a, b)` is the point `(a, -b)`: Hearsight's third hexagonal direction `(1, -1)` is `hexGrid`'s `(1, 1)`. -/
def mirrored : Pad ≃+ (Fin 2 → ℤ) where
  toFun p := toV (p.1, -p.2)
  invFun v := (v 0, -v 1)
  left_inv p := by simp
  right_inv v := by funext i; fin_cases i <;> simp [toV]
  map_add' p q := by funext i; fin_cases i <;> simp [toV, add_comm]

theorem straight_apply (p : Pad) : straight p = toV p := rfl
theorem mirrored_apply (p : Pad) : mirrored p = toV (p.1, -p.2) := rfl

/-- Touching by thirds is the square grid, the pads unmoved; the notes of steps 4 and 3 are the same. -/
def thirdsChart : Chart 12 (4, 3) .thirds (grid 2) 4 3 where
  e := straight
  adj p x := by
    rw [straight_apply, NoteGrid.grid_adj_toV_iff]
    simp only [NoteGrid.squareDirs, Touching.steps, List.mem_cons, List.not_mem_nil, or_false,
      exists_eq_or_imp, exists_eq_left, straight_apply]
    tauto
  note p q := by
    rw [straight_apply, straight_apply, NoteGrid.noteHom_toV_eq_iff]
    simp only [noteAt, Pads.padNote, NoteGrid.noteZ]

/-- Hexagonal touching is `hexGrid` through the mirror; the Tonnetz layout's notes (steps 4 and −3) become the
steps 4 and 3. -/
def padsChart : Chart 12 (4, -3) .pads Regions.Periodic.hexGrid 4 3 where
  e := mirrored
  adj p x := by
    rw [mirrored_apply, NoteGrid.adjDirs_hex]
    simp only [NoteGrid.hexDirs, NoteGrid.squareDirs, Touching.steps, Pads.neighbours, List.mem_append,
      List.mem_cons, List.not_mem_nil, or_false, or_assoc, exists_eq_or_imp, exists_eq_left, mirrored_apply,
      Prod.fst_add, Prod.snd_add, Prod.mk_add_mk, neg_add, neg_neg, neg_zero, add_zero]
    simp only [← sub_eq_add_neg]
    tauto
  note p q := by
    rw [mirrored_apply, mirrored_apply, NoteGrid.noteHom_toV_eq_iff]
    simp only [noteAt, Pads.padNote, NoteGrid.noteZ, mul_neg, neg_mul]

theorem noteHom_surjective_twelve : Function.Surjective (noteHom 12 4 3) :=
  NoteGrid.noteHom_surjective_of (p := 1) (q := -1) (by norm_num)

/-- **Regions by thirds are the connected fundamental domains of music-conjectures** (MathOverflow 92966), on 12
notes with steps 4 and 3, the pad `(a, b)` the point `(a, b)` (`NoteGrid.toSet`). -/
theorem isRegion_thirds_iff (cells : List Pad) :
    isRegion 12 (4, 3) .thirds cells = true ↔
      FundamentalDomains.IsConnectedDomain (noteLattice 12 4 3) (NoteGrid.toSet cells) :=
  isRegion_iff_of thirdsChart noteHom_surjective_twelve cells

/-- **Hexagonal regions of the Tonnetz layout are the domains of the hexagonal pads**, `hexGrid`, through the
mirror `(a, b) ↦ (a, -b)`. -/
theorem isRegion_pads_iff (cells : List Pad) :
    isRegion 12 (4, -3) .pads cells = true ↔
      FundamentalDomains.IsFundamentalDomain (noteLattice 12 4 3) (NoteGrid.toSet (cells.map fun p => (p.1, -p.2))) ∧
        (Regions.Periodic.hexGrid.induce
          (NoteGrid.toSet (cells.map fun p => (p.1, -p.2)) : Set (Fin 2 → ℤ))).Connected := by
  have : NoteGrid.toSet (cells.map fun p => (p.1, -p.2)) = (cells.map padsChart.e).toFinset := by
    simp only [NoteGrid.toSet, List.map_map, Function.comp_def, padsChart]
    rfl
  rw [this]
  exact isRegion_iff_of padsChart noteHom_surjective_twelve cells

/-- And so for the Exquis layout (steps 4 and 3), which has the same regions (`tonnetz_exquis_same_regions`). -/
theorem isRegion_pads_exquis_iff (cells : List Pad) :
    isRegion 12 (4, 3) .pads cells = true ↔
      FundamentalDomains.IsFundamentalDomain (noteLattice 12 4 3) (NoteGrid.toSet (cells.map fun p => (p.1, -p.2))) ∧
        (Regions.Periodic.hexGrid.induce
          (NoteGrid.toSet (cells.map fun p => (p.1, -p.2)) : Set (Fin 2 → ℤ))).Connected := by
  rw [← Regions.tonnetz_exquis_same_regions]
  exact isRegion_pads_iff cells

end Domains

/-! ## What carries over: the swaps and the count -/

section Transfer

open Pointwise

variable {m : ℕ} {s : Int × Int} {t : Touching} {G : SimpleGraph (Fin 2 → ℤ)} {sa sb : ℤ}

/-- One step between regions, in Hearsight's words: the pads moved by a pad holding the note of the starting pad
(`noteAt n s d = 0`), or one pad that leaves swapped for one that comes (`Regions.swap`, on the pads each once). -/
def moveOrSwap (n : ℕ) (s : Int × Int) (A B : List Pad) : Prop :=
  (∃ d : Pad, noteAt n s d = 0 ∧ ∀ p, p ∈ B ↔ ∃ q ∈ A, p = Regions.Pad.add q d) ∨
    ∃ leaves ∈ A, ∃ comes : Pad, ∀ p, p ∈ B ↔ p ∈ Regions.swap (Regions.dedup A) leaves comes

theorem noteAt_zero_iff (c : Chart m s t G sa sb) (d : Pad) : noteAt m s d = 0 ↔ c.e d ∈ noteLattice m sa sb := by
  have h := c.note d 0
  have h0 : noteAt m s 0 = 0 := by simp [noteAt, Pads.padNote]
  rw [map_zero, map_zero, h0] at h
  rw [noteLattice, AddMonoidHom.mem_ker]
  exact h

/-- A step of music-conjectures (`Regions.Periodic.Step`: a move by the lattice, or one point replaced) between the
pads read through a chart is a `moveOrSwap`. -/
theorem moveOrSwap_of_step (c : Chart m s t G sa sb) (A B : List Pad)
    (h : Regions.Periodic.Step (Multiplicative (noteLattice m sa sb)) (c.e '' {p | p ∈ A}) (c.e '' {p | p ∈ B})) :
    moveOrSwap m s A B := by
  rcases h with ⟨γ, hγ⟩ | ⟨x, hx, y, hB⟩
  · left
    have hlL : ((Multiplicative.toAdd γ : noteLattice m sa sb) : Fin 2 → ℤ) ∈ noteLattice m sa sb :=
      (Multiplicative.toAdd γ).2
    refine ⟨c.e.symm (Multiplicative.toAdd γ : noteLattice m sa sb),
      (noteAt_zero_iff c _).2 (by rwa [AddEquiv.apply_symm_apply]), fun p => ?_⟩
    have key : p ∈ B ↔ c.e p ∈ (γ • ·) '' (c.e '' {p | p ∈ A}) := by
      rw [← hγ]; exact (c.e.injective.mem_set_image (s := {p | p ∈ B})).symm
    simp only [key, pad_add_eq]
    simp only [Set.mem_image, Regions.Periodic.smul_eq]
    constructor
    · rintro ⟨_, ⟨q, hq, rfl⟩, hqp⟩
      refine ⟨q, hq, c.e.injective ?_⟩
      rw [map_add, AddEquiv.apply_symm_apply, ← hqp, add_comm]
    · rintro ⟨q, hq, rfl⟩
      exact ⟨c.e q, ⟨q, hq, rfl⟩, by rw [map_add, AddEquiv.apply_symm_apply, add_comm]⟩
  · right
    obtain ⟨leaves, hl, rfl⟩ := hx
    refine ⟨leaves, hl, c.e.symm y, fun p => ?_⟩
    have key : p ∈ B ↔ c.e p ∈ insert y (c.e '' {p | p ∈ A} \ {c.e leaves}) := by
      rw [← hB]; exact (c.e.injective.mem_set_image (s := {p | p ∈ B})).symm
    rw [key]
    simp only [Set.mem_insert_iff, Set.mem_sdiff, c.e.injective.mem_set_image, Set.mem_singleton_iff,
      c.e.injective.eq_iff, Set.mem_ofPred_eq, Regions.swap, List.mem_append, List.mem_singleton,
      (nodup_dedup A).mem_erase_iff, mem_dedup, AddEquiv.eq_symm_apply]
    tauto

/-- **Linked regions, through a chart**: when music-conjectures' steps link all connected fundamental domains of `G`
(`Regions.Periodic.AllLinked`), Hearsight's `moveOrSwap` links all regions. -/
theorem linked_of_allLinked [NeZero m] (c : Chart m s t G sa sb) (hsurj : Function.Surjective (noteHom m sa sb))
    (hall : Regions.Periodic.AllLinked G (Multiplicative (noteLattice m sa sb)))
    (X Y : {cells : List Pad // isRegion m s t cells = true}) :
    Relation.ReflTransGen (fun A B : {cells : List Pad // isRegion m s t cells = true} => moveOrSwap m s A.1 B.1)
      X Y := by
  have hdom : ∀ cells, isRegion m s t cells = true ↔
      Regions.Periodic.IsConnectedDomain G (Multiplicative (noteLattice m sa sb)) (c.e '' {p | p ∈ cells}) := by
    intro cells
    rw [isRegion_iff_of c hsurj, ← coe_toFinset_map, Regions.Periodic.IsConnectedDomain,
      Regions.Periodic.isFundamentalDomain_iff]
    rfl
  have hfin : ∀ D : {D : Set (Fin 2 → ℤ) // Regions.Periodic.IsConnectedDomain G (Multiplicative (noteLattice m sa sb)) D},
      D.1.Finite := fun D => Regions.Periodic.IsFundamentalDomain.finite inferInstance D.2.1
  have hlst : ∀ D, c.e '' {p | p ∈ (hfin D).toFinset.toList.map c.e.symm} = D.1 := by
    intro D; ext x; simp
  let ψ : {D : Set (Fin 2 → ℤ) // Regions.Periodic.IsConnectedDomain G (Multiplicative (noteLattice m sa sb)) D} →
      {cells : List Pad // isRegion m s t cells = true} :=
    fun D => ⟨(hfin D).toFinset.toList.map c.e.symm, (hdom _).2 (by rw [hlst]; exact D.2)⟩
  have same : ∀ A B : List Pad, c.e '' {p | p ∈ A} = c.e '' {p | p ∈ B} → moveOrSwap m s A B := by
    intro A B h
    left
    refine ⟨0, by simp [noteAt, Pads.padNote], fun p => ?_⟩
    have := congrArg (c.e p ∈ ·) h
    simp only [c.e.injective.mem_set_image, Set.mem_ofPred_eq, eq_iff_iff] at this
    simp [pad_add_eq, this]
  let DX : {D : Set (Fin 2 → ℤ) // Regions.Periodic.IsConnectedDomain G (Multiplicative (noteLattice m sa sb)) D} :=
    ⟨_, (hdom X.1).1 X.2⟩
  let DY : {D : Set (Fin 2 → ℤ) // Regions.Periodic.IsConnectedDomain G (Multiplicative (noteLattice m sa sb)) D} :=
    ⟨_, (hdom Y.1).1 Y.2⟩
  have h2 : Relation.ReflTransGen (fun A B : {cells : List Pad // isRegion m s t cells = true} =>
      moveOrSwap m s A.1 B.1) (ψ DX) (ψ DY) :=
    Relation.ReflTransGen.lift ψ
      (p := fun A B : {cells : List Pad // isRegion m s t cells = true} => moveOrSwap m s A.1 B.1)
      (fun a b hab => moveOrSwap_of_step c ((hfin a).toFinset.toList.map c.e.symm)
        ((hfin b).toFinset.toList.map c.e.symm) (by rw [hlst a, hlst b]; exact hab)) _ _ (hall DX DY)
  exact (Relation.ReflTransGen.head (r := fun A B : {cells : List Pad // isRegion m s t cells = true} =>
    moveOrSwap m s A.1 B.1) (a := X) (same X.1 (ψ DX).1 (hlst DX).symm) h2).tail (c := Y)
      (same (ψ DY).1 Y.1 (hlst DY))

/-- **Bacher's swaps link the regions by thirds** (12 notes, Exquis steps 4 and 3): any two are joined by moves and
swaps through regions. From music-conjectures' `Regions.Periodic.allLinked_grid` (the statement of MathOverflow
92966, `mo92966_main`, proved for every subgroup of finite index of `ℤⁿ`). -/
theorem regions_linked_thirds (X Y : {cells : List Pad // isRegion 12 (4, 3) .thirds cells = true}) :
    Relation.ReflTransGen (fun A B : {cells : List Pad // isRegion 12 (4, 3) .thirds cells = true} =>
      moveOrSwap 12 (4, 3) A.1 B.1) X Y :=
  linked_of_allLinked thirdsChart noteHom_surjective_twelve (Regions.Periodic.allLinked_grid _) X Y

/-- **And the hexagonal regions of the Tonnetz layout** (steps 4 and −3), from `allLinked_tonnetz_hex`. -/
theorem regions_linked_pads_tonnetz (X Y : {cells : List Pad // isRegion 12 (4, -3) .pads cells = true}) :
    Relation.ReflTransGen (fun A B : {cells : List Pad // isRegion 12 (4, -3) .pads cells = true} =>
      moveOrSwap 12 (4, -3) A.1 B.1) X Y :=
  linked_of_allLinked padsChart noteHom_surjective_twelve Regions.Periodic.allLinked_tonnetz_hex X Y

/-- The pads holding the starting note are the same in both layouts. -/
theorem noteAt_zero_layouts (d : Pad) : noteAt 12 (4, -3) d = 0 ↔ noteAt 12 (4, 3) d = 0 := by
  simp only [noteAt, Pads.padNote]
  omega

/-- **And the hexagonal regions of the Exquis layout** (steps 4 and 3), the same as the Tonnetz layout's. -/
theorem regions_linked_pads (X Y : {cells : List Pad // isRegion 12 (4, 3) .pads cells = true}) :
    Relation.ReflTransGen (fun A B : {cells : List Pad // isRegion 12 (4, 3) .pads cells = true} =>
      moveOrSwap 12 (4, 3) A.1 B.1) X Y := by
  have h := regions_linked_pads_tonnetz
    ⟨X.1, by rw [Regions.tonnetz_exquis_same_regions]; exact X.2⟩
    ⟨Y.1, by rw [Regions.tonnetz_exquis_same_regions]; exact Y.2⟩
  have h2 := Relation.ReflTransGen.lift
    (fun A : {cells : List Pad // isRegion 12 (4, -3) .pads cells = true} =>
      (⟨A.1, by rw [← Regions.tonnetz_exquis_same_regions]; exact A.2⟩ :
        {cells : List Pad // isRegion 12 (4, 3) .pads cells = true}))
    (p := fun A B : {cells : List Pad // isRegion 12 (4, 3) .pads cells = true} => moveOrSwap 12 (4, 3) A.1 B.1)
    (fun a b hab => by
      simp only [moveOrSwap] at hab ⊢
      simpa only [noteAt_zero_layouts] using hab) _ _ h
  exact h2

/-- **747 regions by thirds, up to moving** (12 notes, steps 4 and 3): a set of 747 regions such that every region
is a move of exactly one of them. From music-conjectures' `Regions.Sweep.Square.count_twelve`. -/
theorem regions_count_thirds : ∃ F : Finset (Finset Pad), F.card = 747 ∧
    (∀ E ∈ F, isRegion 12 (4, 3) .thirds E.toList = true) ∧
    ∀ cells, isRegion 12 (4, 3) .thirds cells = true →
      ∃! E, E ∈ F ∧ ∃ d : Pad, ∀ p, p ∈ cells ↔ ∃ q ∈ E, p = Regions.Pad.add q d := by
  obtain ⟨F, hcard, hF, hu⟩ := Regions.Sweep.Square.count_twelve
  let back : Finset (Fin 2 → ℤ) → Finset Pad := Finset.map straight.symm.toEquiv.toEmbedding
  have hback_inj : Function.Injective back := Finset.map_injective _
  have hback : ∀ E p, p ∈ back E ↔ straight p ∈ E := by
    intro E p
    simp only [back, Finset.mem_map_equiv]
    rfl
  have hmem : ∀ (cells : List Pad) p, p ∈ cells ↔ straight p ∈ NoteGrid.toSet cells :=
    fun _ _ => NoteGrid.toV_mem_toSet.symm
  have hpt : ∀ E d p, (∃ q ∈ back E, p = Regions.Pad.add q d) ↔ straight p ∈ straight d +ᵥ E := by
    intro E d p
    simp only [Finset.mem_vadd_finset, vadd_eq_add, pad_add_eq, hback]
    constructor
    · rintro ⟨q, hq, rfl⟩
      exact ⟨straight q, hq, by rw [map_add, add_comm]⟩
    · rintro ⟨y, hy, hyp⟩
      refine ⟨straight.symm y, by rwa [AddEquiv.apply_symm_apply], straight.injective ?_⟩
      rw [map_add, AddEquiv.apply_symm_apply, ← hyp, add_comm]
  have htr : ∀ cells E d, (∀ p, p ∈ cells ↔ ∃ q ∈ back E, p = Regions.Pad.add q d) ↔
      NoteGrid.toSet cells = straight d +ᵥ E := by
    intro cells E d
    constructor
    · intro h
      ext x
      obtain ⟨p, rfl⟩ := straight.surjective x
      rw [← hmem, h, hpt]
    · intro h p
      rw [hmem, h, hpt]
  refine ⟨F.image back, by rw [Finset.card_image_of_injective _ hback_inj, hcard], ?_, ?_⟩
  · intro E' hE'
    obtain ⟨E, hE, rfl⟩ := Finset.mem_image.1 hE'
    have : NoteGrid.toSet (back E).toList = E := by
      ext x
      obtain ⟨p, rfl⟩ := straight.surjective x
      rw [← hmem, Finset.mem_toList, hback]
    rw [isRegion_thirds_iff, this]
    exact hF E hE
  · intro cells hc
    obtain ⟨E, ⟨hE, a, ha⟩, hu'⟩ := hu _ ((isRegion_thirds_iff cells).1 hc)
    refine ⟨back E, ⟨Finset.mem_image_of_mem _ hE, straight.symm a,
      (htr cells E _).2 (by rw [AddEquiv.apply_symm_apply]; exact ha)⟩, ?_⟩
    rintro E' ⟨hE', d, hd⟩
    obtain ⟨E1, hE1, rfl⟩ := Finset.mem_image.1 hE'
    rw [hu' E1 ⟨hE1, straight d, (htr cells E1 d).1 hd⟩]

end Transfer

end Bridge
