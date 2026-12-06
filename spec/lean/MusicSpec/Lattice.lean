/-!
# The Tonnetz and the Exquis pads: the same lattice, sheared

The Tonnetz puts a note at each point (a, b): a steps of a fifth and b steps of a major third from C,
so (a, b) holds 7a + 4b. The Exquis puts a note at each pad reached by u steps up-left (+3, a minor
third) and v steps up-right (+4, a major third), so pad (u, v) holds 3u + 4v. The two diagonals of
the pads are the Tonnetz's two thirds; the pads' sideways neighbour is the semitone where the
Tonnetz has the fifth.

Method: the two coordinate changes below are proved for all integers by `omega`, before reducing
mod 12 (so they hold for the pitch classes too). Limit: the pads' layout is taken as given here
(right +1, up-left +3, up-right +4); it is not read from the device.
-/

/-- Tonnetz point (a fifths, b major thirds) and Exquis pad (u up-left steps, v up-right steps). -/
def tonnetz (a b : Int) : Int := 7 * a + 4 * b
def exquis (u v : Int) : Int := 3 * u + 4 * v

/-- The Tonnetz point (a, b) is the pad (a, a + b): a fifth is a minor third plus a major third. -/
theorem tonnetz_is_exquis : ∀ a b : Int, tonnetz a b = exquis a (a + b) := by
  intro a b; simp only [tonnetz, exquis]; omega
/-- The pad (u, v) is the Tonnetz point (u, v − u). -/
theorem exquis_is_tonnetz : ∀ u v : Int, exquis u v = tonnetz u (v - u) := by
  intro u v; simp only [tonnetz, exquis]; omega
