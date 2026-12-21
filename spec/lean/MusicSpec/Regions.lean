import MusicSpec.Pads

/-!
# One-octave regions of the pads, and the swap of one pad

The spec of `hearsight/regions.py`. On a grid of pads (Pads.lean: pad (a, b) is `a` steps up-right and
`b` up-left of a starting pad, a layout gives the two steps) every note comes back again and again. A
**one-octave region** (`isRegion`) is a set of pads with as many pads as the clock has notes, every note
on exactly one of them, and in one piece: from any of its pads to any other through pads of the region
that touch. Two meanings of touching (`Touching`): `thirds`, the four pads one step up-right, up-left,
down-left and down-right (a major or a minor third away in both layouts on 12 notes), and `pads`, the six
pads a hexagonal pad touches (`Pads.neighbours`). A region is one tile of the keyboard: its copies moved by
the pads that hold one note cover the grid once, the octave under one hand.

Sources, as regions.py names them:
- the question (how many regions, how to list them) is D. Feldman's, MathOverflow question 92966
  (2012; read), where a region is a connected fundamental domain;
  a fundamental domain that is a polyomino tiles the plane by translation: D. Beauquier and M. Nivat,
  "On translating one polyomino to tile the plane", Discrete Comput. Geom. 6 (1991), pp. 575-592 (read
  second hand);
- the swap of one pad (`swaps`, `swap`) is R. Bacher's idea, in his answer to that question (2012; read).

Defined here, as the Python: the note on a pad for any steps and any clock (`noteAt`), touching
(`Touching.steps`), `connected` (a search through touching pads), `isRegion`, `atCorner` and a region's
name (`name`: at the corner, sorted), the enumerator `regions` (grown one pad at a time from one pad,
keeping the sets whose notes are all different, each named at the corner, sorted and without repeats),
`swaps` and `swap`, `groups` (into how many groups regions fall when two that share all pads but one are
joined), `placements` on a set of pads, `width` (the longest way across, walking inside), `triangles`
the pavement (`periodBasis`: two periods, moves that keep every note, that every period is made of;
`copyOf`: which copy of a region holds a pad; ours, elementary) and, on 12 notes, the block (`block`: 3 major
thirds by 4 minor thirds, Torus.lean's sheet) and the device's 61 pads as the player sees them (`seen`:
`Pads.window` turned).

Proved for **every clock** (any `n`, any steps; nothing here depends on the 12):
- a pad moved by a pad whose note is 0 keeps its note (`noteAt_add_of_zero`); a set moved by any pad
  keeps its notes all different (`notes_nodup_moved`): every note moves by the same amount;
- the copy of a set that holds a pad is moved from the set by a period (`copyOf_period`);
- a swap between two pads with the same note gives the same notes, in another order
  (`swap_notes_perm`), so it keeps "every note once" (`swap_notes_nodup`) and the number of pads
  (`swap_length`);
- both steps multiplied by a number invertible round the clock keep two notes equal or different
  (`noteAt_scaled_eq_iff`), so the sets of pads that are regions are the same (`isRegion_scaled`). On 12
  notes the Tonnetz layout (4, −3) is the Exquis layout (4, 3) times 7 (7 × 7 = 49 is 1 round 12): the two
  layouts have the same regions, pad for pad, for every set of pads and both touchings
  (`tonnetz_exquis_same_regions`; the Python's `same_in_both` checks it on the lists).

Proved on **12 notes** by `decide`: the block is a region of both layouts with both touchings
(`block_region`); its swaps are 14 with `thirds` and 16 with `pads`, and each gives a region
(`block_swaps`, `block_swaps_regions`); it holds 12 whole triangles, 6 pointing up and 6 down, and, in the
Tonnetz layout from C, these are 12 different triads, 6 major and 6 minor (`block_triangles`,
`block_triads`); it is 5 pads across with either touching (`block_width`); on a patch of 12 by 12 pads
each pad has exactly one pad of the block with its note, in a copy moved by a period (`block_pavement`), and
the periods are the moves of 3 pads up-right and 4 up-left (`periods_twelve`, with `periodBasis` of the three
layouts). On **7 notes** with steps 2 and 1: 44 regions with `thirds`, each of them a region (`regions_seven`;
the 85 with `pads` are tabled only, their evaluation in the kernel being too large).

**Computed, not proved here** (the two counts on 12 notes with steps 4 and 3 are proved in
music-conjectures, with Mathlib: `count_twelve`, `count_twelve_hex`; the table `octaveregions.tsv`, compared with the Python by
scripts/spec_test.py): the counts on 12 notes, 747 regions with `thirds` and 3,487 with `pads` (and 783
with `thirds` for the device's own steps 7 and 4, held straight), the 85 on 7 notes with `pads`, none on 24
notes with steps 8 and 6 (they reach only half the notes), each list of 12 and 7 notes in full with every
region's swaps, width and triangles, and that each list is one group; on the device, 4,728 and 25,212 placed regions (461 and 2,569
of the shapes fit), each one group by swaps that stay on the 61 pads. They are too large for `decide`:
the enumeration grows up to 11,373 sets of 10 pads.

**Not proved here**: that the swaps link every region to every other one. That is proved in Lean with
Mathlib in this project's second repository, music-conjectures (`Regions.Periodic.mo92966_main`,
file MusicConjectures/Regions/GridSwaps.lean), for the square grid of any dimension and any subgroup of finite
index: here `thirds`, on any clock. The proof reads a region with a spanning tree as a spanning tree of
the grid folded by the notes, and a swap as a leaf of that tree hung elsewhere; that such leaf exchanges
link all spanning trees of a graph with no cut vertex is, for simple graphs, Theorem 1 of A. Kaneko and K.
Yoshimoto, "The connectivities of leaf graphs of 2-connected graphs", J. Combin. Theory Ser. B 76 (1999),
pp. 155-169 (read: pp. 155-158, 169), studied before by H. Broersma and Li Xueliang,
Ars Combin. 43 (1996), pp. 225-231 (read second hand).
The six touching pads are proved there too (`Regions.Periodic.allLinked_hex`, MusicConjectures/Regions/PadsAndTriads.lean);
here that case is computed again (one group). Not in this spec, which has no Mathlib.

Skipped: that moving a set keeps it in one piece, and that a swap's result is in one piece when the pad
that leaves leaves the rest in one piece and the pad that comes touches it (both need a theory of the
search in `connected`; on the block they are checked by `decide`, on every listed region by the table).

What depends on the 12: the block, the two layouts' steps, the factor 7, the device's pads. Limits: sets
of pads on an endless grid, counted up to moving them, not up to turning or mirroring. Method: `decide`
(with `+kernel` where the evaluation is long) on the block and the 7-note clock; the laws for every clock
by rewriting and `omega`.
-/

namespace Regions

/-- A pad: steps up-right and up-left from the starting pad (`Pads.Step`). -/
abbrev Pad := Pads.Step

/-- The note on `p` for the steps `s` (up-right, up-left), counted round a clock of `n` notes from the
    starting pad's note, 0 (the Python's `note_at`). -/
def noteAt (n : Nat) (s : Int × Int) (p : Pad) : Int := Pads.padNote s.1 s.2 p.1 p.2 % n

/-- Two meanings of touching: by the two steps of a layout only, or the six pads a hexagonal pad
    touches (the Python's `TOUCH`). -/
inductive Touching | thirds | pads
  deriving DecidableEq, Repr

/-- The steps to the pads a pad touches: up-right, up-left, down-left, down-right; or `Pads.neighbours`. -/
def Touching.steps : Touching → List Pad
  | .thirds => [(1, 0), (0, 1), (-1, 0), (0, -1)]
  | .pads => Pads.neighbours

/-- The name the Python gives a touching. -/
def Touching.text : Touching → String
  | .thirds => "thirds"
  | .pads => "pads"

/-- A pad moved by another. -/
def Pad.add (p q : Pad) : Pad := (p.1 + q.1, p.2 + q.2)

/-- Each pad once, the last copy kept (a set as a list; written out so that `decide` can evaluate it). -/
def dedup : List Pad → List Pad
  | [] => []
  | p :: ps => if ps.contains p then dedup ps else p :: dedup ps

/-! ## In one piece, and a region -/

/-- The pads of `cells` touching one of `front`, not yet in `seen`, each once. -/
def nextRound (t : Touching) (cells seen front : List Pad) : List Pad :=
  dedup ((front.flatMap fun p => t.steps.map (Pad.add p)).filter fun c => cells.contains c && !seen.contains c)

/-- The pads of `cells` reached from `seen` in at most `k` more rounds, each round adding the pads of
    `cells` that touch one added the round before (`front`). -/
def reach (t : Touching) (cells : List Pad) : Nat → List Pad → List Pad → List Pad
  | 0, seen, _ => seen
  | k + 1, seen, front =>
    let new := nextRound t cells seen front
    if new.isEmpty then seen else reach t cells k (seen ++ new) new

/-- Whether the pads are in one piece: each reached from the first through pads of the set that touch.
    No pad at all is not one piece (the Python's `connected`). -/
def connected (t : Touching) (cells : List Pad) : Bool :=
  let cs := dedup cells
  match cs with
  | [] => false
  | c :: _ => let r := reach t cs cs.length [c] [c]; cs.all r.contains

/-- Whether the pads are a one-octave region: as many as the clock has notes, every note once, in one
    piece (the Python's `is_region`). -/
def isRegion (n : Nat) (s : Int × Int) (t : Touching) (cells : List Pad) : Bool :=
  let cs := dedup cells
  cs.length == n && decide (cs.map (noteAt n s)).Nodup && connected t cs

/-! ## Names: at the corner, sorted -/

/-- Pads in the order of the Python's tuples: by `a`, then by `b`. -/
def padCmp (p q : Pad) : Ordering :=
  if p.1 < q.1 then .lt else if q.1 < p.1 then .gt else if p.2 < q.2 then .lt else if q.2 < p.2 then .gt else .eq

/-- Lists of pads in the order of the Python's lists: one pad at a time, a shorter list first when it
    is the start of the other. -/
def listCmp : List Pad → List Pad → Ordering
  | [], [] => .eq
  | [], _ :: _ => .lt
  | _ :: _, [] => .gt
  | p :: ps, q :: qs => match padCmp p q with
    | .eq => listCmp ps qs
    | o => o

/-- Two sorted lists without repeats merged into one, sorted, without repeats, after the reversed `acc`
    (`fuel`: at least the two lengths added; tail-recursive, as the lists can be long). -/
def mergeDedup {α : Type} (cmp : α → α → Ordering) : Nat → List α → List α → List α → List α
  | 0, xs, ys, acc => acc.reverseAux (xs ++ ys)
  | _ + 1, [], ys, acc => acc.reverseAux ys
  | _ + 1, x :: xs, [], acc => acc.reverseAux (x :: xs)
  | f + 1, x :: xs, y :: ys, acc => match cmp x y with
    | .lt => mergeDedup cmp f xs (y :: ys) (x :: acc)
    | .gt => mergeDedup cmp f (x :: xs) ys (y :: acc)
    | .eq => mergeDedup cmp f xs ys (x :: acc)

/-- One round of a merge sort: neighbouring lists merged two by two (in reverse order, which does not
    change the result). -/
def mergePairs {α : Type} (cmp : α → α → Ordering) (acc : List (List α)) : List (List α) → List (List α)
  | a :: b :: rest => mergePairs cmp (mergeDedup cmp (a.length + b.length) a b [] :: acc) rest
  | [a] => a :: acc
  | [] => acc

/-- Rounds until one list is left (`fuel`: at least the number of rounds). -/
def mergeAll {α : Type} (cmp : α → α → Ordering) : Nat → List (List α) → List α
  | _, [] => []
  | _, [a] => a
  | 0, ls => ls.flatten
  | f + 1, ls => mergeAll cmp f (mergePairs cmp [] ls)

/-- Sorted, each once. -/
def sortDedup {α : Type} (cmp : α → α → Ordering) (xs : List α) : List α :=
  mergeAll cmp xs.length (xs.map ([·]))

/-- The pads moved so that the least `a` and the least `b` among them are 0: one name for a shape
    wherever it is (the Python's `at_corner`). -/
def atCorner (cells : List Pad) : List Pad :=
  match cells with
  | [] => []
  | c :: cs =>
    let lowA := cs.foldl (fun m p => min m p.1) c.1
    let lowB := cs.foldl (fun m p => min m p.2) c.2
    cells.map fun p => (p.1 - lowA, p.2 - lowB)

/-- A region's name: its pads at the corner, sorted, each once (the Python's frozenset at the corner). -/
def name (cells : List Pad) : List Pad := sortDedup padCmp (atCorner cells)

/-! ## Every region -/

/-- A pad put in its place in a sorted list. -/
def insertPad (q : Pad) : List Pad → List Pad
  | [] => [q]
  | p :: ps => if padCmp q p == .gt then p :: insertPad q ps else q :: p :: ps

/-- A pad added to a set named at the corner, and the set named again: all moved back to the corner when
    the new pad lies below it (`name (q :: cells)` for a named set without `q`, done in one pass). -/
def addPad (cells : List Pad) (q : Pad) : List Pad :=
  let da := max 0 (-q.1)
  let db := max 0 (-q.2)
  insertPad (q.1 + da, q.2 + db) (cells.map fun p => (p.1 + da, p.2 + db))

/-- The sets one pad larger: each pad touching the set whose note the set lacks, added, named. -/
def grow (n : Nat) (s : Int × Int) (t : Touching) (cells : List Pad) : List (List Pad) :=
  let used := cells.map (noteAt n s)
  cells.flatMap fun p => (t.steps.map (Pad.add p)).filterMap fun q =>
    if !cells.contains q && !used.contains (noteAt n s q) then some (addPad cells q) else none

/-- Every one-octave region, up to moving it, each at the corner and sorted, in the order of their
    sorted pads (the Python's `regions`). Grown one pad at a time from one pad, keeping the sets whose
    notes are all different: a connected set has a pad whose removal leaves it connected, so none is
    missed. -/
def regions (n : Nat) (s : Int × Int) (t : Touching) : List (List Pad) :=
  (List.range (n - 1)).foldl (fun level _ => sortDedup listCmp (level.flatMap (grow n s t))) [[(0, 0)]]

/-! ## The swap -/

/-- The region after one swap: `leaves` given up, `comes` taken (the Python's `swap`, as a list). -/
def swap (cells : List Pad) (leaves comes : Pad) : List Pad := cells.erase leaves ++ [comes]

/-- The swaps of a region, each (the pad that leaves, the pad that comes), sorted: the pad that leaves
    leaves the rest in one piece, the pad that comes holds the same note, is another pad and touches the
    rest. With `inside`, only the pads that come on one of those (the Python's `swaps`). -/
def swaps (n : Nat) (s : Int × Int) (t : Touching) (cells : List Pad) (inside : Option (List Pad) := none) :
    List (Pad × Pad) :=
  let cs := dedup cells
  let found := cs.flatMap fun leaves =>
    let rest := cs.erase leaves
    if !rest.isEmpty && !connected t rest then [] else
      let around := (rest.flatMap fun p => t.steps.map (Pad.add p)).filter fun q => !cs.contains q
      (around.filter fun q => noteAt n s q == noteAt n s leaves && (inside.map (·.contains q)).getD true).map
        fun q => (leaves, q)
  sortDedup (fun x y => match padCmp x.1 y.1 with | .eq => padCmp x.2 y.2 | o => o) found

/-! ## Groups -/

/-- The root of `x` following `parent`, at most `fuel` steps. -/
def root (parent : Array Nat) : Nat → Nat → Nat
  | 0, x => x
  | f + 1, x => let p := parent[x]!; if p == x then x else root parent f p

/-- Into how many groups the regions fall when two that share all pads but one are joined: 1 says every
    one of them is reached from any other by swaps through regions of the list. Regions are compared by
    `key` of their pads minus one: `name` (regions up to moving them) or sorted as they lie (placed
    regions; the Python's `groups`). -/
def groups (key : List Pad → List Pad) (found : List (List Pad)) : Nat :=
  let count := found.length
  -- folds rather than `zipIdx` and `zip`, which recurse once per element (the lists can be long)
  let keyed := (found.foldl (fun (acc, i) cells => (cells.foldl (fun a p => (key (cells.erase p), i) :: a) acc, i + 1))
    ([], 0)).1
  let sorted := sortDedup (fun x y => match listCmp x.1 y.1 with | .eq => compare x.2 y.2 | o => o) keyed
  let edges := (sorted.foldl (fun (acc, prev) y => match prev with
    | some x => (if x.1 == y.1 then (x.2, y.2) :: acc else acc, some y)
    | none => (acc, some y)) ([], none)).1
  -- the smaller group hung under the larger, so that no chain of parents is long
  let joined := edges.foldl (fun (par, size) (i, j) =>
    let a := root par count i
    let b := root par count j
    if a == b then (par, size)
    else if size[a]! < size[b]! then (par.set! a b, size.set! b (size[a]! + size[b]!))
    else (par.set! b a, size.set! a (size[a]! + size[b]!))) (Array.range count, Array.replicate count 1)
  ((List.range count).filter fun x => root joined.1 count x == x).length

/-! ## On the device -/

/-- Every way to lay `shape` on the pads `inside`, moved but not turned, each sorted, in the order of
    their sorted pads (the Python's `placements`). -/
def placements (shape inside : List Pad) : List (List Pad) :=
  let sh := sortDedup padCmp shape
  match sh with
  | [] => []
  | anchor :: _ =>
    let moved := inside.map fun q => sh.map fun p => (p.1 - anchor.1 + q.1, p.2 - anchor.2 + q.2)
    sortDedup listCmp (moved.filter fun cells => cells.all inside.contains)

/-- On 12 notes: the device's 61 pads as the player sees them with the tilted Tonnetz setting, pad 0 at
    (0, 0) (the Python's `SEEN`; a fact of the instrument). -/
def seen : List Pad := Pads.window.map Pads.turn

/-! ## What a region holds -/

/-- How many rounds the search from `start` takes before it reaches no new pad: the most steps from
    `start` to a pad of the set, walking through its pads only. -/
def farthest (t : Touching) (cells : List Pad) (start : Pad) : Nat :=
  go cells.length [start] [start] 0
where
  go : Nat → List Pad → List Pad → Nat → Nat
    | 0, _, _, k => k
    | f + 1, seen, front, k =>
      let new := nextRound t cells seen front
      if new.isEmpty then k else go f (seen ++ new) new (k + 1)

/-- The longest way across a region: the most steps between two of its pads, walking through its pads
    only (the Python's `width`). -/
def width (t : Touching) (cells : List Pad) : Nat :=
  let cs := dedup cells
  (cs.map (farthest t cs)).foldl max 0

/-- The triangles of three pads touching each other that lie whole in the set, sorted: (the left pad,
    pointing up). Up: the pad, the one to its right and the one up-right; down: the pad, the one to its
    right and the one down-right (`Pads.upTriangle`, `Pads.downTriangle`; the Python's `triangles`). -/
def triangles (cells : List Pad) : List (Pad × Bool) :=
  let cs := dedup cells
  let found := cs.flatMap fun p =>
    if cs.contains (p.1 + 1, p.2 - 1) then
      (if cs.contains (p.1, p.2 - 1) then [(p, false)] else []) ++
        (if cs.contains (p.1 + 1, p.2) then [(p, true)] else [])
    else []
  sortDedup (fun x y => match padCmp x.1 y.1 with | .eq => compare x.2 y.2 | o => o) found

/-- The major and minor triads whose three pads lie whole in the set, in the Tonnetz layout with `home`
    on pad (0, 0), in the order of `triangles` (the Python's `triads_inside`; 12 notes). -/
def triadsInside (cells : List Pad) (home : PC) : List Triad :=
  (triangles cells).map fun (p, up) => (home + Pads.pcOf (Pads.tonnetzPad p.1 p.2), up)

/-! ## The pavement -/

/-- Two periods (moves that keep every note: `noteAt` 0), `(p, q)` and `(0, r)`, every period a sum of whole
    multiples of them, one way only: `r` the fewest steps up-left that come back to the note, `p` the fewest
    up-right that reach a note the steps up-left reach, `q` the least such number of steps up-left (the lattice's
    Hermite normal form; ours, elementary; the Python's `period_basis`). -/
def periodBasis (n : Nat) (s : Int × Int) : Pad × Pad :=
  let g := Int.gcd s.2 n
  let r := n / g
  let p := g / Nat.gcd s.1.natAbs g
  let q := ((List.range r).find? fun (q : Nat) => noteAt n s ((p : Int), (q : Int)) == 0).getD 0
  (((p : Int), (q : Int)), (0, (r : Int)))

/-- Which copy of the region holds `p`: the move from the region's pad with `p`'s note to `p` (the first such pad
    in sorted order, for a set that is not a region), none when no pad of the set has that note (the Python's
    `copy_of`). A region holds every note once, so every pad of the endless grid has one pad of the region with its
    note: the copies of the region moved by every period cover the grid with no gap and no overlap (ours,
    elementary). -/
def copyOf (n : Nat) (s : Int × Int) (cells : List Pad) (p : Pad) : Option Pad :=
  ((sortDedup padCmp cells).find? fun c => noteAt n s c == noteAt n s p).map fun c => (p.1 - c.1, p.2 - c.2)

/-! ## On every clock -/

/-- The note of a pad moved by `q` is the pad's note plus `q`'s, round the clock. -/
theorem noteAt_add (n : Nat) (s : Int × Int) (p q : Pad) :
    noteAt n s (Pad.add p q) = (noteAt n s p + noteAt n s q) % n := by
  simp only [noteAt, Pad.add, Pads.padNote]
  rw [← Int.add_emod]; congr 1; rw [Int.mul_add, Int.mul_add]; omega

/-- A pad moved by a pad whose note is 0 keeps its note: the copies of a region by such pads hold the
    same notes. -/
theorem noteAt_add_of_zero (n : Nat) (s : Int × Int) (p q : Pad) (h : noteAt n s q = 0) :
    noteAt n s (Pad.add p q) = noteAt n s p := by
  rw [noteAt_add, h, Int.add_zero]; simp only [noteAt, Int.emod_emod]

/-- Moved by any pad, every note moves by the same amount, so two pads hold the same note before
    exactly when they do after. -/
theorem noteAt_moved_eq_iff (n : Nat) (s : Int × Int) (p q d : Pad) :
    noteAt n s (Pad.add p d) = noteAt n s (Pad.add q d) ↔ noteAt n s p = noteAt n s q := by
  simp only [noteAt, Pad.add, Pads.padNote]
  rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, Int.emod_eq_emod_iff_emod_sub_eq_zero]
  have : s.1 * (p.1 + d.1) + s.2 * (p.2 + d.2) - (s.1 * (q.1 + d.1) + s.2 * (q.2 + d.2)) =
      s.1 * p.1 + s.2 * p.2 - (s.1 * q.1 + s.2 * q.2) := by
    rw [Int.mul_add, Int.mul_add, Int.mul_add, Int.mul_add]; omega
  rw [this]

/-- Two maps that agree on which pads hold the same note give notes all different together. -/
theorem nodup_map_iff_of_eq_iff {f g : Pad → Int} (l : List Pad) (h : ∀ p q, f p = f q ↔ g p = g q) :
    (l.map f).Nodup ↔ (l.map g).Nodup := by
  simp only [List.Nodup, List.pairwise_map]
  constructor
  · exact List.Pairwise.imp fun hpq e => hpq ((h _ _).mpr e)
  · exact List.Pairwise.imp fun hpq e => hpq ((h _ _).mp e)

/-- A set moved by any pad keeps its notes all different, on every clock. -/
theorem notes_nodup_moved (n : Nat) (s : Int × Int) (cells : List Pad) (d : Pad) :
    ((cells.map (Pad.add · d)).map (noteAt n s)).Nodup ↔ (cells.map (noteAt n s)).Nodup := by
  rw [List.map_map]
  exact nodup_map_iff_of_eq_iff cells fun p q => noteAt_moved_eq_iff n s p q d

/-- A swap between two pads with the same note gives the same notes, in another order. -/
theorem swap_notes_perm (n : Nat) (s : Int × Int) (cells : List Pad) (leaves comes : Pad)
    (hl : leaves ∈ cells) (h : noteAt n s comes = noteAt n s leaves) :
    ((swap cells leaves comes).map (noteAt n s)).Perm (cells.map (noteAt n s)) := by
  have hp : cells.Perm (leaves :: cells.erase leaves) := List.perm_cons_erase hl
  refine List.Perm.trans ?_ (hp.map _).symm
  simp only [swap, List.map_append, List.map_cons, List.map_nil, h]
  exact List.perm_append_singleton _ _

/-- So it keeps every note once. -/
theorem swap_notes_nodup (n : Nat) (s : Int × Int) (cells : List Pad) (leaves comes : Pad)
    (hl : leaves ∈ cells) (h : noteAt n s comes = noteAt n s leaves) :
    ((swap cells leaves comes).map (noteAt n s)).Nodup ↔ (cells.map (noteAt n s)).Nodup :=
  (swap_notes_perm n s cells leaves comes hl h).nodup_iff

/-- And the number of pads. -/
theorem swap_length (cells : List Pad) (leaves comes : Pad) (hl : leaves ∈ cells) :
    (swap cells leaves comes).length = cells.length := by
  simp only [swap, List.length_append, List.length_cons, List.length_nil, List.length_erase_of_mem hl]
  have : 0 < cells.length := List.length_pos_of_mem hl
  omega

/-- The copy that holds a pad is moved from the region by a period, on every clock: the move keeps every note. -/
theorem copyOf_period (n : Nat) (s : Int × Int) (cells : List Pad) (p d : Pad) (h : copyOf n s cells p = some d) :
    noteAt n s d = 0 := by
  simp only [copyOf, Option.map_eq_some_iff] at h
  obtain ⟨c, hc, rfl⟩ := h
  have he := List.find?_some hc
  simp only [beq_iff_eq] at he
  simp only [noteAt, Pads.padNote] at he ⊢
  have hz := (Int.emod_eq_emod_iff_emod_sub_eq_zero).mp he.symm
  have : s.1 * (p.1 - c.1) + s.2 * (p.2 - c.2) = s.1 * p.1 + s.2 * p.2 - (s.1 * c.1 + s.2 * c.2) := by
    rw [Int.mul_sub, Int.mul_sub]; omega
  rw [this, hz]

/-- Both steps multiplied by `u`, invertible round the clock (`u * v` is 1 round it), up to whole
    octaves: two pads hold the same note with the new steps exactly when they do with the old ones. -/
theorem noteAt_scaled_eq_iff (n : Nat) (s s' : Int × Int) (u v : Int) (huv : u * v % n = 1)
    (h1 : (s'.1 - u * s.1) % n = 0) (h2 : (s'.2 - u * s.2) % n = 0) (p q : Pad) :
    noteAt n s' p = noteAt n s' q ↔ noteAt n s p = noteAt n s q := by
  simp only [noteAt, Pads.padNote]
  rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, Int.emod_eq_emod_iff_emod_sub_eq_zero,
    ← Int.dvd_iff_emod_eq_zero, ← Int.dvd_iff_emod_eq_zero]
  rw [← Int.dvd_iff_emod_eq_zero] at h1 h2
  obtain ⟨k1, hk1⟩ := h1
  obtain ⟨k2, hk2⟩ := h2
  have hw : u * v = n * (u * v / n) + 1 := by have := Int.mul_ediv_add_emod (u * v) n; omega
  generalize u * v / n = w at hw
  have hd : s'.1 * p.1 + s'.2 * p.2 - (s'.1 * q.1 + s'.2 * q.2) =
      u * (s.1 * p.1 + s.2 * p.2 - (s.1 * q.1 + s.2 * q.2)) + n * (k1 * (p.1 - q.1) + k2 * (p.2 - q.2)) := by
    grind
  rw [hd]
  constructor
  · rintro ⟨m, hm⟩
    refine ⟨v * m - v * (k1 * (p.1 - q.1) + k2 * (p.2 - q.2)) - w * (s.1 * p.1 + s.2 * p.2 - (s.1 * q.1 + s.2 * q.2)), ?_⟩
    grind
  · rintro ⟨m, hm⟩
    exact ⟨u * m + (k1 * (p.1 - q.1) + k2 * (p.2 - q.2)), by rw [hm]; grind⟩

/-- So the same sets of pads are regions with the new steps as with the old ones, on every clock. -/
theorem isRegion_scaled (n : Nat) (s s' : Int × Int) (u v : Int) (huv : u * v % n = 1)
    (h1 : (s'.1 - u * s.1) % n = 0) (h2 : (s'.2 - u * s.2) % n = 0) (t : Touching) (cells : List Pad) :
    isRegion n s' t cells = isRegion n s t cells := by
  simp only [isRegion]
  rw [decide_eq_decide.mpr (nodup_map_iff_of_eq_iff _ (noteAt_scaled_eq_iff n s s' u v huv h1 h2))]

/-! ## On 12 notes -/

/-- On 12 notes the Tonnetz layout's steps (4, −3) are the Exquis layout's (4, 3) times 7, up to whole
    octaves (28 = 4 + 24, 21 = −3 + 24), and 7 × 7 = 49 is 1 round the clock. -/
theorem tonnetz_is_seven_times_exquis_steps :
    7 * 7 % (12 : Nat) = (1 : Int) ∧ ((4 : Int) - 7 * 4) % (12 : Nat) = 0 ∧ ((-3 : Int) - 7 * 3) % (12 : Nat) = 0 := by
  decide

/-- So the Exquis layout and the Tonnetz layout have the same one-octave regions, pad for pad, for every
    set of pads and both touchings (the Python's `same_in_both`). -/
theorem tonnetz_exquis_same_regions (t : Touching) (cells : List Pad) :
    isRegion 12 (4, -3) t cells = isRegion 12 (4, 3) t cells :=
  isRegion_scaled 12 (4, 3) (4, -3) 7 7 tonnetz_is_seven_times_exquis_steps.1
    tonnetz_is_seven_times_exquis_steps.2.1 tonnetz_is_seven_times_exquis_steps.2.2 t cells

/-- On 12 notes: the block of 3 major thirds by 4 minor thirds, the tile of the torus (Torus.lean; the
    Python's `BLOCK`). -/
def block : List Pad := (List.range 3).flatMap fun (a : Nat) => (List.range 4).map fun (b : Nat) => ((a : Int), (b : Int))

/-- The block is a region of both layouts, with both touchings, and at the corner. -/
theorem block_region :
    isRegion 12 (4, 3) .thirds block ∧ isRegion 12 (4, 3) .pads block ∧
      isRegion 12 (4, -3) .thirds block ∧ isRegion 12 (4, -3) .pads block ∧ name block = block := by
  decide

/-- Its swaps: 14 with the thirds touching, 16 with the six touching pads. -/
theorem block_swaps :
    swaps 12 (4, 3) .thirds block =
      [((0, 0), (0, 4)), ((0, 0), (3, 0)), ((0, 1), (3, 1)), ((0, 2), (3, 2)), ((0, 3), (0, -1)),
       ((0, 3), (3, 3)), ((1, 0), (1, 4)), ((1, 3), (1, -1)), ((2, 0), (-1, 0)), ((2, 0), (2, 4)),
       ((2, 1), (-1, 1)), ((2, 2), (-1, 2)), ((2, 3), (-1, 3)), ((2, 3), (2, -1))] ∧
      (swaps 12 (4, 3) .pads block).length = 16 := by
  decide +kernel

/-- Each gives a region again. -/
theorem block_swaps_regions :
    (swaps 12 (4, 3) .thirds block).all (fun w => isRegion 12 (4, 3) .thirds (swap block w.1 w.2)) ∧
      (swaps 12 (4, 3) .pads block).all (fun w => isRegion 12 (4, 3) .pads (swap block w.1 w.2)) := by
  decide +kernel

/-- It holds 12 whole triangles, 6 pointing up and 6 down. -/
theorem block_triangles :
    (triangles block).length = 12 ∧ ((triangles block).filter (·.2)).length = 6 := by
  decide

/-- In the Tonnetz layout from C these are 12 different triads, 6 major and 6 minor. -/
theorem block_triads :
    triadsInside block 0 = [(9, false), (9, true), (6, false), (6, true), (3, false), (3, true), (1, false),
      (1, true), (10, false), (10, true), (7, false), (7, true)] ∧ (triadsInside block 0).Nodup := by
  decide

/-- It is 5 pads across, corner to corner, with either touching; twelve pads in a row are 11. -/
theorem block_width :
    width .thirds block = 5 ∧ width .pads block = 5 ∧
      width .pads ((List.range 12).map fun (a : Nat) => ((a : Int), (0 : Int))) = 11 := by
  decide

/-- The periods on 12 notes with the pads' steps (both layouts) are the moves of a multiple of 3 pads up-right and
    of 4 up-left, on a patch of 25 by 25: `periodBasis` gives (3, 0) and (0, 4); the device's own steps 7 and 4, held
    straight, give (4, 2) and (0, 3). -/
theorem periods_twelve :
    periodBasis 12 (4, -3) = ((3, 0), (0, 4)) ∧ periodBasis 12 (4, 3) = ((3, 0), (0, 4)) ∧
      periodBasis 12 (7, 4) = ((4, 2), (0, 3)) ∧
      ((List.range 25).flatMap fun (a : Nat) => (List.range 25).map fun (b : Nat) => ((a : Int) - 12, (b : Int) - 12)).all
        fun d => (noteAt 12 (4, -3) d == 0) == (d.1 % 3 == 0 && d.2 % 4 == 0) := by
  decide +kernel

/-- The block's pavement, on a patch of 12 by 12 pads around it, in both layouts: each pad has exactly one pad of
    the block with its note, its copy is moved by a period, and the copy's pad moved back lies in the block. -/
theorem block_pavement :
    ((List.range 12).flatMap fun (a : Nat) => (List.range 12).map fun (b : Nat) => ((a : Int) - 4, (b : Int) - 4)).all
      fun p => [(4, (-3 : Int)), (4, 3)].all fun s =>
        (block.filter fun c => noteAt 12 s c == noteAt 12 s p).length == 1 &&
          match copyOf 12 s block p with
          | some d => noteAt 12 s d == 0 && block.contains (p.1 - d.1, p.2 - d.2)
          | none => false := by
  decide +kernel

/-! ## On 7 notes -/

/-- On 7 notes with steps 2 and 1: 44 regions with the thirds touching, each of them a region. (The 85
    with the six touching pads are left to the table: the kernel's evaluation of that enumeration needs
    more than 5 GB.) -/
theorem regions_seven :
    (regions 7 (2, 1) .thirds).length = 44 ∧ (regions 7 (2, 1) .thirds).all (isRegion 7 (2, 1) .thirds) := by
  decide +kernel

end Regions
