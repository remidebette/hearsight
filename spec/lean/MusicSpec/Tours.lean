import MusicSpec.Triads

/-!
# Tours: every chord once, one move at a time, and home again

The spec of the tours of `hearsight/triads.py` (`met`, `is_tour`, `TOURS`, `tour_moves`, `tour`, `is_triad_tour`).

- **A tour of any graph of chords** (`Tour.met`, `Tour.stop`, `Tour.isTour`): the chords are the points of a
  graph, the moves its edges, each move a function from chord to chord. A word of moves walked from a start
  meets a list of chords (`met`: the start, then the chord before each next move) and stops somewhere (`stop`).
  It is a tour of the chords `all` when it meets each of them exactly once and its last move leads back to the
  start: a Hamiltonian cycle of the graph, given by its start and its moves (Mathlib's
  `SimpleGraph.Walk.IsHamiltonianCycle`, which this file does not import). Nothing here depends on the 12 notes.
- **A tour moves with every symmetry of the moves** (`met_map`, `isTour_map`): when a map of the chords
  commutes with every move, is one to one and reaches every chord, the walk from the image of a start is the
  image of the walk, so a word that tours from one chord tours from its image. Stated for any graph.
- **The 24 triads under P, L and R** (`tourMoves`, `tourMet`, `triadTour`): a word of flips repeated until it
  has made 24 moves (`tourMoves`). The five words offered on the guide's page (`tourWords`) each tour the 24
  from C (`tourWords_tour_C`) and from every triad (`tourWords_tour_everywhere`); and every word that tours from
  C tours from every triad (`tour_everywhere`), because the transpositions and the inversion commute with P, L
  and R (`Triads.PLR_commute_T`, `PLR_commute_I`) and reach every triad from C. The shortest words that tour:
  L R and R L, and with all three flips the four turns of P R L R (`shortest_tours`).

What depends on the 12 notes: the triads, P, L, R and the transpositions, so every statement about triads
(`decide` on the 24, labelled "on 12 notes"); the general part (`Tour`) holds for any graph of chords.
Not stated here: how many tours there are in all. scripts/theory_props_test.py counts them in the Python
(`triads.tours`, `tour_kinds`): 62 Hamiltonian cycles of the P, L, R graph, 8 up to where they start and which way
round, a count computed there. The 62 is proved in `spec/bridge` from music-conjectures' count
(`Bridge.flips_hamiltonian_cycles`); the 8 kinds are not.

Sources (read): G. Albini and M. P. Bernardi, "Hamiltonian Graphs as Harmonic Tools", MCM 2017, LNAI 10527:
a Hamiltonian cycle of a chord graph as a complete sequence through its chords (p. 221); the triads under P, L, R
as a 3-regular graph of 24 chords and 36 edges, a Cayley graph of the dihedral group of order 24 and so
Hamiltonian, the L and R cycle one of its Hamiltonian cycles (p. 224). R. Cohn, "Neo-Riemannian Operations,
Parsimonious Trichords, and Their Tonnetz Representations", Journal of Music Theory 41/1 (1997), p. 36: the L and R
cycle holds all 24 triads, one single cycle.

Method: the general laws by induction on the word; the triads by `decide`. Compared with the Python by
`scripts/spec_test.py` (`tours.tsv`).
-/

namespace Tour

variable {α σ : Type}

/-- The chords a walk meets: the start, then the chord each move leads to, the last move's chord not listed (the
    Python's `met`). -/
def met (step : σ → α → α) : List σ → α → List α
  | [], _ => []
  | m :: w, t => t :: met step w (step m t)

/-- Where a walk stops: the chord its last move leads to. -/
def stop (step : σ → α → α) : List σ → α → α
  | [], t => t
  | m :: w, t => stop step w (step m t)

/-- A tour of the chords `all`: the walk meets each of them exactly once, as many chords as `all` holds, and its
    last move leads back to the start (the Python's `is_tour`). -/
def isTour [DecidableEq α] (step : σ → α → α) (all : List α) (w : List σ) (t : α) : Bool :=
  decide (met step w t).Nodup && (met step w t).length == all.length &&
    all.all (fun c => (met step w t).contains c) && stop step w t == t

/-- A walk meets as many chords as it makes moves. -/
theorem met_length (step : σ → α → α) : ∀ (w : List σ) (t : α), (met step w t).length = w.length
  | [], _ => rfl
  | _ :: w, _ => by simp only [met, List.length_cons, met_length step w]

/-- A map of the chords that commutes with every move: the walk from the image of a start is the image of the
    walk. -/
theorem met_map (step : σ → α → α) (g : α → α) (hg : ∀ m x, step m (g x) = g (step m x)) :
    ∀ (w : List σ) (t : α), met step w (g t) = (met step w t).map g
  | [], _ => rfl
  | m :: w, t => by simp only [met, List.map_cons, hg, met_map step g hg w]

/-- The same map: the walk from the image stops at the image. -/
theorem stop_map (step : σ → α → α) (g : α → α) (hg : ∀ m x, step m (g x) = g (step m x)) :
    ∀ (w : List σ) (t : α), stop step w (g t) = g (stop step w t)
  | [], _ => rfl
  | m :: w, t => by simp only [stop, hg, stop_map step g hg w]

/-- A tour moves with every symmetry of the moves: a map of the chords that commutes with every move, is one to
    one and reaches each chord of `all` from one of them sends a tour from `t` to a tour from its image. On any graph
    of chords. -/
theorem isTour_map [DecidableEq α] (step : σ → α → α) (all : List α) (g : α → α)
    (hg : ∀ m x, step m (g x) = g (step m x)) (inj : ∀ x y, g x = g y → x = y)
    (onto : ∀ x ∈ all, ∃ y ∈ all, g y = x) (w : List σ) (t : α) (h : isTour step all w t = true) :
    isTour step all w (g t) = true := by
  simp only [isTour, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq, List.all_eq_true,
    List.contains_iff_mem] at h ⊢
  obtain ⟨⟨⟨hn, hl⟩, hall⟩, hs⟩ := h
  rw [met_map step g hg, stop_map step g hg, List.length_map]
  refine ⟨⟨⟨?_, hl⟩, ?_⟩, by rw [hs]⟩
  · exact List.Pairwise.map g (fun a b hab e => hab (inj a b e)) hn
  · intro x hx
    obtain ⟨y, hy, rfl⟩ := onto x hx
    exact List.mem_map_of_mem (hall y hy)

end Tour

/-! ## The 24 triads under P, L and R -/

/-- A word of flips taken in turn until it has made as many moves as there are triads: P R L R six times. A word
    whose length does not divide 24 makes fewer, and tours from nowhere. -/
def tourMoves (w : List Op) : List Op := (List.replicate (triads.length / w.length) w).flatten

/-- The triads a word's tour meets from `t` (the Python's `tour`). -/
def tourMet (w : List Op) (t : Triad) : List Triad := Tour.met Op.apply (tourMoves w) t

/-- The word tours the 24 triads from `t` (the Python's `is_triad_tour`). -/
def triadTour (w : List Op) (t : Triad) : Bool := Tour.isTour Op.apply triads (tourMoves w) t

/-- The five words of the guide's page (the Python's `TOURS`): L R, the circle of fifths with the relative minors;
    then with all three flips P R L R, P L P L R L, P R P R P R L R and P R P R L R L R. -/
def tourWords : List (List Op) :=
  [[.L, .R], [.P, .R, .L, .R], [.P, .L, .P, .L, .R, .L], [.P, .R, .P, .R, .P, .R, .L, .R], [.P, .R, .P, .R, .L, .R, .L, .R]]

/-- On 12 notes: each of the five words visits the 24 triads once from C major and comes back to it. -/
theorem tourWords_tour_C : ∀ w ∈ tourWords, triadTour w (0, true) = true := by decide

/-- On 12 notes: each of the five words visits the 24 triads once from every triad and comes back to it. -/
theorem tourWords_tour_everywhere : ∀ w ∈ tourWords, ∀ r : PC, ∀ m : Bool, triadTour w (r, m) = true := by
  decide +kernel

/-- On 12 notes: from C, P R L R walks C, Cm, E♭, Gm, B♭, B♭m, D♭, Fm, A♭ (each four chords on, a whole step down),
    and L R walks C, Em, G, Bm, D, up the circle of fifths. -/
theorem tours_from_C :
    (tourMet [.P, .R, .L, .R] (0, true)).take 9 =
      [(0, true), (0, false), (3, true), (7, false), (10, true), (10, false), (1, true), (5, false), (8, true)] ∧
    (tourMet [.L, .R] (0, true)).take 5 = [(0, true), (4, false), (7, true), (11, false), (2, true)] := by
  decide

/-- On 12 notes: the shortest words that tour from C: of the words of at most four flips, L R and R L (also said
    twice), and with all three flips the four turns of P R L R; none of one or three flips. -/
theorem shortest_tours :
    (wordsUpTo 4).filter (fun w => triadTour w (0, true)) =
      [[.R, .L], [.L, .R], [.R, .L, .R, .P], [.R, .P, .R, .L], [.R, .L, .R, .L], [.L, .R, .P, .R], [.P, .R, .L, .R],
        [.L, .R, .L, .R]] := by
  decide +kernel

/-- On 12 notes: P, L and R commute with every transposition, as moves (from `PLR_commute_T`). -/
theorem Op.apply_T (n : PC) : ∀ (o : Op) (t : Triad), Op.apply o (T n t) = T n (Op.apply o t) := by
  intro o ⟨r, m⟩
  have h := PLR_commute_T n r m
  cases o
  · exact h.1
  · exact h.2.1
  · exact h.2.2

/-- On 12 notes: P, L and R commute with the inversion, as moves (from `PLR_commute_I`). -/
theorem Op.apply_I : ∀ (o : Op) (t : Triad), Op.apply o (I t) = I (Op.apply o t) := by
  intro o ⟨r, m⟩
  have h := PLR_commute_I r m
  cases o
  · exact h.1
  · exact h.2.1
  · exact h.2.2

/-- On 12 notes: a transposition down undone by the same transposition up, so every triad is reached by each
    transposition. -/
theorem T_undo : ∀ n r : PC, ∀ m : Bool, T n (T (0 - n) (r, m)) = (r, m) := by decide
/-- On 12 notes: the inversion undoes itself, so it is one to one and reaches every triad. -/
theorem I_twice : ∀ r : PC, ∀ m : Bool, I (I (r, m)) = (r, m) := by decide
/-- On 12 notes: every major triad is C moved up, every minor triad C's inversion (F minor, 5 above C) moved up. -/
theorem triad_from_C : ∀ r : PC, T r (0, true) = (r, true) ∧ T (r - 5) (I (0, true)) = (r, false) := by decide

/-- A word that tours from a triad tours from each of its transpositions. -/
theorem tour_transposes (w : List Op) (n : PC) (t : Triad) (h : triadTour w t = true) : triadTour w (T n t) = true :=
  Tour.isTour_map Op.apply triads (T n) (fun o x => Op.apply_T n o x)
    (fun x y e => (Clock.shiftRoot_inj n x y).mp e)
    (fun ⟨r, m⟩ _ => ⟨T (0 - n) (r, m), mem_triads _ _, T_undo n r m⟩) _ t h

/-- A word that tours from a triad tours from its inversion. -/
theorem tour_inverts (w : List Op) (t : Triad) (h : triadTour w t = true) : triadTour w (I t) = true :=
  Tour.isTour_map Op.apply triads I Op.apply_I
    (fun ⟨a, m⟩ ⟨b, k⟩ e => by rw [← I_twice a m, ← I_twice b k, e])
    (fun ⟨r, m⟩ _ => ⟨I (r, m), mem_triads _ _, I_twice r m⟩) _ t h

/-- On 12 notes: a word of flips that tours the 24 triads from C tours them from every triad: where a tour starts
    does not matter, only its word. -/
theorem tour_everywhere (w : List Op) (h : triadTour w (0, true) = true) : ∀ t : Triad, triadTour w t = true := by
  intro ⟨r, m⟩
  cases m
  · rw [← (triad_from_C r).2]
    exact tour_transposes w _ _ (tour_inverts w _ h)
  · rw [← (triad_from_C r).1]
    exact tour_transposes w _ _ h
