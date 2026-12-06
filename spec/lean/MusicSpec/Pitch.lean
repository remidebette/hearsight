import MusicSpec.ClockLaws

/-!
# Pitch classes

A pitch class is a note with its octave ignored: C = 0, C♯ = 1, …, B = 11. As `Fin 12` its
arithmetic wraps round the 12-note clock, so `x + n` is the transposition by `n` semitones and
`0 - x` the mirror image (inversion). The distance from `low` up to `high` is `high - low` (the
Python's `between(low, high)`).

Most theorems in this library are about these definitions over finite domains (12 pitch classes,
24 triads, 16 move patterns) and are proved by `decide`: the kernel evaluates every case. Some are
not: the laws of a clock of any size (`ClockLaws.lean`, `Clock.lean`) and the facts about every pad
of a grid of whole numbers (`Pads.lean`, `BestLayout.lean`) are proved by reasoning (`grind`,
`omega`, induction). The laws of adding distances are proved once, in `ClockLaws.lean`; the 12-note
statements of them below and in the other files are instances.
-/

abbrev PC := Fin 12

/-- The twelve pitch classes, C first. -/
def allPCs : List PC := (List.range 12).map (Fin.ofNat 12)

/-- The distance between two pitch classes the shorter way round the clock: 0 to 6 semitones
    (C to G is 5, the fourth down). Not the Python's `interval`, which reduces a number of
    semitones upward (0 to 11): that one is `high - low` here. -/
def shortestDistance (x y : PC) : Nat := min (y - x).val (x - y).val

/-- Adding the same transposition to both sides keeps two pitch classes equal or different
    (`Clock.add_right_beq` on 12 notes). -/
theorem shift_beq : ∀ n a b : PC, ((a + n) == (b + n)) = (a == b) := Clock.add_right_beq
