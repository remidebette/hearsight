import MusicSpec.Mirror
import MusicSpec.Tours

/-!
# Uniform triadic transformations: the moves on the triads as triples

The spec of `hearsight/utt.py`. J. Hook, "Uniform Triadic Transformations", *Journal of Music Theory* 46/1-2
(2002), pp. 57-126 (read, pp. 57-124). A move on the triads is *uniform* when it moves every major triad the
same way and every minor triad the same way (p. 63); it is then three numbers ⟨σ, t⁺, t⁻⟩ (p. 64): σ says
whether it keeps the kind (+) or swaps it (−), and it moves a major triad's root up by t⁺ and a minor
triad's root up by t⁻. Here σ is `flip` (true for −), t⁺ `up`, t⁻ `down`. P = ⟨−, 0, 0⟩, L = ⟨−, 4, 8⟩,
R = ⟨−, 9, 3⟩ (pp. 64-65). Moves are composed left to right, "u then v" (p. 63), as this spec's words of flips
are read; the product rule (p. 69) reads v's two numbers swapped after a u that swaps the kind. The total
transposition τ = t⁺ + t⁻ (p. 70) adds up along a product (p. 74); the moves with τ = 0 are Hook's
Riemannian ones, the schritts Sₙ = ⟨+, n, −n⟩ and the wechsels Wₙ = ⟨−, n, −n⟩ (p. 74), 24 in all, made by
L and R alone (Theorem 2.5, p. 76). The mirror, the inversion, is not uniform (p. 65).

**On every clock** (`Fin n`, by `grind` or by cases): the product's action is one action then the other
(`act_mul`), the product is associative with `one` on both sides and an inverse (`mul_assoc`, `one_mul`,
`mul_one`, `mul_inv`, `inv_mul`: Hook's group, p. 63 and Theorem 1.13, p. 71), a move is fixed by what it
does to the major and the minor triad on 0 (`ext_act`), and τ of a product is the sum (`tau_mul`, p. 74).
Hook's other clocks (p. 114): the 2n² triples and the dihedral group of the τ = 0 ones carry over, but "it is
not clear" how L and R should be defined on another clock; so their numbers, and every statement that
names them, are for 12 notes only.

**On 12 notes** (by `decide`): the triple of each of our moves, P, L, R, S, N, H, R′ and the fifth up and down
(`moveTriples`), acts on the 24 triads exactly as the move does (`moveTriples_act`), and a word of flips acts
as its product (`word_act`, by induction from `ofOp_act`); the chains as products, L P R = S, R L P = N,
P L P = H, L R P = R′ (`chains_as_products`, Hook's Table 1, pp. 80-81); L then R is the schritt S₇, not the
fifth up (`LR_is_schritt`, p. 120 note 15); the 288 triples (`all`, `mem_all`); the group made by L and R
(`lrGroup`: (R L)ᵏ and (R L)ᵏ R, k < 12) has 24 elements, holds `one`, is closed under L and R, holds every
word of L and R (`lrWord_mem`), and is exactly the triples with τ = 0 (`lrGroup_eq_tau_zero`: Hook's Theorem
2.5 (b), p. 76); no mirror is the action of a triple (`mirror_not_uniform`, p. 65 for the inversion); a
triple commutes with every mirror exactly when τ = 0 (`commutes_mirrors_iff`); the words of the guide's five
tours (Tours.lean) multiply to a schritt of order 24 / length (`tourWords_schritt`), and so does every word of at
most six flips that tours (`tour_schritt`); not the other way round (P P P P P R). That every word that tours,
of any length, multiplies to such a schritt is our statement, tested in Python on every tour
(scripts/theory_props_test.py), not proved here, and not from Hook (his Theorem 3.8, pp. 88-89, and note 20,
p. 121, are about one triple's own orbit).

Compared with the Python by `scripts/spec_test.py` (`utt.tsv`: each move's triple and action, the products of
the nine moves two by two, and the triples and orders of the words).
-/

/-- A triad on a clock of `n` notes: its root and whether it is major (on 12 notes, `Triad`). -/
abbrev Tri (n : Nat) := Fin n × Bool

/-- J. Hook's uniform triadic transformation ⟨σ, t⁺, t⁻⟩ (2002, p. 64): `flip` when it swaps major and minor (σ =
    −), a major triad's root moved up by `up` (t⁺), a minor triad's by `down` (t⁻). -/
structure UTT (n : Nat) where
  flip : Bool
  up : Fin n
  down : Fin n
deriving DecidableEq, Repr

namespace UTT

variable {n : Nat} [NeZero n]

/-- What it does to a triad (Hook p. 64): the root moves up by `up` for a major triad, `down` for a minor one, and
    the kind changes when `flip`. -/
def act (u : UTT n) (t : Tri n) : Tri n := (t.1 + (if t.2 then u.up else u.down), if u.flip then !t.2 else t.2)

/-- `u` then `v` (Hook's product rule, p. 69): after a `u` that swaps the kind, `v`'s two numbers are read swapped. -/
def mul (u v : UTT n) : UTT n :=
  if u.flip then ⟨!v.flip, u.up + v.down, u.down + v.up⟩ else ⟨v.flip, u.up + v.up, u.down + v.down⟩

/-- The move that does nothing, ⟨+, 0, 0⟩. -/
def one : UTT n := ⟨false, 0, 0⟩

/-- The move back (Hook's Theorem 1.13, p. 71): each number negated, and swapped when the kind is swapped. -/
def inv (u : UTT n) : UTT n := if u.flip then ⟨true, 0 - u.down, 0 - u.up⟩ else ⟨false, 0 - u.up, 0 - u.down⟩

/-- The total transposition τ = t⁺ + t⁻ (Hook p. 70); the Riemannian moves are those with τ = 0 (p. 74). -/
def tau (u : UTT n) : Fin n := u.up + u.down

/-- `u` taken `k` times. -/
def pow (u : UTT n) : Nat → UTT n
  | 0 => one
  | k + 1 => mul (pow u k) u

/-- The product's action is the first's action, then the second's. -/
theorem act_mul (u v : UTT n) (t : Tri n) : (mul u v).act t = v.act (u.act t) := by
  rcases u with ⟨_ | _, a, b⟩ <;> rcases t with ⟨r, _ | _⟩ <;> simp [act, mul] <;> grind

theorem mul_assoc (u v w : UTT n) : mul (mul u v) w = mul u (mul v w) := by
  rcases u with ⟨_ | _, a, b⟩ <;> rcases v with ⟨_ | _, c, d⟩ <;> rcases w with ⟨_ | _, e, f⟩ <;>
    simp [mul] <;> grind

theorem one_mul (u : UTT n) : mul one u = u := by
  rcases u with ⟨_ | _, a, b⟩ <;> simp [mul, one]

theorem mul_one (u : UTT n) : mul u one = u := by
  rcases u with ⟨_ | _, a, b⟩ <;> simp [mul, one]

theorem mul_inv (u : UTT n) : mul u (inv u) = one := by
  rcases u with ⟨_ | _, a, b⟩ <;> simp [mul, inv, one] <;> grind

theorem inv_mul (u : UTT n) : mul (inv u) u = one := by
  rcases u with ⟨_ | _, a, b⟩ <;> simp [mul, inv, one] <;> grind

/-- A move is fixed by what it does to the major and the minor triad on 0 (Hook p. 64: by uniformity, its action on
    C major and C minor describes it). -/
theorem ext_act (u v : UTT n) (h₁ : u.act (0, true) = v.act (0, true)) (h₂ : u.act (0, false) = v.act (0, false)) :
    u = v := by
  rcases u with ⟨_ | _, a, b⟩ <;> rcases v with ⟨_ | _, c, d⟩ <;> simp_all [act]

/-- τ of a product is the sum of the τs (Hook p. 74): so the moves with τ = 0 are closed under products. -/
theorem tau_mul (u v : UTT n) : (mul u v).tau = u.tau + v.tau := by
  rcases u with ⟨_ | _, a, b⟩ <;> rcases v with ⟨_ | _, c, d⟩ <;> simp [tau, mul] <;> grind

end UTT

namespace UTT

/-! ## On 12 notes -/

/-- The 288 triples of the 12-note clock: Hook's group of 2 × 12 × 12 (p. 64). -/
def all : List (UTT 12) :=
  [false, true].flatMap fun f => allPCs.flatMap fun a => allPCs.map fun b => ⟨f, a, b⟩

theorem mem_all : ∀ f : Bool, ∀ a b : PC, (⟨f, a, b⟩ : UTT 12) ∈ all := by decide

/-- On 12 notes, our moves as triples, with Hook's names (pp. 64-65, Table 1 pp. 80-81): P = W₀, L = W₄, R = W₉,
    S = W₁, N = W₅, H = W₈, R′ = W₇; the fifth up (our D, after Krumhansl) is ⟨+, 7, 7⟩, Hook's D⁻¹, and the fifth
    down ⟨+, 5, 5⟩ is his D, after Lewin (p. 65). -/
def moveTriples : List (String × UTT 12 × (Triad → Triad)) :=
  [("P", ⟨true, 0, 0⟩, P), ("L", ⟨true, 4, 8⟩, L), ("R", ⟨true, 9, 3⟩, R), ("S", ⟨true, 1, 11⟩, S),
   ("N", ⟨true, 5, 7⟩, N), ("H", ⟨true, 8, 4⟩, H), ("R′", ⟨true, 7, 5⟩, RPrime), ("D", ⟨false, 7, 7⟩, T 7),
   ("D⁻¹", ⟨false, 5, 5⟩, T 5)]

/-- On 12 notes: each triple does to every triad what its move does. -/
theorem moveTriples_act : ∀ m ∈ moveTriples, ∀ r : PC, ∀ k : Bool, m.2.1.act (r, k) = m.2.2 (r, k) := by decide

/-- A flip as its triple. -/
def ofOp : Op → UTT 12
  | .P => ⟨true, 0, 0⟩
  | .L => ⟨true, 4, 8⟩
  | .R => ⟨true, 9, 3⟩

theorem ofOp_act_each : ∀ o ∈ [Op.P, .L, .R], ∀ r : PC, ∀ k : Bool, (ofOp o).act (r, k) = o.apply (r, k) := by decide

theorem ofOp_act (o : Op) (r : PC) (k : Bool) : (ofOp o).act (r, k) = o.apply (r, k) :=
  ofOp_act_each o (by cases o <;> simp) r k

/-- A word of flips as one triple: their product, left to right. -/
def word (w : List Op) : UTT 12 := w.foldl (fun u o => mul u (ofOp o)) one

theorem word_cons_foldl (u : UTT 12) (w : List Op) :
    w.foldl (fun v o => mul v (ofOp o)) u = mul u (word w) := by
  induction w generalizing u with
  | nil => exact (mul_one u).symm
  | cons o w ih =>
    show w.foldl _ (mul u (ofOp o)) = mul u (w.foldl _ (mul one (ofOp o)))
    rw [ih, ih (mul one (ofOp o)), one_mul, mul_assoc]

/-- On 12 notes: a word of flips, however long, acts as its product (by induction on the word). -/
theorem word_act (w : List Op) : ∀ t : Triad, (word w).act t = run w t := by
  induction w with
  | nil => intro ⟨r, k⟩; cases k <;> simp [word, one, act, run]
  | cons o w ih =>
    intro ⟨r, k⟩
    show (List.foldl _ (mul one (ofOp o)) w).act (r, k) = run w (o.apply (r, k))
    rw [word_cons_foldl, one_mul, act_mul, ofOp_act, ih]

/-- On 12 notes: the chains of three flips as products (Hook's Table 1, pp. 80-81): L P R = S, R L P = N, P L P = H,
    L R P = R′, and the other order of each the same (odd words read the same backwards, Theorem 2.5 (i), p. 76). -/
theorem chains_as_products :
    word [.L, .P, .R] = ⟨true, 1, 11⟩ ∧ word [.R, .P, .L] = ⟨true, 1, 11⟩ ∧
      word [.R, .L, .P] = ⟨true, 5, 7⟩ ∧ word [.P, .L, .R] = ⟨true, 5, 7⟩ ∧
      word [.P, .L, .P] = ⟨true, 8, 4⟩ ∧ word [.L, .P, .L] = ⟨true, 8, 4⟩ ∧
      word [.L, .R, .P] = ⟨true, 7, 5⟩ ∧ word [.P, .R, .L] = ⟨true, 7, 5⟩ := by decide

/-- On 12 notes: L then R is the schritt S₇ = ⟨+, 7, 5⟩, a major triad up a fifth and a minor one down a fifth, not
    the fifth up ⟨+, 7, 7⟩ (Hook p. 120 note 15); P is R L R L R L R (p. 78). -/
theorem LR_is_schritt : word [.L, .R] = ⟨false, 7, 5⟩ ∧ word [.L, .R] ≠ ⟨false, 7, 7⟩ ∧
    word [.R, .L, .R, .L, .R, .L, .R] = ofOp .P := by decide

/-- The words (R L)ᵏ and (R L)ᵏ R, k from 0 to 11. -/
def lrWord (k : Nat) (r : Bool) : List Op := (List.replicate k [Op.R, .L]).flatten ++ (if r then [.R] else [])

/-- The group made by L and R: the products of those words. -/
def lrGroup : List (UTT 12) := (List.range 12).flatMap fun k => [word (lrWord k false), word (lrWord k true)]

/-- On 12 notes: it has 24 elements, holds `one`, is closed under L and R, and is exactly the triples with τ = 0
    (Hook's Theorem 2.5 (b), p. 76): the Riemannian moves are the words of L and R. -/
theorem lrGroup_eq_tau_zero :
    lrGroup.length = 24 ∧ lrGroup.Nodup ∧ one ∈ lrGroup ∧
      (∀ u ∈ lrGroup, mul u (ofOp .L) ∈ lrGroup ∧ mul u (ofOp .R) ∈ lrGroup) ∧
      ∀ u ∈ all, (u ∈ lrGroup ↔ u.tau = 0) := by
  decide +kernel

/-- Every word of L and R, however long, is in it (by induction, from its closure). -/
theorem lrWord_mem (w : List Op) (h : ∀ o ∈ w, o ≠ .P) : word w ∈ lrGroup := by
  have key : ∀ (w : List Op) (u : UTT 12), (∀ o ∈ w, o ≠ .P) → u ∈ lrGroup →
      w.foldl (fun v o => mul v (ofOp o)) u ∈ lrGroup := by
    intro w
    induction w with
    | nil => intro u _ hu; exact hu
    | cons o w ih =>
      intro u hw hu
      apply ih _ (fun x hx => hw x (List.mem_cons_of_mem _ hx))
      have ho := hw o List.mem_cons_self
      have hc := lrGroup_eq_tau_zero.2.2.2.1 u hu
      cases o
      · exact absurd rfl ho
      · exact hc.1
      · exact hc.2
  exact key w one h lrGroup_eq_tau_zero.2.2.1

/-- On 12 notes: no mirror is the action of a triple: whatever the triple, some triad goes elsewhere (Hook p. 65,
    for the inversion about C). -/
theorem mirror_not_uniform : ∀ a b : PC, ∀ u ∈ all, triads.any fun t => u.act t != Mirror.mirror a b t := by
  intro a b
  rw [Mirror.mirror_sum]
  generalize a + b = s
  revert s
  decide +kernel

/-- On 12 notes: a triple commutes with every mirror exactly when τ = 0: the Riemannian moves, the words of L and R
    (our computation; Hook p. 111 states the T/I and the S/W groups centralize each other). -/
theorem commutes_mirrors_iff : ∀ u ∈ all,
    ((allPCs.all fun s => triads.all fun t => u.act (Mirror.mirror s 0 t) == Mirror.mirror s 0 (u.act t)) = true ↔
      u.tau = 0) := by
  decide +kernel

/-- The fewest times `u` is taken to come back to `one` (at most 24, the most on 12 notes; 0 if not by then). -/
def order (u : UTT 12) : Nat := ((List.range 24).find? fun k => pow u (k + 1) == one).map (· + 1) |>.getD 0

/-- A word whose product is a schritt (keeps the kind, τ = 0) of order 24 / its length. -/
def schrittOfTourLength (w : List Op) : Bool :=
  !(word w).flip && (word w).tau == 0 && order (word w) * w.length == 24

/-- On 12 notes: the words of the guide's five tours (Tours.lean) multiply to schritts of order 24 / length:
    L R ⟨+, 7, 5⟩ of order 12, P R L R ⟨+, 10, 2⟩ of 6, P L P L R L ⟨+, 9, 3⟩ of 4, P R P R P R L R ⟨+, 4, 8⟩ and
    P R P R L R L R ⟨+, 8, 4⟩ of 3. -/
theorem tourWords_schritt : tourWords.map word = [⟨false, 7, 5⟩, ⟨false, 10, 2⟩, ⟨false, 9, 3⟩, ⟨false, 4, 8⟩, ⟨false, 8, 4⟩] ∧
    tourWords.map (fun w => order (word w)) = [12, 6, 4, 3, 3] ∧ ∀ w ∈ tourWords, schrittOfTourLength w = true := by
  decide

/-- On 12 notes, for the words of at most six flips: a word that tours the 24 triads from C multiplies to a schritt
    of order 24 / its length. Our statement; for words of any length it is tested, not proved. Not the other way: P P
    P P P R multiplies to ⟨+, 3, 9⟩, of order 4, and does not tour (it meets C again after two flips). -/
theorem tour_schritt : (∀ w ∈ wordsUpTo 6, triadTour w (0, true) = true → schrittOfTourLength w = true) ∧
    schrittOfTourLength [.P, .P, .P, .P, .P, .R] = true ∧ triadTour [.P, .P, .P, .P, .P, .R] (0, true) = false := by
  decide +kernel

end UTT
