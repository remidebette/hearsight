import MusicSpec
import KnownResults.Combinatorics.Graph.PLRHamiltonianCycles
import Bridge.Mirrors

/-!
# Tours: the 62 Hamiltonian cycles of Hearsight's flips

`MusicSpec/Tours.lean` walks the 24 triads one flip P, L, R at a time and says how many tours there are only as a
count of the Python (62 Hamiltonian cycles, `scripts/theory_props_test.py`), not proved. music-conjectures proves the
count on its graph of P, L, R (`NeoRiemannian.card_isHamiltonianCycle_plrGraph`, after G. Albini and S. Antonini,
§3 p. 5: 62 edge sets of closed walks that are Mathlib's `IsHamiltonianCycle`).

Here: Hearsight's graph of flips (`flipGraph24`: two triads joined when one is P, L or R of the other) is that graph,
the triads matched by `tri` (`flipGraph24_iso`), and a graph isomorphism keeps the Hamiltonian cycles one for one
(`card_hamiltonianCycles_congr`, for any two graphs). So Hearsight's flips have 62 Hamiltonian cycles
(`flips_hamiltonian_cycles`), each counted once whatever its start and direction.
-/

namespace Bridge

open SimpleGraph

/-- The edge sets of the Hamiltonian cycles of a graph. -/
def HamCycleEdges {V : Type} [DecidableEq V] (G : SimpleGraph V) : Type :=
  {s : Finset (Sym2 V) // ∃ (u : V) (p : G.Walk u u), p.IsHamiltonianCycle ∧ p.edges.toFinset = s}

theorem hamCycle_map {V W : Type} [DecidableEq V] [DecidableEq W] {G : SimpleGraph V} {H : SimpleGraph W}
    (e : G ≃g H) {s : Finset (Sym2 V)}
    (h : ∃ (u : V) (p : G.Walk u u), p.IsHamiltonianCycle ∧ p.edges.toFinset = s) :
    ∃ (u : W) (q : H.Walk u u), q.IsHamiltonianCycle ∧ q.edges.toFinset = s.image (Sym2.map e) := by
  obtain ⟨u, p, hp, rfl⟩ := h
  refine ⟨e u, p.map e.toHom, hp.map e.bijective, ?_⟩
  ext x
  simp [Walk.edges_map]

/-- **An isomorphism of graphs keeps the number of Hamiltonian cycles.** -/
theorem card_hamiltonianCycles_congr {V W : Type} [DecidableEq V] [DecidableEq W] {G : SimpleGraph V}
    {H : SimpleGraph W} (e : G ≃g H) : Nat.card (HamCycleEdges G) = Nat.card (HamCycleEdges H) := by
  refine Nat.card_congr
    { toFun := fun s => ⟨s.1.image (Sym2.map e), hamCycle_map e s.2⟩
      invFun := fun t => ⟨t.1.image (Sym2.map e.symm), hamCycle_map e.symm t.2⟩
      left_inv := fun s => Subtype.ext ?_
      right_inv := fun t => Subtype.ext ?_ }
  · simp [Finset.image_image, Function.comp_def, Sym2.map_map]
  · simp [Finset.image_image, Function.comp_def, Sym2.map_map]

/-- Hearsight's graph of flips: two triads joined when one is P, L or R of the other. -/
def flipGraph24 : SimpleGraph Triad := SimpleGraph.fromRel fun x y => y = P x ∨ y = L x ∨ y = R x

theorem flipGraph24_adj : ∀ x y : Triad,
    (flipGraph24.Adj x y ↔ NeoRiemannian.plrGraph.Adj (tri x) (tri y)) := by
  intro x y
  rw [flipGraph24, SimpleGraph.fromRel_adj, NeoRiemannian.plrGraph_adj_iff]
  revert x y
  decide +kernel

/-- Hearsight's graph of flips is music-conjectures' graph of P, L, R. -/
def flipGraph24_iso : flipGraph24 ≃g NeoRiemannian.plrGraph where
  toEquiv := tri
  map_rel_iff' := fun {x y} => (flipGraph24_adj x y).symm

/-- **Hearsight's flips have 62 Hamiltonian cycles**: 62 ways round the 24 triads, one flip at a time, each triad once,
    counted once whatever the start and the direction. -/
theorem flips_hamiltonian_cycles : Nat.card (HamCycleEdges flipGraph24) = 62 := by
  rw [card_hamiltonianCycles_congr flipGraph24_iso]
  exact NeoRiemannian.card_isHamiltonianCycle_plrGraph

end Bridge
