import MusicSpec.ClockLaws
import MusicSpec.Pitch
import MusicSpec.Triads
import MusicSpec.LoopShape
import MusicSpec.ChordList
import MusicSpec.Orders
import MusicSpec.Scale
import MusicSpec.Keys
import MusicSpec.Lattice
import MusicSpec.Pads
import MusicSpec.BestLayout
import MusicSpec.Symmetric
import MusicSpec.Clock
import MusicSpec.Moves
import MusicSpec.Positions
import MusicSpec.Augmented
import MusicSpec.Variations
import MusicSpec.Sharing
import MusicSpec.Pole
import MusicSpec.Torus
import MusicSpec.Near
import MusicSpec.Octatonic
import MusicSpec.Mirror
import MusicSpec.MirrorModes
import MusicSpec.ModeChain
import MusicSpec.MoveNames
import MusicSpec.Change
import MusicSpec.FifthSteps
import MusicSpec.Shapes
import MusicSpec.Blues
import MusicSpec.LineOfFifths
import MusicSpec.Tours
import MusicSpec.UTT
import MusicSpec.KeyNear
import MusicSpec.Regions
import MusicSpec.Waiting

/-!
# MusicSpec

A small spec of the finite music theory the Python code relies on, in core Lean (no Mathlib):
pitch classes, triads and P L R, the loop shape model, the positions of a loop's chords against its home
chord (Tagg), the modes, the chords of a key, the names of
degrees and of a scale's notes, the Tonnetz and the Exquis pads, the symmetric scales and their strips
of pads, the one-octave regions of the pads, and the laws
that hold on a clock of any size. See README.md for what is proved and how it is tied to the Python.

The axioms four headline theorems rest on, printed by every build. Expected: only Lean's standard
three (`propext`, `Classical.choice`, `Quot.sound`, which core's lemmas behind `decide` and `simp`
use), never `sorryAx` or an axiom of ours. scripts/spec_test.py checks this for every theorem and
definition (Statements.lean).
-/

#print axioms PLR_commute_T
#print axioms every_triad_within_5
#print axioms loopKind_rotates
#print axioms Clock.parallel_swaps_shape
