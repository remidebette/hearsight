/* The browser's music theory: one copy for the live page (hearsight/webui/index.html), its on-screen Exquis
   (exquis_view.js) and the guides (docs/start.html and the
   other pages, docs/shapes.html among them, docs/layouts.html, docs/moves.html, the sketchpad docs/sketch.html,
   through docs/guide_theory.js).
   What it holds is the JavaScript of the Python in hearsight/ that the pages need: the spec's names and shapes
   (spec/lean/MusicSpec), read by scripts/theory_js_test.py, which runs this file in Node and compares every function
   below with the Python and with the spec's tables, on all their inputs where those are finite.

   The method. The facts are TABLES, written from the Python (`uv run scripts/theory_js_test.py --write` puts the line
   back as the code gives it; the test fails while it differs): the note names, the degrees and numerals, the major
   scale, the four triads, the flips, the chains of three flips S, N, H and R′ are, the moves that keep one note and change the kind, the strong root moves and their names, the shape of each of the 16 patterns of
   strong and weak moves round four slots, Tagg's shuttles by distance, the seven modes, the two chords a minor key's raised 7th makes, the note names of the 84 keys (7 modes on 12 home notes),
   the named scales (scales.SCALES: their notes above the tonic), the symmetric scales (scales.SYMMETRIC), the two pad layouts, every chord quality's notes and family
   (moves.tones), the rules of another progression from one (variations.RULES, their distances and tables), and the
   applied chords' kinds, words and distances (moves.APPLIED_KINDS, APPLIED_WORDS, APPLIED_MARKS, LEFT_WORDS,
   ACROSS_WORD). The functions are written from the Python's, with its names where it has one:
     up(note, distance, n), between(low, high, n)    pitch.up and pitch.between on a clock of n notes (N by default):
                    a note plus a distance is a note, two notes give the distance up from the first; never add two notes
     pc(midi), octave(midi), noteName(midi, names)    a MIDI note's pitch class, its octave as MIDI numbers it (60 is
                    C4), and "C4" with the key's names (SHARPS by default)
     chordNotes(root, kind), chordName(names, root, kind)    a triad's notes (pitch.chord_notes) and its name ("Bdim")
     flip(root, kind, letter)    triads.P, L, R: [root, kind] of the major or minor triad one flip away
     cycle(first, second, root, kind), cycles(first, second)    triads.cycle and cycles: the chords two flips walk
                    through, alternating, until they come back; the cycles that hold the 24 triads
     held(a, b), leaving(a, b)    triads.held and leaving: the notes of chord a that b keeps, and those that move
     more(root, kind, letter)    triads.S, N, H by letter (triads.MORE): the chain of three flips each is (CHAINS)
     rPrime(root, kind), sharing(root, kind)    triads.R_prime (its chain, R_PRIME_CHAIN) and triads.sharing: the 12
                    triads that share a note with a triad, {chord, kept, name}: P, L, R by a side, then by each corner
                    the one of the other kind (N, S, R′: CORNERS) and two named by a word of two flips ("LR")
     allHalfSteps(root, kind), hexatonic(root, kind), faces(root, kind), joined(x, y, root, kind), opposite(x, root,
                    kind)    triads.all_half_steps, hexatonic, faces, joined and opposite: the three triads every note
                    reaches by a half step (H among them), the six notes of the P and L cycle, the octahedron they make
                    (its 8 faces, its edges) and each note's opposite corner, a half step away
     ROUND_MAJOR_THIRDS, ROUND_MINOR_THIRDS, torusPosition(x), torusNote(a, b), torusCell(root)    triads.torus_position,
                    torus_note and torus_cell: the Tonnetz on a torus, a note's place round the circle of 3 major thirds
                    and of 4 minor thirds, the note at a place, the square a triad lies in
     reflect(a, b, x), MIRRORS, mirrorOf(a, b), mirror(a, b, root, kind), mirrorAugmented(a, b, low), homeMirror(root,
                    kind), flipMirror(letter, root, kind), mirrorMode(a, b, home, name)    pitch.reflect, triads.MIRRORS,
                    mirror_of, mirror, mirror_augmented, home_mirror, flip_mirror and modes.mirror_mode: the mirror of
                    the clock swapping two notes ("negative harmony" with the home chord's root and fifth), its 12
                    pairs, a chord's and a mode's mirror image, the mirror a flip is at a chord
     modeFrom(home, name, root), sameHomeMode(a, b, home, name), homeChordMirror(a, b, home, name), borrowing(chord,
                    home, name), slide(loop, home, name, by)    modes.mode_from, same_home_mode, home_chord_mirror,
                    borrowing and slide: a scale read from another of its notes, the mode a mirror lands on read from
                    the same home note or from the twin of the home chord, how many steps darker or brighter a chord
                    is borrowed from, a loop moved along its scale
     largestStep(a, b), near(root, kind, each, total)    triads.largest_step and near: how far the note that moves
                    most goes, and the triads reached by the moves of triads.NEAR with each note moving at most `each`
                    half steps and all at most `total` ({chord, name, moving, total}: near(0, "maj", 1, 3) the nine
                    a half step a note away, near(0, "maj", 6, 2) the seven two half steps away in all)
     flipSteps(a, b), voiceLeading(a, b), moveBetween(a, b), changeName(a, b), changeLabel(a, b), changes(root, kind), MEASURES,
                    distance(change, measure), ranked(root, kind, measure)    triads.flips, voice_leading, move_between,
                    change_name, change_label, changes, MEASURES, distance and ranked: changing a chord, the 23 others by the notes
                    kept, the half steps (grouped by the note that moves most, then by the half steps in all) and
                    the fewest flips and the fewest steps with fifths, each {chord, kept, halfSteps, largest, flips,
                    withFifths, name, moves: [{from, to, steps, up}], counted}, grouped nearest first under a measure
     stepsWithFifths(a, b), fifthPath(a, b), fifthPathNames(a, b)    triads.steps_with_fifths, fifth_path and
                    fifth_path_names: the fewest of P, L, R or a fifth up or down (Krumhansl 1998), one shortest way
                    ([name, chord] each move) and its names as the guide shows them (P, iv, iv)
     DIMINISHED, OCTA, octaNotes(c), diminished(x), dimRegion(low), dimRegionOf(chord), dimRing(), octaNeighbours(c),
                    octaSteps(a, b), octaPath(a, b), octatonic(root, kind), squareFaces(root, kind), edge(x, y, root,
                    kind), far(root, kind)    triads.DIMINISHED, OCTA, octa_notes, diminished, dim_region,
                    dim_region_of, dim_ring, octa_neighbours, octa_steps, octa_path, octatonic, square_faces, edge
                    and far: the 3 diminished seventh chords [low, "dim7"], the 27 chords of their ring with the P and
                    R cycles, a triad's region, the ring's lines and shortest ways, the eight notes of a P and R cycle,
                    the square antiprism they make (its 10 faces, its edges) and the far chord of the cycle
     TRIAD_CHORDS, AUGMENTED, DANCE    the 24 triads (C, Cm, C♯...: triads.TRIADS, while TRIADS here
                    is the table of the four shapes), the 4 augmented triads [low, "aug"] (C+, D♭+, D+, E♭+,
                    each named by its note that comes first from C) and the 28 chords of the Cube Dance, in the
                    Python's orders
     halfSteps(a, b), region(low), regionOf(chord), danceNeighbours(chord), ring(), dancePath(a, b), walk(word, root,
                    kind)    triads.half_steps, region, region_of, neighbours, ring, path and walk: how far apart two
                    chords are in half steps, an augmented triad's Weitzmann region, a triad's augmented triad, the
                    chords one half step away, the ring of P and L cycles joined by the augmented triads, a shortest
                    way along the Cube Dance, the chords three flips in turn walk round one note
     met(step, moves, start), isTour(step, chords, moves, start, same), TOURS, tourMoves(word), tour(word, root, kind),
                    isTriadTour(word, root, kind), majorKeys(chords), keyStretch(chords, end)    triads.met, is_tour, TOURS,
                    tour_moves, tour, is_triad_tour, major_keys and key_stretch: a walk on any graph of chords and
                    whether it is a tour (each chord once, home again); the guide's five words that tour the 24 triads
                    by P, L, R, and the stretches of a tour inside one major key
     degreeIn(pc, tonic, scale), degree(...), numeral(root, kind, tonic, scale)    theory.degree_in, degree, numeral
                    (of a triad: "ii", "♭VII", "vii°", "♭III+"); scale: its pitch classes, [] or none for no scale
     scaleTriads(tonic, scale)    theory.scale_triads: the triads a scale lists, [[root, kind]], in its order
     keyChords(tonic, scale, added)    modes.key_triads: the chords listed with a key shown, the scale's triads and,
                    with the leading tone among the notes added beside it, the V and vii° (a minor key's nine)
     strong(a, b), shape(roots)    loop_shape.strong; the shape of a loop of four one-beat roots, {kind, label,
                    roles} (loop_shape.shape and label), null when the root never moves
     rootPairings(roots), reorderings(four)    loop_shape.pairings and reorderings: the strong moves in the three ways
                    of pairing up four roots, and the three loops four chords can make, the first kept first
     positions(cycle, home), shuttle(home, other, minor), positionsLine(cycle, home, names, minor)    Tagg's reading
                    of a loop against its home root (loop_shape.positions, shuttle, positions_line): each entry's
                    positions (home, outgoing, medial, incoming), a two-chord loop's type ("plagal"), the line
                    "C home · Am outgoing · F medial · G incoming"; names indexed by root (an array or an object)
     mode(name), modeChords(home, name), fits(heard, home), reading(loop, home, name)    a row of MODES; modes.chords_on,
                    fits and reading (its fields, and the loop's `shape` for the page); a chord is [root, kind]
     key(tonic, mode)    a key for the on-screen Exquis: {tonic, scale, names, label} in one of the seven modes
     scaleName(tonic, notes), keyOfScale(tonic, notes)    scales.named: the scale of scales.SCALES the notes make
                    above the tonic, or null; the key for the on-screen Exquis of a scale read from the keyboard's
                    own display, named by it or by its degrees
     symmetricName(tonic, notes)    scales.symmetric_named: the symmetric scale the notes make above the tonic, or null
     scaleNetwork    scale_network.py: the four families of seven-note scales (diatonic, melodic minor, harmonic minor
                    and major), a place {family, tonic, degree} (a mode of one family on one home note: 336), its notes,
                    home, mode's steps, name, brightness, the families' modes from dark to bright, placeOf, and the
                    moves: degreeMove (same notes, new home), transpose, oneNote (one note a half step: the network's
                    links), homeChord (home stacked in thirds) and notesChanged
     padNote(layout, a, b)    the note a steps up-right and b up-left of a pad, as a distance (pads.pitch)
     REGION_TOUCH, REGION_BLOCK, REGION_COUNTS, SEEN_PADS, noteAt(steps, pad, n), padsConnected(cells, touching), isRegion(cells, steps,
                    touching, n), atCorner(cells), shapeKey(cells), regions(steps, touching, n), regionSwaps(cells, steps,
                    touching, n, inside), regionSwap(cells, leaves, comes), regionWidth(cells, touching),
                    padTriangles(cells), periodBasis(steps, n), padCopy(cells, steps, pad, n)    regions.py: the
                    one-octave regions of the pads (every note once, in one piece), the swap of one pad, a region's
                    width and whole triangles, the copy of a region that holds a pad (the pavement); a pad is [a, b]
     VARIATION_RULES, variationOptions(chart, homeMinor, loop), variationApply(chart, option), rotations(chart),
                    variationWords(name, chart, option, homeMinor, loop), keySeventh(c, after), ninthOf(c),
                    jazzLadder(chart, homeMinor, loop)    variations.RULES, options, apply, rotations, key_seventh,
                    ninth_of, ladder
                    and words: another progression from one; a chord is [root, quality, bass] up from the major
                    home, an option {rule, at, gives}, apply gives {chart, changed}; words takes a function that
                    names a chord in the key, not the key. variations.read_back and the finder of moves are Python only
     appliedByChord(chart, loop, minor), appliedAcross(chart, loop, minor), merge(chart), leftChords(applied),
     chordsBetween(i, to, n), appliedWords(kind, target, over), appliedMark(kind, target, over),
     chordAppliedWords(name, chart, loop, minor, short), chordLeftWords(name, chart, loop, minor)    moves.py's
                    applied chords (applied_by_chord, applied_across, _merge, left_chords, _between, applied_words,
                    applied_mark, chord_applied_words, chord_left_words) with the reading rules 2 and 3 they read by:
                    for each chord once held chords are merged, {kind, to} or null; the words name chords by a
                    function, as variationWords does, and take the key told minor (the Python's words take a major key)
     step(x, y), pairings(xs, ys), stepsApart(xs, ys), largestApart(xs, ys), voices(xs, ys)    triads.step, pairings,
                    steps_apart, largest_apart and voices: the voice leading of two chords of any size (each note
                    that goes paired with one that comes, a note doubled when the sizes differ), the half steps in
                    all and of the voice that moves most for the pairing that moves least, its moves [{from, to,
                    steps, up}]; halfSteps, largestStep and voiceLeading are these on triads
     SHAPE_GROUPS, SHAPES, FOUR, shapeTones(shape), shapeNotes(c), shapeName(c, names), ALL_SHAPED, sameNotes(c),
                    namedShape(xs, among)    hearsight/shapes.py: a chord of any shape [root, shape] (3 notes, 4
                    notes, extensions), its notes and name ("Cø7", "F♯m(maj7)"), every chord of every shape, the
                    chords of the same notes (C6 = Am7), the chord a set of notes is
     BUILT, builtChord(tonic, xs)    shapes.BUILT and built: the chord notes touched on the Tonnetz make, named
                    from the tonic chosen (C7; F7/C when no shape on C holds them; null for a third alone)
     gridSteps(p, q), spread(placed), footprint(shape), triangleCorners(t), shapeTriangles(shape), shapeLines(shape),
                    ringed(shape)    shapes.grid_steps, spread, footprint, corners, triangles, lines and ringed: a
                    shape drawn on the Tonnetz layout, its root on [0, 0], by the least spread (our rule), the
                    triangles it covers, its other sides, its notes on no triangle
     turned(shape), twin(shape), shapeMirror(c, a, b), mirrorChord(c, a, b), triadsIn(c), added(t),
                    flipUnion(t, letter)    shapes.turned, twin, mirror, mirror_chord, triads_in, added and
                    flip_union: the shape upside down and the shape it is (7 ↔ ø7), a chord in a mirror, the triads
                    inside, the notes that make a triad a chord of four, a flip's two triads together
     SEVENTHS, canonical(c), shapeChange(a, b), shapeChanges(c), SHAPE_MEASURES, shapeDistance(x, measure),
                    shapeRanked(c, measure), neighbours(c, moving)    shapes.SEVENTHS, canonical, change, changes,
                    MEASURES, distance, ranked and neighbours: the 75 chords of four notes, the 74 others from one
                    {chord, kept, halfSteps, largest, moves} grouped nearest first, those a voice or two a half step
                    away
     sevenths(mode), keyChord(c, tonic, mode), keySevenths(tonic, mode), borrowingNotes(heard, home, mode),
                    PROGRESSIONS, progression(p, tonic), progressionSteps(p, tonic)    shapes.sevenths, key_chord,
                    key_sevenths, modes.borrowing_notes, shapes.PROGRESSIONS and FORMS, progression and steps: a mode's seven
                    sevenths with numerals, a chord's numeral and borrowing in a key, the presets of the Jazz
                    tab (docs/jazz.html) on a home note and their moves
     GUIDE_THIRDS, GUIDE_SEVENTHS, guideTones(c), guideSteps(p, tonic)    shapes.GUIDE_THIRDS, GUIDE_SEVENTHS,
                    guide_tones and guide_steps: a chord's third and seventh (Dm7: F C), and the voices that move
                    between the guide tones of a progression's chords (C→B, then F→E in ii7 V7 Imaj7)
     TENSION_NAMES, tensions(c, scale), keyTensions(c, tonic, name)    shapes.TENSION_NAMES, tensions and
                    key_tensions: the notes of the key a chord does not hold, named above its root (9, ♯11, ♭13),
                    each an avoid note when a half step above a note of the chord (F over Cmaj7)
     UPPER_STRUCTURES, upperStructures(root)    shapes.UPPER_STRUCTURES and upper_structures: the nine triads
                    played above a dominant seventh, each with the notes it adds (D over C7: 9 ♯11 13)
     BLUES_FORMS, bluesBars(f, tonic), BLUES_SCALES, bluesScale(tonic, name), blueNotes(c, tonic, name)
                    shapes.BLUES_FORMS, blues_bars, BLUES_SCALES, blues_scale and blue_notes: the Blues tab's twelve-bar
                    forms on a home note, a blues scale, and each of its notes over a chord, a note of the chord, a
                    tension or a rub (a half step from a note of the chord)
     GOLLIN_AXES, GOLLIN_SHAPES, gollinNote(point, origin), gollinChord(corner, down, origin), seventhFlips(c)
                    shapes.GOLLIN_AXES, GOLLIN_SHAPES, gollin_note, gollin_chord and seventh_flips: E. Gollin's lattice
                    of sevenths in three dimensions (axes of 4, 7, 10 half steps; up C7, down Bø7 from C) and the 7
                    and ø7 sharing three notes, then two, with a 7 or ø7 (C7: Eø7, C up a whole step to D)
   Kinds are pitch.Kind's: "maj", "min", "dim", "aug".

   Limits: an ES module (no build step), its API the named exports above (`import * as Theory from "./theory.js"`
   gives the Theory.up, Theory.MODES... the pages call). The live page imports it in its module script; the guides
   through docs/guide_theory.js (a dynamic import, from the repository or beside a published page). Scripts not yet
   modules (exquis_view.js, instrument_panel.js, the guides' own) read it as the global Theory, which those two set
   before anything of theirs runs. A module does not run from a page opened from disk (file://): the pages are served
   (the app, scripts/guides.py). Node loads it by require, or import. It touches no document.
   Only up and between take the clock's size: every table, and the rules read from them (names, degrees, numerals,
   triads, flips, moves, modes, pad layouts), are those of 12 notes to the octave, N; a clock of 24 needs tables of
   its own (spec/lean/MusicSpec/Clock.lean states the rules for every size). The chord moves guide's sevenths and colour chords
   are named by the Python or the page (docs/moves.html); the shapes above by shapeName.
   Its types are JSDoc comments (the typedefs below), checked by TypeScript (tsconfig.json, scripts/npm_test.py): they
   change nothing that runs. */
/** @typedef {"maj" | "min" | "dim" | "aug"} Kind  a triad's kind (pitch.Kind) */
/** @typedef {[number, Kind]} Chord  a triad: its root's pitch class and its kind */
/** @typedef {"P" | "L" | "R"} Flip  the parallel, leading-tone and relative flips (triads.P, L, R) */
/** @typedef {"S" | "N" | "H"} More  slide, Nebenverwandt and hexpole, each a chain of three flips (triads.MORE) */
/** @typedef {{chord: Chord, kept: number[], name: string}} Sharing  a triad sharing a note with another (triads.Sharing) */
/** @typedef {{chord: Chord, name: string, moving: number, total: number}} Near  a triad near another (triads.Near) */
/** @typedef {{kind: string, name: string, label: string, roles: string[]}} Shape  a loop's shape (loop_shape.shape) */
/** @typedef {{name: string, steps: number[], kinds: Kind[], tritone: number[], fifths: number[]}} Mode  a row of MODES */
/** @typedef {{ur: number, ul: number, turns: number}} PadLayout  a layout's steps up-right and up-left, its turns */
/**
 * @typedef {{clock: number, sharps: string[], degrees: string[], numerals: string[], roman: string[], major: number[],
 *   fourth: number, flatFifth: number, fifth: number, fifthMoves: string[], triads: Record<Kind, number[]>, quality: Record<Kind, string>,
 *   suffix: Record<Kind, string>, flips: Record<"maj" | "min", Record<Flip, [number, Kind]>>, chains: Record<More, Flip[]>,
 *   tours: Record<string, Flip[]>, primeChain: Flip[], corners: string[], flats: string[], named: string[],
 *   strong: number[],
 *   moves: string[], shapes: Record<string, Shape>, shuttles: (string | null)[], aeolian: number, modes: Mode[], raisedSeventh: Chord[], leanWords: Record<string, string>, names: Record<string, string[][]>,
 *   scales: Record<string, number[]>, symmetric: Record<string, number[]>,
 *   scaleNetwork: {families: Record<string, number[]>, modeNames: Record<string, string[]>, sevenths: Record<string, string>}, pads: Record<string, PadLayout>,
 *   qualities: Record<string, {tones: number[], family: string | null}>, variations: VariationTables,
 *   applied: AppliedTables, shapeTables: ShapeTables, modeTables: ModeTables, waiting: WaitTables,
 *   harmonyTree: {rhythm: number[], strongest: number, costs: {rule: number, unexplained: number, rhythm: number}}}} Tables
 */
/**
 * @typedef {{places: Record<string, number>, familyPlaces: Record<string, number[]>, seventhPlace: Record<string, number | null>,
 *   modes: Record<string, number>, tonicFamily: Record<string, string>, popSteps: [number, number, string][],
 *   cadential: string[], clocks: Record<string, [number, number]>, letters: string,
 *   familySevenths: Record<string, string[]>, quality: Record<string, string>, twelveTriads: Record<string, number[]>}} WaitTables
 */
/**
 * @typedef {{references: string[], mixtureLoops: {name: string, chords: [number, string][]}[], lineLows: number[], lineLow: number,
 *   sectionPairs: [string, string, string][], pentatonicTriads: [string, string][],
 *   lerdahlRegions: [string, number, boolean, number][], kkQuoted: [number, boolean, number][],
 *   cohnLerdahl: [number, boolean, number][]}} ModeTables
 */
/**
 * @typedef {{held: string[][], counts: number[], pure: string[], mode: string, borrowed: (number | null)[],
 *   source: (string | null)[]}} Mixture  a loop read as one mode or a mixture (modes.Mixture)
 */
/**
 * @typedef {{groups: Record<string, string[]>, shown: Record<string, string>, words: Record<string, string>,
 *   suffix: Record<string, string>, kind: Record<string, Kind>, reach: number,
 *   progressions: {name: string, chords: [number, string][]}[],
 *   forms: {name: string, chords: [number, string][]}[], upper: [string, number, string][],
 *   gollin: {axes: number[], shapes: string[]},
 *   blues: {forms: {name: string, bars: [number, string][][]}[], scales: string[]}}} ShapeTables
 */
/**
 * @typedef {{kinds: string[], words: Record<string, string>, marks: Record<string, string>, left: string, across: string,
 *   steps: {halfUp: number, halfDown: number, wholeStep: number, majorThird: number, fourth: number, fifth: number,
 *   minorSeventh: number, majorSeventh: number}, homeRoot: number, minorHome: number}} AppliedTables
 */
/**
 * @typedef {{rests: number[], rests_in_mode: boolean | null, home: string | null, way_home: string | null,
 *   outside: number, fits: string[], pinned: boolean, shape: Shape}} Reading  a loop's reading in a mode (modes.reading)
 */
/** @typedef {{tonic: number, scale: number[], names: string[], label: string}} Key  a key for the on-screen Exquis */
/** @typedef {[number, string, number | null]} MoveChord  a chord of a chart: root and bass up from the major home, quality */
/** @typedef {{id: string, family: string, name: string, source: string, says: string}} VarRule  a rule (variations.Rule) */
/** @typedef {{rule: string, at: number, gives: MoveChord[]}} VarOption  a rule usable on a chart (variations.Option) */
/** @typedef {{chart: MoveChord[], changed: number[]}} Varied  the chart an option gives (variations.Varied) */
/**
 * @typedef {{rules: VarRule[], steps: Record<string, number>, degrees: Record<string, number>,
 *   mixture: Record<string, Record<string, string>>, minorOf: Record<string, string>, majorOf: Record<string, string>,
 *   diatonic: [number, string, string][], scaleFifth: number, beforeV: Record<string, [string, string]>,
 *   otherForm: Record<string, string>, letters: Record<string, number>, named: string[],
 *   spellings: Record<string, string>, prefixes: [string, string][], what: Record<string, string>, rungs: string[],
 *   ninthOf: Record<string, string>, starts: {name: string, loop: boolean, minor: boolean, tri: MoveChord[], sev: MoveChord[],
 *   col: MoveChord[]}[]}} VariationTables
 */
// ---------------------------------------------------------------- the tables (12 notes to the octave)
// Written by `uv run scripts/theory_js_test.py --write` from hearsight/ (pitch, theory, triads, loop_shape, modes, pads,
// and the guides' spelling of each mode); the test fails when this line is not what the code gives
/** @type {Tables} */
export const TABLES = {"clock":12,"sharps":["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],"degrees":["1","♭2","2","♭3","3","4","♯4","5","♭6","6","♭7","7"],"numerals":["I","♭II","II","♭III","III","IV","♯IV","V","♭VI","VI","♭VII","VII"],"roman":["I","II","III","IV","V","VI","VII"],"major":[0,2,4,5,7,9,11],"fourth":5,"flatFifth":6,"fifth":7,"fifthMoves":["P","L","R","D","D⁻¹"],"triads":{"maj":[0,4,7],"min":[0,3,7],"dim":[0,3,6],"aug":[0,4,8]},"quality":{"maj":"","min":"m","dim":"dim","aug":"aug"},"suffix":{"maj":"","min":"","dim":"°","aug":"+"},"flips":{"maj":{"P":[0,"min"],"L":[4,"min"],"R":[9,"min"]},"min":{"P":[0,"maj"],"L":[8,"maj"],"R":[3,"maj"]}},"chains":{"S":["L","P","R"],"N":["R","L","P"],"H":["P","L","P"]},"tours":{"LR":["L","R"],"PRLR":["P","R","L","R"],"PLPLRL":["P","L","P","L","R","L"],"PRPRPRLR":["P","R","P","R","P","R","L","R"],"PRPRLRLR":["P","R","P","R","L","R","L","R"]},"primeChain":["L","R","P"],"corners":["N","S","R′"],"flats":["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],"named":["P","L","R","S","N","H","R′"],"strong":[1,2,5,7,10,11],"moves":["same root","step","step","third","third","fourth or fifth","tritone","fourth or fifth","third","third","step","step"],"shapes":{"0000":{"kind":"subdued","name":"islands","label":"subdued loop","roles":["island","island","island","island"]},"0001":{"kind":"subdued","name":"islands","label":"subdued loop","roles":["destination","island","island","signpost"]},"0010":{"kind":"subdued","name":"islands","label":"subdued loop","roles":["island","island","signpost","destination"]},"0011":{"kind":"balanced","name":"Disc","label":"Disc loop","roles":["destination","island","signpost","connector"]},"0100":{"kind":"subdued","name":"islands","label":"subdued loop","roles":["island","signpost","destination","island"]},"0101":{"kind":"extreme","name":"signpost and destination","label":"extreme loop (signpost and destination)","roles":["destination","signpost","destination","signpost"]},"0110":{"kind":"balanced","name":"Disc","label":"Disc loop","roles":["island","signpost","connector","destination"]},"0111":{"kind":"balanced","name":"Cascade","label":"Cascade loop","roles":["destination","signpost","connector","connector"]},"1000":{"kind":"subdued","name":"islands","label":"subdued loop","roles":["signpost","destination","island","island"]},"1001":{"kind":"balanced","name":"Disc","label":"Disc loop","roles":["connector","destination","island","signpost"]},"1010":{"kind":"extreme","name":"signpost and destination","label":"extreme loop (signpost and destination)","roles":["signpost","destination","signpost","destination"]},"1011":{"kind":"balanced","name":"Cascade","label":"Cascade loop","roles":["connector","destination","signpost","connector"]},"1100":{"kind":"balanced","name":"Disc","label":"Disc loop","roles":["signpost","connector","destination","island"]},"1101":{"kind":"balanced","name":"Cascade","label":"Cascade loop","roles":["connector","connector","destination","signpost"]},"1110":{"kind":"balanced","name":"Cascade","label":"Cascade loop","roles":["signpost","connector","connector","destination"]},"1111":{"kind":"extreme","name":"all connectors","label":"extreme loop (all connectors)","roles":["connector","connector","connector","connector"]}},"shuttles":[null,"phrygian","supertonic","mediantal","mediantal","plagal",null,"quintal","submediantal","submediantal","subtonic",null],"aeolian":8,"modes":[{"name":"Locrian","steps":[0,1,3,5,6,8,10],"kinds":["dim","maj","min","min","maj","maj","min"],"tritone":[0,6],"fifths":[6,1,8,3,10,5,0]},{"name":"Phrygian","steps":[0,1,3,5,7,8,10],"kinds":["min","maj","maj","min","dim","maj","min"],"tritone":[1,7],"fifths":[1,8,3,10,5,0,7]},{"name":"minor","steps":[0,2,3,5,7,8,10],"kinds":["min","dim","maj","min","min","maj","maj"],"tritone":[2,8],"fifths":[8,3,10,5,0,7,2]},{"name":"Dorian","steps":[0,2,3,5,7,9,10],"kinds":["min","min","maj","maj","min","dim","maj"],"tritone":[3,9],"fifths":[3,10,5,0,7,2,9]},{"name":"Mixolydian","steps":[0,2,4,5,7,9,10],"kinds":["maj","min","dim","maj","min","min","maj"],"tritone":[4,10],"fifths":[10,5,0,7,2,9,4]},{"name":"major","steps":[0,2,4,5,7,9,11],"kinds":["maj","min","min","maj","maj","min","dim"],"tritone":[5,11],"fifths":[5,0,7,2,9,4,11]},{"name":"Lydian","steps":[0,2,4,6,7,9,11],"kinds":["maj","maj","min","dim","maj","min","min"],"tritone":[0,6],"fifths":[0,7,2,9,4,11,6]}],"raisedSeventh":[[7,"maj"],[11,"dim"]],"leanWords":{"harmonic minor":"leading tone","melodic minor":"raised 6th and 7th"},"names":{"Locrian":[["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"Phrygian":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"minor":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"Dorian":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"Mixolydian":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"major":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]],"Lydian":[["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","E♭","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","E♭","E","F","F♯","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","C♯","D","D♯","E","F","F♯","G","G♯","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"],["C","D♭","D","E♭","E","F","G♭","G","A♭","A","B♭","B"]]},"scales":{"major":[0,2,4,5,7,9,11],"Dorian":[0,2,3,5,7,9,10],"Phrygian":[0,1,3,5,7,8,10],"Lydian":[0,2,4,6,7,9,11],"Mixolydian":[0,2,4,5,7,9,10],"minor":[0,2,3,5,7,8,10],"Locrian":[0,1,3,5,6,8,10],"minor + leading tone":[0,2,3,5,7,8,10,11],"minor + raised 6th and 7th":[0,2,3,5,7,8,9,10,11],"harmonic minor":[0,2,3,5,7,8,11],"melodic minor":[0,2,3,5,7,9,11],"Phrygian dominant":[0,1,4,5,7,8,10],"Lydian dominant":[0,2,4,6,7,9,10],"Mixolydian ♭6":[0,2,4,5,7,8,10],"Dorian ♯4":[0,2,3,6,7,9,10],"harmonic major":[0,2,4,5,7,8,11],"double harmonic":[0,1,4,5,7,8,11],"Hungarian minor":[0,2,3,6,7,8,11],"altered":[0,1,3,4,6,8,10],"Locrian dominant":[0,1,4,5,6,8,10],"major pentatonic":[0,2,4,7,9],"minor pentatonic":[0,3,5,7,10],"blues":[0,3,5,6,7,10],"major blues":[0,2,3,4,7,9],"whole tone":[0,2,4,6,8,10],"diminished (half-whole)":[0,1,3,4,6,7,9,10],"diminished (whole-half)":[0,2,3,5,6,8,9,11]},"symmetric":{"augmented":[0,3,4,7,8,11],"augmented inverse":[0,1,4,5,8,9],"diminished (half-whole)":[0,1,3,4,6,7,9,10],"diminished (whole-half)":[0,2,3,5,6,8,9,11],"Messiaen mode 3":[0,2,3,4,6,7,8,10,11]},"scaleNetwork":{"families":{"diatonic":[0,2,4,5,7,9,11],"melodic minor":[0,2,3,5,7,9,11],"harmonic minor":[0,2,3,5,7,8,11],"harmonic major":[0,2,4,5,7,8,11]},"modeNames":{"diatonic":["major","Dorian","Phrygian","Lydian","Mixolydian","minor","Locrian"],"melodic minor":["melodic minor","Dorian ♭2","Lydian augmented","Lydian dominant","Mixolydian ♭6","Locrian ♮2","altered"],"harmonic minor":["harmonic minor","Locrian ♮6","major ♯5","Dorian ♯4","Phrygian dominant","Lydian ♯2","altered ♭♭7"],"harmonic major":["harmonic major","Dorian ♭5","Phrygian ♭4","Lydian ♭3","Mixolydian ♭2","Lydian augmented ♯2","Locrian ♭♭7"]},"sevenths":{"0,4,7,11":"maj7","0,4,7,10":"7","0,3,7,10":"m7","0,3,6,10":"m7♭5","0,3,6,9":"dim7","0,3,7,11":"m(maj7)","0,4,8,11":"maj7♯5","0,4,6,10":"7♭5","0,4,8,10":"7♯5","0,3,6,11":"m(maj7)♭5","0,4,6,11":"maj7♭5","0,3,8,11":"m(maj7)♯5"}},"pads":{"exquis":{"ur":4,"ul":3,"turns":0},"tonnetz":{"ur":4,"ul":-3,"turns":1}},"qualities":{"":{"tones":[0,4,7],"family":"major"},"m":{"tones":[0,3,7],"family":"minor"},"dim":{"tones":[0,3,6],"family":"diminished"},"aug":{"tones":[0,4,8],"family":"augmented"},"sus2":{"tones":[0,2,7],"family":"suspended"},"sus4":{"tones":[0,5,7],"family":"suspended"},"5":{"tones":[0,7],"family":"suspended"},"7":{"tones":[0,4,7,10],"family":"dominant"},"maj7":{"tones":[0,4,7,11],"family":"major"},"m7":{"tones":[0,3,7,10],"family":"minor"},"m7♭5":{"tones":[0,3,6,10],"family":"half-diminished"},"6":{"tones":[0,4,7,9],"family":"major"},"m6":{"tones":[0,3,7,9],"family":"minor"},"dim7":{"tones":[0,3,6,9],"family":"diminished"},"add9":{"tones":[0,2,4,7],"family":"major"}," (bass)":{"tones":[0],"family":null},"6/9":{"tones":[0,2,4,7,9],"family":"major"},"madd9":{"tones":[0,2,3,7],"family":"minor"},"9":{"tones":[0,2,4,7,10],"family":"dominant"},"13":{"tones":[0,4,7,9,10],"family":"dominant"},"maj9":{"tones":[0,2,4,7,11],"family":"major"},"maj13":{"tones":[0,4,7,9,11],"family":"major"},"maj7♯11":{"tones":[0,4,6,7,11],"family":"major"},"maj9♯11":{"tones":[0,2,4,6,7,11],"family":"major"},"m9":{"tones":[0,2,3,7,10],"family":"minor"},"m11":{"tones":[0,3,5,7,10],"family":"minor"},"7♭9":{"tones":[0,4,7,10,1],"family":"dominant"},"7sus4":{"tones":[0,5,7,10],"family":"suspended"},"m(maj7)":{"tones":[0,3,7,11],"family":"minor"},"7♯5":{"tones":[0,4,8,10],"family":"dominant"},"7♯9":{"tones":[0,4,7,10,3],"family":"dominant"},"7♭5":{"tones":[0,4,6,10],"family":"dominant"},"m(maj9)":{"tones":[0,3,7,11,2],"family":"minor"},"add11":{"tones":[0,4,7,5],"family":"major"},"11":{"tones":[0,4,7,10,2,5],"family":"dominant"}},"variations":{"rules":[{"id":"applied-v7","family":"adding","name":"applied V7","source":"Open Music Theory, version 2, \"Embellishing Chords\", p. 552; Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (9), p. 18","says":"Any chord can be preceded by its applied dominant seventh."},{"id":"ii-v","family":"adding","name":"ii-V","source":"Open Music Theory, version 2, \"ii-V-I\", pp. 546-547; \"Embellishing Chords\", pp. 551-552","says":"A chord can be preceded by its own ii-V, as a ii-V-I in its key; the ii m7 or ø7."},{"id":"applied-ii","family":"adding","name":"applied ii","source":"Open Music Theory, version 2, \"Embellishing Chords\", pp. 551-552; \"ii-V-I\", pp. 546-547","says":"A dominant-quality chord can be preceded by the m7 or ø7 chord a fifth above it, making a ii-V."},{"id":"diatonic-fifth","family":"adding","name":"the diatonic fifth","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (5), p. 18","says":"A chord can be prepared by the chord of the key a diatonic fifth above it, as in ii-V-I."},{"id":"plagal","family":"adding","name":"its IV (plagal)","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (13) and fn. 78, p. 19","says":"A chord can be prepared by its IV, a plagal step, rarer in jazz than in the blues."},{"id":"leading-tone-before","family":"adding","name":"leading-tone diminished chord","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (8), p. 18","says":"A chord can be prepared by the diminished chord on its leading note, a half step below it."},{"id":"iv-before-v","family":"adding","name":"IV before V","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (6), pp. 17-18","says":"The key's dominant can be prepared by IV (iv in a minor key)."},{"id":"flat-vi-before-v","family":"adding","name":"♭VI before V","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (7), pp. 17-18","says":"The key's dominant can be prepared by ♭VI (VI in a minor key)."},{"id":"common-tone-dim7","family":"adding","name":"common-tone diminished seventh","source":"Open Music Theory, version 2, \"Embellishing Chords\", p. 553; \"Common-Tone Chords\", pp. 473-474; Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (10), p. 19","says":"A major or dominant chord can be embellished by the diminished seventh chord that keeps its root, its other notes moving by step."},{"id":"applied-seventh","family":"replacing","name":"applied chord as a substitution","source":"Open Music Theory, version 2, \"Substitutions\", pp. 556-557","says":"In a move by fifth, the first chord can become the dominant seventh on its root, applied to the second."},{"id":"tritone","family":"replacing","name":"tritone substitution","source":"Open Music Theory, version 2, \"Substitutions\", p. 558; Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (18), p. 22","says":"A dominant seventh chord can be replaced by the dominant seventh chord a tritone away."},{"id":"mode-mixture","family":"replacing","name":"mode mixture","source":"Open Music Theory, version 2, \"Substitutions\", pp. 557-558, the minor iv, p. 609; Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (20), p. 23","says":"In a major key, a chord can be replaced by its minor-mode variant, with the same function: ii7 by iiø7, V7 by V7♭9, IV by iv."},{"id":"leading-tone","family":"replacing","name":"leading-tone chord","source":"Open Music Theory, version 2, \"Prolongation at Phrase Beginnings using the Leading-Tone Chord\", pp. 414-415","says":"The leading-tone chord can take the place of V or V7."},{"id":"ii-for-iv","family":"replacing","name":"ii in place of IV","source":"Open Music Theory, version 2, \"Predominant Seventh Chords\", p. 437; \"Four-Chord Schemas\", pp. 612-613","says":"ii shares IV's function before V and can take its place."},{"id":"flat-vii-for-v","family":"replacing","name":"backdoor dominant; ♭VII in place of V","source":"Rohrmeier, \"The Syntax of Jazz Harmony\", Music Theory and Analysis 7(1), 2020, rule (19), pp. 22-23; Open Music Theory, version 2, \"Modal Schemas\", p. 628","says":"A dominant seventh can become the backdoor dominant, a whole step below the major chord it goes to; ♭VII, with dominant function, can take the place of V."},{"id":"v-for-flat-vii","family":"replacing","name":"V in place of VII","source":"Open Music Theory, version 2, \"Four-Chord Schemas\", p. 616","says":"In a minor key, V can take the place of VII going to i: the same function, another colour."},{"id":"interrupted","family":"replacing","name":"interrupted cadence","source":"Tagg, Everyday Tonality II, p. 260","says":"After the dominant, the home chord can be replaced by a close chord, most often vi (VI in a minor key)."},{"id":"eleven","family":"replacing","name":"eleven chord","source":"Tagg, Everyday Tonality II, pp. 306, 350","says":"The eleven chord, IV or ii7 over the dominant's root, can take the place of a dominant."},{"id":"rotation","family":"rotating","name":"rotation","source":"Open Music Theory, version 2, \"Four-Chord Schemas\", pp. 612-613, 616","says":"A loop can start on another of its chords and go through the same succession."}],"steps":{"wholeStep":2,"majorThird":4,"fourth":5,"tritone":6,"fifth":7,"minorSeventh":10,"majorSeventh":11},"degrees":{"home":0,"ii":2,"iv":5,"v":7,"flatVi":8,"vi":9,"flatVii":10,"minorIv":2,"minorV":4,"minorVi":5,"minorVii":7,"minorHome":9},"diatonic":[[0,"","maj7"],[2,"m","m7"],[4,"m","m7"],[5,"","maj7"],[7,"","7"],[9,"m","m7"],[11,"dim","m7♭5"]],"scaleFifth":4,"beforeV":{"iv-before-v":["IV","iv"],"flat-vi-before-v":["♭VI","VI"]},"otherForm":{"m7":"its ii as in a major key","m7♭5":"its ii as in a minor key"},"letters":{"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11},"named":["","m","dim","aug","sus2","sus4","5","7","maj7","m7","m7♭5","6","m6","dim7","add9","6/9","madd9","9","13","maj9","maj13","maj7♯11","maj9♯11","m9","m11","7♭9","7sus4","m(maj7)","7♯5","7♯9","7♭5","m(maj9)","add11","11"],"spellings":{"maj":"","M":"","Ma":"","Maj":"","min":"m","mi":"m","-":"m","ø":"m7♭5","ø7":"m7♭5","°":"dim","o":"dim","°7":"dim7","o7":"dim7","+":"aug","+5":"aug","sus":"sus4","+7":"7♯5","aug7":"7♯5","7+":"7♯5","7+5":"7♯5","7aug":"7♯5","7-5":"7♭5","-7♭5":"m7♭5","min7♭5":"m7♭5","mi7♭5":"m7♭5","m7-5":"m7♭5","mM7":"m(maj7)","mmaj7":"m(maj7)","-maj7":"m(maj7)","minmaj7":"m(maj7)","mΔ7":"m(maj7)","-Δ7":"m(maj7)","7sus":"7sus4","2":"sus2","4":"sus4","69":"6/9","6(9)":"6/9","add2":"add9","m(add9)":"madd9","-add9":"madd9","minadd9":"madd9"},"prefixes":[["Maj","maj"],["Ma","maj"],["min","m"],["mi","m"],["-","m"]],"mixture":{"2":{"m":"dim","m7":"m7♭5"},"7":{"7":"7♭9","9":"7♭9"},"5":{"":"m","maj7":"m7","maj9":"m9"}},"minorOf":{"":"m","maj7":"m7","maj9":"m9"},"majorOf":{"m":"","m7":"maj7","m9":"maj7"},"what":{"applied-v7":"the applied V7 of {target}","applied-ii":"the applied ii of {target}","ii-v":"the ii-V of {target}","common-tone-dim7":"the common-tone diminished seventh of {target}","diatonic-fifth":"the diatonic fifth of {target}","plagal":"the IV of {target}, a plagal step","leading-tone-before":"the leading-tone diminished chord of {target}","iv-before-v":"{numeral} before V","flat-vi-before-v":"{numeral} before V","applied-seventh":"the dominant seventh on its root, applied to {after}","tritone":"its tritone substitute","mode-mixture":"its minor-mode variant, by mode mixture","leading-tone":"the leading-tone chord of {after}","ii-for-iv":"ii in place of IV","interrupted":"the interrupted cadence, {numeral}","eleven":"the eleven chord on its root"},"rungs":["triads","sevenths","ii-v","tritone","ninths"],"ninthOf":{"maj7":"maj9","m7":"m9","7":"9"},"starts":[{"name":"Home, then IV","loop":false,"minor":false,"tri":[[0,"",null],[5,"",null]],"sev":[[0,"maj7",null],[5,"maj7",null]],"col":[[0,"maj9",null],[5,"maj9",null]]},{"name":"I vi IV V, as a loop","loop":true,"minor":false,"tri":[[0,"",null],[9,"m",null],[5,"",null],[7,"",null]],"sev":[[0,"maj7",null],[9,"m7",null],[5,"maj7",null],[7,"7",null]],"col":[[0,"maj9",null],[9,"m9",null],[5,"maj9",null],[7,"9",null]]},{"name":"ii V I","loop":false,"minor":false,"tri":[[2,"m",null],[7,"",null],[0,"",null]],"sev":[[2,"m7",null],[7,"7",null],[0,"maj7",null]],"col":[[2,"m9",null],[7,"13",null],[0,"maj9",null]]},{"name":"I V vi IV, as a loop","loop":true,"minor":false,"tri":[[0,"",null],[7,"",null],[9,"m",null],[5,"",null]],"sev":[[0,"maj7",null],[7,"7",null],[9,"m7",null],[5,"maj7",null]],"col":[[0,"maj9",null],[7,"9",null],[9,"m9",null],[5,"maj9",null]]},{"name":"i iv V in a minor key, as a loop","loop":true,"minor":true,"tri":[[9,"m",null],[2,"m",null],[4,"",null]],"sev":[[9,"m7",null],[2,"m7",null],[4,"7",null]],"col":[[9,"m9",null],[2,"m9",null],[4,"7♭9",null]]}]},"applied":{"kinds":["applied dominant","tritone substitute","backdoor dominant","applied ii"],"words":{"applied dominant":"the applied dominant of","tritone substitute":"the tritone substitute of the dominant of","backdoor dominant":"the backdoor dominant of","applied ii":"the ii of"},"marks":{"applied dominant":"V of","tritone substitute":"tritone sub of V of","backdoor dominant":"backdoor dominant of","applied ii":"ii of"},"left":"Left without the applied chords","across":"across","steps":{"halfUp":1,"halfDown":11,"wholeStep":2,"majorThird":4,"fourth":5,"fifth":7,"minorSeventh":10,"majorSeventh":11},"homeRoot":0,"minorHome":9},"waiting":{"places":{"fifth":1,"fourth":-1,"whole step":2,"major third":4,"minor third":-3,"leading tone":5,"flat two":-5,"minor seventh":-2,"major sixth":3,"flat six":-4,"tritone":6,"chromatic half step":7},"familyPlaces":{"maj":[0,4,1],"min":[0,-3,1],"dim":[0,-3,-6]},"seventhPlace":{"":null,"7":-2,"maj7":5,"m7":-2,"ø7":-2,"°7":-9},"modes":{"lydian":0,"major":-1,"mixolydian":-2,"dorian":-3,"minor":-4,"phrygian":-5},"tonicFamily":{"lydian":"maj","major":"maj","mixolydian":"maj","dorian":"min","minor":"min","phrygian":"min"},"popSteps":[[-1,0,"plagal"],[-2,0,"♭VII → I"],[-4,-2,"♭VI → ♭VII"],[2,-1,"II → IV"],[-2,-1,"♭VII → IV"]],"cadential":["V/X","vii°/X","tritone sub"],"clocks":{"12":[12,7],"19":[19,11],"31":[31,18]},"letters":"FCGDAEB","familySevenths":{"maj":["","7","maj7"],"min":["","m7"],"dim":["","ø7","°7"]},"quality":{"maj:":"","maj:7":"7","maj:maj7":"maj7","min:":"m","min:m7":"m7","dim:":"dim","dim:ø7":"m7♭5","dim:°7":"dim7"},"twelveTriads":{"maj":[0,4,7],"min":[0,3,7],"dim":[0,3,6]}},"harmonyTree":{"rhythm":[1.1513588893526812,2.402413494081063,3.321928094887362,4.058893689053568,5.058893689053568,5.643856189774724],"strongest":5,"costs":{"rule":1.0,"unexplained":6.0,"rhythm":1.0}},"shapeTables":{"groups":{"three notes":["","m","dim","aug","sus2","sus4"],"four notes":["maj7","7","m7","m7♭5","dim7","m(maj7)","6","m6","add9"],"extensions":["9","maj9","m9","11","13"]},"shown":{"dim":"°","aug":"+","m7♭5":"ø7","dim7":"°7"},"words":{"":"major","m":"minor","dim":"diminished","aug":"augmented","sus2":"sus2","sus4":"sus4","maj7":"major seventh","7":"dominant seventh","m7":"minor seventh","m7♭5":"half-diminished seventh","dim7":"diminished seventh","m(maj7)":"minor-major seventh","6":"sixth","m6":"minor sixth","add9":"added ninth","9":"ninth","maj9":"major ninth","m9":"minor ninth","11":"eleventh","13":"thirteenth"},"suffix":{"":"","m":"","dim":"°","aug":"+","sus2":"sus2","sus4":"sus4","maj7":"maj7","7":"7","m7":"7","m7♭5":"ø7","dim7":"°7","m(maj7)":"(maj7)","6":"6","m6":"6","add9":"add9","9":"9","maj9":"maj9","m9":"9","11":"11","13":"13"},"kind":{"":"maj","m":"min","dim":"dim","aug":"aug","sus2":"maj","sus4":"maj","maj7":"maj","7":"maj","m7":"min","m7♭5":"dim","dim7":"dim","m(maj7)":"min","6":"maj","m6":"min","add9":"maj","9":"maj","maj9":"maj","m9":"min","11":"maj","13":"maj"},"reach":3,"progressions":[{"name":"ii7 V7 Imaj7","chords":[[2,"m7"],[7,"7"],[0,"maj7"]]},{"name":"ii7 ♭II7 Imaj7","chords":[[2,"m7"],[1,"7"],[0,"maj7"]]},{"name":"Imaj7 IVmaj7 viiø7 iii7 vi7 ii7 V7 Imaj7","chords":[[0,"maj7"],[5,"maj7"],[11,"m7♭5"],[4,"m7"],[9,"m7"],[2,"m7"],[7,"7"],[0,"maj7"]]},{"name":"I ♯i°7 ii7","chords":[[0,""],[1,"dim7"],[2,"m7"]]},{"name":"Vsus4 V I","chords":[[7,"sus4"],[7,""],[0,""]]}],"forms":[{"name":"Imaj7 vi7 ii7 V7","chords":[[0,"maj7"],[9,"m7"],[2,"m7"],[7,"7"],[0,"maj7"]]},{"name":"Imaj7 VI7 ii7 V7","chords":[[0,"maj7"],[9,"7"],[2,"m7"],[7,"7"],[0,"maj7"]]},{"name":"Imaj7 ♭III7 ii7 ♭II7","chords":[[0,"maj7"],[3,"7"],[2,"m7"],[1,"7"],[0,"maj7"]]},{"name":"III7 VI7 II7 V7 Imaj7","chords":[[4,"7"],[9,"7"],[2,"7"],[7,"7"],[0,"maj7"]]},{"name":"Coltrane changes","chords":[[2,"m7"],[3,"7"],[8,"maj7"],[11,"7"],[4,"maj7"],[7,"7"],[0,"maj7"]]},{"name":"Rhythm changes, A and bridge","chords":[[0,"maj7"],[9,"m7"],[2,"m7"],[7,"7"],[0,"maj7"],[9,"m7"],[2,"m7"],[7,"7"],[0,"maj7"],[0,"7"],[5,"maj7"],[5,"m7"],[0,"maj7"],[9,"m7"],[2,"m7"],[7,"7"],[4,"7"],[9,"7"],[2,"7"],[7,"7"],[0,"maj7"]]}],"upper":[["II",2,""],["♭III",3,""],["♭V",6,""],["♭VI",8,""],["VI",9,""],["i",0,"m"],["♭ii",1,"m"],["♭iii",3,"m"],["♯iv",6,"m"]],"gollin":{"axes":[4,7,10],"shapes":["7","m7♭5"]},"blues":{"forms":[{"name":"Basic blues","bars":[[[0,"7"]],[[0,"7"]],[[0,"7"]],[[0,"7"]],[[5,"7"]],[[5,"7"]],[[0,"7"]],[[0,"7"]],[[7,"7"]],[[5,"7"]],[[0,"7"]],[[0,"7"]]]},{"name":"Quick change","bars":[[[0,"7"]],[[5,"7"]],[[0,"7"]],[[0,"7"]],[[5,"7"]],[[5,"7"]],[[0,"7"]],[[0,"7"]],[[7,"7"]],[[5,"7"]],[[0,"7"]],[[7,"7"]]]},{"name":"Minor blues","bars":[[[0,"m7"]],[[0,"m7"]],[[0,"m7"]],[[0,"7"]],[[5,"m7"]],[[5,"m7"]],[[0,"m7"]],[[0,"m7"]],[[8,"7"]],[[7,"7"]],[[0,"m7"]],[[7,"7"]]]},{"name":"Jazz blues","bars":[[[0,"7"]],[[5,"7"]],[[0,"7"]],[[7,"m7"],[0,"7"]],[[5,"7"]],[[6,"dim7"]],[[0,"7"]],[[9,"7"]],[[2,"m7"]],[[7,"7"]],[[0,"7"],[9,"7"]],[[2,"m7"],[7,"7"]]]},{"name":"Bebop blues","bars":[[[0,"7"]],[[5,"7"]],[[0,"7"]],[[1,"m7"],[6,"7"]],[[5,"7"]],[[5,"m7"],[10,"7"]],[[4,"m7"],[9,"m7"]],[[3,"m7"],[8,"7"]],[[2,"m7"]],[[7,"7"]],[[0,"7"],[9,"7"]],[[2,"m7"],[7,"7"]]]},{"name":"Bird blues","bars":[[[0,"maj7"]],[[11,"m7♭5"],[4,"7"]],[[9,"m7"],[8,"7"]],[[7,"m7"],[0,"7"]],[[5,"7"]],[[5,"m7"],[10,"7"]],[[4,"m7"],[9,"7"]],[[3,"m7"],[8,"7"]],[[2,"m7"]],[[7,"7"]],[[0,""],[9,"7"]],[[2,"m7"],[7,"7"]]]}],"scales":["blues","major blues"]}},"modeTables":{"references":["minor","major"],"mixtureLoops":[{"name":"I IV V","chords":[[0,""],[5,""],[7,""]]},{"name":"I V vi IV","chords":[[0,""],[7,""],[9,"m"],[5,""]]},{"name":"I ♭VII IV","chords":[[0,""],[10,""],[5,""]]},{"name":"I V IV ♭VII","chords":[[0,""],[7,""],[5,""],[10,""]]},{"name":"I iv","chords":[[0,""],[5,"m"]]},{"name":"I ♭VI ♭VII","chords":[[0,""],[8,""],[10,""]]},{"name":"I v ii iv","chords":[[0,""],[7,"m"],[2,"m"],[5,"m"]]},{"name":"I II IV","chords":[[0,""],[2,""],[5,""]]},{"name":"i ♭VI ♭III ♭VII","chords":[[0,"m"],[8,""],[3,""],[10,""]]},{"name":"i IV","chords":[[0,"m"],[5,""]]},{"name":"i ♭II","chords":[[0,"m"],[1,""]]},{"name":"I ♭III IV","chords":[[0,""],[3,""],[5,""]]},{"name":"I ♭III IV V ♭VII","chords":[[0,""],[3,""],[5,""],[7,""],[10,""]]},{"name":"I II III V VI","chords":[[0,""],[2,""],[4,""],[7,""],[9,""]]},{"name":"I II IV V ♭VII","chords":[[0,""],[2,""],[5,""],[7,""],[10,""]]},{"name":"I ♭III IV ♭VI ♭VII","chords":[[0,""],[3,""],[5,""],[8,""],[10,""]]},{"name":"I II IV V VI","chords":[[0,""],[2,""],[5,""],[7,""],[9,""]]}],"lineLows":[-6,-5,-4,-3],"lineLow":-5,"sectionPairs":[["Mixolydian verse, major chorus","I ♭VII IV","I IV V"],["rarer: major verse, flat-side chorus","I IV V","I ♭VI ♭VII"],["minor verse, major chorus","i ♭VI ♭III ♭VII","I V vi IV"]],"pentatonicTriads":[["Pentatonic 1 (minor)","I ♭III IV V ♭VII"],["Pentatonic 2 (major)","I II III V VI"],["Pentatonic 3","I II IV V ♭VII"],["Pentatonic 4","I ♭III IV ♭VI ♭VII"],["Pentatonic 5","I II IV V VI"]],"lerdahlRegions":[["I",0,false,0],["i",0,true,7],["♭II",1,false,23],["♯i",1,true,23],["II",2,false,14],["ii",2,true,10],["♭III",3,false,14],["♭iii",3,true,21],["III",4,false,16],["iii",4,true,9],["IV",5,false,7],["iv",5,true,14],["♯IV",6,false,30],["♯iv",6,true,21],["V",7,false,7],["v",7,true,14],["♭VI",8,false,16],["♭vi",8,true,23],["VI",9,false,14],["vi",9,true,7],["♭VII",10,false,14],["♭vii",10,true,21],["VII",11,false,23],["vii",11,true,16]],"kkQuoted":[[7,false,591],[5,false,591],[9,true,651],[0,true,511],[4,true,536]],"cohnLerdahl":[[7,false,7],[5,false,7],[9,true,7],[0,true,7],[4,true,9]]}};

export const N = TABLES.clock;   // notes to the octave of every table
export const KINDS = /** @type {Kind[]} */ (Object.keys(TABLES.triads));   // maj, min, dim, aug: theory.TRIAD_KINDS' order
export const NAMES = TABLES.names, MODES = TABLES.modes;
export const SHARPS = TABLES.sharps, NUMERALS = TABLES.numerals, MAJOR = TABLES.major, STRONG = TABLES.strong,
  MOVES = TABLES.moves, TRIADS = TABLES.triads, PAD_LAYOUTS = TABLES.pads;

// ---------------------------------------------------------------- notes and distances (any clock)
/** @type {(note: number, distance: number, n?: number) => number} */
export const up = (note, distance, n = N) => (((note + distance) % n) + n) % n;
/** @type {(low: number, high: number, n?: number) => number} */
export const between = (low, high, n = N) => (((high - low) % n) + n) % n;
/** @param {number} midi */
export const pc = (midi) => up(0, midi);
/** @param {number} midi */
export const octave = (midi) => Math.floor(midi / N) - 1;   // MIDI's octaves: 60 is C4
/** @type {(midi: number, names?: string[]) => string} */
export const noteName = (midi, names = TABLES.sharps) => names[pc(midi)] + octave(midi);

// ---------------------------------------------------------------- triads and flips
/** @type {(root: number, kind: Kind) => number[]} */
export const chordNotes = (root, kind) => TABLES.triads[kind].map((d) => up(root, d));
/** @type {(names: string[], root: number, kind: Kind) => string} */
export const chordName = (names, root, kind) => names[root] + TABLES.quality[kind];
/** @param {number} root  @param {"maj" | "min"} kind  @param {Flip} letter  @returns {Chord} */
export function flip(root, kind, letter) {
  const [d, to] = TABLES.flips[kind][letter];
  return [up(root, d), to];
}
// The cycle two flips walk from a major or minor triad, first flip first, until it comes back (triads.cycle): P and L
// 6 chords, P and R 8, L and R all 24
/** @param {Flip} first  @param {Flip} second  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function cycle(first, second, root, kind) {
  /** @type {Chord[]} */
  const met = [[root, kind]];
  let t = flip(root, kind, first);
  while (t[0] !== root || t[1] !== kind) {
    met.push(t);
    t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), (met.length - 1) % 2 ? second : first);
  }
  return met;
}
// The cycles of two flips that hold the 24 triads, each from the first triad not met yet, C, Cm, C♯... (triads.cycles)
/** @param {Flip} first  @param {Flip} second  @returns {Chord[][]} */
export function cycles(first, second) {
  /** @type {Chord[][]} */
  const split = [];
  for (let r = 0; r < N; r++) for (const k of /** @type {("maj" | "min")[]} */ (["maj", "min"]))
    if (!split.some((c) => c.some(([x, y]) => x === r && y === k))) split.push(cycle(first, second, r, k));
  return split;
}
// The notes of chord a that chord b holds too, and those it has not, in a's order (triads.held and leaving)
/** @type {(a: Chord, b: Chord) => number[]} */
export const held = (a, b) => chordNotes(...a).filter((x) => chordNotes(...b).includes(x));
/** @type {(a: Chord, b: Chord) => number[]} */
export const leaving = (a, b) => chordNotes(...a).filter((x) => !chordNotes(...b).includes(x));

// ---------------------------------------------------------------- three more flips; the augmented triads between the cycles
// Open Music Theory, "Neo-Riemannian Triadic Progressions", pp. 512-522 (the names, the closeness in half steps, the
// Weitzmann regions, the Cube Dance); the rules are triads.py's, proved in spec/lean/MusicSpec/Augmented.lean.
// S, N or H of a major or minor triad: its chain of P, L, R, first flip first (S: C, Em, E, C♯m)
/** @param {number} root  @param {"maj" | "min"} kind  @param {More} letter  @returns {Chord} */
export function more(root, kind, letter) {
  /** @type {Chord} */
  let t = [root, kind];
  for (const f of TABLES.chains[letter]) t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  return t;
}
// R′ of a major or minor triad: its chain of three flips (triads.R_prime, R_PRIME_CHAIN): C to Gm, keeping G. R′ and
// sharing below are proved in spec/lean/MusicSpec/Sharing.lean.
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export function rPrime(root, kind) {
  /** @type {Chord} */
  let t = [root, kind];
  for (const f of TABLES.primeChain) t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  return t;
}
// The 12 triads that share a note with one (triads.sharing): its flips P, L, R (two notes kept, a side of its triangle),
// then by its root, third and fifth in turn the three that keep that note alone, the one of the other kind (N, S, R′)
// first, then the two of its kind in TRIAD_CHORDS' order, each named by its word of two flips. From C: Cm P, Em L, Am R,
// Fm N, F RL, A♭ PL, C♯m S, E LP, A RP, Gm R′, E♭ PR, G LR. The words reach chords keeping one note on 12 notes only.
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Sharing[]} */
export function sharing(root, kind) {
  /** @type {Flip[]} */
  const flips = ["P", "L", "R"];
  /** @type {(t: Chord, f: Flip) => Chord} */
  const step = (t, f) => flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f);
  /** @type {(c: string) => Chord} */
  const corner = (c) => (c in TABLES.chains ? more(root, kind, /** @type {More} */ (c)) : rPrime(root, kind));
  /** @type {[string, Chord][]} */
  const moves = [...flips.map((f) => /** @type {[string, Chord]} */ ([f, step([root, kind], f)])),
    ...TABLES.corners.map((c) => /** @type {[string, Chord]} */ ([c, corner(c)])),
    ...flips.flatMap((a) => flips.filter((b) => b !== a).map((b) => /** @type {[string, Chord]} */ ([a + b, step(step([root, kind], a), b)])))];
  const own = chordNotes(root, kind), at = (/** @type {Chord} */ c) => TRIAD_CHORDS.findIndex((t) => sameChord(t, c));
  const found = moves.map(([name, chord]) => ({ chord, kept: held([root, kind], chord), name }));
  /** @type {(s: Sharing) => number[]} */
  const order = (s) => [-s.kept.length, s.kept.length === 1 ? own.indexOf(s.kept[0]) : -1, Number(s.chord[1] === kind),
    s.kept.length === 1 ? at(s.chord) : 0];
  // Array sort keeps the order above among equals: P, L, R
  return found.sort((a, b) => { const x = order(a), y = order(b), i = x.findIndex((v, j) => v !== y[j]); return i < 0 ? 0 : x[i] - y[i]; });
}
/** @type {Chord[]} the 24 major and minor triads, C, Cm, C♯, C♯m... (triads.TRIADS) */
export const TRIAD_CHORDS = [...Array(N).keys()].flatMap((r) => [/** @type {Chord} */ ([r, "maj"]), /** @type {Chord} */ ([r, "min"])]);
// As many augmented triads as half steps in a major third (the augmented triad's own step), each named by its low note
/** @type {Chord[]} */
export const AUGMENTED = [...Array(TABLES.triads.aug[1]).keys()].map((k) => /** @type {Chord} */ ([k, "aug"]));
/** @type {Chord[]} the Cube Dance's 28 chords: the triads, then the augmented triads (triads.DANCE) */
export const DANCE = [...TRIAD_CHORDS, ...AUGMENTED];
/** @type {(a: Chord, b: Chord) => boolean} */
const sameChord = (a, b) => a[0] === b[0] && a[1] === b[1];
// Chords of any size (triads.step, pairings, steps_apart, largest_apart, voices; the same size proved in
// spec/lean/MusicSpec/Shapes.lean for every clock). How far one voice goes from x to y, the shorter way round
/** @param {number} x  @param {number} y  @returns {number} */
export const step = (x, y) => Math.min(between(x, y), between(y, x));
// Every order of a list, in itertools' order (permutations)
/** @template T  @param {T[]} xs  @returns {T[][]} */
const orders = (xs) => (xs.length < 2 ? [xs] : xs.flatMap((x, i) => orders([...xs.slice(0, i), ...xs.slice(i + 1)]).map((r) => [x, ...r])));
// Every choice of k of a list, repeats allowed, in itertools' order (combinations_with_replacement)
/** @template T  @param {T[]} xs  @param {number} k  @param {number} [from]  @returns {T[][]} */
const choices = (xs, k, from = 0) => (k === 0 ? [[]] : xs.slice(from).flatMap((x, i) => choices(xs, k - 1, from + i).map((r) => [x, ...r])));
// Every way to lead the voices of the notes xs to the notes ys, as pairs [from, to] in xs' order: with as many notes
// in each, every order of ys; with fewer in one, some of its notes doubled first (triads.pairings)
/** @param {number[]} xs  @param {number[]} ys  @returns {[number, number][][]} */
export function pairings(xs, ys) {
  const zip = (/** @type {number[]} */ f, /** @type {number[]} */ o) => f.map((x, i) => /** @type {[number, number]} */ ([x, o[i]]));
  if (xs.length <= ys.length)
    return choices(xs, ys.length - xs.length).flatMap((more) => orders(ys).map((o) => zip([...xs, ...more], o)));
  return choices(ys, xs.length - ys.length).flatMap((more) => orders([...ys, ...more]).map((o) => zip(xs, o)));
}
// The fewest half steps the voices move in all from xs to ys, the best pairing (triads.steps_apart): Cmaj7 to Am7 2
/** @param {number[]} xs  @param {number[]} ys  @returns {number} */
export const stepsApart = (xs, ys) => Math.min(...pairings(xs, ys).map((p) => p.reduce((sum, [x, y]) => sum + step(x, y), 0)));
// How far the voice that moves most goes, the pairing taken that makes this least (triads.largest_apart)
/** @param {number[]} xs  @param {number[]} ys  @returns {number} */
export const largestApart = (xs, ys) => Math.min(...pairings(xs, ys).map((p) => Math.max(...p.map(([x, y]) => step(x, y)))));
// The fewest half steps the notes of a move in all to b's, each note paired with one and moved the shorter way, the best
// pairing taken (triads.half_steps): C to Cm 1, C to Am 2, C to A♭m 3, C to D 6
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export const halfSteps = (a, b) => stepsApart(chordNotes(...a), chordNotes(...b));
// The triads one half step from the augmented triad on `low`, its Weitzmann region (C+: C, C♯m, E, Fm, A♭, Am)
/** @param {number} low  @returns {Chord[]} */
export const region = (low) => TRIAD_CHORDS.filter((t) => halfSteps(t, [low, "aug"]) === 1);
// The augmented triad whose region holds a triad (C+ for C, E♭+ for Cm)
/** @param {Chord} t  @returns {Chord} */
export const regionOf = (t) => /** @type {Chord} */ (AUGMENTED.find((a) => region(a[0]).some((u) => sameChord(u, t))));
// The chords of the Cube Dance one half step away, in DANCE's order (C: Cm, Em, C+; C+: its region)
/** @param {Chord} c  @returns {Chord[]} */
export const danceNeighbours = (c) => DANCE.filter((d) => halfSteps(c, d) === 1);
// Each augmented triad in turn from C+, with the P and L cycle of its region's major triads (triads.ring): C+, E♭+, D+, D♭+
/** @returns {[Chord, Chord[]][]} */
export function ring() {
  /** @type {[Chord, Chord[]][]} */
  const out = [];
  let a = AUGMENTED[0];
  while (!out.length || !sameChord(a, out[0][0])) {
    const major = /** @type {Chord} */ (region(a[0]).find((t) => t[1] === "maj"));
    const c = cycle("P", "L", major[0], "maj");
    out.push([a, c]);
    a = regionOf(/** @type {Chord} */ (c.find((t) => t[1] === "min")));
  }
  return out;
}
// A shortest way from a to b along the Cube Dance, both ends included: each step the first neighbour one half step
// nearer (triads.path): C to Am is C, C+, Am
/** @param {Chord} a  @param {Chord} b  @returns {Chord[]} */
export function dancePath(a, b) {
  const out = [a];
  while (!sameChord(out[out.length - 1], b)) {
    const here = halfSteps(out[out.length - 1], b);
    out.push(/** @type {Chord} */ (danceNeighbours(out[out.length - 1]).find((d) => halfSteps(d, b) === here - 1)));
  }
  return out;
}
// The chords the flips of `word` meet in turn from a triad until it comes back (triads.walk): P, L, R from C walk the
// six that hold C
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function walk(word, root, kind) {
  /** @type {Chord[]} */
  const met = [[root, kind]];
  let t = flip(root, kind, word[0]);
  while (!sameChord(t, [root, kind])) {
    met.push(t);
    t = flip(t[0], /** @type {"maj" | "min"} */ (t[1]), word[(met.length - 1) % word.length]);
  }
  return met;
}
// Tours: every triad once, one flip at a time, and home again (triads.met, is_tour, TOURS, tour_moves, tour,
// is_triad_tour, major_keys, key_stretch; proved in spec/lean/MusicSpec/Tours.lean, the last two tested only). A walk on
// any graph of chords: `step(move, chord)` the chord a move leads to. met: the chords it meets, the start first, the
// last move's chord not listed
/** @template C, M  @param {(m: M, c: C) => C} step  @param {M[]} moves  @param {C} start  @returns {C[]} */
export function met(step, moves, start) {
  /** @type {C[]} */
  const out = [];
  let t = start;
  for (const m of moves) { out.push(t); t = step(m, t); }
  return out;
}
// The walk meets each of `chords` exactly once, as many as there are, and its last move leads back to the start;
// `same` tells two chords apart (sameChord for [root, kind])
/** @template C, M  @param {(m: M, c: C) => C} step  @param {C[]} chords  @param {M[]} moves  @param {C} start
    @param {(a: C, b: C) => boolean} same  @returns {boolean} */
export function isTour(step, chords, moves, start, same) {
  const seen = met(step, moves, start);
  let t = start;
  for (const m of moves) t = step(m, t);
  return seen.length === chords.length && seen.every((c, i) => !seen.slice(0, i).some((d) => same(c, d)))
    && chords.every((c) => seen.some((d) => same(c, d))) && same(t, start);
}
// The five words of the guide's tours, by name ("PRLR": ["P", "R", "L", "R"]: triads.TOURS)
/** @type {Record<string, Flip[]>} */
export const TOURS = TABLES.tours;
const flipStep = (/** @type {Flip} */ f, /** @type {Chord} */ c) => flip(c[0], /** @type {"maj" | "min"} */ (c[1]), f);
// A word taken in turn until it has made as many moves as there are triads (P R L R six times); a word whose length
// does not divide 24 makes fewer, and tours from nowhere
/** @param {Flip[]} word  @returns {Flip[]} */
export const tourMoves = (word) => Array.from({ length: Math.floor(TRIAD_CHORDS.length / word.length) }, () => word).flat();
// The triads the word's tour meets from a triad: P R L R from C, C Cm E♭ Gm B♭ B♭m D♭ Fm A♭...
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export const tour = (word, root, kind) => met(flipStep, tourMoves(word), /** @type {Chord} */ ([root, kind]));
// The word visits the 24 triads once from the triad and comes back to it
/** @param {Flip[]} word  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export const isTriadTour = (word, root, kind) => isTour(flipStep, TRIAD_CHORDS, tourMoves(word), /** @type {Chord} */ ([root, kind]), sameChord);
// The major keys whose scale holds every note of the chords, by tonic from C: Dm F Am C in C and F major, [0, 5]
/** @param {Chord[]} chords  @returns {number[]} */
export function majorKeys(chords) {
  return [...Array(N).keys()].filter((k) => chords.every((c) => chordNotes(...c).every((x) => TABLES.major.includes(between(k, x)))));
}
// The longest stretch of the chords ending at `end` inside one major key, at least three: [its first index, the key],
// of the keys holding it the one whose home chord comes latest in it, else the first from C; null when the three
// chords ending at `end` share no key
/** @param {Chord[]} chords  @param {number} end  @returns {[number, number] | null} */
export function keyStretch(chords, end) {
  let first = end;
  while (first > 0 && majorKeys(chords.slice(first - 1, end + 1)).length) first -= 1;
  const keys = majorKeys(chords.slice(first, end + 1));
  if (end - first < 2 || !keys.length) return null;
  const last = (/** @type {number} */ k) => {
    for (let i = end; i >= first; i--) if (sameChord(chords[i], [k, "maj"])) return i;
    return -1;
  };
  const homes = keys.filter((k) => last(k) >= 0);
  return [first, homes.length ? homes.reduce((a, b) => (last(b) > last(a) ? b : a)) : keys[0]];
}
// H, the far side of the cycle (triads.all_half_steps, hexatonic, faces, joined, opposite; proved in
// spec/lean/MusicSpec/Pole.lean). The triads every note of a triad reaches by one half step, each note to a different
// one, in TRIAD_CHORDS' order: a half step up, a half step down and H, the only one of the other kind (C: C♯, A♭m, B)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function allHalfSteps(root, kind) {
  const xs = chordNotes(root, kind);
  return TRIAD_CHORDS.filter((u) => {
    const [p, q, r] = chordNotes(...u);
    return [[p, q, r], [p, r, q], [q, p, r], [q, r, p], [r, p, q], [r, q, p]]
      .some((ys) => xs.every((x, i) => Math.min(between(x, ys[i]), between(ys[i], x)) === 1));
  });
}
// The six notes of a triad's P and L cycle, rising from C (C E♭ E G A♭ B for C)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {number[]} */
export const hexatonic = (root, kind) =>
  [...new Set(cycle("P", "L", root, kind).flatMap((c) => chordNotes(...c)))].sort((a, b) => a - b);
// The faces of the octahedron of its six notes: the chords of the Cube Dance whose notes all lie in them, in DANCE's
// order; the cycle's six triads and two augmented triads (C: C, Cm, E, Em, A♭, A♭m, C+, E♭+)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord[]} */
export function faces(root, kind) {
  const six = hexatonic(root, kind);
  return DANCE.filter((c) => chordNotes(...c).every((x) => six.includes(x)));
}
// Two notes of the cycle joined on its octahedron: different, and held by one of its faces
/** @param {number} x  @param {number} y  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export const joined = (x, y, root, kind) =>
  x !== y && faces(root, kind).some((f) => chordNotes(...f).includes(x) && chordNotes(...f).includes(y));
// The note of the cycle opposite x (one of its six): the one other note not joined to it, a half step away (C: B)
/** @param {number} x  @param {number} root  @param {"maj" | "min"} kind  @returns {number} */
export const opposite = (x, root, kind) =>
  /** @type {number} */ (hexatonic(root, kind).find((y) => y !== x && !joined(x, y, root, kind)));
// The chords a half step away (triads.largest_step, NEAR, near; proved in spec/lean/MusicSpec/Near.lean). How far the
// note that moves most goes from a to b, the pairing taken that makes this least: C to Cm 1, C to A♭m 1, C to Am 2
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export const largestStep = (a, b) => largestApart(chordNotes(...a), chordNotes(...b));
// The triads other than [root, kind] reached by the moves of triads.NEAR (P, L, R, S, N, PL, LP, H, a half step up +½
// and down −½) with every note moving at most `each` half steps and all at most `total`, by half steps in all, then in
// that order. From C, near(0, "maj", 1, 3): Cm P, Em L, C♯m S, Fm N, A♭ PL, E LP, A♭m H, C♯ +½, B −½
/** @param {number} root  @param {"maj" | "min"} kind  @param {number} each  @param {number} total  @returns {Near[]} */
export function near(root, kind, each, total) {
  /** @type {Chord} */
  const t = [root, kind];
  /** @type {(c: Chord, fs: Flip[]) => Chord} */
  const run = (c, fs) => fs.reduce((u, f) => flip(u[0], /** @type {"maj" | "min"} */ (u[1]), f), c);
  /** @type {[string, Chord][]} */
  const moves = [["P", run(t, ["P"])], ["L", run(t, ["L"])], ["R", run(t, ["R"])], ["S", more(root, kind, "S")],
    ["N", more(root, kind, "N")], ["PL", run(t, ["P", "L"])], ["LP", run(t, ["L", "P"])], ["H", more(root, kind, "H")],
    ["+½", [up(root, 1), kind]], ["−½", [up(root, -1), kind]]];
  /** @type {Near[]} */
  const found = [];
  for (let k = 1; k <= total; k++) for (const [name, u] of moves)
    if (!sameChord(u, t) && halfSteps(t, u) === k && largestStep(t, u) <= each)
      found.push({ chord: u, name, moving: 3 - held(t, u).length, total: k });
  return found;
}

// Changing a chord (triads.flips, voice_leading, NAMED, move_between, change_name, changes, MEASURES, distance,
// ranked; proved in spec/lean/MusicSpec/Change.lean and MoveNames.lean): the 23 other triads seen from one, by three
// measures that part ways beyond the nearest, the notes kept, the half steps in all and the fewest flips (C to F 2
// flips, 3 half steps; C to Fm 3 flips, 2 half steps). The fewest flips P, L, R from a to b, breadth first: C to F 2,
// C to B♭m 5, the most
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export function flipSteps(a, b) {
  const key = (/** @type {Chord} */ c) => c[0] + c[1], seen = new Set([key(a)]);
  let layer = [a], k = 0;
  while (!seen.has(key(b))) {
    /** @type {Chord[]} */
    const next = [];
    for (const s of layer) for (const f of /** @type {Flip[]} */ (["P", "L", "R"])) {
      const u = flip(s[0], /** @type {"maj" | "min"} */ (s[1]), f);
      if (!seen.has(key(u))) { seen.add(key(u)); next.push(u); }
    }
    layer = next;
    k += 1;
  }
  return k;
}
// Steps with fifths (triads.fifth_up, fifth_down, FIFTH_MOVES, steps_with_fifths, fifth_path, fifth_path_names;
// proved in spec/lean/MusicSpec/FifthSteps.lean): a step is P, L, R or the same kind a fifth up or down (D, D⁻¹),
// C. L. Krumhansl's Model 3 ("Perceived Triad Distance", Journal of Music Theory 42/2, 1998: D both ways, p. 266; the
// fewest steps, p. 269; its paths from C, Tables 1 and 2, pp. 270-271). The fifth is TABLES.fifth, the 12-note clock's
/** @param {string} name  @param {Chord} t  @returns {Chord} */
const fifthMove = (name, t) => (name === "D" ? [up(t[0], TABLES.fifth), t[1]] : name === "D⁻¹" ? [up(t[0], -TABLES.fifth), t[1]]
  : flip(t[0], /** @type {"maj" | "min"} */ (t[1]), /** @type {Flip} */ (name)));
// The fewest steps from a to b, breadth first: C to F 1, C to Fm 2, C to B♭m 3, C to F♯ 4, the most
/** @param {Chord} a  @param {Chord} b  @returns {number} */
export function stepsWithFifths(a, b) {
  const key = (/** @type {Chord} */ c) => c[0] + c[1], seen = new Set([key(a)]);
  let layer = [a], k = 0;
  while (!seen.has(key(b))) {
    /** @type {Chord[]} */
    const next = [];
    for (const s of layer) for (const m of TABLES.fifthMoves) {
      const u = fifthMove(m, s);
      if (!seen.has(key(u))) { seen.add(key(u)); next.push(u); }
    }
    layer = next;
    k += 1;
  }
  return k;
}
// One shortest way from a to b: at each chord the first move of TABLES.fifthMoves that leads one step nearer, with
// the chord it reaches (C to B♭m: P Cm, D⁻¹ Fm, D⁻¹ B♭m)
/** @param {Chord} a  @param {Chord} b  @returns {[string, Chord][]} */
export function fifthPath(a, b) {
  /** @type {[string, Chord][]} */
  const way = [];
  let at = a;
  while (!sameChord(at, b)) {
    const here = stepsWithFifths(at, b), from = at;
    const name = /** @type {string} */ (TABLES.fifthMoves.find((m) => stepsWithFifths(fifthMove(m, from), b) < here));
    at = fifthMove(name, at);
    way.push([name, at]);
  }
  return way;
}
// The names the guide shows for fifthPath's moves: P, L, R as they are, a fifth move by its numeral from the chord it
// leaves (V or IV from a major chord, v or iv from a minor one): C to B♭m P, iv, iv
/** @param {Chord} a  @param {Chord} b  @returns {string[]} */
export function fifthPathNames(a, b) {
  let at = a;
  return fifthPath(a, b).map(([name, u]) => {
    const said = name === "D" || name === "D⁻¹" ? numeral(u[0], u[1], at[0]) : name;
    at = u;
    return said;
  });
}
/** @typedef {{from: number, to: number, steps: number, up: boolean}} VoiceMove  one voice that moves (triads.VoiceMove) */
// The voices that move from the notes xs to the notes ys, the notes both hold staying (triads.voices): each note ys
// drops, in xs' order, paired with a note ys brings, the pairing that moves least in all, the first in order on a
// tie; with fewer notes in xs, the notes brought beyond those dropped come from notes of xs doubled (C to C7: C down to
// B♭), with fewer in ys the notes dropped beyond those brought go to notes of ys doubled. How far (the shorter way
// round) and whether up, a tritone up. The steps add up to stepsApart(xs, ys)
/** @param {number[]} xs  @param {number[]} ys  @returns {VoiceMove[]} */
export function voices(xs, ys) {
  const goes = xs.filter((x) => !ys.includes(x)), comes = ys.filter((y) => !xs.includes(y));
  const zip = (/** @type {number[]} */ f, /** @type {number[]} */ o) => f.map((x, i) => /** @type {[number, number]} */ ([x, o[i]]));
  const ways = xs.length <= ys.length
    ? choices(xs, ys.length - xs.length).flatMap((more) => orders(comes).map((o) => zip([...goes, ...more], o)))
    : choices(ys, xs.length - ys.length).flatMap((more) => orders([...comes, ...more]).map((o) => zip(goes, o)));
  const cost = (/** @type {[number, number][]} */ w) => w.reduce((sum, [x, y]) => sum + step(x, y), 0);
  const best = ways.reduce((x, y) => (cost(y) < cost(x) ? y : x));
  return best.map(([p, q]) => ({ from: p, to: q, steps: step(p, q), up: between(p, q) <= N / 2 }));
}
// The voices that move from triad a to triad b (triads.voice_leading): voices of their notes; C to F: E to F, G to A
/** @param {Chord} a  @param {Chord} b  @returns {VoiceMove[]} */
export const voiceLeading = (a, b) => voices(chordNotes(...a), chordNotes(...b));
// The seven moves that have a name (triads.NAMED: P, L, R, S, N, H, R′), each from a major or minor triad
/** @param {string} name  @param {Chord} t  @returns {Chord} */
const namedMove = (name, t) => {
  const kind = /** @type {"maj" | "min"} */ (t[1]);
  return name === "R′" ? rPrime(t[0], kind) : name in TABLES.chains ? more(t[0], kind, /** @type {More} */ (name)) : flip(t[0], kind, /** @type {Flip} */ (name));
};
// The name of the change from a to b (triads.move_between): the letter of the named move that leads there, else the
// two written from C with flats, the first on C ("C G" a fifth up, "Cm B♭"): the same in every key
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function moveBetween(a, b) {
  const named = TABLES.named.find((m) => sameChord(namedMove(m, a), b));
  return named || `C${a[1] === "min" ? "m" : ""} ${TABLES.flats[between(a[0], b[0])]}${b[1] === "min" ? "m" : ""}`;
}
// The short name of the move from a to b (triads.change_name): a named move, else +½ or −½ for the same kind a half
// step up or down, else ""; from every triad 9 of the 23 others have one
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function changeName(a, b) {
  const named = TABLES.named.find((m) => sameChord(namedMove(m, a), b));
  return named || (sameChord([up(a[0], 1), a[1]], b) ? "+½" : sameChord([up(a[0], -1), a[1]], b) ? "−½" : "");
}
// The name the guide shows for the move from a to b (triads.change_label): changeName's, else for the same kind a
// major or minor third away (two flips: PL, LP, PR, RP) its numeral counted from a's root (from C: A♭ ♭VI, E III,
// E♭ ♭III, A VI), else ""
/** @param {Chord} a  @param {Chord} b  @returns {string} */
export function changeLabel(a, b) {
  const name = changeName(a, b);
  /** @type {Flip[][]} */
  const mediants = [["P", "L"], ["L", "P"], ["P", "R"], ["R", "P"]];
  const run = (/** @type {Flip[]} */ fs) => fs.reduce((/** @type {Chord} */ u, f) => flip(u[0], /** @type {"maj" | "min"} */ (u[1]), f), a);
  if (name || !mediants.some((w) => sameChord(run(w), b))) return name;
  return numeral(b[0], b[1], a[0]);
}
/**
 * @typedef {{chord: Chord, kept: number[], halfSteps: number, largest: number, flips: number, withFifths: number, name: string,
 *   moves: VoiceMove[], counted: string}} Change  another triad seen from one (triads.Change)
 */
// The 23 others from [root, kind], in TRIAD_CHORDS' order, each with its four measures, its short name, the voices
// that move and the change's name as scripts/move_count.py counts it (moveBetween)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Change[]} */
export function changes(root, kind) {
  /** @type {Chord} */
  const t = [root, kind];
  return TRIAD_CHORDS.filter((u) => !sameChord(u, t)).map((u) => ({ chord: u, kept: held(t, u), halfSteps: halfSteps(t, u),
    largest: largestStep(t, u), flips: flipSteps(t, u), withFifths: stepsWithFifths(t, u), name: changeName(t, u), moves: voiceLeading(t, u), counted: moveBetween(t, u) }));
}
/** @typedef {"kept" | "halfSteps" | "flips" | "withFifths"} Measure */
// The four measures, the maths of each first: notes kept, half steps in all, fewest flips, fewest steps with fifths
// (triads.MEASURES)
/** @type {Measure[]} */
export const MEASURES = ["kept", "halfSteps", "flips", "withFifths"];
// How far a change is under a measure, smaller nearer: 3 minus the notes kept; for the half steps, how far the note
// that moves most goes (1, no note more than a half step: the nine of near(t, 1, 3); 2, a whole step; 3); the flips;
// the steps with fifths
/** @param {Change} c  @param {Measure} measure  @returns {number} */
export const distance = (c, measure) => (measure === "kept" ? chordNotes(...c.chord).length - c.kept.length : measure === "halfSteps" ? c.largest
  : measure === "flips" ? c.flips : c.withFifths);
// The 23 in groups of equal distance under a measure, the nearest first; inside a group by the counts, the measure's
// own first, then the others of notes kept, half steps and flips in MEASURES' order (the half steps counted in all
// there; the steps with fifths order only their own groups), then in TRIAD_CHORDS' order (triads.ranked)
/** @param {number} root  @param {"maj" | "min"} kind  @param {Measure} measure  @returns {Change[][]} */
export function ranked(root, kind, measure) {
  const at = (/** @type {Chord} */ c) => TRIAD_CHORDS.findIndex((t) => sameChord(t, c));
  const count = (/** @type {Change} */ c, /** @type {Measure} */ m) => (m === "halfSteps" ? c.halfSteps : distance(c, m));
  const keyOf = (/** @type {Change} */ c) => [distance(c, measure), ...[measure, ...MEASURES.filter((m) => m !== measure && m !== "withFifths")].map((m) => count(c, m)), at(c.chord)];
  const order = changes(root, kind).sort((a, b) => { const x = keyOf(a), y = keyOf(b), i = x.findIndex((v, j) => v !== y[j]); return i < 0 ? 0 : x[i] - y[i]; });
  /** @type {Change[][]} */
  const groups = [];
  for (const c of order) {
    const last = groups[groups.length - 1];
    if (last && distance(last[0], measure) === distance(c, measure)) last.push(c); else groups.push([c]);
  }
  return groups;
}

// ---------------------------------------------------------------- chords of any shape (shapes.py)
// A chord is a root and a shape, a chord quality as the repository spells it ("", "m", "maj7", "m7♭5", "m(maj7)", "9"),
// its distances TABLES.qualities' (moves.tones). The guide's page "Seventh chords and other shapes" (docs/shapes.html)
// shows the groups of TABLES.shapeTables; proved in spec/lean/MusicSpec/Shapes.lean (on 12 notes; the voices' measures
// for every clock). Tonnetz rule, the drawing: ours.
/** @typedef {[number, string]} Shaped  a chord of any shape: its root and its shape (shapes.Chord) */
/** @typedef {[number, number]} Pad  a pad: a steps up-right (a major third), b up-left (a minor third down) */
/** @typedef {{at: Pad, triad: Chord}} Triangle  a triangle of a footprint: its root's pad, its triad on C's footprint */
export const SHAPE_GROUPS = TABLES.shapeTables.groups;
export const SHAPES = Object.values(SHAPE_GROUPS).flat();
export const FOUR = SHAPE_GROUPS["four notes"];
// A shape's distances above the root (shapes.tones)
/** @param {string} shape  @returns {number[]} */
export const shapeTones = (shape) => TABLES.qualities[shape].tones;
// A chord's notes in its shape's order: C7 C E G B♭ (shapes.notes)
/** @param {Shaped} c  @returns {number[]} */
export const shapeNotes = (c) => shapeTones(c[1]).map((d) => up(c[0], d));
// How the guide writes a chord: "Cmaj7", "C♯ø7", "E♭°7", "Gsus4" (shapes.name)
/** @param {Shaped} c  @param {string[]} [names]  @returns {string} */
export const shapeName = (c, names = SHARPS) => names[c[0]] + (TABLES.shapeTables.shown[c[1]] ?? c[1]);
// Every chord of every shape, by shape then root from C (shapes.ALL)
/** @type {Shaped[]} */
export const ALL_SHAPED = SHAPES.flatMap((s) => [...Array(N).keys()].map((r) => /** @type {Shaped} */ ([r, s])));
/** @type {(xs: number[], ys: number[]) => boolean} */
const sameSet = (xs, ys) => xs.every((x) => ys.includes(x)) && ys.every((y) => xs.includes(y));
/** @type {(a: Shaped, b: Shaped) => boolean} */
const sameShaped = (a, b) => a[0] === b[0] && a[1] === b[1];
// The chords holding exactly c's notes: c first, then by SHAPES' order, each shape's roots up from c's (shapes.same_notes):
// C6, Am7; Csus2, Gsus4; C°7, E♭°7, F♯°7, A°7
/** @param {Shaped} c  @returns {Shaped[]} */
export function sameNotes(c) {
  const own = shapeNotes(c), found = ALL_SHAPED.filter((d) => !sameShaped(d, c) && sameSet(shapeNotes(d), own));
  return [c, ...found.sort((x, y) => SHAPES.indexOf(x[1]) - SHAPES.indexOf(y[1]) || between(c[0], x[0]) - between(c[0], y[0]))];
}
// The first chord of `among` (in its order, then by root from C) holding exactly the notes xs, or null (shapes.named)
/** @param {number[]} xs  @param {string[]} [among]  @returns {Shaped | null} */
export function namedShape(xs, among = SHAPES) {
  for (const s of among) for (let r = 0; r < N; r++) if (sameSet(shapeNotes([r, s]), xs)) return [r, s];
  return null;
}
// The shapes a chord built on the Tonnetz is named with: SHAPES first, then every other quality the tables name (C5,
// 7sus4, 7♯5...) (shapes.BUILT)
export const BUILT = [...SHAPES, ...TABLES.variations.named.filter((q) => !SHAPES.includes(q))];
// The chord the notes xs make with `tonic` as its root (shapes.built): the first shape of BUILT on the tonic holding
// exactly these notes (C E G B♭ on C: C7; C G: C5), else the first chord of BUILT holding them, over the tonic
// ({chord: F7, bass: C}, written F7/C), else null (a third alone). The guides' Tonnetz: the tonic is the left note of
// the first thing touched (our rule)
/** @param {number} tonic  @param {number[]} xs  @returns {{chord: Shaped, bass: number | null} | null} */
export function builtChord(tonic, xs) {
  const s = BUILT.find((q) => sameSet(shapeNotes([tonic, q]), xs));
  if (s !== undefined) return { chord: [tonic, s], bass: null };
  const other = namedShape(xs, BUILT);
  return other === null ? null : { chord: other, bass: tonic };
}
// The steps across a side of the Tonnetz from pad p to pad q, each a fifth, a major or a minor third (shapes.grid_steps)
/** @param {Pad} p  @param {Pad} q  @returns {number} */
export const gridSteps = (p, q) => { const da = q[0] - p[0], db = q[1] - p[1]; return (Math.abs(da) + Math.abs(db) + Math.abs(da + db)) / 2; };
// The sum of the grid steps between every two pads: how compact a drawing is (shapes.spread)
/** @param {Pad[]} placed  @returns {number} */
export const spread = (placed) => placed.reduce((sum, p, i) => sum + placed.slice(i + 1).reduce((t, q) => t + gridSteps(p, q), 0), 0);
// Where each note of a shape lies on the Tonnetz layout, its root on [0, 0] (shapes.footprint; our rule): the placement
// with the least spread; on a tie the one reaching furthest right (the sum of a - b), then highest (of a + b), then the
// first in the order searched (a from -reach to reach, b from -reach - 1 to reach + 1). Cmaj7: C, E [1, 0], G [1, -1],
// B [2, -1], the triangles C and Em sharing a side. Worked out once for each shape (FOOTPRINTS), a copy handed out
/** @type {Map<string, Pad[]>} */
const FOOTPRINTS = new Map();
/** @param {string} shape  @returns {Pad[]} */
export function footprint(shape) {
  if (!FOOTPRINTS.has(shape)) FOOTPRINTS.set(shape, findFootprint(shape));
  return /** @type {Pad[]} */ (FOOTPRINTS.get(shape)).map((p) => /** @type {Pad} */ ([...p]));
}
/** @param {string} shape  @returns {Pad[]} */
function findFootprint(shape) {
  const reach = TABLES.shapeTables.reach, near = /** @type {Pad[]} */ ([]);
  for (let a = -reach; a <= reach; a++) for (let b = -reach - 1; b <= reach + 1; b++) near.push([a, b]);
  const places = shapeTones(shape).slice(1).map((d) => near.filter(([a, b]) => up(0, padNote("tonnetz", a, b)) === up(0, d)));
  /** @type {Pad[][]} */
  let all = [[[0, 0]]];
  for (const ps of places) all = all.flatMap((pre) => ps.map((p) => [...pre, p]));
  const keyOf = (/** @type {Pad[]} */ ps) => [spread(ps), -ps.reduce((t, [a, b]) => t + a - b, 0), -ps.reduce((t, [a, b]) => t + a + b, 0)];
  return all.reduce((best, y) => { const x = keyOf(best), k = keyOf(y), i = x.findIndex((v, j) => v !== k[j]); return i >= 0 && k[i] < x[i] ? y : best; });
}
// A triangle's corners from its root's pad: a major triad points up, a minor one down (shapes.CORNERS)
/** @param {Triangle} t  @returns {Pad[]} */
export const triangleCorners = (t) => (t.triad[1] === "maj" ? [[0, 0], [1, 0], [1, -1]] : [[0, 0], [0, -1], [1, -1]])
  .map(([a, b]) => /** @type {Pad} */ ([t.at[0] + a, t.at[1] + b]));
/** @type {(ps: Pad[], p: Pad) => boolean} */
const hasPad = (ps, p) => ps.some((q) => q[0] === p[0] && q[1] === p[1]);
// The triangles whose three corners are notes of the footprint, in its notes' order, the major first (shapes.triangles)
/** @param {string} shape  @returns {Triangle[]} */
export function shapeTriangles(shape) {
  const placed = footprint(shape);
  return placed.flatMap((p) => /** @type {Kind[]} */ (["maj", "min"]).map((k) => ({ at: p, triad: /** @type {Chord} */ ([up(0, padNote("tonnetz", ...p)), k]) })))
    .filter((t) => triangleCorners(t).every((q) => hasPad(placed, q)));
}
// The sides between two notes of the footprint that are no side of its triangles: C7's G-B♭ (shapes.lines)
/** @param {string} shape  @returns {[Pad, Pad][]} */
export function shapeLines(shape) {
  const placed = footprint(shape), tris = shapeTriangles(shape).map(triangleCorners);
  return placed.flatMap((p, i) => placed.slice(i + 1).map((q) => /** @type {[Pad, Pad]} */ ([p, q])))
    .filter(([p, q]) => gridSteps(p, q) === 1 && !tris.some((cs) => hasPad(cs, p) && hasPad(cs, q)));
}
// The notes of the footprint on none of its triangles: C7's B♭, Cadd9's D (shapes.ringed)
/** @param {string} shape  @returns {Pad[]} */
export const ringed = (shape) => { const tris = shapeTriangles(shape).map(triangleCorners); return footprint(shape).filter((p) => !tris.some((cs) => hasPad(cs, p))); };
// A shape upside down: its distances below the root as distances above it, C7's 0 4 7 10 -> 0 8 5 2 (shapes.turned)
/** @param {string} shape  @returns {number[]} */
export const turned = (shape) => shapeTones(shape).map((d) => between(up(0, d), 0));
// The shape a mirror turns this one into (shapes.twin): itself when its notes turned over are the same shape moved,
// else the first of SHAPES that is (7 -> m7♭5, m6 -> 7), null when none is (m(maj7), add9, 11, 13)
/** @param {string} shape  @returns {string | null} */
export function twin(shape) {
  const upside = turned(shape).map((d) => up(0, d));
  return [shape, ...SHAPES].find((s) => [...Array(N).keys()].some((r) => sameSet(upside, shapeNotes([r, s])))) ?? null;
}
// A chord's notes in the mirror swapping a and b, in its shape's order (shapes.mirror)
/** @param {Shaped} c  @param {number} a  @param {number} b  @returns {number[]} */
export const shapeMirror = (c, a, b) => shapeNotes(c).map((x) => reflect(a, b, x));
// The chord of its twin's shape the mirror makes of c (shapes.mirror_chord): with C and G, G7 -> Dø7, Cmaj7 -> A♭maj7
/** @param {Shaped} c  @param {number} a  @param {number} b  @returns {Shaped | null} */
export function mirrorChord(c, a, b) {
  const s = twin(c[1]);
  if (s === null) return null;
  const image = shapeMirror(c, a, b);
  return /** @type {Shaped} */ ([[...Array(N).keys()].find((r) => sameSet(shapeNotes([r, s]), image)), s]);
}
// The triads whose notes are all in the chord, by root up from c's, then in KINDS' order, an augmented triad once
// (shapes.triads_in): Cmaj7 C, Em; C7 C, E°; Am7 Am, C
/** @param {Shaped} c  @returns {Chord[]} */
export function triadsIn(c) {
  const own = shapeNotes(c), found = /** @type {Chord[]} */ ([]);
  for (let k = 0; k < N; k++) for (const kind of KINDS) {
    const r = up(c[0], k), held = chordNotes(r, kind);
    if (held.every((x) => own.includes(x)) && !found.some((t) => sameSet(chordNotes(...t), held))) found.push([r, kind]);
  }
  return found;
}
// Each note that, added to a major or minor triad, makes a chord of FOUR, with that chord, by the note up from the root
// (shapes.added): C with D Cadd9, A Am7 (= C6), B♭ C7, B Cmaj7
/** @param {Chord} t  @returns {[number, Shaped][]} */
export function added(t) {
  const own = chordNotes(...t), out = /** @type {[number, Shaped][]} */ ([]);
  for (let k = 1; k < N; k++) {
    const x = up(t[0], k), c = own.includes(x) ? null : namedShape([...own, x], FOUR);
    if (c) out.push([x, c]);
  }
  return out;
}
// The four notes of a triad and its flip together, rising from the triad's root, and the chord of FOUR they make
// (shapes.flip_union): L a major seventh, R a minor seventh, P none (C E♭ E G)
/** @param {Chord} t  @param {Flip} f  @returns {[number[], Shaped | null]} */
export function flipUnion(t, f) {
  const both = [...new Set([...chordNotes(...t), ...chordNotes(...flip(t[0], /** @type {"maj" | "min"} */ (t[1]), f))])]
    .sort((x, y) => between(t[0], x) - between(t[0], y));
  return [both, namedShape(both, FOUR)];
}
// The chords of four notes, each set of notes once, by the first shape of FOUR naming it, then by root (shapes.SEVENTHS, 75)
/** @type {Shaped[]} */
export const SEVENTHS = [];
for (const s of FOUR) for (let r = 0; r < N; r++) {
  const c = namedShape(shapeNotes([r, s]), FOUR);
  if (c && !SEVENTHS.some((d) => sameShaped(d, c))) SEVENTHS.push(c);
}
// The chord of SEVENTHS holding c's notes: C6 -> Am7, E♭°7 -> C°7 (shapes.canonical)
/** @param {Shaped} c  @returns {Shaped} */
export const canonical = (c) => /** @type {Shaped} */ (namedShape(shapeNotes(c), FOUR));
/** @typedef {{chord: Shaped, kept: number[], halfSteps: number, largest: number, moves: VoiceMove[]}} ShapeChange  shapes.Change */
// The measures of the change from a to b, chords of any size (shapes.change)
/** @param {Shaped} a  @param {Shaped} b  @returns {ShapeChange} */
export function shapeChange(a, b) {
  const xs = shapeNotes(a), ys = shapeNotes(b);
  return { chord: b, kept: xs.filter((x) => ys.includes(x)), halfSteps: stepsApart(xs, ys), largest: largestApart(xs, ys), moves: voices(xs, ys) };
}
// The 74 others of SEVENTHS seen from a chord of FOUR, in SEVENTHS' order (shapes.changes)
/** @param {Shaped} c  @returns {ShapeChange[]} */
export const shapeChanges = (c) => { const own = canonical(c); return SEVENTHS.filter((d) => !sameShaped(d, own)).map((d) => shapeChange(c, d)); };
/** @typedef {"kept" | "halfSteps"} ShapeMeasure */
/** @type {ShapeMeasure[]} */
export const SHAPE_MEASURES = ["kept", "halfSteps"];
// How far a change is under a measure, smaller nearer: 4 minus the notes kept, or the voice that moves most (shapes.distance)
/** @param {ShapeChange} x  @param {ShapeMeasure} measure  @returns {number} */
export const shapeDistance = (x, measure) => (measure === "kept" ? shapeNotes(x.chord).length - x.kept.length : x.largest);
// The 74 others in groups of equal distance, nearest first; inside a group by the measure's own count, then the other's
// (the half steps in all), then in SEVENTHS' order (shapes.ranked)
/** @param {Shaped} c  @param {ShapeMeasure} measure  @returns {ShapeChange[][]} */
export function shapeRanked(c, measure) {
  const other = measure === "kept" ? "halfSteps" : "kept";
  const count = (/** @type {ShapeChange} */ x, /** @type {ShapeMeasure} */ m) => (m === "halfSteps" ? x.halfSteps : shapeDistance(x, "kept"));
  const at = (/** @type {Shaped} */ d) => SEVENTHS.findIndex((e) => sameShaped(e, d));
  const keyOf = (/** @type {ShapeChange} */ x) => [shapeDistance(x, measure), count(x, measure), count(x, other), at(x.chord)];
  const order = shapeChanges(c).sort((x, y) => { const p = keyOf(x), q = keyOf(y), i = p.findIndex((v, j) => v !== q[j]); return i < 0 ? 0 : p[i] - q[i]; });
  /** @type {ShapeChange[][]} */
  const groups = [];
  for (const x of order) {
    const last = groups[groups.length - 1];
    if (last && shapeDistance(last[0], measure) === shapeDistance(x, measure)) last.push(x); else groups.push([x]);
  }
  return groups;
}
// The chords of SEVENTHS reached with exactly `moving` voices a half step each, the others kept (shapes.neighbours):
// C7 with one Cmaj7, Cm7, Am7, C♯°7; G7 with two D♭7 among them
/** @param {Shaped} c  @param {number} moving  @returns {Shaped[]} */
export const neighbours = (c, moving) => shapeChanges(c).filter((x) => x.kept.length === shapeNotes(c).length - moving &&
  x.largest === 1 && x.halfSteps === moving).map((x) => x.chord);
// The seven chords of four notes of a mode, the notes 0, 2, 4 and 6 scale steps up on each, as [distance above the
// home note, shape] (shapes.sevenths): major maj7, m7, m7, maj7, 7, m7, m7♭5
/** @param {string} name  @returns {[number, string][]} */
export function sevenths(name) {
  const at = mode(name).steps, round = [...at, ...at];
  return at.map((_, k) => { const c = /** @type {Shaped} */ (namedShape([0, 2, 4, 6].map((j) => round[k + j]), FOUR)); return /** @type {[number, string]} */ ([c[0], c[1]]); });
}
/** @typedef {{chord: Shaped, numeral: string, borrowed: number | null}} KeyChord  a chord read in a key (shapes.KeyChord) */
// A chord read in the mode on `tonic`: its numeral and how far it is borrowed (shapes.key_chord)
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {KeyChord} */
export function keyChord(c, tonic, name) {
  const scale = mode(name).steps.map((d) => up(tonic, d)), [s, number] = degreeIn(c[0], tonic, scale);
  const n = signs(s) + TABLES.roman[number - 1], kind = TABLES.shapeTables.kind[c[1]];
  return { chord: c, numeral: (kind === "min" || kind === "dim" ? n.toLowerCase() : n) + TABLES.shapeTables.suffix[c[1]],
    borrowed: borrowingNotes(shapeNotes(c), tonic, name) };
}
// The mode's seven sevenths on `tonic` with their numerals: in C major Cmaj7 Imaj7 ... Bø7 viiø7 (shapes.key_sevenths)
/** @param {number} tonic  @param {string} name  @returns {KeyChord[]} */
export const keySevenths = (tonic, name) => sevenths(name).map(([d, s]) => keyChord([up(tonic, d), s], tonic, name));
/** @typedef {{name: string, chords: [number, string][]}} Progression  a progression of the guide (shapes.Progression) */
// Figure C's presets, each chord a distance above the major home note and a shape (shapes.PROGRESSIONS)
/** @type {Progression[]} */
export const PROGRESSIONS = TABLES.shapeTables.progressions;
// The Jazz tab's forms (figure J4): turnarounds, a chain of dominants, the major-third cycle, rhythm changes (shapes.FORMS)
/** @type {Progression[]} */
export const FORMS = TABLES.shapeTables.forms;
// A progression's chords on a home note (shapes.progression)
/** @param {Progression} p  @param {number} tonic  @returns {Shaped[]} */
export const progression = (p, tonic) => p.chords.map(([d, s]) => /** @type {Shaped} */ ([up(tonic, d), s]));
// Each move of a progression on `tonic` (shapes.steps)
/** @param {Progression} p  @param {number} tonic  @returns {ShapeChange[]} */
export const progressionSteps = (p, tonic) => { const cs = progression(p, tonic); return cs.slice(1).map((b, i) => shapeChange(cs[i], b)); };
// A chord's guide tones, its third then its seventh, those it has (shapes.guide_tones): the first of GUIDE_THIRDS it
// holds (a suspended note where there is no third), then the first of GUIDE_SEVENTHS (the sixth or the diminished
// seventh where there is no seventh). C7 E B♭, C°7 E♭ A, C6 E A, Csus4 F. Distances on the 12-note clock
export const GUIDE_THIRDS = [4, 3, 5, 2], GUIDE_SEVENTHS = [10, 11, 9];
/** @param {Shaped} c  @returns {number[]} */
export function guideTones(c) {
  const held = shapeNotes(c).map((x) => between(c[0], x));
  return [GUIDE_THIRDS, GUIDE_SEVENTHS].map((ds) => ds.find((d) => held.includes(d))).filter((d) => d !== undefined).map((d) => up(c[0], /** @type {number} */ (d)));
}
// Each move of a progression on `tonic`, guide tones only (shapes.guide_steps): voices from one chord's guide tones to
// the next's, a tone both hold staying
/** @param {Progression} p  @param {number} tonic  @returns {VoiceMove[][]} */
export const guideSteps = (p, tonic) => { const cs = progression(p, tonic); return cs.slice(1).map((b, i) => voices(guideTones(cs[i]), guideTones(b))); };
// A chord's tensions in a scale (shapes.tensions): the scale's notes it does not hold, by their distance above the root,
// each named (TENSION_NAMES, the 12-note clock's names) and an avoid note when a half step above a note of the chord;
// null when the chord holds a note outside the scale. In C major: Cmaj7 9, 11 (avoid), 13; G7 9, 11 (avoid), 13
/** @type {Record<number, string>} */
export const TENSION_NAMES = { 1: "♭9", 2: "9", 3: "♯9", 4: "3", 5: "11", 6: "♯11", 7: "5", 8: "♭13", 9: "13", 10: "♭7", 11: "7" };
/** @typedef {{note: number, name: string, avoid: boolean}} Tension  a note of the scale a chord does not hold (shapes.Tension) */
/** @param {Shaped} c  @param {number[]} scale  @returns {Tension[] | null} */
export function tensions(c, scale) {
  const held = shapeNotes(c);
  if (!held.every((x) => scale.includes(x))) return null;
  return scale.filter((x) => !held.includes(x)).map((x) => ({ note: x, name: TENSION_NAMES[between(c[0], x)], avoid: held.some((h) => between(h, x) === 1) }))
    .sort((a, b) => between(c[0], a.note) - between(c[0], b.note));
}
// The chord's tensions in the mode on `tonic` (shapes.key_tensions)
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {Tension[] | null} */
export const keyTensions = (c, tonic, name) => tensions(c, mode(name).steps.map((d) => up(tonic, d)));
// The upper structures (shapes.UPPER_STRUCTURES): a triad above a dominant seventh, its label (the triad's root above
// the dominant's, capitals major), distance above the root and shape; over C7, USII is D (9 ♯11 13). On 12 notes
/** @type {[string, number, string][]} */
export const UPPER_STRUCTURES = TABLES.shapeTables.upper;
/** @typedef {{label: string, triad: Shaped, tensions: number[], names: string[]}} Upper  an upper structure (shapes.Upper) */
// The nine over the dominant seventh on `root` (shapes.upper_structures): the triad's notes the chord does not hold,
// by their distance above the root, and their names
/** @param {number} root  @returns {Upper[]} */
export function upperStructures(root) {
  const dom = shapeNotes([root, "7"]);
  return UPPER_STRUCTURES.map(([label, d, shape]) => {
    const triad = /** @type {Shaped} */ ([up(root, d), shape]);
    const extra = shapeNotes(triad).filter((x) => !dom.includes(x)).sort((a, b) => between(root, a) - between(root, b));
    return { label, triad, tensions: extra, names: extra.map((x) => TENSION_NAMES[between(root, x)]) };
  });
}
// The Blues tab's twelve-bar forms (shapes.BLUES_FORMS): each bar one or two chords, a distance above the home note
// and a shape (the basic blues, the quick change, the minor, jazz, bebop and Bird blues)
/** @typedef {{name: string, bars: [number, string][][]}} BluesForm  a twelve-bar form (shapes.BluesForm) */
/** @type {BluesForm[]} */
export const BLUES_FORMS = TABLES.shapeTables.blues.forms;
// The form's twelve bars on a home note, each its chords (shapes.blues_bars)
/** @param {BluesForm} f  @param {number} tonic  @returns {Shaped[][]} */
export const bluesBars = (f, tonic) => f.bars.map((bar) => bar.map(([d, s]) => /** @type {Shaped} */ ([up(tonic, d), s])));
// The scales played over the changes (shapes.BLUES_SCALES): "blues" 1 ♭3 4 ♯4 5 ♭7 and "major blues" 1 2 ♭3 3 5 6
/** @type {string[]} */
export const BLUES_SCALES = TABLES.shapeTables.blues.scales;
// A scale of TABLES.scales on `tonic`, upwards from it (shapes.blues_scale): C blues C E♭ F F♯ G B♭
/** @param {number} tonic  @param {string} name  @returns {number[]} */
export const bluesScale = (tonic, name = "blues") => TABLES.scales[name].map((d) => up(tonic, d));
/** @typedef {{note: number, name: string, role: string}} BlueNote  a note of a blues scale over a chord (shapes.BlueNote) */
// Each note of the blues scale on `tonic` over the chord c (shapes.blue_notes): its name above the chord's root ("1",
// else TENSION_NAMES) and its role, "chord", "rub" (a half step from a note of the chord, either way) or "tension".
// Over C7 in C: C G B♭ the chord's, E♭ F F♯ rub
/** @param {Shaped} c  @param {number} tonic  @param {string} name  @returns {BlueNote[]} */
export function blueNotes(c, tonic, name = "blues") {
  const held = shapeNotes(c);
  return bluesScale(tonic, name).map((x) => ({ note: x, name: TENSION_NAMES[between(c[0], x)] ?? "1",
    role: held.includes(x) ? "chord" : held.some((h) => between(h, x) === 1 || between(x, h) === 1) ? "rub" : "tension" }));
}
// Gollin's lattice (shapes.GOLLIN_AXES, GOLLIN_SHAPES): three axes of 4, 7 and 10 half steps, the tetrahedra up
// dominant sevenths and those down half-diminished ones. On 12 notes
/** @type {number[]} */
export const GOLLIN_AXES = TABLES.shapeTables.gollin.axes;
/** @type {string[]} */
export const GOLLIN_SHAPES = TABLES.shapeTables.gollin.shapes;
// The note at `point` [i, j, k] of the lattice from `origin` (shapes.gollin_note): [1, 0, 0] E, [1, 1, 0] B from C
/** @param {number[]} point  @param {number} origin  @returns {number} */
export const gollinNote = (point, origin) => point.reduce((x, n, i) => up(x, n * GOLLIN_AXES[i]), origin);
// The chord of a tetrahedron of the unit cube from `corner` (shapes.gollin_chord): up the 7 on the corner's note, down
// the ø7 on the note of corner + x + y
/** @param {number[]} corner  @param {boolean} down  @param {number} origin  @returns {Shaped} */
export const gollinChord = (corner, down, origin) => (down
  ? [gollinNote([corner[0] + 1, corner[1] + 1, corner[2]], origin), GOLLIN_SHAPES[1]] : [gollinNote(corner, origin), GOLLIN_SHAPES[0]]);
/** @typedef {{chord: Shaped, kept: number[], moves: VoiceMove[]}} Flip7  a 7 or ø7 reached from another (shapes.Flip7) */
// The 7 and ø7 sharing three notes with `c`, then two, each group by root counted up from c's, 7 before ø7, with the
// notes kept and the voices that move (shapes.seventh_flips); null for another shape. C7: Eø7 first, C up to D
/** @param {Shaped} c  @returns {Flip7[] | null} */
export function seventhFlips(c) {
  if (!GOLLIN_SHAPES.includes(c[1])) return null;
  const own = shapeNotes(c);
  const others = ALL_SHAPED.filter((d) => GOLLIN_SHAPES.includes(d[1]) && !(d[0] === c[0] && d[1] === c[1]))
    .sort((a, b) => between(c[0], a[0]) - between(c[0], b[0]) || GOLLIN_SHAPES.indexOf(a[1]) - GOLLIN_SHAPES.indexOf(b[1]));
  return [3, 2].flatMap((keep) => others.flatMap((d) => {
    const theirs = shapeNotes(d), kept = own.filter((x) => theirs.includes(x));
    return kept.length === keep ? [{ chord: d, kept, moves: voices(own, theirs) }] : [];
  }));
}

// The Tonnetz on a torus (triads.torus_position, torus_note, torus_cell; proved in spec/lean/MusicSpec/Torus.lean). On
// 12 notes three major thirds make the octave and four minor thirds, so the Tonnetz is a sheet of 3 by 4 places with
// opposite edges glued. A note's place [a, b]: round the circle of 3 (a major third up is a + 1) and round the circle
// of 4 (a minor third down is b + 1), its number mod 3 and mod 4 (C [0, 0], E [1, 0], A [0, 1], G [1, 3])
export const ROUND_MAJOR_THIRDS = 3, ROUND_MINOR_THIRDS = 4;
/** @param {number} x  @returns {[number, number]} */
export const torusPosition = (x) => [x % ROUND_MAJOR_THIRDS, x % ROUND_MINOR_THIRDS];
// The note at a place: a major thirds up and b minor thirds down from C
/** @param {number} a  @param {number} b  @returns {number} */
export const torusNote = (a, b) => up(up(0, 4 * a), -3 * b);
// The square a triad lies in: its root's place; it holds the major and the minor triad on that root (P of each other)
/** @param {number} root  @returns {[number, number]} */
export const torusCell = (root) => torusPosition(root);
// The mirror (pitch.reflect, triads.MIRRORS, mirror_of, mirror, mirror_augmented, home_mirror, flip_mirror; proved in
// spec/lean/MusicSpec/Mirror.lean). The mirror swapping a and b sends x to a + (b - x); it turns a chord upside down,
// major to minor, and commutes with every flip. With the home chord's root and fifth it is "negative harmony"
/** @param {number} a  @param {number} b  @param {number} x  @param {number} [n]  @returns {number} */
export const reflect = (a, b, x, n = N) => up(a, between(x, b, n), n);
// One pair for each of the clock's mirrors: through each note from C to half the octave, and between it and the next
export const MIRRORS = /** @type {[number, number][]} */ ([...Array(N / 2).keys()].flatMap((k) => [[k, k], [k, up(k, 1)]]));
// The pair of MIRRORS that makes the same mirror as the one swapping a and b (the same image of C)
/** @param {number} a  @param {number} b  @returns {[number, number]} */
export const mirrorOf = (a, b) => /** @type {[number, number]} */ (MIRRORS.find(([x, y]) => reflect(x, y, 0) === reflect(a, b, 0)));
// A triad's mirror image: the image of its fifth is the new root, the other kind (with C and G: C -> Cm, Dm -> B♭)
/** @param {number} a  @param {number} b  @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export const mirror = (a, b, root, kind) => [reflect(a, b, chordNotes(root, kind)[2]), kind === "maj" ? "min" : "maj"];
// An augmented triad's mirror image, by its low note ([low, "aug"] of AUGMENTED)
/** @param {number} a  @param {number} b  @param {number} low  @returns {Chord} */
export const mirrorAugmented = (a, b, low) => /** @type {Chord} */ (AUGMENTED.find((c) => chordNotes(c[0], "aug").includes(reflect(a, b, low))));
// The mirror of a home chord: the one swapping its root and fifth
/** @param {number} root  @param {"maj" | "min"} kind  @returns {[number, number]} */
export const homeMirror = (root, kind) => [chordNotes(root, kind)[0], chordNotes(root, kind)[2]];
// The mirror a flip is at a triad: the one swapping the two notes it keeps (held), in the triad's order
/** @param {Flip} letter  @param {number} root  @param {"maj" | "min"} kind  @returns {[number, number]} */
export const flipMirror = (letter, root, kind) => /** @type {[number, number]} */ (held([root, kind], flip(root, kind, letter)));

// The diminished seventh chords between the P and R cycles (triads.DIMINISHED, OCTA, octa_notes, diminished, dim_region,
// dim_region_of, dim_ring, octa_neighbours, octa_steps, octa_path, octatonic, square_faces, edge, far; proved in
// spec/lean/MusicSpec/Octatonic.lean). As many as half steps in a minor third, each named by its low note: C°7, C♯°7, D°7
/** @typedef {[number, Kind | "dim7"]} OctaChord  a triad, or a diminished seventh chord [low, "dim7"] */
/** @type {OctaChord[]} */
export const DIMINISHED = [...Array(TABLES.qualities.dim7.tones[1]).keys()].map((k) => /** @type {OctaChord} */ ([k, "dim7"]));
/** @type {OctaChord[]} the ring's 27 chords: the triads, then the diminished seventh chords (triads.OCTA) */
export const OCTA = [...TRIAD_CHORDS, ...DIMINISHED];
/** @type {(a: OctaChord, b: OctaChord) => boolean} */
const sameOcta = (a, b) => a[0] === b[0] && a[1] === b[1];
// Its notes from the root or the low note up (C°7: C, E♭, F♯, A)
/** @param {OctaChord} c  @returns {number[]} */
export const octaNotes = (c) => (c[1] === "dim7" ? TABLES.qualities.dim7.tones.map((d) => up(c[0], d)) : chordNotes(c[0], c[1]));
// The diminished seventh chord that holds a note (A: C°7)
/** @param {number} x  @returns {OctaChord} */
export const diminished = (x) => /** @type {OctaChord} */ (DIMINISHED.find((d) => octaNotes(d).includes(x)));
// The triads that share two notes with a diminished seventh chord, its region (C°7: Cm, D, E♭m, F, F♯m, A♭, Am, B)
/** @param {number} low  @returns {Chord[]} */
export const dimRegion = (low) => {
  const four = octaNotes([low, "dim7"]);
  return TRIAD_CHORDS.filter((t) => chordNotes(...t).filter((x) => four.includes(x)).length === 2);
};
// The diminished seventh chord whose region holds a triad (C♯°7 for C, C°7 for Cm)
/** @param {Chord} t  @returns {OctaChord} */
export const dimRegionOf = (t) => /** @type {OctaChord} */ (DIMINISHED.find((d) => dimRegion(d[0]).some((u) => sameChord(u, t))));
// Each diminished seventh chord in turn from C°7, with the P and R cycle of its region's major triads (triads.dim_ring):
// C°7, D°7, C♯°7
/** @returns {[OctaChord, Chord[]][]} */
export function dimRing() {
  /** @type {[OctaChord, Chord[]][]} */
  const out = [];
  let d = DIMINISHED[0];
  while (!out.length || !sameOcta(d, out[0][0])) {
    const major = /** @type {Chord} */ (dimRegion(d[0]).find((t) => t[1] === "maj"));
    const c = cycle("P", "R", major[0], "maj");
    out.push([d, c]);
    d = dimRegionOf(/** @type {Chord} */ (c.find((t) => t[1] === "min")));
  }
  return out;
}
// The chords joined to c in the ring, in OCTA's order: from a triad its P, its R and its diminished seventh chord (C:
// Cm, Am, C♯°7), from a diminished seventh chord its region
/** @param {OctaChord} c  @returns {OctaChord[]} */
export function octaNeighbours(c) {
  if (c[1] === "dim7") return dimRegion(c[0]);
  const t = /** @type {Chord} */ (c), k = /** @type {"maj" | "min"} */ (t[1]);
  const near = [flip(t[0], k, "P"), flip(t[0], k, "R"), dimRegionOf(t)];
  return OCTA.filter((d) => near.some((e) => sameOcta(d, e)));
}
// The fewest lines of the ring between two chords, layer by layer (C to Am 1, C to Em 2 through C♯°7)
/** @param {OctaChord} a  @param {OctaChord} b  @returns {number} */
export function octaSteps(a, b) {
  const id = (/** @type {OctaChord} */ c) => c[0] + c[1], seen = new Set([id(a)]);
  let layer = [a], k = 0;
  while (!seen.has(id(b))) {
    layer = layer.flatMap(octaNeighbours).filter((d) => !seen.has(id(d)) && (seen.add(id(d)), true));
    k += 1;
  }
  return k;
}
// A shortest way from a to b round the ring, both ends included: each step the first neighbour one line nearer
// (triads.octa_path): C to Em is C, C♯°7, Em
/** @param {OctaChord} a  @param {OctaChord} b  @returns {OctaChord[]} */
export function octaPath(a, b) {
  const out = [a];
  while (!sameOcta(out[out.length - 1], b)) {
    const here = octaSteps(out[out.length - 1], b);
    out.push(/** @type {OctaChord} */ (octaNeighbours(out[out.length - 1]).find((d) => octaSteps(d, b) === here - 1)));
  }
  return out;
}
// The eight notes of a triad's P and R cycle, rising from C (C C♯ E♭ E F♯ G A B♭ for C)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {number[]} */
export const octatonic = (root, kind) =>
  [...new Set(cycle("P", "R", root, kind).flatMap((c) => chordNotes(...c)))].sort((a, b) => a - b);
// The faces of its square antiprism: the chords of the ring whose notes all lie in the eight, in OCTA's order; the
// cycle's eight triads and two diminished seventh chords (C: C, Cm, E♭, E♭m, F♯, F♯m, A, Am, C°7, C♯°7)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {OctaChord[]} */
export function squareFaces(root, kind) {
  const eight = octatonic(root, kind);
  return OCTA.filter((c) => octaNotes(c).every((x) => eight.includes(x)));
}
// Two notes of the cycle joined by an edge of the antiprism: both on a triad of the cycle, or a minor third apart on a
// diminished seventh chord (its sides, not its diagonals)
/** @param {number} x  @param {number} y  @param {number} root  @param {"maj" | "min"} kind  @returns {boolean} */
export function edge(x, y, root, kind) {
  const third = TABLES.qualities.dim7.tones[1];
  const onTriangle = squareFaces(root, kind).some((f) => f[1] !== "dim7" && octaNotes(f).includes(x) && octaNotes(f).includes(y));
  const onSquare = sameOcta(diminished(x), diminished(y)) && Math.min(between(x, y), between(y, x)) === third;
  return x !== y && (onTriangle || onSquare);
}
// The far chord of the cycle, four flips either way: the same kind a tritone away (C: F♯)
/** @param {number} root  @param {"maj" | "min"} kind  @returns {Chord} */
export const far = (root, kind) => [up(root, N / 2), kind];

// ---------------------------------------------------------------- degrees and numerals (theory.py)
// A note's degree, [signs, number]: a note of a seven-note scale its step, signed by its distance from the major
// scale's note of that step; in a scale of another size the note half an octave up a flat fifth when the perfect
// fourth is there too; every other note its plain degree (TABLES.degrees)
/** @param {number} note  @param {number} tonic  @param {number[]} [scale]  @returns {[number, number]} */
export function degreeIn(note, tonic, scale = []) {
  const notes = [...new Set(scale)], off = between(tonic, note);
  if (notes.length === TABLES.roman.length && notes.includes(note)) {
    const step = notes.map((x) => between(tonic, x)).sort((a, b) => a - b).indexOf(off) + 1;
    return [off - TABLES.major[step - 1], step];
  }
  if (off === TABLES.flatFifth && notes.includes(note) && notes.includes(up(tonic, TABLES.fourth))) return [-1, 5];
  const name = TABLES.degrees[off];
  return [(name.match(/♯/g) || []).length - (name.match(/♭/g) || []).length, Number(name.replace(/[♭♯]/g, ""))];
}
/** @param {number} s */
const signs = (s) => (s < 0 ? "♭".repeat(-s) : "♯".repeat(s));
/** @param {number} note  @param {number} tonic  @param {number[]} [scale] */
export function degree(note, tonic, scale = []) {
  const [s, number] = degreeIn(note, tonic, scale);
  return signs(s) + number;
}
/** @param {number} root  @param {Kind} kind  @param {number} tonic  @param {number[]} [scale] */
export function numeral(root, kind, tonic, scale = []) {
  const [s, number] = degreeIn(root, tonic, scale), n = signs(s) + TABLES.roman[number - 1];
  return (kind === "min" || kind === "dim" ? n.toLowerCase() : n) + TABLES.suffix[kind];
}
// The distances that move the scale onto itself (theory.scale_moves)
/** @param {number[]} notes  @returns {number[]} */
function scaleMoves(notes) {
  if (!notes.length) return [];
  const first = Math.min(...notes);
  return [...new Set(notes.map((x) => between(first, x)))].filter((t) => notes.every((x) => notes.includes(up(x, t))))
    .sort((a, b) => a - b);
}
// A triad is listed when its third and fifth are two and four degrees up from its root, or when it is such a triad
// moved by one of the scale's own moves; by the root's distance above the tonic, then KINDS' order
/** @param {number} tonic  @param {number[]} scale  @returns {Chord[]} */
export function scaleTriads(tonic, scale) {
  const notes = [...new Set(scale)];
  const number = (/** @type {number} */ x) => degreeIn(x, tonic, notes)[1];
  const degreesUp = (/** @type {number} */ low, /** @type {number} */ high) => between(number(low), number(high), TABLES.roman.length);
  /** @type {Map<string, Chord>} */
  const listed = new Map();
  for (const root of notes) for (const kind of KINDS) {
    const [, third, fifth] = chordNotes(root, kind);
    if (notes.includes(third) && notes.includes(fifth) && degreesUp(root, third) === 2 && degreesUp(root, fifth) === 4) {
      for (const t of scaleMoves(notes)) listed.set(up(root, t) + kind, [up(root, t), kind]);
    }
  }
  return [...listed.values()].sort((a, b) => between(tonic, a[0]) - between(tonic, b[0]) || KINDS.indexOf(a[1]) - KINDS.indexOf(b[1]));
}
// The chords listed with a key shown (modes.key_triads): its scale's triads, then, when its leading tone is among the
// notes added beside the scale, the two of TABLES.raisedSeventh (the V and the vii°, whose root is the leading tone):
// A minor shown with G♯ added lists Am B° C Dm Em F G, E and G♯°, a minor key's nine; never C+
/** @param {number} tonic  @param {number[]} scale  @param {number[]} [added]  the added notes' pitch classes  @returns {Chord[]} */
export function keyChords(tonic, scale, added = []) {
  const listed = scaleTriads(tonic, scale), raised = TABLES.raisedSeventh;
  if (!added.includes(up(tonic, raised[raised.length - 1][0]))) return listed;
  for (const [d, kind] of raised) {
    const root = up(tonic, d);
    if (!listed.some((c) => c[0] === root && c[1] === kind)) listed.push([root, kind]);
  }
  return listed;
}
// The words in brackets after the notes added beside a scale (scales.added_words): with the form of minor they lean
// towards (scales.leans, in the key event), what that form raises and its name, from TABLES.leanWords ("leading tone,
// as in harmonic minor", "raised 6th and 7th, as in melodic minor"); with none, the notes' roles
/** @param {[number, string][]} added  [pitch class, role]  @param {string | null} [leans]  @returns {string} */
export function addedWords(added, leans = null) {
  if (leans) return `${TABLES.leanWords[leans]}, as in ${leans}`;
  return added.map(([, role]) => role).join(", ");
}

// ---------------------------------------------------------------- loops (loop_shape.py)
/** @type {(a: number, b: number) => boolean} */
export const strong = (a, b) => TABLES.strong.includes(between(a, b));
// Four roots, one per slot: the shape of their pattern of strong (1) and weak (0) moves, slot 1 to 2 first
/** @param {number[]} roots  @returns {Shape | null} */
export function shape(roots) {
  if (new Set(roots).size < 2) return null;
  return TABLES.shapes[roots.map((r, i) => (strong(r, roots[(i + 1) % roots.length]) ? "1" : "0")).join("")] || null;
}
// The strong moves (0, 1 or 2) in each of the three ways of pairing up four roots a b c d: a-b with c-d, a-c with b-d,
// a-d with b-c (loop_shape.pairings; named apart from triads.pairings, the voices' pairings above). A loop makes
// neighbours of two of them, and their two numbers give its kind (proved: spec/lean/MusicSpec/Orders.lean)
/** @param {number[]} roots  @returns {number[]} */
export function rootPairings(roots) {
  const [a, b, c, d] = roots, s = (/** @type {number} */ x, /** @type {number} */ y) => Number(strong(x, y));
  return [s(a, b) + s(c, d), s(a, c) + s(b, d), s(a, d) + s(b, c)];
}
// The three loops four roots (or anything else) a b c d can make, the first kept first: a b c d, a b d c, a c b d
// (loop_shape.reorderings); every other order is one of them read from another chord or backwards
/** @template T  @param {T[]} four  @returns {T[][]} */
export function reorderings(four) {
  const [a, b, c, d] = four;
  return [[a, b, c, d], [a, b, d, c], [a, c, b, d]];
}
// Tagg's positions: the chord j (from 0) of k chords between two home chords
/** @type {(k: number, j: number) => string[]} */
const excursion = (k, j) => [["outgoing", j === 0], ["medial", 0 < j && (j + 1 < k || k === 2)], ["incoming", j + 1 === k]]
  .filter(([, on]) => on).map(([p]) => /** @type {string} */ (p));
// Each entry's positions against the home root, in the cycle's order; [] each without the home root in the loop
/** @param {number[]} cycle  @param {number} home  @returns {string[][]} */
export function positions(cycle, home) {
  /** @type {string[][]} */
  const out = cycle.map(() => []);
  const n = cycle.length, start = cycle.indexOf(home);
  if (start < 0) return out;
  /** @type {number[]} */
  let away = [];
  const close = () => {
    const chords = [0];
    for (let t = 1; t < away.length; t++) chords.push(chords[t - 1] + (cycle[away[t]] !== cycle[away[t - 1]] ? 1 : 0));
    away.forEach((i, t) => { out[i] = excursion(chords[chords.length - 1] + 1, chords[t]); });
  };
  for (let t = 0; t < n; t++) {
    const i = (start + t) % n;
    if (cycle[i] === home) { close(); away = []; out[i] = ["home"]; } else away.push(i);
  }
  close();
  return out;
}
// Tagg's type of the two-chord shuttle between the home root and another (12 notes); null for none
/** @type {(home: number, other: number, minor?: boolean) => string | null} */
export const shuttle = (home, other, minor = false) =>
  (minor && between(home, other) === TABLES.aeolian ? "aeolian" : TABLES.shuttles[between(home, other)]);
// The line for a learner: each chord once from the home chord on, with its positions; two chords as a shuttle
/** @param {number[]} cycle  @param {number} home  @param {Record<number, string> | string[]} names  @param {boolean} [minor]
    @returns {string} */
export function positionsLine(cycle, home, names, minor = false) {
  const start = cycle.indexOf(home);
  if (start < 0) return "";
  const pos = positions(cycle, home), n = cycle.length, held = new Map();
  for (let t = 0; t < n; t++) {
    const i = (start + t) % n;
    held.set(cycle[i], new Set([...(held.get(cycle[i]) || []), ...pos[i]]));
  }
  if (held.size === 2) {
    const other = [...held.keys()].find((r) => r !== home), kind = shuttle(home, other, minor);
    const what = kind ? ("aeiou".includes(kind[0]) ? "an " : "a ") + kind + " shuttle" : "a shuttle with no type name";
    return names[home] + " home ↔ " + names[other] + ": " + what;
  }
  return [...held].map(([r, ps]) => names[r] + " " + ["home", "outgoing", "medial", "incoming"].filter((p) => ps.has(p))
    .join(" and ")).join(" · ");
}

// ---------------------------------------------------------------- modes (modes.py)
export const mode = (/** @type {string} */ name) => /** @type {Mode} */ (MODES.find((m) => m.name === name));   // one of the 7
/** @type {(home: number, name: string) => Chord[]} */
export const modeChords = (home, name) => mode(name).steps.map((d, k) => [up(home, d), mode(name).kinds[k]]);
/** @type {(heard: number[], home: number) => string[]} */
export const fits = (heard, home) => MODES.filter((m) => heard.every((x) => m.steps.includes(between(home, x)))).map((m) => m.name);
// Where a mirror sends a mode on `home` (modes.mirror_mode): the mirrored home note and the mode of the mirrored
// notes from there (BRIGHTNESS read backwards: C major with C and G goes to G Phrygian, the notes of C minor)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {[number, string]} */
export function mirrorMode(a, b, home, name) {
  const image = reflect(a, b, home);
  return [image, fits(mode(name).steps.map((d) => reflect(a, b, up(home, d))), image)[0]];
}
// The mode the notes of a mode on `home` make read from `root`, one of them, or null (modes.mode_from: D in C major,
// Dorian)
/** @param {number} home  @param {string} name  @param {number} root  @returns {string | null} */
export function modeFrom(home, name, root) {
  const own = mode(name).steps.map((d) => up(home, d));
  return own.includes(root) ? fits(own, root)[0] : null;
}
// The mode the mirrored notes make on the same home note, or null when it is not among them (modes.same_home_mode:
// C major with C and G, minor; with C and C♯, null)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {string | null} */
export const sameHomeMode = (a, b, home, name) => modeFrom(reflect(a, b, home), mirrorMode(a, b, home, name)[1], home);
// The mirrored notes read from the twin of the home chord: its root (the image of the home chord's fifth) and mode
// (modes.home_chord_mirror: major and minor swap, Mixolydian and Dorian, Lydian and Phrygian, Locrian stays)
/** @param {number} a  @param {number} b  @param {number} home  @param {string} name  @returns {[number, string]} */
export function homeChordMirror(a, b, home, name) {
  const [r, k] = modeChords(home, name)[0], root = reflect(a, b, chordNotes(r, k)[2]), [image, to] = mirrorMode(a, b, home, name);
  return [root, /** @type {string} */ (modeFrom(image, to, root))];
}
// How far outside a mode on `home` a chord is borrowed from, along the order of brightness (modes.borrowing): 0 for a
// chord of the mode, the signed steps to the nearest mode holding its notes (darker negative), null when none does
/** @param {Chord} chord  @param {number} home  @param {string} name  @returns {number | null} */
export const borrowing = (chord, home, name) => borrowingNotes(chordNotes(chord[0], chord[1]), home, name);
// borrowing for any chord, by its notes: Fm7 in C major -3, Bø7 0, B♭7 -1 (modes.borrowing_notes)
/** @param {number[]} heard  @param {number} home  @param {string} name  @returns {number | null} */
export function borrowingNotes(heard, home, name) {
  const run = fits(heard, home).map((m) => MODES.findIndex((x) => x.name === m));
  if (!run.length) return null;
  const at = MODES.findIndex((x) => x.name === name), lo = Math.min(...run), hi = Math.max(...run);
  return run.includes(at) ? 0 : lo > at ? lo - at : hi - at;
}
// The loop moved `by` notes along the mode's scale (modes.slide, diatonic transposition), or null when a chord is not
// one of the mode's
/** @param {Chord[]} loop  @param {number} home  @param {string} name  @param {number} by  @returns {Chord[] | null} */
export function slide(loop, home, name, by) {
  const own = modeChords(home, name), at = loop.map((c) => own.findIndex((o) => same(o, c)));
  if (at.some((i) => i < 0)) return null;
  return at.map((i) => own[(((i + by) % own.length) + own.length) % own.length]);
}
/** @type {(a: Chord, b: Chord) => boolean} */
const same = (a, b) => a[0] === b[0] && a[1] === b[1];

// ---------------------------------------------------------------- keys and modes (modes.py, spec/lean/MusicSpec/ModeChain.lean)
// A window of `size` notes in a row up the chain of `generator` on a clock of `clock` notes, from the `start`-th
// (modes.chain): the fifth, 7 notes, from 11, is the major scale in fifths F C G D A E B. One step along changes one note
/** @type {(generator: number, size: number, start: number, clock?: number) => number[]} */
export const chain = (generator, size, start, clock = N) => [...Array(size).keys()].map((j) => up(0, generator * (start + j), clock));
// One step along the chain: the note that leaves and the note that comes (modes.chain_step)
/** @type {(generator: number, size: number, start: number, clock?: number) => [number, number]} */
export const chainStep = (generator, size, start, clock = N) => [chain(generator, 1, start, clock)[0], chain(generator, 1, start + size, clock)[0]];
const brightness = (/** @type {string} */ name) => MODES.findIndex((m) => m.name === name);
// The mode `by` steps brighter on the same home note (darker for `by` negative), or null past either end (modes.brighter)
/** @type {(name: string, by?: number) => string | null} */
export const brighter = (name, by = 1) => { const at = brightness(name) + by; return at >= 0 && at < MODES.length ? MODES[at].name : null; };
// The notes that differ between two modes on one home note, scale step by scale step: [in `name`, in `other`]
// (modes.changed: major to Mixolydian [[11, 10]])
/** @type {(name: string, other: string) => [number, number][]} */
export const changed = (name, other) => mode(name).steps.map((a, k) => /** @type {[number, number]} */ ([a, mode(other).steps[k]])).filter(([a, b]) => a !== b);
// The two modes the others are heard against (modes.REFERENCES): minor and major
export const REFERENCES = TABLES.modeTables.references;
// A mode's characteristic note above the home note: the one it changes from its neighbour towards the nearer of
// major and minor (modes.characteristic: Lydian 6, Mixolydian 10, Dorian 9, Phrygian 1, Locrian 6); null for those two
/** @param {string} name  @returns {number | null} */
export function characteristic(name) {
  if (REFERENCES.includes(name)) return null;
  const at = brightness(name), refs = REFERENCES.map(brightness);
  const toward = refs.reduce((best, r) => (Math.abs(r - at) < Math.abs(best - at) ? r : best));
  return changed(name, MODES[at + (toward > at ? 1 : -1)].name)[0][0];
}
// The mode's major and minor chords holding its characteristic note, in the order of its notes (modes.characteristic_chords)
/** @param {number} home  @param {string} name  @returns {Chord[]} */
export function characteristicChords(home, name) {
  const note = characteristic(name);
  return note === null ? [] : modeChords(home, name).filter((c) => c[1] !== "dim" && chordNotes(c[0], c[1]).includes(up(home, note)));
}
// The mode's notes read from each of them, in the order of its scale: the note and its mode (modes.relatives)
/** @type {(home: number, name: string) => [number, string][]} */
export const relatives = (home, name) => mode(name).steps.map((d) => /** @type {[number, string]} */ ([up(home, d), modeFrom(home, name, up(home, d))]));
// A loop read as one mode on `home` or a mixture (modes.mixture): each chord its notes, root first; the modes holding
// each, how many each mode holds, the pure modes, the mode read (most chords, then most on the home note, then nearest
// `prefer`, then darker), each chord's borrowing and the mode it comes from
/** @param {number[][]} loop  @param {number} home  @param {string} prefer  @returns {Mixture} */
export function mixture(loop, home, prefer) {
  const held = loop.map((c) => fits(c, home));
  const counts = MODES.map((m) => held.filter((h) => h.includes(m.name)).length);
  const onHome = MODES.map((m) => held.filter((h, i) => loop[i].length > 0 && loop[i][0] === home && h.includes(m.name)).length);
  const near = brightness(prefer);
  const key = (/** @type {number} */ m) => [-counts[m], -onHome[m], Math.abs(m - near), m];
  const less = (/** @type {number[]} */ a, /** @type {number[]} */ b) => { const i = a.findIndex((x, j) => x !== b[j]); return i >= 0 && a[i] < b[i]; };
  const at = MODES.reduce((best, _, m) => (less(key(m), key(best)) ? m : best), 0), name = MODES[at].name;
  const borrowed = loop.map((c) => borrowingNotes(c, home, name));
  return { held, counts, pure: fits([...new Set(loop.flat())], home), mode: name, borrowed,
    source: borrowed.map((b) => (b === null ? null : MODES[at + b].name)) };
}
// The loops of the guide's figure "A loop read as one mode or a mixture" (modes.MIXTURE_LOOPS): numerals, and chords as
// [distance above the home note, shape]
export const MIXTURE_LOOPS = TABLES.modeTables.mixtureLoops;
// The page's pairs of loops, a verse and a chorus by their numerals (modes.SECTION_PAIRS): [name, verse, chorus]
export const SECTION_PAIRS = TABLES.modeTables.sectionPairs;
// The five pentatonic-triad structures by their numerals (modes.PENTATONIC_TRIADS): [name, numerals]
export const PENTATONIC_TRIADS = TABLES.modeTables.pentatonicTriads;

// ---------------------------------------------------------------- the line of fifths (modes.py, spec/lean/MusicSpec/LineOfFifths.lean)
// The windows a note may be placed in, home note at 0 (modes.LINE_LOWS: the three holding major and minor, -4 to +5,
// and the one reading ♭VI as ♯V, -3 to +8, last), and the strip's own (LINE_LOW, ♭II to ♯IV); on 12 notes with the fifth
export const LINE_LOWS = TABLES.modeTables.lineLows;
export const LINE_LOW = TABLES.modeTables.lineLow;
// The position of the note `d` above the home note in the window of `clock` positions from `low`: the first k there
// with k generators landing on it, or null (modes.line_position: E +4, B♭ -2 on C)
/** @type {(d: number, low: number, generator?: number, clock?: number) => number | null} */
export function linePosition(d, low, generator = TABLES.fifth, clock = N) {
  for (let k = low; k < low + clock; k++) if (chain(generator, 1, k, clock)[0] === up(0, d, clock)) return k;
  return null;
}
// The scale degree at position k of the line, spelled along it: IV I V II VI III VII from -1 to +5, a sharp more every
// seven positions up, a flat more every seven down (modes.line_degree: ♯IV at +6, ♭V at -6)
/** @type {(k: number) => string} */
export function lineDegree(k) {
  const size = TABLES.roman.length, sharps = Math.floor((k + 1) / size);   // seven degrees; a fifth is four steps
  return (sharps > 0 ? "♯".repeat(sharps) : "♭".repeat(-sharps)) + TABLES.roman[up(0, 4 * k, size)];
}
// The window the notes `ds` (steps above the home note) are placed in, among `lows`: the fewest positions outside
// `inside` (a mode's window, when given), then the narrowest span with the home note, then nearest `prefer`, then the
// lower (modes.line_low)
/** @type {(ds: number[], lows?: number[], prefer?: number, generator?: number, clock?: number, inside?: [number, number] | null) => number} */
export function lineLow(ds, lows = LINE_LOWS, prefer = LINE_LOW, generator = TABLES.fifth, clock = N, inside = null) {
  const key = (/** @type {number} */ low) => {
    const ks = [0, ...ds.filter((d) => up(0, d, clock) !== 0).map((d) => linePosition(d, low, generator, clock)).filter((k) => k !== null)];
    const out = inside ? new Set(ks.filter((k) => k < inside[0] || k > inside[1])).size : 0;
    return [out, Math.max(...ks) - Math.min(...ks), Math.abs(low - prefer), low];
  };
  return lows.reduce((best, low) => { const a = key(low), b = key(best), i = a.findIndex((x, j) => x !== b[j]); return i >= 0 && a[i] < b[i] ? low : best; });
}
// The distinct positions of the home note (0) and `ds` in that window, low to high (modes.line_place)
/** @type {(ds: number[], lows?: number[], prefer?: number, generator?: number, clock?: number, inside?: [number, number] | null) => number[]} */
export function linePlace(ds, lows = LINE_LOWS, prefer = LINE_LOW, generator = TABLES.fifth, clock = N, inside = null) {
  const low = lineLow(ds, lows, prefer, generator, clock, inside);
  const ks = new Set([0, ...ds.filter((d) => up(0, d, clock) !== 0).map((d) => linePosition(d, low, generator, clock)).filter((k) => k !== null)]);
  return /** @type {number[]} */ ([...ks]).sort((a, b) => a - b);
}
// The centre of gravity of positions, their mean, as [numerator, denominator] in lowest terms (modes.line_centre)
/** @param {number[]} ks  @returns {[number, number]} */
export function lineCentre(ks) {
  /** @type {(a: number, b: number) => number} */
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  const s = ks.reduce((a, b) => a + b, 0), g = gcd(s, ks.length) || 1;
  return [s / g, ks.length / g];
}
// A mode's seven notes on the line: [lowest, highest], Locrian [-6, 0] to Lydian [0, 6] (modes.mode_window)
/** @type {(name: string) => [number, number]} */
export const modeWindow = (name) => [brightness(name) - (MODES.length - 1), brightness(name)];
// Major and minor together, ♭VI to VII (modes.SUPERMODE)
/** @type {[number, number]} */
export const SUPERMODE = [modeWindow("minor")[0], modeWindow("major")[1]];
// The modes whose window holds the positions lo to hi, darkest first (modes.line_windows)
/** @type {(lo: number, hi: number) => string[]} */
export const lineWindows = (lo, hi) => MODES.filter((m) => modeWindow(m.name)[0] <= lo && hi <= modeWindow(m.name)[1]).map((m) => m.name);
// The positions outside the mode's window, low to high, with how far past its end, negative past the flat end
// (modes.line_outside)
/** @type {(ks: number[], name: string) => [number, number][]} */
export function lineOutside(ks, name) {
  const [lo, hi] = modeWindow(name);
  return ks.slice().sort((a, b) => a - b).filter((k) => k < lo || k > hi).map((k) => /** @type {[number, number]} */ ([k, k < lo ? k - lo : k - hi]));
}
// The roots' places (each chord's first position) when they fill a stretch of the line with no gap, at least
// ROOT_RUN of them: [lowest, highest], else null (modes.root_run)
export const ROOT_RUN = 3;
/** @type {(chords: (number | null)[][]) => [number, number] | null} */
export function rootRun(chords) {
  const roots = [...new Set(chords.filter((c) => c.length && c[0] !== null).map((c) => /** @type {number} */ (c[0])))];
  if (roots.length < ROOT_RUN) return null;
  const lo = Math.min(...roots), hi = Math.max(...roots);
  return roots.length === hi - lo + 1 ? [lo, hi] : null;
}
// The pairs of positions seven apart (a degree of a seven-note scale in two forms), low to high (modes.two_forms)
/** @type {(ks: number[]) => [number, number][]} */
export function twoForms(ks) {
  const size = TABLES.roman.length, has = new Set(ks);
  return [...has].sort((a, b) => a - b).filter((k) => has.has(k + size)).map((k) => /** @type {[number, number]} */ ([k, k + size]));
}
// A loop on the line of fifths (modes.line_reading): the mode read (mixture), the window (placed to agree with it),
// each chord's positions, the span, the centre of gravity [numerator, denominator], the modes holding the span, the
// positions outside the mode's window, inside major and minor or not, the roots' run, the degrees in two forms
/** @param {number[][]} loop  @param {number} home  @param {string} prefer */
export function lineReading(loop, home, prefer) {
  const ds = loop.flat().map((x) => between(home, x)), name = mixture(loop, home, prefer).mode, w = modeWindow(name);
  const low = lineLow(ds, LINE_LOWS, LINE_LOW, TABLES.fifth, N, w), ks = linePlace(ds, LINE_LOWS, LINE_LOW, TABLES.fifth, N, w);
  const span = /** @type {[number, number]} */ ([ks[0], ks[ks.length - 1]]);
  const chords = loop.map((c) => c.map((x) => linePosition(between(home, x), low)));
  return { low, chords, span, centre: lineCentre(ks), fits: lineWindows(...span), mode: name, outside: lineOutside(ks, name),
    supermode: SUPERMODE[0] <= span[0] && span[1] <= SUPERMODE[1], roots: rootRun(chords), forms: twoForms(ks) };
}
// ---------- How near another key is (modes.py, the same section; the page of keys, "How near is another key?") ----------
// Three measures side by side, never merged: the line of fifths (ours), F. Lerdahl's regional distances as he prints
// them (Tonal Pitch Space, 2001, p. 69) and C. Krumhansl and E. Kessler's correlations as R. Cohn quotes them (2007,
// p. 111; second hand). A key: its tonic and whether it is minor (natural minor). The tables come from the Python.
// Lerdahl's Δ from I to each region, his order: [numeral, distance of the tonic above I, minor, Δ] (LERDAHL_REGIONS)
export const LERDAHL_REGIONS = TABLES.modeTables.lerdahlRegions;
// The correlations Cohn quotes from C major, in thousandths: [distance above the major home, minor, r × 1000]
export const KK_QUOTED = TABLES.modeTables.kkQuoted;
// Lerdahl's column of the same example, for the same keys (COHN_LERDAHL)
export const COHN_LERDAHL = TABLES.modeTables.cohnLerdahl;
/** The key's seven notes, the major scale or natural minor (modes.key_scale) @type {(tonic: number, minor: boolean) => number[]} */
export const keyScale = (tonic, minor) => mode(minor ? "minor" : "major").steps.map((d) => up(tonic, d));
/** The tonic of the major key with the same notes (modes.key_parent) @type {(tonic: number, minor: boolean) => number} */
export function keyParent(tonic, minor) {
  const own = keyScale(tonic, minor);
  return /** @type {number} */ (own.find((n) => keyScale(n, false).every((x) => own.includes(x))));
}
/** How many places the key's window moves on the line of fifths from the home key's, -5 to +6 (modes.key_move)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number} */
export const keyMove = (home, homeMinor, tonic, minor) =>
  /** @type {number} */ (linePosition(between(keyParent(home, homeMinor), keyParent(tonic, minor)), LINE_LOW));
/** How many notes the two keys' scales share (modes.shared_notes)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number} */
export const sharedNotes = (home, homeMinor, tonic, minor) => {
  const other = keyScale(tonic, minor);
  return keyScale(home, homeMinor).filter((x) => other.includes(x)).length;
};
/** The pivot chords: the home key's triads that are also triads of the other key, in the home key's order; 7, 4, 2,
 * then none as the window moves 0, 1, 2, 3 or more places (modes.shared_chords)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => [number, string][]} */
export const sharedChords = (home, homeMinor, tonic, minor) => {
  const other = modeChords(tonic, minor ? "minor" : "major");
  return /** @type {[number, string][]} */ (modeChords(home, homeMinor ? "minor" : "major").filter(([r, k]) => other.some(([r2, k2]) => r2 === r && k2 === k)));
};
/** Lerdahl's Δ from a major home as printed; null from a minor home (modes.lerdahl_distance)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number | null} */
export function lerdahlDistance(home, homeMinor, tonic, minor) {
  if (homeMinor) return null;
  const d = between(home, tonic), r = LERDAHL_REGIONS.find((x) => x[1] === d && x[2] === minor);
  return r ? r[3] : null;
}
/** The correlation Cohn quotes, in thousandths, read both ways; null where none is quoted (modes.kk_correlation)
 * @type {(home: number, homeMinor: boolean, tonic: number, minor: boolean) => number | null} */
export function kkCorrelation(home, homeMinor, tonic, minor) {
  const find = (/** @type {number} */ d, /** @type {boolean} */ m) => { const q = KK_QUOTED.find((x) => x[0] === d && x[1] === m); return q ? q[2] : null; };
  if (!homeMinor) return find(between(home, tonic), minor);
  return minor ? null : find(between(tonic, home), true);
}
// What a loop of four chords, one per slot, is to the home chord of the mode `name` on `home`; null without a shape
/** @param {Chord[]} loop  @param {number} home  @param {string} name  @returns {Reading | null} */
export function reading(loop, home, name) {
  const sh = loop.length === 4 ? shape(loop.map((c) => c[0])) : null;
  if (!sh) return null;
  const own = modeChords(home, name), isOwn = (/** @type {Chord} */ c) => own.some((o) => same(o, c));
  const rests = loop.filter((c, i) => sh.roles[i] === "destination");
  const at = loop.findIndex((c) => same(c, own[0]));
  const heard = [...new Set([home, ...loop.flatMap((c) => chordNotes(c[0], c[1]))])];
  const fitting = fits(heard, home);
  return { rests: rests.map((c) => between(home, c[0])), rests_in_mode: rests.length ? rests.every(isOwn) : null,
    home: at < 0 ? null : sh.roles[at], way_home: at < 0 ? null : TABLES.moves[between(loop[(at + 3) % 4][0], home)],
    outside: loop.filter((c) => !isOwn(c)).length, fits: fitting, pinned: fitting.length === 1 && fitting[0] === name,
    shape: sh };
}
// A key for the on-screen Exquis (docs/guide_exquis.js): its tonic, its scale, its 12 note names, its name
/** @param {number} tonic  @param {string} name  @returns {Key} */
export function key(tonic, name) {
  const names = NAMES[name][tonic];
  return { tonic, scale: mode(name).steps.map((d) => up(tonic, d)), names, label: names[tonic] + " " + name };
}

// ---------------------------------------------------------------- a scale named (scales.py)
// The name in TABLES.scales (scales.SCALES) of the scale made of `notes` above `tonic`, the tonic counted among them
// (scales.named), or null
/** @param {number} tonic  @param {number[]} notes  @returns {string | null} */
export function scaleName(tonic, notes) {
  const held = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b).join();
  return Object.keys(TABLES.scales).find((n) => [...TABLES.scales[n]].sort((a, b) => a - b).join() === held) ?? null;
}
// The name in TABLES.symmetric (scales.SYMMETRIC) of the symmetric scale `notes` make above `tonic`, the tonic counted
// among them (scales.symmetric_named), or null: a cycle's notes on one of its roots
/** @param {number} tonic  @param {number[]} notes  @returns {string | null} */
export function symmetricName(tonic, notes) {
  const held = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b).join();
  return Object.keys(TABLES.symmetric).find((n) => TABLES.symmetric[n].join() === held) ?? null;
}
// The key the on-screen Exquis shows for a scale read from the keyboard's own display (a rule of the page, without a
// Python function: docs/proofs.html, "Proved, tested, or neither"): a mode's key as key() gives it; another named scale spelled as the
// minor or major key on its tonic (by its third) and named ("A harmonic minor"); a set with no name the same, its
// degrees for a name ("C (1 ♭2 2 ♭3 3 4 ♯4 5 ♭6 6 ♭7 7)", the chromatic scale). The tonic is among the notes, upward.
/** @param {number} tonic  @param {number[]} notes  @returns {Key} */
export function keyOfScale(tonic, notes) {
  const steps = [...new Set([0, ...notes.map((p) => between(tonic, p))])].sort((a, b) => a - b);
  const name = scaleName(tonic, notes);
  const spelling = name && MODES.some((m) => m.name === name) ? name : steps.includes(3) && !steps.includes(4) ? "minor" : "major";
  const names = NAMES[spelling][tonic];
  const label = names[tonic] + " " + (name || `(${steps.map((d) => TABLES.degrees[d]).join(" ")})`);
  return { tonic, scale: steps.map((d) => up(tonic, d)), names, label };
}

// ---------------------------------------------------------------- the scale network (scale_network.py)
// Four families of seven-note scales, twelve copies each, any note home: 336 places, and the moves between them.
// A place is {family, tonic, degree}: the family's first mode on `tonic` holds the notes, its note `degree` steps up
// is home. Tables for 12 notes to the octave (TABLES.scaleNetwork, from the Python).
/** @typedef {{family: string, tonic: number, degree: number}} Place  a mode of one family on one home note */
/** @typedef {{from: number, to: number, place: Place}} NoteMove  one note moved a half step, and the place reached */
const SN = TABLES.scaleNetwork, SN_SIZE = 7;
const snFirst = (/** @type {string} */ family) => /** @type {number[]} */ (SN.families[family]);
export const scaleNetwork = {
  FAMILIES: /** @type {string[]} */ (Object.keys(SN.families)),
  /** @param {Place} p  @returns {number[]}  the seven notes, rising from the tonic */
  notes: (p) => snFirst(p.family).map((d) => up(p.tonic, d)),
  /** @param {Place} p */
  home: (p) => up(p.tonic, snFirst(p.family)[p.degree]),
  /** @param {string} family  @param {number} degree  @returns {number[]} */
  modeSteps(family, degree) {
    const first = snFirst(family);
    return [...Array(SN_SIZE).keys()].map((k) => between(first[degree], first[(degree + k) % SN_SIZE]));
  },
  /** @param {Place} p  @returns {string} */
  modeName: (p) => SN.modeNames[p.family][p.degree],
  /** @param {string} family  @param {number} degree */
  brightness: (family, degree) => scaleNetwork.modeSteps(family, degree).reduce((a, b) => a + b, 0),
  /** @param {string} family  @returns {number[]}  the degrees from the darkest mode to the brightest */
  brighter: (family) => [...Array(SN_SIZE).keys()].sort((a, b) =>
    scaleNetwork.brightness(family, a) - scaleNetwork.brightness(family, b) || a - b),
  /** @param {number[]} held  @param {number} at  @returns {Place | null} */
  placeOf(held, at) {
    const key = [...new Set(held)].sort((a, b) => a - b).join();
    if (!held.includes(at)) return null;
    for (const family of scaleNetwork.FAMILIES) for (let t = 0; t < TABLES.clock; t++) {
      const p = { family, tonic: t, degree: 0 };
      if ([...scaleNetwork.notes(p)].sort((a, b) => a - b).join() === key) return { family, tonic: t, degree: snFirst(family).indexOf(between(t, at)) };
    }
    return null;
  },
  /** @param {Place} p  @param {number} by */
  degreeMove: (p, by) => ({ family: p.family, tonic: p.tonic, degree: ((p.degree + by) % SN_SIZE + SN_SIZE) % SN_SIZE }),
  /** @param {Place} p  @param {number} by */
  transpose: (p, by) => ({ family: p.family, tonic: up(p.tonic, by), degree: p.degree }),
  /** @param {Place} p  @returns {NoteMove[]}  from home up, up before down */
  oneNote(p) {
    const held = scaleNetwork.notes(p), at = scaleNetwork.home(p), steps = scaleNetwork.modeSteps(p.family, p.degree);
    /** @type {NoteMove[]} */
    const found = [];
    for (const s of steps) {
      const x = up(at, s);
      for (const d of [1, -1]) {
        const y = up(x, d);
        if (held.includes(y)) continue;
        const place = scaleNetwork.placeOf(held.map((n) => (n === x ? y : n)), x === at ? y : at);
        if (place) found.push({ from: x, to: y, place });
      }
    }
    return found;
  },
  /** @param {Place} p  @returns {{tones: number[], quality: string | null}} */
  homeChord(p) {
    const s = scaleNetwork.modeSteps(p.family, p.degree), tones = [s[0], s[2], s[4], s[6]];
    return { tones, quality: SN.sevenths[tones.join()] ?? null };
  },
  /** @param {Place} a  @param {Place} b */
  notesChanged: (a, b) => { const nb = scaleNetwork.notes(b); return scaleNetwork.notes(a).filter((n) => !nb.includes(n)).length; },
};

// ---------------------------------------------------------------- the pads (pads.py)
/** @type {(layout: string, a: number, b: number) => number} */
export const padNote = (layout, a, b) => TABLES.pads[layout].ur * a + TABLES.pads[layout].ul * b;

// ---------------------------------------------------------------- one-octave regions (regions.py)
// A one-octave region: as many pads as the clock has notes, every note on one of them, in one piece. A pad is [a, b]
// (a steps up-right, b up-left), `steps` a layout's two steps ([4, -3]: the Tonnetz layout), `touching` "thirds" (the
// four pads one step away) or "pads" (the six a hexagonal pad touches). The count (747 and 3,487 on 12 notes) is an
// enumeration; that one-pad swaps link every region to every other is proved in the project's second repository,
// music-conjectures (regions.py says where, and names the sources). A pad is a Pad, as in the shapes' footprints.
/** @type {Record<string, Pad[]>} */
export const REGION_TOUCH = { thirds: [[1, 0], [0, 1], [-1, 0], [0, -1]], pads: [[1, -1], [1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1]] };
// The block of 3 major thirds by 4 minor thirds, the tile of the torus (regions.BLOCK; a fact of 12 notes)
export const REGION_BLOCK = /** @type {Pad[]} */ ([0, 1, 2].flatMap((a) => [0, 1, 2, 3].map((b) => [a, b])));
// How many regions there are up to moving them, on 12 notes with the pads' steps (the length of `regions`, which takes
// a second to list: scripts/theory_js_test.py checks these against it)
export const REGION_COUNTS = { thirds: 747, pads: 3487 };
// The device's 61 pads as the player sees them with the tilted Tonnetz setting (regions.SEEN: pads.WINDOW, each pad
// turned 60° clockwise, pads.turn), pad 0 first: 11 rows of 6 and 5 pads, a fact of the instrument
const PAD_ROWS = 11, PAD_WIDTH = 10;
export const SEEN_PADS = /** @type {Pad[]} */ ([...Array(PAD_ROWS).keys()].flatMap((r) => [...Array(PAD_WIDTH + 1).keys()]
  .filter((x) => (x + r) % 2 === 0).map((x) => [(x + r) / 2, (r - x) / 2]).map(([a, b]) => [a + b, -a])));
const padKey = (/** @type {number[]} */ p) => p[0] + "," + p[1];
const byPad = (/** @type {number[]} */ p, /** @type {number[]} */ q) => p[0] - q[0] || p[1] - q[1];
/** @param {Pad} p  @param {string} touching  @returns {Pad[]} */
const padsTouching = (p, touching) => REGION_TOUCH[touching].map(([da, db]) => [p[0] + da, p[1] + db]);
// The note on a pad, round a clock of n notes from the starting pad's (regions.note_at)
/** @param {number[]} steps  @param {number[]} pad  @param {number} [n]  @returns {number} */
export const noteAt = (steps, pad, n = N) => up(0, steps[0] * pad[0] + steps[1] * pad[1], n);
// Whether the pads are in one piece (regions.connected)
/** @param {Pad[]} cells  @param {string} touching  @returns {boolean} */
export function padsConnected(cells, touching) {
  const all = new Set(cells.map(padKey)), seen = new Set(cells.slice(0, 1).map(padKey));
  for (const todo = cells.slice(0, 1); todo.length;) {
    for (const q of padsTouching(/** @type {Pad} */ (todo.pop()), touching)) {
      if (all.has(padKey(q)) && !seen.has(padKey(q))) { seen.add(padKey(q)); todo.push(q); }
    }
  }
  return seen.size === all.size && all.size > 0;
}
// Whether the pads are a one-octave region (regions.is_region)
/** @param {Pad[]} cells  @param {number[]} steps  @param {string} touching  @param {number} [n]  @returns {boolean} */
export const isRegion = (cells, steps, touching, n = N) => new Set(cells.map(padKey)).size === n
  && new Set(cells.map((p) => noteAt(steps, p, n))).size === n && padsConnected(cells, touching);
// The pads moved so that the least a and the least b are 0, sorted (regions.at_corner, as a sorted list)
/** @param {Pad[]} cells  @returns {Pad[]} */
export function atCorner(cells) {
  const la = Math.min(...cells.map((p) => p[0])), lb = Math.min(...cells.map((p) => p[1]));
  return /** @type {Pad[]} */ (cells.map(([a, b]) => [a - la, b - lb])).sort(byPad);
}
// One name for a shape wherever it lies: its pads at the corner, as text
/** @param {Pad[]} cells  @returns {string} */
export const shapeKey = (cells) => atCorner(cells).map(padKey).join(" ");
// Every one-octave region up to moving it, each at the corner, in the order of their sorted pads (regions.regions)
/** @param {number[]} steps  @param {string} touching  @param {number} [n]  @returns {Pad[][]} */
export function regions(steps, touching, n = N) {
  /** @type {Map<string, Pad[]>} */
  let level = new Map([["0,0", [[0, 0]]]]);
  for (let k = 1; k < n; k++) {
    /** @type {Map<string, Pad[]>} */
    const grown = new Map();
    for (const cells of level.values()) {
      const used = new Set(cells.map((p) => noteAt(steps, p, n))), has = new Set(cells.map(padKey));
      for (const p of cells) {
        for (const q of padsTouching(p, touching)) {
          if (has.has(padKey(q)) || used.has(noteAt(steps, q, n))) continue;
          const next = atCorner([...cells, q]);
          grown.set(next.map(padKey).join(" "), next);
        }
      }
    }
    level = grown;
  }
  const order = (/** @type {Pad[]} */ x, /** @type {Pad[]} */ y) => { for (let i = 0; i < x.length; i++) { const d = byPad(x[i], y[i]); if (d) return d; } return 0; };
  return [...level.values()].sort(order);
}
// The swaps of a region, each [the pad that leaves, the pad that comes], sorted: the first leaves the rest in one
// piece, the second holds the same note, is another pad and touches the rest; with `inside`, on one of those pads
// only (regions.swaps)
/** @param {Pad[]} cells  @param {number[]} steps  @param {string} touching  @param {number} [n]  @param {Pad[] | null} [inside]  @returns {[Pad, Pad][]} */
export function regionSwaps(cells, steps, touching, n = N, inside = null) {
  const has = new Set(cells.map(padKey)), within = inside && new Set(inside.map(padKey));
  /** @type {[Pad, Pad][]} */
  const out = [];
  for (const leaves of cells) {
    const rest = cells.filter((p) => p !== leaves);
    if (rest.length && !padsConnected(rest, touching)) continue;
    const note = noteAt(steps, leaves, n), around = new Map();
    for (const p of rest) for (const q of padsTouching(p, touching)) if (!has.has(padKey(q))) around.set(padKey(q), q);
    for (const comes of around.values()) {
      if (noteAt(steps, comes, n) === note && (!within || within.has(padKey(comes)))) out.push([leaves, comes]);
    }
  }
  return out.sort((x, y) => byPad(x[0], y[0]) || byPad(x[1], y[1]));
}
// The region after one swap (regions.swap), its pads sorted
/** @param {Pad[]} cells  @param {number[]} leaves  @param {Pad} comes  @returns {Pad[]} */
export const regionSwap = (cells, leaves, comes) => [...cells.filter((p) => padKey(p) !== padKey(leaves)), comes].sort(byPad);
// The longest way across a region, walking through its pads only (regions.width)
/** @param {Pad[]} cells  @param {string} touching  @returns {number} */
export function regionWidth(cells, touching) {
  const has = new Set(cells.map(padKey));
  let longest = 0;
  for (const start of cells) {
    const far = new Map([[padKey(start), 0]]);
    for (let todo = [start]; todo.length;) {
      /** @type {Pad[]} */
      const next = [];
      for (const p of todo) {
        for (const q of padsTouching(p, touching)) {
          if (has.has(padKey(q)) && !far.has(padKey(q))) { far.set(padKey(q), /** @type {number} */ (far.get(padKey(p))) + 1); next.push(q); }
        }
      }
      todo = next;
    }
    longest = Math.max(longest, ...far.values());
  }
  return longest;
}
// The pavement (ours, elementary): a period is a move that keeps every note; a region holds every note once, so its
// copies moved by every period cover the grid with no gap and no overlap. Two periods, [p, q] and [0, r], every
// period a sum of whole multiples of them, one way only (regions.period_basis: [3, 0] and [0, 4] with the pads' steps)
/** @param {number[]} steps  @param {number} [n]  @returns {[Pad, Pad]} */
export function periodBasis(steps, n = N) {
  /** @type {(a: number, b: number) => number} */
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  const g = gcd(steps[1], n), r = n / g, p = g / gcd(steps[0], g);
  let q = 0;
  while (noteAt(steps, [p, q], n) !== 0) q++;
  return [[p, q], [0, r]];
}
// Which copy of the region holds `pad`: the move from the region's pad with its note to it, a period; [0, 0] on the
// region itself (regions.copy_of: for a set that is not a region, the first of its sorted pads with the note; null if none)
/** @param {Pad[]} cells  @param {number[]} steps  @param {Pad} pad  @param {number} [n]  @returns {Pad | null} */
export function padCopy(cells, steps, pad, n = N) {
  const note = noteAt(steps, pad, n), held = [...cells].sort(byPad).find((c) => noteAt(steps, c, n) === note);
  return held ? [pad[0] - held[0], pad[1] - held[1]] : null;
}
// The triangles of three pads touching each other whole in the set, sorted: {at: the left pad, up: pointing up, pads}
// (regions.triangles); in the Tonnetz layout one pointing up is the major triad on its left pad's note, one pointing
// down the minor triad on it (regions.triads_inside)
/** @param {Pad[]} cells  @returns {{at: Pad, up: boolean, pads: Pad[]}[]} */
export function padTriangles(cells) {
  const has = new Set(cells.map(padKey));
  /** @type {{at: Pad, up: boolean, pads: Pad[]}[]} */
  const out = [];
  for (const [a, b] of [...cells].sort(byPad)) {
    if (!has.has(padKey([a + 1, b - 1]))) continue;
    for (const [isUp, third] of /** @type {[boolean, Pad][]} */ ([[false, [a, b - 1]], [true, [a + 1, b]]])) {
      if (has.has(padKey(third))) out.push({ at: [a, b], up: isUp, pads: [[a, b], [a + 1, b - 1], third] });
    }
  }
  return out;
}

// ---------------------------------------------------------------- another progression from one (variations.py)
// A chart is a list of chords [root, quality, bass] (bass null for root position), roots and basses distances up from
// the major home, qualities moves.py's ("", "m7", "7♭9"...), as the guide's data writes them. The rules, their order,
// distances, degrees and tables are TABLES.variations; each quality's intervals and family TABLES.qualities.
const VT = TABLES.variations, VS = VT.steps, VD = VT.degrees;
/** @param {string} q */
function qualityOf(q) {
  const found = TABLES.qualities[q];
  if (!found) throw new Error(`not a chord quality: ${JSON.stringify(q)}`);
  return found;
}
/** @param {MoveChord} c */
const famOf = (c) => qualityOf(c[1]).family;
/** @param {MoveChord | null} a  @param {MoveChord | null} b */
const sameMoveChord = (a, b) => !!a && !!b && a[0] === b[0] && a[1] === b[1] && a[2] === b[2];
// A major chord with no major seventh: a triad, or with a sixth or an added ninth (not a maj7 chord)
/** @param {MoveChord} c */
const plainMajor = (c) => famOf(c) === "major" && !qualityOf(c[1]).tones.includes(VS.majorSeventh);
// Whether a chord holds a note outside the major scale of the major home, a tone or its bass (moves._outside_scale)
/** @param {MoveChord} c */
const outsideScale = (c) => [c[2] === null ? c[0] : c[2], ...qualityOf(c[1]).tones.map((i) => up(c[0], i))]
  .some((d) => !TABLES.major.includes(d));
// Whether c is the V or V7 of the chord after it as the finder reads one by c's own notes (moves._triad_applies): a
// dominant a fifth above it, or a plain major chord a fifth above it that holds a note outside the major home's scale or
// is V of the home going to its I
/** @param {MoveChord} c  @param {MoveChord | null} after */
function vOf(c, after) {
  if (!after || between(c[0], after[0]) !== VS.fourth) return false;
  if (famOf(c) === "dominant") return true;
  const fam = famOf(after);
  return fam !== null && plainMajor(c) && (outsideScale(c) || (c[0] === VS.fifth && after[0] === VD.home && fam === "major"));
}
// The bass of c kept under a chord of quality q on the same root when that chord holds it, else null
/** @param {MoveChord} c  @param {string} q  @returns {number | null} */
const heldBass = (c, q) => (c[2] === null || !qualityOf(q).tones.includes(between(c[0], c[2])) ? null : c[2]);
// The chord before chord i and the chord after it (with `loop`, round the end)
/** @param {MoveChord[]} chart  @param {number} i  @param {boolean} loop  @returns {[MoveChord | null, MoveChord | null]} */
function around(chart, i, loop) {
  const n = chart.length;
  /** @param {number} j */
  const at = (j) => (0 <= j && j < n ? chart[j] : loop ? chart[((j % n) + n) % n] : null);
  return [at(i - 1), at(i + 1)];
}
/** @param {MoveChord | null} c  @param {number} root  @param {string[]} families */
const isOn = (c, root, families) => !!c && c[0] === root && families.includes(String(famOf(c)));
// Whether c has four notes or more: a rule naming a degree writes a seventh chord before it, else a triad
/** @param {MoveChord} c */
const seventhOf = (c) => qualityOf(c[1]).tones.length >= 4;
// The degree of the key a diatonic fifth (four scale steps) above a root, or null off the key (variations.diatonic_fifth)
/** @param {number} root  @returns {number | null} */
function diatonicFifth(root) {
  const i = VT.diatonic.findIndex(([r]) => r === root);
  return i < 0 ? null : VT.diatonic[(i + VT.scaleFifth) % VT.diatonic.length][0];
}
// The key's chord on a degree of it, a triad or a seventh chord (variations._degree_chord)
/** @param {number} root  @param {boolean} seventh  @returns {MoveChord} */
function degreeChord(root, seventh) {
  const [, triad, sev] = /** @type {[number, string, string]} */ (VT.diatonic.find(([r]) => r === root));
  return [root, seventh ? sev : triad, null];
}

// What a rule gives on the chord c (the chord before it, the chord after it), the key minor or not; null where it is
// not offered (variations._gives)
/** @param {string} rule  @param {MoveChord} c  @param {MoveChord | null} before  @param {MoveChord | null} after
    @param {boolean} minor  @returns {MoveChord[] | null} */
function givesOn(rule, c, before, after, minor) {
  const fam = famOf(c), root = c[0];
  /** @type {(r: number, q: string, b?: number | null) => MoveChord} */
  const ch = (r, q, b = null) => [r, q, b];
  const vBefore = before !== null && vOf(before, c);
  switch (rule) {
    case "applied-v7":
      return fam === null || vBefore ? null : [ch(up(root, VS.fifth), "7")];
    case "applied-ii": {
      const ii = ch(up(root, VS.fifth), isOn(after, up(root, VS.fourth), ["minor"]) ? "m7♭5" : "m7");
      return fam === "dominant" && !isOn(before, ii[0], ["minor", "half-diminished"]) ? [ii] : null;
    }
    case "ii-v": {
      const ii = ch(up(root, VD.ii), fam === "minor" ? "m7♭5" : "m7"), v = ch(up(root, VS.fifth), "7");
      if (!["major", "minor", "dominant"].includes(String(fam)) || vBefore || isOn(before, ii[0], ["minor", "half-diminished"])) {
        return null;
      }
      return [ii, v];
    }
    case "diatonic-fifth": {
      const above = diatonicFifth(root);
      return fam === null || above === null ? null : [degreeChord(above, seventhOf(c))];
    }
    case "plagal":
      if (!["major", "minor", "dominant"].includes(String(fam))) return null;
      return [ch(up(root, VS.fourth), fam === "minor" ? (seventhOf(c) ? "m7" : "m") : (seventhOf(c) ? "maj7" : ""))];
    case "leading-tone-before":
      return ["major", "minor", "dominant"].includes(String(fam)) && !vBefore
        ? [ch(up(root, VS.majorSeventh), seventhOf(c) ? "dim7" : "dim")] : null;
    case "iv-before-v":
    case "flat-vi-before-v": {
      if (root !== (minor ? VD.minorV : VD.v) || !["major", "dominant", "suspended"].includes(String(fam))) return null;
      if (rule === "iv-before-v") return [degreeChord(minor ? VD.minorIv : VD.iv, seventhOf(c))];
      return [minor ? degreeChord(VD.minorVi, seventhOf(c)) : ch(VD.flatVi, seventhOf(c) ? "maj7" : "")];
    }
    case "common-tone-dim7":
      return ["major", "dominant"].includes(String(fam)) && !isOn(before, root, ["diminished"]) ? [ch(root, "dim7")] : null;
    case "applied-seventh":
      return fam !== null && fam !== "dominant" && after !== null && between(root, after[0]) === VS.fourth
        ? [ch(root, "7", heldBass(c, "7"))] : null;
    case "tritone":
      return fam === "dominant" ? [ch(up(root, VS.tritone), c[1])] : null;
    case "mode-mixture": {
      const to = (VT.mixture[String(root)] || {})[c[1]];
      return minor || to === undefined ? null : [ch(root, to, heldBass(c, to))];
    }
    case "leading-tone":
      if (!vOf(c, after)) return null;
      return fam === "dominant" ? [ch(up(root, VS.majorThird), "dim7")]
        : [ch(up(root, VS.majorThird), "dim", up(root, VS.fifth))];   // first inversion: V's fifth below
    case "ii-for-iv": {
      const to = VT.minorOf[c[1]];
      return !minor && root === VD.iv && to !== undefined && isOn(after, VD.v, ["major", "dominant", "suspended"])
        ? [ch(VD.ii, to)] : null;
    }
    case "flat-vii-for-v": {
      if (after === null || between(root, after[0]) !== VS.fourth || famOf(after) !== "major") return null;
      if (fam === "dominant") return [ch(up(after[0], -VS.wholeStep), c[1])];
      return !minor && root === VD.v && after[0] === VD.home && plainMajor(c) ? [ch(VD.flatVii, c[1])] : null;
    }
    case "v-for-flat-vii":
      return minor && root === VD.minorVii && plainMajor(c) && isOn(after, VD.minorHome, ["minor"]) ? [ch(VD.minorV, c[1])] : null;
    case "interrupted": {
      const [vRoot, home, toRoot] = minor ? [VD.minorV, VD.minorHome, VD.minorVi] : [VD.v, VD.home, VD.vi];
      const to = (minor ? VT.majorOf : VT.minorOf)[c[1]];
      return root === home && to !== undefined && before !== null && before[0] === vRoot
        && (famOf(before) === "dominant" || plainMajor(before)) ? [ch(toRoot, to)] : null;
    }
    case "eleven":
      if (!vOf(c, after)) return null;
      return fam === "dominant" ? [ch(up(root, VS.fifth), "m7", root)]   // ii7 over V's root: Dm7/G
        : [ch(up(root, VS.minorSeventh), "", root)];                   // IV over V's root: F/G
    default:
      return null;
  }
}

// Every form a rule gives on the chord c, in order (variations._forms): one, or for the applied ii and the ii-V a
// second with the ii of the other quality (m7 for ø7, ø7 for m7)
/** @param {string} rule  @param {MoveChord} c  @param {MoveChord | null} before  @param {MoveChord | null} after
    @param {boolean} minor  @returns {MoveChord[][]} */
function formsOn(rule, c, before, after, minor) {
  const first = givesOn(rule, c, before, after, minor);
  if (!first) return [];
  if (rule !== "applied-ii" && rule !== "ii-v") return [first];
  const [ii, ...rest] = first;
  return [first, [[ii[0], ii[1] === "m7♭5" ? "m7" : "m7♭5", ii[2]], ...rest]];
}
// Whether a step would play a chord twice (variations._played_twice): a replacement equal to the chord before or after
// the one it replaces, or chords added whose first is the chord already before
/** @param {string} family  @param {MoveChord[]} gives  @param {MoveChord | null} before  @param {MoveChord | null} after */
const playedTwice = (family, gives, before, after) => (family === "adding" ? gives.length > 0 && sameMoveChord(gives[0], before)
  : family === "replacing" && gives.some((g) => sameMoveChord(g, before) || sameMoveChord(g, after)));
/** @param {MoveChord[]} a  @param {MoveChord[]} b */
const sameChords = (a, b) => a.length === b.length && a.every((c, i) => sameMoveChord(c, b[i]));

// ---- a start typed by name (chordname.read, moves.name_quality, variations.typed_chart)
// A chord name: a root, the quality as written, a slash and a bass; a trailing ? (a guess) is read and dropped
const CHORD_NAME = /^([A-G][#b]?)(.*?)(?:\/([A-G][#b]?))?(\??)$/;
/** @param {string} s  a letter and at most one # or b */
const noteOfName = (s) => up(VT.letters[s[0]], s[1] === "#" ? 1 : s[1] === "b" ? -1 : 0);
// A written chord name read into its parts, or null when it is not one ("N.C.", "H7", "C/") (chordname.read)
/** @param {string} text  @returns {{root: number, quality: string, bass: number | null} | null} */
export function readChordName(text) {
  const m = CHORD_NAME.exec(text.trim().replace(/♯/g, "#").replace(/♭/g, "b").replace(/Δ/g, "maj"));
  if (!m) return null;
  const quality = m[2].trim();
  if (quality.replaceAll("6/9", "").includes("/")) return null;   // a slash neither of 6/9 nor before a bass
  return { root: noteOfName(m[1]), quality, bass: m[3] ? noteOfName(m[3]) : null };
}
// The quality of a name as our tables write it, or null (moves.name_quality): as written, a chart's spelling of it,
// its start written otherwise, or a capital M before a number ("M7" is maj7). Never guessed
/** @param {string} written  @returns {string | null} */
export function nameQuality(written) {
  const q = written.replace(/#/g, "♯").replace(/b/g, "♭");
  /** @type {(string | null)[]} */
  const found = [];
  for (const text of [q, q.replace(/[()]/g, "")]) {
    found.push(text, Object.hasOwn(VT.spellings, text) ? VT.spellings[text] : null);
    for (const [p, to] of VT.prefixes) if (text.startsWith(p)) found.push(to + text.slice(p.length));
    if (text[0] === "M" && /^[0-9]$/.test(text[1] || "")) found.push("maj" + text.slice(1));
  }
  return found.find((t) => t !== null && VT.named.includes(t)) ?? null;
}
// A progression typed by name ("Cmaj7 Fmaj7", "Am | Dm -> E7"), each chord written up from the major home `home`, and
// the names not read (variations.typed_chart); separators: spaces, commas, bars and arrows
/** @param {string} text  @param {number} home  @returns {{chart: MoveChord[], unread: string[]}} */
export function typedChart(text, home) {
  /** @type {MoveChord[]} */
  const chart = [];
  /** @type {string[]} */
  const unread = [];
  for (const word of text.split(/(?:->|=>|→|[|,\s])+/).filter(Boolean)) {
    const name = readChordName(word), quality = name === null ? null : nameQuality(name.quality);
    if (name === null || quality === null) { unread.push(word); continue; }
    chart.push([between(home, name.root), quality, name.bass === null ? null : between(home, name.bass)]);
  }
  return { chart, unread };
}

/** The rules, in the order the options are listed (variations.RULES)  @type {VarRule[]} */
export const VARIATION_RULES = VT.rules;
/** @param {string} id */
const ruleFamily = (id) => /** @type {VarRule} */ (VARIATION_RULES.find((r) => r.id === id)).family;

// Every rule at every place of the chart where it can be used, by rule, then by place, then by form
// (variations.options); a step that would play a chord twice (round the end of a loop) is left out, and an adding
// option giving the chords an earlier adding option gives at the same place (the rule listed first keeps them)
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {boolean} [loop]  @returns {VarOption[]} */
export function variationOptions(chart, homeMinor = false, loop = false) {
  /** @type {VarOption[]} */
  const out = [];
  for (const rule of VARIATION_RULES) {
    chart.forEach((c, i) => {
      if (rule.id === "rotation") {
        if (loop && i > 0) out.push({ rule: "rotation", at: i, gives: [] });
        return;
      }
      const [before, after] = around(chart, i, loop);
      for (const gives of formsOn(rule.id, c, before, after, homeMinor)) {
        if (playedTwice(rule.family, gives, before, after)) continue;
        const adding = rule.family === "adding";
        if (adding && out.some((p) => ruleFamily(p.rule) === "adding" && p.at === i && sameChords(p.gives, gives))) continue;
        out.push({ rule: rule.id, at: i, gives });
      }
    });
  }
  return out;
}

// The chart an option gives, with the indices of the chords added or put in place (variations.apply)
/** @param {MoveChord[]} chart  @param {VarOption} option  @returns {Varied} */
export function variationApply(chart, option) {
  const { at, gives } = option, family = ruleFamily(option.rule);
  if (family === "adding") return { chart: [...chart.slice(0, at), ...gives, ...chart.slice(at)], changed: gives.map((_, k) => at + k) };
  if (family === "replacing") return { chart: [...chart.slice(0, at), ...gives, ...chart.slice(at + 1)], changed: [at] };
  return { chart: [...chart.slice(at), ...chart.slice(0, at)], changed: [] };
}

// The loop started on each of its chords but the first, in order (variations.rotations)
/** @param {MoveChord[]} chart  @returns {MoveChord[][]} */
export const rotations = (chart) => chart.slice(1).map((_, k) => [...chart.slice(k + 1), ...chart.slice(0, k + 1)]);

// A triad as the seventh chord on its root (variations.key_seventh): on a degree of the key holding the key's triad,
// the key's seventh chord; off the key a major triad a fifth above the chord after it a dominant seventh, another a
// maj7, a minor triad a m7, a diminished one a diminished seventh; any other chord kept, its bass where it is held
/** @param {MoveChord} c  @param {MoveChord | null} after  @returns {MoveChord} */
export function keySeventh(c, after) {
  if (!["", "m", "dim"].includes(c[1])) return c;
  const deg = VT.diatonic.find((d) => d[0] === c[0]);
  const q = deg && deg[1] === c[1] ? deg[2]
    : c[1] === "" ? (after !== null && between(c[0], after[0]) === VS.fourth ? "7" : "maj7")
    : c[1] === "m" ? "m7" : "dim7";
  return [c[0], q, heldBass(c, q)];
}
// A maj7, m7 or dominant seventh chord with its ninth added where the key holds it (variations.ninth_of)
/** @param {MoveChord} c  @returns {MoveChord} */
export function ninthOf(c) {
  const q = VT.ninthOf[c[1]];
  if (q === undefined || !VT.diatonic.some((d) => d[0] === up(c[0], VS.wholeStep))) return c;
  return [c[0], q, heldBass(c, q)];
}
/** @param {MoveChord[]} a  @param {MoveChord[]} b */
const replacedAt = (a, b) => a.flatMap((c, i) => (sameMoveChord(c, b[i]) ? [] : [i]));
// A chart jazzed up a rung at a time (variations.ladder): the chart, its sevenths, the ii-Vs put in front (in a loop
// the first chord's at the end), the tritone substitutes of the dominants a fifth above the next chord, the ninths
/** @param {MoveChord[]} chart  @param {boolean} [homeMinor]  @param {boolean} [loop]
    @returns {{id: string, chart: MoveChord[], changed: number[]}[]} */
export function jazzLadder(chart, homeMinor = false, loop = false) {
  const [triads, sevenths, iiV, tritone, ninths] = VT.rungs;
  const sev = chart.map((c, i) => keySeventh(c, around(chart, i, loop)[1]));
  const adds = sev.map((c, i) => {
    const [before, after] = around(sev, i, loop);
    const g = givesOn("ii-v", c, before, after, homeMinor);
    return g === null || playedTwice("adding", g, before, after) ? [] : g;
  });
  /** @type {[MoveChord, boolean][]} */
  const items = [];
  sev.forEach((c, i) => {
    if (!(loop && i === 0)) for (const a of adds[i]) items.push([a, true]);
    items.push([c, false]);
  });
  if (loop && sev.length) for (const a of adds[0]) items.push([a, true]);
  const two = items.map((x) => x[0]);
  const three = two.map((c, i) => {
    const [before, after] = around(two, i, loop);
    const g = givesOn("tritone", c, before, after, homeMinor);
    const fifthDown = after !== null && between(c[0], after[0]) === VS.fourth;
    return g !== null && fifthDown && !playedTwice("replacing", g, before, after) ? g[0] : c;
  });
  const four = three.map(ninthOf);
  return [{ id: triads, chart: [...chart], changed: [] }, { id: sevenths, chart: sev, changed: replacedAt(chart, sev) },
    { id: iiV, chart: two, changed: items.flatMap((x, k) => (x[1] ? [k] : [])) },
    { id: tritone, chart: three, changed: replacedAt(two, three) }, { id: ninths, chart: four, changed: replacedAt(three, four) }];
}

// Which form of the ii an option is, when it is the second of the applied ii or the ii-V, else "" (variations.form_words)
/** @param {MoveChord[]} chart  @param {VarOption} option  @param {boolean} [homeMinor]  @param {boolean} [loop]
    @returns {string} */
export function variationForm(chart, option, homeMinor = false, loop = false) {
  if (option.rule !== "applied-ii" && option.rule !== "ii-v") return "";
  const [before, after] = around(chart, option.at, loop);
  const first = givesOn(option.rule, chart[option.at], before, after, homeMinor);
  return first && sameChords(first, option.gives) ? "" : VT.otherForm[option.gives[0][1]];
}

// The option in words (variations.words): "C7 added before F: the applied V7 of F". `name` names a chord in the key
// shown (the Python takes the key's name and names with moves.spelled; theory.js names no seventh chord, the page does)
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {VarOption} option
    @param {boolean} [homeMinor]  @param {boolean} [loop]  @returns {string} */
export function variationWords(name, chart, option, homeMinor = false, loop = false) {
  if (option.rule === "rotation") {
    return `the loop started on ${name(chart[option.at])}: ${variationApply(chart, option).chart.map(name).join(" ")}`;
  }
  const c = chart[option.at], [, after] = around(chart, option.at, loop);
  let what;
  if (option.rule in VT.beforeV) {
    what = VT.what[option.rule].replace("{numeral}", VT.beforeV[option.rule][homeMinor ? 1 : 0]);
  } else if (option.rule === "flat-vii-for-v") {
    what = famOf(c) === "dominant" ? `the backdoor dominant of ${name(/** @type {MoveChord} */ (after))}` : "♭VII in place of V";
  } else if (option.rule === "v-for-flat-vii") {
    what = "V in place of VII";
  } else {
    what = VT.what[option.rule].replace("{target}", name(c)).replace("{after}", after === null ? "" : name(after))
      .replace("{numeral}", homeMinor ? "VI in place of i" : "vi in place of I");
  }
  const form = variationForm(chart, option, homeMinor, loop);
  if (form) what += ", " + form;
  const added = option.gives.map(name).join(" ");
  return ruleFamily(option.rule) === "adding" ? `${added} added before ${name(c)}: ${what}` : `${name(c)} replaced by ${added}: ${what}`;
}

// ---------------------------------------------------------------- the applied chords (moves.py)
// For every chord of a chart, whether it is a chord added in front of another, of which kind and in front of which
// chord: the applied dominant, the tritone substitute of that dominant, the backdoor dominant, the applied ii
// (moves.applied_by_chord, one pass, each chord against the next; moves.applied_across, a chord the one pass leaves
// tried against the chords its neighbour leads into). A chart is the variations' (MoveChord: up from the major home);
// held chords (the same root, notes and bass in a row) are merged first and the results index the merged chords
// (`merge` gives each one's places). The kinds, words and distances are TABLES.applied; the major scale TABLES.major.
// A description of a chart, never a label: no move found changes.
const AT = TABLES.applied, AS = AT.steps;
const [DOMINANT, TRITONE_SUB, BACKDOOR, APPLIED_II] = AT.kinds;
/** @typedef {{root: number, family: string, bass: number}} Heard  one way to hear a chord (moves.Reading) */
/** @typedef {{c: MoveChord, root: number, family: string | null, tones: number[], bass: number}} Seen  a chord as the finder sees it (moves.Seen) */
/** @typedef {{kind: string, to: number}} Applied  an applied chord: its kind and the index of the chord it is applied to */
/** @param {MoveChord} c  @returns {Seen} */
function seen(c) {
  const q = qualityOf(c[1]);
  return { c, root: c[0], family: q.family, tones: q.tones, bass: c[2] === null ? c[0] : c[2] };
}
/** @param {Seen} a  @param {Seen} b  the same root, notes and bass (moves.Seen's equality) */
const sameSeen = (a, b) => a.root === b.root && a.bass === b.bass
  && [...a.tones].sort((x, y) => x - y).join() === [...b.tones].sort((x, y) => x - y).join();
// Successive equal chords as one: for each chord once merged, [its first place, one past its last] (moves._merge)
/** @param {MoveChord[]} chart  @returns {[number, number][]} */
export function merge(chart) {
  /** @type {[number, number][]} */
  const out = [];
  chart.forEach((c, i) => {
    const last = out[out.length - 1];
    if (last && sameSeen(seen(chart[last[0]]), seen(c))) last[1] = i + 1;
    else out.push([i, i + 1]);
  });
  return out;
}
// Rule 2 of reading a chart (moves.suspended_on_bass): a major chord over the note a whole step above its root (F/G),
// or a minor seventh or half-diminished chord over the note a fourth above it (Dm7/G), is also a suspended chord on
// its bass
/** @param {Seen} s  @returns {Heard | null} */
function suspendedOnBass(s) {
  if (s.family === null) return null;
  const step = between(s.root, s.bass);
  const seventh = s.family === "half-diminished" || (s.family === "minor" && s.tones.includes(AS.minorSeventh));
  return (s.family === "major" && step === AS.wholeStep) || (seventh && step === AS.fourth)
    ? { root: s.bass, family: "suspended", bass: s.bass } : null;
}
// Rule 3 (moves.rootless_dominant): a diminished chord a half step under the next root of another root is also the
// dominant a major third below its own root, without that root (E° before F: C7/E)
/** @param {Seen} s  @param {number | null} nextRoot  @returns {Heard | null} */
function rootlessDominant(s, nextRoot) {
  if (s.family !== "diminished" || nextRoot === null || between(s.root, nextRoot) !== AS.halfUp) return null;
  return { root: between(AS.majorThird, s.root), family: "dominant", bass: s.bass };
}
// Each chord's readings: its own, then rule 2's and rule 3's when they apply; none for a chord with no family
// (moves.readings). Rule 3's next chord is the first after it with another root
/** @param {Seen[]} chords  @returns {Heard[][]} */
function readings(chords) {
  return chords.map((s, i) => {
    if (s.family === null) return [];
    const after = chords.slice(i + 1).find((t) => t.root !== s.root);
    const others = [suspendedOnBass(s), rootlessDominant(s, after === undefined ? null : after.root)];
    return [{ root: s.root, family: s.family, bass: s.bass }, ...others.filter((r) => r !== null)];
  });
}
// Whether the chord a, a plain major chord (no maj7), counts as an applied dominant before the reading t of the next
// chord: when it holds a note outside the major home's scale, or is V of the home going to its I (moves._triad_applies)
/** @param {Seen} a  @param {Heard} t */
const triadApplies = (a, t) => plainMajor(a.c)
  && (outsideScale(a.c) || (a.root === AS.fifth && t.root === AT.homeRoot && t.family === "major"));
// Whether the reading r of a chord is of one of the three dominant kinds before the reading t of the next chord, by
// the distance up from r's root to t's (moves._applied_test): a fourth for the applied dominant (a dominant, a
// suspended chord, or a plain major triad `triad` lets in), down a half step for the tritone substitute, a whole step
// up to a major chord for the backdoor dominant
/** @param {string} kind  @param {Heard} r  @param {Heard} t  @param {boolean} triad */
function appliedTest(kind, r, t, triad) {
  const upTo = between(r.root, t.root);
  if (kind === DOMINANT) {
    return upTo === AS.fourth && (r.family === "dominant" || r.family === "suspended" || (r.family === "major" && triad));
  }
  if (kind === TRITONE_SUB) return r.family === "dominant" && upTo === AS.halfDown;
  return kind === BACKDOOR && r.family === "dominant" && upTo === AS.wholeStep && t.family === "major";
}
// The first of the three dominant kinds a reading of the chord a has before a reading of the next, or null
// (moves._dominant_kind)
/** @param {Seen} a  @param {Heard[]} ra  @param {Heard[]} rb  @returns {string | null} */
const dominantKind = (a, ra, rb) => AT.kinds.slice(0, 3)
  .find((k) => ra.some((r) => rb.some((t) => appliedTest(k, r, t, triadApplies(a, t))))) ?? null;
// The readings of the chord b an applied ii is measured from: those by which b is of its kind before its next chord
// (rc), else its dominant readings (moves._heads)
/** @param {Seen} b  @param {Heard[]} rb  @param {Heard[]} rc  @param {string | null} kind */
const heads = (b, rb, rc, kind) => (kind === null ? rb.filter((r) => r.family === "dominant")
  : rb.filter((r) => rc.some((t) => appliedTest(kind, r, t, triadApplies(b, t)))));
// Whether a reading of a chord is minor or half-diminished a fifth above one of the next chord's heads, or a half step
// above a tritone substitute (moves._applied_ii)
/** @param {Heard[]} ra  @param {Heard[]} hs  @param {string | null} kind */
const appliedIi = (ra, hs, kind) => ra.some((r) => (r.family === "minor" || r.family === "half-diminished") && hs.some((h) =>
  between(r.root, h.root) === AS.fourth || (kind === TRITONE_SUB && between(h.root, r.root) === AS.halfUp)));
// The key told minor, a minor chord on the minor home is never an applied ii (moves._home_left)
/** @param {Seen} s  @param {string | null} kind  @param {boolean} minor */
const homeLeft = (s, kind, minor) => (minor && kind === APPLIED_II && s.root === AT.minorHome && s.family === "minor" ? null : kind);
// The one pass on chords once merged; a loop is read twice in a row, the first copy kept (moves._applied)
/** @param {Seen[]} chords  @param {boolean} loop  @param {boolean} minor  @returns {(Applied | null)[]} */
function onePass(chords, loop, minor) {
  const n = chords.length, seq = loop ? [...chords, ...chords] : chords, heard = readings(seq);
  /** @type {(Applied | null)[]} */
  const out = [];
  for (let i = 0; i < n; i++) {
    if (i + 1 === seq.length) { out.push(null); continue; }
    const rb = heard[i + 1], rc = i + 2 < seq.length ? heard[i + 2] : [];
    let kind = dominantKind(seq[i], heard[i], rb);
    if (kind === null) {
      const nextKind = dominantKind(seq[i + 1], rb, rc);
      if (appliedIi(heard[i], heads(seq[i + 1], rb, rc, nextKind), nextKind)) kind = APPLIED_II;
    }
    kind = homeLeft(seq[i], kind, minor);
    out.push(kind === null ? null : { kind, to: (i + 1) % n });
  }
  return out;
}
// The chord i tried against the chords after it, `out` holding what the reading across gives them: the next chord,
// then the chord that one is applied to, along that chain; the first for which a test holds is the target; with n
// (a loop read twice), a candidate stays less than n chords on (moves._across_target)
/** @param {Seen[]} seq  @param {Heard[][]} heard  @param {(Applied | null)[]} out  @param {number} i
    @param {number | null} n  @returns {Applied | null} */
function acrossTarget(seq, heard, out, i, n) {
  /** @type {number | null} */
  let j = i + 1;
  while (j !== null && j < seq.length && (n === null || j - i < n)) {
    /** @type {Applied | null} */
    const to = out[j];
    const kd = to !== null && to.kind !== APPLIED_II ? to.kind : null;
    const rc = to !== null && kd !== null ? heard[to.to] : [];
    let kind = dominantKind(seq[i], heard[i], heard[j]);
    if (kind === null && appliedIi(heard[i], heads(seq[j], heard[j], rc, kd), kd)) kind = APPLIED_II;
    if (kind !== null) return { kind, to: j };
    j = to === null ? null : to.to;
  }
  return null;
}
// The reading across on chords once merged, from the last chord to the first (moves._across)
/** @param {Seen[]} chords  @param {boolean} loop  @param {boolean} minor  @returns {(Applied | null)[]} */
function across(chords, loop, minor) {
  const n = chords.length, seq = loop ? [...chords, ...chords] : chords, heard = readings(seq);
  const one = onePass(seq, false, false);   // the one pass, before the minor home is left
  /** @type {(Applied | null)[]} */
  const out = seq.map(() => null);
  for (let i = seq.length - 1; i >= 0; i--) {
    const found = one[i] || acrossTarget(seq, heard, out, i, loop ? n : null);
    const kind = homeLeft(seq[i], found === null ? null : found.kind, minor);
    out[i] = kind === null || found === null ? null : { kind, to: found.to };
  }
  return out.slice(0, n).map((a) => (a === null ? null : { kind: a.kind, to: a.to % n }));
}
/** @param {MoveChord[]} chart */
const mergedSeen = (chart) => merge(chart).map(([first]) => seen(chart[first]));
// For each chord once merged, its kind and the chord it is applied to (the next; with `loop`, the first for the last),
// or null: the one pass (moves.applied_by_chord); `minor`, the key told minor, leaves the minor home chord
/** @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]  @returns {(Applied | null)[]} */
export const appliedByChord = (chart, loop = false, minor = false) => onePass(mergedSeen(chart), loop, minor);
// The same read across (moves.applied_across): D7 Dm7 G7 Cmaj7 gives D7 applied to G7, index 2
/** @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]  @returns {(Applied | null)[]} */
export const appliedAcross = (chart, loop = false, minor = false) => across(mergedSeen(chart), loop, minor);
// The indices of the chords left without the applied chords (moves.left_chords)
/** @param {(Applied | null)[]} applied  @returns {number[]} */
export const leftChords = (applied) => applied.flatMap((a, i) => (a === null ? [i] : []));
// The places of the chords strictly between the chord i and the chord `to` it is applied to, among n chords: a loop's
// target may come round past the end (moves._between)
/** @param {number} i  @param {number} to  @param {number} n  @returns {number[]} */
export const chordsBetween = (i, to, n) => [...Array(between(i + 1, to, n)).keys()].map((s) => up(i, 1 + s, n));
/** @param {string[]} names  the chords between, named: ", across Dm7", or nothing */
const acrossWords = (names) => (names.length ? `, ${AT.across} ${names.join(" ")}` : "");
// An applied chord in words, its target named as given: "the applied dominant of F", "the ii of C7", with the chords
// between "the applied dominant of G7, across Dm7" (moves.applied_words); short, under a chord, "V of G7, across Dm7"
// (moves.applied_mark)
/** @param {string} kind  @param {string} target  @param {string[]} [over]  @returns {string} */
export const appliedWords = (kind, target, over = []) => `${AT.words[kind]} ${target}${acrossWords(over)}`;
/** @param {string} kind  @param {string} target  @param {string[]} [over]  @returns {string} */
export const appliedMark = (kind, target, over = []) => `${AT.marks[kind]} ${target}${acrossWords(over)}`;
// For each chord of a chart once merged, the words of an applied chord read across (the mark when `short`), its
// target and the chords between named by `name`, null for a chord left (moves.chord_applied_words, which takes the
// key's name; here a function that names a chord in the key, and the key told minor or not)
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]
    @param {boolean} [short]  @returns {(string | null)[]} */
export function chordAppliedWords(name, chart, loop = false, minor = false, short = false) {
  const merged = merge(chart).map(([first]) => chart[first]), found = appliedAcross(chart, loop, minor);
  const say = short ? appliedMark : appliedWords;
  return found.map((a, i) => (a === null ? null
    : say(a.kind, name(merged[a.to]), chordsBetween(i, a.to, found.length).map((k) => name(merged[k])))));
}
// The line of the chords left, read across: "Left without the applied chords: Cmaj7 Fmaj7"; null when no chord is
// applied (moves.chord_left_words)
/** @param {(c: MoveChord) => string} name  @param {MoveChord[]} chart  @param {boolean} [loop]  @param {boolean} [minor]
    @returns {string | null} */
export function chordLeftWords(name, chart, loop = false, minor = false) {
  const merged = merge(chart).map(([first]) => chart[first]), found = appliedAcross(chart, loop, minor);
  const left = leftChords(found);
  return left.length === found.length ? null : `${AT.left}: ${left.map((i) => name(merged[i])).join(" ")}`;
}

// ---------------------------------------------------------------- chords left waiting (waiting.py), on any note clock
// Which chord waits for which, read left to right with a pile, or round a loop as a ring of steps; every rule compares
// places on the chain of fifths, so the same readings hold on 19 and 31 notes (waiting.py says the rules, their
// sources and the home score, a heuristic of this program). A chord is {place, family, seventh}: its root as a place
// on the chain of fifths from C (fifths up), "maj", "min" or "dim", and "", "7", "maj7", "m7", "ø7" or "°7"; a key
// {tonic, mode}: a place, and a mode of TABLES.waiting.modes; a clock [n, g]: n notes, a fifth of g steps.
/** @typedef {{place: number, family: string, seventh: string}} WaitChord */
/** @typedef {{tonic: number, mode: string}} WaitKey */
/** @typedef {[number, number]} WaitClock */
const WT = TABLES.waiting;
/** @type {(place: number, clock: WaitClock) => number} */
export const clockNote = (place, [n, g]) => up(0, place * g, n);
/** @type {(a: number, b: number, clock: WaitClock) => boolean} */
const sameNote = (a, b, clock) => clockNote(a, clock) === clockNote(b, clock);
/** @type {(c: WaitChord) => number[]} its notes as places from C */
export function waitPlaces(c) {
  const s = /** @type {Record<string, number | null>} */ (WT.seventhPlace)[c.seventh];
  return [...WT.familyPlaces[c.family].map((/** @type {number} */ p) => c.place + p), ...(s === null || s === undefined ? [] : [c.place + s])];
}
/** @type {(c: WaitChord, key: WaitKey, clock: WaitClock) => boolean} */
export function inMode(c, key, clock) {
  const low = WT.modes[key.mode], scale = new Set([...Array(7).keys()].map((j) => clockNote(key.tonic + low + j, clock)));
  return WT.familyPlaces[c.family].every((/** @type {number} */ p) => scale.has(clockNote(c.place + p, clock)));
}
/** @type {(c: WaitChord, key: WaitKey, clock: WaitClock) => boolean} */
export const isTonic = (c, key, clock) => sameNote(c.place, key.tonic, clock);
// The rule by which y waits for, and is settled by, the later chord x, or null (waiting.dep)
/** @type {(y: WaitChord, x: WaitChord, key: WaitKey, clock: WaitClock, pop?: boolean) => string | null} */
export function waitDep(y, x, key, clock, pop = false) {
  const d = y.place - x.place, at = (/** @type {number} */ k) => sameNote(d, k, clock), P = WT.places;
  const major = y.family === "maj", dominant = major && y.seventh === "7";
  if (at(0) && y.family === x.family) return "prolongs";
  if (at(P.fifth) && major && y.seventh !== "maj7") return "V/X";
  if (at(P.fifth) && inMode(y, key, clock) && inMode(x, key, clock)) return "diatonic fifth";
  if (at(P["leading tone"]) && y.family === "dim") return "vii°/X";
  if (at(P.fifth) && y.family === "min") return "ii before V";
  if (at(P["flat two"]) && dominant && x.seventh === "") return "tritone sub";
  const ry = y.place - key.tonic, rx = x.place - key.tonic;
  if (sameNote(rx, P.fifth, clock) && x.family === "maj") {
    if (sameNote(ry, P.fourth, clock)) return "IV → V";
    if (sameNote(ry, P["flat six"], clock)) return "♭VI → V";
  }
  if (pop) for (const [a, b, name] of WT.popSteps) if (sameNote(ry, a, clock) && sameNote(rx, b, clock)) return name;
  // The three jazz moves, tried last (waiting.py's docstring: Levine, Tymoczko, Demsey)
  if (y.seventh === "°7" && at(P.tritone) && x.family === "maj") return "passing °7";
  if (dominant && x.family === "maj" && x.seventh === "7" && (at(P["flat two"]) || at(P["chromatic half step"]))) return "half-step V7";
  if (y.seventh === "maj7" && x.seventh === "maj7" && at(P["major third"])) return "major-third keys";
  return null;
}
// The pile after each chord, read left to right (waiting.pile)
/** @type {(chords: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => WaitChord[][]} */
export function waitPile(chords, key, clock, pop = false) {
  /** @type {WaitChord[]} */ const st = [];
  return chords.map((x) => { while (st.length && waitDep(st[st.length - 1], x, key, clock, pop)) st.pop(); st.push(x); return [...st]; });
}
// How many chords of a pile wait: less a tonic chord at its bottom and one on its top (waiting.waiting)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock) => number} */
export function waitCount(p, key, clock) {
  let n = p.length;
  if (n && isTonic(p[0], key, clock)) n--;
  if (p.length > 1 && isTonic(p[p.length - 1], key, clock)) n--;
  return n;
}
// A loop's steps, each chord to the next and the last back to the first: the rule, or null (waiting.ring)
/** @type {(loop: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => (string | null)[]} */
export const waitRing = (loop, key, clock, pop = false) => loop.map((c, i) => waitDep(c, loop[(i + 1) % loop.length], key, clock, pop));
/** @type {(key: WaitKey) => WaitChord} */
const tonicChord = (key) => ({ place: key.tonic, family: WT.tonicFamily[key.mode], seventh: "" });
// How strongly a loop leans towards a key (waiting.home_score: a heuristic of this program)
/** @type {(loop: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => number} */
export function homeScore(loop, key, clock, pop = false) {
  let s = 0;
  waitRing(loop, key, clock, pop).forEach((why, i) => {
    const c = loop[i], next = loop[(i + 1) % loop.length];
    if (why) s += WT.cadential.includes(why) && isTonic(next, key, clock) ? 3 : 1;
    s += inMode(c, key, clock) ? 0.5 : -1;
    if (isTonic(c, key, clock)) s += 0.5;
  });
  const last = loop[loop.length - 1];
  if (!isTonic(last, key, clock) && waitDep(last, tonicChord(key), key, clock, pop)) s += 1;
  if (key.mode !== "major" && key.mode !== "minor") s -= 1.5;
  return s;
}
// The key a loop leans towards and its score: every tonic from -7 to 7 places, every mode; ties to `prefer` (waiting.home)
/** @type {(loop: WaitChord[], clock: WaitClock, pop?: boolean, prefer?: number | null) => [WaitKey, number]} */
export function waitHome(loop, clock, pop = false, prefer = null) {
  /** @type {[WaitKey, number] | null} */ let best = null;
  for (let t = -7; t <= 7; t++) for (const mode of Object.keys(WT.modes)) {
    const key = { tonic: t, mode }, sc = homeScore(loop, key, clock, pop);
    if (!best || sc > best[1] + 1e-9 || (Math.abs(sc - best[1]) < 1e-9 && prefer !== null && t === prefer && best[0].tonic !== prefer)) best = [key, sc];
  }
  return /** @type {[WaitKey, number]} */ (best);
}
// The kind of a phrase's ending from its last two chords, or null (waiting.ending)
/** @type {(a: WaitChord, b: WaitChord, key: WaitKey, clock: WaitClock) => string | null} */
export function waitEnding(a, b, key, clock) {
  const ra = a.place - key.tonic, rb = b.place - key.tonic, at = (/** @type {number} */ r, /** @type {number} */ k) => sameNote(r, k, clock);
  if (at(rb, 0)) {
    for (const [k, name] of /** @type {[number, string][]} */ ([[1, "authentic"], [5, "authentic (vii°)"], [-1, "plagal"], [-2, "♭VII → I"], [-4, "♭VI → I"]])) if (at(ra, k)) return name;
    return null;
  }
  if (at(rb, 1)) return at(ra, -4) && a.family === "min" ? "Phrygian half" : "half";
  if (at(ra, 1) && (at(rb, 3) || at(rb, -4))) return "deceptive";
  if (at(rb, -1)) return "ends on IV";
  if (at(rb, 3)) return "ends on vi";
  return null;
}
// A note's name from its place on the chain of fifths from C: one name per place (waiting.name)
/** @type {(place: number) => string} */
export function placeName(place) {
  const k = place + 1, sharps = Math.floor(k / 7), L = WT.letters;
  return L[((k % 7) + 7) % 7] + (sharps > 0 ? "♯".repeat(sharps) : "♭".repeat(-sharps));
}
// A note of 12 as a place on the chain of fifths from C, ♭II (-5) to ♯IV (6) (waiting.place_of; 12 notes)
/** @type {(semitones: number) => number} */
export function placeOf(semitones) {
  const twelve = /** @type {WaitClock} */ (WT.clocks["12"]);
  for (let p = -5; p <= 6; p++) if (clockNote(p, twelve) === up(0, semitones, twelve[0])) return p;
  throw new Error(String(semitones));
}
// A note's place on the chain of fifths from C, from its name (a letter, then ♯ or ♭ signs; waiting.place_of_name)
/** @type {(note: string) => number} */
export const placeOfName = (note) => WT.letters.indexOf(note[0]) - 1 + 7 * ([...note].filter((x) => x === "♯").length - [...note].filter((x) => x === "♭").length);
// The chords offered next in a key: the mode's triads by degree, then the applied dominant seventh of each but the
// diminished one (waiting.candidates)
/** @type {(key: WaitKey, clock: WaitClock) => WaitChord[]} */
export function waitCandidates(key, clock) {
  const low = WT.modes[key.mode], inW = (/** @type {number} */ r) => r >= low && r < low + 7;
  const degrees = [...Array(7).keys()].map((j) => low + j).sort((a, b) => up(0, a * 4, 7) - up(0, b * 4, 7));
  const family = (/** @type {number} */ r) => (!inW(r + 1) ? "dim" : inW(r + 4) ? "maj" : "min");
  const all = [...degrees.map((r) => ({ place: key.tonic + r, family: family(r), seventh: "" })),
    ...degrees.filter((r) => family(r) !== "dim").map((r) => ({ place: key.tonic + r + WT.places.fifth, family: "maj", seventh: "7" }))];
  const seen = new Set();
  return all.filter((c) => { const k = `${clockNote(c.place, clock)}:${c.family}:${c.seventh}`; return seen.has(k) ? false : (seen.add(k), true); });
}
/** @type {(p: WaitChord[], x: WaitChord, key: WaitKey, clock: WaitClock, pop: boolean) => WaitChord[]} */
function waitPush(p, x, key, clock, pop) {
  const st = [...p];
  while (st.length && waitDep(st[st.length - 1], x, key, clock, pop)) st.pop();
  return [...st, x];
}
/** @type {(p: WaitChord[], seq: WaitChord[], key: WaitKey, clock: WaitClock, pop: boolean) => number} */
const waitAfter = (p, seq, key, clock, pop) => waitCount(seq.reduce((q, x) => waitPush(q, x, key, clock, pop), p), key, clock);
/** @type {(p: WaitChord[], z: WaitChord, key: WaitKey, clock: WaitClock, pop: boolean) => number} */
function waitSettles(p, z, key, clock, pop) {
  let n = 0;
  for (let i = p.length - 1; i >= 0 && waitDep(p[i], z, key, clock, pop); i--) n++;
  return n;
}
// The pile holds the tonic alone (waiting.at_home)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock) => boolean} */
export const waitAtHome = (p, key, clock) => p.length === 1 && isTonic(p[0], key, clock);
// The fewest candidates, each settled by the next, after which the pile holds the tonic alone: [] when it already
// does, null when none is found within `limit` states (waiting.way_home)
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean, limit?: number) => WaitChord[] | null} */
export function wayHome(p, key, clock, pop = false, limit = 4000) {
  if (waitAtHome(p, key, clock)) return [];
  const cs = waitCandidates(key, clock), s = [...p].reverse();
  const eat = (/** @type {number} */ i, /** @type {WaitChord} */ y) => { while (i < s.length && waitDep(s[i], y, key, clock, pop)) i++; return i; };
  /** @type {Map<string, string | null>} */ const prev = new Map();
  /** @type {[number, number][]} */ const queue = [];
  cs.forEach((y, j) => { const st = [eat(0, y), j], k = st.join(); if (!prev.has(k)) { prev.set(k, null); queue.push(/** @type {[number, number]} */ (st)); } });
  while (queue.length) {
    const [i, j] = /** @type {[number, number]} */ (queue.shift()), here = `${i},${j}`;
    if (i === s.length && isTonic(cs[j], key, clock)) {
      /** @type {WaitChord[]} */ const path = [];
      for (let at = /** @type {string | null | undefined} */ (here); at; at = prev.get(at)) path.unshift(cs[+at.split(",")[1]]);
      return path;
    }
    cs.forEach((y2, j2) => {
      if (!waitDep(cs[j], y2, key, clock, pop)) return;
      const k = `${eat(i, y2)},${j2}`;
      if (!prev.has(k)) { prev.set(k, here); queue.push([eat(i, y2), j2]); }
    });
    if (prev.size > limit) break;
  }
  return null;
}
// What could come after a pile (bottom first): groups resolve, prolong, tension and home, each item {chords, why,
// waits} (waiting.next_chords)
/** @typedef {{chords: WaitChord[], why: string, waits: number}} WaitNext */
/** @type {(p: WaitChord[], key: WaitKey, clock: WaitClock, pop?: boolean) => {resolve: WaitNext[], prolong: WaitNext[], tension: WaitNext[], home: WaitNext[]}} */
export function nextChords(p, key, clock, pop = false) {
  const top = p[p.length - 1], cs = waitCandidates(key, clock), homeNow = waitAtHome(p, key, clock);
  const same = (/** @type {WaitChord} */ a, /** @type {WaitChord} */ b) => sameNote(a.place, b.place, clock) && a.family === b.family;
  const item = (/** @type {WaitChord[]} */ chords, /** @type {string} */ why) => ({ chords, why, waits: waitAfter(p, chords, key, clock, pop) });
  const resolve = homeNow ? [] : cs.map((z) => ({ z, n: waitSettles(p, z, key, clock, pop) })).filter(({ z, n }) => n && !same(z, top))
    .sort((a, b) => b.n - a.n).slice(0, 5).map(({ z }) => item([z], waitDep(top, z, key, clock, pop) || ""));
  const prolong = WT.familySevenths[top.family].filter((/** @type {string} */ s) => s !== top.seventh)
    .map((/** @type {string} */ seventh) => item([{ place: top.place, family: top.family, seventh }], "prolongs"));
  /** @type {{it: WaitNext, back: boolean, far: boolean}[]} */ const tension = [];
  for (const z of cs) {
    if (waitSettles(p, z, key, clock, pop) || sameNote(z.place, top.place, clock)) continue;
    const w = cs.find((w) => waitDep(z, w, key, clock, pop)
      && (homeNow ? isTonic(w, key, clock) && w.family === top.family : waitDep(top, w, key, clock, pop)));
    if (w) tension.push({ it: item([z, w], waitDep(z, w, key, clock, pop) || ""), back: sameNote(w.place, top.place, clock),
      far: !sameNote(z.place - top.place, WT.places.fifth, clock) });
  }
  tension.sort((a, b) => +a.back - +b.back || +a.far - +b.far);
  const way = wayHome(p, key, clock, pop);
  return { resolve, prolong, tension: tension.slice(0, 6).map((x) => x.it), home: way && way.length ? [item(way, "way home")] : [] };
}
// A chord of 12 notes, from its root's name and its notes as half steps above the root, read on the chain: the first
// family whose triad it holds, and its seventh; null with none of the three triads (waiting.chord_of; 12 notes)
/** @type {(root: string, tones: number[]) => WaitChord | null} */
export function waitChordOf(root, tones) {
  const family = Object.keys(WT.twelveTriads).find((f) => WT.twelveTriads[f].every((/** @type {number} */ t) => tones.includes(t)));
  if (!family) return null;
  const seventh = family === "maj" ? (tones.includes(10) ? "7" : tones.includes(11) ? "maj7" : "")
    : family === "min" ? (tones.includes(10) ? "m7" : "")
    : tones.includes(10) ? "ø7" : tones.includes(9) ? "°7" : "";
  return { place: placeOfName(root), family, seventh };
}
// A chord's quality as the chart names it (waiting.QUALITY)
/** @type {(c: WaitChord) => string} */
export const waitQuality = (c) => WT.quality[`${c.family}:${c.seventh}`];
// The note at a place as half steps of 12 above place 0, fractional on 19 and 31 notes (waiting.semitones)
/** @type {(place: number, clock: WaitClock) => number} */
export const clockSemitones = (place, clock) => (clockNote(place, clock) * 12) / clock[0];

// ---------------------------------------------------------------- harmony trees (harmony_tree.py)
// The cheapest ways to nest a chord sequence, each part headed by its last chord, a cut explained when the left part's
// last chord waits for the right part's (waitDep), the rhythm choosing among them; harmony_tree.py says the rules, the
// costs and their sources. A tree is {lo, hi, cost, cut, why, left, right}: chords lo..hi-1, a leaf when left is null.
/** @typedef {{lo: number, hi: number, cost: number, cut: number | null, why: string | null, left: HarmonyTree | null, right: HarmonyTree | null}} HarmonyTree */
/** @typedef {{rule: number, unexplained: number, rhythm: number}} TreeCosts */
const HT = TABLES.harmonyTree;
// The metrical strength of a chord starting `onset` beats after the first, in bars of `bar` beats (harmony_tree.strength)
/** @type {(onset: number, bar: number) => number} */
export function treeStrength(onset, bar) {
  if (onset % bar) return 0;
  let v = 1, m = Math.floor(onset / bar);
  while (m % 2 === 0 && v < HT.strongest) { m /= 2; v += 1; }
  return v;
}
// The strength of each chord, from the beats each lasts (harmony_tree.strengths)
/** @type {(beats: number[], bar: number) => number[]} */
export function treeStrengths(beats, bar) {
  let at = 0;
  return beats.map((b) => { const s = treeStrength(at, bar); at += b; return s; });
}
// The `count` cheapest trees, cheapest first, ties in the order the cuts are tried (harmony_tree.trees)
/** @type {(chords: (WaitChord | null)[], strong: number[], key: WaitKey, clock: WaitClock, pop?: boolean, costs?: TreeCosts, count?: number) => HarmonyTree[]} */
export function harmonyTrees(chords, strong, key, clock, pop = false, costs = HT.costs, count = 3) {
  const n = chords.length;
  /** @type {Map<string, HarmonyTree[]>} */ const best = new Map();
  for (let i = 0; i < n; i++) best.set(i + "," + (i + 1), [{ lo: i, hi: i + 1, cost: 0, cut: null, why: null, left: null, right: null }]);
  for (let size = 2; size <= n; size++) {
    for (let lo = 0; lo + size <= n; lo++) {
      const hi = lo + size, top = size > 2 ? Math.max(...strong.slice(lo + 1, hi)) : 0, head = chords[hi - 1];
      /** @type {HarmonyTree[]} */ const found = [];
      for (let cut = lo + 1; cut < hi; cut++) {
        const y = chords[cut - 1], why = y && head ? waitDep(y, head, key, clock, pop) : null;
        let pay = why ? costs.rule : costs.unexplained;
        if (size > 2) pay += costs.rhythm * HT.rhythm[Math.min(top - strong[cut], HT.strongest)];
        for (const a of /** @type {HarmonyTree[]} */ (best.get(lo + "," + cut)))
          for (const b of /** @type {HarmonyTree[]} */ (best.get(cut + "," + hi)))
            found.push({ lo, hi, cost: a.cost + b.cost + pay, cut, why, left: a, right: b });
      }
      found.sort((a, b) => a.cost - b.cost);
      best.set(lo + "," + hi, found.slice(0, count));
    }
  }
  return n ? /** @type {HarmonyTree[]} */ (best.get("0," + n)) : [];
}
// Every part of a tree, the tree first, then its left part's, then its right part's (Tree.parts)
/** @type {(t: HarmonyTree) => HarmonyTree[]} */
export const treeParts = (t) => (t.left && t.right ? [t, ...treeParts(t.left), ...treeParts(t.right)] : [t]);
// The tree as brackets of the chords' names (Tree.text)
/** @type {(t: HarmonyTree, names: string[]) => string} */
export const treeText = (t, names) => (t.left && t.right ? `(${treeText(t.left, names)} ${treeText(t.right, names)})` : names[t.lo]);
