import MusicSpec
import KnownResults.GroupTheory.SpecificGroups.UniformTriadic

/-!
# Uniform triadic transformations: Hearsight's `UTT` is Hook's, on every clock

Hearsight's `UTT n` (`MusicSpec/UTT.lean`) moves a major triad's root up by `up`, a minor triad's by `down`, and
changes the kind when `flip`. music-conjectures' `UniformTriadic.UTT n` is the same triple (`tMajor`, `tMinor`), read
as a permutation of the triads (`UTT.toPerm`), and proves Hook's theorem on every clock: a permutation of the triads
that commutes with every transposition is a UTT (`exists_toPerm_eq_of_commute`, J. Hook, *Uniform triadic
transformations*, J. Music Theory 46 (2002), Thm 1.7 p. 66, and §5.10 p. 114 for any number of notes).

The two write the kind the other way round (Hearsight: `true` is major; music-conjectures: `false` is major), so the
triads are matched by `triEquiv`. `act_eq` says the two act alike on every clock; `uniform_of_commute` carries Hook's
theorem over: Hearsight's UTTs are all the moves of triads that do the same in every key. `UTT.lean` proves only
that its UTTs commute with transposition, on 12 notes.
-/

namespace Bridge

/-- Hearsight's triads (`true` major) as music-conjectures' (`false` major), on a clock of `k + 1` notes. -/
def triEquiv (k : ℕ) : Tri (k + 1) ≃ UniformTriadic.Triad (k + 1) where
  toFun t := ((show ZMod (k + 1) from t.1), !t.2)
  invFun x := ((show Fin (k + 1) from x.1), !x.2)
  left_inv t := by simp
  right_inv x := by simp

/-- Hearsight's UTT as music-conjectures': `up` moves the major triads, `down` the minor ones. -/
def toHook {k : ℕ} (u : UTT (k + 1)) : UniformTriadic.UTT (k + 1) := ⟨u.flip, u.up, u.down⟩

/-- **The same move, on every clock.** -/
theorem act_eq (k : ℕ) (u : UTT (k + 1)) (t : Tri (k + 1)) :
    triEquiv k (u.act t) = (toHook u).toPerm (triEquiv k t) := by
  obtain ⟨r, b⟩ := t
  obtain ⟨f, up, down⟩ := u
  cases b <;> cases f <;> rfl

/-- **Hook's theorem for Hearsight's UTTs, on every clock**: a one-to-one map of the triads that does the same in
    every key (it commutes with each transposition) is the action of one of Hearsight's UTTs. -/
theorem uniform_of_commute (k : ℕ) (f : Tri (k + 1) → Tri (k + 1)) (hf : Function.Bijective f)
    (hc : ∀ (m : Fin (k + 1)) (t : Tri (k + 1)), f (t.1 + m, t.2) = ((f t).1 + m, (f t).2)) :
    ∃ u : UTT (k + 1), ∀ t, f t = u.act t := by
  let g : Equiv.Perm (UniformTriadic.Triad (k + 1)) :=
    (triEquiv k).symm.trans ((Equiv.ofBijective f hf).trans (triEquiv k))
  have hg : ∀ m : ZMod (k + 1), UniformTriadic.transpose m * g = g * UniformTriadic.transpose m := by
    intro m
    refine Equiv.ext fun x => ?_
    obtain ⟨a, b⟩ := x
    have := hc (show Fin (k + 1) from m) ((show Fin (k + 1) from a), !b)
    simp only [Equiv.Perm.mul_apply, ChordDuality.transpose_apply, g, Equiv.trans_apply,
      Equiv.ofBijective_apply]
    simp only [triEquiv, Equiv.coe_fn_mk, Equiv.coe_fn_symm_mk] at this ⊢
    have h1 := congrArg Prod.fst this
    have h2 := congrArg Prod.snd this
    exact Prod.ext h1.symm (congrArg (!·) h2.symm)
  obtain ⟨u', hu'⟩ := UniformTriadic.exists_toPerm_eq_of_commute hg
  refine ⟨⟨u'.flip, u'.tMajor, u'.tMinor⟩, fun t => ?_⟩
  have h1 := act_eq k ⟨u'.flip, u'.tMajor, u'.tMinor⟩ t
  have h2 : (toHook (⟨u'.flip, u'.tMajor, u'.tMinor⟩ : UTT (k + 1))) = u' := rfl
  rw [h2, hu'] at h1
  simp only [g, Equiv.trans_apply, Equiv.symm_apply_apply, Equiv.ofBijective_apply] at h1
  exact ((triEquiv k).injective h1).symm

end Bridge
