import MusicSpec
import KnownResults.GroupTheory.SpecificGroups.NeoRiemannian
import Bridge.Uniform

/-!
# Mirrors and flips: each group is all that commutes with the other

Hearsight's mirror of a triad (`Mirror.mirror`, `MusicSpec/Mirror.lean`) is music-conjectures' inversion
`NeoRiemannian.invert`, its transposition `T` is `NeoRiemannian.transpose`, and its flips P, L, R are the same flips
(`mirror_eq`, `T_eq`, `P_eq`, `L_eq`, `R_eq`, the kinds matched by `triEquiv 11`: Hearsight writes major `true`,
music-conjectures `false`). `Mirror.lean` proves that the mirrors commute with P, L and R and says that the converse,
J. Hook's centralizer theorem (*Exploring Musical Spaces*, 2023, pp. 328-329; music-conjectures:
`NeoRiemannian.centralizer_plrGroup`, after Crans, Fiore and Satyendra, *Musical actions of dihedral groups*, Amer.
Math. Monthly 116 (2009), Thm 6.1 p. 18), is not proved there. Here it is carried over: **a one-to-one map of the 24
triads that commutes with P, L and R is a transposition or a mirror** (`commutes_flips_iff`, both ways). On 12 notes,
since Hearsight's mirror of triads is defined on 12 notes.
-/

namespace Bridge

/-- Hearsight's triads as music-conjectures' (`NeoRiemannian.Triad`, `false` major). -/
abbrev tri : Triad ≃ NeoRiemannian.Triad := triEquiv 11

theorem mirror_eq : ∀ s : PC, ∀ t : Triad, tri (Mirror.mirror s 0 t) = NeoRiemannian.invert s (tri t) := by
  decide +kernel

theorem T_eq : ∀ k : PC, ∀ t : Triad, tri (T k t) = NeoRiemannian.transpose k (tri t) := by decide +kernel

theorem P_eq : ∀ t : Triad, tri (P t) = NeoRiemannian.P (tri t) := by decide +kernel
theorem L_eq : ∀ t : Triad, tri (L t) = NeoRiemannian.L (tri t) := by decide +kernel
theorem R_eq : ∀ t : Triad, tri (R t) = NeoRiemannian.R (tri t) := by decide +kernel

theorem T_P : ∀ k : PC, ∀ t : Triad, T k (P t) = P (T k t) := by decide
theorem T_L : ∀ k : PC, ∀ t : Triad, T k (L t) = L (T k t) := by decide
theorem T_R : ∀ k : PC, ∀ t : Triad, T k (R t) = R (T k t) := by decide

/-- A map of Hearsight's triads read as a permutation of music-conjectures'. -/
noncomputable def conj (f : Triad → Triad) (hf : Function.Bijective f) : Equiv.Perm NeoRiemannian.Triad :=
  tri.symm.trans ((Equiv.ofBijective f hf).trans tri)

theorem conj_apply (f : Triad → Triad) (hf : Function.Bijective f) (t : Triad) :
    conj f hf (tri t) = tri (f t) := by
  simp [conj]

/-- A flip of Hearsight's commuting with `f` is the flip of music-conjectures commuting with `conj f`. -/
theorem commute_of (f : Triad → Triad) (hf : Function.Bijective f) {F : Triad → Triad}
    {G : Equiv.Perm NeoRiemannian.Triad} (hFG : ∀ t, tri (F t) = G (tri t)) (h : ∀ t, f (F t) = F (f t)) :
    G * conj f hf = conj f hf * G := by
  refine Equiv.ext fun x => ?_
  obtain ⟨t, rfl⟩ := tri.surjective x
  simp only [Equiv.Perm.mul_apply, conj_apply, ← hFG, h]

/-- **Hook's centralizer theorem for Hearsight's triads.** A one-to-one map of the 24 triads commutes with P, L and R
    exactly when it is a transposition `T k` or a mirror. -/
theorem commutes_flips_iff (f : Triad → Triad) (hf : Function.Bijective f) :
    ((∀ t, f (P t) = P (f t)) ∧ (∀ t, f (L t) = L (f t)) ∧ (∀ t, f (R t) = R (f t))) ↔
      (∃ k : PC, ∀ t, f t = T k t) ∨ (∃ s : PC, ∀ t, f t = Mirror.mirror s 0 t) := by
  constructor
  · rintro ⟨hP, hL, hR⟩
    have hc : conj f hf ∈ Subgroup.centralizer (NeoRiemannian.plrGroup : Set (Equiv.Perm NeoRiemannian.Triad)) := by
      rw [Subgroup.mem_centralizer_iff]
      intro h hh
      induction hh using Subgroup.closure_induction with
      | mem x hx =>
        simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at hx
        rcases hx with rfl | rfl | rfl
        · exact commute_of f hf P_eq hP
        · exact commute_of f hf L_eq hL
        · exact commute_of f hf R_eq hR
      | one => simp
      | mul x y _ _ hx hy => exact (Commute.mul_left hx hy :)
      | inv x _ hx => exact (Commute.inv_left hx :)
    rw [NeoRiemannian.centralizer_plrGroup] at hc
    obtain ⟨a, ha⟩ := NeoRiemannian.mem_tiGroup.mp hc
    rcases a with n | n
    · left
      refine ⟨show PC from n, fun t => tri.injective ?_⟩
      rw [T_eq, ← conj_apply f hf, ← ha, NeoRiemannian.tiHom_r]
    · right
      refine ⟨show PC from -n, fun t => tri.injective ?_⟩
      rw [mirror_eq, ← conj_apply f hf, ← ha, NeoRiemannian.tiHom_sr]
  · rintro (⟨k, hk⟩ | ⟨s, hs⟩)
    · refine ⟨fun t => ?_, fun t => ?_, fun t => ?_⟩ <;> rw [hk, hk]
      · exact T_P k t
      · exact T_L k t
      · exact T_R k t
    · refine ⟨fun t => ?_, fun t => ?_, fun t => ?_⟩ <;> rw [hs, hs]
      · exact Mirror.mirror_P s 0 t.1 t.2
      · exact Mirror.mirror_L s 0 t.1 t.2
      · exact Mirror.mirror_R s 0 t.1 t.2

end Bridge
