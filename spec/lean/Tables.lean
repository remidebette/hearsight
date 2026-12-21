import MusicSpec

/-!
# tables: the spec's answers on every input, for scripts/spec_test.py

    lake exe tables <folder>

Writes one hundred and four tab-separated files into `<folder>`. Seventy-seven on finite inputs:

  strong.tsv  a, b, strong a b                  for the 144 root pairs
  roles.tsv   in, out, role                     for the 4 strong/weak combinations
  loops.tsv   a, b, c, d, family, name, roles, anchors
                                                for the 20,736 loops of four one-beat roots;
                                                family "none" and empty fields for a single chord
  orders.tsv  a, b, c, d, the three pairings' strong moves, the three loops the roots can make,
              the name of each ("none" for a single chord; Orders.lean)
                                                for the same 20,736 lists of four roots
  flips.tsv   root, major, then root and major of P, of L and of R, then notes
                                                for the 24 triads (Triads.lean)
  cycles.tsv  a pair of flips ("P,L", "P,R", "L,R"), a triad's root and major, then the cycle the two
              flips walk from it, first flip first (`Op.cycle`, root:maj or root:min)
                                                for 3 x 24 triads (Triads.lean)
  cyclesplit.tsv  a pair of flips, the cycles that hold the 24 triads (`Op.cycles`), separated by `|`
                                                3 rows (Triads.lean)
  kept.tsv    two triads' roots and major, the notes of the first the second holds (`held`), and the
              notes it has not (`leaving`)      for the 576 pairs (Triads.lean)
  modes.tsv   brightness, name, the seven notes, the kinds of the seven chords, the two notes of
              the tritone, the note of the major scale the mode starts on, the seven notes in
              fifths from the flat end
                                                for the 7 modes (Scale.lean)
  readings.tsv  brightness, home note, four chords, then the loop read from the home chord: the
              chords it rests on, whether they are the mode's, the home chord's role, the move
              into it, the chords from outside, the modes that fit, whether the mode is the only
              one ("no shape" and empty fields when the root never moves)
                                                for every loop of four of ten chords (`readingPool`)
                                                in each mode on C and in D Dorian: 80,000 rows
                                                (the one table of these on some inputs only)
  triads.tsv  a set of distances above a root, the kind `triad` reads from it ("none" without a third)
                                                for the 4,096 sets (Triads.lean)
  keys.tsv    "major" and "minor" with the chords of the key (`keyChords`), "harmonic minor" with its
              notes, "seven-note scales" with the program's (`sevenNoteScales`, name:notes;...), "other
              scales" with its scales of other sizes (`otherSizeScales`)
                                                5 rows (Keys.lean)
  shown.tsv   a scale's name, whether the key is minor, the scale shown, the notes added beside it
              (`shown`, note:role, `addedRole`), the form they lean towards (`leans`, `-` for none)
                                                for the program's 27 scales x 2: 54 rows (Keys.lean)
  degrees.tsv a scale (a set of distances above C; empty for no scale), the name of each of the 12
              distances as a degree and as a numeral (`degreeIn`)
                                                for the 4,096 sets (Keys.lean)
  letters.tsv a note, a base name, a degree, the note's name on that letter (`letterName`, "none")
                                                for 12 notes x 21 names x 7 degrees (Keys.lean)
  spelling.tsv  a tonic, "sharp" or "flat" (how the tonic is named), a scale of seven notes holding
              the tonic, then for each of the 12 notes above the tonic its name on its step's letter
              (`spellOnStep`), `-` for no step, `x` where the letter rule gives none
                                                for 12 tonics x 2 x the 462 scales (Keys.lean)
  otherspelling.tsv  the same for every set of notes holding the tonic that has not seven notes, each
              note of the scale on its degree's letter (`spellOnDegree`), `-` outside the scale
                                                for 12 tonics x 2 x the 1,586 sets (Keys.lean)
  pads.tsv    a, b, the note on pad (a, b) in the Exquis layout and in the Tonnetz layout, in semitones
              above the starting pad's   for the 169 pads with a and b from -6 to 6 (Pads.lean)
  nearest.tsv the layout ("exquis", "tonnetz"), a distance d, the nearest pad holding the note exactly d
              above the starting pad's (`nearestPad`), and in any octave (`nearestCopy`), each `a,b`
                                                for d from 0 to 11 in both layouts (Pads.lean)
  window.tsv  a pad's number, the pad `a,b`, where it is seen with the device turned 60° clockwise and
              counter-clockwise, then its note under the eight settings (Exquis, tilted Tonnetz,
              untilted Tonnetz, counter-tilted Tonnetz, tilted Exquis, 4th-across Tonnetz, most
              chromatic, counter-tilted Exquis) for the device's 61 pads (Pads.lean)
  room.tsv    a setting's steps up-right and up-left and its turns, then for the player's right, up-right
              and up-left the step a pad makes and the longest line of pads, `step:pads`
                                                for the eight settings (Pads.lean)
  strips.tsv  the same steps and turns, then for the same three directions the step and the most
              triangles in a row along it, `step:triangles`
                                                for the eight settings (Pads.lean)
  comesback.tsv  a clock's size n, a step k, after how many steps of k the same note comes back
                                                for n 12, 19, 24, 31 and k from -30 to 30 (Clock.lean)
  waitdep.tsv a clock's n and fifth, a mode (the key on C), two chords (place:family:seventh, `-` for none), the rule
              by which the first waits for the second without and with the pop steps, the ending they make
              (`-` for none)                    for 3 clocks x 6 modes x 120 x 75 chords: 162,000 rows (Waiting.lean)
  waitpile.tsv  a clock, a key (C major or A minor), four chords of a pool of nine, then without and with the pop
              steps the pile after each chord (top first, `/` between piles) and what waits
                                                for 3 x 2 x 6,561 progressions (Waiting.lean)
  waitring.tsv  a clock, three chords of the pool, then without and with the pop steps the ring and the home
              (tonic, mode, score in half points; ties to C)
                                                for 3 x 729 loops (Waiting.lean)
  waitnames.tsv  a place, its name              for places -21 to 21 (Waiting.lean)
  best.tsv    p, q, the range, the different notes, the complete range, the notes under the hand on 12
              notes, and whether the layout is a Tonnetz
                                                for the 841 layouts with |p| + |q| ≤ 20 (BestLayout.lean)
  symmetric.tsv  a symmetric scale's name, its chord, the moves of its copies, its notes above the home
              note                              for the 5 scales (Symmetric.lean)
  scaletriads.tsv  a set of notes above C, the triads it lists (`scaleTriads`, root:kind with kind maj,
              min, dim or aug)                  for the 2,048 sets that hold C (Symmetric.lean)
  moves.tsv   the catalogue of chord moves, a row each: place, id, group, name, Japanese name, sentence,
              exact, points (junction:start:end), then its chords with triads, sevenths, colour notes
              (root:quality:bass, `-` for no bass)        27 rows (Moves.lean)
  qualities.tsv  each quality of the catalogue: name, notes above the root, family
                                                17 rows (Moves.lean)
  families.tsv  a set of distances above a root, its `family` ("none")
                                                for the 4,096 sets (Moves.lean)
  moveroots.tsv  a move and a level, its root moves (distance:strong), whether each point holds, the
              families of its chords, its strong:weak count     81 rows (Moves.lean)
  movesfound.tsv  a move and a level, the moves `find` finds in its chords (id:start:chords covered)
                                                81 rows (Moves.lean)
  minorforms.tsv  the three minor forms, a row each as moves.tsv's, written up from the minor home
                                                3 rows (Moves.lean)
  shuttles.tsv  a distance up from the home root, whether the home chord is minor, the shuttle's type
              (`shuttleAt`, "none")             24 rows (Positions.lean)
  more.tsv    a triad's root and major, then root and major of S, of N and of H
                                                for the 24 triads (Augmented.lean)
  halfsteps.tsv  two chords of the Cube Dance (root:maj, root:min, low:aug), their half steps
              (`halfSteps`), the shortest way between them (`dancePath`)
                                                for the 784 pairs of its 28 chords (Augmented.lean)
  regions.tsv an augmented triad's low note and its region (`region`), then each triad and its
              augmented triad (`regionOf`)       4 + 24 rows (Augmented.lean)
  ring.tsv    the ring from C+: each augmented triad's low note and its P and L cycle (`ring`)
                                                4 rows (Augmented.lean)
  dance.tsv   a chord of the Cube Dance and its neighbours (`neighbours`)
                                                28 rows (Augmented.lean)
  walks.tsv   an order of P, L, R, a triad's root and major, the note its first two flips keep
              (`keptBy`), the triads it walks (`Op.wordCycle`)
                                                for 6 orders x 24 triads (Augmented.lean)
  tours.tsv   a word of the guide's tours (`tourWords`), a triad's root and major, whether the word tours the
              24 triads from it (`triadTour`), the triads its tour meets (`tourMet`)
                                                for 5 words x 24 triads (Tours.lean)
  utt.tsv     "move", a move's name, its triple flip,up,down (`UTT.moveTriples`), τ (`UTT.tau`), the images of the
              24 triads by the triple (`UTT.act`); "product", two moves' names, the triple of the first then the
              second (`UTT.mul`); "word", a word of flips, its triple (`UTT.word`) and order (`UTT.order`)
                                                9 moves, 81 products, 15 words (UTT.lean)
  mediants.tsv  two triads' roots and major, the mediant grade (`mediantGrade`, "none")
                                                for the 576 pairs (Augmented.lean)
  rprime.tsv  a triad's root and major, then root and major of R′ (`RPrime`)
                                                for the 24 triads (Sharing.lean)
  sharing.tsv a triad's root and major, then the 12 triads sharing a note with it (`sharing`), each
              root:maj or root:min / the notes kept joined by "." / its name (P, N, R′, LR)
                                                for the 24 triads (Sharing.lean)
  pole.tsv    a triad's root and major, the triads every note reaches by a half step (`allHalfSteps`), the six
              notes of its P and L cycle, the notes opposite its root, third and fifth (`opposite`), the faces
              of the octahedron (`faces`, root:maj, root:min or low:aug)
                                                for the 24 triads (Pole.lean)
  near.tsv    a triad's root and major, the triads each note reaches by at most a half step (`near t 1 3`), then
              those at most two half steps away in all (`near t 6 2`), each root:maj or root:min / its name (P,
              S, PL, H, +½) / the notes that move / the half steps in all; then `largestStep` to the 28
              chords of the Cube Dance, in `dance`'s order
                                                for the 24 triads (Near.lean)
  mirror.tsv  two notes a and b, the pair of `Mirror.mirrors` making the same mirror (`mirrorOf`), the images of
              the 12 notes (`Clock.reflect`), of the 24 triads (`Mirror.mirror`) and of the 4 augmented triads
              (`mirrorAug`)                      for the 144 pairs of notes (Mirror.lean)
  mirrormodes.tsv  a mirror of `Mirror.mirrors`, a home note, then for the 7 modes from Locrian the mirrored home
              note and mode (`mirrorMode`, home:name)
                                                for the 12 mirrors x 12 home notes (Mirror.lean)
  mirrorflips.tsv  a triad's root and major, then for P, L and R the two notes it keeps (`held`, x.y) and the
              triad's mirror through them (`Mirror.mirror`)
                                                for the 24 triads (Mirror.lean)
  mirrorreadings.tsv  a mirror of `Mirror.mirrors`, a home note, then for the 7 modes from Locrian the mode the
              mirrored notes make on the same home note (`sameHomeMode`, "-" without it) and the twin of the home
              chord with its mode (`homeChordTwin`, mode/root:name)
                                                for the 12 mirrors x 12 home notes (MirrorModes.lean)
  borrowing.tsv  a chord (root:kind), a home note, then its `borrowing` in the 7 modes from Locrian ("-" when no
              mode on the home note holds it)
                                                for the 36 chords x 12 home notes (MirrorModes.lean)
  slides.tsv  a home note, a mode, a slide k from 0 to 6, the mode's seven chords slid k notes (`slide`), and
              the mode read from each (`modeFrom`)
                                                for 12 home notes x 7 modes x 7 slides (MirrorModes.lean)
  octatonic.tsv  a triad's root and major, its diminished seventh chord (`dimRegionOf`), the eight notes of
              its P and R cycle, the faces of the square antiprism (`octaFaces`, root:maj, root:min or
              low:dim7), its edges as x-y (`edge`), the far chord (`far`)
                                                for the 24 triads (Octatonic.lean)
  dimring.tsv a diminished seventh chord's low note, its region (`dimRegion`), its P and R cycle in the ring
              (`dimRing`, from C°7)             for the 3 chords of the ring (Octatonic.lean)
  octa.tsv    two chords of the ring, the fewest lines between them (`octaSteps`) and a shortest way
              (`octaPath`)                       for the 729 pairs of the 27 chords (Octatonic.lean)
  movenames.tsv  two triads' roots and major, the name of the change from the first to the second (`moveName`:
              P, L, R, S, N, H, R′, else the two written from C, "C G")
                                                for the 576 pairs of triads (MoveNames.lean)
  change.tsv  two triads' roots and major, the notes the second keeps (`common`), the half steps in all
              (`halfSteps`), the largest single voice (`largestStep`), the fewest flips (`flipSteps`) and the
              short name (`changeName`, "" for none)
                                                for the 576 pairs of triads (Change.lean)
  fifthsteps.tsv  two triads' roots and major, the fewest steps of P, L, R or a fifth up or down
              (`fifthSteps`) and a shortest way (`fifthPath`, `name:root:major` for each move, "," between)
                                                for the 576 pairs of triads (FifthSteps.lean)
  shapes.tsv  a shape's name, its distances, its footprint `a:b`, its triangles `a:b:major`, its other sides
              `a:b-a:b`, its notes on no triangle, its twin ("-" for none), the chords of the same notes from C
              `root:shape` (`sameNotes`) and the triads in it from C (`triadsIn`)
                                                for the 20 shapes (Shapes.lean)
  shapechange.tsv  two chords of four notes `root:shape`, the notes the second keeps of the first, the half
              steps in all (`stepsApart`) and the voice that moves most (`largestApart`)
                                                for the 5,625 pairs of the 75 (`sevenths`, Shapes.lean)
  shapetriads.tsv  a triad's root and major, the notes added that make a four-note shape `note/root:shape`
              (`added`), the chords its L, R and P make with it ("-" for none)
                                                for the 24 triads (Shapes.lean)
  modesevenths.tsv  a mode's brightness, its seven sevenths `root:shape` (`modeSevenths`)
                                                for the 7 modes (Shapes.lean)
  guidetones.tsv  a chord `root:shape`, its guide tones, third then seventh (`guideTones`)
                                                for the 20 shapes on the 12 roots (Shapes.lean)
  coltrane.tsv  a home note, the major-third cycle on it, each chord `root:shape` (`coltraneCycle`)
  upper.tsv     a root, an upper structure's label, its triad `root:shape` and its tensions (`upperTensions`)
  gollin.tsv    "cell", a note, a first corner `i,j,k` of the block, its note and its tetrahedra up and down
              `root:shape` (`gollinNote`, `gollinChord`), for the 12 notes and the 8 corners; "flips", a 7 or ø7
              `root:shape` and the 7 and ø7 sharing three or two notes `root:shape:kept` (`seventhFlips`), for the 24
                                                chords (Shapes.lean)
  blues.tsv     "form", a form's name, a home note, its twelve bars `root:shape` space-separated, bars split by `|`
              (`bluesForms`, `bluesBars`); "notes", a scale's name, a home note, a chord `root:shape`, each note of the
              scale `note:role` (`blueNotes`), for the 6 forms and the 20 shapes on the 12 roots, both blues scales
              on the 12 home notes (Blues.lean)
  tensions.tsv  a chord `root:shape`, a mode's brightness, its tensions in the mode on C `note:avoid` (`tensions`;
              "none" when the chord holds a note outside it)
                                                for the 20 shapes on the 12 roots in the 7 modes (Shapes.lean)
  torus.tsv   a place on the torus (a, b), the note there (`Torus.noteAt`), the square of the major triad on it
              (`Torus.cell`), the places of the notes of the major and of the minor triad on it (`Torus.pos`)
                                                for the 12 places (Torus.lean)
  octaveregions.tsv  one-octave regions of the pads (Regions.lean; a pad `a,b`, pads and lists space-separated):
              `count`, a clock n, two steps, a touching, how many regions (`regions`), into how many groups
              swaps link them (`groups`); `region`, the same four, a region's pads, its swaps `a,b>c,d`
              (`swaps`), its width (`width`), its triangles `a,b:up` or `a,b:down` (`triangles`); `device`, a
              touching, the placed regions on the 61 pads seen (`placements` on `seen`), the shapes that fit,
              the groups of the placed ones; `triads`, a home note, the triads in the block (`triadsInside`);
              `basis`, a clock n, two steps, the two periods (`periodBasis`); `copies`, a clock n, two steps, a
              set's pads, the copy holding each pad `a,b` of a 11 by 11 patch, a from -5 to 5 then b, `-` none
              (`copyOf`)
                                                counts for 12 notes (4, 3), (4, -3), (7, 4), 7 notes (2, 1),
                                                24 notes (8, 6); every region of 12 notes (4, 3) and of 7
                                                notes (2, 1) with both touchings (4,363 rows); both
                                                touchings on the device; 12 home notes;
                                                10 clocks and steps; 6 sets
  bands.tsv   a setting's steps and turns as strips.tsv, then for the same three directions the step and
              the most sides in a row with both their triangles on the device, `step:sides`
                                                for the eight settings (Augmented.lean)
  chain.tsv   a clock's size n, a generator g, a window's size d (5, 7), a start s (0 to 7), the window
              (`window`), the note that leaves and the note that comes a step along (`chainNote`)
                                                for n 12, 19, 24, 31 and every g (ModeChain.lean)
  modechain.tsv  a home note, a mode, the notes changed towards each of the 7 modes (`changedSteps`,
              a>b), the characteristic note (`characteristic`, "-"), its chords (`characteristicChords`),
              the relative modes (`relatives`, root:mode)
                                                for 12 home notes x 7 modes (ModeChain.lean)

ten more for the finder (Moves.lean), on lists drawn by a fixed rule (`drawnMoves`, `drawnReadings`,
`drawnMinor`, `drawnBass`, `drawnApplied`, `drawnAcross`), but tendencies.tsv and applied.tsv, on every pair of
qualities:

  movesdrawn.tsv  chords (root:notes above it:bass), the moves found
                                                2,000 lists of the catalogue's moves and chords, some held
  movesread.tsv   the same, on lists where a move's dominant is written as a chart may write it, for
                  the reading rules (F/G, Dm7/G, Dm7♭5/G, E°, E°7 for C7, held with its ♭9, a 7sus4;
                  a minor chord held with its 9th: `variant`)
                                                2,000 lists
  movesminor.tsv  the chords, every move found with the key minor (`findKey true`), the minor forms found
                  (`findMinor`), on lists that also hold the minor forms' chords (`drawnMinor`)
                                                2,000 lists
  bassruns.tsv    the chords, the bass runs (`bassRuns`, first chord:chords:down)
                                                2,000 lists whose basses mostly step, often the same way
  tendencies.tsv  two chords' qualities, the root move, the second's bass (0: its root, 1: a half step under it),
                  the tendency tones of the first and what the second does with them (`tendencies`,
                  kind:note:outcome:goes to)    every pair of the 19 qualities (`Quality.every`) over the 12
                                                root moves and the two basses: 8,664 rows
  tendjunctions.tsv  the chords, each junction's tendency tones once held chords are merged
                  (`tendenciesByJunction`)      the 2,000 lists of movesread.tsv
  applied.tsv     two chords (a quality, root, bass up from the root; the root move; a quality, bass up from the
                  root), the applied chords without and with the loop (`applied`, `appliedLoop`)
                                                every quality on C (a major chord on each root), every
                                                quality at each root move, the basses of rule 2: 18,408 rows
  appliedcharts.tsv  the chords, the applied chords without and with the loop
                                                the 2,000 lists of movesread.tsv, then 2,000 lists of
                                                applied shapes before chords of the pool (`drawnApplied`)
  appliedminor.tsv  the chords, the applied chords with the key told minor, without and with the loop
                  (`appliedIn true`, `appliedLoopIn true`)    the 2,000 lists of movesminor.tsv
  across.tsv      the chords, each chord's kind and the index of its target, `kind:index` (`-` for a chord left),
                  read across (`appliedAcross`, `appliedAcrossLoop`, `appliedAcrossIn true`,
                  `appliedAcrossLoopIn true`: as a line and a loop, the key major then minor)
                                                the 2,000 lists of movesread.tsv, of appliedcharts.tsv's
                                                shapes and of movesminor.tsv, then 2,000 lists of the
                                                applied shapes and the shapes applied across others before
                                                chords of the pool (`drawnAcross`)

three for the variations (Variations.lean), a chord `root:quality:bass` (`-` for no bass), an option
`rule@place:chords given`:

  variations.tsv  two chords, the options in a major key as a line, in a minor key as a loop (`varOptions`)
                                                every quality on every root, and the major, m7 and 7 chords over
                                                their third, then eight qualities at each root move: 26,496 rows
  variationcharts.tsv  the chords, minor, loop, the options, then for each the chart it gives and the places
                  changed (`varApply`)          2,000 charts of moves and chords (`drawnVariation`)
  ladder.tsv      the chords, minor, loop, then each rung's chart and the places added or changed (`ladder`)
                                                the 2,000 drawn charts, and every pair of major, minor and
                                                diminished triads in both keys, as a line and a loop: 7,184 rows

one for a loop read as a mode or a mixture (ModeChain.lean), on loops of two chords and the guide's:

  mixture.tsv    a loop (each chord's notes), a home note, a mode preferred, the modes holding each chord,
                 how many each mode holds, the pure modes, the mode read, each chord's borrowing and its
                 source (`mixture`)         every two of the 36 triads on C and the guide's 12 loops on
                                            the 12 home notes, each with the 7 modes preferred: 10,080 rows

four for the line of fifths (LineOfFifths.lean):

  line.tsv       a clock's size n, a generator g, a window's first position (-8 to 0), a note d above the
                 home note, its position in that window (`linePos`, "-" when g does not reach it), the
                 scale degree there (`lineDegree`)
                                            for (12, 7), (12, 5), (19, 11), (24, 14), (31, 18)
  lineset.tsv    a set of notes on C (bits), its notes, the window used (`low12`), the span, the sum and
                 number of positions (`lineFacts`), the modes holding the span (`windowsHolding`)
                                            for the 4,096 sets
  linereading.tsv  a loop, a home note, a mode preferred, then `lineReading`: the window, each chord's
                 positions, the span, sum and number, the modes holding the span, the mode read, the
                 positions outside it (`k:past`), inside major and minor (1, 0), the roots' run
                 (`lo:hi`, "-"), the degrees in two forms (`k:k+7`)
                                            the same loops as mixture.tsv: 10,080 rows
  sectionpairs.tsv  the page's pairs of loops (`sectionPairs`): a name, a verse's numerals, a chorus'
  pentatonic.tsv  the five pentatonic-triad structures (`pentatonicTriads`): a name, the numerals

one for how near another key is (KeyNear.lean):

  keynear.tsv  a home key's tonic and minor, another key's tonic and minor, the places its window moves on the
               line of fifths (`keyMove`), the notes shared (`sharedNotes`), Lerdahl's printed distance
               (`lerdahlDistance`, "-" where none is printed), the correlation Cohn quotes in thousandths
               (`kkCorrelation`, "-"), the pivot chords (`sharedChords`)       for the 24 x 24 pairs of keys

one for Tagg's positions (Positions.lean), on loops of up to four chords over five roots:

  positions.tsv  a cycle of roots, a home root, each chord's positions (`positions`; `+` between two,
                 empty for none)            every cycle of 2 to 4 chords over C, E♭, F, G, A, each
                                            of the five as home: 3,875 rows

and six for the programs on lists of chords (ChordList.lean), whose inputs are endless: every small
input, then longer ones drawn by a fixed rule (`draw`), each row giving the input and the answer:

  slots.tsv      chords, slots in 4 parts, slots in 3 parts
  cycle.tsv      chords, their cycle
  shape.tsv      chords, family, name, roles, anchors, slots, closed ("none" and empty fields for no shape)
                 on every list of 1 to 4 chords over the roots C E F G and 1 to 4 beats (69,904
                 lists), then 4,000 lists of 2 to 6 chords of 1 to 8 beats, played one to three
                 times, some starting within their first chord
  segments.tsv   the root shown on each beat, the chords heard counted from beat 0, and from beat 5
  repeating.tsv  the same beats, the loop's chords found, and found when looking for 4, 2, then 3
                 on every sequence of up to 8 beats over C, G and no chord (9,841), then 4,000
                 loops of 2 to 5 chords played two or three times, a chord a beat longer or
                 shorter now and then, a beat with no chord, a chord begun at the end
  held.tsv       stretches (a root or `-` for no chord shown, and beats), the chords held through the
                 silences (`heldChords`), then the shape as in shape.tsv (`shapeHeld`)
                 on every list of 0 to 4 stretches over no chord, C, F, G and 0, 1, 2, 4 beats
                 (69,905), then 4,000 lists of 2 to 8 stretches of 0 to 8 beats, one in four silent

Booleans are written `true` / `false`, lists comma-separated. In readings.tsv and keys.tsv a chord
is `root:kind` (maj, min, dim); a note's name is a letter and ♭ or ♯. In the tables below a chord is `root:beats`, a beat with
no chord `-`, a chord heard `root:first beat:beats`; slots, and the three loops and their names, are
separated by `|`.
-/

def boolText (b : Bool) : String := if b then "true" else "false"

def strongTable : String := String.join <| allPCs.flatMap fun a => allPCs.map fun b =>
  s!"{a}\t{b}\t{boolText (strong a b)}\n"

def rolesTable : String := String.join <| [true, false].flatMap fun i => [true, false].map fun o =>
  s!"{boolText i}\t{boolText o}\t{(role i o).name}\n"

def loopLine (a b c d : PC) : String :=
  let head := s!"{a}\t{b}\t{c}\t{d}"
  match loopKind a b c d with
  | none => s!"{head}\tnone\t\t\t\n"
  | some k =>
    let rs := loopRoles a b c d
    let roleText := ",".intercalate (rs.map Role.name)
    let anchorText := ",".intercalate ((anchors rs).map toString)
    s!"{head}\t{k.family}\t{k.name}\t{roleText}\t{anchorText}\n"

def loopsTable : String := String.join <|
  allPCs.flatMap fun a => allPCs.flatMap fun b => allPCs.flatMap fun c => allPCs.map fun d =>
    loopLine a b c d

def orderText (o : PC × PC × PC × PC) : String := s!"{o.1},{o.2.1},{o.2.2.1},{o.2.2.2}"

def ordersLine (a b c d : PC) : String :=
  let loops := threeLoops a b c d
  let pairingText := ",".intercalate ((pairings a b c d).map toString)
  let loopText := "|".intercalate (loops.map orderText)
  let kindText := "|".intercalate (loops.map fun o => match kindAt o with
    | none => "none"
    | some k => k.name)
  s!"{a}\t{b}\t{c}\t{d}\t{pairingText}\t{loopText}\t{kindText}\n"

def ordersTable : String := String.join <|
  allPCs.flatMap fun a => allPCs.flatMap fun b => allPCs.flatMap fun c => allPCs.map fun d =>
    ordersLine a b c d

def triadText (t : Triad) : String := s!"{t.1}\t{boolText t.2}"

def flipsTable : String := String.join <| allPCs.flatMap fun r => [true, false].map fun m =>
  let t : Triad := (r, m)
  let noteText := ",".intercalate ((notes t).map toString)
  s!"{triadText t}\t{triadText (P t)}\t{triadText (L t)}\t{triadText (R t)}\t{noteText}\n"

/-- A triad in a list: `root:maj` or `root:min`. -/
def triadItem (t : Triad) : String := s!"{t.1}:{if t.2 then "maj" else "min"}"

/-- The three pairs of flips, with their letters. -/
def pairsNamed : List (String × Op × Op) := [("P,L", .P, .L), ("P,R", .P, .R), ("L,R", .L, .R)]

/-- The cycle of each pair of flips from each of the 24 triads (`Op.cycle`). -/
def cyclesTable : String := String.join <| pairsNamed.flatMap fun (name, x, y) => triads.map fun t =>
  s!"{name}\t{triadText t}\t{",".intercalate ((Op.cycle x y t).map triadItem)}\n"

/-- How each pair of flips splits the 24 triads (`Op.cycles`), cycles separated by `|`. -/
def cycleSplitTable : String := String.join <| pairsNamed.map fun (name, x, y) =>
  s!"{name}\t{"|".intercalate ((Op.cycles x y).map fun c => ",".intercalate (c.map triadItem))}\n"

/-- The notes of the first triad the second holds and those it has not, for all 576 pairs. -/
def keptTable : String := String.join <| triads.flatMap fun a => triads.map fun b =>
  let pcs := fun (xs : List PC) => ",".intercalate (xs.map toString)
  s!"{triadText a}\t{triadText b}\t{pcs (held a b)}\t{pcs (leaving a b)}\n"

/-! ## Modes, and loops read from a home chord -/

def pcsText (l : List PC) : String := ",".intercalate (l.map toString)

def modesTable : String := String.join <| (List.range 7).map fun m =>
  let kindText := ",".intercalate ((modeChords m).map fun c => c.2.name)
  s!"{m}\t{modeName m}\t{pcsText (modeSteps m)}\t{kindText}\t{pcsText (tritoneNotes m)}\t{majorDegree m}\t{pcsText (modeFifths m)}\n"

def chordText (c : Chord) : String := s!"{c.1}:{c.2.name}"

def optionText {α : Type} (f : α → String) : Option α → String
  | none => "none"
  | some x => f x

/-- The chords the loops of `readingsTable` are made of: the mode's seven, and three that most modes
    lack (a major chord a whole step below the home note, one a major third below, a minor chord a
    fourth above). -/
def readingPool (m : Nat) (home : PC) : List Chord :=
  chordsOn home m ++ [(home + 10, .maj), (home + 8, .maj), (home + 5, .min)]

def readingLine (m : Nat) (home : PC) (a b c d : Chord) : String :=
  let head := s!"{m}\t{home}\t{chordText a} {chordText b} {chordText c} {chordText d}"
  match reading m home a b c d with
  | none => s!"{head}\tno shape\t\t\t\t\t\t\n"
  | some r =>
    let fitText := ",".intercalate (r.fits.map toString)
    s!"{head}\t{pcsText r.rests}\t{optionText boolText r.restsInMode}\t{optionText Role.name r.home}\t{optionText Move.name r.wayHome}\t{r.outside}\t{fitText}\t{boolText r.pinned}\n"

/-- Every loop of four chords of the pool, in each mode on C, and in D Dorian. -/
def readingsTable : String := String.join <|
  (((List.range 7).map fun m => (m, (0 : PC))) ++ [(3, (2 : PC))]).flatMap fun (m, home) =>
    let pool := readingPool m home
    pool.flatMap fun a => pool.flatMap fun b => pool.flatMap fun c => pool.map fun d =>
      readingLine m home a b c d

/-! ## Lists of chords -/

/-- The next number of a fixed sequence (a linear congruential generator): the same inputs every run. -/
def next (s : Nat) : Nat := (s * 1103515245 + 12345) % 2147483648

/-- A number below `bound` from the state, and the next state. -/
def draw (s bound : Nat) : Nat × Nat := let s := next s; ((s / 65536) % bound, s)

def pcOf (n : Nat) : PC := Fin.ofNat 12 n

/-- Every list of 1 to `len` items of `items`. -/
def listsUpTo {α : Type} (items : List α) : Nat → List (List α)
  | 0 => []
  | len + 1 =>
    let shorter := listsUpTo items len
    (items.map fun x => [x]) ++ shorter.flatMap fun l => items.map fun x => x :: l

def smallChords : List Chords :=
  listsUpTo (([0, 4, 5, 7] : List Nat).flatMap fun r => ([1, 2, 3, 4] : List Nat).map fun b => (pcOf r, b)) 4

/-- The `i`-th longer list: 2 to 6 chords of 1 to 8 beats, played one to three times; one in four starts
    within its first chord (a beat of it moved to the end). -/
def drawnChords (i : Nat) : Chords :=
  let (n, s) := draw (i * 7919 + 1) 5
  let (loop, s) := (List.range (n + 2)).foldl (fun (acc : Chords × Nat) _ =>
    let (r, s) := draw acc.2 12
    let (b, s) := draw s 8
    (acc.1 ++ [(pcOf r, b + 1)], s)) ([], s)
  let (times, s) := draw s 3
  let played := (List.replicate (times + 1) loop).flatten
  let (within, _) := draw s 4
  match played with
  | (r, b) :: rest => if within == 0 && b > 1 then (r, b - 1) :: rest ++ [(r, 1)] else played
  | [] => played

def chordLists : List Chords := smallChords ++ (List.range 4000).map drawnChords

def chordsText (c : Chords) : String := " ".intercalate (c.map fun (r, b) => s!"{r}:{b}")

def slotsText : Option (List (List PC)) → String
  | none => "none"
  | some s => "|".intercalate (s.map fun slot => ",".intercalate (slot.map toString))

def slotsTable : String := String.join <| chordLists.map fun c =>
  s!"{chordsText c}\t{slotsText (slots c)}\t{slotsText (slots c 3)}\n"

def cycleTable : String := String.join <| chordLists.map fun c => s!"{chordsText c}\t{chordsText (cycle c)}\n"

def shapeTable : String := String.join <| chordLists.map fun c =>
  match shapeOf c with
  | none => s!"{chordsText c}\tnone\t\t\t\t\t\n"
  | some sh =>
    let roleText := ",".intercalate (sh.roles.map Role.name)
    let anchorText := ",".intercalate (sh.anchors.map toString)
    s!"{chordsText c}\t{sh.kind.family}\t{sh.kind.name}\t{roleText}\t{anchorText}\t{slotsText (some sh.slots)}\t{boolText sh.closed}\n"

def smallBeats : List (List (Option PC)) :=
  [] :: listsUpTo [none, some (pcOf 0), some (pcOf 7)] 8

/-- The `i`-th longer sequence of beats: a loop of 2 to 5 chords of 1 to 4 beats played two or three
    times, then a chord begun. One chord in six is a beat longer or shorter than written, one beat in
    sixteen has no chord. -/
def drawnBeats (i : Nat) : List (Option PC) :=
  let (n, s) := draw (i * 104729 + 7) 4
  let (loop, s) := (List.range (n + 2)).foldl (fun (acc : Chords × Nat) _ =>
    let (r, s) := draw acc.2 12
    let (b, s) := draw s 4
    (acc.1 ++ [(pcOf r, b + 1)], s)) ([], s)
  let (times, s) := draw s 2
  let played := (List.replicate (times + 2) loop).flatten
  let (beats, s) := played.foldl (fun (acc : List (Option PC) × Nat) (c : PC × Nat) =>
    let (change, s) := draw acc.2 6
    let length := if change == 0 then c.2 + 1 else if change == 1 && c.2 > 1 then c.2 - 1 else c.2
    (List.range length).foldl (fun (acc : List (Option PC) × Nat) _ =>
      let (silent, s) := draw acc.2 16
      (acc.1 ++ [if silent == 0 then none else some c.1], s)) (acc.1, s)) ([], s)
  let (last, s) := draw s 12
  let (held, _) := draw s 3
  beats ++ List.replicate held (some (pcOf last))

def beatLists : List (List (Option PC)) := smallBeats ++ (List.range 4000).map drawnBeats

def beatsText (roots : List (Option PC)) : String :=
  " ".intercalate (roots.map fun | none => "-" | some r => toString r)

def segmentsText (segs : List Segment) : String :=
  " ".intercalate (segs.map fun (r, s, b) => s!"{r}:{s}:{b}")

def countText : Option Nat → String
  | none => "none"
  | some n => toString n

def segmentsTable : String := String.join <| beatLists.map fun roots =>
  s!"{beatsText roots}\t{segmentsText (segments roots)}\t{segmentsText (segments roots 5)}\n"

def repeatingTable : String := String.join <| beatLists.map fun roots =>
  let segs := segments roots
  s!"{beatsText roots}\t{countText (repeating segs)}\t{countText (repeating segs [4, 2, 3])}\n"

/-! ## Stretches of no chord -/

def stretchesText (l : Stretches) : String :=
  " ".intercalate (l.map fun | (none, b) => s!"-:{b}" | (some r, b) => s!"{r}:{b}")

/-- Every list of 1 to 4 stretches over no chord, C, F and G and 0, 1, 2 or 4 beats, and none. -/
def smallStretches : List Stretches :=
  [] :: listsUpTo ([none, some (pcOf 0), some (pcOf 5), some (pcOf 7)].flatMap fun r =>
    ([0, 1, 2, 4] : List Nat).map fun b => (r, b)) 4

/-- The `i`-th longer list: 2 to 8 stretches of 0 to 8 beats, one in four with no chord. -/
def drawnStretches (i : Nat) : Stretches :=
  let (n, s) := draw (i * 6151 + 3) 7
  ((List.range (n + 2)).foldl (fun (acc : Stretches × Nat) _ =>
    let (silent, s) := draw acc.2 4
    let (r, s) := draw s 12
    let (b, s) := draw s 9
    (acc.1 ++ [(if silent == 0 then none else some (pcOf r), b)], s)) ([], s)).1

def heldTable : String := String.join <| (smallStretches ++ (List.range 4000).map drawnStretches).map fun l =>
  let head := s!"{stretchesText l}\t{chordsText (heldChords l)}"
  match shapeHeld l with
  | none => s!"{head}\tnone\t\t\t\t\t\n"
  | some sh =>
    let roleText := ",".intercalate (sh.roles.map Role.name)
    let anchorText := ",".intercalate (sh.anchors.map toString)
    s!"{head}\t{sh.kind.family}\t{sh.kind.name}\t{roleText}\t{anchorText}\t{slotsText (some sh.slots)}\t{boolText sh.closed}\n"

/-! ## Chord kinds, the chords of a key, degrees -/

def triadsTable : String := String.join <| (List.range 4096).map fun mask =>
  s!"{pcsText (maskNotes mask)}\t{optionText Kind.name (triad (maskNotes mask))}\n"

def keysTable : String :=
  s!"major\t{" ".intercalate ((keyChords false).map chordText)}\n" ++
  s!"minor\t{" ".intercalate ((keyChords true).map chordText)}\n" ++
  s!"harmonic minor\t{pcsText harmonicMinor}\n" ++
  s!"seven-note scales\t{";".intercalate (sevenNoteScales.map fun (n, s) => n ++ ":" ++ pcsText s)}\n" ++
  s!"other scales\t{";".intercalate (otherSizeScales.map fun (n, s) => n ++ ":" ++ pcsText s)}\n"

/-- Every scale of the program in a minor and a major key: the scale shown, the notes added beside
    it with their roles (`shown`, `addedRole`), `note:role`, and the form they lean towards (`leans`,
    `-` for none). -/
def shownTable : String := String.join <|
  (sevenNoteScales ++ otherSizeScales).flatMap fun (n, s) => [true, false].map fun minor =>
    let (scale, added) := shown minor n s
    s!"{n}\t{boolText minor}\t{pcsText scale}\t{",".intercalate (added.map fun d => s!"{d}:{addedRole d}")}\t{(leans added).getD "-"}\n"

/-- Every set of notes that holds its tonic (C), and the triads it lists (`scaleTriads`), `root:kind`. -/
def scaleTriadsTable : String := String.join <|
  ((List.range 4096).filter fun mask => mask % 2 == 1).map fun mask =>
    let scale := maskNotes mask
    s!"{pcsText scale}\t{" ".intercalate ((Symmetric.scaleTriads scale).map fun (r, k) => s!"{r}:{k.name}")}\n"

def accidentalText (a : Int) : String := if a < 0 then "♭" else if a > 0 then "♯" else ""

def romanText (n : Nat) : String :=
  match n with
  | 1 => "I" | 2 => "II" | 3 => "III" | 4 => "IV" | 5 => "V" | 6 => "VI" | _ => "VII"

/-- One sign per half step: "♭♭" for −2, "♯" for 1. -/
def signsText (a : Int) : String :=
  String.join (List.replicate a.natAbs (if a < 0 then "♭" else "♯"))

def degreesTable : String := String.join <| (List.range 4096).map fun mask =>
  let scale := maskNotes mask
  let names := allPCs.map (degreeIn scale)
  s!"{pcsText scale}\t{",".intercalate (names.map fun (a, n) => signsText a ++ toString n)}\t{",".intercalate (names.map fun (a, n) => signsText a ++ romanText n)}\n"

def noteNameText (n : NoteName) : String := s!"{"CDEFGAB".toList.getD n.1 '?'}{accidentalText n.2}"

/-- Every note on every letter above every base name (a letter with ♭, none or ♯), degrees 1 to 7. -/
def lettersTable : String := String.join <|
  allPCs.flatMap fun p => (List.range 7).flatMap fun l => ([-1, 0, 1] : List Int).flatMap fun a =>
    (List.range 7).map fun k =>
      s!"{p}\t{noteNameText (l, a)}\t{k + 1}\t{optionText noteNameText (letterName p (l, a) (k + 1))}\n"

/-- Every scale of seven notes that holds its tonic, on every tonic named with sharps and with flats:
    for each of the 12 notes above the tonic, its name on its step's letter, `-` for no step, `x` where
    the letter rule gives none. -/
def spellingTable : String := String.join <|
  allPCs.flatMap fun t => [("sharp", sharpName t), ("flat", flatName t)].flatMap fun (way, name) =>
    ((List.range 4096).filter fun mask => mask % 2 == 1 && (maskNotes mask).length == 7).map fun mask =>
      let scale := maskNotes mask
      let names := allPCs.map fun d => match stepOf scale d with
        | none => "-"
        | some _ => optionText noteNameText (spellOnStep scale t name d) |>.replace "none" "x"
      s!"{t}\t{way}\t{pcsText scale}\t{",".intercalate names}\n"

/-- Every set of notes that holds its tonic and has not seven notes, on every tonic named with sharps and
    with flats: for each of the 12 notes above the tonic, its name on its degree's letter, `-` for a note
    outside the scale, `x` where the letter rule gives none. -/
def otherSpellingTable : String := String.join <|
  allPCs.flatMap fun t => [("sharp", sharpName t), ("flat", flatName t)].flatMap fun (way, name) =>
    ((List.range 4096).filter fun mask => mask % 2 == 1 && (maskNotes mask).length != 7).map fun mask =>
      let scale := maskNotes mask
      let names := allPCs.map fun d =>
        if scale.contains d then optionText noteNameText (spellOnDegree scale t name d) |>.replace "none" "x" else "-"
      s!"{t}\t{way}\t{pcsText scale}\t{",".intercalate names}\n"

/-! ## The pads -/

def stepText : Option Pads.Step → String
  | none => "none"
  | some (a, b) => s!"{a},{b}"

/-- The patch of pads from -6 to 6 steps each way. -/
def padsTable : String :=
  let r := (List.range 13).map fun (i : Nat) => Int.ofNat i - 6
  String.join <| r.flatMap fun a => r.map fun b =>
    s!"{a}\t{b}\t{Pads.exquisPad a b}\t{Pads.tonnetzPad a b}\n"

def nearestTable : String := String.join <|
  [("exquis", (3 : Int)), ("tonnetz", -3)].flatMap fun (name, ul) => (List.range 12).map fun (d : Nat) =>
    s!"{name}\t{d}\t{stepText (Pads.nearestPad 4 ul d)}\t{stepText (Pads.nearestCopy 4 ul d)}\n"

/-- The device's 61 pads, pad 0 to pad 60: each pad, where it is seen turned and counter-turned, and its
    note under each setting (as `hearsight/pads.py` orders them: Exquis, tilted Tonnetz, untilted
    Tonnetz, counter-tilted Tonnetz, tilted Exquis, 4th-across Tonnetz, most chromatic, counter-tilted
    Exquis). -/
def windowTable : String := String.join <| (List.range 61).zip Pads.window |>.map fun (n, p) =>
  let notes := [(4, 3), (7, 4), (4, -3), (-3, -7), (1, 4), (5, -4), (6, 5), (3, -1)].map fun (ur, ul) =>
    toString (Pads.padNote ur ul p.1 p.2)
  s!"{n}\t{p.1},{p.2}\t{(Pads.turn p).1},{(Pads.turn p).2}\t{(Pads.unturn p).1},{(Pads.unturn p).2}\t{"\t".intercalate notes}\n"

/-- Each setting's room, in `hearsight/pads.py`'s order: its steps and turns, then for right, up-right and
    up-left the step a pad makes and the longest line of pads (`step:pads`). -/
def roomTable : String := String.join <|
  [((4 : Int), (3 : Int), (0 : Int)), (7, 4, 1), (4, -3, 0), (-3, -7, -1), (1, 4, 1), (5, -4, 1), (6, 5, 0), (3, -1, -1)].map
    fun (ur, ul, t) => s!"{ur}\t{ul}\t{t}\t{"\t".intercalate ((Pads.room ur ul t).map fun (s, n) => s!"{s}:{n}")}\n"

/-- Each setting's strips, in the same order: for right, up-right and up-left the step a pad makes and
    the most triangles in a row along it (`step:triangles`). -/
def stripsTable : String := String.join <|
  [((4 : Int), (3 : Int), (0 : Int)), (7, 4, 1), (4, -3, 0), (-3, -7, -1), (1, 4, 1), (5, -4, 1), (6, 5, 0), (3, -1, -1)].map
    fun (ur, ul, t) => s!"{ur}\t{ul}\t{t}\t{"\t".intercalate ((Pads.strips ur ul t).map fun (s, n) => s!"{s}:{n}")}\n"

/-- After how many steps of k the same note comes back, on clocks of 12, 19, 24 and 31 notes, k from −30 to 30. -/
def comesBackTable : String := String.join <| [12, 19, 24, 31].flatMap fun (n : Nat) =>
  (List.range 61).map fun (i : Nat) => let k := (i : Int) - 30; s!"{n}\t{k}\t{Clock.comesBack n k}\n"

/-! ## Chords left waiting -/

def waitChordText (c : Waiting.Chord) : String :=
  s!"{c.place}:{c.family.name}:{if c.seventh == .none then "-" else c.seventh.name}"

def waitRuleText (r : Option Waiting.Move) : String := (r.map Waiting.Move.name).getD "-"

/-- The eight kinds of chord the waiting rules read. -/
def waitKinds : List (Waiting.Family × Waiting.Seventh) :=
  [(.maj, .none), (.maj, .dom), (.maj, .maj7), (.min, .none), (.min, .m7), (.dim, .none), (.dim, .half), (.dim, .dim7)]

/-- The later chord's kinds: the rules read its family, whether it has a seventh, and whether that seventh is a
    dominant's or a major seventh (the jazz moves). -/
def waitLaterKinds : List (Waiting.Family × Waiting.Seventh) := [(.maj, .none), (.maj, .dom), (.maj, .maj7), (.min, .none), (.dim, .none)]

/-- A pool of nine chords on C: I, ii⁷, IV, V⁷, vi, viiø⁷, ♭VII, ♭VI, ♭II⁷. -/
def waitPool : List Waiting.Chord :=
  [⟨0, .maj, .none⟩, ⟨2, .min, .m7⟩, ⟨-1, .maj, .none⟩, ⟨1, .maj, .dom⟩, ⟨3, .min, .none⟩, ⟨5, .dim, .half⟩,
   ⟨-2, .maj, .none⟩, ⟨-4, .maj, .none⟩, ⟨-5, .maj, .dom⟩]

def waitPlaces : List Int := (List.range 15).map fun (i : Nat) => (i : Int) - 7

def waitDepTable : String := String.join <| Waiting.clocks.flatMap fun cl => Waiting.modes.flatMap fun m =>
  let k : Waiting.Key := ⟨0, m⟩
  waitPlaces.flatMap fun py => waitKinds.flatMap fun (fy, sy) => waitPlaces.flatMap fun px => waitLaterKinds.map fun (fx, sx) =>
    let y : Waiting.Chord := ⟨py, fy, sy⟩
    let x : Waiting.Chord := ⟨px, fx, sx⟩
    s!"{cl.n}\t{cl.g}\t{m.name}\t{waitChordText y}\t{waitChordText x}\t{waitRuleText (Waiting.dep cl y x k false)}\t{waitRuleText (Waiting.dep cl y x k true)}\t{(Waiting.ending cl y x k).getD "-"}\n"

def waitPilesText (cl : Waiting.Clock) (k : Waiting.Key) (pop : Bool) (cs : List Waiting.Chord) : String :=
  let ps := Waiting.piles cl k pop cs
  s!"{"/".intercalate (ps.map fun p => " ".intercalate (p.map waitChordText))}\t{",".intercalate (ps.map fun p => toString (Waiting.waiting cl k p))}"

def waitPileTable : String := String.join <| Waiting.clocks.flatMap fun cl =>
  ([(⟨0, .major⟩ : Waiting.Key), ⟨3, .minor⟩]).flatMap fun k =>
  waitPool.flatMap fun a => waitPool.flatMap fun b => waitPool.flatMap fun c => waitPool.map fun d =>
    let cs := [a, b, c, d]
    s!"{cl.n}\t{k.tonic}\t{k.mode.name}\t{" ".intercalate (cs.map waitChordText)}\t{waitPilesText cl k false cs}\t{waitPilesText cl k true cs}\n"

def waitRingText (cl : Waiting.Clock) (pop : Bool) (loop : List Waiting.Chord) : String :=
  let (k, s) := Waiting.home cl pop 0 loop
  s!"{",".intercalate ((Waiting.ring cl k pop loop).map waitRuleText)}\t{k.tonic}\t{k.mode.name}\t{s}"

def waitRingTable : String := String.join <| Waiting.clocks.flatMap fun cl =>
  waitPool.flatMap fun a => waitPool.flatMap fun b => waitPool.map fun c =>
    let loop := [a, b, c]
    s!"{cl.n}\t{" ".intercalate (loop.map waitChordText)}\t{waitRingText cl false loop}\t{waitRingText cl true loop}\n"

def waitNamesTable : String := String.join <| (List.range 43).map fun (i : Nat) =>
  let p := (i : Int) - 21
  s!"{p}\t{Waiting.name p}\n"

/-- The four measures and the Tonnetz test of every layout with |p| + |q| ≤ 20. -/
def bestTable : String := String.join <| BestLayout.near.map fun (p, q) =>
  s!"{p}\t{q}\t{Pads.span p q}\t{Pads.distinct p q}\t{BestLayout.complete p q}\t{BestLayout.hand 12 p q}\t{boolText (BestLayout.isTonnetz p q)}\n"

/-- The five symmetric scales: name, chord, moves, notes above the home note. -/
def symmetricTable : String := String.join <| Symmetric.named.map fun (name, s) =>
  s!"{name}	{pcsText s.chord}	{pcsText s.moves}	{pcsText s.notes}
"

/-! ## Chord moves -/

def moveChordText (c : Moves.MoveChord) : String :=
  s!"{c.root}:{c.quality.name}:{optionText toString c.bass |>.replace "none" "-"}"

def moveChordsText (cs : List Moves.MoveChord) : String := " ".intercalate (cs.map moveChordText)

/-- The catalogue, a move a row: its place, id, group, name, Japanese name, sentence, exact, points, and its
    chords at the three levels. -/
def movesTable : String := String.join <| (List.range Moves.catalogue.length).zip Moves.catalogue |>.map fun (i, m) =>
  let pointText := ",".intercalate (m.points.map fun p => s!"{p.junction}:{p.start}:{p.stop}")
  s!"{i}\t{m.id}\t{m.group}\t{m.name}\t{m.jp}\t{m.say}\t{boolText m.exact}\t{pointText}\t{moveChordsText m.tri}\t{moveChordsText m.sev}\t{moveChordsText m.col}\n"

/-- The minor forms (`Moves.minorForms`), a row each as `movesTable` writes the catalogue's, written up from the
    minor home. -/
def minorFormsTable : String := String.join <| (List.range Moves.minorForms.length).zip Moves.minorForms |>.map fun (i, m) =>
  let pointText := ",".intercalate (m.points.map fun p => s!"{p.junction}:{p.start}:{p.stop}")
  s!"{i}\t{m.id}\t{m.group}\t{m.name}\t{m.jp}\t{m.say}\t{boolText m.exact}\t{pointText}\t{moveChordsText m.tri}\t{moveChordsText m.sev}\t{moveChordsText m.col}\n"

def familyText : Option Moves.Family → String := optionText Moves.Family.name

/-- Each quality of the catalogue: its name, its notes above the root, its family. -/
def qualitiesTable : String := String.join <| Moves.Quality.all.map fun q =>
  s!"{q.name}\t{pcsText q.tones}\t{familyText (Moves.family q.tones)}\n"

/-- `family` on the 4,096 sets of notes above a root. -/
def familiesTable : String := String.join <| (List.range 4096).map fun mask =>
  s!"{pcsText (maskNotes mask)}\t{familyText (Moves.family (maskNotes mask))}\n"

/-- Per move and level: the root moves (distance:strong), whether each point holds, the families of the chords,
    the strong and weak counts. -/
def moveRootsTable : String := String.join <| Moves.catalogue.flatMap fun m => Moves.levels.map fun l =>
  let rootText := ",".intercalate ((Moves.rootMoves m l).map fun (d, s) => s!"{d}:{boolText s}")
  let holdText := ",".intercalate (m.points.map fun p => boolText (Moves.pointHolds m l p))
  let familyList := ",".intercalate ((m.at l).map fun c => familyText (Moves.family c.quality.tones))
  let (s, w) := Moves.strongWeak m l
  s!"{m.id}\t{l.name}\t{rootText}\t{holdText}\t{familyList}\t{s}:{w}\n"

def foundText (f : List (String × Nat × Nat)) : String := " ".intercalate (f.map fun (id, s, n) => s!"{id}:{s}:{n}")

/-- Per move and level: the moves found in its own chords (`find`), id:start:length. -/
def movesFoundTable : String := String.join <| Moves.catalogue.flatMap fun m => Moves.levels.map fun l =>
  s!"{m.id}\t{l.name}\t{foundText (Moves.find (Moves.chartOf (m.at l)))}\n"

/-- Every chord of the catalogue, at every level. -/
def movePool : List Moves.Seen :=
  Moves.catalogue.flatMap fun m => Moves.levels.flatMap fun l => Moves.chartOf (m.at l)

/-- The `i`-th drawn list: one to four parts, each a move's chords at a level or one chord of the pool, its first
    chord held twice one time in four. -/
def drawnMoves (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 7907 + 11) 4
  ((List.range (n + 1)).foldl (fun (acc : List Moves.Seen × Nat) _ =>
    let (kind, s) := draw acc.2 3
    let (j, s) := draw s (if kind == 0 then movePool.length else Moves.catalogue.length)
    let (lv, s) := draw s 3
    let (held, s) := draw s 4
    let part := if kind == 0 then [movePool.getD j (0, [], 0)]
      else Moves.chartOf ((Moves.catalogue.getD j Moves.resolution).at (Moves.levels.getD lv .tri))
    (acc.1 ++ (if held == 0 then part.take 1 ++ part else part), s)) ([], s)).1

def seenText (s : Moves.Seen) : String := s!"{s.1}:{pcsText s.2.1}:{s.2.2}"

/-- `find` on 2,000 drawn lists: the chords (root:notes above it:bass), the moves found. -/
def movesDrawnTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnMoves i
  s!"{" ".intercalate (cs.map seenText)}\t{foundText (Moves.find cs)}\n"

/-- A chord of a move written as a chart may write it, for the reading rules: a dominant on r (no bass) kept (0),
    as F/G, Dm7/G, Dm7♭5/G on r (1 to 3, rule 2), as E°, E°7 on r (4, 5, rule 3), held with its ♭9 (6, rule 1) or
    as a 7sus4 (7); a minor chord held with its 9th (6). -/
def variant (c : Moves.Seen) (v : Nat) : List Moves.Seen :=
  let (r, t, b) := c
  if Moves.family t == some .dominant && b == r then
    match v with
    | 1 => [(r - 2, Moves.Quality.maj.tones, r)]
    | 2 => [(r - 5, Moves.Quality.m7.tones, r)]
    | 3 => [(r - 5, Moves.Quality.m7b5.tones, r)]
    | 4 => [(r + 4, Moves.Quality.dim.tones, r + 4)]
    | 5 => [(r + 4, Moves.Quality.dim7.tones, r + 4)]
    | 6 => [c, (r, Moves.Quality.dom7b9.tones, r)]
    | 7 => [(r, Moves.Quality.dom7sus4.tones, r)]
    | _ => [c]
  else if Moves.family t == some .minor && v == 6 then [c, (r, Moves.Quality.m9.tones, b)]
  else [c]

/-- The `i`-th list drawn for the reading rules: one to four parts, each a move's chords at a level with each chord
    written by a drawn `variant`, or one chord of the pool. -/
def drawnReadings (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 6113 + 5) 4
  ((List.range (n + 1)).foldl (fun (acc : List Moves.Seen × Nat) _ =>
    let (kind, s) := draw acc.2 4
    let (j, s) := draw s (if kind == 0 then movePool.length else Moves.catalogue.length)
    let (lv, s) := draw s 3
    if kind == 0 then (acc.1 ++ [movePool.getD j (0, [], 0)], s)
    else
      let chords := Moves.chartOf ((Moves.catalogue.getD j Moves.resolution).at (Moves.levels.getD lv .tri))
      chords.foldl (fun (acc2 : List Moves.Seen × Nat) c =>
        let (v, s) := draw acc2.2 10
        (acc2.1 ++ variant c v, s)) (acc.1, s)) ([], s)).1

/-- `find` on 2,000 lists drawn for the reading rules: the chords (root:notes above it:bass), the moves found. -/
def movesReadTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnReadings i
  s!"{" ".intercalate (cs.map seenText)}\t{foundText (Moves.find cs)}\n"

/-- The `i`-th list drawn for a minor key: one to four parts, each a move's chords at a level, the catalogue's or a
    minor form's written up from the major home (`minorChartOf`), each chord written by a drawn `variant`, or one
    chord of the pool. -/
def drawnMinor (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 4441 + 3) 4
  ((List.range (n + 1)).foldl (fun (acc : List Moves.Seen × Nat) _ =>
    let (kind, s) := draw acc.2 4
    let (j, s) := draw s (if kind == 0 then movePool.length
      else if kind == 1 then Moves.minorForms.length else Moves.catalogue.length)
    let (lv, s) := draw s 3
    let l := Moves.levels.getD lv .tri
    if kind == 0 then (acc.1 ++ [movePool.getD j (0, [], 0)], s)
    else
      let chords := if kind == 1 then Moves.minorChartOf (Moves.minorForms.getD j Moves.minorResolution) l
        else Moves.chartOf ((Moves.catalogue.getD j Moves.resolution).at l)
      chords.foldl (fun (acc2 : List Moves.Seen × Nat) c =>
        let (v, s) := draw acc2.2 10
        (acc2.1 ++ variant c v, s)) (acc.1, s)) ([], s)).1

/-- `findKey true` on 2,000 lists drawn for a minor key: the chords (root:notes above it:bass), every move found,
    the minor forms found (`findMinor`). -/
def movesMinorTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnMinor i
  s!"{" ".intercalate (cs.map seenText)}\t{foundText (Moves.findKey true cs)}\t{foundText (Moves.findMinor cs)}\n"

/-- The steps a drawn bass takes (12-note octave): mostly a half or a whole step up or down, now and then the same
    note or a leap. -/
def bassSteps : List PC := [1, 2, 11, 10, 1, 11, 0, 5, 7, 3]

/-- The `i`-th list drawn for bass runs: 2 to 8 chords, each bass the one before moved by the step before (one time
    in two) or by a step drawn from `bassSteps`, each chord of a quality of the catalogue on its bass or a third or a
    fifth below it, held twice one time in six. -/
def drawnBass (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 5003 + 7) 7
  let (b0, s) := draw s 12
  let start : List Moves.Seen × PC × PC × Nat := ([], pcOf b0, 1, s)
  ((List.range (n + 2)).foldl (fun (acc : List Moves.Seen × PC × PC × Nat) _ =>
    let (cs, b, step, s) := acc
    let (keep, s) := draw s 2
    let (j, s) := draw s bassSteps.length
    let step := if keep == 0 then step else bassSteps.getD j 0
    let b := if cs.isEmpty then b else b + step
    let (q, s) := draw s Moves.Quality.all.length
    let (r, s) := draw s 3
    let (held, s) := draw s 6
    let c : Moves.Seen := (b - ([0, 4, 7] : List PC).getD r 0, (Moves.Quality.all.getD q .maj).tones, b)
    (cs ++ (if held == 0 then [c, c] else [c]), b, step, s)) start).1

/-- `bassRuns` on 2,000 drawn lists: the chords (root:notes above it:bass), the runs (first chord:chords:down). -/
def bassRunsTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnBass i
  s!"{" ".intercalate (cs.map seenText)}	{" ".intercalate ((Moves.bassRuns cs).map fun (k, n, d) => s!"{k}:{n}:{boolText d}")}
"

/-- Tendency tones as the tables write them: `kind:note:outcome:goes to` (`-` for none), `;` between two. -/
def tendenciesText (ts : List Moves.Tendency) : String :=
  ";".intercalate (ts.map fun t => s!"{t.kind.name}:{t.note}:{t.outcome.name}:{optionText toString t.goesTo |>.replace "none" "-"}")

/-- `tendencies` on every pair of chords of every quality (`Quality.every`), the first in root position, the second a
    distance d above it, its bass its root or the note a half step under it: the first chord's quality, d, the
    second's quality, the bass's distance below the second root (0 or 1), the tendency tones. -/
def tendenciesTable : String := String.join <| Moves.Quality.every.flatMap fun qa => allPCs.flatMap fun d =>
  Moves.Quality.every.flatMap fun qb => ([0, 1] : List Nat).map fun under =>
    let b : Moves.Seen := (d, qb.tones, d - pcOf under)
    s!"{qa.name}	{d}	{qb.name}	{under}	{tendenciesText (Moves.tendencies (0, qa.tones, 0) b)}
"

/-- `tendenciesByJunction` on the 2,000 lists drawn for the reading rules (`drawnReadings`): the chords, then each
    junction's tendency tones, ` | ` between two junctions. -/
def tendencyJunctionsTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnReadings i
  s!"{" ".intercalate (cs.map seenText)}	{" | ".intercalate ((Moves.tendenciesByJunction cs).map tendenciesText)}
"

/-- Each chord's applied kind as the tables write it (`-` for a chord left), `,` between two. -/
def appliedText (ks : List (Option Moves.AppliedKind)) : String :=
  ",".intercalate (ks.map fun k => match k with
    | none => "-"
    | some k => k.name)

/-- The basses a chord of quality q is drawn on, up from its root: its root, and for rule 2 the note a whole step
    above (a major chord: C/D) or a fourth above (a minor seventh or half-diminished chord: Cm7/F). -/
def ruleTwoBasses (q : Moves.Quality) : List PC :=
  if q == .maj || q == .m7 || q == .m7b5 then [0, 2, 5] else [0]

/-- `applied` and `appliedLoop` on two chords: the first of every quality on 0 (a major chord on every root, for the
    triad's rule), the second of every quality at each root move, each on the basses of `ruleTwoBasses`. -/
def appliedTable : String := String.join <| Moves.Quality.every.flatMap fun qa =>
  (if qa == .maj then allPCs else [0]).flatMap fun ra => (ruleTwoBasses qa).flatMap fun ba =>
  allPCs.flatMap fun d => Moves.Quality.every.flatMap fun qb => (ruleTwoBasses qb).map fun bb =>
    let cs : List Moves.Seen := [(ra, qa.tones, ra + ba), (ra + d, qb.tones, ra + d + bb)]
    s!"{qa.name}	{ra}	{ba}	{d}	{qb.name}	{bb}	{appliedText (Moves.applied cs)}	{appliedText (Moves.appliedLoop cs)}
"

/-- A shape of `appliedShapes` before the chord t, its chords in root position. -/
def shapeBefore (t : Moves.Seen) (sh : List (PC × Moves.Quality)) : List Moves.Seen :=
  sh.map fun (d, q) => (t.1 + d, q.tones, t.1 + d)

/-- A chord of a shape written as a chart may write it: `variant`, or a dominant as a plain major triad (9). -/
def appliedVariant (c : Moves.Seen) (v : Nat) : List Moves.Seen :=
  if v == 9 && Moves.family c.2.1 == some .dominant && c.2.2 == c.1 then [(c.1, Moves.Quality.maj.tones, c.1)]
  else variant c v

/-- The `i`-th list drawn for applied chords: one to three parts, each a chord of the pool with a shape of
    `appliedShapes` before it, or none, and a second shape before the first one's first chord, or none (one time in
    ten each), each chord of a shape written by a drawn `appliedVariant`. -/
def drawnApplied (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 3989 + 13) 3
  ((List.range (n + 1)).foldl (fun (acc : List Moves.Seen × Nat) _ =>
    let (j, s) := draw acc.2 movePool.length
    let (k, s) := draw s (Moves.appliedShapes.length + 1)
    let (k2, s) := draw s (Moves.appliedShapes.length + 1)
    let t := movePool.getD j (0, [], 0)
    let one := shapeBefore t (Moves.appliedShapes.getD k ([], [])).1
    let two := match one with
      | [] => []
      | f :: _ => shapeBefore f (Moves.appliedShapes.getD k2 ([], [])).1
    let (front, s) := (two ++ one).foldl (fun (acc2 : List Moves.Seen × Nat) c =>
      let (v, s) := draw acc2.2 10
      (acc2.1 ++ appliedVariant c v, s)) ([], s)
    (acc.1 ++ front ++ [t], s)) ([], s)).1

/-- `applied` and `appliedLoop` on the 2,000 lists drawn for the reading rules (`drawnReadings`), then on 2,000 lists
    drawn for applied chords (`drawnApplied`): the chords, the kinds without and with the loop. -/
def appliedChartsTable : String := String.join <|
  ((List.range 2000).map drawnReadings ++ (List.range 2000).map drawnApplied).map fun cs =>
    s!"{" ".intercalate (cs.map seenText)}	{appliedText (Moves.applied cs)}	{appliedText (Moves.appliedLoop cs)}
"

/-- Each chord's kind and the index of its target (the distance added, round the end in a loop), `-` for a chord
    left, `,` between two. -/
def acrossText (ks : List Moves.Target) : String :=
  ",".intercalate (((List.range ks.length).zip ks).map fun (i, t) => match t with
    | none => "-"
    | some (k, d) => s!"{k.name}:{(i + d) % ks.length}")

/-- The shapes a list drawn for `appliedAcross` puts before a chord: those of `appliedShapes`, then `acrossShapes`. -/
def acrossDrawShapes : List (List (PC × Moves.Quality)) :=
  Moves.appliedShapes.map (·.1) ++ Moves.acrossShapes.map (·.1)

/-- The `i`-th list drawn for `appliedAcross`: as `drawnApplied`, the shapes taken from `acrossDrawShapes`. -/
def drawnAcross (i : Nat) : List Moves.Seen :=
  let (n, s) := draw (i * 7919 + 29) 3
  ((List.range (n + 1)).foldl (fun (acc : List Moves.Seen × Nat) _ =>
    let (j, s) := draw acc.2 movePool.length
    let (k, s) := draw s (acrossDrawShapes.length + 1)
    let (k2, s) := draw s (acrossDrawShapes.length + 1)
    let t := movePool.getD j (0, [], 0)
    let one := shapeBefore t (acrossDrawShapes.getD k [])
    let two := match one with
      | [] => []
      | f :: _ => shapeBefore f (acrossDrawShapes.getD k2 [])
    let (front, s) := (two ++ one).foldl (fun (acc2 : List Moves.Seen × Nat) c =>
      let (v, s) := draw acc2.2 10
      (acc2.1 ++ appliedVariant c v, s)) ([], s)
    (acc.1 ++ front ++ [t], s)) ([], s)).1

/-- `appliedAcross`, `appliedAcrossLoop`, `appliedAcrossIn true` and `appliedAcrossLoopIn true` on the 2,000 lists
    drawn for the reading rules, for applied chords and for a minor key, then on 2,000 lists of `drawnAcross`. -/
def acrossTable : String := String.join <|
  ((List.range 2000).map drawnReadings ++ (List.range 2000).map drawnApplied ++ (List.range 2000).map drawnMinor ++
    (List.range 2000).map drawnAcross).map fun cs =>
    s!"{" ".intercalate (cs.map seenText)}	{acrossText (Moves.appliedAcross cs)}	{acrossText (Moves.appliedAcrossLoop cs)}	{acrossText (Moves.appliedAcrossIn true cs)}	{acrossText (Moves.appliedAcrossLoopIn true cs)}
"

/-! ## Variations -/

/-- Options as the tables write them: `rule@place:chords given`, `; ` between two. -/
def varOptionsText (os : List Variations.VarOption) : String :=
  "; ".intercalate (os.map fun o => s!"{o.rule.id}@{o.place}:{moveChordsText o.gives}")

/-- The second chords of variations.tsv's pairs: these qualities, in root position. -/
def varSeconds : List Moves.Quality := [.maj, .min, .dom7, .maj7, .m7, .dim, .sus4, .m9]

/-- The first chords of variations.tsv's pairs: every quality on every root, in root position, and the major, minor
    seventh and dominant seventh chords over their third. -/
def varFirsts : List Moves.MoveChord :=
  Moves.Quality.every.flatMap (fun q => allPCs.map fun r => ⟨r, q, none⟩) ++
    [Moves.Quality.maj, .m7, .dom7].flatMap fun q => allPCs.map fun r => ⟨r, q, some (r + q.tones.getD 1 0)⟩

/-- `varOptions` on two chords (`varFirsts`, then a chord of `varSeconds` at each root move): the chords, the options in a
    major key as a line, the options in a minor key as a loop. -/
def variationsTable : String := String.join <| varFirsts.flatMap fun a => allPCs.flatMap fun d =>
  varSeconds.map fun q =>
    let cs : List Moves.MoveChord := [a, ⟨a.root + d, q, none⟩]
    s!"{moveChordsText cs}	{varOptionsText (Variations.varOptions false false cs)}	{varOptionsText (Variations.varOptions true true cs)}
"

/-- A move's chords at a level, written up from the major home: a minor form's moved by the minor home. -/
def minorMoveChords (m : Moves.Move) (l : Moves.Level) : List Moves.MoveChord :=
  (m.at l).map fun c => { c with root := c.root + Moves.minorHome, bass := c.bass.map (· + Moves.minorHome) }

/-- The `i`-th chart drawn for the variations: one to three parts, each a move's chords at a level (the catalogue's, or a
    minor form's written up from the major home) or one chord of any quality on any root, over one of its notes one time
    in four; then whether the key is minor and whether the chart is a loop. -/
def drawnVariation (i : Nat) : List Moves.MoveChord × Bool × Bool :=
  let (n, s) := draw (i * 6007 + 17) 3
  let (cs, s) := (List.range (n + 1)).foldl (fun (acc : List Moves.MoveChord × Nat) _ =>
    let (kind, s) := draw acc.2 4
    let (j, s) := draw s (if kind == 0 then 12 else if kind == 1 then Moves.minorForms.length else Moves.catalogue.length)
    let (lv, s) := draw s (if kind == 0 then Moves.Quality.every.length else 3)
    let (b, s) := draw s 4
    let (t, s) := draw s 3
    let l := Moves.levels.getD lv .tri
    let part : List Moves.MoveChord := if kind == 0 then
        let q := Moves.Quality.every.getD lv .maj
        [⟨pcOf j, q, if b == 0 then some (pcOf j + q.tones.getD t 0) else none⟩]
      else if kind == 1 then minorMoveChords (Moves.minorForms.getD j Moves.minorResolution) l
      else (Moves.catalogue.getD j Moves.resolution).at l
    (acc.1 ++ part, s)) ([], s)
  let (minor, s) := draw s 2
  let (loop, _) := draw s 2
  (cs, minor == 1, loop == 1)

/-- `varOptions` and `varApply` on 2,000 drawn charts: the chords, minor, loop, the options, then for each option the
    chart it gives and the places changed (`chords/places`, ` | ` between two). -/
def variationChartsTable : String := String.join <| (List.range 2000).map fun i =>
  let (cs, minor, loop) := drawnVariation i
  let os := Variations.varOptions minor loop cs
  let applied := " | ".intercalate (os.map fun o =>
    let (new, changed) := Variations.varApply cs o
    s!"{moveChordsText new}/{",".intercalate (changed.map toString)}")
  s!"{moveChordsText cs}	{boolText minor}	{boolText loop}	{varOptionsText os}	{applied}
"

/-- A ladder as ladder.tsv writes it: each rung's chart and places, `chords/places`, ` | ` between two. -/
def ladderText (rs : List (List Moves.MoveChord × List Nat)) : String :=
  " | ".intercalate (rs.map fun (cs, ch) => s!"{moveChordsText cs}/{",".intercalate (ch.map toString)}")

/-- `ladder` on the 2,000 drawn charts (`drawnVariation`, with their key and loop), then on every pair of major, minor
    and diminished triads in a major and a minor key, as a line and as a loop: the chords, minor, loop, the rungs. -/
def ladderTable : String :=
  let triads : List Moves.MoveChord := [Moves.Quality.maj, .min, .dim].flatMap fun q => allPCs.map fun r => ⟨r, q, none⟩
  let pairs : List (List Moves.MoveChord × Bool × Bool) := triads.flatMap fun a => triads.flatMap fun b =>
    [false, true].flatMap fun minor => [false, true].map fun loop => ([a, b], minor, loop)
  String.join <| ((List.range 2000).map drawnVariation ++ pairs).map fun (cs, minor, loop) =>
    s!"{moveChordsText cs}	{boolText minor}	{boolText loop}	{ladderText (Variations.ladder minor loop cs)}
"

/-- `appliedIn true` and `appliedLoopIn true` (the key told minor) on the 2,000 lists drawn for a minor key
    (`drawnMinor`): the chords, the kinds without and with the loop. -/
def appliedMinorTable : String := String.join <| (List.range 2000).map fun i =>
  let cs := drawnMinor i
  s!"{" ".intercalate (cs.map seenText)}	{appliedText (Moves.appliedIn true cs)}	{appliedText (Moves.appliedLoopIn true cs)}
"

/-- Every list of `n` roots taken from `roots`. -/
def rootLists (roots : List PC) : Nat → List (List PC)
  | 0 => [[]]
  | n + 1 => (rootLists roots n).flatMap fun l => roots.map (· :: l)

/-- The positions of each chord of every cycle of 2 to 4 chords over C, E♭, F, G and A, with each of
    them as home: an entry's positions joined by `+`, empty for none. -/
def positionsTable : String := String.join <|
  let roots : List PC := [0, 3, 5, 7, 9]
  ([2, 3, 4].flatMap (rootLists roots)).flatMap fun c => roots.map fun h =>
    s!"{",".intercalate (c.map toString)}\t{h}\t{",".intercalate ((positions c h).map fun ps => "+".intercalate (ps.map Position.name))}\n"

/-- The shuttle's type by the distance up from the home root, from a major and a minor home chord. -/
def shuttlesTable : String := String.join <| allPCs.flatMap fun d => [false, true].map fun minor =>
  s!"{d}\t{boolText minor}\t{match shuttleAt d minor with | some t => t.name | none => "none"}\n"

/-! ## The augmented triads between the cycles (Augmented.lean) -/

/-- A chord of the Cube Dance in a list: a triad as `triadItem`, an augmented triad `low:aug`. -/
def trichordItem : Trichord → String
  | .inl t => triadItem t
  | .inr a => s!"{a.val}:aug"

def opText (o : Op) : String := match o with | .P => "P" | .L => "L" | .R => "R"

/-- S, N and H of each triad. -/
def moreTable : String := String.join <| triads.map fun t =>
  s!"{triadText t}	{triadText (S t)}	{triadText (N t)}	{triadText (H t)}
"

/-- Two chords of the Cube Dance, their half steps, the shortest way between them (`dancePath`). -/
def halfStepsTable : String := String.join <| dance.flatMap fun a => dance.map fun b =>
  s!"{trichordItem a}	{trichordItem b}	{halfSteps a b}	{",".intercalate ((dancePath a b).map trichordItem)}
"

/-- Each augmented triad's region, and each triad's augmented triad. -/
def regionsTable : String := String.join (augs.map fun a =>
  s!"{a.val}	{",".intercalate ((region a).map triadItem)}
") ++
  String.join (triads.map fun t => s!"{triadItem t}	{(regionOf t).val}
")

/-- The ring: each augmented triad in turn from C+, with its P and L cycle. -/
def ringTable : String := String.join <| ring.map fun (a, c) =>
  s!"{a.val}	{",".intercalate (c.map triadItem)}
"

/-- Each chord of the Cube Dance and its neighbours. -/
def danceTable : String := String.join <| dance.map fun c =>
  s!"{trichordItem c}	{",".intercalate ((neighbours c).map trichordItem)}
"

/-- Each word of the guide's tours from each triad: whether it tours, and the triads met. -/
def toursTable : String := String.join <| tourWords.flatMap fun w => triads.map fun t =>
  s!"{",".intercalate (w.map opText)}\t{triadText t}\t{boolText (triadTour w t)}\t{",".intercalate ((tourMet w t).map triadItem)}\n"

/-- A triple as flip,up,down. -/
def uttText (u : UTT 12) : String := s!"{boolText u.flip},{u.up},{u.down}"

/-- The words of `utt.tsv`: the four chains both ways, L R and R L, P as R L R L R L R, and the five tours' words. -/
def uttWords : List (List Op) :=
  [[.L, .P, .R], [.R, .P, .L], [.R, .L, .P], [.P, .L, .R], [.P, .L, .P], [.L, .P, .L], [.L, .R, .P], [.P, .R, .L],
   [.L, .R], [.R, .L], [.R, .L, .R, .L, .R, .L, .R]] ++ tourWords.drop 1

/-- Each move's triple and action, the products of the moves two by two, and the words' triples and orders. -/
def uttTable : String :=
  String.join (UTT.moveTriples.map fun m =>
      s!"move\t{m.1}\t{uttText m.2.1}\t{m.2.1.tau}\t{",".intercalate (triads.map fun t => triadItem (m.2.1.act t))}\n") ++
    String.join (UTT.moveTriples.flatMap fun a => UTT.moveTriples.map fun b =>
      s!"product\t{a.1}\t{b.1}\t{uttText (UTT.mul a.2.1 b.2.1)}\n") ++
    String.join (uttWords.map fun w => s!"word\t{",".intercalate (w.map opText)}\t{uttText (UTT.word w)}\t{UTT.order (UTT.word w)}\n")

/-- Each order of P, L, R from each triad: the note its first two flips keep, the chords it walks. -/
def walksTable : String := String.join <| flipOrders.flatMap fun w => triads.map fun t =>
  s!"{",".intercalate (w.map opText)}	{triadText t}	{keptBy w t}	{",".intercalate ((Op.wordCycle w t).map triadItem)}
"

/-- The mediant grade of each pair of triads ("none"). -/
def mediantsTable : String := String.join <| triads.flatMap fun a => triads.map fun b =>
  s!"{triadText a}	{triadText b}	{match mediantGrade a b with | some g => toString g | none => "none"}
"

/-! ## The chords that share a note (Sharing.lean) -/

/-- R′ of each triad. -/
def rPrimeTable : String := String.join <| triads.map fun t => s!"{triadText t}	{triadText (RPrime t)}
"

/-- A name as the Python writes it: "P", "N", "R′", "LR". -/
def ShareName.text : ShareName → String
  | .flip o => opText o
  | .N => "N"
  | .S => "S"
  | .RPrime => "R′"
  | .two a b => opText a ++ opText b

/-- The twelve triads sharing a note with each triad: triad/kept notes/name. -/
def sharingTable : String := String.join <| triads.map fun t =>
  s!"{triadText t}	{",".intercalate ((sharing t).map fun s =>
    s!"{triadItem s.triad}/{".".intercalate (s.kept.map toString)}/{s.name.text}")}
"

/-! ## H, the far side of the cycle (Pole.lean) -/

/-- For each triad: the triads every note reaches by a half step, the cycle's six notes, the notes opposite
    its own, the octahedron's faces. -/
def poleTable : String := String.join <| triads.map fun t =>
  s!"{triadText t}	{",".intercalate ((allHalfSteps t).map triadItem)}	{",".intercalate ((Symmetric.cycleNotes .P .L t).map toString)}	{",".intercalate ((notes t).map fun x => toString (opposite x t))}	{",".intercalate ((faces t).map trichordItem)}
"

/-! ## The Tonnetz on a torus (Torus.lean) -/

/-- A place as the tables write it: a,b. -/
def placeText (p : Fin 3 × Fin 4) : String := s!"{p.1},{p.2}"

/-- For each place: the note there, the major triad's square, the places of the notes of its major and minor triad. -/
def torusTable : String := String.join <| Torus.places.map fun p =>
  let x := Torus.noteAt p
  s!"{p.1}	{p.2}	{x}	{placeText (Torus.cell (x, true))}	{" ".intercalate ((notes (x, true)).map (placeText ∘ Torus.pos))}	{" ".intercalate ((notes (x, false)).map (placeText ∘ Torus.pos))}
"

/-! ## One-octave regions of the pads (Regions.lean) -/

/-- A pad as the tables write it: a,b. -/
def padText (p : Regions.Pad) : String := s!"{p.1},{p.2}"

/-- Each region of a clock, two steps and a touching: its pads, swaps, width and triangles. -/
def regionRows (n : Nat) (s : Int × Int) (t : Regions.Touching) : String :=
  String.join <| (Regions.regions n s t).map fun cells =>
    let sw := " ".intercalate ((Regions.swaps n s t cells).map fun w => s!"{padText w.1}>{padText w.2}")
    let tr := " ".intercalate ((Regions.triangles cells).map fun (p, up) => s!"{padText p}:{if up then "up" else "down"}")
    s!"region	{n}	{s.1}	{s.2}	{t.text}	{" ".intercalate (cells.map padText)}	{sw}	{Regions.width t cells}	{tr}
"

/-- The counts and groups of the regions of each case, every region of the 12-note and 7-note cases, the
    regions placed on the device's pads, and the triads in the block from each home note. -/
def octaveRegionsTable : String :=
  let counts := [(12, ((4 : Int), (3 : Int)), Regions.Touching.thirds), (12, (4, 3), .pads), (12, (4, -3), .thirds),
    (12, (7, 4), .thirds), (7, (2, 1), .thirds), (7, (2, 1), .pads), (24, (8, 6), .thirds)]
  let countRows := counts.map fun (n, s, t) =>
    let rs := Regions.regions n s t
    s!"count	{n}	{s.1}	{s.2}	{t.text}	{rs.length}	{Regions.groups Regions.name rs}
"
  let regionsAll := [(12, ((4 : Int), (3 : Int)), Regions.Touching.thirds), (12, (4, 3), .pads), (7, (2, 1), .thirds),
    (7, (2, 1), .pads)].map fun (n, s, t) => regionRows n s t
  let device := [Regions.Touching.thirds, .pads].map fun t =>
    let shapes := (Regions.regions 12 (4, 3) t).map (Regions.placements · Regions.seen)
    let placed := shapes.flatten
    s!"device	{t.text}	{placed.length}	{(shapes.filter (!·.isEmpty)).length}	{Regions.groups (Regions.sortDedup Regions.padCmp) placed}
"
  let triadRows := allPCs.map fun h => s!"triads	{h}	{",".intercalate ((Regions.triadsInside Regions.block h).map triadItem)}
"
  let bases : List (Nat × Int × Int) := [(12, 4, -3), (12, 4, 3), (12, 7, 4), (7, 2, 1), (19, 5, 3), (24, 8, 6),
    (6, 2, 4), (3, 0, 1), (1, 1, 0), (12, -5, 7)]
  let basisRows := bases.map fun (n, a, b) =>
    let (v, w) := Regions.periodBasis n (a, b)
    s!"basis	{n}	{a}	{b}	{padText v}	{padText w}
"
  let patch := (List.range 11).flatMap fun (a : Nat) => (List.range 11).map fun (b : Nat) => ((a : Int) - 5, (b : Int) - 5)
  let seven := Regions.regions 7 (2, 1) .thirds
  let row := (List.range 12).map fun (a : Nat) => ((a : Int), (0 : Int))
  let sets : List (Nat × (Int × Int) × List Regions.Pad) := [(12, (4, -3), Regions.block), (12, (4, 3), Regions.block),
    (12, (7, 4), row), (7, (2, 1), seven.headD []), (7, (2, 1), seven.getLastD []), (12, (4, -3), Regions.block.take 11)]
  let copyRows := sets.map fun (n, s, cells) =>
    let cs := " ".intercalate ((patch.map (Regions.copyOf n s cells)).map fun c => (c.map padText).getD "-")
    s!"copies	{n}	{s.1}	{s.2}	{" ".intercalate (cells.map padText)}	{cs}
"
  String.join (countRows ++ regionsAll ++ device ++ triadRows ++ basisRows ++ copyRows)

/-! ## The chords a half step away (Near.lean) -/

/-- For each triad: the triads each note reaches by at most a half step (`near t 1 3`), then those at most
    two half steps away in all (`near t 6 2`), each triad/name/notes moving/half steps in all; then the
    note that moves most (`largestStep`) to each of the 28 chords of the Cube Dance. -/
def nearTable : String := String.join <| triads.map fun t =>
  let row := fun (ns : List Near) => ",".intercalate (ns.map fun n => s!"{triadItem n.triad}/{n.name.text}/{n.moving}/{n.total}")
  s!"{triadText t}	{row (near t 1 3)}	{row (near t 6 2)}	{",".intercalate (dance.map fun c => toString (largestStep (.inl t) c))}
"

/-! ## The mirror (Mirror.lean) -/

/-- For each pair of notes: the pair of `mirrors` making its mirror, and the images of the notes, triads and
    augmented triads. -/
def mirrorTable : String := String.join <| allPCs.flatMap fun a => allPCs.map fun b =>
  let m := Mirror.mirrorOf a b
  s!"{a}	{b}	{m.1},{m.2}	{",".intercalate (allPCs.map fun x => toString (Clock.reflect a b x))}	{",".intercalate (triads.map fun t => triadItem (Mirror.mirror a b t))}	{",".intercalate (augs.map fun x => toString (Mirror.mirrorAug a b x).val)}
"

/-- For each mirror and home note: where each of the seven modes goes. -/
def mirrorModesTable : String := String.join <| Mirror.mirrors.flatMap fun m => allPCs.map fun h =>
  s!"{m.1}	{m.2}	{h}	{",".intercalate ((List.range 7).map fun k => let i := Mirror.mirrorMode m.1 m.2 h k; s!"{i.1}:{modeName i.2}")}
"

/-- For each triad: the notes each flip keeps and the triad's mirror through them. -/
def mirrorFlipsTable : String := String.join <| triads.map fun t =>
  let one := fun (o : Op) => let k := held t (o.apply t); s!"{".".intercalate (k.map toString)}/{triadItem (Mirror.mirror (k.getD 0 0) (k.getD 1 0) t)}"
  s!"{triadText t}	{one .P}	{one .L}	{one .R}
"

/-! ## The modes a mirror lands on, borrowed chords, slides (MirrorModes.lean) -/

/-- For each mirror and home note, for the seven modes: the mode on the same home note ("-" when the home note is
    not in the mirrored scale) and the twin of the home chord with its mode. -/
def mirrorReadingsTable : String := String.join <| Mirror.mirrors.flatMap fun m => allPCs.map fun h =>
  let one := fun (k : Nat) =>
    let t := MirrorModes.homeChordTwin m.1 m.2 h k
    s!"{optionText modeName (MirrorModes.sameHomeMode m.1 m.2 h k) |>.replace "none" "-"}/{t.1}:{modeName t.2}"
  s!"{m.1}\t{m.2}\t{h}\t{",".intercalate ((List.range 7).map one)}\n"

/-- For each chord and home note: its borrowing in the seven modes ("-" when no mode on the home note holds it). -/
def borrowingTable : String := String.join <| MirrorModes.allChords.flatMap fun c => allPCs.map fun h =>
  s!"{chordText c}\t{h}\t{",".intercalate ((List.range 7).map fun k => optionText toString (MirrorModes.borrowing (chordNotes c) h k) |>.replace "none" "-")}\n"

/-- For each home note, mode and slide of 0 to 6 notes: the mode's seven chords slid, and the mode read from each. -/
def slidesTable : String := String.join <| allPCs.flatMap fun h => (List.range 7).flatMap fun m => (List.range 7).map fun k =>
  let slid := (chordsOn h m).map fun c => (MirrorModes.slide h m k c).getD (0, .maj)
  s!"{h}\t{m}\t{k}\t{" ".intercalate (slid.map chordText)}\t{",".intercalate (slid.map fun c => optionText modeName (MirrorModes.modeFrom h m c.1))}\n"

/-! ## Keys and modes: the chain, the modes one note apart, a loop as a mode or a mixture (ModeChain.lean) -/

/-- On a clock of `n` notes, for every generator, windows of 5 and 7, starts 0 to 7: the window and the step's two
    notes (the one that leaves, the one that comes). -/
def chainRows (n : Nat) [NeZero n] : List String := (List.range n).flatMap fun g => [5, 7].flatMap fun d =>
  (List.range 8).map fun s =>
    let gg : Fin n := Fin.ofNat n g
    s!"{n}\t{g}\t{d}\t{s}\t{",".intercalate ((ModeChain.window gg d s).map toString)}\t{ModeChain.chainNote gg s},{ModeChain.chainNote gg (s + d)}\n"

def chainTable : String := String.join (chainRows 12 ++ chainRows 19 ++ chainRows 24 ++ chainRows 31)

/-- For each home note and mode: the notes changed towards each of the seven modes (`a>b`, `;` between, `|` between
    modes), the characteristic note ("-"), its chords and the relative modes (`root:mode`). -/
def modeChainTable : String := String.join <| allPCs.flatMap fun h => (List.range 7).map fun m =>
  let ch := (List.range 7).map fun m' => ";".intercalate ((ModeChain.changedSteps m m').map fun p => s!"{p.1}>{p.2}")
  let rel := (ModeChain.relatives h m).map fun p => s!"{p.1}:{optionText modeName p.2}"
  s!"{h}\t{m}\t{"|".intercalate ch}\t{optionText toString (ModeChain.characteristic m) |>.replace "none" "-"}\t{" ".intercalate ((ModeChain.characteristicChords h m).map chordText)}\t{" ".intercalate rel}\n"

/-- A loop read as a mode or a mixture: the loop (`notes` of each chord, `;` between), the home note, the mode
    preferred, then the modes holding each chord, the counts, the pure modes, the mode read, the borrowing and source
    of each chord. -/
def mixtureRow (loop : List (List PC)) (h : PC) (p : Nat) : String :=
  let x := ModeChain.mixture loop h p
  let nats := fun (l : List Nat) => ",".intercalate (l.map toString)
  s!"{";".intercalate (loop.map fun c => ",".intercalate (c.map toString))}\t{h}\t{p}\t{";".intercalate (x.held.map nats)}\t{nats x.counts}\t{nats x.pure}\t{x.mode}\t{",".intercalate (x.borrowed.map fun b => optionText toString b |>.replace "none" "-")}\t{",".intercalate (x.source.map fun b => optionText toString b |>.replace "none" "-")}\n"

/-- Every two of the 36 triads on C, and the guide's loops on the 12 home notes, each with the 7 modes preferred. -/
def mixtureTable : String := String.join <|
  (MirrorModes.allChords.flatMap fun a => MirrorModes.allChords.flatMap fun b =>
    (List.range 7).map fun p => mixtureRow [chordNotes a, chordNotes b] 0 p) ++
  (ModeChain.mixtureLoops.flatMap fun l => allPCs.flatMap fun h => (List.range 7).map fun p =>
    mixtureRow (ModeChain.loopOn h l.2) h p)

/-! ## The line of fifths (LineOfFifths.lean) -/

/-- On a clock of `n` notes with the generator `g`: for the windows from -8 to 0, every note's position ("-": none). -/
def lineRows (n g : Nat) [NeZero n] : List String := (List.range 9).flatMap fun (j : Nat) => (List.range n).map fun (d : Nat) =>
  let low : Int := (j : Int) - 8
  let k := LineOfFifths.linePos (Fin.ofNat n g) low (Fin.ofNat n d)
  s!"{n}\t{g}\t{low}\t{d}\t{optionText toString k |>.replace "none" "-"}\t{optionText LineOfFifths.lineDegree k |>.replace "none" "-"}\n"

def lineTable : String := String.join (lineRows 12 7 ++ lineRows 12 5 ++ lineRows 19 11 ++ lineRows 24 14 ++ lineRows 31 18)

/-- For each of the 4,096 sets of notes on C (bit k for the note k): its notes, the window used, the span, the sum and
    number of its positions with the home note, the modes whose window holds the span. -/
def lineSetTable : String := String.join <| (List.range 4096).map fun s =>
  let S := ModeChain.pickedNotes s
  let f := LineOfFifths.lineFacts S
  s!"{s}\t{",".intercalate (S.map toString)}\t{LineOfFifths.low12 S}\t{f.1}\t{f.2.1}\t{f.2.2.1}\t{f.2.2.2}\t{",".intercalate ((LineOfFifths.windowsHolding f.1 f.2.1).map toString)}\n"

/-- A loop on the line: the loop (each chord's notes), the home note, the mode preferred, then the window used, each
    chord's positions (`;` between chords, "-" none), the span, the sum and number of positions, the modes holding the
    span, the mode read, the positions outside it (`k:past`), inside major and minor (1) or not (0), the roots' run
    (`lo:hi`, "-" none), the degrees in two forms (`k:k+7`). -/
def lineReadingRow (loop : List (List PC)) (h : PC) (p : Nat) : String :=
  let x := LineOfFifths.lineReading loop h p
  s!"{";".intercalate (loop.map fun c => ",".intercalate (c.map toString))}\t{h}\t{p}\t{x.low}\t{";".intercalate (x.chords.map fun c => ",".intercalate (c.map fun k => optionText toString k |>.replace "none" "-"))}\t{x.lo}\t{x.hi}\t{x.sum}\t{x.count}\t{",".intercalate (x.fits.map toString)}\t{x.mode}\t{",".intercalate (x.outside.map fun q => s!"{q.1}:{q.2}")}\t{if x.inSupermode then 1 else 0}\t{optionText (fun q => s!"{q.1}:{q.2}") x.roots |>.replace "none" "-"}\t{",".intercalate (x.forms.map fun q => s!"{q.1}:{q.2}")}\n"

/-- Every two of the 36 triads on C, and the guide's loops on the 12 home notes, each with the 7 modes preferred. -/
def lineReadingTable : String := String.join <|
  (MirrorModes.allChords.flatMap fun a => MirrorModes.allChords.flatMap fun b =>
    (List.range 7).map fun p => lineReadingRow [chordNotes a, chordNotes b] 0 p) ++
  (ModeChain.mixtureLoops.flatMap fun l => allPCs.flatMap fun h => (List.range 7).map fun p =>
    lineReadingRow (ModeChain.loopOn h l.2) h p)

/-- The five pentatonic-triad structures: the name and the numerals. -/
def pentatonicTable : String := String.join <| LineOfFifths.pentatonicTriads.map fun p => s!"{p.1}\t{p.2}\n"

/-- For every pair of keys: the window's move on the line, the notes shared, Lerdahl's distance and the quoted
    correlation, "-" where none is printed. -/
def keyNearTable : String := String.join <| allPCs.flatMap fun h => [false, true].flatMap fun hm =>
  allPCs.flatMap fun t => [false, true].map fun m =>
    let opt := fun (o : Option Nat) => match o with | some v => toString v | none => "-"
    s!"{h}\t{boolText hm}\t{t}\t{boolText m}\t{KeyNear.keyMove h hm t m}\t{KeyNear.sharedNotes h hm t m}\t{opt (KeyNear.lerdahlDistance h hm t m)}\t{opt (KeyNear.kkCorrelation h hm t m)}\t{" ".intercalate ((KeyNear.sharedChords h hm t m).map chordText)}\n"

/-- The page's pairs of loops: the name, the verse's numerals and the chorus' . -/
def sectionPairsTable : String := String.join <| LineOfFifths.sectionPairs.map fun p => s!"{p.1}\t{p.2.1}\t{p.2.2}\n"

/-! ## The diminished seventh chords between the P and R cycles (Octatonic.lean) -/

def octaItem : OctaChord → String
  | .inl t => triadItem t
  | .inr d => s!"{d.val}:dim7"

/-- For each triad: its diminished seventh chord, the cycle's eight notes, the antiprism's faces and edges,
    the far chord. -/
def octatonicTable : String := String.join <| triads.map fun t =>
  let eight := Symmetric.cycleNotes .P .R t
  s!"{triadText t}	{(dimRegionOf t).val}	{",".intercalate (eight.map toString)}	{",".intercalate ((octaFaces t).map octaItem)}	{",".intercalate (eight.flatMap fun x => (eight.filter (edge x · t)).map fun y => s!"{x}-{y}")}	{triadItem (far t)}
"

/-- For each diminished seventh chord of the ring, in its order: its region and its cycle. -/
def dimRingTable : String := String.join <| dimRing.map fun (d, c) =>
  s!"{d.val}	{",".intercalate ((dimRegion d).map triadItem)}	{",".intercalate (c.map triadItem)}
"

/-- For each pair of the 27 chords: the fewest lines between them and a shortest way. -/
def octaTable : String := String.join <| octa.flatMap fun a => octa.map fun b =>
  s!"{octaItem a}	{octaItem b}	{octaSteps a b}	{",".intercalate ((octaPath a b).map octaItem)}
"

/-! ## The name of a change of chord (MoveNames.lean) -/

/-- The name of the change between each pair of triads. -/
def moveNamesTable : String := String.join <| triads.flatMap fun a => triads.map fun b =>
  s!"{triadText a}	{triadText b}	{moveName a b}
"

/-! ## Changing a chord (Change.lean) -/

/-- The three measures and the short name of the change between each pair of triads. -/
def changeTable : String := String.join <| triads.flatMap fun a => triads.map fun b =>
  s!"{triadText a}	{triadText b}	{common a b}	{halfSteps (.inl a) (.inl b)}	{largestStep (.inl a) (.inl b)}	{flipSteps a b}	{changeName a b}
"

/-! ## Steps with fifths (FifthSteps.lean) -/

/-- The fewest steps of P, L, R or a fifth, and a shortest way, between each pair of triads. -/
def fifthStepsTable : String := String.join <| triads.flatMap fun a => triads.map fun b =>
  let way := ",".intercalate ((FifthSteps.fifthPath a b).map fun (n, u) => s!"{n}:{u.1}:{boolText u.2}")
  s!"{triadText a}\t{triadText b}\t{FifthSteps.fifthSteps a b}\t{way}\n"

/-! ## Chords of any shape (Shapes.lean) -/

def shapedItem (c : Shapes.Shaped) : String := s!"{c.1}:{c.2}"
def padItem (p : Shapes.Pad) : String := s!"{p.1}:{p.2}"

/-- Each shape: its distances, footprint, triangles, sides, ringed notes, twin, same notes and triads from C. -/
def shapesTable : String := String.join <| Shapes.names.map fun s =>
  let tones := ",".intercalate ((Shapes.tonesOf s).map toString)
  let fp := ",".intercalate ((Shapes.footprint s).map padItem)
  let tris := ",".intercalate ((Shapes.triangles s).map fun (p, m) => s!"{padItem p}:{boolText m}")
  let sides := ",".intercalate ((Shapes.lines s).map fun (p, q) => s!"{padItem p}-{padItem q}")
  let ring := ",".intercalate ((Shapes.ringed s).map padItem)
  let same := ",".intercalate ((Shapes.sameNotes (0, s)).map shapedItem)
  let inside := ",".intercalate ((Shapes.triadsIn (0, s)).map shapedItem)
  s!"{s}\t{tones}\t{fp}\t{tris}\t{sides}\t{ring}\t{(Shapes.twin s).getD "-"}\t{same}\t{inside}\n"

/-- Each pair of the 75 chords of four notes: the notes kept, the half steps, the voice that moves most. -/
def shapeChangeTable : String := String.join <| Shapes.sevenths.flatMap fun a => Shapes.sevenths.map fun b =>
  s!"{shapedItem a}\t{shapedItem b}\t{Shapes.kept a b}\t{Shapes.stepsApart (Shapes.notesOf a) (Shapes.notesOf b)}\t{Shapes.largestApart (Shapes.notesOf a) (Shapes.notesOf b)}\n"

/-- Each triad: the notes added that make a four-note shape, and the chords its flips make with it. -/
def shapeTriadsTable : String := String.join <| triads.map fun t =>
  let union := fun (u : Triad) => ((Shapes.named Shapes.four (notes t ++ leaving u t)).map shapedItem).getD "-"
  s!"{triadText t}\t{",".intercalate ((Shapes.added t).map fun (x, c) => s!"{x}/{shapedItem c}")}\t{union (L t)}\t{union (R t)}\t{union (P t)}\n"

/-- Each mode: its seven sevenths. -/
def modeSeventhsTable : String := String.join <| (List.range 7).map fun m =>
  s!"{m}\t{",".intercalate ((Shapes.modeSevenths m).map fun c => (c.map shapedItem).getD "-")}\n"

/-- Each shape on each root: its guide tones. -/
def guideTonesTable : String := String.join <| Shapes.names.flatMap fun s => allPCs.map fun r =>
  s!"{shapedItem (r, s)}\t{",".intercalate ((Shapes.guideTones (r, s)).map toString)}\n"

/-- The major-third cycle on each home note. -/
def coltraneTable : String := String.join <| allPCs.map fun r =>
  s!"{r}\t{" ".intercalate ((Shapes.coltraneCycle r).map shapedItem)}\n"

/-- The nine upper structures over the dominant seventh on each root: the label, the triad and its tensions. -/
def upperTable : String := String.join <| allPCs.flatMap fun r => Shapes.upperStructures.map fun u =>
  s!"{r}	{u.1}	{shapedItem (r + u.2.1, u.2.2)}	{",".intercalate ((Shapes.upperTensions r (r + u.2.1, u.2.2)).map toString)}
"

/-- Gollin's lattice: each block's first corners from each note, their notes and tetrahedra; then the 7 and ø7 sharing
    three or two notes with each 7 and ø7. -/
def gollinTable : String :=
  let corner := fun (q : Nat × Nat × Nat) => s!"{q.1},{q.2.1},{q.2.2}"
  let cells := allPCs.flatMap fun o => Shapes.gollinCorners.map fun q =>
    s!"cell	{o}	{corner q}	{Shapes.gollinNote o q}	{shapedItem (Shapes.gollinChord o q false)}	{shapedItem (Shapes.gollinChord o q true)}
"
  let flips := Shapes.gollinShapes.flatMap fun s => allPCs.map fun r =>
    s!"flips	{shapedItem (r, s)}	{",".intercalate ((Shapes.seventhFlips (r, s)).map fun e => s!"{shapedItem e}:{Shapes.kept (r, s) e}")}
"
  String.join (cells ++ flips)

/-- The blues: each form on each home note, then each note of both blues scales on each home note over every chord. -/
def bluesTable : String :=
  let forms := Blues.bluesForms.flatMap fun f => allPCs.map fun t =>
    s!"form	{f.1}	{t}	{" | ".intercalate ((Blues.bluesBars f.2 t).map fun b => " ".intercalate (b.map shapedItem))}
"
  let notes := ["blues", "major blues"].flatMap fun n => allPCs.flatMap fun t => Shapes.names.flatMap fun s => allPCs.map fun r =>
    s!"notes	{n}	{t}	{shapedItem (r, s)}	{",".intercalate ((Blues.blueNotes (r, s) (Blues.bluesScale t n)).map fun p => s!"{p.1}:{p.2}")}
"
  String.join (forms ++ notes)

/-- Each shape on each root in each mode on C: its tensions. -/
def tensionsTable : String := String.join <| Shapes.names.flatMap fun s => allPCs.flatMap fun r => (List.range 7).map fun m =>
  let ts := match Shapes.tensions (r, s) (modeSteps m) with
    | none => "none"
    | some ts => ",".intercalate (ts.map fun (xa : PC × Bool) => s!"{xa.1}:{boolText xa.2}")
  s!"{shapedItem (r, s)}\t{m}\t{ts}\n"

/-- For each setting, the most sides in a row with both triangles on the device, per direction. -/
def bandsTable : String := String.join <|
  [((4 : Int), (3 : Int), (0 : Int)), (7, 4, 1), (4, -3, 0), (-3, -7, -1), (1, 4, 1), (5, -4, 1), (6, 5, 0), (3, -1, -1)].map
    fun (ur, ul, t) => s!"{ur}	{ul}	{t}	{"	".intercalate ((Pads.bands ur ul t).map fun (s, n) => s!"{s}:{n}")}
"

def main (args : List String) : IO UInt32 := do
  match args with
  | [dir] =>
    let dir := System.FilePath.mk dir
    IO.FS.createDirAll dir
    IO.FS.writeFile (dir / "strong.tsv") strongTable
    IO.FS.writeFile (dir / "roles.tsv") rolesTable
    IO.FS.writeFile (dir / "loops.tsv") loopsTable
    IO.FS.writeFile (dir / "orders.tsv") ordersTable
    IO.FS.writeFile (dir / "flips.tsv") flipsTable
    IO.FS.writeFile (dir / "cycles.tsv") cyclesTable
    IO.FS.writeFile (dir / "cyclesplit.tsv") cycleSplitTable
    IO.FS.writeFile (dir / "kept.tsv") keptTable
    IO.FS.writeFile (dir / "modes.tsv") modesTable
    IO.FS.writeFile (dir / "readings.tsv") readingsTable
    IO.FS.writeFile (dir / "slots.tsv") slotsTable
    IO.FS.writeFile (dir / "cycle.tsv") cycleTable
    IO.FS.writeFile (dir / "shape.tsv") shapeTable
    IO.FS.writeFile (dir / "segments.tsv") segmentsTable
    IO.FS.writeFile (dir / "repeating.tsv") repeatingTable
    IO.FS.writeFile (dir / "held.tsv") heldTable
    IO.FS.writeFile (dir / "triads.tsv") triadsTable
    IO.FS.writeFile (dir / "keys.tsv") keysTable
    IO.FS.writeFile (dir / "shown.tsv") shownTable
    IO.FS.writeFile (dir / "degrees.tsv") degreesTable
    IO.FS.writeFile (dir / "letters.tsv") lettersTable
    IO.FS.writeFile (dir / "spelling.tsv") spellingTable
    IO.FS.writeFile (dir / "otherspelling.tsv") otherSpellingTable
    IO.FS.writeFile (dir / "pads.tsv") padsTable
    IO.FS.writeFile (dir / "nearest.tsv") nearestTable
    IO.FS.writeFile (dir / "window.tsv") windowTable
    IO.FS.writeFile (dir / "room.tsv") roomTable
    IO.FS.writeFile (dir / "strips.tsv") stripsTable
    IO.FS.writeFile (dir / "comesback.tsv") comesBackTable
    IO.FS.writeFile (dir / "best.tsv") bestTable
    IO.FS.writeFile (dir / "symmetric.tsv") symmetricTable
    IO.FS.writeFile (dir / "scaletriads.tsv") scaleTriadsTable
    IO.FS.writeFile (dir / "moves.tsv") movesTable
    IO.FS.writeFile (dir / "qualities.tsv") qualitiesTable
    IO.FS.writeFile (dir / "families.tsv") familiesTable
    IO.FS.writeFile (dir / "moveroots.tsv") moveRootsTable
    IO.FS.writeFile (dir / "movesfound.tsv") movesFoundTable
    IO.FS.writeFile (dir / "movesdrawn.tsv") movesDrawnTable
    IO.FS.writeFile (dir / "movesread.tsv") movesReadTable
    IO.FS.writeFile (dir / "minorforms.tsv") minorFormsTable
    IO.FS.writeFile (dir / "movesminor.tsv") movesMinorTable
    IO.FS.writeFile (dir / "bassruns.tsv") bassRunsTable
    IO.FS.writeFile (dir / "tendencies.tsv") tendenciesTable
    IO.FS.writeFile (dir / "tendjunctions.tsv") tendencyJunctionsTable
    IO.FS.writeFile (dir / "applied.tsv") appliedTable
    IO.FS.writeFile (dir / "appliedcharts.tsv") appliedChartsTable
    IO.FS.writeFile (dir / "positions.tsv") positionsTable
    IO.FS.writeFile (dir / "shuttles.tsv") shuttlesTable
    IO.FS.writeFile (dir / "more.tsv") moreTable
    IO.FS.writeFile (dir / "halfsteps.tsv") halfStepsTable
    IO.FS.writeFile (dir / "regions.tsv") regionsTable
    IO.FS.writeFile (dir / "ring.tsv") ringTable
    IO.FS.writeFile (dir / "dance.tsv") danceTable
    IO.FS.writeFile (dir / "walks.tsv") walksTable
    IO.FS.writeFile (dir / "tours.tsv") toursTable
    IO.FS.writeFile (dir / "utt.tsv") uttTable
    IO.FS.writeFile (dir / "mediants.tsv") mediantsTable
    IO.FS.writeFile (dir / "rprime.tsv") rPrimeTable
    IO.FS.writeFile (dir / "sharing.tsv") sharingTable
    IO.FS.writeFile (dir / "pole.tsv") poleTable
    IO.FS.writeFile (dir / "near.tsv") nearTable
    IO.FS.writeFile (dir / "mirror.tsv") mirrorTable
    IO.FS.writeFile (dir / "mirrormodes.tsv") mirrorModesTable
    IO.FS.writeFile (dir / "mirrorflips.tsv") mirrorFlipsTable
    IO.FS.writeFile (dir / "mirrorreadings.tsv") mirrorReadingsTable
    IO.FS.writeFile (dir / "borrowing.tsv") borrowingTable
    IO.FS.writeFile (dir / "slides.tsv") slidesTable
    IO.FS.writeFile (dir / "chain.tsv") chainTable
    IO.FS.writeFile (dir / "modechain.tsv") modeChainTable
    IO.FS.writeFile (dir / "mixture.tsv") mixtureTable
    IO.FS.writeFile (dir / "octatonic.tsv") octatonicTable
    IO.FS.writeFile (dir / "dimring.tsv") dimRingTable
    IO.FS.writeFile (dir / "octa.tsv") octaTable
    IO.FS.writeFile (dir / "movenames.tsv") moveNamesTable
    IO.FS.writeFile (dir / "change.tsv") changeTable
    IO.FS.writeFile (dir / "fifthsteps.tsv") fifthStepsTable
    IO.FS.writeFile (dir / "shapes.tsv") shapesTable
    IO.FS.writeFile (dir / "shapechange.tsv") shapeChangeTable
    IO.FS.writeFile (dir / "shapetriads.tsv") shapeTriadsTable
    IO.FS.writeFile (dir / "modesevenths.tsv") modeSeventhsTable
    IO.FS.writeFile (dir / "guidetones.tsv") guideTonesTable
    IO.FS.writeFile (dir / "tensions.tsv") tensionsTable
    IO.FS.writeFile (dir / "blues.tsv") bluesTable
    IO.FS.writeFile (dir / "coltrane.tsv") coltraneTable
    IO.FS.writeFile (dir / "upper.tsv") upperTable
    IO.FS.writeFile (dir / "gollin.tsv") gollinTable
    IO.FS.writeFile (dir / "torus.tsv") torusTable
    IO.FS.writeFile (dir / "octaveregions.tsv") octaveRegionsTable
    IO.FS.writeFile (dir / "bands.tsv") bandsTable
    IO.FS.writeFile (dir / "variations.tsv") variationsTable
    IO.FS.writeFile (dir / "variationcharts.tsv") variationChartsTable
    IO.FS.writeFile (dir / "ladder.tsv") ladderTable
    IO.FS.writeFile (dir / "appliedminor.tsv") appliedMinorTable
    IO.FS.writeFile (dir / "line.tsv") lineTable
    IO.FS.writeFile (dir / "lineset.tsv") lineSetTable
    IO.FS.writeFile (dir / "linereading.tsv") lineReadingTable
    IO.FS.writeFile (dir / "sectionpairs.tsv") sectionPairsTable
    IO.FS.writeFile (dir / "pentatonic.tsv") pentatonicTable
    IO.FS.writeFile (dir / "keynear.tsv") keyNearTable
    IO.FS.writeFile (dir / "across.tsv") acrossTable
    IO.FS.writeFile (dir / "waitdep.tsv") waitDepTable
    IO.FS.writeFile (dir / "waitpile.tsv") waitPileTable
    IO.FS.writeFile (dir / "waitring.tsv") waitRingTable
    IO.FS.writeFile (dir / "waitnames.tsv") waitNamesTable
    return 0
  | _ =>
    IO.eprintln "usage: tables <folder>"
    return 2
