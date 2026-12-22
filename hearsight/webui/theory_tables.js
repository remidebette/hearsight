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
                    variationWords(name, chart, option, homeMinor, loop, t), keySeventh(c, after), ninthOf(c),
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


// ---------------------------------------------------------------- shared low-level helpers
// The mirror swapping a and b sends x to a + (b - x) (pitch.reflect)
/** @param {number} a  @param {number} b  @param {number} x  @param {number} [n]  @returns {number} */
export const reflect = (a, b, x, n = N) => up(a, between(x, b, n), n);
// ---------------------------------------------------------------- the pads (pads.py)
/** @typedef {[number, number]} Pad  a pad's steps up-right and up-left */
/** @type {(layout: string, a: number, b: number) => number} */
export const padNote = (layout, a, b) => TABLES.pads[layout].ur * a + TABLES.pads[layout].ul * b;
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
export const signs = (s) => (s < 0 ? "♭".repeat(-s) : "♯".repeat(s));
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
