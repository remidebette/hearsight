"""Check the chord moves guide (docs/moves.html) against hearsight/moves.py, the guides' shared sound
(docs/guide_sound.js), their on-screen Exquis and its keyboard's lights and key (docs/guide_exquis.js, the instrument
panel of hearsight/webui/), the pad layouts guide's chord shapes and home note (docs/layouts.html) and how the app
serves them, outside the browser.

The page draws every move of the catalogue from its copy of `moves.as_json()` (the `moves-table` block,
compared with the code by scripts/theory_props_test.py) and names, voices and links its chords with its own
JavaScript: the function `guideMusic` in the `moves-music` script, which needs no document. This script runs
that function in Node on every move of the catalogue at the three levels (triads, sevenths, colour) in the
12 major keys, on the long progressions in the 12 keys, and on the three minor forms' cards (moves.MINOR_FORMS) at
the three levels in the relative minor of each of the 12 keys, and checks what comes back, one line per kind:

  names        each chord's name against moves.spelled (B♭7 for ♭VII7 of C, C♯dim7 for ♯i°7)
  numerals     each chord's numeral against moves.numeral ('V7/7', '♯i°7', 'vi(maj7)'); a minor form's from the
               minor home, moves.numeral on the form's own chords ('V7', 'i7', 'iiø7', '♭VImaj7')
  note names   the name of every note of every chord (on the chips, in the pianos' labels) against
               moves.note_names: each note on its own letter up from the root's
  notes        the notes of each chord, its bass with them, against moves.notes
  root moves   each junction's distance between the roots and strong or weak against moves.root_moves (for
               the progressions, loop_shape.strong), the words against moves.root_words
  voicings     every voicing holds exactly the chord's notes, the bass below every other note, every note on
               the drawn keyboard (the module's LO to HI)
  stays        every note shown as staying is a note of both chords (moves.common)
  points       every half step of the catalogue (a move's points) shows, in every key and at every level, as
               a chip from the point's start note to its end note, with the accent
  labels       the progressions' junction labels are the table's (the first move of moves.by_junction), and
               apart from them each junction no move covers has the words of moves.plain_by_junction in that
               key (a bass run's words with its notes named in it), the others none
  tendencies   the line of tendency tones under each junction (the cards of the catalogue and of the minor forms at
               the three levels, the progressions' strips), in the 12 keys: exactly moves.chord_tendency_words on
               the junction's two chords in that key, each note named by its chord, the tone by the chord before's
               names and the note it goes to by the chord after's (moves.tendencies_by_junction with
               moves.note_names for a strip), in order, joined by "; "; a junction with none writes no line; the
               page's card and strip write the line (renderCard, renderStrip)
  applied      the progressions' strips in the 12 keys: each chord's mark (an applied chord, the chord it leads into
               named, then the chords between when it is read across, moves.applied_across) exactly moves.chord_applied_words(short=True), its words (the tile's title and label)
               moves.chord_applied_words, none where the code gives None; the line under the strip exactly
               moves.chord_left_words, none where no chord is applied; the cards carry none; renderStrip writes
               the marks and the line
  minor cards  the minor forms' cards: the page's container and its calls (minorCard, panelMinorKey, a card per
               form drawn by renderCard), the forms in the table in MINOR_FORMS' order, and each card's chords
               named as moves.spelled names the form's chords written up from the major home; their notes,
               voicings, stays, root moves and points are checked with the catalogue's above, and what they
               hand the on-screen Exquis in "panel", with the relative minor's key
  variations   the section "Making another progression from one" (#variations): the page's own state and lists
               (guideMusic's variations, variationActions, variationStrip, on theory.js's port of variations.py) for
               each start of the data block (variations.STARTS) in the 12 keys at the three levels: the last chord
               chosen at the start; for each chord chosen, its name and numeral and the steps listed under it, by
               family, exactly the options of variations.options at its place, each with the chords it gives named
               as moves.spelled names them (a rotation: the whole loop), its rule's name and variations.words; over
               all the chords, every option once; the strip's names (moves.spelled), numerals (moves.numeral, a minor
               start's from the minor home), notes and what each tile hands the on-screen Exquis (moves.notes, the
               key: the relative minor's for a minor start); chains of steps, each taken by choosing a chord then
               pressing its row (a ii-V before the second chord, a ii-V before the first chord added, the tritone
               substitutes of both dominants; a rotation and ii for IV on a loop; mode mixture; the common-tone
               diminished seventh; an applied V7 and the interrupted cadence in a minor key) give at each step the
               chart, the places changed and the steps' words that variations.apply and words give, the options of
               the new chart, and the chord chosen after it (the chord acted on at its new place after an addition,
               the new chord after a replacement, the first after a rotation); Undo gives back the chart, options
               and chord chosen before, step by step back to the start; Start again the start and its last chord;
               every quality a chart reaches is in the block's qualities; on every chart drawn (the starts, typed ones
               among them: a chain of applied chords, one read across, a held chord, a minor key; and after every
               step of the chains), the mark and words under each tile and the line of the chords left are exactly
               moves.chord_applied_words(short=True), chord_applied_words and chord_left_words read across in that
               key, as a loop or not (told minor, the same words from moves.applied_across with the key minor), the
               tiles of a held chord sharing its mark. The page keeps no "Hear" button. Then the
               page's player (stop, play, playButton, cut from its script, run in Node with stand-ins for the shared
               sound, the on-screen Exquis and the clock): a tile strikes its chord's notes on the shared player and
               shows it on the on-screen Exquis; Play on a loop plays it round, back to its first chord, each tile
               lit as its chord sounds; Play again stops it: the shared player stopped, the button back to Play, no
               tile lit, nothing more struck
  lights       a guide's instrument panel in Node, built as docs/guide_exquis.js builds it (its LINK: the
               lights through the PC, out while hidden, the chord struck only), the host
               (panel_host.js) and the link (exquis_link.js), ES modules required, with a stand-in view, panel
               (the properties of <instrument-panel> handed to the host as the element hands them) and document
               and a stand-in for Web MIDI (one output named "Exquis", recording what it is sent, and another
               that must get nothing): switched on with no Exquis (nothing sent, the state says so), the Exquis
               plugged in, a made-up sequence of chords handed to it as the guides do (GuideExquis.hand; some
               sharing notes, one struck twice), a chord pointed at, the Exquis unplugged and plugged again,
               switched off. Every message is Note On 0x90 velocity 127 or Note Off 0x80 on channel 1; MIDI is
               asked for once, without SysEx; plugging in sends Note Off for all 128 notes first; after each
               chord the notes left on are exactly that chord's, and a note two chords share is not sent again;
               a chord pointed at, and the pointer going, send nothing; switched off, none is left on and a
               chord sends nothing; guide_sound.js's ready() gives null (no samples) with no audio, and strike()
               does not throw. Then through the app (a page it serves), with stand-ins for fetch, the window and the document:
               with a keyboard, the notes posted after each chord (struck in a burst, the app answering the
               later posts sooner) are each chord's, in order, one post at a time, none for a set unchanged,
               all off when the page is hidden, the chord again when shown, all off when switched off and,
               switched on again, on leaving the page (a keepalive post); Web MIDI never asked. With an app
               that has no keyboard, or no app (404), Web MIDI as before and nothing posted; with no Web MIDI
               and no keyboard, or an app that answers an error, the error said and the switch off. What a
               listener of the panel's onKeyboard hears (the guide's status line): the state at once, the
               browser's question, the Exquis found, and the last state. The key: a guide's keys handed to the
               panel reach the keyboard's scale display (root 06 and degrees 08, after Developer Mode's mask 20
               and the read's wait) while "key on my Exquis" is on, nothing while it is off or None is chosen
               (the keyboard's own key put back then), entered again on automatic; SysEx asked for once
  light rule   hearsight/exquis_lights.messages (the app's copy) against ExquisLink.lightMessages on 400 seeded
               pairs of note sets
  shared sound the guides load guide_sound.js and none holds an oscillator of its own; the live page and
               guide_sound.js read no soundfont, decode nothing and make no oscillator or compressor: only the shared
               player does (hearsight/webui/sound.js, an ES module), which the live page's module imports and the
               guides' loader (guide_theory.js) imports from the places guide_exquis.js uses (../hearsight/webui/, then
               beside the page) and hands guide_sound.js (GuideTheory.ready). The guides' Sound menu on it in Node
               (scripts/sound_world.js's stand-ins), with the player handed a moment later, with the smplr trial asked
               for in the page's address, with no player, and with the soundfont's site out of reach: no script
               element but the cut files beside the page, the player made with our engine or smplr's as asked; a
               chord before the player has loaded silent; at once after, nothing until its samples are decoded, then that
               chord, once, unless another was struck or stop() called meanwhile; once decoded, wholly sampled at the electric
               piano's levels; ready() gives them, got null silent; stop() fades every note; the simple synth
               chosen: the synth (one triangle a note, the bass 0.22, the others 0.13), nothing fetched, the choice
               kept; no player: silent and said; no site: silent and said, the next chord asks again. The keyboard's
               switches are the panel's only: GuideSound.controls (in Node, a stand-in document) builds the Chords
               and Sound menus and the status and no button, no guide has a switch of its own, guide_exquis.js builds the
               <instrument-panel> with the guides' link (relay, dark when hidden, the chord struck only) and shows
               what it says; no guide, nor guide_sound.js or guide_exquis.js, talks to a keyboard itself
               (requestMIDIAccess, /api/lights, Developer Mode's 0x7E). The
               sound the menu shows: the electric piano with nothing stored (first in the menu's list), the
               reader's choice when stored, the chord moves guide's earlier key, the default for an unknown name
  chords menu  the bar's Chords menu (GuideSound.controls builds it before the Sound menu): block chords with nothing
               stored or an unknown name, arpeggios when stored; on the shared player in Node (the simple synth):
               block chords by default exactly as before (every note at once, 20 ms ahead, in the order given, the
               bass 0.22, the others 0.13, all for the length given); arpeggios chosen in the menu, stored under
               transcriptor.guideChords and shown by another page's menu; then a triad with its bass in a loop's
               slot (1.1 s) and in 2 s, a seventh chord with its bass, each bass first and the others rising, a step
               of at most 0.23 s with the last note started by half the length, each note ringing to the chord's
               end; one note and an interval as before; a chord struck while an arpeggio still starts its notes
               stops it, the next chord of a loop a slot later does not; block chords chosen again, as before
  panel        what each chord of the guide hands the on-screen Exquis (GuideExquis.show), every move at every
               level and both progressions in the 12 keys: the root and the notes against moves.notes (the MIDI
               notes being the voicing's, bass first, and holding exactly those notes), the key's tonic, its
               major scale (scales.MAJOR_SCALE up from it), its note names (moves.as_json's keys) and its name
               (a minor form's card: the relative minor's tonic, the natural minor scale from it, "A minor");
               the view's drawing (hearsight/webui/exquis_pads.js) and docs/guide_exquis.js load in Node (exquisPads,
               GuideExquis; the element itself is Vitest's, scripts/exquis_view.test.mjs),
               and GuideExquis.baseFor puts pad 0 on the highest tonic not above the lowest note given, within
               the menus' C0 to B5, from every tonic and lowest note; GuideExquis.padLayout gives the layout
               stored (the Exquis layout with none), read when asked; the guides load guide_exquis.js and none holds
               its own copy of the pad rules (padNotes, keyTriads). docs/theory_pages.js's own `sound` and `padKeys`, cut
               from the page and run in Node with stand-ins (the whole page would need a document): the chords of a
               figure with no key (C F G Am twice) are handed the key already on the pads, so pad 0 stays put, before
               any key is chosen (the first chord's own key), after the key menu chose C major, D major, A minor (each
               one's), and after a figure with its own key (that key); each chord's name spelled in that key; its
               setKey puts the key chosen on the pads; a note alone (soundNote, the clocks of notes.html) the same,
               struck at its one pitch from G3 up, shown as a chord of that note with its onsets. docs/layouts.html's own shapeChord, progChord, panelChord,
               homeNote, layoutPlayed and modeKey, cut from the page and run in Node with its data block, the real
               GuideExquis.baseFor and a stand-in for padLayout: in both layouts every shape's pads play its
               quality's tones (pitch.chord_tones, close above the root) and every root of a progression's path is
               the chord's root above the home note, modulo the octave; on each of the 12 home notes, the on-screen
               Exquis showing each layout (and neither: the Exquis layout's), every card of the map of chord
               shapes hands its chord on the home note (the name, the pitch classes) and the home note's major key
               (tonic, scale, the block's note names, name), the line under its title its other name (alsoCalled:
               m7♭5's "half-diminished seventh, Cø7" on C, ALSO_CALLED; none for the others), and every chord of every progression its own. A card's
               notes on the pads of its shape, worked out from hearsight/pads.py: pad 0 on baseFor(home,
               data-gx-low), the home root two octaves above it unless a note would then be on no pad of the device
               (pads.window_notes), then one. A progression's notes in the voicing the page's switch shows. First,
               the default, the shapes, worked out here (shape_loop): each chord its root and the tones a card of
               its quality plays above it, the roots in one window of 12 half steps, picked among the 12 round the
               home root by every note on a pad of both layouts, then the worst root move round the loop, then
               nearest a fourth below, then the lower; on C the nine progressions' shapes typed by hand; no root
               move above a fifth (7) in any key. The voicing on load: the shapes when nothing good is kept or the
               storage is refused, else the choice kept, read back once kept. Second, the owner's rule "smooth,
               one octave", worked out here (smooth_loop): one window of 12 half steps for the loop, picked among the 12 round
               the home root by the worst move round the loop, then nearest a fourth below, then the lower; each
               chord its note names once each, inside that window, a note two chords in a row share at one pitch
               (the last to the first too), every note on a pad of both layouts, the same notes whichever layout
               is shown, the window the page picks the rule's, and on C the nine progressions' voicings typed by
               hand; every card's note on a pad; the notes decoded ahead exactly the lowest to the highest played; every mode's key has the home note as tonic, so pad 0 moves only with
               the home note; the page hands the panel a key only from sound() and the home note's redraw, the
               chips and the loop play through progChord, and it sets the home note only from its menu
  shape map    the layouts guide's drawings of chord shapes, drawn by its own drawShape (with its pad, at and the
               rest, cut from the page and run in Node into a stand-in for the SVG): every quality in both layouts
               as the map's cards draw it, every chord of the progressions as their small shapes. Each drawing cut
               to its own shape (the pads of the box round it, half a pad more on each side), at its scale (1.05,
               0.75); its pale pads on one grid, each lit pad's hexagon centred where a pale pad at that place is
               (at(p, r) on that grid), every line and triangle corner between chord tones on those centres, and
               each lit pad named by its note (the layout's steps in hearsight/pads.py, the root on C);
               a card showing alsoCalled's line under its title, hidden when empty; one menu on the page, the
               Home note (no root-sel, key-sel or MAP_BOX)
  range        the layouts guide's complete range, found by its own completeRange (cut from the page and run in
               Node with its data block) on every setting: the notes are pads.window_notes, the run is as long as
               best_layout.complete, all on pads, the half step just below and just above on none; each half step
               from the lowest note to the highest "in" the run, "out" of it on a pad, or a "gap" as Python finds
               them. The figure of section 2 drawn from the tilted Tonnetz's (completeRange("tonnetz"), drawRange
               in the home note's redraw, its board, strip and caption), its words holding none of the run's numbers
  room         the layouts guide's table of room for chord moves, from its own roomRows (cut from the page and run in
               Node with its data block): a row per setting in pads.SETTINGS' order, for the player's right, up-right
               and up-left the step a pad makes and the longest line of pads as pads.room gives them, and after how
               many pads the same note name comes back as best_layout.comes_back does, the cell's words saying both;
               the table filled from roomRows, each step named by the page's stepCell
  strips       the layouts guide's table of chords in a row, from its own stripRows (cut from the page and run in
               Node with its data block): a row per Tonnetz setting in pads.SETTINGS' order, a cell per cycle (L and
               R, P and L, P and R): the step that walks it (triads.along), the most triangles in a row along it as
               pads.strips gives them, the cycle's length (triads.cycle), the cell's words saying both; the table
               filled from stripRows
  bands        the layouts guide's table of sides in a row, from its own bandRows (cut from the page and run in Node
               with its data block): a row per Tonnetz setting, a cell per direction: the step and the most sides
               in a row with both triangles on the device (pads.bands), along the major thirds the whole regions
               of three sides; the table filled from bandRows
  tours        the theory guide's figure "Play all 24 chords once": its own tourFigure, tourGrid and tourArrow (cut
               from the page with gridNote and noteMoves and run in Node with theory.js) for the five tours from each
               of the 24 chords: the chords (triads.tour), the words of each step with its key stretch
               (triads.key_stretch) and numerals, the 24 chords once on a patch the tours share, each arrow across
               the side of the notes kept (whole, or in two halves at the patch's opposite edges)
  gollin       the theory guide's figure of Gollin's sevenths in three dimensions (figure 3f): its own gollinFigure
               (cut from the page with GOLLIN_EYE and run in Node with theory.js) from each of the 12 notes with
               nothing and each chord of the block chosen: the 27 notes (shapes.gollin_note), the 16 tetrahedra and
               their chords (gollin_chord), each tetrahedron's four notes its chord's, two sharing at most an edge, the
               same block whatever is chosen; the name tags of the chords lit apart from each other and the
               notes (first view); the chords lit (shapes.seventh_flips: three notes kept, then two), the
               three-note flip a whole step, the chain Play walks and the words
  dance        the theory guide's figure of the ring of augmented triads: its own danceFigure (cut from the page and
               run in Node with theory.js) with no chord, each of the 28 chords and every pair: the ring
               (triads.ring), the 48 lines (triads.neighbours), the chords one half step away and the words, the way
               between two chords (triads.path) and its half steps (triads.half_steps); drawn as buttons, the way
               played through playSeq
  moves        the theory guide's figures of one move on the Tonnetz: its own moveFigure (cut from the page with
               gridNote and run in Node with theory.js) for P, L, R, S, N and H from each of the 24 chords: the chord
               it lands on (triads.FLIPS, MORE), the notes kept (triads.held), each note's move adding up to
               triads.half_steps, the chains of flips (every word of three that triads.run takes there), every
               triangle on the grid with its notes at their places by the grid's own steps and sharing a side with
               the one before, the patch, the words; drawn as buttons, Play and Play the chain through playSeq
  pole         the theory guide's figure of H: its own poleFigure (cut from the page and run in Node with theory.js)
  solid        the same figure's octahedron as a solid: its own poleSolid at several angles (in Node with theory.js)
               for each of the 24 chords with each chord of its P and L cycle at the top: the chord and triads.H's,
               the six notes of triads.hexatonic and each one's opposite (triads.opposite), the eight faces of
               triads.faces; drawn, each note through the centre from its opposite, two notes on a line through the
               centre exactly when not joined (triads.joined), the top chord's face above the centre; the strip on
               the Tonnetz with the cycle's six triangles once and two again, the two lines of its augmented triads,
               an arrow from each note two rows straight up or down to its opposite; the words; drawn as buttons, Play
  torus        the theory guide's Tonnetz on a torus (figure 3b): its own torusFigure (in Node with theory.js) from
               each home chord, flat, half rolled and glued, turned: the 24 triads once, each on its square
               (triads.torus_cell) with its notes at the places of triads.torus_note, the cycle of the pair lit
               (triads.cycle); every side one step, the pair's circles bold; the notes; flat, the Tonnetz's steps
  regions      the theory guide's one-octave regions (figure 3e): its own regionFigure (cut from the page with padId,
               REGION_PRESETS and swapWords, run in Node with theory.js) on each preset and on a walk of swaps from the
               block, touching by pads and by thirds, on three bases, against hearsight/regions.py: the 61 pads in the
               order of regions.SEEN with their MIDI notes (pads.pitch, Tonnetz layout) and names; "in" exactly the
               region, "come" exactly where regions.swaps on the 61 pads takes a note (and the pad it leaves), every
               other pad "off", "far" when it touches no pad of the region but the one holding its note, else "cut";
               the chords of regions.triads_inside with their pads and MIDI notes; regions.width, the shape's name
               (regions.at_corner), the notes from low to high; every preset a region by pads; swapWords' octaves;
               the view "Pavement" (pavementFigure on RG_PAVE) of every region shown and of the presets on every base:
               each pad of the window once, in the copy regions.copy_of gives, tinted by the copy's coordinates in
               regions.period_basis, each copy at most 12 pads with different notes, the region's own its 12, the
               device's pads, the MIDI note a tap plays, the borders and the device's edge exactly where they lie
  mirror       the theory guide's mirror (figure 3c): its own mirrorFigure (cut from the page with gridNote and run in
               Node with theory.js) from the 24 home chords, with each of the 12 mirrors (the tonic swapped with each
               note), on three loops (the key's first preset, four chords from outside it, the preset that borrows):
               each chord on a triangle of the grid holding its notes, its twin triads.mirror's, on the half turn of
               it about the centre, the middle of two notes the mirror swaps (pitch.reflect); the readout (the mode
               on the same home note, modes.same_home_mode; the home chord's twin, home_chord_mirror, with the twin's
               numerals; where the home note goes, mirror_mode); each chord and twin borrowed as modes.borrowing
               says, the summary line; the chooser's 12 labels; the slide by -1, 0, 1, 3 (modes.slide, mode_from,
               refused for a loop that borrows); what lights as each step of Play and Play mirror sounds (the chord's
               or twin's triangle, row and notes), and, by the style sheet's cascade, a sounding twin, chord, row and
               clock note drawn otherwise than at rest; the axis on the clock; drawn, the twelve mirrors and P, L, R
  towers       the theory guide's figures of the diminished seventh chords between the P and R cycles (2g, 2h):
               its own towerFigure, towerGrid, prismFigure and prismSolid (cut from the page with gridNote and run in
               Node with theory.js): the ring (triads.dim_ring), its lines (triads.octa_neighbours), the way between
               every pair (triads.octa_path, octa_steps); the 24 triads on the grid, each with its minor third on its
               diminished seventh chord's line; for each chord with each chord of its P and R cycle at the top, the
               square antiprism's notes, faces, edges and far chord (triads.octatonic, square_faces, edge, far) flat,
               on the Tonnetz and as a regular solid at several angles; drawn as buttons, played
  dance grid   the same figure's Cube Dance on the Tonnetz, its own danceGrid: the 24 triads once on the grid, the
               lines of major thirds in triads.ring's order, the last the first again, each triangle on its augmented
               triad's line (triads.region_of) with its P and L across its other sides (the top row the bottom one
               again), each line's triangles its region, each strip a P and L cycle; a click lights both drawings
  cycles       the theory guide's figure "Cycles of two flips": its own cycleFigure (cut from the page and run in
               Node with theory.js) for each pair of flips from each of the 24 chords: the chords and flips of
               triads.cycle with the first chord again, the corners of the row (each triangle's three its chord's
               notes), each step's words (the notes kept, triads.held; the note that moves, triads.leaving, up or
               down a half or whole step), the notes, their scale (scales.symmetric_named) and how many cycles
               (triads.cycles); the figure's triangles buttons that play their chord, Play through playSeq once
  shapes       the page of shapes (docs/shapes.html), figure A: its own shapeFigure (cut from the page with gridNote,
               gridPatch and place and run in Node with theory.js) for every shape on every root in the 24 keys
               against hearsight/shapes.py: the notes, names, chords of the same notes, triads inside, twin and image
               in the key's mirror; the drawing (shapes.footprint, triangles, lines, ringed) at its place on the
               key's patch, nearest the place asked; one grid for every chord of a key; its notes buttons
  sevenths     figure B, seventhFigure: from each chord of four notes under both measures, the groups and rows of
               shapes.ranked with notes kept, half steps, largest voice, voices, numeral and borrowing
               (shapes.key_chord), each row's drawing on the patch; one grid per key
  shape paths  the Jazz tab (docs/jazz.html), figure J1, progressionFigure: each preset in the 24 keys, its chords,
               numerals, guide tones and drawings, each move of shapes.steps and shapes.guide_steps and its words, the
               key's own sevenths (shapes.key_sevenths); one grid per key
  blues        the Blues tab (docs/blues.html), figures B1 and B3, barsFigure: every form of shapes.BLUES_FORMS on the 12
               home notes, its bars, names, numerals and drawings, each near the one before; figure B2, blueFigure:
               both blues scales over I7, IV7 and V7 on the 12 home notes and over every chord of the forms in C, each
               note's name and role (shapes.blue_notes) and place; one grid per key
  key modes    the page of keys and modes (docs/keys.html), figure 1: its own modeFigure (cut from the page with
               gridNote, gridPatch, place and the strip's cells and run in Node with theory.js) for every mode on the
               12 home notes after each mode and none, against hearsight/modes.py: the notes, the strip of fifths -6
               to +8 (modes.line_degree, the second places dashed), the mode's window and centre of gravity
               (mode_window, line_centre), the note changed from the neighbour and the step along the chain at the
               window's ends (modes.changed, chain_step), the characteristic note and chords, the triads with numerals
               (shapes.key_chord), the relatives, darker and brighter, the notes lit and the band of the mode's triads
  key line     figure 2, lineFigure: the presets on the 12 home notes, major and minor preferred, and made-up loops
               of any shape, against modes.line_reading (the mode read, window, span, centre, modes fitting, places
               past the window and how far, inside major and minor), each chord's places and those past the window,
               numerals against the major scale, the words, each drawing on the patch; moveItem, the loop's order
               after a drag
  key grid     the grid unchanged by every pick: one patch per home note for every mode, chord and loop of both
               figures, the home note in the middle, its notes and triangles the grid's
  key taps     the controls can be tapped: theory_pages.css makes the triangles and the strip's rows buttons and lets
               taps through the notes over them, the loop's chips drag without scrolling the page; every element
               the script names is in the page, each figure marked heard (what was heard) or not yet heard
  taps         the theory guide's figures pressed, in Node (scripts/guide_taps.mjs: each page loaded in happy-dom with
               its own scripts, theory_pages.js and theory.js, stand-ins for the sound, the on-screen Exquis and the
               clock; needs `npm ci`): change.html (under Notes kept, Half steps and Grid steps + fifths), chains.html, shapes.html,
               keys.html, loops.html, start.html, chords.html, otherkeys.html and notes.html (its clocks: a note tapped
               is struck alone), in C major and A minor, every triangle and tappable shape of a drawing and
               then every button of a figure pressed in turn. A tap on a triangle plays exactly one chord, the
               chord tapped (as the on-screen Exquis is handed it), any other tap or button not marked as a sequence asked for (data-seq: Play the trail, the loop, the move, mirror)
               plays at most one: never the chord you are on before the chord tapped; after every press, every
               drawing that holds the key's home chord (the bar's, C or Am) marks each copy of it .home and no
               other triangle, each with its outline (.home-mark); a tap, a play or a "go" leaves every drawing's
               grid as it was (its triangles' corners and chords, its viewBox), and on keys.html every press does; in
               "Where can I go from this
               chord?" (#cc-fig) a tap leaves the chord you are on where it was (only "go" moves it). The same five
               pages again in C major with the bar's Chords menu on arpeggios (the guides' own guide_sound.js, the
               choice stored, on a stand-in player): every chord a press strikes (3 notes or more) is played bass
               first, then the others rising, a step apart (at most 0.23 s, the last by half its length), every
               note ending at the chord's end; one or two notes together as given; a tap strikes once; the player
               is stopped by a strike exactly when the arpeggio before still starts notes (a loop's next chord a slot
               later never stops it); the checks above (one chord a tap, the home chord, the grid fixed) hold too
  first tabs   the first tabs' own figures (cut from their pages and run in Node with theory.js) in the 24 keys:
               Notes' keyClock (the key's seven notes from its home up against scales.pcs, its home, its line),
               Chords' triadFigure and keyRow, Loops' loopIn, Richer chords' seventhPair and bassPair (the triad and
               its seventh, the same notes over two basses, against shapes.py)
  home lines   the theory guide's loopLines (cut from the page and run in Node with theory.js), the two lines under a
               loop of its figures, on every loop of 1 to 5 chords over C, E♭, F, G, A with each of the five as home
               (A as a minor home chord): Tagg's line against loop_shape.positions_line, and for four chords the
               shape's label and where it arrives against the tail of loop_shape.describe, with and without numerals;
               the readouts built from it (Play it, the tables of loops, the modes, the worked loops of "Home, and
               the way out and back"), the positions line first
  modes        the layouts guide's seven modes of a major key in one sweep, found by its own modeSweep (cut from the
               page and run in Node) on every setting, against the same worked out here from pads.window_notes,
               pads.WINDOW and scales.MAJOR_SCALE: the modes brightest first, each the scale from its own degree, the
               first from the fourth degree (Lydian), each next from the fifth note of the one before; the notes
               needed; every row place (a pad with the next six up-right of it on the device) with the notes on no
               pad and those outside the complete range; the places missing nothing. On the tilted Tonnetz exactly
               one: the second pad of the long middle row, the tonics on the row's seven pads, the top note the
               complete range's last, every note but the lowest inside it, the lowest on a pad outside it with the
               half step above a gap and not in the scale, and with the Lydian tonic on pad 0 its second and third
               notes in the bass corner's gaps. The figure (SWEEP, drawModes in the home note's redraw, its board,
               chips, sweep button and caption), its words holding none of those numbers
  sweep        the modes' figure's player (sweepNote, lightSweep, playSweep, drawModes, stop, stopAll, the
               progressions' cards and the Home note menu, cut from the page and run in Node with stand-ins for the
               document, sound and a clock of the test's own) on each of the 12 home notes, chosen from the menu, against
               the same worked out from hearsight/pads.py, scales.py and pitch.py: each mode's chip and the sweep's
               button, every note handed to sound in order (eight a mode, its tonic to its octave; 56 for the sweep, each
               mode from the fifth note of the one before), its MIDI number (the Lydian tonic between 30 and 41, the
               others as many half steps above it as on the pads), root, pitch classes, name in the home note's major
               key, length (NOTE + 0.3) and key (the home note's major key, so pad 0 stays put); the pads lit from the one
               row place that misses nothing (the pad marked now plays the note sounding, those marked playing are the
               mode's eight notes), the chips and the sweep's button; one NOTE between notes, two between modes, the
               player at rest one NOTE after the last. The same button again, stopAll, a progression's card started
               and the menu stop it (nothing pending, nothing more heard); another mode's chip plays that mode; the sweep
               started stops a card playing, which plays its loop twice round in the default voicing, the shapes, the
               on-screen Exquis on the tilted Tonnetz (its chords' notes and key as the panel kind works them out,
               not on the Tonnetz path); the voicing switched to smooth after two chords: the loop goes on to its
               end, the next chords smooth; a tap on each pad of the figure stops it and plays that pad's note
  modules      theory.js, util.js and sound.js are ES modules (hearsight/webui/): the live page has its code as one
               module script that imports them and the instrument panel (instrument_panel.js), sets no globals
               (Object.assign(globalThis, ...)), and has no classic tag for any, nor for the panel's files
               (exquis_link.js, instrument_panel.js, modules now); sound.js required alone in Node (no window) sets
               nothing and exports SoundPlayer only. docs/guide_theory.js in Node (a stand-in
               document at a file address, a location of the protocol given): served, the three imported from
               ../hearsight/webui/ and set as the globals (Theory.N, a numeral, Util.esc, SoundPlayer's soundfonts),
               GuideTheory.run runs; published (the three beside the page), the same; neither, nothing set, run not run, the console says
               why; opened from disk (file:), nothing imported or run, one line (.guide-disk, role note) at the end
               of the top block naming the app and scripts/guides.py. The import maps: the live page's maps "lit" to
               its copy beside it (vendor/lit-core.min.js) before its module; guide_theory.js writes one, served or
               published, with a scope per place that names the place's copy (there, the copy is a file), none from
               disk. study_web.py (the song page's /theory.js and /util.js, the guides' paths), scripts/guides.py and
               the live tools' server.py send both, guide_theory.js and the copy of Lit as text/javascript (modules
               need a JavaScript type)
  served       scripts/study_web.py's handler, on a spare port of 127.0.0.1 and closed afterwards: every file the
               guides ask for (their scripts, guide.css, the guides and the page of proofs they link to, the
               instrument panel's seven files at ../hearsight/webui/, as guide_exquis.js's COMPONENT lists them, which scripts/guides.py and
               the live tools' server serve too) answers with its content type and its bytes, a page with the app's mark
               added to its <html> tag and nothing else changed (the mark on each guide served once, never in the
               file on disk, on the page of proofs too); a sound not built (sounds/<name>.js), a path climbing out of docs/ (../, %2e%2e), a
               file off the list and /api/app (gone) answer 404;
               /api/lights with a stand-in output (never a device): GET says the keyboard listed and opens
               nothing, a post lights the notes (the stand-in gets Note Off for all 128 notes, then exactly
               exquis_lights.messages), a second post only the changes, refusals (a string, 128, 33 notes, a
               bool, not JSON, another site's page) change nothing, [] puts them out; exquis_lights.Lights alone:
               no keyboard listed, a port that fails to send (closed, the error said, opened again next time);
               study_web.relay (the live page from the home network) in front of a stand-in live tool: the page
               as the tool serves it, an event published after the page connected, closed when no tool answers
  panel size   GuideExquis.fitSize and keptSizes, the panel's size rules, in Node: every size asked for lands
               within limits() for its placement, in windows from 320 to 2560 px wide (with and without a
               sticky bar), the dimensions a placement does not have left out, unreadable values dropped; what
               is stored keeps the other placements and drops this one on a reset
  app header   the top of the guides and of the theory guide's page of proofs (docs/proofs.html).
               docs/guide.css against hearsight/webui/pages.css: every `header ...` rule (read `.appbar ...`), the
               body's font and colour, the quiet button (the bar's colours are the app's tokens: the tokens kind);
               outside the app (no data-app mark) the menu hidden and the name not a link; the on-screen Exquis's
               column room (html.gx-column). Each of the four pages: <body> begins with the block (div.guide-top:
               the app bar, the row of guides; no Sound menu), whose bar has the guides' name, Hearsight (where
               home.html has the app's, Transcriptor), and home.html's menu (links and labels; its current one: Guides) and button (title, sign, as #theme-btn), and whose row marks the
               page itself as current; the block is the same in the four but for that mark; <head> links guide.css
               before the page's own style and sets the stored theme (transcriptor.theme) with a script, the same
               in the four. A change of the app's header fails here until guide.css and the guides follow. The page
               of proofs has no sticky bar, Sound menu or script file. The bar that stays at the top: in each guide exactly one .guide-bar, marked data-gx-clear,
               right after the block (a child of <body>), holding the page's key menus (theory: #pl-tonic and
               #pl-mode; layouts: #home-sel; moves: #key) and, at its right end, the place the Sound menu is built
               into and its status; GuideSound.controls called once per guide, into that place. guide.css's
               .guide-bar sticky with a background, --guide-bar-h given a value; guide_sound.js (in Node, a stand-in
               bar resized) keeps --guide-bar-h equal to the bar's height; each guide's contents column and scroll
               margins use it, no fixed 57, 66 or 130 px left

  tokens       hearsight/webui/tokens.css, the colours and fonts the pages and the elements share: each palette (the
               app's, the guides') light and dark, the two dark blocks (the system's, the page's choice) the same
               and naming what the light one names; the app's set on the root of a page that is not a guide and on
               the app's parts inside one (.appbar, <instrument-panel>, <exquis-view>), in the three blocks; the
               fonts. Defined once: no page, stylesheet or element (index.html, home.html, study.html, pages.css,
               the guides, the page of proofs, guide.css, guide_exquis.js, exquis_view.js, instrument_panel.js,
               panel_host.js, exquis_pads.js) declares a token, nor names a font family; each custom property they read is a token
               or their own (declared there, or set from their script). Each page links tokens.css first (the
               guides from ../hearsight/webui/), the guides' <html> has the class guide and the app's pages' not

What is not checked: how the page looks (the block's height on each page, that the guides' own rules do not
reach it, that nothing flickers, that the sticky bars stay in view, how they wrap on a phone, that the jump links
land below them, and that the drawings of the layouts guide fit a phone), the layouts guide's cards and small shapes as controls in a document (only the handler's text),
the complete range's figure as drawn (its colours, its strip, its caption's wording, the pads' taps), the modes' figure's
looks and its caption's wording (its player only on stand-ins: the pads' classes, not how they look; a timer's real
delay in a browser), the panel's switches in a document (only their handlers, on stand-ins),
the colours of the notes, which octave each note is drawn in (only
that the voicing holds the right notes), that the on-screen Exquis lights the pads of the notes it is handed (the
element's own test, scripts/exquis_view.test.mjs) and that its pad 0 is baseFor's when the reader keeps their own
(the live page's "follow the song" off), the sound itself, dragging the panel's grip, the lights and the key on the
real keyboard. Those are looked at in a browser and on the device.

Node is needed (it is not a Python package): without it the script says so and passes, as page_test.py
does. About 3 s; no browser, no audio, no network, no MIDI device.

Usage:
  uv run scripts/guide_page_test.py [-v] [--page out/moves_try.html]
      -v: every disagreement, not only the first few
      --page: check another copy of the page (guide_sound.js, guide_exquis.js and the other guides are read
              beside it, the panel's files from ../hearsight/webui/ beside that, else the repository's; "served"
              always asks for the repository's files)
      exit code: the number of kinds that fail
  uv run scripts/guide_page_test.py --write-block
      writes moves.as_json() into the page's moves-table block (after a change of the catalogue)
"""

import argparse
import base64
import functools
import http.client
import itertools
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import best_layout, exquis_lights, loop_shape, modes, moves, pads, regions, scales, triads, variations  # noqa: E402
from hearsight.pitch import reflect  # noqa: E402
from hearsight.pitch import (FLAT_NAMES, MAJOR_THIRD, MINOR_THIRD, SHARP_NAMES, PitchClass, between, chord_notes,  # noqa: E402
                             Interval, chord_tones, interval, up)
from hearsight.pitch import note as named_note  # noqa: E402
import move_count  # noqa: E402
import search_memo  # noqa: E402
from hearsight import shapes, theory, waiting  # noqa: E402

PAGE = ROOT / "docs" / "moves.html"
BLOCK = re.compile(r'(<script type="application/json" id="moves-table">)(.*?)(</script>)', re.S)
MUSIC = re.compile(r'<script id="moves-music">(.*?)</script>', re.S)
# Runs the page's guideMusic on the cases sent on stdin: {code, data, cards: [[key, id, level]], strips: [[key, p]],
# minors: [[key, id, level]]} (the minor forms' cards, in the relative minor of the key)
RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, data, cards, strips, minors, shared } = JSON.parse(input);
  globalThis.Theory = require(shared.theory);   // loaded by docs/guide_theory.js before the page's script runs
  globalThis.Util = require(shared.util);
  const M = new Function(code + "\nreturn guideMusic;")()(data);
  const slim = (got, key) => ({
    key,
    chords: got.chords.map((ch) => ({ name: ch.name, num: ch.num, names: ch.names, notes: ch.notes, bass: ch.bass.pc,
      bassMidi: ch.bassMidi, voicing: ch.voicing.map((n) => [n.midi, n.pc, n.name]), label: noteLabel(ch), panel: M.panelChord(ch),
      applied: ch.applied === undefined ? null : ch.applied, appliedWords: ch.appliedWords === undefined ? null : ch.appliedWords })),
    left: got.left === undefined ? null : got.left,
    tonnetz: tonnetz(got.chords, key.tonic),
    junctions: got.junctions.map((j) => ({ distance: j.distance, strong: j.strong, words: j.words, label: j.label, plain: j.plain,
      tendencies: j.tendencies, chips: j.chips.map((c) => [c.from, c.to, c.kind, c.point, c.text]) })),
  });
  function noteLabel(ch) { return [ch.bass.name, ...ch.voicing.map((n) => n.name)]; }
  // the cards drawn on the Tonnetz (the bar's switch): the window's pads and each chord's notes, triangles and sides
  function tonnetz(chords, tonic) {
    const T = M.tonnetzCard(chords, tonic);
    return { tonic, pads: T.pads.map((p) => [...p.pad, p.pc]), chords: T.chords.map((d) => ({ notes: d.notes.map((n) => [...n.pad, n.pc, n.role]),
      tris: d.tris.map((t) => [t.pads, t.minor]), sides: d.sides })) };
  }
  const t0 = Date.now();
  const out = { LO: M.LO, HI: M.HI, cards: cards.map(([k, id, level]) => slim(M.card(k, id, level), M.panelKey(k))),
    strips: strips.map(([k, p]) => slim(M.strip(k, p), M.panelKey(k))),
    minors: minors.map(([k, id, level]) => slim(M.minorCard(k, id, level), M.panelMinorKey(k))) };
  out.ms = Date.now() - t0;
  // the triad level: the moves shown before a richer level is picked (the guides' glossary read as the page reads it), and
  // Home and two ways back in each key: its tiles' names and numerals, its two moves' chords and the tiles they light
  const site = new Function(require("fs").readFileSync(shared.site, "utf-8") + "\nreturn GuideSite;")();
  out.glossary = site.GLOSSARY;
  out.triads = M.triadMoves(site.GLOSSARY);
  out.cadence = data.keys.map((_, k) => { const c = M.cadence(k);
    return { tiles: c.tiles.map((t) => [t.label, t.chord.name]), moves: c.moves.map((m) => [m.label, m.chords.map((ch) => ch.name), m.tiles]) }; });
  process.stdout.write(JSON.stringify(out));
});
"""

# Runs the page's section on making another progression (guideMusic's variations, variationActions, variationStrip) on
# the cases sent ({code, data, shared, lists: [[start, level, key]], chains: [[start, level, key, [[rule, at]...]]]}):
# for each start, the chord chosen first, what it offers for each chord chosen and what it draws; for each chain, the
# steps taken by choosing the chord and pressing the rule's row, with Undo, back to the start, and Start again
VARIATION_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, data, shared, lists, chains } = JSON.parse(input);
  globalThis.Theory = require(shared.theory);
  globalThis.Util = require(shared.util);
  const M = new Function(code + "\nreturn guideMusic;")()(data);
  const chordText = (c) => c[0] + ":" + c[1] + ":" + (c[2] === null ? "-" : c[2]);
  // a start: one of the page's (its index) or typed by name ([text, loop, minor], placed in key k as the page does)
  const startOf = (s, k) => (typeof s === "number" ? s : M.typedStart(Theory.typedChart(s[0], k).chart, s[1], s[2]));
  const chartText = (ch) => ch.map(chordText).join(" ");
  const optionText = (o) => `${o.rule}@${o.at}:${o.gives.map(chordText).join(" ")}`;
  const offered = (k, st) => { const a = M.variationActions(k, st);
    return { chord: [a.chord.name, a.chord.num, a.chord.at], count: a.count,
      groups: a.groups.map((g) => [g.family, g.rows.map((r) => [optionText(r.option), r.chords, r.rule.name, r.form, r.words])]) }; };
  const drawn = (k, st) => {
    const got = M.variationStrip(k, st.chart(), st.start.minor), pk = st.start.minor ? M.panelMinorKey(k) : M.panelKey(k);
    const ap = M.variationApplied(k, st.chart(), st.start.minor, st.start.loop);
    return { key: pk, chords: got.chords.map((ch) => ({ name: ch.name, num: ch.num, notes: ch.notes, panel: M.panelChord(ch) })),
      applied: ap.tiles.map((t) => [t.mark, t.words]), left: ap.left };
  };
  const out = { lists: lists.map(([s, level, k]) => {
    const st = M.variations(startOf(s, k), level), first = st.selected(), each = [];
    for (let i = 0; i < st.chart().length; i++) { st.select(i); each.push(offered(k, st)); }
    return { chart: chartText(st.chart()), first, each, drawn: drawn(k, st) };
  }) };
  out.chains = chains.map(([s, level, k, steps]) => {
    const st = M.variations(startOf(s, k), level), got = [];
    for (const [rule, at, form] of steps) {
      st.select(at);
      const row = M.variationActions(k, st).groups.flatMap((g) => g.rows).filter((r) => r.option.rule === rule)[form || 0];
      if (!row) { got.push({ missing: [rule, at] }); break; }
      const before = { chart: chartText(st.chart()), options: st.options().map(optionText).join("; "), selected: st.selected() };
      st.take(row.option);
      const after = { chart: chartText(st.chart()), changed: st.changed(), steps: st.steps(k), selected: st.selected(),
        options: st.options().map(optionText).join("; "), drawn: drawn(k, st) };
      st.undo();
      const undone = { chart: chartText(st.chart()), options: st.options().map(optionText).join("; "), selected: st.selected() };
      st.take(row.option);
      got.push({ before, after, undone });
    }
    const n = st.count(), back = [];
    while (st.count()) { st.undo(); back.push([chartText(st.chart()), st.selected()]); }
    st.undo();   // nothing left to undo: the start stays
    const rest = [chartText(st.chart()), st.selected()];
    st.select(0);
    st.again();
    return { steps: got, taken: n, back, rest, again: { chart: chartText(st.chart()), count: st.count(), steps: st.steps(k), selected: st.selected() } };
  });
  process.stdout.write(JSON.stringify(out));
});
"""
# The page's player (stop, play, playButton and what they need, cut from its script) in Node, with
# stand-ins for the shared sound (GuideSound: ready, strike, stop recorded), the on-screen Exquis (GuideExquis.show
# recorded), the clock (timers fired by hand) and the tiles and buttons: {code, data, shared, player, start}
PLAYER_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { code, data, shared, player, start } = JSON.parse(input);
  globalThis.Theory = require(shared.theory);
  globalThis.Util = require(shared.util);
  const M = new Function(code + "\nreturn guideMusic;")()(data);
  const log = [];
  let timers = [], id = 0;
  globalThis.setTimeout = (f, ms) => { timers.push({ id: ++id, f, ms }); return id; };
  globalThis.clearTimeout = (t) => { timers = timers.filter((x) => x.id !== t); };
  const tick = () => { timers.sort((a, b) => a.ms - b.ms); const t = timers.shift(); if (t) t.f(); return !!t; };
  globalThis.GuideSound = { ready: async () => null, strike: (notes) => log.push(["strike", notes]), stop: () => log.push(["stop"]) };
  globalThis.GuideExquis = { show: (chord, k, opts) => log.push(["show", chord, k, !!(opts && opts.pointed)]) };
  const el = () => { const e = { attrs: {}, text: "", listeners: {}, now: false,
    classList: { toggle: (c, on) => { if (c === "now") e.now = on; } },
    setAttribute: (k, v) => { e.attrs[k] = v; }, addEventListener: (t, f) => { e.listeners[t] = f; },
    set textContent(v) { e.text = v; }, get textContent() { return e.text; }, matches: () => false };
    return e; };
  const f = new Function("M", "key", player + "\nreturn { stop, play, playButton, state: () => playing };");
  const P = f(M, 0);
  const st = M.variations(start, "sev"), round = st.start.loop;
  const pk = () => (st.start.minor ? M.panelMinorKey(0) : M.panelKey(0));
  const chords = M.variationStrip(0, st.chart(), st.start.minor).chords;
  const tiles = chords.map(() => el()), btn = el();
  P.playButton(btn, "variations", chords, tiles, pk, round);
  const settle = () => new Promise((r) => setImmediate(r));
  const out = { chords: chords.map((ch) => [ch.bassMidi, ...ch.voicing.map((n) => n.midi)]), panel: chords.map((ch) => M.panelChord(ch)),
    key: pk(), round };
  const snap = () => ({ log: log.splice(0), lit: tiles.map((t) => t.now), button: [btn.text, btn.attrs["aria-pressed"]],
    playing: !!P.state() });
  tiles[1].listeners.click(); await settle(); while (tick());
  out.tile = snap();
  btn.listeners.click(); await settle();
  out.steps = [];
  for (let i = 0; i < chords.length + 1; i++) { tick(); out.steps.push(snap()); }
  while (tick());
  out.ended = snap();
  btn.listeners.click(); await settle(); tick(); tick();
  out.started = snap();
  btn.listeners.click();
  out.stopped = snap();
  while (tick());
  out.after = snap();
  process.stdout.write(JSON.stringify(out));
});
"""
# The pieces of the page's script the player is (cut by `cut`)
PLAYER_PARTS = ("let timers", "const midisOf", "function stop()", "async function play(", "function playButton(")
# Chains of steps for the section: (start's name, [(rule, place of the chord it acts on[, which of the rule's rows
# there, the first when left out])])
VARIATION_CHAINS = (
    ("Home, then IV", (("ii-v", 1), ("ii-v", 1), ("tritone", 2), ("tritone", 4))),
    ("Home, then IV", (("mode-mixture", 1),)),
    ("I vi IV V, as a loop", (("rotation", 1),)),
    ("I vi IV V, as a loop", (("ii-for-iv", 2),)),
    ("ii V I", (("common-tone-dim7", 2),)),
    ("i iv V in a minor key, as a loop", (("applied-v7", 1), ("interrupted", 0))),
    # from ii V I: A7 before Dm7, then Em7 (the ii as in a major key, the second form) before A7; the ii-V Em7 A7
    # before Dm7 in one step; Am7 before Dm7 by the diatonic fifth, then Em7 before Am7
    ("ii V I", (("applied-v7", 0), ("applied-ii", 0, 1))),
    ("ii V I", (("ii-v", 0, 1),)),
    ("ii V I", (("diatonic-fifth", 0), ("diatonic-fifth", 0))),
    # typed by name, placed in the key shown: chromatic numerals in another key than C
    (("Dm7 | G7 -> Cmaj7", False, False), (("applied-v7", 0), ("applied-ii", 0, 1))),
    (("Am, F, C, G", True, False), (("rotation", 2), ("applied-v7", 0))),
    # the applied chords' marks after each step: a chord read across (D7 before G7, across Dm7) then the tritone
    # substitute of G7; a loop whose last chord leads round into its first; a minor key whose home chord is left
    (("D7 Dm7 G7 Cmaj7", False, False), (("tritone", 2), ("ii-v", 0))),
    (("Dm7 G7 Cmaj7 A7", True, False), (("applied-ii", 3), ("rotation", 2))),
    (("Am7 D7 Bm7b5 E7", True, True), (("applied-v7", 1), ("tritone", 1))),
)
# Starts typed by name: (text, a loop, in a minor key); the first is "Home, then IV" at the sevenths in C. The last
# four for the applied chords: a chain of them (the line leaves Cmaj7 Fmaj7), one read across, a held chord, a minor
# key's home chord before a dominant on IV (not its ii)
TYPED_STARTS = (("CMaj7 => FMaj7", False, False), ("Am F C G", True, False), ("Am Dm E7", True, True),
                ("Bb/D E7(b9) F#m7b5", False, False), ("Cmaj7 Am7 D7 Gm7 C7 Fmaj7", False, False),
                ("D7 Dm7 G7 Cmaj7", False, False), ("C7 C7 Fmaj7 Fmaj7", False, False), ("Am7 D7 Bm7b5 E7", True, True))


def check_tonnetz(cases, cards, minors, minor_cards, minor_chords) -> tuple[list[str], int]:
    """The cards drawn on the Tonnetz (guideMusic's tonnetzCard), in every key at every level, the minor forms' too: each
    chord's notes exactly moves.notes, each once, each on a pad whose note it is (a steps up a major third, b down a
    minor third, from the tonic: pads.pitch), every pad lit inside the card's window; its root on a pad the fewest
    grid steps from the tonic of all the pads of that note; a major or minor triad drawn as one triangle, pointing up
    for major, and no other side; the window the same pads for every chord of the card (one drawing of it)."""
    bad, n = [], 0

    def steps(a, b):
        return (abs(a) + abs(b) + abs(a + b)) // 2

    def pitch(tonic, a, b):
        return int(pads.note("tonnetz", PitchClass(tonic), (a, b)))

    near = range(-7, 8)
    all_cases = [(f"{moves.KEYS[k]} {m.id} {level}", m.at(level), k, got) for (k, m, level), got in zip(cases, cards)]
    all_cases += [(f"{moves.KEYS[k]} minor {m.id} {level}", minor_chords[(k, m.id, level)], k, got)
                  for (k, m, level), got in zip(minors, minor_cards)]
    for where, chords, k, got in all_cases:
        tz = got["tonnetz"]
        tonic, window = tz["tonic"], {(a, b) for a, b, _ in tz["pads"]}
        if any(pc != pitch(tonic, a, b) for a, b, pc in tz["pads"]):
            bad.append(f"{where}: a pad of the window with another note than its own")
        for c, g, d in zip(chords, got["chords"], tz["chords"], strict=True):
            n += 1
            name = g["name"]
            want = {int(x) for x in moves.notes(PitchClass(k), c)}
            pcs = [pc for _, _, pc, _ in d["notes"]]
            if sorted(pcs) != sorted(want):
                bad.append(f"{where} {name}: notes {sorted(pcs)} on the grid where moves.notes gives {sorted(want)}")
            if any(pc != pitch(tonic, a, b) or (a, b) not in window for a, b, pc, _ in d["notes"]):
                bad.append(f"{where} {name}: a note off its pad or outside the window {d['notes']}")
            root = up(PitchClass(k), c.root)
            placed = [(a, b) for a, b, pc, role in d["notes"] if role == "root"]
            fewest = min(steps(a, b) for a in near for b in near if pitch(tonic, a, b) == int(root))
            if len(placed) != 1 or steps(*placed[0]) != fewest:
                bad.append(f"{where} {name}: root at {placed}, {fewest} grid steps from the tonic at best")
            if c.bass is None and c.quality in ("", "m"):
                (r,) = placed or [(0, 0)]
                tri = [[r[0], r[1]], [r[0] + 1, r[1]], [r[0] + 1, r[1] - 1]] if c.quality == "" else \
                    [[r[0], r[1]], [r[0], r[1] - 1], [r[0] + 1, r[1] - 1]]
                if d["tris"] != [[tri, c.quality == "m"]] or d["sides"]:
                    bad.append(f"{where} {name}: drawn {d['tris']} and sides {d['sides']}, not the one triangle {tri}")
    return bad, n


def chart_text(chart) -> str:
    return " ".join(f"{c.root}:{c.quality}:{'-' if c.bass is None else c.bass}" for c in chart)


def option_text(o) -> str:
    return f"{o.rule}@{o.at}:{chart_text(o.gives)}"


def from_major(c):
    """A chord written up from the major home, written up from the minor home (a minor start's numerals)."""
    home = moves.MINOR_HOME
    return moves.Chord(between(home, c.root), c.quality, None if c.bass is None else between(home, c.bass))


def applied_tiles(k: int, chart, minor: bool, loop: bool) -> tuple[list[list[str | None]], str | None]:
    """What the section writes under each tile of a chart in key k (its mark and its words, None for a chord left; the
    tiles of a held chord share them) and the line of the chords left, None when no chord is applied: read across with
    the start's key told minor or not, as a loop or not. The key major: moves.chord_applied_words and chord_left_words;
    told minor, the same words from moves.applied_across (the Python's words take a major key only)."""
    name, home = moves.KEYS[k], PitchClass(k)
    seen = [moves._seen(home, c) for c in moves._chart_of(chart, home)]
    spans = [(first, end) for _, first, end in moves._merge(seen)]
    if minor:
        merged = moves._merged_chords(name, chart)
        found = moves.applied_across(moves._chart_of(chart, home), home, loop, minor)
        def say(words):
            return [None if a is None else words(a.kind, moves.spelled(name, merged[a.to]),
                                                 [moves.spelled(name, merged[j]) for j in moves._between(i, a.to, len(found))])
                    for i, a in enumerate(found)]
        marks, long = say(moves.applied_mark), say(moves.applied_words)
        left = moves.left_chords(found)
        line = None if len(left) == len(found) else f"{moves.LEFT_WORDS}: {' '.join(moves.spelled(name, merged[i]) for i in left)}"
    else:
        marks = moves.chord_applied_words(name, chart, loop, short=True)
        long = moves.chord_applied_words(name, chart, loop)
        line = moves.chord_left_words(name, chart, loop)
    tiles = [[marks[m], long[m]] for m, (first, end) in enumerate(spans) for _ in range(first, end)]
    return tiles, line


@functools.cache
def moves_table() -> dict:
    """moves.as_json() read (the same every time: made once, where it was made for each chart drawn)."""
    return json.loads(moves.as_json())


# The ring's and the fifths' searches, asked thousands of times, found once (search_memo.py); and what the change and
# shapes figures are compared with, asked for the same chords in every key and under every measure
search_memo.keep({
    triads: ("ranked", "voice_leading", "held", "half_steps", "largest_step", "flips", "fifth_path", "fifth_path_names",
             "change_label", "notes"),
    theory: ("numeral",), move_count: ("row",), shapes: ("notes", "mirror"), pads: ("note",)})

def drawn_bad(where: str, k: int, chart, minor: bool, got: dict, loop: bool = False) -> list[str]:
    """Problems with a chart of the section as the page draws it in key k: names, numerals, notes, what it hands the
    on-screen Exquis and its key; the applied chords' marks and words under the tiles and the line of the chords left
    (`applied_tiles`)."""
    bad = []
    tiles, line = applied_tiles(k, chart, minor, loop)
    if got["applied"] != tiles or got["left"] != line:
        bad.append(f"{where}: the marks {got['applied']} and the line {got['left']!r} where moves.py gives {tiles} and {line!r}")
    home, table = PitchClass(k), moves_table()["keys"]
    if minor:
        tonic = up(home, moves.MINOR_HOME)
        want_key = {"tonic": int(tonic), "scale": [int(up(tonic, i)) for i in scales.SCALES[scales.MINOR][0]],
                    "names": table[k]["names"], "label": f"{table[k]['names'][tonic]} minor"}
    else:
        want_key = {"tonic": k, "scale": [int(up(home, i)) for i in scales.MAJOR_SCALE], "names": table[k]["names"],
                    "label": f"{moves.KEYS[k]} major"}
    if got["key"] != want_key:
        bad.append(f"{where}: the key {got['key']} where moves.py gives {want_key}")
    if len(got["chords"]) != len(chart):
        return bad + [f"{where}: {len(got['chords'])} chords drawn for {len(chart)}"]
    for c, g in zip(chart, got["chords"]):
        name = moves.spelled(moves.KEYS[k], c)
        num = moves.numeral(from_major(c) if minor else c)
        want = moves.notes(home, c)
        pan = g["panel"]
        if (g["name"], g["num"]) != (name, num):
            bad.append(f"{where}: {g['name']} {g['num']} where moves.py gives {name} {num}")
        if (set(g["notes"]) != want or pan["name"] != name or pan["root"] != int(up(home, c.root)) or set(pan["pcs"]) != want
                or {m % len(moves.KEYS) for m in pan["notes"]} != want):
            bad.append(f"{where} {name}: hands {pan} where moves.py gives the notes {sorted(want)}")
    return bad


def check_variations(node: str, page: Path, data: dict, code: str) -> tuple[list[str], int, str]:
    """The section "Making another progression from one" in Node against hearsight/variations.py (VARIATION_RUNNER,
    PLAYER_RUNNER): what it lists and draws for each start in the 12 keys at the three levels, chains of steps with
    Undo and Start again, the qualities reached, the player."""
    bad: list[str] = []
    n = 0
    names = [st.name for st in variations.STARTS]
    if [st["name"] for st in data.get("starts", [])] != names:
        return [f"the page's starts {[st['name'] for st in data.get('starts', [])]} are not variations.STARTS {names}"], 1, ""
    keys = range(len(moves.KEYS))
    lists = [(s, level, k) for s in [*range(len(names)), *map(list, TYPED_STARTS)] for level in moves.LEVELS for k in keys]
    chains = [(names.index(start) if isinstance(start, str) else list(start), level, k, [list(step) for step in steps])
              for start, steps in VARIATION_CHAINS for level in moves.LEVELS for k in keys]

    def start_of(s, k):
        """A start of the page's (its index), or one typed by name placed in key k (variations.typed_chart)."""
        if isinstance(s, int):
            return variations.STARTS[s]
        chart = tuple(variations.typed_chart(s[0], PitchClass(k))[0])
        return variations.Start("typed", s[1], s[2], chart, chart, chart)
    # typed in C, the names of the start "Home, then IV" at the sevenths are that start
    typed, home_iv = start_of(list(TYPED_STARTS[0]), 0), variations.STARTS[0]
    n += 1
    if typed.sev != home_iv.sev or variations.options(list(typed.sev)) != variations.options(list(home_iv.sev)):
        bad.append(f"{TYPED_STARTS[0][0]!r} typed in C gives {typed.sev}, not {home_iv.name} at the sevenths")
    request = {"code": code, "data": data, "shared": shared_files(page.parent), "lists": lists, "chains": chains}
    done = subprocess.run([node, "-e", VARIATION_RUNNER], input=json.dumps(request, ensure_ascii=False), capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the section's code failed in Node (code {done.returncode}): {done.stderr.strip()[-600:]}"], 1, ""
    got = json.loads(done.stdout)
    family = {r.id: r.family for r in variations.RULES}
    rule_name = {r.id: r.name for r in variations.RULES}
    listed_n, chosen_n, marks_n, lines_n = 0, 0, 0, 0
    for (s, level, k), g in zip(lists, got["lists"], strict=True):
        st = start_of(s, k)
        chart, where, home = list(st.at(level)), f"{moves.KEYS[k]} {st.name} {s if st.name == 'typed' else ''} {level}", moves.KEYS[k]
        found = variations.options(chart, st.minor, st.loop)
        n += 1
        if g["chart"] != chart_text(chart) or g["first"] != len(chart) - 1 or len(g["each"]) != len(chart):
            bad.append(f"{where}: the section starts on {g['chart']}, chord {g['first']} chosen, where variations.py "
                       f"gives {chart_text(chart)}, its last chord chosen")
            continue
        shown = []
        for i, (c, each) in enumerate(zip(chart, g["each"])):
            chosen_n += 1
            want_chord = [moves.spelled(home, c), moves.numeral(from_major(c) if st.minor else c), i]
            want = []   # by family, the options at this place in their own order
            for fam in ("adding", "replacing", "rotating"):
                rows = [[option_text(o), " ".join(moves.spelled(home, x) for x in
                                                  (variations.apply(chart, o).chart if fam == "rotating" else o.gives)),
                         rule_name[o.rule], variations.form_words(chart, o, st.minor, st.loop),
                         variations.words(home, chart, o, st.minor, st.loop)]
                        for o in found if o.at == i and family[o.rule] == fam]
                if rows:
                    want.append([fam, rows])
            n += 1
            if each != {"chord": want_chord, "count": len(chart), "groups": want}:
                bad.append(f"{where}, chord {i} chosen: the section offers {each} where variations.py gives "
                           f"{ {'chord': want_chord, 'count': len(chart), 'groups': want} }")
            shown += [row[0] for _, rows in each["groups"] for row in rows]
        listed_n += len(shown)
        n += 1
        if sorted(shown) != sorted(map(option_text, found)) or len(set(shown)) != len(shown):
            bad.append(f"{where}: over all its chords the section offers {sorted(shown)}, not each option of "
                       f"variations.options once ({sorted(map(option_text, found))})")
        n += 1
        bad += drawn_bad(where, k, chart, st.minor, g["drawn"], st.loop)
        marks_n += sum(m is not None for m, _ in g["drawn"]["applied"])
        lines_n += g["drawn"]["left"] is not None
    steps_n, reached = 0, set()
    for (s, level, k, steps), g in zip(chains, got["chains"], strict=True):
        st = start_of(s, k)
        chart, home, where = list(st.at(level)), moves.KEYS[k], f"{moves.KEYS[k]} {st.name} {level}"
        words, history = [], []
        for (rule, at, *form), step in zip(steps, g["steps"]):
            n += 1
            steps_n += 1
            found = variations.options(chart, st.minor, st.loop)
            o = next(itertools.islice((x for x in found if x.rule == rule and x.at == at), form[0] if form else 0, None), None)
            if o is None or "missing" in step:
                if (o is None) != ("missing" in step):
                    bad.append(f"{where}: {rule} at {at} offered by {'the page' if o is None else 'variations.py'} only")
                break
            v = variations.apply(chart, o)
            words.append(variations.words(home, chart, o, st.minor, st.loop))
            reached |= {c.quality for c in v.chart}
            chosen = {"adding": at + len(o.gives), "replacing": at, "rotating": 0}[family[rule]]
            want = {"chart": chart_text(v.chart), "changed": list(v.changed), "steps": words, "selected": chosen,
                    "options": "; ".join(map(option_text, variations.options(list(v.chart), st.minor, st.loop)))}
            if {x: step["after"][x] for x in want} != want:
                bad.append(f"{where}, {rule} at {at}: the page gives {step['after']} where variations.py gives {want}")
            undone = {"chart": chart_text(chart), "options": "; ".join(map(option_text, found)), "selected": at}
            if step["undone"] != undone or step["before"] != undone:
                bad.append(f"{where}, {rule} at {at}: Undo gives {step['undone']} where the chart before was {undone}")
            bad += drawn_bad(f"{where}, {rule} at {at}", k, list(v.chart), st.minor, step["after"]["drawn"], st.loop)
            marks_n += sum(m is not None for m, _ in step["after"]["drawn"]["applied"])
            lines_n += step["after"]["drawn"]["left"] is not None
            history.append([chart_text(chart), at])
            chart = list(v.chart)
        n += 1
        if g["back"] != history[::-1] or g["rest"] != [chart_text(st.at(level)), history[0][1] if history else len(st.at(level)) - 1]:
            bad.append(f"{where}: Undo step by step gives {g['back']}, then {g['rest']}, where the steps were taken from "
                       f"{history[::-1]}")
        n += 1
        if g["again"] != {"chart": chart_text(st.at(level)), "count": 0, "steps": [], "selected": len(st.at(level)) - 1} \
                or g["taken"] != len(words):
            bad.append(f"{where}: Start again gives {g['again']} after {g['taken']} steps")
    n += 1
    missing = sorted(reached - set(data["qualities"]) | set(variations.qualities_reached()) - set(data["qualities"]))
    if missing:
        bad.append(f"qualities a chart reaches not in the page's block: {missing}")
    n += 1
    if reached - set(variations.qualities_reached()):
        bad.append(f"qualities the chains reach that variations.qualities_reached leaves out: "
                   f"{sorted(reached - set(variations.qualities_reached()))}")
    # the player
    text = page.read_text(encoding="utf-8")
    n += 1
    if re.search(r"hearButton|▷ Hear|class=\"[^\"]*\bhear\b|\.hear\b", text):
        bad.append("moves.html: an option's Hear button is still there")
    # renderVariations writes the marks and the line it is handed (checked above), the line hidden when there is none
    n += 1
    bad += [f"moves.html: renderVariations lacks {w}" for w in (
        "M.variationApplied(key, st.chart(), minor, round)",
        '${ap.mark ? `<small class="ap" title="${esc(ap.words)}">${esc(ap.mark)}</small>` : ""}',
        '${ap.mark ? `; ${esc(ap.words)}` : ""}', 'now.querySelector(".left-line").textContent = applied.left || "";',
        'now.querySelector(".left-line").hidden = !applied.left;', '<div class="strip"></div><p class="left-line" hidden></p>')
        if w not in text]
    pieces = {start: cut(text, start) for start in PLAYER_PARTS}
    lost = [start for start, m in pieces.items() if not m]
    n += 1
    if lost:
        return bad + [f"moves.html: no {', '.join(lost)} in its script"], n, ""
    player = "\n".join(m.group(0) for m in pieces.values())
    for start in (names.index("I vi IV V, as a loop"), names.index("ii V I")):
        request = {"code": code, "data": data, "shared": shared_files(page.parent), "player": player, "start": start}
        done = subprocess.run([node, "-e", PLAYER_RUNNER], input=json.dumps(request, ensure_ascii=False),
                              capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        n += 1
        if done.returncode:
            bad.append(f"the section's player failed in Node (code {done.returncode}): {done.stderr.strip()[-600:]}")
            continue
        bad += player_bad(names[start], json.loads(done.stdout))
        n += 8
    extra = (f"{len(lists)} starts: {len(names)} and {len(TYPED_STARTS)} typed × {len(moves.LEVELS)} levels × "
             f"{len(keys)} keys, {chosen_n} chords chosen, "
             f"{listed_n} options and their words; {len(chains)} chains, {steps_n} steps with the chord chosen, Undo back to "
             f"the start, Start again; the applied chords read across on every chart drawn, {marks_n} marks and their "
             f"words, {lines_n} lines of the chords left; no Hear; the player on a loop and a line")
    return bad, n, extra


def player_bad(where: str, got: dict) -> list[str]:
    """Problems with the section's player: a tile, Play round a loop, stopped."""
    bad = []
    chords, panel, key, round_ = got["chords"], got["panel"], got["key"], got["round"]
    # every play first stops what the shared player sounds
    if got["tile"]["log"] != [["stop"], ["strike", chords[1]], ["show", panel[1], key, False]] or any(got["tile"]["lit"]):
        bad.append(f"{where}: a tile gives {got['tile']['log']}, lit {got['tile']['lit']}; expected its chord struck and shown")
    order = [*range(len(chords)), 0] if round_ else list(range(len(chords)))
    struck = [e[1] for s in got["steps"] for e in s["log"] if e[0] == "strike"]
    if struck != [chords[i] for i in order]:
        bad.append(f"{where}: Play strikes {struck} where the chart{' round' if round_ else ''} is {[chords[i] for i in order]}")
    shown = [e[1] for s in got["steps"] for e in s["log"] if e[0] == "show"]
    if shown != [panel[i] for i in order]:
        bad.append(f"{where}: Play shows {len(shown)} chords on the on-screen Exquis, not each as it sounds")
    for i, s in zip(order, got["steps"]):
        if s["lit"] != [j == i for j in range(len(chords))] or s["button"] != ["■ Stop", "true"]:
            bad.append(f"{where}: while chord {i} sounds, lit {s['lit']}, the button {s['button']}")
            break
    for name in ("ended", "after"):
        s = got[name]
        if any(s["lit"]) or s["button"] != ["▶ Play", "false"] or s["playing"] or any(e[0] == "strike" for e in s["log"]):
            bad.append(f"{where}: {name}, not at rest: {s}")
    s = got["stopped"]
    if ["stop"] not in s["log"] or any(s["lit"]) or s["button"] != ["▶ Play", "false"] or s["playing"]:
        bad.append(f"{where}: Play again does not stop the shared player and come to rest: {s}")
    return bad


# The instrument panel in Node, as a guide builds it (docs/guide_exquis.js, its LINK): the host and the link required
# (ES modules, after the music theory and helpers they import, the link before the host that imports it), the view a
# stand-in the host puts its switches in, the panel a stand-in that hands the host what <instrument-panel> hands it
# (its properties key, chord, pointed, held, sounding; draw, onKeyboard, link), the document's createElement a
# stand-in; `els`: the host's controls by id, `stored`: the panel's store. The link reads the navigator, the window,
# the document and the timers as globals: a runner sets them. A runner requires guide_exquis.js (G) before it defines
# a window or a document (with both, the script would build its panel at load), and defines Web MIDI, the window and
# the rest of the document before calling guidePanel
PANEL_JS = r"""
function guideModules(files) {
  require(files.util); require(files.theory);   // what the guides load first (docs/guide_theory.js)
  return { L: require(files.link), H: require(files.panel) };
}
function guidePanel(files, G, stored) {
  const els = {};
  const el = (tag) => ({ tag, id: "", className: "", title: "", textContent: "", innerHTML: "", value: "", hidden: false,
    disabled: false, attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = String(v); },
    append(...cs) { for (const c of cs) { this.children.push(c); if (c && c.id) els[c.id] = c; } } });
  if (typeof document === "undefined") Object.defineProperty(globalThis, "document", { configurable: true, writable: true, value: {} });
  const view = { append(...cs) { for (const c of cs) if (c && c.id) els[c.id] = c; }, draw() {} };
  document.createElement = el;
  globalThis.setInterval = () => 0;   // the link's Snapshot timer: the run would never end
  const { H } = guideModules(files);
  const store = { get: (k, d) => (k in stored ? stored[k] : d), set: (k, v) => { stored[k] = v; } };
  const host = H.panelHost(view, { store, link: G.LINK, doc: document }), shown = { chord: null, pointed: null };
  const panel = { link: host.link, draw: host.draw, onKeyboard: host.onKeyboard, set key(k) { host.setKey(k); },
    set chord(c) { shown.chord = c; host.setChord(c, shown.pointed); }, set pointed(c) { shown.pointed = c; host.setChord(shown.chord, c); },
    set held(h) { host.setHeld(h); }, set sounding(n) { host.setSounding(n); } };
  const chordOf = (notes) => ({ name: notes.join(" "), root: notes[0] % 12, pcs: [...new Set(notes.map((n) => n % 12))], notes });
  const click = async (id) => { els[id].onclick(); await new Promise((r) => setImmediate(r)); };
  const choose = (value) => { const s = els["exquis-device"]; s.value = value; s.onchange({ target: s }); };
  return { panel, els, chordOf, click, choose };
}
"""
# The panel of a guide with stand-ins for Web MIDI (one output named "Exquis", recording what it is sent, and another
# that must get nothing): the chords sent on stdin ({files, chords, key}) handed to it as the guides do
# (GuideExquis.hand: the key, the chord struck, a chord pointed at); every message sent to an output is recorded with
# the step it was sent in. Then guide_sound.js's ready and strike with no audio
LIGHTS_RUNNER = PANEL_JS + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, chords, key } = JSON.parse(input);
  const G = require(files.guide);
  const outputs = new Map(), sent = [], asks = [];
  let step = "", access = null;
  const port = (name) => ({ name, state: "connected", send: (m) => sent.push({ step, name, msg: Array.from(m) }) });
  const exquis = port("Exquis"), other = port("Microsoft GS Wavetable Synth");
  Object.defineProperty(globalThis, "navigator", { configurable: true, value: {
    requestMIDIAccess: async (opts) => { asks.push(opts); access = access || { outputs, inputs: new Map(), onstatechange: null }; return access; } } });
  const stored = {};
  const { panel, click, chordOf } = guidePanel(files, G, stored);
  const heard = [];   // what a listener of the panel's keyboard (the guide's status line) is told
  panel.onKeyboard((s) => heard.push(s));
  const changed = () => { if (access.onstatechange) access.onstatechange({}); };
  const state = () => panel.link.state().lights;
  const steps = [];
  const at = (name, f) => { step = name; f(); steps.push({ step: name, state: state() }); };
  const strike = (notes, pointed) => G.hand(panel, key, chordOf(notes), pointed ? chordOf(pointed) : null);
  outputs.set("other", other);
  step = "on, no Exquis";
  await click("pb-device");
  steps.push({ step, state: state() });
  at("chord, no Exquis", () => strike(chords[0]));
  at("plugged in", () => { outputs.set("exquis", exquis); changed(); });
  chords.forEach((ch, i) => at("chord " + i, () => strike(ch)));
  at("pointed at", () => strike(chords[chords.length - 1], chords[0]));
  at("pointer gone", () => strike(chords[chords.length - 1]));
  at("unplugged", () => { exquis.state = "disconnected"; changed(); });
  at("chord, unplugged", () => strike(chords[1]));
  at("plugged again", () => { exquis.state = "connected"; changed(); });
  step = "off";
  await click("pb-device");
  steps.push({ step, state: state() });
  at("chord, off", () => strike(chords[2]));
  // A guide's lights switch kept on under its earlier name (guideLights, before the panel's exquisLights) comes back on
  const migrated = {}, asked = asks.slice();
  step = "migrated";
  for (const [name, kept] of [["on", { guideLights: 1 }], ["off", { guideLights: 0 }], ["new name first", { guideLights: 1, exquisLights: false }]]) {
    const again = guidePanel(files, G, kept);
    for (let i = 0; i < 3; i++) await new Promise((r) => setImmediate(r));
    migrated[name] = again.panel.link.state().lights.on;
  }
  globalThis.SoundPlayer = require(files.player).SoundPlayer;   // the shared player, as the page has it once loaded
  const S = require(files.sound);
  const got = await S.ready(chords[0]);
  S.strike(chords[0], 1.1);
  S.stop();
  process.stdout.write(JSON.stringify({ asks: asked, sent, steps, ready: got === null ? null : "not null",
    stored, pure: guideModules(files).L.ExquisLink.lightMessages([60, 64, 67], [60, 65, 69]), heard, last: panel.link.state(), migrated }));
});
"""
# An arpeggio on a guide's panel: guide_sound.js (Chords on arpeggios, a stand-in player recording each note's start)
# strikes a chord and docs/guide_exquis.js is shown it with the onsets strike gives, on a made-up clock and timers;
# after each timer the notes the pads fill (GuideExquis.lit) are handed to the panel (GuideExquis.hand, as its render
# does), whose link sends them to a stand-in Exquis. Cases: an arpeggio alone; one cut by the next chord; one cut by a
# stop; a block (a fresh guide_sound.js, Chords on block); GuideExquis.lightSteps on notes that start together
ARP_PADS_RUNNER = PANEL_JS + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, chords, key } = JSON.parse(input);
  const G = require(files.guide);
  const sent = [], outputs = new Map();
  let step = "", access = null;
  const exquis = { name: "Exquis", state: "connected", send: (m) => sent.push({ step, msg: Array.from(m) }) };
  outputs.set("exquis", exquis);
  Object.defineProperty(globalThis, "navigator", { configurable: true, value: {
    requestMIDIAccess: async () => { access = access || { outputs, inputs: new Map(), onstatechange: null }; return access; } } });
  const { panel, click, chordOf } = guidePanel(files, G, {});
  await click("pb-device");
  for (let i = 0; i < 3; i++) await new Promise((r) => setImmediate(r));
  // the made-up clock (ms) and timers, from here on
  let now = 0, id = 0;
  const timers = [];
  globalThis.setTimeout = (f, ms) => { timers.push({ id: ++id, f, at: now + (ms || 0) }); return id; };
  globalThis.clearTimeout = (i) => { const k = timers.findIndex((t) => t.id === i); if (k >= 0) timers.splice(k, 1); };
  Object.defineProperty(globalThis, "performance", { configurable: true, value: { now: () => now } });
  const store = {};
  globalThis.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } };
  const plays = [];
  const P = () => ({ start: () => true, has: () => false, load: async () => false, instrument: () => null,
    play(ins, midi, seconds, level, delay) { plays.push({ midi, delay: delay || 0, t: now }); return "synth"; },
    stop() { plays.push({ stop: true, t: now }); } });
  globalThis.SoundPlayer = Object.assign(P, { engineFrom: () => "own", SOUNDFONTS: { fluid: "" } });
  const sound = async (chords) => {
    store["transcriptor.guideSound"] = "synth"; store["transcriptor.guideChords"] = chords;
    delete require.cache[require.resolve(files.sound)];
    globalThis.GuideSound = require(files.sound);
    await GuideSound.shared;
    return GuideSound;
  };
  // what the pads fill after each change: [{t (ms), lit}], each handed to the panel as its own step of messages
  let shown = null;
  const seen = [];
  const look = (label) => {
    const lit = G.lit();
    const last = seen.length ? seen[seen.length - 1] : null;
    if (last && last.label === label && JSON.stringify(last.lit) === JSON.stringify(lit)) return;
    step = label + " @" + now;
    G.hand(panel, key, shown, null, lit);
    seen.push({ label, t: now, lit });
  };
  const advance = (ms, label) => {
    const end = now + ms;
    for (;;) {
      timers.sort((a, b) => a.at - b.at);
      const t = timers[0];
      if (!t || t.at > end) break;
      timers.shift(); now = t.at; t.f(); look(label);
    }
    now = end;
  };
  const strike = (S, notes, label) => {
    const onsets = S.strike(notes, 1.1);
    shown = chordOf(notes);
    G.show(shown, key, { onsets });
    look(label);
    return onsets;
  };
  const out = { cases: {} };
  let S = await sound("arpeggio");
  // an arpeggio alone
  let from = plays.length;
  out.cases.alone = { onsets: strike(S, chords[0], "alone") };
  advance(3000, "alone");
  out.cases.alone.plays = plays.slice(from);
  out.cases.alone.pending = timers.length;
  // cut by the next chord, after its second note
  now += 1000; from = plays.length;
  const first = strike(S, chords[1], "cut");
  advance(first[1].at * 1000 + 1, "cut");
  out.cases.cut = { onsets: first, next: strike(S, chords[2], "next") };
  advance(3000, "next");
  out.cases.cut.plays = plays.slice(from);
  out.cases.cut.pending = timers.length;
  // cut by a stop, after its first note
  now += 1000; from = plays.length;
  out.cases.stop = { onsets: strike(S, chords[3], "stop") };
  advance(out.cases.stop.onsets[0].at * 1000 + 1, "stop");
  S.stop();
  out.cases.stop.pending = timers.length;
  out.cases.stop.litAfter = G.lit();
  advance(3000, "stop");
  out.cases.stop.plays = plays.slice(from);
  // a block
  S = await sound("block");
  now += 1000; from = plays.length;
  out.cases.block = { onsets: strike(S, chords[4], "block") };
  out.cases.block.pending = timers.length;
  advance(3000, "block");
  out.cases.block.plays = plays.slice(from);
  out.together = G.lightSteps([{ midi: 64, at: 0.1 }, { midi: 48, at: 0.02 }, { midi: 52, at: 0.02 }]);
  out.single = G.lightSteps([{ midi: 60, at: 0.02 }]);
  out.seen = seen; out.sent = sent;
  process.stdout.write(JSON.stringify(out));
});
"""
# The chords of the arpeggio cases (MIDI notes, bass first, the others in no order): C, F, G, Am, C
ARP_PAD_CHORDS = [[36, 64, 55, 60], [41, 60, 57, 65], [43, 62, 55, 59], [45, 64, 57, 60], [36, 55, 60, 64]]
# The chords struck (MIDI notes, bass first): C, F (C shared), G (G shared with C), C, Am, Am again, F
LIGHT_CHORDS = [[36, 55, 60, 64], [41, 57, 60, 65], [43, 55, 59, 62], [36, 55, 60, 64], [45, 57, 60, 64],
                [45, 57, 60, 64], [41, 57, 60, 65]]
# A guide's panel through the app: stand-ins for fetch (the app's /api/lights, answering the later posts sooner, so
# that posts sent together would land in reverse), the window and the document (their listeners, to fire), Web MIDI
# (asked or not); the same steps in five settings: the app with a keyboard, without one, no app (404), no Web MIDI and
# no keyboard, the app answering an error
RELAY_RUNNER = PANEL_JS + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, chords, key } = JSON.parse(input);
  const G = require(files.guide);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const sorted = (a) => [...a].sort((x, y) => x - y);
  const define = (name, value) => Object.defineProperty(globalThis, name, { configurable: true, writable: true, value });
  async function run(app, midi, fail) {
    const listeners = {}, posts = [], handled = [], asks = [];
    let lit = [], issued = 0, gets = 0, busy = 0;
    // Until every post is answered and none came for 30 ms (a chained post goes out as the one before is answered)
    const settle = async () => { let t = 0; do await sleep(10); while (++t < 500 && (issued !== handled.length || Date.now() - busy < 30)); };
    const on = (type, f) => { (listeners[type] = listeners[type] || []).push(f); };
    const fire = (type) => (listeners[type] || []).forEach((f) => f({}));
    define("location", { protocol: "http:" });
    define("window", { addEventListener: on });
    define("document", { hidden: false, addEventListener: on });
    define("navigator", midi ? { requestMIDIAccess: async (o) => { asks.push(o); return { outputs: new Map(), inputs: new Map(), onstatechange: null }; } } : {});
    const answer = (code, body) => ({ ok: code === 200, status: code, json: async () => body });
    define("fetch", async (url, opts) => {
      opts = opts || {};
      if (url !== "/api/lights") return answer(404, {});
      if ((opts.method || "GET") === "GET") {
        gets++;
        return app ? answer(200, { keyboard: app === "keyboard", name: app === "keyboard" ? "Exquis 2" : null, lit, error: "" })
          : answer(404, {});
      }
      const entry = { notes: JSON.parse(opts.body).notes, keepalive: !!opts.keepalive, type: (opts.headers || {})["Content-Type"],
                      inflight: issued - handled.length };
      issued++; busy = Date.now();
      posts.push(entry);
      await sleep(Math.max(1, 14 - 2 * posts.length));
      handled.push(posts.indexOf(entry)); busy = Date.now();
      if (fail || app !== "keyboard") return answer(503, { keyboard: false, name: null, lit: [], error: "No Exquis is connected to the PC." });
      lit = sorted(entry.notes);
      return answer(200, { keyboard: true, name: "Exquis 2", lit, error: "" });
    });
    const stored = {};
    const { panel, click, chordOf } = guidePanel(files, G, stored);
    const strike = (notes) => G.hand(panel, key, chordOf(notes), null);
    const steps = [];
    const mark = async (step) => { await settle(); steps.push({ step, state: panel.link.state().lights, posts: posts.length, lit: [...lit] }); };
    await click("pb-device");
    await mark("on");
    for (const ch of chords) strike(ch);   // in a burst: the posts wait for each other
    await mark("chords");
    strike(chords[chords.length - 1]);
    await mark("same chord");
    document.hidden = true; fire("visibilitychange");
    await mark("hidden");
    document.hidden = false; fire("visibilitychange");
    await mark("shown");
    await click("pb-device");
    await mark("off");
    strike(chords[0]);
    await mark("chord, off");
    await click("pb-device");
    await mark("on again");
    fire("pagehide");
    await mark("left");
    return { posts, handled, gets, asks, steps, stored };
  }
  const out = {};
  out.keyboard = await run("keyboard", true, false);
  out["no keyboard"] = await run("none", true, false);
  out["no app"] = await run(null, true, false);
  out["no midi"] = await run("none", false, false);
  out.error = await run("keyboard", true, true);
  process.stdout.write(JSON.stringify(out));
});
"""
# "key on my Exquis" in a guide: the keys handed to its panel as the guides do (GuideExquis.hand), with the switch off
# and on, the keyboard None and automatic again; a fake Web MIDI whose output records what it is sent (no answer from
# the device: the read's wait, a fake timer, fired by hand). {files, keys: {name: key}}
KEY_RUNNER = PANEL_JS + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, keys } = JSON.parse(input);
  const G = require(files.guide);
  const sent = [], requests = [];
  let step = "", timers = [], timerId = 0;
  globalThis.setTimeout = (f, ms) => { timers.push({ id: ++timerId, f, ms }); return timerId; };
  globalThis.clearTimeout = (id) => { timers = timers.filter((t) => t.id !== id); };
  const fire = () => { const t = timers.shift(); if (t) t.f(); };
  const port = (name) => ({ name, state: "connected", onmidimessage: null, send: (m) => sent.push({ step, msg: Array.from(m) }) });
  Object.defineProperty(globalThis, "navigator", { configurable: true, value: {
    requestMIDIAccess: async (opts) => { requests.push(opts);
      return { outputs: new Map([["o", port("Exquis 2")]]), inputs: new Map([["i", port("Exquis 1")]]), onstatechange: null }; } } });
  const stored = {};
  const { panel, click, choose } = guidePanel(files, G, stored);
  const chord = { name: "C", root: 0, pcs: [0, 4, 7], notes: [48, 55, 60, 64] };
  const steps = [];
  const at = async (name, f) => {
    step = name; await f(); await new Promise((r) => setImmediate(r));
    const k = panel.link.state().key;
    steps.push({ step: name, sent: sent.filter((s) => s.step === name).map((s) => s.msg), on: k.on, ready: k.ready, asked: requests.length });
  };
  await at("a key, the switch off", () => G.hand(panel, keys["C major"], chord));
  await at("switched on", () => click("pb-key"));
  await at("nothing answered, the wait over", fire);
  await at("another key", () => G.hand(panel, keys["D Dorian"], chord));
  await at("a chord, no key", () => G.hand(panel, null, chord));
  await at("None chosen", () => choose(guideModules(files).L.ExquisLink.NONE));
  await at("a key, None", () => G.hand(panel, keys["G major"], chord));
  await at("automatic again", () => choose(""));
  await at("the wait over again", fire);
  await at("switched off", () => click("pb-key"));
  await at("a key, off again", () => G.hand(panel, keys["A minor"], chord));
  process.stdout.write(JSON.stringify({ steps, requests, stored }));
});
"""
# ExquisLink.lightMessages on the pairs of note sets sent on stdin ({path, pairs})
RULE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, pairs } = JSON.parse(input);
  const { ExquisLink } = require(path);
  process.stdout.write(JSON.stringify(pairs.map(([a, b]) => ExquisLink.lightMessages(a, b))));
});
"""
# GuideExquis's size rules on the cases sent on stdin ({path, wins, sizes, stored})
SIZE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, wins, sizes, stored } = JSON.parse(input);
  const G = require(path), out = [], kept = [];
  for (const win of wins) {
    const place = G.placeOf(win.w), limits = G.limits(place, win);
    for (const size of sizes) out.push({ win, place, limits, size, fit: G.fitSize(place, size, win) });
  }
  for (const s of stored) for (const place of ["column", "card", "sheet"]) {
    kept.push({ stored: s, place, set: G.keptSizes(s, place, { w: 500, h: 400 }), reset: G.keptSizes(s, place, null) });
  }
  process.stdout.write(JSON.stringify({ out, kept }));
});
"""
# The guides' Sound menu on the shared player, in Node, in a world of stand-ins (scripts/sound_world.js): guide_sound.js
# loaded afresh with a window (its address `search`), a document and a localStorage, the shared player (the module,
# required) set as the global SoundPlayer a moment later by a stand-in for the guides' loader (GuideTheory.ready), or
# never ({files, font, url, runs}: each run {player, site, search}); a C major chord struck before the player has loaded,
# at once after (the samples not decoded yet), once they are, after ready(), with got null, after stop(), and with the
# simple synth chosen; what each made, the scripts asked for, what was fetched, the status line, the engine asked for
GUIDE_SOUND_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, font, url, runs } = JSON.parse(input);
  const { soundWorld, made, settle } = require(files.world);
  const { SoundPlayer } = require(files.player);
  const define = (name, value) => Object.defineProperty(globalThis, name, { configurable: true, writable: true, value });
  const out = [];
  for (const run of runs) {
    const w = soundWorld({ site: run.site ? { [url]: font } : {} });
    const stored = {};
    w.window.location = { search: run.search || "" };
    define("window", w.window); define("document", w.document); define("caches", w.caches); define("fetch", w.fetch);
    define("localStorage", { getItem: (k) => (k in stored ? stored[k] : null), setItem: (k, v) => { stored[k] = v; } });
    delete globalThis.SoundPlayer;
    const engines = [];   // the engine each player was made with
    const P = Object.assign((o) => { engines.push(o.engine); return SoundPlayer({ ...o, engine: "own" }); }, SoundPlayer);
    define("GuideTheory", { ready: new Promise((done) => setImmediate(() => {
      if (run.player) define("SoundPlayer", P);
      done(run.player);
    })) });
    delete require.cache[require.resolve(files.sound)];
    const G = require(files.sound);
    const el = (tag) => ({ tag, children: [], attrs: {}, listeners: {}, remove() {}, append(...xs) { this.children.push(...xs); },
      appendChild(x) { this.children.push(x); }, setAttribute(k, v) { this.attrs[k] = v; },
      addEventListener(type, f) { this.listeners[type] = f; } });
    w.document.createElement = (tag) => el(tag);
    const chord = [48, 60, 64, 67], got = { run: run.name };
    const ui = G.controls(el("span"), { notes: chord });
    const ctxOf = () => w.log.contexts[0];
    const count = () => (ctxOf() ? ctxOf().nodes.length : 0);
    G.strike(chord, 1);
    got.beforeLoad = count();
    await G.shared;
    // Struck before its samples are decoded: one stopped, one that another takes over from, and that other, which
    // alone sounds once they are (the first chord makes the context: after its chain)
    let at = count() || 4;
    G.strike(chord, 1);
    G.stop();
    G.strike(chord.slice(1), 1);
    G.strike(chord, 1);
    got.atOnce = ctxOf() ? made(ctxOf(), at) : null;
    await settle(12);
    got.late = ctxOf() ? made(ctxOf(), at) : null;
    at = count();
    G.strike(chord, 1);
    got.decoded = ctxOf() ? made(ctxOf(), at) : null;
    got.ready = await G.ready(chord);
    at = count();
    G.strike(chord, 1, null);
    got.gotNull = ctxOf() ? made(ctxOf(), at).map((n) => n.kind) : null;
    if (ctxOf()) ctxOf().currentTime = 10.5;
    at = 0;
    G.stop();
    got.stopped = ctxOf() ? made(ctxOf(), 4).filter((n) => n.kind !== "gain" || Array.isArray(n.gain)).map((n) =>
      n.kind === "gain" ? n.gain.slice(-2) : n.stop) : null;
    got.status = ui.status.textContent || "";
    const fetched = w.log.fetched.length;
    ui.select.value = "synth";
    ui.select.listeners.change();
    at = count();
    G.strike(chord, 1);
    got.synth = { made: ctxOf() ? made(ctxOf(), at).map((n) => n.kind) : null, fetched: w.log.fetched.length - fetched,
                  stored: stored["transcriptor.guideSound"] || null, ready: await G.ready(chord) };
    got.scripts = w.log.scripts;
    got.fetched = w.log.fetched;
    got.engines = engines;
    out.push(got);
  }
  delete globalThis.GuideTheory;
  process.stdout.write(JSON.stringify(out));
});
"""
# Whether the guides' loader has the shared player, whether the soundfont's site answers, and the page's address: the
# player and the site, the player and the smplr trial asked for (the player made with that engine; the stand-ins'
# player still decides what is made), no player, the site out of reach
GUIDE_SOUND_RUNS = [{"name": "loaded", "player": True, "site": True},
                    {"name": "smplr asked", "player": True, "site": True, "search": "?sound-engine=smplr"},
                    {"name": "no player", "player": False, "site": True},
                    {"name": "no site", "player": True, "site": False}]
GUIDE_LEVELS = {"synth": (0.22, 0.13), "epiano": (0.75, 0.52)}   # docs/guide_sound.js: bass, the other notes


def r6(x):
    """Every float in x rounded to 6 places (lists and dicts within)."""
    return round(x, 6) if isinstance(x, float) else [r6(v) for v in x] if isinstance(x, list) else {k: r6(v) for k, v in x.items()} if isinstance(x, dict) else x


def guide_font():
    """A soundfont file with the notes of C major from C3 (48 60 64 67), each mp3 made-up bytes naming it."""
    names = {48: "C3", 60: "C4", 64: "E4", 67: "G4"}
    body = ",\n".join(f'"{n}": "data:audio/mp3;base64,{base64.b64encode(n.encode()).decode()}"' for n in names.values())
    return names, "MIDI.Soundfont.electric_piano_1 = {\n" + body + ",\n}\n"


def check_guide_sound(node: str, docs: Path) -> tuple[list[str], int]:
    """The guides' Sound menu on the shared player, had from the guides' loader or not (GUIDE_SOUND_RUNS): no script
    element asked for but the cut files beside the page (the player is a module the loader imports); the player made
    once, with our own engine, or smplr's when the address asks; a chord before the player has loaded: nothing; at once after:
    nothing, then that chord alone once its samples are decoded (not one stopped, nor one another took over from);
    after that: wholly sampled at the electric piano's levels; ready() gives them, got null silent; stop() fades
    every note from its time; the simple synth chosen: the synth, nothing fetched, the choice kept, ready() null.
    With no player: silent, the status line says so; with no site: silent, the status line says so, and the site asked again."""
    names, font = guide_font()
    url = "https://gleitz.github.io/midi-js-soundfonts/FluidR3_GM/electric_piano_1-mp3.js"
    files = {"world": str(ROOT / "scripts" / "sound_world.js"), "player": str(sound_player(docs)), "sound": str(docs / "guide_sound.js")}
    done = subprocess.run([node, "-e", GUIDE_SOUND_RUNNER], input=json.dumps({"files": files, "font": font, "url": url, "runs": GUIDE_SOUND_RUNS}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the guides' sound failed in Node (code {done.returncode}): {done.stderr.strip()[-600:]}"], 1
    bad, n = [], 0
    chord = [48, 60, 64, 67]
    t, length = 10.02, 1

    def sampled(name, level):
        return [{"kind": "source", "start": t, "stop": t + length + 0.25 + 0.05, "buffer": name},
                {"kind": "gain", "gain": [["set", level, t], ["set", level, t + length], ["lin", 0, t + length + 0.25]]}]

    def same(a, b):
        return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)

    for got in json.loads(done.stdout):
        run = next(r for r in GUIDE_SOUND_RUNS if r["name"] == got["run"])
        where = f"the guides' sound, {run['name']}"
        n += 2
        if any(not s.startswith("sounds/") for s in got["scripts"]):
            bad.append(f"{where}: script elements asked for {got['scripts']}, more than the cut files beside the page")
        want_engines = ["smplr" if run.get("search") == "?sound-engine=smplr" else "own"] if run["player"] else []
        if got["engines"] != want_engines:
            bad.append(f"{where}: the player made with the engines {got['engines']}, not {want_engines}")
        n += 1
        if got["beforeLoad"] != 0:
            bad.append(f"{where}: a chord struck before the player has loaded made {got['beforeLoad']} nodes")
        if not run["player"]:
            n += 3
            if got["atOnce"] is not None or got["decoded"] is not None or got["ready"] is not None:
                bad.append(f"{where}: sound with no player: {got['atOnce']}, {got['decoded']}, ready {got['ready']}")
            if "could not be loaded" not in got["status"] or "silent" not in got["status"]:
                bad.append(f"{where}: the status line says {got['status']!r}, not that the guide is silent")
            if got["fetched"]:
                bad.append(f"{where}: fetched {got['fetched']} with no player")
            continue
        want = [x for i, m in enumerate(chord) for x in sampled(names[m], GUIDE_LEVELS["epiano"][1 if i else 0])]
        n += 2
        if got["atOnce"]:
            bad.append(f"{where}: a chord at once after loading (samples not decoded yet) made {got['atOnce']}, not nothing")
        if not same(r6(got["late"]), r6(want if run["site"] else [])):
            bad.append(f"{where}: once the samples could be decoded the chords struck before made {got['late']}, not the last one alone")
        n += 1
        if run["site"]:
            if not same(r6(got["decoded"]), r6(want)):
                bad.append(f"{where}: a chord once decoded made {got['decoded']}, not the samples {want}")
            n += 2
            if got["ready"] != {"name": "epiano"}:
                bad.append(f"{where}: ready() gives {got['ready']}, not the electric piano's samples")
            if got["fetched"].count(url) != 1:
                bad.append(f"{where}: the instrument fetched {got['fetched'].count(url)} times, not once")
        else:
            if got["decoded"]:
                bad.append(f"{where}: with the site out of reach a chord made {got['decoded']}, not silence")
            n += 3
            if got["fetched"].count(url) < 2:
                bad.append(f"{where}: the site out of reach asked {got['fetched'].count(url)} times: never tried again")
            if got["ready"] is not None:
                bad.append(f"{where}: ready() gives {got['ready']} with the site out of reach, not null")
            if got["status"] != "The electric piano could not be loaded: try again, or choose another sound in the Sound menu.":
                bad.append(f"{where}: the status line says {got['status']!r} with the site out of reach")
        n += 1
        if got["gotNull"]:
            bad.append(f"{where}: strike with got null made {got['gotNull']}, not silence")
        n += 1
        ends = [s for s in got["stopped"] if not isinstance(s, list)]
        fades = [s for s in got["stopped"] if isinstance(s, list)]
        if run["site"] and not ends or any(abs(e - 10.65) > 1e-9 for e in ends) or run["site"] and not fades or any(r6(f) != [["hold", 10.5], ["lin", 0, 10.65]] for f in fades):
            bad.append(f"{where}: stop() at 10.5 s: {got['stopped']}, not every note faded over 0.15 s")
        n += 1
        s = got["synth"]
        if s["made"] != ["gain", "oscillator", "gain"] * 4 or s["fetched"] or s["stored"] != "synth" or s["ready"] is not None:
            bad.append(f"{where}: the simple synth chosen: {s}")
    return bad, n
# The bar's Chords menu on the shared player, in Node (scripts/sound_world.js, the simple synth stored, the clock
# performance.now set by hand): on one page, block chords by default, a chord struck; arpeggios chosen in its menu; then
# guide_sound.js loaded afresh (another page) with that store, its menu read, and chords struck at the times and
# lengths given (`steps`: [time s, notes, length] or [time, "block"] to choose block chords there); for each strike
# the notes made (midi, start, stop, peak) and whether the notes sounding before it were stopped (a "hold" on their gains)
CHORDS_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { files, first, steps } = JSON.parse(input);
  const { soundWorld, made } = require(files.world);
  const { SoundPlayer } = require(files.player);
  const define = (name, value) => Object.defineProperty(globalThis, name, { configurable: true, writable: true, value });
  const w = soundWorld({}), stored = { "transcriptor.guideSound": "synth" };
  let T = 0;
  define("window", Object.assign(w.window, { location: { search: "" } })); define("document", w.document);
  define("caches", w.caches); define("fetch", w.fetch); define("performance", { now: () => T * 1000 });
  define("localStorage", { getItem: (k) => (k in stored ? stored[k] : null), setItem: (k, v) => { stored[k] = String(v); } });
  define("SoundPlayer", SoundPlayer);
  const el = (tag) => ({ tag, children: [], attrs: {}, listeners: {}, append(...xs) { this.children.push(...xs); },
    appendChild(x) { this.children.push(x); }, setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(type, f) { this.listeners[type] = f; } });
  w.document.createElement = (tag) => el(tag);
  const page = async () => {
    delete require.cache[require.resolve(files.sound)];
    const G = require(files.sound);
    await G.shared;
    const ui = G.controls(el("span"), {});
    G.strike([60], 1);   // its context made, the chain built
    return { G, ui };
  };
  const midiOf = (f) => Math.round(69 + 12 * Math.log2(f / 440));
  // what one strike made on the last context: each note's {midi, start, stop, peak}; the strike's gains kept to be read later
  function strike(G, notes, length) {
    const ctx = w.log.contexts[w.log.contexts.length - 1], at = ctx.nodes.length;
    const before = ctx.nodes.filter((n) => n.kind === "gain" && n.gain.events.length);
    const held = () => before.some((n) => n.gain.events.some((e) => e[0] === "hold"));
    const was = held();
    G.strike(notes, length);
    const got = made(ctx, at), out = [];
    got.forEach((n, i) => { if (n.kind === "oscillator") out.push({ midi: midiOf(n.frequency), start: n.start, stop: n.stop, peak: got[i - 1].gain[1][1] }); });
    return { notes: out, stopped: !was && held() };
  }
  const res = {};
  let { G, ui } = await page();
  res.firstShown = ui.chords.value;
  T = first[0];
  res.block = strike(G, first[1], first[2]);
  ui.chords.value = "arpeggio";
  ui.chords.listeners.change();
  res.stored = stored["transcriptor.guideChords"] || null;
  ({ G, ui } = await page());
  res.shown = ui.chords.value;
  res.steps = [];
  for (const [t, notes, length] of steps) {
    T = t;
    if (notes === "block") { ui.chords.value = "block"; ui.chords.listeners.change(); res.steps.push(null); continue; }
    res.steps.push(strike(G, notes, length));
  }
  process.stdout.write(JSON.stringify(res));
});
"""
# The strikes: a triad with its bass (the notes given out of order), at a slot of a loop's length (1.1 s) and at 2 s;
# a seventh chord with its bass in a 1.1 s slot; one note; an interval; a chord tapped while the one before still
# starts its notes (stopped); a loop's next chord 1.1 s later (not stopped); block chords chosen again, a chord struck
CHORD_GIVEN = [48, 67, 60, 64]
CHORDS_FIRST = [5.0, CHORD_GIVEN, 1.1]
CHORDS_STEPS = [[20.0, CHORD_GIVEN, 1.1], [30.0, CHORD_GIVEN, 2.0], [40.0, [43, 65, 59, 62, 67], 1.1], [50.0, [60], 0.5],
                [60.0, [48, 55], 1.0], [70.0, CHORD_GIVEN, 1.1], [70.1, [53, 65, 57, 60], 1.1], [71.2, [55, 62, 59, 67], 1.1],
                [80.0, "block"], [80.0, CHORD_GIVEN, 1.1]]
GUIDE_RELEASE = 0.4   # docs/guide_sound.js: the synth's release, after which its oscillators stop 0.05 s later
ARP_STEP, ARP_SPREAD, GUIDE_AHEAD = 0.23, 0.5, 0.02   # docs/guide_sound.js: the arpeggio's step at most, its spread; notes ahead
# docs/guide_sound.js's STEP, a melody played legato: s a beat, s the last is held, s the key
# before is let up after the next sounds, the damper's time constant, the last note's, a melody note's level against
# a chord's, the first and last's
STEP = {"beat": 0.42, "last": 1.2, "overlap": 0.04, "tau": 0.09, "lastTau": 0.3, "level": 0.8, "accent": 0.9}
GUIDE_SYNTH_LEVELS = (0.22, 0.13)   # docs/guide_sound.js: SYNTH_LEVEL, a chord's bass and its other notes on the synth
THREE_AT_ONCE_DB = -30   # a melody's note two before the one starting is below this by then: never three at once


def check_guide_chords(node: str, docs: Path) -> tuple[list[str], int]:
    """The bar's Chords menu (docs/guide_sound.js) on the shared player in Node (CHORDS_RUNNER): block chords by
    default, struck exactly as before (every note at once, 20 ms ahead, in the order given, the bass louder, all for the
    length given); arpeggios chosen, the choice stored and read by another page; then a chord struck bass first and the
    others rising, a step apart (at most 0.23 s, the last by half its length), every note ending with the chord; one
    note and two struck together as before; a chord struck while an arpeggio still starts its notes stops it, a loop's
    next chord a slot later does not; block chords chosen again, as before."""
    files = {"world": str(ROOT / "scripts" / "sound_world.js"), "player": str(sound_player(docs)), "sound": str(docs / "guide_sound.js")}
    done = subprocess.run([node, "-e", CHORDS_RUNNER], input=json.dumps({"files": files, "first": CHORDS_FIRST, "steps": CHORDS_STEPS}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the Chords menu failed in Node (code {done.returncode}): {done.stderr.strip()[-600:]}"], 1
    got = json.loads(done.stdout)
    bad, n = [], 0
    t0 = 10 + GUIDE_AHEAD   # the stand-in context's clock, and the notes ahead

    def together(where, strike, given, length):
        want = [{"midi": m, "start": t0, "stop": t0 + length + GUIDE_RELEASE + 0.05, "peak": GUIDE_LEVELS["synth"][1 if i else 0]}
                for i, m in enumerate(given)]
        if r6(strike["notes"]) != r6(want):
            bad.append(f"{where}: {strike['notes']}, not every note at once as before ({want})")

    def arpeggio(where, strike, given, length):
        notes = strike["notes"]
        order = [given[0], *sorted(given[1:])]
        step = min(ARP_STEP, ARP_SPREAD * length / (len(given) - 1))
        want = [{"midi": m, "start": t0 + i * step, "stop": t0 + length + GUIDE_RELEASE + 0.05,
                 "peak": GUIDE_LEVELS["synth"][1 if i else 0]} for i, m in enumerate(order)]
        if r6(notes) != r6(want):
            bad.append(f"{where}: {notes}, not bass first then rising {step:.4f} s apart, all ending together ({want})")

    n += 1
    if got["firstShown"] != "block":
        bad.append(f"the Chords menu shows {got['firstShown']} with nothing stored, not block chords")
    n += 1
    together("block chords by default", got["block"], CHORD_GIVEN, CHORDS_FIRST[2])
    n += 1
    if got["stored"] != "arpeggio" or got["shown"] != "arpeggio":
        bad.append(f"arpeggios chosen: stored {got['stored']!r}, another page's menu shows {got['shown']!r}")
    for step, strike in zip(CHORDS_STEPS, got["steps"], strict=True):
        if strike is None:
            continue
        t, given, length = step
        n += 1
        mode = "block" if t >= 80 else "arpeggio"
        where = f"{mode}, {given} for {length} s at {t} s"
        if mode == "block" or len(given) < 3:
            together(where, strike, given, length)
        else:
            arpeggio(where, strike, given, length)
        n += 1
        if strike["stopped"] != (t == 70.1):
            bad.append(f"{where}: the notes before {'stopped' if strike['stopped'] else 'not stopped'}"
                       f"{' (the arpeggio before was still starting)' if t == 70.1 else ''}")
    return bad, n


# The pages of the journey that share a stylesheet and a script (THEORY_SHARED: the music helpers, the key, the
# sound): Start, Notes, Chords, Loops, Bright and dark (keys and modes), The map of chords (change.html), Richer chords
# (shapes.html), Other keys, Blues, Jazz, Math fun (chains.html); then the chord moves guide (Moves that work) and the Exquis
# layouts, which have their own; the sketchpad (sketch.html) and the scale network (scales.html), tools, run on the same
# shared code
THEORY = ("start.html", "notes.html", "chords.html", "loops.html", "keys.html", "change.html", "shapes.html", "otherkeys.html",
          "blues.html", "jazz.html", "chains.html", "sketch.html", "scales.html")
THEORY_SHARED = ("theory_pages.css", "theory_pages.js")
GUIDES = (*THEORY, "layouts.html", "moves.html")
# The theory guide's page of proofs: the guides' top block, tokens, stylesheet and stored theme, but no sound, no key,
# no on-screen Exquis, so no sticky bar (checked as a guide in "app header", "tokens" and "served" only)
PROOFS = ("proofs.html",)
# GuideSound.controls with a stand-in document: the elements it makes, what it returns, and the sound its menu shows
# with each of the stores given ({path, stores}: what localStorage holds in each, the script loaded afresh)
CONTROLS_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path, stores } = JSON.parse(input);
  let tags = [];
  const element = (tag) => ({ tag, children: [], attrs: {}, append(...xs) { this.children.push(...xs); },
    appendChild(x) { this.children.push(x); }, setAttribute(k, v) { this.attrs[k] = v; }, addEventListener() {} });
  Object.defineProperty(globalThis, "document", { configurable: true, value: {
    createElement: (tag) => { tags.push(tag); return element(tag); }, head: element("head") } });
  const runs = stores.map((store) => {
    tags = [];
    Object.defineProperty(globalThis, "localStorage", { configurable: true, value: {
      getItem: (k) => (k in store ? store[k] : null), setItem() {} } });
    delete require.cache[require.resolve(path)];
    const G = require(path);
    const got = G.controls(element("span"), {});
    return { tags, returned: Object.keys(got).sort(), shown: got.select.value, first: G.SOUNDS[0][0], chords: got.chords.value,
             firstChords: G.CHORDS[0][0], tonnetz: got.tonnetz.value, firstTonnetz: G.TONNETZ.map((c) => c[0]).join(","), read: G.tonnetz() };
  });
  process.stdout.write(JSON.stringify(runs));
});
"""
# The sound each store gives: nothing stored (the default, the electric piano), a reader's choice, the chord moves
# guide's earlier key, an unknown name; and the Chords menu's: block chords unless arpeggios were chosen
SOUND_STORES = [({}, "epiano"), ({"transcriptor.guideSound": "piano"}, "piano"), ({"moves.sound": "strings"}, "strings"),
                ({"transcriptor.guideSound": "harp"}, "epiano")]
CHORDS_STORES = [({}, "block"), ({"transcriptor.guideChords": "arpeggio"}, "arpeggio"),
                 ({"transcriptor.guideChords": "block"}, "block"), ({"transcriptor.guideChords": "strum"}, "block")]
# The Tonnetz menu's: sevenths unless another choice was kept (docs/theory_pages.js reads it at each press)
TONNETZ_STORES = [({}, "sevenths"), ({"transcriptor.tonnetzChords": "triads"}, "triads"),
                  ({"transcriptor.tonnetzChords": "extensions"}, "extensions"), ({"transcriptor.tonnetzChords": "all"}, "all"),
                  ({"transcriptor.tonnetzChords": "every"}, "sevenths")]
# Loads the on-screen Exquis's drawing (a module, after the theory and helpers it imports) and the guides' script in
# Node, with no document, and asks GuideExquis.baseFor for every tonic and pad 0, GuideExquis.padLayout with each
# of the stores given, set after the script is loaded, and GuideExquis.chooserKey for each scale on each tonic
# ({view, guide, bases, stores, scales}: the files, the pads 0 to try, what localStorage holds in each, the scales'
# steps by name)
PANEL_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { view, guide, bases, stores, scales } = JSON.parse(input);
  const at = require("path").dirname(view);
  require(at + "/util.js"); require(at + "/theory.js");
  const V = require(view).exquisPads, G = require(guide), placed = [], chosen = [];
  for (let t = 0; t < 12; t++) for (const b of bases) placed.push([t, b, G.baseFor(t, b)]);
  for (let t = 0; t < 12; t++) for (const [name, steps] of Object.entries(scales))
    chosen.push([t, name, G.chooserKey({ tonic: t, scale: steps.map((d) => (t + d) % 12) })]);
  const layouts = stores.map((store) => {
    Object.defineProperty(globalThis, "localStorage", { configurable: true, value: {
      getItem: (k) => (k in store ? store[k] : null), setItem() {} } });
    return G.padLayout();
  });
  process.stdout.write(JSON.stringify({ view: typeof V, show: typeof G.show, placed, layouts, chosen }));
});
"""
# The pad layout the on-screen Exquis shows with each store: the Exquis layout with nothing stored, else the one the
# panel wrote (hearsight/webui/exquis_pads.js: store.set("padLayout", ...), JSON under transcriptor.)
PAD_LAYOUT_STORES = [({}, "exquis"), ({"transcriptor.padLayout": '"tonnetz"'}, "tonnetz"),
                     ({"transcriptor.padLayout": '"exquis"'}, "exquis")]
# The theory guide's own padKeys and sound (sent as text on stdin, with the steps), with stand-ins for what they use:
# the chords handed to the on-screen Exquis and their keys. A step: ["chord", root, minor, key or null] (sound),
# ["note", pitch class, key or null] (soundNote: a note alone), ["menu", key] (what setKey does: pads.set), keys as
# [tonic, mode]
THEORY_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { padKeys, helpers, sound, soundNote, runs } = JSON.parse(input);
  const keyOf = ([tonic, mode]) => ({ tonic, mode, label: tonic + " " + mode,
    names: Array.from({ length: 12 }, (_, i) => mode + tonic + "/" + i) });
  const out = runs.map((steps) => {
    const shown = [];
    const make = new Function("GuideSound", "GuideExquis", "between", "tones", "nameInKey", "ownKey",
      padKeys + "\n" + helpers + "\n" + sound + "\n" + soundNote + "\nconst pads = padKeys(ownKey);\nreturn { sound, soundNote, pads };");
    const page = make({ strike: (midis) => midis.map((midi) => ({ midi, at: 0.02 })) }, { show: (c, k, o) => shown.push({ name: c && c.name,
      key: k && [k.tonic, k.mode], notes: c && c.notes, pcs: c && c.pcs, onsets: o && o.onsets }) },
      (a, b) => (((b - a) % 12) + 12) % 12,
      (c) => [c.root, (c.root + (c.min ? 3 : 4)) % 12, (c.root + 7) % 12],
      ({ names }, c) => names[c.root] + (c.min ? "m" : ""),
      (c) => keyOf([c.root, c.min ? "minor" : "major"]));
    for (const s of steps) {
      if (s[0] === "menu") page.pads.set(keyOf(s[1]));
      else if (s[0] === "note") page.soundNote(s[1], s[2] ? keyOf(s[2]) : undefined);
      else page.sound({ root: s[1], min: s[2] }, s[3] ? keyOf(s[3]) : undefined);
    }
    return shown;
  });
  process.stdout.write(JSON.stringify(out));
});
"""
# The theory guide's cycleFigure (sent as text) with theory.js: the figure of each pair of flips from each of the 24
# chords, the notes named by their sharps
CYCLE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names } = JSON.parse(input);
  const Theory = require(theory);
  const [cycleFigure, cycleGrid] = new Function("Theory", code + "\nreturn [cycleFigure, cycleGrid];")(Theory);
  const out = [];
  for (const pair of ["PL", "PR", "LR"]) for (let r = 0; r < Theory.N; r++) for (const min of [false, true]) {
    const f = cycleFigure(pair, { root: r, min }, names);
    out.push({ ...f, grid: cycleGrid(f) });
  }
  process.stdout.write(JSON.stringify(out));
});
"""
# The theory guide's tourFigure, tourGrid and tourArrow (sent as text, with gridNote and noteMoves) with theory.js: each
# of the five tours from each of the 24 chords, the patch of that chord, every step's arrow and noteMoves' words
TOUR_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names } = JSON.parse(input);
  const Theory = require(theory);
  const [tourFigure, tourGrid, tourArrow, noteMoves] = new Function("Theory", code +
    "\nreturn [tourFigure, tourGrid, tourArrow, noteMoves];")(Theory);
  const out = [];
  for (const name of Object.keys(Theory.TOURS)) for (let r = 0; r < Theory.N; r++) for (const min of [false, true]) {
    const home = { root: r, min }, f = tourFigure(name, home, names), grid = tourGrid(home, names);
    const pairs = f.chords.slice(1).map((b, i) => [[f.chords[i].root, f.chords[i].min ? "min" : "maj"], [b.root, b.min ? "min" : "maj"]]);
    out.push({ ...f, grid, keyNames: Theory.NAMES.major, arrows: pairs.map(([a, b]) => tourArrow(grid, a, b)), words: pairs.map(([a, b]) => noteMoves(a, b, names).words) });
  }
  process.stdout.write(JSON.stringify(out));
});
"""
# The theory guide's danceFigure (sent as text) with theory.js: with no chord, then each of the 28 chords alone, then
# every pair of them (the first clicked, then the second), named by their sharps
DANCE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names } = JSON.parse(input);
  const Theory = require(theory);
  const danceFigure = new Function("Theory", code + "\nreturn danceFigure;")(Theory);
  const out = [danceFigure(null, null, names)];
  for (const c of Theory.DANCE) out.push(danceFigure(null, c, names));
  for (const a of Theory.DANCE) for (const b of Theory.DANCE) out.push(danceFigure(a, b, names));
  process.stdout.write(JSON.stringify(out));
});
"""
# The theory guide's moveFigure, danceGrid, poleFigure and poleSolid (sent as text, with gridNote, noteMoves, POLE_HUB
# and POLE_EYE) with theory.js: each of the six moves from each of the 24 chords, the Cube Dance on the Tonnetz, and
# H's figure for each chord with each chord of its P
# and L cycle at the top, flat and as a solid turned to each of SOLID_ANGLES, named by their sharps
MOVE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, angles } = JSON.parse(input);
  const Theory = require(theory);
  const [moveFigure, danceGrid, poleFigure, poleSolid] = new Function("Theory", code +
    "\nreturn [moveFigure, danceGrid, poleFigure, poleSolid];")(Theory);
  const moves = [], pole = [], solid = [];
  for (const m of "PLRSNH") for (let r = 0; r < Theory.N; r++) for (const min of [false, true]) moves.push(moveFigure(m, { root: r, min }, names));
  for (let r = 0; r < Theory.N; r++) for (const min of [false, true]) {
    const chosen = { root: r, min };
    for (const [root, kind] of Theory.cycle("P", "L", r, min ? "min" : "maj")) {
      pole.push(poleFigure(chosen, { root, min: kind === "min" }, names));
      for (const [turn, tilt] of angles) solid.push(poleSolid(chosen, { root, min: kind === "min" }, names, turn, tilt));
    }
  }
  process.stdout.write(JSON.stringify({ moves, grid: danceGrid(names), pole, solid }));
});
"""
# The theory guide's towerFigure, towerGrid, prismFigure and prismSolid (sent as text, with gridNote, PRISM_HUB, PRISM_Y
# and POLE_EYE) with theory.js: the ring with no chord, each of the 27 chords alone and every pair; the grid; the
# antiprism of each chord with each chord of its P and R cycle at the top, flat, and as a solid at each of SOLID_ANGLES
TOWER_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, dims, angles } = JSON.parse(input);
  const Theory = require(theory);
  const [towerFigure, towerGrid, prismFigure, prismSolid] = new Function("Theory", code +
    "\nreturn [towerFigure, towerGrid, prismFigure, prismSolid];")(Theory);
  const ring = [towerFigure(null, null, names, dims)];
  for (const c of Theory.OCTA) ring.push(towerFigure(null, c, names, dims));
  for (const a of Theory.OCTA) for (const b of Theory.OCTA) ring.push(towerFigure(a, b, names, dims));
  const prism = [], solid = [];
  for (let r = 0; r < Theory.N; r++) for (const min of [false, true]) {
    const chosen = { root: r, min };
    for (const [root, kind] of Theory.cycle("P", "R", r, min ? "min" : "maj")) {
      prism.push(prismFigure(chosen, { root, min: kind === "min" }, names, dims));
      for (const [turn, tilt] of angles) solid.push(prismSolid(chosen, { root, min: kind === "min" }, names, turn, tilt, dims));
    }
  }
  process.stdout.write(JSON.stringify({ ring, grid: towerGrid(names, dims), prism, solid }));
});
"""
# The first tabs' own figures (docs/notes.html, chords.html, loops.html: their functions sent as text) with theory.js,
# on the cases sent: {name: [args]}; each function's result as it gives it, the key's note names with it
FIRST_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, cases } = JSON.parse(input);
  const Theory = require(theory);
  const f = new Function("Theory", code + "\nreturn { " + names.join(", ") + " };")(Theory);
  const out = {};
  for (const name of names) out[name] = cases[name].map(([tonic, minor, ...rest]) => {
    const spelling = Theory.NAMES[minor ? "minor" : "major"][tonic];
    return { names: spelling, got: f[name](tonic, minor, spelling, ...rest) };
  });
  process.stdout.write(JSON.stringify(out));
});
"""
# The theory guide's loopLines (sent as text) with theory.js on every loop sent: [roots, home, minor]; chords named by
# their sharps, numerals marked by the root's number
HOME_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, loops } = JSON.parse(input);
  const Theory = require(theory);
  const loopLines = new Function("Theory", code + "\nreturn loopLines;")(Theory);
  const label = (c) => names[c.root], mark = (c) => String(c.root);
  const out = loops.map(([roots, home, min]) => {
    const loop = roots.map((root) => ({ root, min: false })), h = { root: home, min };
    const a = loopLines(loop, h, label), b = loopLines(loop, h, label, mark);
    return { home: a.home, label: a.shape ? a.shape.label : null, arrives: a.arrives, marked: b.arrives };
  });
  process.stdout.write(JSON.stringify(out));
});
"""
# Stand-ins for the elements docs/layouts.html touches: each keeps its attributes, classes, children (with their
# parent: firstChild, nextSibling), text and listeners (fire(type) calls them); innerHTML only empties it, and
# querySelector gives one child of its own per selector (a card's play button)
LAYOUTS_DOM = r"""
const element = (tag) => ({ tag, attrs: {}, children: [], parent: null, textContent: "", className: "", listeners: {},
  classes: new Set(), picked: {},
  get classList() {
    const c = this.classes;
    return { add: (x) => c.add(x), remove: (x) => c.delete(x), contains: (x) => c.has(x),
      toggle(x, on) { const add = on === undefined ? !c.has(x) : on; if (add) c.add(x); else c.delete(x); return add; } };
  },
  setAttribute(k, v) { this.attrs[k] = String(v); }, appendChild(x) { x.parent = this; this.children.push(x); return x; },
  get firstChild() { return this.children[0] || null; },
  get nextSibling() { return this.parent && this.parent.children[this.parent.children.indexOf(this) + 1] || null; },
  removeChild(x) { this.children.splice(this.children.indexOf(x), 1); },
  set innerHTML(html) { this.children = []; }, get innerHTML() { return ""; },
  addEventListener(type, f) { (this.listeners[type] = this.listeners[type] || []).push(f); },
  fire(type) { for (const f of this.listeners[type] || []) f({ preventDefault() {} }); },
  querySelector(sel) { return this.picked[sel] = this.picked[sel] || element(sel); }, querySelectorAll() { return []; } });
"""
# docs/layouts.html's own functions (sent as text, with the page's data block, the real GuideExquis.baseFor, a
# stand-in for GuideExquis.padLayout and the page's data-gx-low): what each card of the map of chord shapes and each
# chord of the progressions hands the sound and the on-screen Exquis on each home note, the on-screen Exquis showing
# each of the layouts given (`shown`), the keys of the progressions' modes, and every
# chord shape drawn by the page's drawShape (with its pad, at and the rest) into a stand-in for the SVG: each drawing's
# places (the patch it is cut to), its size and viewBox, its hexagons (class, corners), its lines and triangles; the
# map's shapes as the cards draw them (no scale), the progressions' small ones as theirs (0.75)
LAYOUTS_RUNNER = LAYOUTS_DOM + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, data, shared, guide, low, shown: layouts, voicingKey } = JSON.parse(input);
  const LAYOUTS = ["exquis", "tonnetz"], Theory = require(shared.theory), G = require(guide);
  let shown = null;   // the pad layout the on-screen Exquis shows
  Object.defineProperty(globalThis, "document", { configurable: true, value: { createElementNS: (ns, tag) => element(tag),
    body: { dataset: { gxLow: low } } } });
  // The browser's storage as the page finds it: refused (reading it throws), or a store holding `items`
  const storage = (items) => Object.defineProperty(globalThis, "localStorage", { configurable: true, get() {
    if (!items) throw new Error("storage refused");
    return { getItem: (k) => (k in items ? items[k] : null), setItem: (k, v) => { items[k] = String(v); } };
  } });
  const build = (d = data) => new Function("D", "LAYOUTS", "Theory", "GuideExquis", code + "\nreturn { panelChord, modeKey, shapeChord, alsoCalled, progChord, progWindow, shapeRoots, voicing, storedVoicing, keepVoicing, drawShape, shapeFrame, padsIn, at, completeRange, modeSweep, MODES, roomRows, stripRows, bandRows };")(
    d, LAYOUTS, Theory, { baseFor: G.baseFor, padLayout: () => shown });
  // The voicing on load and the reader's choice kept: the page loaded with the storage refused, empty, or holding a
  // choice (good or not); a choice kept, then read back
  const loads = [["refused", null], ["empty", {}], ["smooth", { [voicingKey]: '"smooth"' }],
    ["shapes", { [voicingKey]: '"shapes"' }], ["another", { [voicingKey]: '"close"' }], ["not JSON", { [voicingKey]: "smooth" }]]
    .map(([what, items]) => { storage(items); return [what, build().voicing.now]; });
  const items = {};
  storage(items);
  const kept = build(), keeps = ["smooth", "shapes"].map((v) => { kept.keepVoicing(v); return [v, kept.voicing.now, items[voicingKey], kept.storedVoicing()]; });
  storage(null);
  // Made-up inputs where the pads decide the shapes' window (no quality of the page reaches past them): a quality with
  // a tone 17 half steps up, on the IV then the V, on C; the same on the I, where no window fits
  const W = build({ ...data, groups: [...data.groups, { name: "made up", qualities: [{ q: "wide", tones: [0, 4, 7, 17] }] }] });
  const madeUp = { roots: W.shapeRoots({ name: "IV wide, V", chords: [[5, "wide", 1], [7, "", 1]] }, 0),
    none: (() => { try { return W.shapeRoots({ name: "I wide", chords: [[0, "wide", 1]] }, 0); } catch (e) { return e.message; } })() };
  const P = build();
  const refusedKeep = (() => { try { P.keepVoicing("smooth"); P.keepVoicing("shapes"); return P.voicing.now; } catch (e) { return String(e); } })();
  const qualities = data.groups.flatMap((g) => g.qualities);
  const homes = [...Array(12).keys()];
  // On each home note, the on-screen Exquis showing each layout given: each card's chord and key, each chord of each
  // progression in each voicing (as its chip and its loop play it, through progChord), the smooth voicing's window
  const voiced = (v, h) => { P.voicing.now = v; return data.progressions.map((pr) => pr.chords.map((_, i) => P.progChord(pr, i, h))); };
  const played = Object.fromEntries(layouts.map((l) => {
    shown = l;
    return [l, homes.map((h) => ({
      cards: qualities.map((q) => ({ q: q.q, chord: P.shapeChord(q, h), key: P.modeKey("major", h),
        also: P.alsoCalled(q.q, Theory.NAMES.major[h][h]) })),
      shapes: voiced("shapes", h), smooth: voiced("smooth", h),
      windows: data.progressions.map((pr) => P.progWindow(pr, h)) }))];
  }));
  P.voicing.now = "shapes";
  const modes = homes.map((h) => [...new Set(["major", ...data.progressions.map((p) => p.mode)])].map((m) => [m, P.modeKey(m, h)]));
  const all = (e) => [e, ...e.children.flatMap(all)];
  const corners = (s) => s.trim().split(/\s+/).map((c) => c.split(",").map(Number));
  function drawn(where, layout, shape, scale) {
    const svg = element("svg");
    P.drawShape(svg, layout, shape, 0, Theory.NAMES.major[0], scale);
    const els = all(svg).slice(1);
    return { where, layout, shape, scale: scale || null, width: +svg.attrs.width, viewBox: svg.attrs.viewBox.split(" ").map(Number),
      places: P.padsIn(P.shapeFrame(shape)), unit: shape.map((p) => P.at(p, 1)),
      hexes: els.filter((e) => e.tag === "polygon" && /\bpad\b/.test(e.attrs.class)).map((e) => ({ cls: e.attrs.class, pts: corners(e.attrs.points) })),
      tris: els.filter((e) => e.tag === "polygon" && e.attrs.class === "tri").map((e) => corners(e.attrs.points)),
      labels: els.filter((e) => e.tag === "text").map((e) => e.textContent),
      lines: els.filter((e) => e.tag === "line").map((e) => [[+e.attrs.x1, +e.attrs.y1], [+e.attrs.x2, +e.attrs.y2]]),
      paleUnit: P.padsIn(P.shapeFrame(shape)).filter((p) => !shape.some((s) => s[0] === p[0] && s[1] === p[1])).map((p) => P.at(p, 1)) };
  }
  const drawings = [];
  for (const q of qualities) for (const l of LAYOUTS) drawings.push(drawn("the map, " + (q.q || "major"), l, q[l]));
  for (const pr of data.progressions) for (const l of LAYOUTS) pr.pads[l].shapes.forEach((s, i) =>
    drawings.push(drawn(pr.name + ", chord " + (i + 1), l, s, 0.75)));
  const ranges = Object.fromEntries(data.settings.map((s) => [s.name, P.completeRange(s.name)]));
  const sweeps = Object.fromEntries(data.settings.map((s) => [s.name, P.modeSweep(s.name)]));
  process.stdout.write(JSON.stringify({ played, modes, drawings, ranges, sweeps, room: P.roomRows(), strips: P.stripRows(), bands: P.bandRows(), modeNames: P.MODES, names: Theory.NAMES.major,
    keyNames: Theory.NAMES, loads, keeps, refusedKeep, madeUp }));
});
"""
# docs/layouts.html's player of the seven modes (its pieces as above, then the player's, the figure's drawModes, the
# progressions' cards, stop, stopAll and the Home note menu's change), run with stand-ins for the document, sound (what
# it is handed, with the figure as it stands then) and a clock of its own (setTimeout's callbacks run when the clock is
# moved on to them, earliest first); drawHome redraws the figure only, light (a card's chips and pads) does nothing.
# On each home note, chosen from the menu: each mode's chip and the sweep's button played to the end; then a
# scene each: started, moved on, and the action whose effect is wanted (the same button again, another mode,
# stopAll, a progression's play button, the sweep's while that card plays, the menu, a tap on every pad of the board)
SWEEP_RUNNER = LAYOUTS_DOM + r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, data, shared, guide, low, shown } = JSON.parse(input);
  const Theory = require(shared.theory), G = require(guide);
  // the browser's storage refused: the page loads in its default voicing, the shapes
  Object.defineProperty(globalThis, "localStorage", { configurable: true, get() { throw new Error("storage refused"); } });
  const ids = {};
  const doc = { createElementNS: (ns, tag) => element(tag), createElement: element, body: { dataset: { gxLow: low } },
    getElementById: (id) => ids[id] = ids[id] || element("#" + id),
    querySelectorAll(sel) {   // "#id .class": the element's children of that class
      const [id, cls] = sel.split(" ");
      return doc.getElementById(id.slice(1)).children.filter((c) => c.className === cls.slice(1));
    } };
  let now = 0, last = 0;
  const timers = new Map(), cleared = [], heard = [];
  const setTimer = (f, ms) => { timers.set(++last, { at: now + ms, f }); return last; };
  const clearTimer = (id) => { if (timers.delete(id)) cleared.push(id); };
  function tick() {   // the next timer due: the clock moved on to it, its callback run
    let id = null;
    for (const [k, v] of timers) if (id === null || v.at < timers.get(id).at) id = k;
    if (id === null) return false;
    const { at, f } = timers.get(id);
    timers.delete(id);
    now = at;
    f();
    return true;
  }
  const ticks = (n) => { for (let i = 0; i < n && tick(); i++); };
  const settle = () => { for (let i = 0; i < 1000 && tick(); i++); };
  const chips = () => doc.querySelectorAll("#modes-chips .chip");
  const board = () => doc.getElementById("modes-board").children;
  function state() {   // the figure, the sweep's player and the first progression's card as they stand
    const pads = board().map((g) => (g.firstChild.attrs.class || "").split(" "));
    const marked = (cls) => pads.flatMap((c, n) => c.includes(cls) ? [n] : []);
    return { playing: marked("playing"), now: marked("now"),
      chips: chips().map((b) => b.classes.has("on")), pressed: chips().map((b) => b.attrs["aria-pressed"]),
      all: doc.getElementById("modes-all").textContent, timer: P.sweep.timer, pending: timers.size,
      card: P.cards[0].art.querySelector(".play").textContent, cardTimer: P.cards[0].timer, home: P.home(),
      voicing: P.voicing.now };
  }
  const sound = (chord, seconds, key, step) => heard.push({ t: now, name: chord.name, root: chord.root, pcs: chord.pcs,
    notes: chord.notes, seconds, key, step: step ? { ...step } : false, ...state() });
  const P = new Function("D", "LAYOUTS", "Theory", "GuideExquis", "document", "setTimeout", "clearTimeout", "sound", code +
    "\nfunction drawHome() { drawModes(); }\nfunction light() {}\n" +
    "return { NOTE, sweep, cards, stopAll, voicing, keepVoicing, home: () => home };")(
    data, ["exquis", "tonnetz"], Theory, { baseFor: G.baseFor, padLayout: () => shown }, doc, setTimer, clearTimer, sound);
  const menu = doc.getElementById("home-sel"), all = doc.getElementById("modes-all");
  const play = P.cards[0].art.querySelector(".play");
  const choose = (h) => { menu.value = String(h); menu.fire("change"); };
  // A scene: started, the clock moved on `steps` timers, then the action; what was heard before and after it, the
  // state right after it and once every timer has run, the sweep's timer before the action, the timers cleared
  function scene(start, steps, action) {
    heard.length = 0; cleared.length = 0;
    start(); ticks(steps);
    const timer = P.sweep.timer, cut = heard.length, t = now;
    action();
    const at = state();
    settle();
    return { before: heard.slice(0, cut), after: heard.slice(cut), at, end: { ...state(), t: now }, t, timer,
      cleared: [...cleared] };
  }
  const homes = [];
  for (let h = 0; h < 12; h++) {
    choose(h);
    const plays = [...Array(7).keys()].map((k) => scene(() => {}, 0, () => chips()[k].fire("click")));
    plays.push(scene(() => {}, 0, () => all.fire("click")));
    const stops = {
      "the same button again": scene(() => all.fire("click"), 2, () => all.fire("click")),
      "another mode's chip": scene(() => chips()[2].fire("click"), 2, () => chips()[5].fire("click")),
      "stopAll()": scene(() => all.fire("click"), 2, () => P.stopAll()),
      "a progression's card": scene(() => all.fire("click"), 2, () => play.fire("click")),
      "the sweep while a card plays": scene(() => play.fire("click"), 1, () => all.fire("click")),
      // the card's loop, two chords heard as shapes, then the switch to the smooth voicing
      "the switch while a card plays": scene(() => play.fire("click"), 1, () => P.keepVoicing("smooth")),
      "the Home note menu": scene(() => all.fire("click"), 2, () => choose((h + 1) % 12)),
    };
    P.keepVoicing("shapes");
    choose(h);
    const taps = scene(() => all.fire("click"), 2, () => board().forEach((g) => g.fire("click")));
    homes.push({ plays, stops, taps });
  }
  const keys = Object.fromEntries(data.progressions.map((p) => [p.mode, [...Array(12).keys()].map((h) => Theory.key(h, p.mode))]));
  process.stdout.write(JSON.stringify({ NOTE: P.NOTE, names: Theory.NAMES.major, keys, homes }));
});
"""
FUNCTION = r"^  function {}\(.*?^  \}}$"  # a function of a guide's main script, from its line to its closing brace


def guide_page(docs: Path, name: str) -> str:
    """A guide as the browser has it: the theory guide's shared stylesheet and script (THEORY_SHARED) in the place of
    the page's link to them, as scripts/build_guides.mjs puts them, so that a check reads each page whole."""
    text = (docs / name).read_text(encoding="utf-8")
    css, js = THEORY_SHARED
    if (docs / css).exists():
        text = text.replace(f'<link rel="stylesheet" href="{css}">', "<style>\n" + (docs / css).read_text(encoding="utf-8") + "</style>", 1)
    if (docs / js).exists():
        text = text.replace(f'<script src="{js}"></script>', "<script>\n" + (docs / js).read_text(encoding="utf-8") + "</script>", 1)
    return text


def theory_text(docs: Path) -> str:
    """The theory guide's pages, with their shared script, as one text: the functions of its figures are cut from it
    (each lives on the page that holds its figure, or in docs/theory_pages.js when several pages use it)."""
    return "\n".join(guide_page(docs, name) for name in THEORY if (docs / name).exists())
PAD_RULES = ("padNotes", "keyTriads")  # the component's, never copied into a guide
LOWEST, HIGHEST = 12, 83  # pad 0 from C0 to B5, the live page's menus


def panel_files(docs: Path) -> dict[str, str]:
    """The files a guide's panel is made of: the link and the host from hearsight/webui/ (beside the guides' copy when
    a copy of the tree holds them), guide_exquis.js and guide_sound.js from the guides' folder; and the music theory
    and helpers they load first (shared_files)."""
    webui = docs.parent / "hearsight" / "webui"
    if not (webui / "exquis_link.js").exists():
        webui = ROOT / "hearsight" / "webui"
    return {"link": str(webui / "exquis_link.js"), "panel": str(webui / "panel_host.js"),
            "guide": str(docs / "guide_exquis.js"), "sound": str(docs / "guide_sound.js"), "player": str(sound_player(docs)),
            **shared_files(docs)}


def shared_files(docs: Path) -> dict[str, str]:
    """The browser's music theory and small helpers (hearsight/webui/theory.js and util.js beside the guides' copy when
    a copy of the tree holds them, else the repository's), which docs/guide_theory.js loads before the pages' scripts."""
    webui = docs.parent / "hearsight" / "webui"
    webui = webui if (webui / "theory.js").exists() else ROOT / "hearsight" / "webui"
    return {"theory": str(webui / "theory.js"), "util": str(webui / "util.js"), "site": str(docs / "guide_site.js")}


def sound_player(docs: Path) -> Path:
    """The shared player the guides load (hearsight/webui/sound.js beside the guides' copy when a copy of the tree holds
    it, else the repository's)."""
    mine = docs.parent / "hearsight" / "webui" / "sound.js"
    return mine if mine.exists() else ROOT / "hearsight" / "webui" / "sound.js"


LIGHT_KEY = {"tonic": 0, "scale": [0, 2, 4, 5, 7, 9, 11], "names": None, "label": "C major"}  # the key the chords are in


def check_arp_pads(node: str, docs: Path) -> tuple[list[str], int]:
    """Problems with the pads following an arpeggio (ARP_PADS_RUNNER), and the number of checks made: the onsets strike
    gives are the notes the player starts, in its order, at its `ahead` plus their delays; the pads fill nothing at
    the strike (the chord's name and borders only), then, at each onset's time on the timers, the notes started so far,
    in the order played, the whole chord by its last; the stand-in Exquis gets each note's Note On at its onset, in
    that order; the next chord, or a stop, leaves no light of the one cut to come (no timer pending, nothing of it lit
    after); a block fills the whole chord at the strike, with no timer; notes starting together light together."""
    request = {"files": panel_files(docs), "chords": ARP_PAD_CHORDS, "key": LIGHT_KEY}
    done = subprocess.run([node, "-e", ARP_PADS_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the arpeggio on a guide's panel failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0

    def check(ok, text):
        nonlocal n
        n += 1
        if not ok:
            bad.append(text)

    cases, seen = got["cases"], got["seen"]
    ms = lambda at: round(at * 1000, 6)  # noqa: E731
    for name, chord in (("alone", ARP_PAD_CHORDS[0]), ("cut", ARP_PAD_CHORDS[1]), ("stop", ARP_PAD_CHORDS[3])):
        c = cases[name]
        order = [o["midi"] for o in c["onsets"]]
        played = [p for p in c["plays"] if "midi" in p][:len(chord)]
        check(order == [chord[0], *sorted(chord[1:])] and [p["midi"] for p in played] == order
              and all(abs(o["at"] - GUIDE_AHEAD - p["delay"]) < 1e-9 for o, p in zip(c["onsets"], played, strict=True))
              and all(b["at"] > a["at"] for a, b in zip(c["onsets"], c["onsets"][1:], strict=False)),
              f"{name}: onsets {c['onsets']} for the notes played {played}")
        mine = [v for v in seen if v["label"] == name]
        t0 = mine[0]["t"]
        want = [(0, [])] + [(ms(o["at"]), order[:i + 1]) for i, o in enumerate(c["onsets"])]
        lights = [(round(v["t"] - t0, 6), v["lit"]) for v in mine]
        if name == "alone":
            # and out when the notes end (an arpeggio's all at the chord's end)
            out_at = ms(max(o["at"] + o["seconds"] for o in c["onsets"]))
            check(lights == [*want, (out_at, [])], f"alone: the pads lit {lights}, not {want} then none at {out_at}")
            ons = [(round(float(s["step"].split("@")[1]) - t0, 6), s["msg"][1]) for s in got["sent"]
                   if s["step"].startswith("alone") and s["msg"][0] == 0x90 and s["msg"][2] > 0]
            check(ons == [(t, lit[-1]) for t, lit in want[1:]], f"alone: the Exquis got Note On (ms, note) {ons}, not {order} at the onsets")
        elif name == "cut":
            check(lights == want[:3], f"cut: before the next chord the pads lit {lights}, not {want[:3]}")
            after = [v["lit"] for v in seen if v["label"] == "next"]
            check(c["pending"] == 0 and after and all(set(lit) <= set(ARP_PAD_CHORDS[2]) for lit in after)
                  and after[-2] == [ARP_PAD_CHORDS[2][0], *sorted(ARP_PAD_CHORDS[2][1:])] and after[-1] == [],
                  f"cut: after the next chord the pads lit {after}, {c['pending']} timers pending")
        else:
            check(lights == want[:2] and c["pending"] == 0 and c["litAfter"] == [],
                  f"stop: the pads lit {lights}, {c['pending']} timers pending after the stop, {c['litAfter']} still lit")
    block = cases["block"]
    lights = [v["lit"] for v in seen if v["label"] == "block"]
    check(len({o["at"] for o in block["onsets"]}) == 1 and block["pending"] == 1   # its end
          and lights == [ARP_PAD_CHORDS[4], []] and all(p["delay"] == 0 for p in block["plays"] if "midi" in p),
          f"block: onsets {block['onsets']}, the pads lit {lights}, {block['pending']} timers pending")
    check(got["together"] == [{"at": 0.02, "notes": [48, 52]}, {"at": 0.1, "notes": [48, 52, 64]}] and got["single"] is None,
          f"lightSteps: {got['together']} for two notes together then one; {got['single']} for a note alone")
    return bad, n


def check_lights(node: str, docs: Path) -> tuple[list[str], int]:
    """Problems with the Exquis lights of a guide's panel (its link through Web MIDI), and the number of checks made."""
    request = {"files": panel_files(docs), "chords": LIGHT_CHORDS, "key": LIGHT_KEY}
    done = subprocess.run([node, "-e", LIGHTS_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"a guide's panel failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0

    def check(ok, text):
        nonlocal n
        n += 1
        if not ok:
            bad.append(text)

    check(got["asks"] == [{"sysex": False}], f"MIDI asked for {got['asks']}, not once with sysex false")
    for s in got["sent"]:
        m = s["msg"]
        check(len(m) == 3 and 0 <= m[1] < 128 and ((m[0] == 0x90 and m[2] == 127) or (m[0] == 0x80 and m[2] == 0)),
              f"{s['step']}: {m} is not Note On 0x90 velocity 127 or Note Off 0x80 velocity 0 (channel 1)")
    check(all(s["name"] == "Exquis" for s in got["sent"]), "a message went to the output that is not the Exquis")
    msgs: dict[str, list] = {}  # step -> its messages, in order
    for s in got["sent"]:
        msgs.setdefault(s["step"], []).append(s["msg"])
    state = {s["step"]: s["state"] for s in got["steps"]}
    for step in ("on, no Exquis", "chord, no Exquis"):
        check(not msgs.get(step) and state[step]["on"] and state[step]["out"] is None
              and "No Exquis" in state[step]["text"], f"{step}: sent {msgs.get(step)}, state {state[step]}")
    lit: set[int] = set()

    def apply(step):
        for status, pitch, _ in msgs.get(step, []):
            (lit.add if status == 0x90 else lit.discard)(pitch)

    # plugged in: all off, then the chord struck before (C); plugged again: the last chord struck before (F)
    for step, chord in (("plugged in", LIGHT_CHORDS[0]), ("plugged again", LIGHT_CHORDS[1])):
        offs = [p for status, p, _ in msgs.get(step, [])[:128] if status == 0x80]
        check(sorted(offs) == list(range(128)), f"{step}: not Note Off for all 128 notes first ({len(offs)} offs)")
        lit.clear()
        apply(step)
        check(lit == set(chord) and state[step]["out"] == "Exquis" and state[step]["lit"] == sorted(chord),
              f"{step}: lit {sorted(lit)} where the last chord struck is {chord}; state {state[step]}")
        if step != "plugged in":
            continue
        for i, ch in enumerate(LIGHT_CHORDS):
            before = set(lit)
            apply(f"chord {i}")
            again = [m for m in msgs.get(f"chord {i}", []) if (m[0] == 0x90 and m[1] in before) or (m[0] == 0x80 and m[1] in ch)]
            check(lit == set(ch) and state[f"chord {i}"]["lit"] == sorted(ch),
                  f"chord {i} {ch}: left on {sorted(lit)}, state {state[f'chord {i}']['lit']}")
            check(not again, f"chord {i} {ch}: sent again for notes it shares with the chord before: {again}")
        # a guide lights the chord struck only: a chord pointed at, and the pointer going, send nothing
        for step in ("pointed at", "pointer gone"):
            check(not msgs.get(step) and state[step]["lit"] == sorted(LIGHT_CHORDS[-1]),
                  f"{step}: sent {msgs.get(step)}, lit {state[step]['lit']}: a guide lights the chord struck only")
        check(not msgs.get("unplugged") and state["unplugged"]["out"] is None and state["unplugged"]["on"],
              f"unplugged: sent {msgs.get('unplugged')}, state {state['unplugged']}")
        check(not msgs.get("chord, unplugged"), f"a chord struck while unplugged sent {msgs.get('chord, unplugged')}")
    apply("off")
    check(not lit and not state["off"]["on"] and state["off"]["lit"] == [], f"switched off: {sorted(lit)} left on, state {state['off']}")
    check(not msgs.get("chord, off"), f"a chord struck while off sent {msgs.get('chord, off')}")
    check(got["migrated"] == {"on": True, "off": False, "new name first": False},
          f"a guide's lights kept under their earlier name (guideLights) come back {got['migrated']}")
    check(got["ready"] is None, "guide_sound.js's ready() with no audio does not give null")
    check(got["stored"].get("exquisLights") is False, f"the switch is not kept off: {got['stored']}")
    check(got["pure"] == [[0x80, 64, 0], [0x80, 67, 0], [0x90, 65, 127], [0x90, 69, 127]],
          f"lightMessages(C E G -> C F A) gives {got['pure']}")
    heard = got["heard"]
    check(len(heard) > 2 and not heard[0]["lights"]["on"] and heard[0]["lights"]["reachable"]
          and any(s["lights"]["asking"] for s in heard) and any(s["lights"]["on"] and s["lights"]["out"] == "Exquis" for s in heard)
          and heard[-1] == got["last"],
          f"onKeyboard: the listener heard {len(heard)} states (first {heard[:1]}, last {heard[-1:]}), not the state at once, "
          "the browser's question, the Exquis found, and the last state")
    return bad, n


def check_relay(node: str, docs: Path) -> tuple[list[str], int]:
    """Problems with the lights of a guide's panel through the app (stand-ins for its /api/lights), and the number
    of checks made."""
    request = {"files": panel_files(docs), "chords": LIGHT_CHORDS, "key": LIGHT_KEY}
    done = subprocess.run([node, "-e", RELAY_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"a guide's panel through the app failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0

    def check(ok, text):
        nonlocal n
        n += 1
        if not ok:
            bad.append(text)

    k = got["keyboard"]
    last, first = sorted(LIGHT_CHORDS[-1]), sorted(LIGHT_CHORDS[0])  # first: struck while off, lit when on again
    want: list[list[int]] = []
    for c in map(sorted, LIGHT_CHORDS):  # a chord struck again with the same notes posts nothing
        if c != (want[-1] if want else []):
            want.append(c)
    want = [[], *want, [], last, [], first, []]  # on (nothing struck yet), the chords, hidden, shown, off, on again, left
    check([p["notes"] for p in k["posts"]] == want,
          f"through the app, posted {[p['notes'] for p in k['posts']]} where the chords give {want}")
    check(all(p["keepalive"] and p["type"] == "application/json" for p in k["posts"]), "a post is not JSON with keepalive")
    chained = list(range(len(k["posts"]) - 1))  # all but the one on leaving, which goes at once
    check(all(k["posts"][i]["inflight"] == 0 for i in chained) and k["handled"][:len(chained)] == chained,
          f"the posts were not one at a time, in order: handled {k['handled']}, in flight then "
          f"{[p['inflight'] for p in k['posts']]}")
    check(not k["asks"] and k["gets"] >= 1, f"Web MIDI asked for {k['asks']} where the app has the keyboard")
    for step, lit, on in (("on", [], True), ("chords", last, True), ("same chord", last, True), ("hidden", [], True),
                          ("shown", last, True), ("off", [], False), ("chord, off", [], False), ("on again", first, True),
                          ("left", [], True)):
        s = next(s for s in k["steps"] if s["step"] == step)
        page = s["state"]
        check(s["lit"] == lit and page["on"] == on and (page["via"] == "relay") == on and not page["error"]
              and (step == "left" or page["lit"] == lit)
              and (not on or ("through the PC" in page["text"] and page["out"] == "Exquis 2")),
              f"through the app, {step}: the app has {s['lit']} lit, the page's state {page}")
    check(k["stored"].get("exquisLights") is True, f"the switch is not kept on: {k['stored']}")
    for name in ("no keyboard", "no app"):
        g = got[name]
        first = state_of(g, "on")
        check(not g["posts"] and g["asks"] == [{"sysex": False}] and first["via"] == "midi" and first["on"]
              and "No Exquis" in first["text"],
              f"{name}: posted {[p['notes'] for p in g['posts']]}, MIDI asked {g['asks']}, state {first}")
    for name, step in (("no midi", "on"), ("error", "on")):
        g = got[name]
        page = state_of(g, step)
        check(not page["on"] and page["error"] and page["error"] in page["text"] and not g["asks"]
              and g["stored"].get("exquisLights") is False,
              f"{name}: the switch is not off with the error said: {page}, MIDI asked {g['asks']}")
        check(state_of(g, "chords")["posts"] == page["posts"], f"{name}: a chord struck after the error posted")
    return bad, n


def state_of(run, step):
    """A step of a relay run: the page's state then, with the number of posts sent until then."""
    s = next(s for s in run["steps"] if s["step"] == step)
    return s["state"] | {"posts": s["posts"]}


def check_key(node: str, docs: Path) -> tuple[list[str], int]:
    """A guide's key reaching the keyboard's scale display through its panel (GuideExquis.hand): sent while "key on my
    Exquis" is on and a keyboard is chosen, nothing while it is off or None is chosen."""
    from page_test import ENTER, MASK_OFF, dev, device_degrees, key_of  # the live page's Developer Mode messages
    names = {"C major": (0, "major"), "D Dorian": (2, "Dorian"), "G major": (7, "major"), "A minor": (9, "minor")}
    keys = {}
    for name, (tonic, scale) in names.items():
        k = key_of(tonic, scale)
        keys[name] = {"tonic": k["tonic"], "scale": k["scale"], "names": k["names"], "label": k["key"]}
    request = {"files": panel_files(docs), "keys": keys}
    done = subprocess.run([node, "-e", KEY_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"a guide's panel (the key) failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    got = json.loads(done.stdout)

    def key(name):
        k = keys[name]
        return [dev(0x06, k["tonic"]), dev(0x08, *device_degrees(k["tonic"], k["scale"]))]

    want = {"a key, the switch off": ([], False), "switched on": (ENTER, True),
            "nothing answered, the wait over": (key("C major"), True), "another key": (key("D Dorian"), True),
            "a chord, no key": ([], True), "None chosen": ([MASK_OFF], True), "a key, None": ([], True),
            "automatic again": (ENTER, True), "the wait over again": (key("G major"), True),
            "switched off": ([MASK_OFF], False), "a key, off again": ([], False)}
    bad = []
    steps = {s["step"]: s for s in got["steps"]}
    for step, (sent, on) in want.items():
        s = steps.get(step)
        if s is None or s["sent"] != sent or s["on"] != on:
            bad.append(f"the key, {step}: sent {s and [bytes(m).hex(' ') for m in s['sent']]}, on {s and s['on']}; "
                       f"expected {[bytes(m).hex(' ') for m in sent]}, on {on}")
    if got["requests"] != [{"sysex": True}]:
        bad.append(f"the key: MIDI asked for {got['requests']}, not once with SysEx")
    return bad, len(want) + 1


def check_rule(node: str, docs: Path) -> tuple[list[str], int]:
    """exquis_lights.messages against ExquisLink.lightMessages on seeded pairs of note sets."""
    rng = random.Random(0)
    pairs = [([], []), ([60], [60]), ([], list(range(128))), (list(range(128)), [])]
    while len(pairs) < 400:
        a = rng.sample(range(128), rng.randint(0, 12))
        b = rng.sample(a, rng.randint(0, len(a))) + rng.sample(range(128), rng.randint(0, 8))
        pairs.append((a, b))
    done = subprocess.run([node, "-e", RULE_RUNNER], input=json.dumps({"path": panel_files(docs)["link"], "pairs": pairs}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"exquis_link.js failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    bad = [f"{a} -> {b}: the page sends {js}, the app {[list(m) for m in exquis_lights.messages(a, b)]}"
           for (a, b), js in zip(pairs, json.loads(done.stdout), strict=True)
           if js != [list(m) for m in exquis_lights.messages(a, b)]]
    return bad, len(pairs)


def check_size(node: str, docs: Path) -> tuple[list[str], int]:
    """GuideExquis's panel size rules: within the limits of its placement, the rest left out; what is stored."""
    wins = [{"w": w, "h": h, "clear": c} for w in (320, 375, 699, 700, 1000, 1399, 1400, 1500, 2560) for h in (500, 812, 1440)
            for c in (0, 311)]
    sizes = [None, {}, {"w": 10, "h": 10}, {"w": 100000, "h": 100000}, {"w": 500.6, "h": 400.4}, {"w": "500", "h": None},
             {"w": -5, "h": 300}, {"h": 450}, {"w": 450}, {"w": True, "h": [300]}]
    stored = [None, {}, "x", {"column": {"w": 600}, "card": {"w": 400, "h": 300}, "sheet": {"h": 250}},
              {"column": "x", "card": {"w": "400", "h": 300}, "other": 1}]
    request = {"path": str(docs / "guide_exquis.js"), "wins": wins, "sizes": sizes, "stored": stored}
    done = subprocess.run([node, "-e", SIZE_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"guide_exquis.js failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    got = json.loads(done.stdout)
    bad: list[str] = []
    dims = {"column": {"w"}, "card": {"w", "h"}, "sheet": {"h"}}
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    for c in got["out"]:
        win, place, lim, size, fit = c["win"], c["place"], c["limits"], c["size"], c["fit"]
        want = "column" if win["w"] >= 1400 else "card" if win["w"] >= 700 else "sheet"
        room = {"column": {"w": win["w"] - 480}, "card": {"w": win["w"] - 32, "h": win["h"] - win["clear"] - 32},
                "sheet": {"h": win["h"] - win["clear"] - 16}}[want]
        ok = place == want and set(lim) == dims[place] and all(lim[d][1] == max(lim[d][0], room[d]) for d in lim)
        for d in dims[place]:
            v = (size or {}).get(d)
            ok = ok and (fit.get(d) == round(min(lim[d][1], max(lim[d][0], v))) if number(v) else d not in fit)
        if not (ok and set(fit) <= dims[place]):
            bad.append(f"{place} in {win}: {size} -> {fit}, limits {lim}")
    for c in got["kept"]:
        s, place = c["stored"], c["place"]
        others = {p: {d: v for d, v in s[p].items() if d in ("w", "h") and number(v)}
                  for p in ("column", "card", "sheet") if p != place and isinstance(s, dict) and isinstance(s.get(p), dict)}
        others = {p: v for p, v in others.items() if v}
        if c["set"] != others | {place: {"w": 500, "h": 400}} or c["reset"] != others:
            bad.append(f"keptSizes({s}, {place}): {c['set']} / reset {c['reset']}, the others being {others}")
    return bad, len(got["out"]) + len(got["kept"])


def check_pages(node: str, docs: Path) -> tuple[list[str], int]:
    """Each guide loads the shared script and has no oscillator of its own; the keyboard's switches are the panel's
    only: GuideSound.controls builds none (in Node, a stand-in document), no guide has one of its own, guide_exquis.js
    builds the instrument panel with its link (the guides' options) and shows what it says, and no guide script talks
    to a keyboard (Web MIDI, the PC's lights)."""
    bad = []
    if not (docs / "guide_sound.js").exists():
        bad.append("docs/guide_sound.js is missing")
    for name in GUIDES:
        text = guide_page(docs, name)
        if '<script src="guide_theory.js"></script>\n<script src="guide_sound.js"></script>' not in text:
            bad.append(f"{name} does not load guide_theory.js, then guide_sound.js")
        if "createOscillator" in text:
            bad.append(f"{name} holds an oscillator of its own")
        if re.search(r"gs-lights|>Light my Exquis<|GuideSound\.lights\(", text, re.I):
            bad.append(f"{name} has a lights' switch of its own")
    # One copy of the sound: the soundfont files read, the decoding, the cache, the synth and the chain are the shared
    # player's (hearsight/webui/sound.js), never the guides' wiring's nor the live page's; both load it
    own = ("MIDI.Soundfont", "decodeAudioData", "caches.open", "createOscillator", "createDynamicsCompressor")
    live = docs.parent / "hearsight" / "webui" / "index.html"
    live = live if live.exists() else ROOT / "hearsight" / "webui" / "index.html"
    for path in (docs / "guide_sound.js", live):
        held = [w for w in own if w in path.read_text(encoding="utf-8")]
        if held:
            bad.append(f"{path.name} plays notes itself ({', '.join(held)}): only hearsight/webui/sound.js does")
    if not all(w in sound_player(docs).read_text(encoding="utf-8") for w in own):
        bad.append("hearsight/webui/sound.js does not hold the player (its parse, decoding, cache, synth, chain)")
    places = [re.search(r"const PLACES = (\[[^\]]*\]);", (docs / f).read_text(encoding="utf-8"))
              for f in ("guide_exquis.js", "guide_theory.js")]
    if not all(places) or len({p.group(1) for p in places}) != 1 or "const PLACES" in (docs / "guide_sound.js").read_text(encoding="utf-8"):
        bad.append("guide_theory.js does not load the modules from the places guide_exquis.js loads the panel from, or "
                   "guide_sound.js loads the player itself")
    theory = re.search(r"const SHARED = (\[[^\]]*\]);", (docs / "guide_theory.js").read_text(encoding="utf-8"))
    if not theory or json.loads(theory.group(1)) != ["util.js", "theory.js", "sound.js"]:
        bad.append("guide_theory.js does not load util.js, theory.js and sound.js")
    if "GuideTheory.ready" not in (docs / "guide_exquis.js").read_text(encoding="utf-8"):
        bad.append("guide_exquis.js builds the panel without waiting for the music theory (GuideTheory.ready)")
    if "GuideTheory.ready" not in (docs / "guide_sound.js").read_text(encoding="utf-8"):
        bad.append("guide_sound.js does not take the player from the guides' loader (GuideTheory.ready)")
    if ('import { SoundPlayer } from "./sound.js";' not in live.read_text(encoding="utf-8")
            or '<script src="sound.js">' in live.read_text(encoding="utf-8")):
        bad.append("the live page does not import sound.js in its module (or still loads it as a classic script)")
    for name in (*GUIDES, "guide_sound.js", "guide_exquis.js", THEORY_SHARED[1]):
        held = [w for w in ("requestMIDIAccess", "/api/lights", "0x7E") if w in (docs / name).read_text(encoding="utf-8")]
        if held:
            bad.append(f"{name} talks to the keyboard itself ({', '.join(held)}): only the panel's link does")
    request = {"path": str(docs / "guide_sound.js"), "stores": [s for s, _ in SOUND_STORES + CHORDS_STORES + TONNETZ_STORES]}
    done = subprocess.run([node, "-e", CONTROLS_RUNNER], input=json.dumps(request),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        bad.append(f"GuideSound.controls failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}")
    else:
        runs = json.loads(done.stdout)
        made = runs[0]
        if (made["tags"] != ["label", "select", "label", "select", "label", "select", "p"]
                or made["returned"] != ["chords", "select", "status", "tonnetz"]):
            bad.append(f"GuideSound.controls builds {made['tags']} and returns {made['returned']}: a button besides the "
                       "panel's, or not the Tonnetz, Chords and Sound menus and the status")
        for (store, want), run in zip(SOUND_STORES, runs[:len(SOUND_STORES)], strict=True):
            if run["shown"] != want:
                bad.append(f"the Sound menu shows {run['shown']} with {store or 'nothing'} stored, where it is {want}")
        n = len(SOUND_STORES) + len(CHORDS_STORES)
        for (store, want), run in zip(CHORDS_STORES, runs[len(SOUND_STORES):n], strict=True):
            if run["chords"] != want:
                bad.append(f"the Chords menu shows {run['chords']} with {store or 'nothing'} stored, where it is {want}")
        for (store, want), run in zip(TONNETZ_STORES, runs[n:], strict=True):
            if run["tonnetz"] != want or run["read"] != want:
                bad.append(f"the Tonnetz menu shows {run['tonnetz']} (read {run['read']}) with {store or 'nothing'} stored, "
                           f"where it is {want}")
        if made["firstTonnetz"] != "triads,sevenths,extensions,all":
            bad.append(f"the Tonnetz menu lists {made['firstTonnetz']}, not triads to all, smallest first")
        if made["firstChords"] != "block":
            bad.append(f"the Chords menu lists {made['firstChords']} first, not the default (block chords)")
        if made["first"] != "epiano":
            bad.append(f"the Sound menu lists {made['first']} first, not the default (the electric piano)")
    view = (docs / "guide_exquis.js").read_text(encoding="utf-8")
    for needed in ('createElement("instrument-panel")', "link: LINK", ".onKeyboard(", "relay: true", "darkWhenHidden: true",
                   "pointedLit: false"):
        if needed not in view:
            bad.append(f"guide_exquis.js does not build the panel with the guides' link ({needed} missing)")
    return bad, 1 + 3 * len(GUIDES) + 5 + 2 + 4 + len(SOUND_STORES) + len(CHORDS_STORES) + len(TONNETZ_STORES) + 3


def check_panel(node: str, docs: Path, cases, answer) -> tuple[list[str], int]:
    """What moves.html hands the on-screen Exquis for each chord, against moves.py; the two scripts in Node; the
    guides load guide_exquis.js and copy no pad rule. `cases`: [(key index, Python chords, where)], `answer` the
    page's for each; a minor form's card (`minor`) hands the relative minor's key: its tonic, the natural minor scale
    from it (scales.SCALES' minor), the same names, "A minor"."""
    bad: list[str] = []
    n = 0
    table = moves_table()["keys"]
    for (k, chords, where, minor), got in zip(cases, answer, strict=True):
        home = PitchClass(k)
        want_key = {"tonic": k, "scale": [int(up(home, i)) for i in scales.MAJOR_SCALE], "names": table[k]["names"],
                    "label": f"{moves.KEYS[k]} major"}
        if minor:
            tonic = up(home, moves.MINOR_HOME)
            want_key = {"tonic": int(tonic), "scale": [int(up(tonic, i)) for i in scales.SCALES[scales.MINOR][0]],
                        "names": table[k]["names"], "label": f"{table[k]['names'][tonic]} minor"}
        n += 1
        if got["key"] != want_key:
            bad.append(f"{where}: the key {got['key']} where moves.py gives {want_key}")
        for c, g in zip(chords, got["chords"], strict=True):
            n += 1
            pan, want = g["panel"], moves.notes(home, c)
            voiced = [g["bassMidi"], *(mid for mid, _, _ in g["voicing"])]
            if (pan["name"] != g["name"] or pan["root"] != int(up(home, c.root)) or set(pan["pcs"]) != want
                    or len(pan["pcs"]) != len(want) or pan["notes"] != voiced
                    or {m % len(moves.KEYS) for m in pan["notes"]} != want):
                bad.append(f"{where} {g['name']}: hands {pan} where moves.py gives the root {int(up(home, c.root))}, "
                           f"the notes {sorted(want)}, the voicing {voiced}")
    request = {"view": str(ROOT / "hearsight" / "webui" / "exquis_pads.js"), "guide": str(docs / "guide_exquis.js"),
               "bases": list(range(LOWEST, HIGHEST + 1)), "stores": [s for s, _ in PAD_LAYOUT_STORES],
               "scales": {name: [int(d) for d in steps] for name, (steps, _) in scales.SCALES.items()}}
    done = subprocess.run([node, "-e", PANEL_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    n += 1
    if done.returncode:
        return bad + [f"exquis_pads.js or guide_exquis.js failed in Node (code {done.returncode}): "
                      f"{done.stderr.strip()[-400:]}"], n
    got = json.loads(done.stdout)
    if (got["view"], got["show"]) != ("function", "function"):
        bad.append(f"exquisPads is a {got['view']}, GuideExquis.show a {got['show']}")
    n += 1
    if got["layouts"] != [want for _, want in PAD_LAYOUT_STORES]:
        bad.append(f"GuideExquis.padLayout gives {got['layouts']} with the stores {PAD_LAYOUT_STORES}: not the layout stored")
    for tonic, base, placed in got["placed"]:
        n += 1
        if placed != base_for(tonic, base):
            bad.append(f"baseFor({tonic}, {base}) = {placed}: not the highest tonic at or under that note, within C0 to B5")
    # The keyboard's key as a guide's chooser takes it: minor by its third (a minor 3rd, no major one), and the major
    # key of the same notes for a chooser of major keys only, its tonic a minor 3rd up
    for tonic, name, chosen in got["chosen"]:
        n += 1
        steps = scales.SCALES[name][0]
        minor = MINOR_THIRD in steps and MAJOR_THIRD not in steps
        want = {"tonic": tonic, "minor": minor, "major": int(up(PitchClass(tonic), MINOR_THIRD)) if minor else tonic}
        if chosen != want:
            bad.append(f"chooserKey({name} on {tonic}) = {chosen}, expected {want}")
    for name in GUIDES:
        text = guide_page(docs, name)
        n += 1
        if '<script src="guide_exquis.js"></script>' not in text:
            bad.append(f"{name} does not load guide_exquis.js")
        n += 1
        if "GuideExquis.onDeviceKey(" not in text:
            bad.append(f"{name} does not take the keyboard's own key (GuideExquis.onDeviceKey)")
        if any(rule in text for rule in PAD_RULES):
            bad.append(f"{name} holds its own copy of a pad rule ({', '.join(r for r in PAD_RULES if r in text)})")
    return bad, n


def check_theory_pads(node: str, docs: Path) -> tuple[list[str], int]:
    """The theory guide's sound and padKeys in Node: the chords of a figure with no key keep the key on the pads (so
    pad 0 does not move), the key menu changes it, a figure's own key is used; setKey puts the menu's key on the pads.
    A note alone (soundNote, the clocks of docs/notes.html) likewise, struck once at its one pitch from G3 up to F♯4,
    shown as a chord of that one note with the onsets it was struck at."""
    text = theory_text(docs)
    parts = {name: re.search(FUNCTION.format(name), text, re.M | re.S) for name in ("padKeys", "sound", "soundNote", "setKey")}
    if not all(parts.values()):
        return [f"the theory guide: no function {', '.join(n for n, m in parts.items() if not m)} in its main script"], 1
    loop = [(0, False), (5, False), (7, False), (9, True)]  # C F G Am, from the figure "Four chords, three loops"
    keyless = [["chord", r, m, None] for r, m in loop * 2]
    # (what is done, the key each chord must be shown in); keys [tonic, mode]
    runs = [
        [("nothing chosen yet", keyless, [0, "major"])],
        [("C major chosen", [["menu", [0, "major"]], *keyless], [0, "major"]),
         ("D major chosen", [["menu", [2, "major"]], *keyless], [2, "major"]),
         ("A minor chosen", [["menu", [9, "minor"]], *keyless], [9, "minor"]),
         ("a figure in F Dorian", [["chord", r, m, [5, "Dorian"]] for r, m in loop], [5, "Dorian"]),
         ("after it, no key", keyless, [5, "Dorian"])],
        [("A minor chosen, notes alone", [["menu", [9, "minor"]], *[["note", pc, None] for pc in range(12)]], [9, "minor"]),
         ("notes in a figure's own key", [["note", pc, [2, "major"]] for pc in (2, 6, 9)], [2, "major"])],
        [("notes before any key", [["note", pc, None] for pc in (4, 0)], [4, "major"])],
    ]
    helpers = re.search(r"const TONNETZ_BASS = .*?\n(?=\s*function sound\()", text, re.S)
    if not helpers:
        return ["the theory guide: no TONNETZ_BASS sounding helpers in its main script"], 1
    request = {"padKeys": parts["padKeys"].group(0), "helpers": helpers.group(0), "sound": parts["sound"].group(0), "soundNote": parts["soundNote"].group(0),
               "runs": [[s for _, steps, _ in run for s in steps] for run in runs]}
    done = subprocess.run([node, "-e", THEORY_RUNNER], input=json.dumps(request), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's sound and padKeys failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1
    bad: list[str] = []
    n = 0
    for run, shown in zip(runs, json.loads(done.stdout), strict=True):
        at = 0
        for what, steps, key in run:
            chords = [s for s in steps if s[0] in ("chord", "note")]
            got = shown[at:at + len(chords)]
            at += len(chords)
            n += 1
            names = [f"{key[1]}{key[0]}/{s[1]}{'m' if s[0] == 'chord' and s[2] else ''}" for s in chords]
            for s, g in zip(chords, got, strict=False):
                if s[0] != "note":
                    continue
                n += 1
                midi = 55 + (s[1] - 7) % 12
                if g["notes"] != [midi] or g["pcs"] != [s[1]] or g["onsets"] != [{"midi": midi, "at": 0.02}]:
                    bad.append(f"the theory guide, {what}: the note {s[1]} handed to the pads as notes {g['notes']}, pitch "
                               f"classes {g['pcs']}, onsets {g['onsets']}, where it is struck alone at MIDI {midi}")
            if [g["key"] for g in got] != [key] * len(chords) or [g["name"] for g in got] != names:
                bad.append(f"the theory guide, {what}: the pads are handed the keys {[g['key'] for g in got]} and the names "
                           f"{[g['name'] for g in got]}, where all are {key} and its names")
    n += 1
    if "GuideExquis.show(null, pads.set(playKey()));" not in parts["setKey"].group(0):
        bad.append("the theory guide: setKey does not put the key chosen on the pads (GuideExquis.show(null, pads.set(playKey())))")
    return bad, n


def check_cycle_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's figure "Cycles of two flips": its own cycleFigure (cut from the page and run in Node with
    theory.js) for each pair of flips from each of the 24 chords, against Python: the chords, the cycle of
    triads.cycle and its first chord again, each with the flip to the next (none on the last); the corners of the row,
    each triangle's three the notes of its chord (pitch.chord_notes); what each step says, the flip, the two chords,
    the notes kept (triads.held), the note that moves (triads.leaving) up or down by a half or a whole step, and the
    way back on the last; the notes the cycle uses from the home note up, their symmetric scale
    (scales.symmetric_named; none for all 12), the roots, how many cycles (triads.cycles). Its own cycleGrid on each:
    every side of every triangle one step of figure 2's Tonnetz, the step the distance between the side's two notes
    (up-right a major third, down-right a minor third, right a fifth). The figure drawn from it: the .tr triangles as
    buttons, in a layer under the names and the corners (a lit triangle raised hides neither), Play through playSeq
    once, its text under the figure from the data."""
    text = theory_text(docs)
    found = [re.search(FUNCTION.format(name), text, re.M | re.S) for name in ("cycleFigure", "cycleGrid")]
    if not all(found):
        return ["the theory guide: no function cycleFigure or cycleGrid in its main script"], 1, ""
    names = list(SHARP_NAMES)
    code = "\n".join(m.group(0) for m in found if m)
    done = subprocess.run([node, "-e", CYCLE_RUNNER], input=json.dumps({"code": code, "theory": shared_files(docs)["theory"],
                          "names": names}), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's cycleFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    at = 0
    label = lambda t: names[t.root] + ("" if t.major else "m")  # noqa: E731
    for x, y in triads.PAIRS:
        count = len(triads.cycles(x, y))
        for home in [triads.Triad(PitchClass(r), major) for r in range(12) for major in (True, False)]:
            f = got[at]
            at += 1
            where = f"the theory guide, cycleFigure {x}{y} from {label(home)}"
            loop = triads.cycle(x, y, home)
            chords = loop + [loop[0]]
            n += 1
            want = [{"root": int(t.root), "min": not t.major, "name": label(t), "flip": (x, y)[k % 2] if k < len(loop) else None}
                    for k, t in enumerate(chords)]
            if f["chords"] != want or f["flips"] != [x, y] or f["length"] != len(loop) or f["count"] != count:
                bad.append(f"{where}: the chords {[c['name'] for c in f['chords']]}, where triads.cycle gives "
                           f"{[c['name'] for c in want]}")
            n += 1
            corners = f["corners"]
            if len(corners) != len(chords) + 2 or any(set(corners[k:k + 3]) != set(triads.notes(t)) for k, t in enumerate(chords)):
                bad.append(f"{where}: the corners {corners} do not make the chords' triangles")
            # cycleGrid: each side of each triangle one step of figure 2's Tonnetz, [half edges across, rows up],
            # and the step the distance between its two notes: up-right a major third, down-right a minor third,
            # right (two half edges) a fifth, a major and a minor third
            n += 1
            steps = {(1, 1): (MAJOR_THIRD,), (1, -1): (MINOR_THIRD,), (2, 0): (MAJOR_THIRD, MINOR_THIRD)}
            grid = [tuple(g) for g in f["grid"]]
            for k in range(len(chords)):
                for i, j in ((k, k + 1), (k + 1, k + 2), (k, k + 2)):
                    if j >= len(grid):
                        bad.append(f"{where}: {len(grid)} corners placed for {len(corners)}")
                        break
                    if grid[j][0] < grid[i][0]:
                        i, j = j, i
                    step = (grid[j][0] - grid[i][0], grid[j][1] - grid[i][1])
                    note = PitchClass(corners[i])
                    for s in steps.get(step, ()):
                        note = up(note, s)
                    if step not in steps or note != corners[j]:
                        bad.append(f"{where}, triangle {k}: {names[corners[i]]} at {grid[i]} and {names[corners[j]]} at "
                                   f"{grid[j]} are not one step of the Tonnetz apart")
                        break
            for k in range(1, len(chords)):
                n += 1
                a, b = chords[k - 1], chords[k]
                mine, its = own_names(a, names), own_names(b, names)
                kept = " and ".join(mine[p] for p in triads.held(a, b))
                (frm,), (to,) = triads.leaving(a, b), triads.leaving(b, a)
                d = int(between(frm, to))
                way = f"up {'a half step' if d == 1 else 'a whole step'}" if d <= 6 else \
                    f"down {'a half step' if 12 - d == 1 else 'a whole step'}"
                said = f"{(x, y)[(k - 1) % 2]}: {label(a)} to {label(b)} keeps {kept}; {mine[frm]} moves {way} to {its[to]}."
                if k == len(loop):
                    said += f" Back to {label(b)}, after {len(loop)} chords."
                if f["say"][k] != said:
                    bad.append(f"{where}, step {k}: says {f['say'][k]!r}, where {said!r}")
            n += 1
            used = {p for t in loop for p in triads.notes(t)}
            notes = sorted(used, key=lambda p: between(home.root, p))
            roots = sorted({t.root for t in loop}, key=lambda p: between(home.root, p))
            if f["notes"] != notes or f["scale"] != scales.symmetric_named(home.root, used) or f["roots"] != roots:
                bad.append(f"{where}: the notes {f['notes']}, {f['scale']}, roots {f['roots']}, where {notes}, "
                           f"{scales.symmetric_named(home.root, used)}, {roots}")
    for line in ('<figure id="cy-fig">', '<svg id="cy-svg"', 'role="button" tabindex="0"', "sound(cyNow.chords[i], playKey())",
                 "playSeq(steps, false, (s) => cycleShow(s.i)", 'class="tr${c.min ? " min" : ""}"', "renderCycle();",
                 '<g class="cy-tris">${tris}</g><g class="cy-words">${words}</g><g class="cy-dots">${dots}</g>',
                 '<li><a href="#cycles">Cycles of two flips</a></li>', '<h3 id="cycles">Cycles of two flips</h3>'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{at} cycles"


# The theory guide's gollinFigure (sent as text, with GOLLIN_EYE and the sizes beside it) with theory.js: from each of
# the 12 notes, nothing chosen and then each of the 16 chords of the block, at the figure's first angles (turn, tilt),
# and nothing chosen straight on (turn and tilt 0)
GOLLIN_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, turn, tilt } = JSON.parse(input);
  const Theory = require(theory);
  const gollinFigure = new Function("Theory", code + "\nreturn gollinFigure;")(Theory);
  const out = [];
  for (let o = 0; o < Theory.N; o++) {
    const plain = gollinFigure(o, null, names, turn, tilt);
    out.push({ o, chosen: null, f: plain, flat: gollinFigure(o, null, names, 0, 0) });
    for (const x of plain.tets) out.push({ o, chosen: x.chord, f: gollinFigure(o, x.chord, names, turn, tilt) });
  }
  process.stdout.write(JSON.stringify(out));
});
"""


def check_gollin_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's figure of Gollin's sevenths in three dimensions (figure 3f): its own gollinFigure (cut from the
    page with GOLLIN_EYE and run in Node with theory.js) from each of the 12 notes, with nothing and each chord of the
    block chosen, against hearsight/shapes.py. The block: the 27 points' notes (gollin_note), the 16 tetrahedra up
    and down in its 8 cubes with their chords (gollin_chord), each tetrahedron's four notes its chord's notes, the 16
    chords different, two tetrahedra sharing at most two corners (an edge, never a face), and the same block (places
    and chords) whatever is chosen; straight on, each point where the perspective puts it. The lights: the chord
    chosen (none: the 7 on the home note), the 7 and ø7 of seventh_flips sharing three notes and those sharing two
    among the block's; the three-note flip first of seventh_flips, one note moving a whole step. The chain: from the
    chord chosen, inside the block, each chord once, the flips keeping three and two notes in turn (two first only
    where the three-note flip is outside the block), stopping only where the block holds no next flip. The words.
    The name tags, at the figure's first angles (GL_TURN, GL_TILT): one on each chord lit, none on the others; no two
    overlapping, none over a note's circle (each tag a box GL_TAG high, its width from its name at GL_CHAR a letter,
    and 2 px between), all inside the drawing's bounds, which are the same whatever is chosen."""
    text = theory_text(docs)
    found = re.search(FUNCTION.format("gollinFigure"), text, re.M | re.S)
    eye = re.search(r"^  const GOLLIN_EYE = ([\d.]+), GL_R = [\d.]+, GL_NOTE = ([\d.]+), GL_TAG = ([\d.]+), GL_CHAR = ([\d.]+);$", text, re.M)
    angles = re.search(r"^  const GL_TURN = (-?[\d.]+), GL_TILT = (-?[\d.]+);", text, re.M)
    if not found or not eye or not angles:
        return ["the theory guide: no function gollinFigure, GOLLIN_EYE with its sizes or GL_TURN in its main script"], 1, ""
    names = list(SHARP_NAMES)
    done = subprocess.run([node, "-e", GOLLIN_RUNNER], input=json.dumps({"code": eye.group(0) + "\n" + found.group(0),
                          "theory": shared_files(docs)["theory"], "names": names, "turn": float(angles.group(1)),
                          "tilt": float(angles.group(2))}), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's gollinFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    from hearsight import shapes  # noqa: PLC0415
    E, note_r, tag_h, char_w = (float(eye.group(k)) for k in (1, 2, 3, 4))
    bad: list[str] = []
    n = 0
    item = lambda c: [int(c.root), c.shape]  # noqa: E731
    chord = lambda c: shapes.Chord(PitchClass(c[0]), c[1])  # noqa: E731
    blocks: dict[int, list] = {}
    for case in got:
        o, f = PitchClass(case["o"]), case["f"]
        on = chord(case["chosen"]) if case["chosen"] else shapes.gollin_chord((0, 0, 0), False, o)
        where = f"the theory guide, gollinFigure from {names[o]} with {shapes.name(on)} chosen"
        n += 1
        # the block: its notes, tetrahedra and chords
        if len(f["points"]) != 27 or any(PitchClass(p["pc"]) != shapes.gollin_note(tuple(p["at"]), o) for p in f["points"]):
            bad.append(f"{where}: the 27 notes are not shapes.gollin_note's")
            continue
        notes_at = {tuple(p["at"]): PitchClass(p["pc"]) for p in f["points"]}
        wrong = ""
        for x in f["tets"]:
            i, j, k = x["corner"]
            want = ([(i + 1, j + 1, k), (i + 1, j, k + 1), (i, j + 1, k + 1), (i + 1, j + 1, k + 1)] if x["down"]
                    else [(i, j, k), (i + 1, j, k), (i, j + 1, k), (i, j, k + 1)])
            c = shapes.gollin_chord((i, j, k), x["down"], o)
            if [tuple(q) for q in x["corners"]] != want or x["chord"] != item(c) or x["name"] != shapes.name(c):
                wrong = f"the tetrahedron {x['id']} is {x['name']} on {x['corners']}, not {shapes.name(c)} on {want}"
            elif {notes_at[q] for q in want} != set(shapes.notes(c)):
                wrong = f"the notes of {x['id']} are not those of {shapes.name(c)}"
            if wrong:
                break
        sets = [{tuple(q) for q in x["corners"]} for x in f["tets"]]
        if not wrong and (len(f["tets"]) != 16 or len({tuple(x["chord"]) for x in f["tets"]}) != 16
                          or {(i, j, k) for x in f["tets"] for i, j, k in [x["corner"]]} != {(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)}):
            wrong = "not the 16 tetrahedra of the 8 cubes, each a different chord"
        if not wrong and any(len(a & b) > 2 for a, b in itertools.combinations(sets, 2)):
            wrong = "two tetrahedra share a face"
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        fixed = ([[p["at"], p["pc"], p["xy"], p["px"], p["z"]] for p in f["points"]],
                 [{k: v for k, v in x.items() if k != "role"} for x in f["tets"]], f["box"])
        if blocks.setdefault(int(o), fixed) != fixed:
            bad.append(f"{where}: the block differs from the one with another chord chosen (a tap moves the grid)")
        if "flat" in case:
            for p in case["flat"]["points"]:
                i, j, k = p["at"]
                x, y, z = i - 1, k - 1, j - 1
                if any(abs(a - b) > 1e-3 for a, b in zip(p["xy"], (x * E / (E - z), y * E / (E - z)), strict=True)):
                    bad.append(f"{where}: straight on, the point {p['at']} drawn at {p['xy']}, not where the perspective puts it")
                    break
        # the lights
        flips = shapes.seventh_flips(on) or []
        block = {shapes.Chord(PitchClass(x["chord"][0]), x["chord"][1]): x for x in f["tets"]}
        roles = {x["id"]: x["role"] for x in f["tets"]}
        want_roles = {x["id"]: "" for x in f["tets"]}
        want_roles[block[on]["id"]] = "on"
        for fl in flips:
            if fl.chord in block:
                want_roles[block[fl.chord]["id"]] = "three" if len(fl.kept) == 3 else "two"
        if f["chord"] != item(on) or roles != want_roles:
            bad.append(f"{where}: lit {sorted((r, i) for i, r in roles.items() if r)}, where shapes.seventh_flips lights "
                       f"{sorted((r, i) for i, r in want_roles.items() if r)}")
            continue
        by3 = flips[0]
        mv = by3.moves[0]
        if (len(by3.kept) != 3 or f["three"]["chord"] != item(by3.chord) or f["three"]["here"] != (by3.chord in block)
                or (f["three"]["move"]["from"], f["three"]["move"]["to"], f["three"]["move"]["steps"], f["three"]["move"]["up"]) != (int(mv.start), int(mv.to), 2, mv.up)):
            bad.append(f"{where}: the flip keeping three notes is {f['three']}, not {shapes.name(by3.chord)} with {mv}")
            continue
        # the chain
        n += 1
        ch = [chord(c["chord"]) for c in f["chain"]]
        kept = [len([x for x in shapes.notes(a) if x in shapes.notes(b)]) for a, b in itertools.pairwise(ch)]
        first = 3 if by3.chord in block else 2
        if (ch[0] != on or len(set(ch)) != len(ch) or any(c not in block for c in ch)
                or kept != [first if k % 2 == 0 else 5 - first for k in range(len(kept))]
                or [c["id"] for c in f["chain"]] != [block[c]["id"] for c in ch]):
            bad.append(f"{where}: the chain {[shapes.name(c) for c in ch]} keeps {kept} notes in turn")
        elif any(len(fl.kept) == (first if len(kept) % 2 == 0 else 5 - first) and fl.chord in block and fl.chord not in ch
                 for fl in shapes.seventh_flips(ch[-1]) or []):
            bad.append(f"{where}: the chain {[shapes.name(c) for c in ch]} stops where the block holds its next flip")
        # the name tags: one on each chord lit, apart from each other and from the notes, inside the bounds
        n += 1
        tags = f["tags"]
        bx, by, bw, bh = f["box"]
        if sorted(u["id"] for u in tags) != sorted(i for i, r in want_roles.items() if r) or tags[0]["id"] != block[on]["id"]:
            bad.append(f"{where}: name tags on {[u['id'] for u in tags]}, not on the chords lit (the chord chosen first)")
        for u in tags:
            x, y, w, h = u["box"]
            if h != tag_h or w < len(u["name"]) * char_w:
                bad.append(f"{where}: the tag {u['name']} is {w} by {h}, too small for its name")
            if not (bx <= x - w / 2 and x + w / 2 <= bx + bw and by <= y - h / 2 and y + h / 2 <= by + bh):
                bad.append(f"{where}: the tag {u['name']} at {u['box']} leaves the drawing {f['box']}")
            for p in f["points"]:
                px, py = p["px"]
                if math.hypot(max(abs(px - x) - w / 2, 0), max(abs(py - y) - h / 2, 0)) < note_r + 2:
                    bad.append(f"{where}: the tag {u['name']} at {u['box']} covers the note {names[p['pc']]} at {p['px']}")
        for u, v in itertools.combinations(tags, 2):
            (x1, y1, w1, h1), (x2, y2, w2, h2) = u["box"], v["box"]
            if abs(x1 - x2) < (w1 + w2) / 2 + 2 and abs(y1 - y2) < (h1 + h2) / 2 + 2:
                bad.append(f"{where}: the tags {u['name']} and {v['name']} overlap")
        # the words
        twos = [x["name"] for x in f["tets"] if want_roles[x["id"]] == "two"]
        listed = twos[0] if len(twos) == 1 else f"{', '.join(twos[:-1])} and {twos[-1]}"
        mine, its = (moves.tone_names(c.root, c.shape, names) for c in (on, by3.chord))
        goes = f"{mine[mv.start]} goes {'up' if mv.up else 'down'} a whole step to {its[mv.to]}"
        said = (f"{shapes.name(on)}: {shapes.name(by3.chord)} keeps three of its notes, {goes}"
                + ("." if by3.chord in block else "; it lies outside this block.")
                + f" Lit pale, the {len(twos)} chords of the block that keep two: {listed}.")
        if f["say"] != said:
            bad.append(f"{where}: says {f['say']!r}, where {said!r}")
    page = guide_page(docs, "chains.html")
    for line in ('<figure id="gl-fig">', 'id="gl-play"', 'id="gl-centre"', 'aria-live="polite"></p>', "f = gollinFigure(tonic, gl.chosen, names, gl.turn, gl.tilt);"):
        n += 1
        if line not in page:
            bad.append(f"docs/chains.html: no {line!r} (figure 3f's drawing, Play, Re-centre, words)")
    return bad, n, f"{len(got)} cases"


def check_tour_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's figure "Play all 24 chords once" (figure 3d): its own tourFigure, tourGrid and tourArrow (cut
    from the page with gridNote and noteMoves and run in Node with theory.js) for each of the five tours from each of the
    24 chords, against Python: the word (triads.TOURS) and its 24 flips (triads.tour_moves), the chords met
    (triads.tour) and the first again, a tour (triads.is_triad_tour); what each step says, the flip, the two chords,
    noteMoves' words (checked by the kind "moves"), the stretch it ends in one major key (triads.key_stretch) with its
    chords in that key's spelling and their numerals (theory.numeral), and home again on the last. tourGrid: the 24
    chords once each, every triangle the chord's own on the Tonnetz (its corners' notes by the grid's own steps), the
    same patch for every tour from one chord (a new tour moves no triangle), its first triangle the home chord.
    tourArrow: each step from the middle of its chord's triangle to the middle of the side holding the notes kept
    (triads.held), on to the next chord's, the two sides one when they touch on the patch and on its opposite edges,
    the same side of the torus, when not. The figure drawn from it: the triangles as buttons that play their chord
    alone, ◀ ▶ and Play through playSeq."""
    from hearsight import theory  # noqa: PLC0415
    from hearsight.pitch import TRIAD_QUALITY  # noqa: PLC0415
    text = theory_text(docs)
    parts = ("gridNote", "noteMoves", "tourFigure", "tourGrid", "tourArrow")
    found = [re.search(FUNCTION.format(f), text, re.M | re.S) for f in parts]
    if not all(found):
        return [f"the theory guide: no function {', '.join(f for f, m in zip(parts, found) if not m)} in its main script"], 1, ""
    names = list(SHARP_NAMES)
    done = subprocess.run([node, "-e", TOUR_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found if m),
                          "theory": shared_files(docs)["theory"], "names": names}), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's tourFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = at = 0
    label = lambda t: names[t.root] + ("" if t.major else "m")  # noqa: E731
    patches: dict[tuple[int, bool], list] = {}
    for name, word in triads.TOURS.items():
        for home in [triads.Triad(PitchClass(r), major) for r in range(12) for major in (True, False)]:
            f = got[at]
            at += 1
            where = f"the theory guide, tourFigure {name} from {label(home)}"
            loop = triads.tour(word, home) + [home]
            n += 1
            want = [{"root": int(t.root), "min": not t.major, "name": label(t)} for t in loop]
            if (f["word"] != list(word) or f["moves"] != triads.tour_moves(word) or f["chords"] != want
                    or not triads.is_triad_tour(word, home)):
                bad.append(f"{where}: the chords {[c['name'] for c in f['chords']]}, where triads.tour gives {[c['name'] for c in want]}")
                continue
            for i in range(len(loop)):
                n += 1
                stretch = triads.key_stretch(loop, i)
                if (f["stretches"][i] is None) != (stretch is None) or (stretch and f["stretches"][i] != [stretch[0], int(stretch[1])]):
                    bad.append(f"{where}, step {i}: the stretch {f['stretches'][i]}, where triads.key_stretch gives {stretch}")
                    break
                if i == 0:
                    said = f"{label(home)}: {', '.join(own_names(home, names)[p] for p in triads.notes(home))}, the home chord: the tour starts here."
                else:
                    said = f"{word[(i - 1) % len(word)]}: {label(loop[i - 1])} to {label(loop[i])} {f['words'][i - 1]}."
                    if stretch:
                        first, key = stretch
                        nums = [theory.numeral(t.root, TRIAD_QUALITY["maj" if t.major else "min"], key) for t in loop[first:i + 1]]
                        own = f["keyNames"][key]  # the key's own spelling, theory.js's NAMES (checked by theory_js_test.py)
                        said += f" {' '.join(own[t.root] + ('' if t.major else 'm') for t in loop[first:i + 1])}: {' '.join(nums)} in {own[key]} major."
                    if i == len(loop) - 1:
                        said += f" Home again: all {len(loop) - 1} chords once."
                if f["say"][i] != said:
                    bad.append(f"{where}, step {i}: says {f['say'][i]!r}, where {said!r}")
                    break
            # the patch: every chord once, on its own triangle, the same for every tour from this chord
            n += 1
            grid = f["grid"]
            notes_at = {tuple(p["at"]): PitchClass(p["pc"]) for p in grid["notes"]}
            origin = grid_note(home.root, (-1, -1)) if not home.major else home.root
            if any(grid_note(origin, a) != pc for a, pc in notes_at.items()):
                bad.append(f"{where}: the patch's notes are not where the grid's steps put them")
            tris = {triads.Triad(PitchClass(t["chord"][0]), t["chord"][1] == "maj"): t for t in grid["tris"]}
            if len(grid["tris"]) != len(triads.TRIADS) or set(tris) != set(triads.TRIADS):
                bad.append(f"{where}: the patch holds {len(grid['tris'])} triangles, not the 24 chords once each")
                continue
            for t, tri in tris.items():
                wrong = tonnetz_triangle(tri["corners"], lambda p: notes_at[tuple(p)], t) or ("" if tri["name"] == label(t) else f"named {tri['name']}")
                if wrong:
                    bad.append(f"{where}, the patch's {label(t)}: {wrong}")
                    break
            first_tri = grid["tris"][0 if home.major else 1]
            if triads.Triad(PitchClass(first_tri["chord"][0]), first_tri["chord"][1] == "maj") != home:
                bad.append(f"{where}: the patch does not start on the home chord")
            if patches.setdefault((int(home.root), home.major), grid) != grid:
                bad.append(f"{where}: the patch differs from another tour's from the same chord (a new tour moves the grid)")
            # the arrows: each from a triangle's middle to its side of the notes kept, on to the next triangle
            n += 1
            mid = lambda ps: [sum(p[d] for p in ps) / len(ps) for d in (0, 1)]  # noqa: E731
            for i, arrow in enumerate(f["arrows"]):
                a, b = loop[i], loop[i + 1]
                kept = set(triads.held(a, b))
                side_a = mid([p for p in tris[a]["corners"] if notes_at[tuple(p)] in kept])
                side_b = mid([p for p in tris[b]["corners"] if notes_at[tuple(p)] in kept])
                touch = sum(tuple(p) in {tuple(q) for q in tris[b]["corners"]} for p in tris[a]["corners"]) == 2
                wrong = ""
                if arrow["from"] != mid(tris[a]["corners"]) or arrow["to"] != mid(tris[b]["corners"]):
                    wrong = "does not join the two triangles' middles"
                elif arrow["out"] != side_a or arrow["in"] != side_b or len(kept) != 2:
                    wrong = "does not cross the side of the two notes kept"
                elif arrow["wraps"] == touch or (touch and side_a != side_b):
                    wrong = f"wraps {arrow['wraps']} where the triangles {'touch' if touch else 'do not touch'} on the patch"
                elif not touch and not any(side_a[d] != side_b[d] for d in (0, 1)):
                    wrong = "wraps onto the same side"
                if wrong:
                    bad.append(f"{where}, step {i + 1} ({label(a)} to {label(b)}): its arrow {wrong}")
                    break
    for line in ('<figure id="tr-fig">', '<svg id="tr-svg"', 'data-c="${k}" role="button" tabindex="0"', "sound(tr.now.chords[at], playKey())",
                 'sound({ root: +c[1], min: c[2] === "min" }, playKey())', 'id="tr-play" data-seq', "playSeq(steps, false, (s) => { tr.at = s.i; tr.playing = true; renderTour(); }",
                 '<li><a href="#tours">Play all 24 chords once</a></li>', '<h3 id="tours">Play all 24 chords once</h3>', "renderTour();",
                 '<span class="heard-mark">heard: the whole tour, fine</span>'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{at} tours"


def check_dance_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's figure of the ring of augmented triads: its own danceFigure (cut from the page and run in
    Node with theory.js) with no chord, each of the 28 chords of the Cube Dance, and every pair, against Python: the
    ring (triads.ring: each augmented triad and its P and L cycle, named "C+", "Cm"); the 48 lines, each pair of
    triads.neighbours once; the chords one half step from the chord clicked (triads.neighbours) and what it says (its
    notes, then those chords); after a second chord, the way (triads.path) and its half steps (triads.half_steps),
    said first; none for the same chord twice. The figure drawn from it: each chord a button that plays it, the way
    played through playSeq, the part and its contents entry."""
    text = theory_text(docs)
    found = re.search(FUNCTION.format("danceFigure"), text, re.M | re.S)
    if not found:
        return ["the theory guide: no function danceFigure in its main script"], 1, ""
    names = list(SHARP_NAMES)
    done = subprocess.run([node, "-e", DANCE_RUNNER], input=json.dumps({"code": found.group(0), "theory": shared_files(docs)["theory"],
                          "names": names}), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's danceFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0

    def kind(c):
        return "aug" if isinstance(c, triads.Augmented) else "maj" if c.major else "min"

    def root(c):
        return int(c.low) if isinstance(c, triads.Augmented) else int(c.root)

    def as_js(c):
        return [root(c), kind(c)]

    def label(c):
        return names[root(c)] + {"aug": "+", "min": "m", "maj": ""}[kind(c)]

    def key(c):
        return f"{root(c)}{kind(c)}"

    ring = [{"hub": {"chord": as_js(a), "name": label(a)}, "cycle": [{"chord": as_js(t), "name": label(t)} for t in c]}
            for a, c in triads.ring()]
    lines = [[key(a), key(b)] for i, a in enumerate(triads.DANCE) for b in triads.neighbours(a) if triads.DANCE.index(b) > i]
    cases = [(None, None)] + [(None, c) for c in triads.DANCE] + [(a, b) for a in triads.DANCE for b in triads.DANCE]
    if len(got) != len(cases):
        return [f"the theory guide's danceFigure gave {len(got)} answers for {len(cases)} cases"], 1, ""
    for f, (a, b) in zip(got, cases, strict=True):
        n += 1
        where = f"the theory guide, danceFigure from {label(a) if a else 'none'} to {label(b) if b else 'none'}"
        if f["ring"] != ring or f["lines"] != lines or len(lines) != 48:
            bad.append(f"{where}: the ring or the lines differ from triads.ring and neighbours")
        if b is None:
            if f["near"] or f["path"] or f["steps"] or f["say"]:
                bad.append(f"{where}: says {f['say']!r} with no chord")
            continue
        n += 1
        near = triads.neighbours(b)
        said = f"{label(b)}: {', '.join(own_names(b, names)[p] for p in triads.chord_of(b))}. One half step away: {', '.join(map(label, near))}."
        way, steps = ([], 0) if a is None or a == b else (triads.path(a, b), triads.half_steps(a, b))
        if way:
            said = (f"{label(a)} to {label(b)}: {steps} half step{'' if steps == 1 else 's'}, the fewest lines between them: "
                    f"{', '.join(map(label, way))}. " + said)
        if f["near"] != [key(c) for c in near] or f["say"] != said or f["steps"] != steps or \
                f["path"] != [{"chord": as_js(c), "name": label(c)} for c in way]:
            bad.append(f"{where}: says {f['say']!r}, where {said!r}")
    for line in ('<figure id="dc-fig">', '<svg id="dc-svg"', 'role="button" tabindex="0"', "sound(pageChord(c), playKey())",
                 "playSeq(steps, false, light,", "renderDance();", 'class="dc-wrap"', ".dc-wrap svg { display: block; width: 100%; min-width: 480px;",
                 '<li><a href="#hubs">The augmented triads between the cycles</a></li>',
                 '<h3 id="hubs">The augmented triads between the cycles</h3>'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(cases)} cases"


def check_towers(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's figures of the diminished seventh chords between the P and R cycles (2g and 2h): its own
    towerFigure, towerGrid, prismFigure and prismSolid, cut from the page with gridNote and run in Node with theory.js,
    against Python. The ring (triads.dim_ring), its 48 lines (triads.octa_neighbours, each pair once), the chords one line
    from the chord clicked and the words, the way between two (triads.octa_path) and its lines (triads.octa_steps). The
    grid: the 24 triads once, each triangle's corners its notes by the grid's own steps, its minor third on the line of
    its diminished seventh chord (triads.dim_region_of), the lines' notes their chord's, the last line the first again.
    The antiprism, for each chord with each chord of its P and R cycle at the top: the far chord (triads.far), the eight
    notes (triads.octatonic), the ten faces (triads.square_faces); flat, the top chord's square in the middle, each
    note's `across` a tritone on its own square and drawn through the centre from it, two notes of a square a quarter
    turn apart exactly when joined (triads.edge), the top chord's face at the top; the strip the same for every chord
    chosen with one top, its middle eight triangles the cycle once, each at its notes, the arrows two minor thirds along
    a line to the far chord's notes. As a solid: every edge (triads.edge) the same length, every note at distance 1 from
    the axis, each square level; the faces back to front, some in front, never more than six; the arrows to the notes
    across. The figures drawn from them: buttons, the way and the cycle played, the toggle, the drag."""
    text = theory_text(docs)
    parts = ("gridNote", "towerFigure", "towerGrid", "prismFigure", "prismSolid")
    found = [re.search(FUNCTION.format(name), text, re.M | re.S) for name in parts]
    found += [re.search(rf"^  const {c} = [\d.]+;$", text, re.M) for c in ("PRISM_HUB", "PRISM_Y", "POLE_EYE")]
    if not all(found):
        return [f"the theory guide: no function {', '.join(parts)} or no PRISM_HUB, PRISM_Y or POLE_EYE in its main script"], 1, ""
    names, dims = list(SHARP_NAMES), list(FLAT_NAMES)   # the diminished chords' own names (dimNames), told apart
    done = subprocess.run([node, "-e", TOWER_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found if m),
                          "theory": shared_files(docs)["theory"], "names": names, "dims": dims, "angles": SOLID_ANGLES}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's towerFigure, towerGrid, prismFigure or prismSolid failed in Node (code {done.returncode}): "
                f"{done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    dim = lambda c: isinstance(c, triads.Diminished)  # noqa: E731
    kind = lambda c: "dim7" if dim(c) else "maj" if c.major else "min"  # noqa: E731
    root = lambda c: int(c.low) if dim(c) else int(c.root)  # noqa: E731
    as_js = lambda c: [root(c), kind(c)]  # noqa: E731
    label = lambda c: (dims if dim(c) else names)[root(c)] + {"dim7": "°7", "min": "m", "maj": ""}[kind(c)]  # noqa: E731
    key = lambda c: f"{root(c)}{kind(c)}"  # noqa: E731
    # The ring
    ring = [{"hub": {"chord": as_js(d), "name": label(d)}, "cycle": [{"chord": as_js(t), "name": label(t)} for t in c]}
            for d, c in triads.dim_ring()]
    lines = [[key(a), key(b)] for i, a in enumerate(triads.OCTA) for b in triads.octa_neighbours(a) if triads.OCTA.index(b) > i]
    cases = [(None, None)] + [(None, c) for c in triads.OCTA] + [(a, b) for a in triads.OCTA for b in triads.OCTA]
    if len(got["ring"]) != len(cases):
        return [f"the theory guide's towerFigure gave {len(got['ring'])} answers for {len(cases)} cases"], 1, ""
    for f, (a, b) in zip(got["ring"], cases, strict=True):
        n += 1
        where = f"the theory guide, towerFigure from {label(a) if a else 'none'} to {label(b) if b else 'none'}"
        if f["ring"] != ring or f["lines"] != lines or len(lines) != 48:
            bad.append(f"{where}: the ring or the lines differ from triads.dim_ring and octa_neighbours")
        if b is None:
            if f["near"] or f["path"] or f["steps"] or f["say"]:
                bad.append(f"{where}: says {f['say']!r} with no chord")
            continue
        near = triads.octa_neighbours(b)
        own = moves.tone_names(PitchClass(root(b)), "dim7", [dims[x] if x == root(b) else v for x, v in enumerate(names)]) if dim(b) else own_names(b, names)
        said = f"{label(b)}: {', '.join(own[p] for p in triads.octa_notes(b))}. One line away: {', '.join(map(label, near))}."
        way, steps = ([], 0) if a is None or a == b else (triads.octa_path(a, b), triads.octa_steps(a, b))
        if way:
            said = (f"{label(a)} to {label(b)}: {steps} line{'' if steps == 1 else 's'}, the fewest between them: "
                    f"{', '.join(map(label, way))}. " + said)
        if f["near"] != [key(c) for c in near] or f["say"] != said or f["steps"] != steps or \
                f["path"] != [{"chord": as_js(c), "name": label(c)} for c in way]:
            bad.append(f"{where}: says {f['say']!r}, where {said!r}")
    # The grid
    n += 1
    g = got["grid"]
    at = {tuple(x["at"]): x for x in g["notes"]}
    tris = [(t["chord"][0], t["chord"][1] == "maj") for t in g["tris"]]
    if sorted(tris) != sorted((int(t.root), t.major) for t in triads.TRIADS):
        bad.append(f"the theory guide, towerGrid: the triangles {tris}, not the 24 triads once")
    for t in g["tris"]:
        n += 1
        tr = triads.Triad(PitchClass(t["chord"][0]), t["chord"][1] == "maj")
        pcs = [grid_note(0, c) for c in t["corners"]]
        d = triads.dim_region_of(tr)
        on_line = [p for p in pcs if p in triads.octa_notes(d)]
        if sorted(pcs) != sorted(triads.notes(tr)) or any(at.get(tuple(c), {}).get("pc") != p for c, p in zip(t["corners"], pcs, strict=True)) \
                or len(on_line) != 2 or t["name"] != label(tr):
            bad.append(f"the theory guide, towerGrid: {t['name']} at {t['corners']}, not its notes or not on its line")
    n += 1
    first = g["lines"][0]["chord"]
    for i, ln in enumerate(g["lines"]):
        (x0, y0), (x1, y1) = ln["ends"]
        steps = range(abs(x1 - x0) + 1)
        pcs = [grid_note(0, (x0 + k, y0 - k)) for k in steps]
        d = triads.diminished(pcs[0])
        if any(p not in triads.octa_notes(d) for p in pcs) or ln["chord"] != as_js(d) or ln["name"] != label(d) or ln["again"] != (i == len(g["lines"]) - 1) \
                or (ln["again"] and ln["chord"] != first):
            bad.append(f"the theory guide, towerGrid: the line {ln['name']} from {ln['ends'][0]} holds {[names[p] for p in pcs]}")
    # The antiprism, flat and on the Tonnetz
    cases2 = [(t, top) for t in triads.TRIADS for top in triads.cycle("P", "R", t)]
    if len(got["prism"]) != len(cases2):
        return bad + [f"the theory guide's prismFigure gave {len(got['prism'])} answers for {len(cases2)} cases"], n, ""
    strips: dict = {}
    for f, (t, top) in zip(got["prism"], cases2, strict=True):
        where = f"the theory guide, prismFigure of {label(t)} with {label(top)} at the top"
        n += 1
        far, eight = triads.far(t), triads.octatonic(t)
        if f["chord"]["name"] != label(t) or f["far"]["name"] != label(far) or [c["name"] for c in f["cycle"]] != [label(c) for c in triads.cycle("P", "R", t)]:
            bad.append(f"{where}: {f['chord']['name']} and {f['far']['name']}, where {label(t)} and {label(far)}")
            continue
        notes = {x["pc"]: x for x in f["flat"]["notes"]}
        hub = triads.dim_region_of(top)
        n += 1
        wrong = ""
        if sorted(notes) != [int(x) for x in eight]:
            wrong = f"the notes {sorted(notes)}"
        elif sorted((x["name"], sorted(x["corners"])) for x in f["flat"]["faces"]) != sorted((label(c), sorted(int(x) for x in triads.octa_notes(c))) for c in triads.square_faces(t)):
            wrong = f"the faces {[x['name'] for x in f['flat']['faces']]}"
        else:
            for x, p in notes.items():
                r = math.hypot(*p["at"])
                ang = math.atan2(p["at"][1], p["at"][0])
                q = notes[p["across"]]
                if p["across"] != (x + 6) % 12 or triads.diminished(PitchClass(x)) != triads.diminished(PitchClass(p["across"])):
                    wrong = f"{names[x]}'s note across is {names[p['across']]}"
                elif p["hub"] != (PitchClass(x) in triads.octa_notes(hub)) or abs(r - (0.46 if p["hub"] else 1)) > 2e-3:
                    wrong = f"{names[x]} at {p['at']}, not on its square's circle"
                elif abs(p["at"][0] + q["at"][0]) > 2e-3 or abs(p["at"][1] + q["at"][1]) > 2e-3:
                    wrong = f"{names[x]} at {p['at']} and the note across at {q['at']}, not through the centre"
                for y, o in notes.items():
                    if wrong or o["hub"] != p["hub"] or x == y:
                        continue
                    quarter = abs(abs((math.atan2(o["at"][1], o["at"][0]) - ang + math.pi) % (2 * math.pi) - math.pi) - math.pi / 2) < 1e-3
                    if quarter != triads.edge(PitchClass(x), PitchClass(y), t):
                        wrong = f"{names[x]} and {names[y]} a quarter turn apart: {quarter}, joined: {triads.edge(PitchClass(x), PitchClass(y), t)}"
                if wrong:
                    break
        top_face = [x for x in f["flat"]["faces"] if x["name"] == label(top)]
        if not wrong and top_face:
            mid = [sum(notes[c]["at"][d] for c in top_face[0]["corners"]) / 3 for d in (0, 1)]
            if not (abs(mid[0]) < 2e-3 and mid[1] > 0):
                wrong = f"the top chord's face at {mid}, not straight up"
        if not wrong and f["flat"]["axes"] != [{"from": int(x), "to": (int(x) + 6) % 12} for x in triads.notes(t)]:
            wrong = f"the arrows {f['flat']['axes']}"
        if wrong:
            bad.append(f"{where}: {wrong}")
        # the strip
        n += 1
        st = f["strip"]
        pos = {tuple(x["at"]): x for x in st["notes"]}
        mids = [x for x in st["tris"] if not x["again"]]
        roles = {x["role"] for x in mids} - {""}
        wrong = ""
        if sorted((x["root"], x["min"]) for x in mids) != sorted((int(c.root), not c.major) for c in triads.cycle("P", "R", t)):
            wrong = f"the middle triangles {[x['name'] for x in mids]}, not the cycle once"
        elif any(sorted(pos[tuple(c)]["pc"] for c in x["corners"]) != sorted(int(v) for v in triads.notes(triads.Triad(PitchClass(x["root"]), not x["min"])))
                 or sorted(grid_note(top.root, c) for c in x["corners"]) != sorted(pos[tuple(c)]["pc"] for c in x["corners"]) for x in st["tris"]):
            wrong = "a triangle's corners are not its notes"
        elif roles != {"on", "far"}:
            wrong = f"the roles {roles}"
        elif sorted((a["from"], a["to"]) for a in st["arrows"]) != sorted((int(x), (int(x) + 6) % 12) for x in triads.notes(t)) or \
                any(pos.get(tuple(a["at"][1]), {}).get("pc") != a["to"] or abs(a["at"][1][0] - a["at"][0][0]) != 2 or
                    a["at"][1][0] - a["at"][0][0] != a["at"][0][1] - a["at"][1][1] for a in st["arrows"]):
            wrong = f"the arrows {st['arrows']}, not two minor thirds along a line to the far chord"
        if wrong:
            bad.append(f"{where}: the strip: {wrong}")
        frame = json.dumps([st["notes"], st["lines"], [[x["corners"], x["name"], x["again"]] for x in st["tris"]]])
        if strips.setdefault(label(top), frame) != frame:
            bad.append(f"{where}: the strip moves with the chord chosen")
    # The solid
    eye = float(re.search(r"^  const POLE_EYE = ([\d.]+);$", text, re.M).group(1))
    cases3 = [(t, top, a) for t, top in cases2 for a in SOLID_ANGLES]
    if len(got["solid"]) != len(cases3):
        return bad + [f"the theory guide's prismSolid gave {len(got['solid'])} answers for {len(cases3)} cases"], n, ""
    for f, (t, top, (turn, tilt)) in zip(got["solid"], cases3, strict=True):
        where = f"the theory guide, prismSolid of {label(t)} with {label(top)} at the top, turned {turn:.2f}, tilted {tilt:.2f}"
        n += 1
        notes = {x["pc"]: x for x in f["notes"]}
        lengths = [math.dist(notes[x]["xyz"], notes[y]["xyz"]) for x in notes for y in notes if x < y and triads.edge(PitchClass(x), PitchClass(y), t)]
        ys = {round(x["xyz"][1], 3) for x in f["notes"]}
        wrong = ""
        if len(lengths) != 16 or max(lengths) - min(lengths) > 2e-3:
            wrong = f"{len(lengths)} edges, {min(lengths, default=0):.3f} to {max(lengths, default=0):.3f} long, not 16 of one length"
        elif any(abs(math.hypot(x["xyz"][0], x["xyz"][2]) - 1) > 2e-3 for x in f["notes"]) or len(ys) != 2:
            wrong = "the notes not on two level squares round the axis"
        elif any(math.hypot(*x["at"]) > 2 * eye / (eye - 1.6) for x in f["notes"]):
            wrong = "a note drawn outside the drawing"
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        zs = [(x["front"], x["z"]) for x in f["faces"]]
        fronts = [x["front"] for x in f["faces"]]
        if zs != sorted(zs) or not any(fronts) or sum(fronts) > 6 or len(f["faces"]) != 10:
            bad.append(f"{where}: the faces back to front {[(x['name'], x['z'], x['front']) for x in f['faces']]}")
        n += 1
        if f["axes"] != [{"from": int(x), "to": (int(x) + 6) % 12} for x in triads.notes(t)] or f["far"]["name"] != label(triads.far(t)):
            bad.append(f"{where}: the arrows {f['axes']}")
    for line in ('<figure id="tw-fig">', '<figure id="ap-fig">', '<svg id="tw-svg"', '<svg id="tw-grid"', '<svg id="ap-solid"',
                 '<svg id="ap-flat"', '<svg id="ap-strip"', "sound(octaChord(c), playKey())", "playSeq(steps, false, light,",
                 "playSeq(steps, false, (s) => prismLight(s.at),", "renderTower();", "renderPrism();",
                 '<li><a href="#dim7">The diminished seventh chords between the P and R cycles</a></li>',
                 '<h3 id="dim7">The diminished seventh chords between the P and R cycles</h3>',
                 "#ap-solid { touch-action: none;", 'href="proofs.html#proved-octatonic"'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(cases)} pairs, {len(cases2)} antiprisms, {len(cases3)} solids"


# The angles [turn, tilt] (radians) the solid of H's figure is checked at: the page's first view, head on (two notes
# seen end on, at the centre), a quarter turn, from below, from straight above and a few others
SOLID_ANGLES = [[-0.5, 0.35], [0, 0], [math.pi / 2, 0], [0.9, -0.7], [2.4, 1.2], [-2.0, 1.4], [0.3, math.pi / 2], [3.1, -1.4]]


def run_move_figures(node: str, docs: Path) -> tuple[str, dict | None, str]:
    """The theory guide's moveFigure, danceGrid, poleFigure and poleSolid, cut from the page with gridNote,
    noteMoves, POLE_HUB and POLE_EYE and run in Node with theory.js (MOVE_RUNNER): the page's text, their answers (None
    when they did not run) and why not."""
    text = theory_text(docs)
    parts = ("gridNote", "noteMoves", "moveFigure", "danceGrid", "poleFigure", "poleSolid")
    found = [re.search(FUNCTION.format(name), text, re.M | re.S) for name in parts]
    found += [re.search(r"^  const POLE_HUB = [\d.]+;$", text, re.M), re.search(r"^  const POLE_EYE = [\d.]+;$", text, re.M)]
    if not all(found):
        return text, None, f"the theory guide: no function {', '.join(parts)} or no POLE_HUB or POLE_EYE in its main script"
    done = subprocess.run([node, "-e", MOVE_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found if m),
                          "theory": shared_files(docs)["theory"], "names": list(SHARP_NAMES), "angles": SOLID_ANGLES}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return text, None, f"the theory guide's moveFigure, danceGrid, poleFigure or poleSolid failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"
    return text, json.loads(done.stdout), ""


# The three sides of a triangle of the Tonnetz as [half edges across, rows up], the left corner first: a fifth (two
# half edges right), a major third (up-right), a minor third (down-right)
GRID_SIDES = {(2, 0): (MAJOR_THIRD, MINOR_THIRD), (1, 1): (MAJOR_THIRD,), (1, -1): (MINOR_THIRD,)}


def grid_note(root: int, at) -> PitchClass:
    """The note at `at` of the Tonnetz drawn round a root at [0, 0], by its own steps: up-right a major third,
    down-right a minor third (the page reads it off the pads' layout instead)."""
    x, y = at
    return up(PitchClass(root), interval((x + y) // 2 * MAJOR_THIRD + (x - y) // 2 * MINOR_THIRD))


def tonnetz_triangle(corners, notes_at, chord: triads.Triad) -> str:
    """Why three corners are not `chord`'s triangle on the Tonnetz ("" when they are): each side one step of the grid,
    the corners' notes (notes_at) the chord's, a major chord pointing up with its root bottom-left, a minor chord
    pointing down with its root top-left."""
    pts = sorted(tuple(a) for a in corners)
    for i, j in ((0, 1), (1, 2), (0, 2)):
        if (pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]) not in GRID_SIDES:
            return f"the corners {pts} are not a triangle of the grid"
    if sorted(notes_at(p) for p in pts) != sorted(triads.notes(chord)):
        return f"the corners {pts} hold {[notes_at(p) for p in pts]}, not the notes of {triads.notes(chord)}"
    ups = sum(p[1] == min(q[1] for q in pts) for p in pts) == 2
    root = min((p for p in pts if p[1] == (min if ups else max)(q[1] for q in pts)))
    if ups != chord.major or notes_at(root) != chord.root:
        return f"the corners {pts} point {'up' if ups else 'down'} from {notes_at(root)}"
    return ""


def own_names(c, names: list[str]) -> list[str]:
    """`names` as the triad c (a Triad, an Augmented or a Diminished) writes its own notes, up from its root's name
    (moves.tone_names): E G♯ B for E, whatever the key calls G♯. What a sentence about a chord's notes must say."""
    if isinstance(c, triads.Triad):
        return moves.tone_names(c.root, "" if c.major else "m", names)
    return moves.tone_names(c.low, "aug" if isinstance(c, triads.Augmented) else "dim7", names)


def note_moves(t: triads.Triad, u: triads.Triad) -> list[dict]:
    """Each note of t that u drops (triads.leaving) paired with a note u brings, one each: the pairing that moves least in
    all, the first in itertools' order on a tie; how far each goes (the shorter way round) and whether up."""
    goes, comes = triads.leaving(t, u), triads.leaving(u, t)
    dist = lambda a, b: min(int(between(a, b)), int(between(b, a)))  # noqa: E731
    tos = min(itertools.permutations(comes), key=lambda o: sum(dist(p, q) for p, q in zip(goes, o, strict=True)))
    return [{"from": int(p), "to": int(q), "steps": dist(p, q), "up": int(between(p, q)) <= len(SHARP_NAMES) // 2}
            for p, q in zip(goes, tos, strict=True)]


def check_move_figure(run: tuple[str, dict | None, str]) -> tuple[list[str], int, str]:
    """The theory guide's figures of one move on the Tonnetz ("The three flips", "The augmented triads between the
    cycles"): its own moveFigure for P, L, R, S, N, H from each of the 24 chords, against Python: the chord it lands
    on (triads.FLIPS, MORE), the notes kept (triads.held) and what they were in the chord, each note that goes
    (triads.leaving) paired one to one with the notes that come, the pairing moving least (note_moves), how far and which way, the steps adding up to triads.half_steps;
    the chains (the flip itself; for S, N, H every word of three flips that triads.run takes to the same chord, two,
    triads.CHAINS' first), each chord of a chain the flip of the one before, each triangle on the grid with its notes at
    their places (by the grid's own steps: right a fifth, up-right a major third, down-right a minor third; the first
    chord's root at [0, 0], pointing up for a major chord), each next triangle sharing a side with the one before; the
    patch: every triangle a triangle of the grid with its chord, every note at its place, the chains' triangles among
    them; what it says. The figures drawn from it: two, the moves' buttons, each triangle a button that plays its chord,
    Play and Play the chain through playSeq."""
    text, got, why = run
    if got is None:
        return [why], 1, ""
    names = list(SHARP_NAMES)
    label = lambda t: names[t.root] + ("" if t.major else "m")  # noqa: E731
    js = lambda t: {"root": int(t.root), "min": not t.major, "name": label(t)}  # noqa: E731
    lst = lambda xs: "".join(xs) if len(xs) < 2 else ", ".join(xs[:-1]) + " and " + xs[-1]  # noqa: E731
    how = lambda s: "a half step" if s == 1 else "a whole step" if s == 2 else f"{s} half steps"  # noqa: E731
    roles = ("root", "third", "fifth")
    bad: list[str] = []
    n = 0
    cases = [(m, t) for m in "PLRSNH" for t in triads.TRIADS]
    if len(got["moves"]) != len(cases):
        return [f"the theory guide's moveFigure gave {len(got['moves'])} answers for {len(cases)} cases"], 1, ""
    for f, (m, t) in zip(got["moves"], cases, strict=True):
        where = f"the theory guide, moveFigure {m} from {label(t)}"
        u = (triads.FLIPS if m in triads.FLIPS else triads.MORE)[m](t)
        n += 1
        kept = triads.held(t, u)
        goes = note_moves(t, u)
        mine, its = own_names(t, names), own_names(u, names)
        if (f["from"], f["to"], f["kept"], f["moves"], f["total"]) != (js(t), js(u), [int(p) for p in kept], goes,
                                                                        triads.half_steps(t, u)):
            bad.append(f"{where}: lands on {f['to']['name']} keeping {f['kept']}, moving {f['moves']}, {f['total']} half "
                       f"steps, where {label(u)}, {kept}, {goes}, {triads.half_steps(t, u)}")
        n += 1
        if sum(g["steps"] for g in goes) != triads.half_steps(t, u):
            bad.append(f"{where}: the notes paired move {sum(g['steps'] for g in goes)} half steps in all, where "
                       f"triads.half_steps says {triads.half_steps(t, u)}")
        n += 1
        if m in triads.FLIPS:
            words = [[m]]
        else:
            words = [list(w) for w in itertools.product("PLR", repeat=3) if triads.run(w, t) == u]
            words.sort(key=lambda w: w != list(triads.CHAINS[m]))
            if len(words) != 2:
                bad.append(f"{where}: {len(words)} chains of three flips in Python, where the figure offers two")
        if [c["flips"] for c in f["chains"]] != words:
            bad.append(f"{where}: the chains {[c['flips'] for c in f['chains']]}, where {words}")
            continue
        notes_at = lambda p, t=t: grid_note(t.root, p)  # noqa: E731
        drawn = {tuple(sorted(tuple(a) for a in tri["corners"])) for tri in f["patch"]["tris"]}
        for c, w in zip(f["chains"], words, strict=True):
            n += 1
            chords = [t]
            for x in w:
                chords.append(triads.FLIPS[x](chords[-1]))
            if c["chords"] != [js(x) for x in chords] or len(c["tris"]) != len(chords):
                bad.append(f"{where}, chain {w}: the chords {[x['name'] for x in c['chords']]}, where {[label(x) for x in chords]}")
                continue
            first = {p["pc"]: tuple(p["at"]) for p in c["tris"][0]}
            third = triads.notes(t)[1]
            if first != {t.root: (0, 0), third: (1, 1 if t.major else -1), triads.notes(t)[2]: (2, 0)}:
                bad.append(f"{where}, chain {w}: the first triangle at {first}")
            for k, (tri, x) in enumerate(zip(c["tris"], chords, strict=True)):
                n += 1
                wrong = tonnetz_triangle([p["at"] for p in tri], notes_at, x) or \
                    next((f"{names[p['pc']]} drawn at {p['at']}" for p in tri if grid_note(t.root, p["at"]) != p["pc"]), "")
                if k and not wrong:
                    shared = {(p["pc"], tuple(p["at"])) for p in tri} & {(p["pc"], tuple(p["at"])) for p in c["tris"][k - 1]}
                    if len(shared) != 2:
                        wrong = f"shares {len(shared)} corners with the triangle before"
                if not wrong and tuple(sorted(tuple(p["at"]) for p in tri)) not in drawn:
                    wrong = "outside the patch drawn"
                if wrong:
                    bad.append(f"{where}, chain {w}, triangle {k} ({label(x)}): {wrong}")
                    break
            n += 1
            said = (f"As flips: {', '.join(w)} ({', '.join(map(label, chords))})." if len(w) > 1 else
                    f"One flip: the triangle turns over its side {lst([mine[p] for p in kept])}.")
            if c["say"] != said:
                bad.append(f"{where}, chain {w}: says {c['say']!r}, where {said!r}")
        n += 1
        for tri in f["patch"]["tris"]:
            x = triads.Triad(PitchClass(tri["root"]), not tri["min"])
            wrong = tonnetz_triangle(tri["corners"], notes_at, x) or ("" if tri["name"] == label(x) else f"named {tri['name']}")
            if wrong:
                bad.append(f"{where}, the patch's {label(x)}: {wrong}")
                break
        wrong_notes = [p for p in f["patch"]["notes"] if grid_note(t.root, p["at"]) != p["pc"]]
        if wrong_notes:
            bad.append(f"{where}: the patch's notes {wrong_notes[:3]} are not where the grid's steps put them")
        n += 1
        keeps = (f"keeps {lst([mine[p] for p in kept])}, {lst(['the ' + roles[triads.notes(t).index(p)] for p in kept])}"
                 if kept else "keeps no note")
        moved = [f"{mine[g['from']]} {'' if i else 'moves '}{'up' if g['up'] else 'down'} {how(g['steps'])} to {its[g['to']]}"
                 for i, g in enumerate(goes)]
        total = triads.half_steps(t, u)
        said = f"{m}: {label(t)} to {label(u)} {keeps}; {lst(moved)}: {total} half step{'' if total == 1 else 's'} in all."
        if f["say"] != said:
            bad.append(f"{where}: says {f['say']!r}, where {said!r}")
    for line in ('<figure class="mv-fig" id="mv-flips" data-moves="RLP">', '<figure class="mv-fig" id="mv-more" data-moves="SNH">',
                 'data-k="${k}" data-key="${key}" data-chord="${t.root}${t.min ? "m" : "M"}" role="button" tabindex="0"', "sound(t, playKey())",
                 "playSeq(steps, false, (s) => moveLight(m, s.at)", 'class="mv-play" data-label="Play the move" data-seq',
                 'class="mv-walk" data-label="Play the chain"', "for (const m of mvFigs) renderMove(m);",
                 '<g>${layer.join("")}</g><g class="mv-words">${words}</g><g class="mv-arrows">${arrows}</g><g class="mv-dots">${dots}</g>',
                 '<li><a href="#flips">One chord, three neighbours</a></li>', '<h2 id="flips">One chord, three neighbours</h2>', "`${keyLine(f)} ${"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    # Each move's button says the move it shows: its label starts with its letter
    buttons = re.findall(r'<button type="button" data-move="(\w)" aria-pressed="\w+">([^<]*)</button>', text)
    n += 1
    if sorted(b[0] for b in buttons) != sorted("PLRSNH") or any(not label.startswith(m + ",") for m, label in buttons):
        bad.append(f"the theory guide: the buttons of the moves {buttons}, where one for each of P, L, R, S, N, H, named by it")
    return bad, n, f"{len(cases)} moves"


def check_pole_figure(run: tuple[str, dict | None, str]) -> tuple[list[str], int, str]:
    """The theory guide's figure of H, the far side of the cycle: its own poleFigure for each of the 24 chords with each
    chord of its P and L cycle at the top, against Python. The octahedron: the chord and triads.H's, the six notes of
    triads.hexatonic, each one's opposite (triads.opposite), the eight faces of triads.faces with their notes as
    corners, their roles and half steps (triads.half_steps); drawn, every note opposite its own through the centre,
    two notes on one line through the centre exactly when they are not joined (triads.joined), the hub's notes inside,
    the top chord's face on the vertical above the centre; an arrow from each note of the chord to its opposite. The
    strip, placed by the top chord (its root at [0, 0]): each triangle a triangle of the grid with its chord's notes at
    their places (by the grid's own steps), the cycle's six once in the middle and again pale, the chord and its H lit
    on their middle triangles only; the two lines up-right, each one step of a major third after another, holding
    the faces' two augmented triads; the notes, each at its place; an arrow from each note of the chord, on a corner
    of its lit triangle, two rows straight up or down (a half step) to its opposite on a corner of H's triangle; and
    the strip (triangles, lines, notes) the same for every chord chosen with one top, only the arrows moving. What it says, and the figure drawn from it: buttons, Play through playSeq, the part and its contents
    entry."""
    text, got, why = run
    if got is None:
        return [why], 1, ""
    names = list(SHARP_NAMES)
    label = lambda c: names[c.low] + "+" if isinstance(c, triads.Augmented) else names[c.root] + ("" if c.major else "m")  # noqa: E731
    js = lambda c: ({"root": int(c.low), "min": False, "aug": True, "name": label(c)} if isinstance(c, triads.Augmented)  # noqa: E731
                    else {"root": int(c.root), "min": not c.major, "aug": False, "name": label(c)})
    lst = lambda xs: "".join(xs) if len(xs) < 2 else ", ".join(xs[:-1]) + " and " + xs[-1]  # noqa: E731
    cases = [(t, top) for t in triads.TRIADS for top in triads.cycle("P", "L", t)]
    if len(got["pole"]) != len(cases):
        return [f"the theory guide's poleFigure gave {len(got['pole'])} answers for {len(cases)} cases"], 1, ""
    bad: list[str] = []
    n = 0
    for f, (t, top) in zip(got["pole"], cases, strict=True):
        where = f"the theory guide, poleFigure of {label(t)} with {label(top)} at the top"
        h, six, faces = triads.H(t), triads.hexatonic(t), triads.faces(t)
        n += 1
        if (f["chord"], f["pole"]) != (js(t), js(h)):
            bad.append(f"{where}: {f['chord']['name']} to {f['pole']['name']}, where {label(t)} to {label(h)}")
            continue
        n += 1
        notes = {p["pc"]: p for p in f["oct"]["notes"]}
        if sorted(notes) != [int(x) for x in six] or any(p["opposite"] != triads.opposite(PitchClass(p["pc"]), t) for p in notes.values()):
            bad.append(f"{where}: the notes {[(names[p['pc']], names[p['opposite']]) for p in f['oct']['notes']]}, where "
                       f"{[(names[x], names[triads.opposite(x, t)]) for x in six]}")
            continue
        n += 1
        hub = next(a for a in faces if isinstance(a, triads.Augmented) and
                   any(isinstance(c, triads.Triad) and c.major and len(set(triads.chord_of(c)) & set(triads.chord_of(a))) == 2 for c in faces))
        rim = next(a for a in faces if isinstance(a, triads.Augmented) and a != hub)
        role = lambda c, hub=hub, rim=rim, h=h, t=t: "on" if c == t else "pole" if c == h else "hub" if c == hub else "rim" if c == rim else ""  # noqa: E731
        want = [{**js(c), "corners": [int(x) for x in triads.chord_of(c)], "role": role(c), "steps": triads.half_steps(t, c)}
                for c in faces]
        if f["oct"]["faces"] != want:
            bad.append(f"{where}: the faces {[(x['name'], x['role'], x['steps']) for x in f['oct']['faces']]}, where "
                       f"{[(x['name'], x['role'], x['steps']) for x in want]}")
        n += 1
        if f["oct"]["axes"] != [{"from": int(x), "to": int(triads.opposite(x, t))} for x in triads.notes(t)]:
            bad.append(f"{where}: the arrows {f['oct']['axes']}, where from each note of {label(t)} to its opposite")
        # Drawn: opposites through the centre, the hub inside, the top chord's face straight above the centre
        n += 1
        at = {pc: p["at"] for pc, p in notes.items()}
        through = lambda a, b: abs(a[0] * b[1] - a[1] * b[0]) < 1e-3 and a[0] * b[0] + a[1] * b[1] < 0  # noqa: E731
        wrong = next((f"{names[x]} and {names[y]} {'joined' if triads.joined(PitchClass(x), PitchClass(y), t) else 'not joined'} "
                      f"at {at[x]} and {at[y]}" for x in at for y in at
                      if x < y and through(at[x], at[y]) == triads.joined(PitchClass(x), PitchClass(y), t)), "")
        inside = {int(x) for x in triads.chord_of(hub)}
        if not wrong:
            wrong = next((f"{names[x]} at {at[x]}, {'in' if x in inside else 'out of'} the hub" for x in at
                          if (math.hypot(*at[x]) < 0.99) != (x in inside)), "")
        mid = [sum(at[x][d] for x in triads.notes(top)) / 3 for d in (0, 1)]
        if not wrong and (abs(mid[0]) > 1e-3 or mid[1] <= 0):
            wrong = f"{label(top)}'s face centred at {mid}, not straight above the centre"
        if wrong:
            bad.append(f"{where}: {wrong}")
        # The strip
        strip = f["strip"]
        notes_at = lambda p, top=top: grid_note(top.root, p)  # noqa: E731
        n += 1
        tris = [(triads.Triad(PitchClass(x["root"]), not x["min"]), x) for x in strip["tris"]]
        wrong = next((f"{label(c)}: {w}" for c, x in tris if (w := tonnetz_triangle(x["corners"], notes_at, c) or
                                                           ("" if x["name"] == label(c) else f"named {x['name']}"))), "")
        once = sorted((int(c.root), c.major) for c, x in tris if not x["again"])
        six = sorted((int(c.root), c.major) for c in triads.cycle("P", "L", t))
        if not wrong and (once != six or sorted((int(c.root), c.major) for c, x in tris if x["again"]) != six):
            wrong = f"the triangles {[(label(c), x['again']) for c, x in tris]}, where the cycle's six once and six again"
        middle = [x["corners"] for _, x in tris if not x["again"]]
        if not wrong and notes_at((0, 0)) != top.root:
            wrong = f"{names[notes_at((0, 0))]} at [0, 0], where {label(top)}'s root"
        if not wrong and any(min(a[1] for a in cs) < -3 or max(a[1] for a in cs) > 3 for cs in middle):
            wrong = "a middle triangle too near the edge for its arrows"
        lit = [(c, x["role"]) for c, x in tris if x["role"]]
        if not wrong and (sorted(lit, key=lambda v: v[1]) != [(t, "on"), (h, "pole")] or
                          any(x["again"] for _, x in tris if x["role"])):
            wrong = f"lit {[(label(c), r) for c, r in lit]}, where {label(t)} on and {label(h)} its H, on the middle six"
        if wrong:
            bad.append(f"{where}, the strip: {wrong}")
        n += 1
        augs = [c for c in faces if isinstance(c, triads.Augmented)]
        for line in strip["lines"]:
            (x0, y0), (x1, y1) = line["ends"]
            steps = [(x0 + k, y0 + k) for k in range(x1 - x0 + 1)]
            a = next((c for c in augs if c.low == line["root"]), None)
            if x1 - x0 != y1 - y0 or a is None or line["name"] != label(a) or \
                    any(notes_at(p) not in triads.chord_of(a) for p in steps):
                bad.append(f"{where}, the strip: the line {line['name']} from {line['ends'][0]} to {line['ends'][1]}, where "
                           f"up-right along one of {[label(c) for c in augs]}")
        if sorted(x["root"] for x in strip["lines"]) != sorted(int(c.low) for c in augs):
            bad.append(f"{where}, the strip: the lines {[x['name'] for x in strip['lines']]}, where {[label(c) for c in augs]}")
        n += 1
        corners = {tuple(a) for _, x in tris for a in x["corners"]}
        if [p for p in strip["notes"] if notes_at(p["at"]) != p["pc"]] or {tuple(p["at"]) for p in strip["notes"]} != corners \
                or len(strip["notes"]) != len(corners):
            bad.append(f"{where}, the strip: the notes drawn {[(names[p['pc']], p['at']) for p in strip['notes']]} are not the "
                       "corners' at their places")
        n += 1
        own = triads.notes(t)
        on = next((x["corners"] for c, x in tris if x["role"] == "on"), [])
        places = {notes_at(a): tuple(a) for a in on}
        lands = {tuple(a) for c, x in tris if c == h for a in x["corners"]}
        for a in strip["arrows"]:
            p, q = map(tuple, a["at"])
            x, y = PitchClass(a["from"]), triads.opposite(PitchClass(a["from"]), t)
            if a["from"] not in own or a["to"] != y or places.get(x) != p or q != (p[0], p[1] + (2 if a["up"] else -2)) or \
                    a["up"] != (between(x, y) == interval(1)) or notes_at(q) != y or q not in lands:
                bad.append(f"{where}, the strip: the arrow {names[a['from']]} {p} to {names[a['to']]} {q}, where two rows "
                           f"straight {'up' if between(x, y) == interval(1) else 'down'} to {names[y]} on {label(h)}")
        if sorted(a["from"] for a in strip["arrows"]) != sorted(int(x) for x in own):
            bad.append(f"{where}, the strip: arrows from {[names[a['from']] for a in strip['arrows']]}, where from each note of {label(t)}")
        n += 1
        goes = note_moves(t, h)
        mine, its = own_names(t, names), own_names(h, names)
        part = lambda vs, one, two: (f"{lst([mine[v['from']] for v in vs])} {two if len(vs) > 1 else one} a half step to "  # noqa: E731
                                     f"{lst([its[v['to']] for v in vs])}")
        said = (f"H: {label(t)} to {label(h)} keeps no note; {part([g for g in goes if not g['up']], 'falls', 'fall')}, "
                f"{part([g for g in goes if g['up']], 'rises', 'rise')}. Together the two chords are the six notes of this cycle.")
        if f["say"] != said:
            bad.append(f"{where}: says {f['say']!r}, where {said!r}")
    # The strip stays put: with one top, the same triangles, lines and notes for every chord of its cycle chosen; only
    # what is lit and the arrows change
    drawn: dict[tuple[int, bool], dict[str, list[str]]] = {}
    for f, (t, top) in zip(got["pole"], cases, strict=True):
        s = f["strip"]
        key = json.dumps([[{k: v for k, v in x.items() if k != "role"} for x in s["tris"]], s["lines"], s["notes"]], sort_keys=True)
        drawn.setdefault((int(top.root), top.major), {}).setdefault(key, []).append(label(t))
    for (r, major), ways in drawn.items():
        n += 1
        if len(ways) != 1:
            bad.append(f"the theory guide, poleFigure with {label(triads.Triad(PitchClass(r), major))} at the top: the strip moves with "
                       f"the chord chosen, {len(ways)} different strips ({list(ways.values())})")
    for line in ('<figure id="hp-fig">', '<svg id="hp-oct"', '<svg id="hp-strip"', 'data-c="${id(fc)}" role="button" tabindex="0"',
                 'data-c="${id(t)}" ` +\n        `role="button" tabindex="0"', "sound(hp.chosen, playKey());",
                 "playSeq(steps, false, (s) => poleLight(s.at)", '<button type="button" id="hp-play" data-seq data-label="Play">Play</button>',
                 "extra.pole = true;", "const top = moveStart(hp), f = poleFigure(hp.chosen || top, top, names);",
                 "renderPole();\n  renderCycle();", '<li><a href="#pole">H, the far side of the cycle</a></li>',
                 '<h3 id="pole">H, the far side of the cycle</h3>', '<strong class="fig-n">Figure 2e</strong>'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(triads.TRIADS)} chords, {len(cases)} with a top"


# The theory guide's torusFigure (sent as text with TORUS_EYE, TORUS_W and TORUS_CUT) with theory.js: from each of the
# 12 home chords, the home chord chosen and its R, each pair of flips, at the glues and angles of TORUS_CASES
TORUS_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, cases } = JSON.parse(input);
  const Theory = require(theory);
  const torusFigure = new Function("Theory", code + "\nreturn torusFigure;")(Theory);
  const out = cases.map(([home, chosen, pair, turn, tilt, glue]) => {
    const f = torusFigure(home, chosen, pair, names, turn, tilt, glue);
    return { ...f, items: f.items.map((it) => ({ type: it.type, z: it.z })), facets: f.items.filter((it) => it.type === "facet").length };
  });
  process.stdout.write(JSON.stringify(out));
});
"""
TORUS_VIEWS = [(-0.8, 0.6, 1), (0.3, -0.4, 1), (2.0, 1.4, 1), (-0.8, 0.6, 0), (0.5, 0.2, 0.5), (1.0, 1.0, 0.8)]


def check_torus_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's torus (figure 3b): its own torusFigure, cut from the page and run in Node with theory.js, from
    each of the 12 major home chords with the home chord and its R chosen, each pair of flips, at TORUS_VIEWS, against
    Python. The 24 triads once, each on its square: its corners the places of its notes (triads.torus_note from the home
    root's triads.torus_position, a major triangle (a, b), (a + 1, b), (a + 1, b - 1), a minor one (a, b), (a, b - 1),
    (a + 1, b - 1), the corner (a, b) its root: triads.torus_cell); the chord chosen "on" and the rest of its
    triads.cycle "cycle", no other; each side one step (a major third along a, a minor third along b, a fifth on the
    diagonal), bold exactly the pair's circles (P and L: along a, the augmented triads; P and R: along b, the diminished
    sevenths; L and R: the fifths); 20 notes flat, 12 glued, each the note of its place; flat, the notes on the
    Tonnetz (up-right a major third, up-left a minor third down, one step one length); the items back to front; the
    words name the cycle."""
    text = theory_text(docs)
    found = [re.search(FUNCTION.format("torusFigure"), text, re.M | re.S),
             re.search(r"^  const TORUS_EYE = .*?;$", text, re.M)]
    if not all(found):
        return ["the theory guide: no function torusFigure or no TORUS_EYE in its main script"], 1, ""
    names = list(SHARP_NAMES)
    cases = [({"root": h, "min": False}, c, pair, turn, tilt, glue) for h in range(12)
             for c in ({"root": h, "min": False}, {"root": int(triads.R(triads.Triad(PitchClass(h), True)).root), "min": True})
             for pair in ("PL", "PR", "LR") for turn, tilt, glue in TORUS_VIEWS]
    done = subprocess.run([node, "-e", TORUS_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found),
                          "theory": shared_files(docs)["theory"], "names": names, "cases": cases}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's torusFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    steps = {"b": MAJOR_THIRD, "a": between(PitchClass(MINOR_THIRD), PitchClass(0)), "fifth": interval(7)}
    bold_kind = {"PL": "b", "PR": "a", "LR": "fifth"}
    bad: list[str] = []
    n = 0
    for f, (home, chosen, pair, turn, tilt, glue) in zip(got, cases, strict=True):
        h = PitchClass(home["root"])
        a0, b0 = triads.torus_position(h)
        at = lambda p: triads.torus_note(a0 + p[0], b0 + p[1])  # noqa: E731
        t = triads.Triad(PitchClass(chosen["root"]), not chosen["min"])
        where = f"the theory guide, torusFigure from {names[h]}, {names[t.root]}{'' if t.major else 'm'} chosen, {pair}, glue {glue}"
        n += 1
        seen = sorted((c["root"], c["min"]) for c in f["chords"])
        if seen != sorted((int(x.root), not x.major) for x in triads.TRIADS):
            bad.append(f"{where}: the chords {seen}, not the 24 once")
            continue
        n += 1
        loop = {(int(x.root), not x.major) for x in triads.cycle(pair[0], pair[1], t)}
        wrong = ""
        for c in f["chords"]:
            u = triads.Triad(PitchClass(c["root"]), not c["min"])
            (a, b), corners = c["corners"][0], [tuple(p) for p in c["corners"]]
            want = [(a, b), (a + 1, b), (a + 1, b - 1)] if u.major else [(a, b), (a, b - 1), (a + 1, b - 1)]
            role = "on" if u == t else "cycle" if (c["root"], c["min"]) in loop else ""
            if corners != want:
                wrong = f"{c['name']}'s corners {corners}, not a {'major' if u.major else 'minor'} triangle from {(a, b)}"
            elif sorted(at(p) for p in corners) != sorted(triads.notes(u)) or at((a, b)) != u.root:
                wrong = f"{c['name']} on the notes {[names[at(p)] for p in corners]}, root first, where {[names[x] for x in triads.notes(u)]}"
            elif triads.torus_cell(u) != triads.torus_position(at((a, b))):
                wrong = f"{c['name']} on the square of {names[at((a, b))]}, where triads.torus_cell says {triads.torus_cell(u)}"
            elif c["role"] != role:
                wrong = f"{c['name']} lit {c['role']!r}, where {role!r} ({pair} from {names[t.root]})"
            if wrong:
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        wrong = next((f"the side {l['from']} to {l['to']} ({l['kind']}): {names[l['notes'][0]]} to {names[l['notes'][1]]}"
                      for l in f["lines"] if l["notes"] != [at(l["from"]), at(l["to"])]
                      or between(PitchClass(l["notes"][0]), PitchClass(l["notes"][1])) != steps[l["kind"]]
                      or l["bold"] != (l["kind"] == bold_kind[pair])), "")
        if wrong or len(f["lines"]) != 43:
            bad.append(f"{where}: {wrong or str(len(f['lines'])) + ' sides, not 43'}")
            continue
        n += 1
        pcs = [p["pc"] for p in f["notes"]]
        if any(p["pc"] != at(p["place"]) for p in f["notes"]) or (glue == 1 and sorted(pcs) != list(range(12))) or \
                (glue == 0 and len(pcs) != 20):
            bad.append(f"{where}: the notes {[names[x] for x in pcs]} at {[p['place'] for p in f['notes']]}")
            continue
        if glue == 0:
            n += 1
            pos = {tuple(p["place"]): p["at"] for p in f["notes"]}
            d = lambda p, q: (round(pos[q][0] - pos[p][0], 2), round(pos[q][1] - pos[p][1], 2))  # noqa: E731
            ups = {d(p, (p[0] + 1, p[1])) for p in pos if (p[0] + 1, p[1]) in pos}
            lefts = {d(p, (p[0], p[1] + 1)) for p in pos if (p[0], p[1] + 1) in pos}
            if len(ups) != 1 or len(lefts) != 1:
                bad.append(f"{where}: flat, the steps along a {sorted(ups)} and along b {sorted(lefts)} are not one each")
                continue
            (ux, uy), (lx, ly) = ups.pop(), lefts.pop()
            if not (ux > 0 and uy > 0 and lx < 0 and ly > 0 and abs(math.hypot(ux, uy) - math.hypot(lx, ly)) < 2e-2
                    and abs(ux * lx + uy * ly - 0.5 * math.hypot(ux, uy) ** 2) < 2e-2):
                bad.append(f"{where}: flat, a major third up is {(ux, uy)} and a minor third down {(lx, ly)}, not up-right and "
                           "up-left, 60° apart, one length")
                continue
        n += 1
        zs = [it["z"] for it in f["items"]]
        if zs != sorted(zs) or f["facets"] != 24 * 16:
            bad.append(f"{where}: {f['facets']} facets, items {'' if zs == sorted(zs) else 'not '}back to front")
            continue
        n += 1
        if [c["name"] for c in f["cycle"]] != [names[x.root] + ("" if x.major else "m") for x in triads.cycle(pair[0], pair[1], t)] \
                or f["cycle"][0]["name"] not in f["say"]:
            bad.append(f"{where}: the cycle {[c['name'] for c in f['cycle']]} and the words {f['say']!r}")
    for line in ('<svg id="to-svg"', 'id="to-glue"', 'data-pair="PR"', "torusFigure(home, to.chosen || home, to.pair, names, to.turn, to.tilt, to.glue, dimNames)"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(cases)} cases"


# The theory guide's regionFigure (sent as text with padId, REGION_PRESETS and swapWords) with theory.js: a figure for
# each case and swapWords on the swaps asked
REGION_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, cases, words, paved } = JSON.parse(input);
  const Theory = require(theory);
  const fs = new Function("Theory", "const N = Theory.N;\nconst { up, between } = Theory;\n" + code
    + "\nreturn { regionFigure, swapWords, pavementFigure, RG_PAVE };")(Theory);
  process.stdout.write(JSON.stringify({ figures: cases.map(([cells, touching, base, names]) => fs.regionFigure(cells, touching, base, names)),
    words: words.map(([cells, touching, base, names, from, to]) => fs.swapWords(fs.regionFigure(cells, touching, base, names), from, to)),
    window: fs.RG_PAVE, paved: paved.map(([cells, base, names]) => fs.pavementFigure(cells, base, names, fs.RG_PAVE)) }));
});
"""
REGION_BASES = ((36, SHARP_NAMES), (38, SHARP_NAMES), (46, FLAT_NAMES))  # pad 0 on C, D and B♭, as GuideExquis.baseFor puts it
REGION_WALK = 30  # swaps from the block in each touching


def region_walk(start: list[tuple[int, int]], touching: regions.Touching) -> list[list[tuple[int, int]]]:
    """The regions met on a walk of REGION_WALK swaps from `start` that stay on the 61 pads, the swap taken at each step
    picked by a fixed rule (the (7 i + 3)th of regions.swaps, round)."""
    steps, cells, out = pads.STEPS["tonnetz"], frozenset(start), []
    for i in range(REGION_WALK):
        found = regions.swaps(cells, steps, touching, inside=regions.SEEN)
        cells = regions.swap(cells, *found[(7 * i + 3) % len(found)])
        out.append(sorted(cells))
    return out


def check_region_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's one-octave regions (figure 3e): its own regionFigure, cut from the page and run in Node with
    theory.js, on each preset and a walk of swaps from the block (region_walk), by pads and by thirds, on REGION_BASES,
    against hearsight/regions.py (the kind "regions" of the docstring); every preset a region by pads, and swapWords on
    the first and last swaps of each preset."""
    text = theory_text(docs)
    found = [re.search(r"^  const padId = .*?;$", text, re.M), re.search(FUNCTION.format("regionFigure"), text, re.M | re.S),
             re.search(r"^  const REGION_PRESETS = \[$.*?^  \];$", text, re.M | re.S), re.search(FUNCTION.format("swapWords"), text, re.M | re.S),
             re.search(FUNCTION.format("pavementFigure"), text, re.M | re.S), re.search(r"^  const RG_PAVE = .*?;", text, re.M)]
    if not all(found):
        return ["the theory guide: no padId, function regionFigure, REGION_PRESETS, function swapWords, function pavementFigure or "
                "RG_PAVE in its main script"], 1, ""
    code = "\n".join(m.group(0) for m in found)
    listed = re.sub(r",(\s*\])", r"\1", found[2].group(0).split("=", 1)[1].rstrip(";"))  # as JSON: no comma before a ]
    presets = [cells for _, cells in json.loads(listed)]
    steps = pads.STEPS["tonnetz"]
    bad: list[str] = []
    n = 0
    shapes = [[tuple(p) for p in cells] for cells in presets]
    for k, cells in enumerate(shapes):
        n += 1
        if not regions.is_region(cells, steps, "pads") or not set(cells) <= regions.SEEN:
            bad.append(f"the theory guide: preset {k} is not a region on the 61 pads, touching by pads")
    if bad:
        return bad, n, ""
    walks = [(walked, touching) for touching in ("pads", "thirds")
             for walked in [*([c] for c in shapes if regions.is_region(c, steps, touching)), region_walk(shapes[0], touching)]]
    shown = [(cells, touching) for walked, touching in walks for cells in walked]
    cases = [[[list(p) for p in cells], touching, base, list(names)] for cells, touching in shown for base, names in REGION_BASES]
    words = []
    for cells in shapes:
        found_swaps = regions.swaps(cells, steps, "pads", inside=regions.SEEN)
        words += [[[list(p) for p in cells], "pads", base, list(names), list(a), list(b)]
                  for a, b in (found_swaps[0], found_swaps[-1]) for base, names in REGION_BASES[:2]]
    # the pavement of every region shown, on the first base; of each preset on the others too
    paved = ([[[list(p) for p in cells], *REGION_BASES[0][:1], list(REGION_BASES[0][1])] for cells, _ in shown]
             + [[[list(p) for p in cells], base, list(names)] for cells in shapes for base, names in REGION_BASES[1:]])
    done = subprocess.run([node, "-e", REGION_RUNNER], input=json.dumps({"code": code, "theory": shared_files(docs)["theory"],
                          "cases": cases, "words": words, "paved": paved}), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's regionFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    seen = [pads.turn(p) for p in pads.WINDOW]
    pad_text = lambda p: f"{p[0]},{p[1]}"  # noqa: E731
    for f, (cells, touching, base, names) in zip(got["figures"], cases, strict=True):
        cells = [tuple(p) for p in cells]
        held = {regions.note_at(steps, p): p for p in cells}
        midi = lambda p: base + pads.pitch("tonnetz", p)  # noqa: E731
        where = f"the theory guide, regionFigure by {touching} from {names[base % 12]} on {' '.join(map(pad_text, sorted(cells)))}"
        n += 1
        if [tuple(p["pad"]) for p in f["pads"]] != seen or any(
                p["midi"] != midi(p["pad"]) or p["pc"] != midi(p["pad"]) % 12 or p["name"] != names[p["pc"]] or p["id"] != pad_text(p["pad"])
                for p in f["pads"]):
            bad.append(f"{where}: the pads, their MIDI notes or names are not the 61 of regions.SEEN in the Tonnetz layout")
            continue
        n += 1
        comes = {to: leaves for leaves, to in regions.swaps(cells, steps, touching, inside=regions.SEEN)}
        wrong = ""
        for p in f["pads"]:
            q = tuple(p["pad"])
            state = "in" if q in cells else "come" if q in comes else "off"
            touches = {(q[0] + da, q[1] + db) for da, db in regions.TOUCH[touching]}
            why = "cut" if any(r in touches for r in cells if r != held[regions.note_at(steps, q)]) else "far"
            if p["state"] != state or (state == "come" and tuple(p["leaves"]) != comes[q]) or (state == "off" and p.get("why") != why):
                wrong = (f"pad {p['id']} ({p['name']}) {p['state']} (leaves {p.get('leaves')}, why {p.get('why')}), where regions.py "
                         f"says {state}" + (f" from {comes[q]}" if state == "come" else f" ({why})" if state == "off" else ""))
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        want = [{"root": int(t.root), "min": not t.major, "pads": [pad_text(x) for x in (p, (p[0] + 1, p[1] - 1), (p[0] + 1, p[1]) if is_up else (p[0], p[1] - 1))],
                 "notes": [midi(x) for x in (p, (p[0] + 1, p[1] - 1), (p[0] + 1, p[1]) if is_up else (p[0], p[1] - 1))]}
                for t, (p, is_up) in zip(regions.triads_inside(cells, PitchClass(base % 12)), regions.triangles(cells), strict=True)]
        chords = [{k: c[k] for k in ("root", "min", "pads", "notes")} for c in f["chords"]]
        if chords != want or any(c["name"] != names[c["root"]] + ("m" if c["min"] else "") for c in f["chords"]):
            bad.append(f"{where}: the chords {[(c['name'], 'minor' if c['min'] else 'major') for c in f['chords']]}, where "
                       f"regions.triads_inside gives "
                       f"{[names[c['root']] + ('m' if c['min'] else '') for c in want]}")
            continue
        n += 1
        shape = " ".join(map(pad_text, sorted(regions.at_corner(cells))))
        if f["width"] != regions.width(cells, touching) or f["shape"] != shape or f["notes"] != sorted(map(midi, cells)):
            bad.append(f"{where}: width {f['width']}, shape {f['shape']}, notes {f['notes']}, where regions.width "
                       f"{regions.width(cells, touching)}, {shape}, {sorted(map(midi, cells))}")
    pave_bad, pave_n = check_pavement(got["window"], got["paved"], paved)
    bad += pave_bad
    n += pave_n
    for said, (cells, _, base, names, a, b) in zip(got["words"], words, strict=True):
        n += 1
        octaves = (pads.pitch("tonnetz", tuple(b)) - pads.pitch("tonnetz", tuple(a))) // 12
        how = "at the same pitch" if not octaves else (f"{'an octave' if abs(octaves) == 1 else str(abs(octaves)) + ' octaves'} "
                                                       f"{'higher' if octaves > 0 else 'lower'}")
        want_words = f"<strong>{names[(base + pads.pitch('tonnetz', tuple(a))) % 12]}</strong> left its pad and came back {how}."
        if said != want_words:
            bad.append(f"the theory guide, swapWords from {a} to {b}: {said!r}, where {want_words!r}")
    for line in ('<h3 id="regions">', '<figure id="rg-fig">', '<svg id="rg-svg"', 'id="rg-preset"', 'data-touch="thirds"',
                 'id="rg-chords"', 'id="rg-undo"', "regionFigure(rg.cells, rg.touching, rgBase(), names)",
                 '<strong class="fig-n">Figure 3e</strong>', '<a href="#regions">'):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    thirds = [k for k, c in enumerate(shapes) if regions.is_region(c, steps, "thirds")]
    return bad, n, (f"{len(cases)} figures ({len(shapes)} presets, regions by thirds too: {', '.join(map(str, thirds))}; "
                    f"walks of {REGION_WALK} swaps; {len(REGION_BASES)} bases), {len(paved)} pavements of "
                    f"{len(got['paved'][0]['pads']) if got['paved'] else 0} pads, {len(words)} swaps in words")


def check_pavement(window: dict, got: list[dict], sent: list[list]) -> tuple[list[str], int]:
    """Figure 3e's view "Pavement" (pavementFigure on the page's RG_PAVE) against regions.copy_of and period_basis: every
    pad of the window once, each in the copy that holds it, whose pad moved back is the region's pad with its note (so
    in exactly one copy); a copy holds at most 12 drawn pads with different notes, the region itself exactly its 12; the
    tint 0 on the region, else 1 + whether the copy's coordinates in regions.period_basis are odd (1, then 2); the
    device's pads (regions.SEEN); names and the MIDI note of the region's pad with the note (what a tap plays); the
    borders exactly between touching drawn pads of different copies, the device's edge exactly between a device pad
    and another, each pair once."""
    steps = pads.STEPS["tonnetz"]
    (p, q), (_, r) = regions.period_basis(steps)
    pad_text = lambda x: f"{x[0]},{x[1]}"  # noqa: E731
    drawn = [((row + x) // 2, (row - x) // 2) for row in range(window["row"][1], window["row"][0] - 1, -1)
             for x in range(window["x"][0], window["x"][1] + 1) if (x + row) % 2 == 0]
    inside = set(drawn)
    touching = [(a, b) for a in drawn for b in ((a[0] + da, a[1] + db) for da, db in pads.NEIGHBOURS) if b in inside]
    pairs = lambda test: {frozenset((pad_text(a), pad_text(b))) for a, b in touching if test(a, b)}  # noqa: E731
    bad, n = [], 0
    for f, (cells, base, names) in zip(got, sent, strict=True):
        cells = [tuple(c) for c in cells]
        where = f"the theory guide, pavementFigure from {names[base % 12]} on {' '.join(map(pad_text, sorted(cells)))}"
        copy = {x: regions.copy_of(cells, steps, x) for x in drawn}
        n += 1
        if [tuple(x["pad"]) for x in f["pads"]] != drawn or any(x["id"] != pad_text(x["pad"]) or x["at"] != [x["pad"][0] - x["pad"][1],
                                                                                                            x["pad"][0] + x["pad"][1]] for x in f["pads"]):
            bad.append(f"{where}: the pads drawn are not those of the window {window} once, row by row from the top")
            continue
        n += 1
        wrong = ""
        for x in f["pads"]:
            pad, c = tuple(x["pad"]), tuple(x["copy"])
            home = (pad[0] - c[0], pad[1] - c[1])
            i, j = c[0] // p, (c[1] - c[0] // p * q) // r
            tint = 0 if c == (0, 0) else 1 + i % 2 + 2 * (j % 2)
            pc = (base + pads.pitch("tonnetz", pad)) % 12
            if (c != copy[pad] or home not in cells or x["tint"] != tint or x["device"] != (pad in regions.SEEN) or x["pc"] != pc
                    or x["name"] != names[pc] or x["midi"] != base + pads.pitch("tonnetz", home)):
                wrong = (f"pad {x['id']}: copy {c}, tint {x['tint']}, device {x['device']}, MIDI {x['midi']}, where regions.copy_of "
                         f"says {copy[pad]}, tint {tint}, device {pad in regions.SEEN}, MIDI {base + pads.pitch('tonnetz', home)}")
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        held: dict[tuple, list[int]] = {}
        for x in f["pads"]:
            held.setdefault(tuple(x["copy"]), []).append(x["pc"])
        own = sorted(tuple(x["pad"]) for x in f["pads"] if x["copy"] == [0, 0])
        if any(len(notes) > 12 or len(set(notes)) != len(notes) for notes in held.values()) or own != sorted(cells):
            bad.append(f"{where}: a copy holds more than 12 pads or a note twice, or the region's own copy is not its 12 pads")
            continue
        n += 1
        borders, edge = ({frozenset(pair) for pair in f[k]} for k in ("borders", "edge"))
        if (len(borders) != len(f["borders"]) or borders != pairs(lambda a, b: copy[a] != copy[b])
                or len(edge) != len(f["edge"]) or edge != pairs(lambda a, b: (a in regions.SEEN) != (b in regions.SEEN))):
            bad.append(f"{where}: {len(f['borders'])} borders and {len(f['edge'])} sides of the device's edge, not exactly the touching "
                       "pairs of different copies, and of a device pad and another, each once")
    return bad, n


# The theory guide's mirrorFigure (sent as text with gridNote) with theory.js: from each home chord, each mirror and two
# loops (MIRROR_CASES)
MIRROR_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, cases } = JSON.parse(input);
  const Theory = require(theory);
  const fs = new Function("Theory", "const N = Theory.N;\n" + code + "\nreturn { mirrorFigure, mirrorChoices, mirrorSlide, mirrorLit };")(Theory);
  process.stdout.write(JSON.stringify(cases.map(([home, loop, image]) => {
    const f = fs.mirrorFigure(home, loop, image, names);
    return { f, choices: fs.mirrorChoices(home, names), slides: [-1, 0, 1, 3].map((by) => fs.mirrorSlide(home, loop, by, names)),
      lits: [false, true].flatMap((twin) => [0, 1, 2, 3].map((i) => fs.mirrorLit(f, { twin, i }))), none: fs.mirrorLit(f, null) };
  })));
});
"""


def check_mirror_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's mirror (figure 3c): its own mirrorFigure, cut from the page with gridNote and run in Node with
    theory.js, from each of the 24 home chords, with the tonic swapped with each of the 12 notes, on two loops (the
    first preset of the key's mode, I V ii IV or i ♭VII ♭VI ♭VII, and four chords from outside it), against Python. The
    centre the middle of two grid points p and q whose notes pitch.reflect swaps; each chord of the loop on a triangle
    of the grid holding its notes (the grid's notes: up-right a major third, up-left a minor third down, from the home
    root); each twin triads.mirror's, its corners p + q minus the chord's, holding its notes; the grid (box, patch,
    notes) the same for every loop in one key with one mirror, so that a tap moves no note; the mirrored mode
    modes.mirror_mode's and the mode on the home note with its notes modes.fits'; the clock's image of C; negative
    harmony exactly with the home chord's fifth; the readout under it (modes.same_home_mode, home_chord_mirror,
    mirror_mode: three lines), each chord and twin borrowed as modes.borrowing says and the summary line; the axis
    chooser's 12 labels; the slide (modes.slide, mode_from; none for a loop that borrows); what lights as each step of
    Play and Play mirror sounds (mirrorLit: that chord's or twin's triangle, row, notes), and, by the style sheet's
    cascade (css_computed), a sounding twin drawn otherwise than a twin at rest, a sounding chord otherwise than the
    loop at rest, a sounding row and clock note otherwise than the others; then the page's lines."""
    from hearsight import theory  # noqa: PLC0415
    text = theory_text(docs)
    parts = ("gridNote", "mirrorFigure", "modeWord", "borrowWord", "mirrorChoices", "mirrorSlide", "mirrorLit")
    found = [re.search(FUNCTION.format(f), text, re.M | re.S) for f in parts]
    if not all(found):
        return [f"the theory guide: no function {', '.join(f for f, m in zip(parts, found) if not m)} in its main script"], 1, ""
    names = list(SHARP_NAMES)
    cases, wants = [], []
    for root in range(12):
        for minor in (False, True):
            mode = "minor" if minor else "major"
            own = modes.chords_on(PitchClass(root), mode)
            first = [own[k] for k in ((0, 6, 5, 6) if minor else (0, 4, 1, 3))]
            outside = [(up(PitchClass(root), interval(d)), k) for d, k in ((1, "maj"), (6, "min"), (3, "maj"), (10, "min"))]
            # the preset that borrows: I v ii iv in major, i IV ♭VII V in minor
            mixed = [(up(PitchClass(root), interval(d)), k) for d, k in
                     (((0, "min"), (5, "maj"), (10, "maj"), (7, "maj")) if minor else ((0, "maj"), (7, "min"), (2, "min"), (5, "min")))]
            for loop in (first, outside, mixed):
                for image in range(12):
                    cases.append(({"root": root, "min": minor}, [{"root": r, "min": k == "min"} for r, k in loop], image))
                    wants.append((PitchClass(root), minor, mode, [triads.Triad(PitchClass(r), k == "maj") for r, k in loop], PitchClass(image)))
    done = subprocess.run([node, "-e", MIRROR_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found),
                          "theory": shared_files(docs)["theory"], "names": names, "cases": cases}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's mirrorFigure failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    fixed: dict[tuple, str] = {}
    word = lambda m: {"major": "Ionian", "minor": "Aeolian"}.get(m, m)  # noqa: E731
    borrow = lambda b: "no mode here" if b is None else f"darker {-b}" if b < 0 else f"brighter {b}"  # noqa: E731
    for out, (h, minor, mode, loop, image) in zip(got, wants, strict=True):
        f = out["f"]
        where = f"the theory guide, mirrorFigure in {names[h]} {mode}, {names[h]} swapped with {names[image]}, {[names[t.root] + ('' if t.major else 'm') for t in loop]}"
        # the grid's note at [x, y]: (x + y) / 2 major thirds up and (y - x) / 2 minor thirds down from the home root
        at = lambda v: up(up(h, interval(4 * (v[0] + v[1]) // 2)), interval(-3 * (v[1] - v[0]) // 2))  # noqa: E731
        holds = lambda c, t: sorted(at(v) for v in c["corners"]) == sorted(triads.notes(t))  # noqa: E731
        n += 1
        p, q = f["p"], f["q"]
        if at(q) != reflect(h, image, at(p)) or f["centre"] != [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2] or f["swap"] != [at(p), at(q)]:
            bad.append(f"{where}: the centre {f['centre']} between {p} ({names[at(p)]}) and {q} ({names[at(q)]}), not two notes the mirror swaps")
            continue
        n += 1
        wrong = ""
        for i, (c, w, t) in enumerate(zip(f["chords"], f["twins"], loop, strict=True)):
            u = triads.mirror(h, image, t)
            if (c["root"], c["min"]) != (t.root, not t.major) or not holds(c, t):
                wrong = f"chord {i + 1} {c['name']} on {c['corners']}, not a triangle of {names[t.root]}{'' if t.major else 'm'}"
            elif (w["root"], w["min"]) != (u.root, not u.major) or not holds(w, u):
                wrong = f"twin {i + 1} {w['name']} on {w['corners']}, where triads.mirror gives {names[u.root]}{'' if u.major else 'm'}"
            elif w["corners"] != [[p[0] + q[0] - v[0], p[1] + q[1] - v[1]] for v in c["corners"]]:
                wrong = f"twin {i + 1} on {w['corners']}, not the half turn of {c['corners']} about {f['centre']}"
            if wrong:
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        to = modes.mirror_mode(h, image, h, mode)
        heard = [reflect(h, image, up(h, d)) for d in modes.steps(mode)]
        same = (modes.fits(heard, h) or [None])[0]
        if f["mode"]["to"] != [to[0], to[1]] or f["mode"]["same"] != same or f["clock"] != reflect(h, image, PitchClass(0)) \
                or f["negative"] != (image == triads.home_mirror(triads.Triad(h, not minor))[1]):
            bad.append(f"{where}: the mode to {f['mode']}, where modes.mirror_mode says {to} and fits {same}; clock {f['clock']}; "
                       f"negative harmony {f['negative']}")
            continue
        n += 1
        boxed = all(f["box"]["left"] <= v[0] <= f["box"]["right"] and f["box"]["bottom"] <= v[1] <= f["box"]["top"]
                    for c in f["chords"] + f["twins"] for v in c["corners"])
        if not boxed or any(not holds(t, triads.Triad(PitchClass(t["root"]), not t["min"])) for t in f["patch"]) \
                or any(m["pc"] != at(m["at"]) for m in f["notes"]):
            bad.append(f"{where}: a chord outside the box {f['box']}, or a triangle or note of the patch not the grid's")
        # the grid fixed: for one key and one mirror, the same box, patch and notes whatever the loop (a tap that puts
        # another chord in the loop moves no note)
        drawn = repr((f["box"], f["patch"], f["notes"]))
        if fixed.setdefault((h, minor, image), drawn) != drawn:
            bad.append(f"{where}: the grid moves with the loop's chords (box {f['box']})")
        # the readout: the mode on the same home note, the home chord's twin and its mode with the twin's numerals, where
        # the home note goes
        n += 1
        same = modes.same_home_mode(h, image, h, mode)
        troot, tmode = modes.home_chord_mirror(h, image, h, mode)
        tkind = "°" if tmode == "Locrian" else "m" if tmode in ("minor", "Dorian", "Phrygian") else ""
        twin_nums = [theory.numeral(PitchClass(w["root"]), "m" if w["min"] else "", troot) for w in f["twins"]]
        lines = [f"Same home note: {names[h]} {word(same)}" if same else f"{names[h]} is not in the mirrored scale",
                 f"Home chord's twin: {names[troot]}{tkind}, so the loop reads in {names[troot]} {word(tmode)} ({' '.join(twin_nums)})",
                 f"Home note goes to {names[to[0]]}: {names[to[0]]} {word(to[1])}"]
        if f["read"] != lines or f["mode"]["same"] != same or f["mode"]["twin"] != [troot, tmode]:
            bad.append(f"{where}: the readout {f['read']}, where the Python reads {lines}")
            continue
        # each chord and twin borrowed as modes.borrowing says, in the key's mode and in the twin's; the summary line
        n += 1
        b_loop = [modes.borrowing((t.root, "maj" if t.major else "min"), h, mode) for t in loop]
        b_twin = [modes.borrowing((PitchClass(w["root"]), "min" if w["min"] else "maj"), troot, tmode) for w in f["twins"]]
        prof = lambda bs: (f"{sum(b != 0 for b in bs)} borrowed ({', '.join(borrow(b) for b in bs if b != 0)})"  # noqa: E731
                           if any(b != 0 for b in bs) else "pure")
        summary = f"Loop: {names[h]} {mode}, {prof(b_loop)}. Twin: {names[troot]} {tmode}, {prof(b_twin)}."
        if [c["borrowed"] for c in f["chords"]] != b_loop or [w["borrowed"] for w in f["twins"]] != b_twin \
                or [w["numeral"] for w in f["twins"]] != twin_nums or f["summary"] != summary:
            bad.append(f"{where}: borrowed {[c['borrowed'] for c in f['chords']]} / {[w['borrowed'] for w in f['twins']]}, "
                       f"summary {f['summary']!r}, where modes.borrowing gives {b_loop} / {b_twin}: {summary!r}")
            continue
        # the axis chooser: the 12 mirrors, each named by the mode on the home note (modes.same_home_mode); the root and
        # fifth's marked negative harmony, the home note's own Levy's polarity
        n += 1
        neg = triads.home_mirror(triads.Triad(h, not minor))[1]
        choices = [{"image": int(x), "same": modes.same_home_mode(h, x, h, mode),
                    "label": f"{names[h]} ↔ {names[x]} · " + (word(s_) if (s_ := modes.same_home_mode(h, x, h, mode)) else f"no {names[h]} mode")
                    + (" · negative harmony" if x == neg else " · Levy's polarity" if x == h else "")}
                   for x in (up(h, interval(k)) for k in range(12))]
        if out["choices"] != choices:
            bad.append(f"{where}: the chooser {[c['label'] for c in out['choices']]}, where the Python names {[c['label'] for c in choices]}")
            continue
        # Slide by -1, 0, 1 and 3: modes.slide and the mode from the first chord (modes.mode_from); none for a loop that borrows
        n += 1
        chords_ = [(t.root, "maj" if t.major else "min") for t in loop]
        wrong = ""
        for by, sl in zip((-1, 0, 1, 3), out["slides"], strict=True):
            want = modes.slide(chords_, h, mode, by)  # type: ignore[arg-type]
            if want is None:
                if sl["loop"] is not None or "borrows" not in sl["words"]:
                    wrong = f"slide {by}: {sl}, where modes.slide refuses a loop that borrows"
                continue
            reads = modes.mode_from(h, mode, want[0][0])
            dim = next((c for c in want if c[1] == "dim"), None)
            got_loop = [(c["root"], "dim" if c["dim"] else "min" if c["min"] else "maj") for c in sl["loop"]]
            first = names[want[0][0]] + {"min": "m", "dim": "°", "maj": ""}[want[0][1]]
            if got_loop != [(int(r), k) for r, k in want] or sl["reads"] != reads or sl["dim"] != (None if dim is None else names[dim[0]] + "°") \
                    or sl["words"] != f"From its first chord, {first}: {names[want[0][0]]} {word(reads)}.":
                wrong = f"slide {by}: {sl}, where modes.slide gives {want}, read in {reads}"
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        # what lights as each step of Play and Play mirror sounds: that chord's or twin's triangle, row and notes
        n += 1
        key = lambda c: " ".join(sorted(",".join(map(str, v)) for v in c["corners"]))  # noqa: E731
        lits = [{"key": key(c), "twin": twin, "row": i, "notes": c["notes"], "name": c["name"]}
                for twin in (False, True) for i, c in enumerate(f["twins"] if twin else f["chords"])]
        if out["lits"] != lits or out["none"] is not None \
                or any(sorted(x["notes"]) != sorted(triads.notes(t)) for x, t in zip(lits[4:], (triads.mirror(h, image, u) for u in loop))):
            bad.append(f"{where}: what lights while playing {out['lits']}, not each chord's and twin's own triangle, row and notes")
    for line in ('<svg id="mi-svg"', '<svg id="mi-clock"', 'id="mi-axis"', 'data-flip="P"', 'id="mi-play-twin"', 'id="mi-turn"',
                 "mirrorFigure(home, mi.loop, mi.image, names)", 'matchMedia("(prefers-reduced-motion: reduce)")',
                 'id="mi-read"', 'id="mi-sum"', 'id="mi-down"', 'id="mi-up"', "mirrorChoices(home, names)", "const L = mirrorLit(f, mi.lit);",
                 "at: { twin, i }"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    # The style sheet: what sounds must look unlike what rests (the bug was a sounding twin drawn as a twin at rest)
    css = (docs / "theory_pages.css").read_text(encoding="utf-8")
    svg, clock, table = ("svg", "mi-svg", ()), ("svg", "mi-clock", ()), ("table", "mi-table", ())
    for what, path, rest, lit in (
            ("a twin sounding", [svg], ("polygon", ("tr", "min", "twin")), ("polygon", ("tr", "min", "twin", "snd"))),
            ("a major twin sounding", [svg], ("polygon", ("tr", "twin")), ("polygon", ("tr", "twin", "snd"))),
            ("a chord of the loop sounding", [svg], ("polygon", ("tr", "on")), ("polygon", ("tr", "on", "snd"))),
            ("a twin's note on the clock", [clock, ("g", "", ("nd",))], ("circle", ()), ("circle", ())),
            ("a twin's row", [table], ("td", ()), ("td", ("snd", "twin"))),
            ("a chord's row", [table], ("td", ()), ("td", ("snd",)))):
        n += 1
        lit_path = path if what != "a twin's note on the clock" else [clock, ("g", "", ("nd", "snd", "twin"))]
        props = ("fill", "stroke", "stroke-width", "background")
        a = css_computed(css, path, (rest[0], "", rest[1]), props)
        b = css_computed(css, lit_path, (lit[0], "", lit[1]), props)
        if a == b:
            bad.append(f"the theory guide's style: {what} drawn as at rest ({a})")
    return bad, n, f"{len(cases)} cases"


def css_computed(css: str, ancestors: list[tuple[str, str, tuple[str, ...]]], element: tuple[str, str, tuple[str, ...]],
                 props: tuple[str, ...]) -> dict[str, str]:
    """The value of each of `props` an element gets from a style sheet's plain rules (outside @media), by the cascade:
    the matching selector of highest specificity (ids, classes, tags), the later one on a tie. A selector is compounds
    of a tag, an #id and .classes, joined by spaces (descendants); an element and its ancestors are (tag, id,
    classes), the ancestors outermost first. Enough for the guides' rules; no other combinators, no pseudo-classes."""
    body = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    body = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", body)
    best: dict[str, tuple[tuple[int, int, int, int], str]] = {}

    def matches(compound: str, node: tuple[str, str, tuple[str, ...]]) -> tuple[int, int, int] | None:
        m = re.fullmatch(r"([a-z]*)((?:#[\w-]+)?)((?:\.[\w-]+)*)", compound)
        if not m:
            return None
        tag, ident, classes = m.group(1), m.group(2)[1:], [c for c in m.group(3).split(".") if c]
        if (tag and tag != node[0]) or (ident and ident != node[1]) or not set(classes) <= set(node[2]):
            return None
        return (1 if ident else 0, len(classes), 1 if tag else 0)

    for order, (selectors, decls) in enumerate(re.findall(r"([^{}]+)\{([^{}]*)\}", body)):
        for sel in selectors.split(","):
            parts = sel.split()
            if not parts:
                continue
            last = matches(parts[-1], element)
            if last is None:
                continue
            spec, at, ok = list(last), 0, True
            for part in reversed(parts[:-1]):  # each ancestor compound matched by a later-to-earlier walk up the tree
                while at < len(ancestors) and matches(part, ancestors[len(ancestors) - 1 - at]) is None:
                    at += 1
                if at == len(ancestors):
                    ok = False
                    break
                spec = [x + y for x, y in zip(spec, matches(part, ancestors[len(ancestors) - 1 - at]) or (0, 0, 0))]
                at += 1
            if not ok:
                continue
            for decl in decls.split(";"):
                if ":" in decl:
                    name, value = (x.strip() for x in decl.split(":", 1))
                    rank = (*spec, order)
                    if name in props and (name not in best or rank >= best[name][0]):
                        best[name] = (rank, value)  # type: ignore[assignment]
    return {name: best[name][1] for name in props if name in best}


CHANGE_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, cases, slim } = JSON.parse(input);
  const Theory = require(theory);
  const changeFigure = new Function("Theory", code + "\nreturn changeFigure;")(Theory);
  const run = ([home, measure, tonic, minor, at]) => {
    const f = changeFigure(home, measure, tonic, minor, names, at);
    if (!slim) return f;
    return { zone: f.zone, patch: { box: f.patch.box, tris: f.patch.tris.map((t) => ({ at: t.at, root: t.root, min: t.min })) } };
  };
  process.stdout.write(JSON.stringify(cases.map(run)));
});
"""
# The measures as the page names them, and as hearsight/triads.py does
CHANGE_MEASURES = {"kept": "kept", "halfSteps": "half_steps", "flips": "flips", "withFifths": "with_fifths"}


def heard_rows(text: str) -> list[tuple[str, str, float, int, int]]:
    """The "Heard in" tables of docs/change.html (figures 2, 2b and 2i's More): (row of docs/move_counts.js, the text,
    the share, its decimals, the songs) for each cell from a major and from a minor chord."""
    out = []
    for table in re.findall(r'<table class="heard">(.*?)</table>', text, re.S):
        for move, major, minor in re.findall(r"<tr><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td>", table):
            to = re.fullmatch(r"C to (\S+) \([^)]+\)", move)
            for cell, from_minor in ((major, False), (minor, True)):
                m = re.match(r"([\d.]+)% \((\d+)", cell)
                if not m:
                    continue
                row = (f"Cm {to.group(1)}m" if from_minor else f"C {to.group(1)}") if to else \
                    f"{move} from {'minor' if from_minor else 'major'}"
                share = m.group(1)
                out.append((row, cell, float(share), len(share.partition(".")[2]), int(m.group(2))))
    return out


STEP_SIZES = {1: "½", 2: "1", 3: "1½", 4: "2", 5: "2½", 6: "3"}   # a voice's half steps as steps, as figure 2i writes them


def cc_triangle(tonic: int, x: int, y: int) -> tuple[triads.Triad, list[tuple[int, int]]]:
    """The triad at [x, y] of figure 2i's grid (its corner furthest left and down) and its corners: pointing up, a
    major triad rooted there; down, a minor one rooted at [x, y + 1]."""
    if (x - y) % 2 == 0:
        return triads.Triad(grid_note(tonic, (x, y)), True), [(x, y), (x + 1, y + 1), (x + 2, y)]
    return triads.Triad(grid_note(tonic, (x, y + 1)), False), [(x, y + 1), (x + 1, y), (x + 2, y + 1)]


@functools.cache
def cc_zone_cached(tonic: int, at: tuple[int, int], box: tuple[int, int, int, int]) -> tuple[list[tuple[int, int]] | None, str]:
    return cc_zone(tonic, at, dict(zip(("left", "right", "bottom", "top"), box, strict=True)))


def cc_zone(tonic: int, at: tuple[int, int], box: dict) -> tuple[list[tuple[int, int]] | None, str]:
    """Figure 2i's zone found again: round the triangle at `at`, for each triad of triads.near(t, 1, 3), the copy of
    it whose middle is nearest (a half edge 1, a row √3), on a tie the one less far up or down (a tie left after that
    is an error); None when one of them leaves the box. With why it failed ("" when it did not)."""
    t, own = cc_triangle(tonic, *at)
    mid = lambda cs: (sum(c[0] for c in cs), sum(c[1] for c in cs))  # noqa: E731   three times the middle
    m0 = mid(own)
    places = []
    for n in triads.near(t, 1, 3):
        found = []
        for y in range(at[1] - 4, at[1] + 5):
            for x in range(at[0] - 10, at[0] + 11):
                u, cs = cc_triangle(tonic, x, y)
                if u == n.triad:
                    m = mid(cs)
                    found.append(((m[0] - m0[0]) ** 2 + 3 * (m[1] - m0[1]) ** 2, abs(m[1] - m0[1]), (x, y), cs))
        found.sort(key=lambda f: f[:2])
        if len(found) > 1 and found[0][:2] == found[1][:2]:
            return None, f"two copies of {n.name} as near"
        places.append(found[0])
    if any(not (box["left"] <= x <= box["right"] and box["bottom"] <= y <= box["top"]) for f in places for x, y in f[3]):
        return None, "outside the box"
    return [f[2] for f in places], ""


def check_change_zone(f: dict, home: dict, tonic: int, at, names: list[str]) -> str:
    """Why figure 2i's zone of Half steps is wrong ("" when right): the nine of triads.near(t, 1, 3), in its order,
    each with change_label's name and the notes that move, each the triangle of its chord in the patch, drawn round a
    copy of t as cc_zone finds them again (so each keeps its notes at the corners it shares with t's triangle and moves
    each other note to a nearest copy on the grid); that copy the one nearest `at` (the box's middle when None) of the
    copies whose zone lies in the box; and what the line says."""
    t = triads.Triad(PitchClass(home["root"]), not home["min"])
    z, tris, box = f["zone"], f["patch"]["tris"], f["patch"]["box"]
    label = lambda u: names[u.root] + ("" if u.major else "m")  # noqa: E731
    want = triads.near(t, 1, 3)
    if [r["name"] for r in z["rows"]] != [label(n.triad) for n in want] or \
            [r["short"] for r in z["rows"]] != [triads.change_label(t, n.triad) for n in want] or \
            [r["moving"] for r in z["rows"]] != [n.moving for n in want]:
        return f"the zone {[(r['name'], r['short'], r['moving']) for r in z['rows']]}, where triads.near gives {[(label(n.triad), n.name) for n in want]}"
    k0 = z["k"]
    if not (0 <= k0 < len(tris)) or (tris[k0]["root"], tris[k0]["min"]) != (int(t.root), not t.major) or list(tris[k0]["at"]) != list(z["at"]):
        return f"the zone drawn round {z['k']}, {z['at']}, not a copy of {label(t)}"
    key = (box["left"], box["right"], box["bottom"], box["top"])
    places, why = cc_zone_cached(tonic, tuple(z["at"]), key)
    if places is None:
        return f"the zone round {z['at']}: {why}"
    if [tuple(tris[r["k"]]["at"]) for r in z["rows"]] != places:
        return f"the zone's triangles {[tris[r['k']]['at'] for r in z['rows']]}, not the nearest copies {places}"
    for r in z["rows"]:
        if not r["say"].startswith(f"{label(t)} to {r['name']}") or f"{r['halfSteps']} half step" not in r["say"]:
            return f"the line for {r['name']}: {r['say']!r}"
    copies = [tuple(x["at"]) for x in tris if (x["root"], x["min"]) == (int(t.root), not t.major)]
    good = [c for c in copies if cc_zone_cached(tonic, c, key)[0] is not None]
    def middle(c):
        return tuple(sum(p[d] for p in cc_triangle(tonic, *c)[1]) for d in (0, 1))
    g = middle(tuple(at)) if at else (3 * (box["left"] + box["right"]) / 2, 3 * (box["bottom"] + box["top"]) / 2)
    dist = lambda c: ((middle(c)[0] - g[0]) ** 2 + 3 * (middle(c)[1] - g[1]) ** 2, abs(middle(c)[1] - g[1]))  # noqa: E731
    best = min(good, key=dist)
    if dist(tuple(z["at"])) != dist(best):
        return f"the zone drawn round {z['at']}, where the copy nearest {at or 'the middle'} with its zone in the box is {best}"
    return ""


# How the root moves, as figure 2i's key view says it, by the half steps up (twelve notes)
ROOT_WAYS = ("same root", "root up a half step", "root up a whole step", "root up a minor third", "root up a major third",
             "root down a fifth", "root a tritone away", "root up a fifth", "root down a major third", "root down a minor third",
             "root down a whole step", "root down a half step")


def spelled_in(u: triads.Triad, names: list[str]) -> dict[int, str]:
    """A triad's notes named from its root's name, so that E's third is G♯ in every key."""
    place = waiting.place_of_name(names[u.root])
    return {int(x): waiting.name(place + d) for x, d in zip(triads.notes(u), waiting.FAMILY_PLACES["maj" if u.major else "min"], strict=True)}


def check_key_view(f: dict, t: triads.Triad, tonic: PitchClass, minor: bool, names: list[str]) -> str:
    """Figure 2i's key view from the triad `t`, against Python: the 23 others grouped by how many of their notes are
    outside the key's seven (modes.steps), each group by the root above home, major before minor; each row's notes from
    outside and how its root moves; each triangle's numeral (theory.numeral) and count; the strip: the key's six major
    and minor chords, once each, triangles side by side in the home chord's row, home among them; the line under it."""
    from hearsight import theory  # noqa: PLC0415
    from hearsight.pitch import TRIAD_QUALITY  # noqa: PLC0415
    scale = {up(tonic, d) for d in modes.steps("minor" if minor else "major")}
    out = {u: [spelled_in(u, names)[int(x)] for x in triads.notes(u) if x not in scale] for u in triads.TRIADS}
    label = lambda u: names[u.root] + ("" if u.major else "m")  # noqa: E731
    others = sorted((u for u in triads.TRIADS if u != t), key=lambda u: (len(out[u]), between(tonic, u.root), not u.major))
    want = [(len(out[u]), label(u), out[u], ROOT_WAYS[between(t.root, u.root)]) for u in others]
    got = [(g["distance"], r["name"], r["outside"], r["way"]) for g in f["groups"] for r in g["rows"]]
    if got != want:
        return f"the rows {got[:4]}..., where Python gives {want[:4]}..."
    tris = f["patch"]["tris"]
    for c in tris:
        u = triads.Triad(PitchClass(c["root"]), not c["min"])
        if (c["out"], c["numeral"]) != (len(out[u]), theory.numeral(u.root, TRIAD_QUALITY["maj" if u.major else "min"], tonic)):
            return f"the triangle {c['name']}: {c['numeral']}, {c['out']} notes from outside"
    strip = [tris[k] for k in f["strip"]]
    own = [label(u) for u in triads.TRIADS if not out[u]]
    if sorted(c["name"] for c in strip) != sorted(own) or len({c["at"][1] for c in strip}) != 1 or \
            [c["at"][0] for c in strip] != list(range(strip[0]["at"][0], strip[0]["at"][0] + 6)):
        return f"the strip {[(c['name'], c['at']) for c in strip]}, where the key's chords are {own}"
    at_home = t == triads.Triad(tonic, not minor)
    here = f"You are home, on {label(t)}." if at_home else f"You are on {label(t)}, {theory.numeral(t.root, TRIAD_QUALITY['maj' if t.major else 'min'], tonic)}."
    if f["say"] != f"The key's chords, side by side: {', '.join(c['name'] for c in strip)}. {here}":
        return f"says {f['say']!r}"
    return ""


def check_change_figure(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's "Where can I go from this chord?" (figure 2i, docs/change.html): its own changeFigure, cut
    from the page with gridNote and CC_BOX and run in Node with theory.js, from each of the 24 chords under each of
    the four measures in the chord's own key, and under "kept" in each of the 24 keys, against Python: the groups
    and their order triads.ranked's (the half steps' by the note that moves most); the grid the key's, the same from
    every chord of a key (only the light moves), each group's distance
    triads.distance's; each row's notes kept (triads.held), half steps, largest voice, flips, steps with fifths
    (triads.steps_with_fifths) and its way, each move's name and the chord it reaches (triads.fifth_path, fifth_path_names), short name
    (triads.change_label: change_name's, else a mediant's numeral, ♭VI from C to A♭), the voices that move (triads.voice_leading, named,
    with their way and size, "E→E♭ ↓½"),
    the numeral (theory.numeral in the key), whether its notes are all in the key's seven (modes.steps), and the row of
    docs/move_counts.js that counts it (move_count.row); the patch: every triangle the grid's triangle of its chord
    (its notes by the grid's own steps), its distance, level and half steps in all the chord's group's and its own, the
    chord itself level -1, all 24
    triads in it; the notes the grid's; the zone of Half steps (check_change_zone) from every chord in every key, and
    with each copy of the chord and each triangle of its zone tapped; the key's own view (check_key_view) from every
    chord in every key. Then the songs table: docs/move_counts.js read back (move_count.read_counts)
    has every row of move_count.rows() and only those, and the earlier figures' "Heard in" tables show its numbers,
    rounded as written; then the page's lines."""
    import move_count  # noqa: PLC0415 (scripts/ is on the path when this runs as a script)
    from hearsight import theory  # noqa: PLC0415
    from hearsight.pitch import TRIAD_QUALITY  # noqa: PLC0415
    text = theory_text(docs)
    found = [re.search(FUNCTION.format(f), text, re.M | re.S) for f in ("gridNote", "changeFigure")]
    found.insert(1, re.search(r"^  const CC_BOX = \{[^}]*\};$", text, re.M))
    if not all(found):
        return ["the theory guide: no function gridNote or changeFigure, or no CC_BOX, in its main script"], 1, ""
    names = list(SHARP_NAMES)
    cases = []
    for t in triads.TRIADS:
        home = {"root": int(t.root), "min": not t.major}
        cases += [(home, m, int(t.root), not t.major) for m in CHANGE_MEASURES]
        cases += [(home, m, k, minor) for m in ("kept", "halfSteps") for k in range(12) for minor in (False, True)]
    code_str = "\n".join(m.group(0) for m in found)
    theory_file = shared_files(docs)["theory"]
    mid = len(cases) // 2
    def run_chunk(chunk, slim=False):
        return subprocess.run([node, "-e", CHANGE_RUNNER], input=json.dumps({
            "code": code_str, "theory": theory_file, "names": names, "cases": chunk, "slim": slim}),
            capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    with ThreadPoolExecutor(2) as cpool:
        dones = list(cpool.map(run_chunk, (cases[:mid], cases[mid:])))
    for d in dones:
        if d.returncode:
            return [f"the theory guide's changeFigure failed in Node (code {d.returncode}): {d.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(dones[0].stdout) + json.loads(dones[1].stdout)
    label = lambda t: names[t.root] + ("" if t.major else "m")  # noqa: E731

    @functools.cache   # the same two chords in every key and under every measure
    def row(t: triads.Triad, u: triads.Triad) -> dict:
        """What the figure's row of `u` seen from `t` says of the change, whatever the key."""
        moves = [{"from": int(v.start), "to": int(v.to), "steps": v.steps, "up": v.up} for v in triads.voice_leading(t, u)]
        return {"kept": [int(x) for x in triads.held(t, u)], "halfSteps": triads.half_steps(t, u),
                "largest": triads.largest_step(t, u), "flips": triads.flips(t, u), "withFifths": triads.steps_with_fifths(t, u),
                "path": [f"{n} {label(v)}" for n, (_, v) in zip(triads.fifth_path_names(t, u), triads.fifth_path(t, u), strict=True)],
                "short": triads.change_label(t, u), "moves": moves,
                "voices": ", ".join(f"{spelled_in(t, names)[v['from']]}→{spelled_in(u, names)[v['to']]} {'↑' if v['up'] else '↓'}{STEP_SIZES[v['steps']]}" for v in moves)}

    @functools.cache   # the same triangle of the same key's grid is drawn for every chord and measure
    def triangle_bad(tonic: int, corners: tuple[tuple[int, int], ...], u: triads.Triad) -> str:
        return tonnetz_triangle(corners, lambda v: grid_note(tonic, v), u)  # the key's grid, never the chord's

    bad: list[str] = []
    n = 0
    for f, (home, measure, tonic, minor) in zip(got, cases, strict=True):
        t = triads.Triad(PitchClass(home["root"]), not home["min"])
        m = CHANGE_MEASURES[measure]
        where = f"the theory guide, changeFigure from {label(t)} by {measure} in {names[tonic]} {'minor' if minor else 'major'}"
        groups = triads.ranked(t, m)
        n += 1
        want = [[label(c.triad) for c in g] for g in groups]
        if [[r["name"] for r in g["rows"]] for g in f["groups"]] != want or \
                [g["distance"] for g in f["groups"]] != [triads.distance(g[0], m) for g in groups] or f["levels"] != len(groups):
            bad.append(f"{where}: the groups {[[r['name'] for r in g['rows']] for g in f['groups']]}, where triads.ranked gives {want}")
            continue
        n += 1
        scale = [up(PitchClass(tonic), d) for d in modes.steps("minor" if minor else "major")]
        wrong = ""
        for g, cs in zip(f["groups"], groups, strict=True):
            for r, c in zip(g["rows"], cs, strict=True):
                u = c.triad
                numeral = theory.numeral(u.root, TRIAD_QUALITY["maj" if u.major else "min"], PitchClass(tonic))
                if any(r[k] != v for k, v in row(t, u).items()):
                    wrong = f"{r['name']}: {r}, where triads gives {c}"
                elif r["numeral"] != numeral or r["inKey"] != all(x in scale for x in triads.notes(u)):
                    wrong = f"{r['name']}: numeral {r['numeral']} (theory.numeral {numeral}), in the key {r['inKey']}"
                elif r["count"] != move_count.row(t, u):
                    wrong = f"{r['name']}: counted as {r['count']!r}, move_count.row {move_count.row(t, u)!r}"
                if wrong:
                    break
            if wrong:
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        n += 1
        level = {(c.triad.root, c.triad.major): (triads.distance(c, m), i, c.half_steps) for i, g in enumerate(groups) for c in g}
        seen = set()
        for tri in f["patch"]["tris"]:
            u = triads.Triad(PitchClass(tri["root"]), not tri["min"])
            seen.add(u)
            why = triangle_bad(tonic, tuple(map(tuple, tri["corners"])), u)
            want_level = (0, -1, 0) if u == t else level[(u.root, u.major)]
            if why or (tri["distance"], tri["level"], tri["steps"]) != want_level or tri["name"] != label(u):
                wrong = f"{tri['name']} on {tri['corners']}: {why or (tri['distance'], tri['level'], tri['steps'])}, not {want_level}"
                break
        if not wrong and (seen != set(triads.TRIADS) or any(x["pc"] != grid_note(tonic, x["at"]) for x in f["patch"]["notes"])):
            wrong = f"the patch holds {len(seen)} of the 24 triads, or a note off the grid"
        if not wrong and (f["home"]["name"] != label(t) or not f["say"].startswith(f"From {label(t)}, nearest by ")):
            wrong = f"the chord {f['home']}, the line {f['say']!r}"
        if wrong:
            bad.append(f"{where}: {wrong}")
    # The zone of Half steps: from every chord in every key, round the copy nearest the box's middle; then, from each
    # chord in its own key, round the copy nearest each of its copies tapped and each of its zone's triangles (where
    # "go" from that triangle's chord leaves the place to look from)
    for f, (home, measure, tonic, minor) in zip(got, cases, strict=True):
        if measure == "halfSteps":
            n += 1
            why = check_change_zone(f, home, tonic, None, names)
            if why:
                bad.append(f"the theory guide, changeFigure's zone from {names[home['root']]}{'m' if home['min'] else ''} in "
                           f"{names[tonic]} {'minor' if minor else 'major'}: {why}")
    taps = [(home, "halfSteps", tonic, minor, x["at"]) for f, (home, measure, tonic, minor) in zip(got, cases, strict=True)
            if measure == "halfSteps" and tonic == home["root"] and minor == home["min"]
            for x in [*(x for x in f["patch"]["tris"] if (x["root"], x["min"]) == (home["root"], home["min"])),
                      *(f["patch"]["tris"][r["k"]] for r in f["zone"]["rows"])]]
    done = run_chunk(taps, slim=True)
    if done.returncode:
        return [f"the theory guide's changeFigure with a triangle tapped failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    for f, (home, _, tonic, _, at) in zip(json.loads(done.stdout), taps, strict=True):
        n += 1
        why = check_change_zone(f, home, tonic, tuple(at), names)
        if why:
            bad.append(f"the theory guide, changeFigure's zone from {names[home['root']]}{'m' if home['min'] else ''}, {at} tapped: {why}")
    # The grid fixed: in one key under one measure, the same notes and triangles at the same places from every chord
    # (only the light and the colours move)
    grids: dict[tuple, set[str]] = {}
    for f, (home, measure, tonic, minor) in zip(got, cases, strict=True):
        drawn = (sorted((tuple(x["at"]), x["pc"]) for x in f["patch"]["notes"]),
                 sorted((tuple(map(tuple, tri["corners"])), tri["root"], tri["min"]) for tri in f["patch"]["tris"]), f["patch"]["box"])
        grids.setdefault((measure, tonic, minor), set()).add(repr(drawn))
    for (measure, tonic, minor), seen_grids in grids.items():
        n += 1
        if len(seen_grids) != 1:
            bad.append(f"the theory guide, changeFigure in {names[tonic]} {'minor' if minor else 'major'} by {measure}: the grid "
                       f"moves when the chord changes ({len(seen_grids)} different grids)")
    # The key's own view: from each chord in each key
    key_cases = [({"root": int(t.root), "min": not t.major}, "key", k, minor) for t in triads.TRIADS for k in range(12) for minor in (False, True)]
    done = run_chunk(key_cases)
    if done.returncode:
        return [f"the theory guide's changeFigure by the key failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    for f, (home, _, tonic, minor) in zip(json.loads(done.stdout), key_cases, strict=True):
        n += 1
        why = check_key_view(f, triads.Triad(PitchClass(home["root"]), not home["min"]), PitchClass(tonic), minor, names)
        if why:
            bad.append(f"the theory guide, changeFigure from {f['home']['name']} by the key, in {names[tonic]} {'minor' if minor else 'major'}: {why}")
    # The songs table and the numbers the earlier figures show from it
    data = move_count.read_counts(docs / "move_counts.js")
    n += 1
    if sorted(data["rows"]) != sorted(r for r, _, _ in move_count.rows()) or \
            any(sorted(cell) != sorted(s["id"] for s in data["sets"]) for cell in data["rows"].values()):
        bad.append("docs/move_counts.js: its rows are not move_count.rows(), or a row lacks a set")
    page = guide_page(docs, "change.html")
    heard = heard_rows(page)
    for row, cell, share, decimals, songs in heard:
        n += 1
        known = data["rows"].get(row, {}).get("billboard")
        if not known or abs(known[0] - share) > 0.5 * 10 ** -decimals + 1e-9 or known[1] != songs:   # rounded half up
            bad.append(f"the theory guide's \"Heard in\" cell {cell!r} ({row}): docs/move_counts.js has {known}")
    if len(heard) != 22:   # P L R, S N H and R′ with the four mediants, each from major and minor
        bad.append(f"the theory guide: {len(heard)} cells of \"Heard in\" in change.html, not 22")
    for line in ('<figure id="cc-fig">', '<svg id="cc-svg"', 'id="cc-list"', 'id="cc-songs" aria-pressed="false"', 'id="cc-trail-play"',
                 'id="cc-trail-clear"', 'id="cc-more"', 'data-measure="key" aria-pressed="true"', 'measure: "key"', 'data-measure="kept"', 'data-measure="halfSteps"',
                 'data-measure="flips"', 'data-measure="withFifths"', "changeFigure(cc.now, cc.measure, g.tonic, g.minor, names, cc.at)", '<script src="move_counts.js"></script>',
                 '<span class="unheard">not yet heard</span>', 'href="proofs.html#proved-change"',
                 "if (b.classList.contains(\"cc-play\")) { ccTap(target); return; }",
                 '<details class="more" id="earlier">'):
        n += 1
        if line not in page:
            bad.append(f"the theory guide's change.html: no `{line}`")
    n += 1
    fold = page.find('<details class="more" id="earlier">')
    if not (page.find('<h2 id="tonnetz">') < page.find('<figure id="cc-fig">') < page.find('<h2 id="flips">')
            < page.find('<figure class="mv-fig" id="mv-flips"') < fold < page.find('<figure class="mv-fig" id="mv-more"')) \
            or page.find('<figure') != page.find('<figure id="cc-fig">') or "sh-fig" in page or "nr-fig" in page:
        bad.append("the theory guide's change.html: the key on the grid (figure 2i) not first, then the three neighbours "
                   "(figure 2), the earlier figure 2b inside the fold after it; or the folded figures 2d or 2f back")
    return bad, n, f"{len(cases)} cases and {len(taps)} taps of the zone, {len(heard)} cells of the earlier figures"


TAP_RUNS = [{"page": p, "key": k, "setup": su} for k in ({"tonic": 0, "minor": False}, {"tonic": 9, "minor": True})
            for p, su in (("change.html", []), ("change.html", ["#cc-fig [data-measure=halfSteps]"]),
                          ("change.html", ["#cc-fig [data-measure=withFifths]"]), ("chains.html", []),
                          ("shapes.html", []), ("keys.html", []), ("loops.html", []), ("start.html", []), ("chords.html", []),
                          ("otherkeys.html", []), ("blues.html", []), ("jazz.html", []), ("notes.html", []), ("sketch.html", []),
                          ("scales.html", []))]
# a trail of three chords in "Where can I go from this chord?" (two rows' "go" first), so that Play the trail plays a sequence
TAP_RUNS.append({"page": "change.html", "key": {"tonic": 0, "minor": False}, "setup": ["#cc-fig .cc-go", "#cc-fig .cc-go"]})
# Copies of a Node runner side by side (the figures' taps): the CPUs, at most 8; HEARSIGHT_JOBS sets it
JOBS = int(os.environ.get("HEARSIGHT_JOBS") or min(8, os.cpu_count() or 1))
# How long a page's run takes, about, relative to the quickest (for sharing the runs out among the runners)
TAP_COST = {"chains.html": 40, "sketch.html": 14, "shapes.html": 10, "loops.html": 8, "keys.html": 7, "change.html": 4}
# The same pages with the bar's Chords menu on arpeggios: the guides' own sound on a stand-in player (guide_taps.mjs)
TAP_ARP_RUNS = [{"page": p, "key": {"tonic": 0, "minor": False}, "setup": [], "chords": "arpeggio"}
                for p in ("change.html", "chains.html", "shapes.html", "keys.html", "loops.html", "start.html", "chords.html", "otherkeys.html",
                          "blues.html", "jazz.html", "notes.html", "sketch.html", "scales.html")]


def step_bad(what: str, s: dict, before: dict | None, earlier: dict | None) -> list[str]:
    """A step of a melody (GuideSound.step), as a hand plays legato (STEP): the player never stopped (no linear fade);
    the note before let go STEP.overlap after this one starts, under the damper (release with STEP.tau), and a last
    note let go again after its hold under STEP.lastTau; its notes struck together, held their shape's beats (or
    STEP.last), each note's length past its hold by the overlap and six time constants (the release takes it, not
    its own end); its level STEP.level of a chord's (STEP.accent for a first or last note), the tune at a chord's upper notes' level
    and a bass under it at the bass's; and the note two before
    already below THREE_AT_ONCE_DB when it starts: let go at the note before's start plus the overlap."""
    bad = []
    shape, given = s["shape"] or {}, s["given"]
    hold = STEP["last"] if shape.get("last") else shape.get("beats", 1) * STEP["beat"]
    want_rel = [{"after": STEP["overlap"], "tau": STEP["tau"]}] + ([{"after": STEP["last"], "tau": STEP["lastTau"]}] if shape.get("last") else [])
    if s["stopped"] or s["released"] != want_rel:
        bad.append(f"{what}: stopped {s['stopped']} (fade {s['fade']}), released {s['released']}, where the note before is "
                   f"let go under the damper {want_rel}, never stopped")
    length = hold + STEP["overlap"] + 6 * STEP["tau"]
    factor = STEP["accent"] if shape.get("first") or shape.get("last") else STEP["level"]
    want = [(m, 0, round(length, 9), round(factor * GUIDE_SYNTH_LEVELS[1 if i == len(given) - 1 else 0], 9)) for i, m in enumerate(given)]
    got = [(n["midi"], n["delay"], round(n["seconds"], 9), round(n["level"], 9)) for n in s["notes"]]
    if got != want:
        bad.append(f"{what}: played {got} (midi, delay, seconds, level), where a step of shape {shape} is {want}")
    if before is not None and earlier is not None:
        let_go = before["at"] + GUIDE_AHEAD + STEP["overlap"]   # when the note two before was let go
        level_db = 20 * math.log10(math.exp(-(s["at"] + GUIDE_AHEAD - let_go) / STEP["tau"]))
        if level_db > THREE_AT_ONCE_DB:
            bad.append(f"{what}: the note two before is at {level_db:.1f} dB when it starts: three notes at once")
    return bad


def scale_shape_bad(where: str, strikes: list[dict]) -> list[str]:
    """A scale played by one press (its steps, GuideSound.step): home first, alone (no low bass under it), marked first and
    held one beat as the others (no longer first note); each next note struck when the one before has
    been held its beats (STEP.beat each), and only the last marked last (held STEP.last and left to ring)."""
    steps = [s for s in strikes if s["how"] == "step"]
    if not steps:
        return []
    shapes = [s["shape"] or {} for s in steps]
    hold = [STEP["last"] if sh.get("last") else sh.get("beats", 1) * STEP["beat"] for sh in shapes]
    gaps = [round(b["at"] - a["at"], 6) for a, b in zip(steps, steps[1:], strict=False)]
    first_ok = len(steps[0]["given"]) == 1 and shapes[0].get("first") and shapes[0].get("beats", 1) == 1
    if not first_ok or [bool(sh.get("last")) for sh in shapes] != [False] * (len(steps) - 1) + [True] \
            or gaps != [round(h, 6) for h in hold[:-1]]:
        return [f"{where}: a scale of {len(steps)} notes shaped {shapes}, {gaps} s apart, where home, one note with no bass, is marked first "
                f"and held one beat, each note its beats of {STEP['beat']} s, and only the last is marked last"]
    return []


def arp_bad(where: str, strikes: list[dict], until: float | None) -> tuple[list[str], float | None]:
    """The strikes of one press with the Chords menu on arpeggios: a chord (3 notes or more) played bass first, then
    the others from the lowest up, each started a step after the one before (at most ARP_STEP, the last by
    ARP_SPREAD of the chord's length), all ending together at its end; one or two notes struck together for the
    length given; the player stopped by a strike exactly when the arpeggio before it (`until`: when the one before
    the press starts its last note) was still starting notes; a step of a melody (GuideSound.step, a scale played)
    as step_bad says. Also gives when the last arpeggio starts its last note."""
    bad = []
    for k, s in enumerate(strikes):
        given, notes, length = s["given"], s["notes"], s["seconds"]
        what = f"{where}: strike {k} {given}"
        if s["how"] == "step":
            steps_before = [x for x in strikes[:k] if x["how"] == "step"]
            bad += step_bad(what, s, steps_before[-1] if steps_before else None,
                            steps_before[-2] if len(steps_before) > 1 else None)
            until = None
            continue
        running = until is not None and s["at"] < until - 1e-9
        if s["stopped"] != running:
            bad.append(f"{what}: {'stopped' if s['stopped'] else 'not stopped'} (fade {s['fade']}), a "
                       f"strike with the arpeggio before {'still starting' if running else 'over'}")
        if len(given) < 3:
            if [(n["midi"], n["delay"], n["seconds"]) for n in notes] != [(m, 0, length) for m in given]:
                bad.append(f"{what}: one or two notes, played {notes}, not together for {length} s")
            until = None
            continue
        order = [n["midi"] for n in notes]
        if order != [given[0], *sorted(given[1:])]:
            bad.append(f"{what}: played in the order {order}, not the bass then the others rising")
        delays = [n["delay"] for n in notes]
        steps = [b - a for a, b in zip(delays, delays[1:], strict=False)]
        if delays[:1] != [0] or any(d <= 0 or d > ARP_STEP + 1e-9 for d in steps) or delays[-1] > ARP_SPREAD * length + 1e-9:
            bad.append(f"{what}: started at {delays}, not rising by at most {ARP_STEP} s within half of {length} s")
        if any(abs(n["delay"] + n["seconds"] - length) > 1e-9 for n in notes):
            bad.append(f"{what}: the notes end at {[n['delay'] + n['seconds'] for n in notes]}, not together at {length} s")
        until = s["at"] + GUIDE_AHEAD + delays[-1]
    return bad, until


def pads_follow_bad(where: str, strikes: list[dict], shown: list[dict]) -> list[str]:
    """The on-screen Exquis follows the sound: each chord shown on it as it is struck (the same notes, the same moment)
    is handed the onsets its notes were played at, each note in the order played and at the player's `ahead` plus its
    delay (GuideExquis.show's options.onsets, from which the pads light, docs/guide_exquis.js)."""
    for s in shown:
        same = [k for k in strikes if k["given"] == s["notes"] and abs(k["at"] - s["at"]) < 1e-9 and k["notes"]]
        if not same:
            continue
        played = [(n["midi"], round(GUIDE_AHEAD + n["delay"], 6)) for n in same[-1]["notes"]]
        handed = [(o["midi"], round(o["at"], 6)) for o in s["onsets"] or []]
        if handed != played:
            return [f"{where}: chord {s['notes']} played at {played}, its pads handed {handed}"]
    return []


def sequence_lit_bad(where: str, r: dict) -> list[str]:
    """A sequence of chords played (a press marked data-seq that plays more than one): as each chord sounds, its
    figure marks something sounding (.snd or .now: the chord's triangles, its notes, its chip or cell), and when one of
    those says a chord (data-chord, data-c, data-root and data-min, an aria-label) the chord sounding is among them (on
    the sketchpad, the only one); once
    the sequence is over (no chord for 3 s), nothing of the figure is marked sounding (a loop playing round is not over)."""
    for i, (chord, marks) in enumerate(zip(r["chords"], r["marks"], strict=True)):
        said = [m for m in marks if m]
        if not marks:
            return [f"{where}: chord {i + 1} ({chord}) sounds with nothing of the figure lit"]
        # the sketchpad lights the chord sounding only (its tile, its place on the map); other figures may light more
        # (otherkeys.html's cadences: the key too)
        if said and ":" not in chord and (chord not in said or r["page"] == "sketch.html" and set(said) != {chord}):
            return [f"{where}: chord {i + 1} ({chord}) sounds while the figure lights {said}"]
    if r["quiet"] is not None and r["quiet"] > 3 and r["after"]:
        return [f"{where}: after the sequence, still lit as sounding: {r['after']}"]
    return []


def near_lit_bad(where: str, r: dict) -> list[str]:
    """keys.html's figure 3 pressed: Play plays the home cadence (four chords), then the key picked's when one other
    is picked, its words saying which ("Play home (C major)", "Play C major, then G major"), and as each chord sounds
    it alone is lit in the rows of cadences (.now, in order 0, 1, ...) and its key alone on the grid (.snd: home for
    the first four, the key picked after); a chord of those rows tapped plays it alone, lit."""
    played, lit = r["chords"], r["lit"]
    if r["kind"] == "button" and r["label"].startswith("Play"):
        if len(played) not in (4, 8) or (len(played) == 8) != (", then " in r["label"]) or (len(played) == 4) != r["label"].startswith("Play home ("):
            return [f"{where}: plays {played}, its button saying {r['label']!r}"]
        want = [{"now": [i], "sounding": [played[0] if i < 4 else played[4]]} for i in range(len(played))]
        if lit != want:
            return [f"{where}: lit as it plays {lit}, not each chord in turn with its key ({want})"]
    elif r["kind"] == "button" and len(played) == 1 and lit[0]["now"] and len(lit[0]["now"]) != 1:
        return [f"{where}: a chord of the cadences tapped lights {lit[0]}"]
    return []


# what a press that must leave the grid where it is says: a tap, a sequence, a play, a "go", a step of a progression
PLAY_OR_GO = re.compile(r"^(Play|Hear|Go to|go$|▶|◀|Stop|The chord before|The next chord)")


CHAINS_FIG_SPLITS = (["rg-fig", "cy-fig", "hp-fig", "tr-fig"], ["dc-fig", "tw-fig", "ap-fig", "to-fig", "mi-fig"])


def check_taps(node: str, docs: Path, workers: int = JOBS) -> tuple[list[str], int, str]:
    """The figures of the theory guide's pages pressed in Node (scripts/guide_taps.mjs, see "taps" above): what a
    press plays, the key's home chord marked on every drawing after it, and the grid left where it was."""
    runner = ROOT / "scripts" / "guide_taps.mjs"
    if not (ROOT / "node_modules" / "happy-dom").exists():
        return ["the figures' taps need happy-dom: run `npm ci` once"], 1, ""
    raw_runs = []
    for r in TAP_RUNS + TAP_ARP_RUNS:
        if r["page"] == "chains.html" and "figs" not in r:
            for figs in CHAINS_FIG_SPLITS:
                raw_runs.append({**r, "figs": figs})
        else:
            raw_runs.append(r)
    runs = [{**r, "index": i} for i, r in enumerate(raw_runs)]
    # the runs split among copies of the runner side by side (each page loaded afresh, so no run sees another's): the
    # costly ones first, each to the copy with the least to do so far; the presses put back in the runs' order
    jobs = max(1, min(workers, len(runs)))
    shares: list[list[dict]] = [[] for _ in range(jobs)]
    load = [0] * jobs
    def cost(r):
        base = TAP_COST.get(r["page"], 1)
        return max(1, base // 2) if r.get("figs") else base
    for r in sorted(runs, key=lambda r: -cost(r)):
        j = load.index(min(load))
        shares[j].append(r)
        load[j] += cost(r)

    def part(share):
        return subprocess.run([node, "--no-warnings", str(runner)], input=json.dumps({"docs": str(docs), **shared_files(docs), "runs": share}),
                              capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    with ThreadPoolExecutor(jobs) as pool:
        dones = list(pool.map(part, shares))
    failed = [d for d in dones if d.returncode]
    if failed:
        return [f"scripts/guide_taps.mjs failed (code {d.returncode}): {d.stderr.strip()[-400:]}" for d in failed], len(failed), ""
    got = sorted((r for d in dones for r in json.loads(d.stdout)), key=lambda r: r["run"])
    bad: list[str] = []
    n = 0
    seen = {(r["page"], r["fig"]) for r in got}
    run, until = None, None   # the arpeggio struck last on the page loaded
    for r in got:
        if r["run"] != run:
            run, until = r["run"], None
        where = (f"docs/{r['page']} in {SHARP_NAMES[r['key']['tonic']]} {'minor' if r['key']['minor'] else 'major'}"
                 f"{', ' + r['setup'][0] if r['setup'] else ''}, #{r['fig']}, {r['kind']} {r['label']!r}")
        n += 1
        if r.get("error"):
            bad.append(f"{where}: {r['error']}")
            continue
        played = r["played"]
        if r.get("mode") == "arpeggio":
            n += 1
            arp, until = arp_bad(f"{where}, arpeggios", r["strikes"], until)
            arp += pads_follow_bad(f"{where}, arpeggios", r["strikes"], r["shown"])
            arp += scale_shape_bad(f"{where}, arpeggios", r["strikes"])
            bad += arp
            if r["tapped"] and len(r["strikes"]) != 1:
                bad.append(f"{where}, arpeggios: a tap strikes {len(r['strikes'])} times, not its one chord once")
        if r["tapped"] and r["chords"] != [r["tapped"]]:
            bad.append(f"{where}: plays {played}, not the one chord tapped ({r['tapped']})")
        elif not r["seq"] and len(played) > 1:
            bad.append(f"{where}: plays {played}, where a press not marked as a sequence (data-seq) plays one chord")
        if r["fig"] == "kn-fig":
            n += 1
            bad += near_lit_bad(where, r)
        if r["seq"] and len(played) > 1:
            n += 1
            bad += sequence_lit_bad(where, r)
        # on the page of keys no press moves the grid: a new mode, chord or loop only changes the light
        fixed = r["kind"] == "tap" or r["seq"] or PLAY_OR_GO.match(r["label"]) or r["page"] in ("keys.html", "otherkeys.html")
        for d in r["drawings"]:
            svg = f"#{d['svg']}" if d["svg"] else "its drawing"
            if d["unread"]:
                bad.append(f"{where}: {d['unread']} triangles of {svg} say no chord (data-chord)")
            if d["homes"] and (d["marked"] != d["homes"] or d["wrong"] or d["marks"] != d["outlined"]):
                bad.append(f"{where}: after it {svg} marks {d['marked']} of the {d['homes']} triangles of the home chord "
                           f"({d['marks']} outlines for {d['outlined']}; marked wrongly: {d['wrong']})")
            elif not d["homes"] and d["marked"]:
                bad.append(f"{where}: after it {svg} marks {d['marked']} triangles as the home chord, which it does not hold")
            if fixed and not d["same"]:
                bad.append(f"{where}: the grid of {svg} moves")
            if r["fig"] == "cc-fig" and r["kind"] == "tap" and not d["onSame"]:
                bad.append(f"{where}: a tap moves the chord you are on (only \"go\" does)")
    for need in (("change.html", "cc-fig"), ("change.html", "mv-flips"), ("chains.html", "mi-fig"), ("chains.html", "tr-fig"), ("shapes.html", "sb-fig"),
                 ("keys.html", "ka-fig"), ("keys.html", "kb-fig"), ("otherkeys.html", "kn-fig"), ("otherkeys.html", "pv-fig"), ("loops.html", "playground"),
                 ("chords.html", "all-chords"),
                 ("notes.html", "clock-fig"), ("notes.html", "key-fig"), ("notes.html", "fifths-fig"),
                 ("chords.html", "tri-fig"), ("chords.html", "key-chords-fig"), ("loops.html", "make-fig"),
                 ("loops.html", "num-fig"), ("keys.html", "pin-fig"), ("keys.html", "modes-fig"), ("sketch.html", "sk-fig"),
                 ("sketch.html", "try-fig")):
        n += 1
        if need not in seen:
            bad.append(f"docs/{need[0]}: the figure #{need[1]} was not pressed")
    return bad, n, f"{len(got)} presses in {len(seen)} figures"


SHAPES_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, names, shapes, sevenths, paths, tensions, ladders, uppers, bars, blues } = JSON.parse(input);
  const Theory = require(theory);
  // the page's own figures (docs/shapes.html: A and B; docs/jazz.html: J1 to J5; docs/blues.html: B1 to B3), each list
  // run on the page that holds its figure
  const f = new Function("Theory", code + "\nreturn { " + ["shapeFigure", "seventhFigure", "progressionFigure", "tensionFigure", "ladderFigure", "upperFigure",
    "barsFigure", "blueFigure"].map((n) =>
    `${n}: typeof ${n} === "undefined" ? null : ${n}`).join(", ") + " };")(Theory);
  const patches = [], patchIdx = new Map();
  const intern = (fig) => {
    if (!fig || fig.patch === undefined) return fig;
    const k = JSON.stringify(fig.patch);
    let id = patchIdx.get(k);
    if (id === undefined) { id = patches.length; patchIdx.set(k, id); patches.push(fig.patch); }
    return { ...fig, patch: id };
  };
  process.stdout.write(JSON.stringify({
    patches,
    shapes: shapes.map(([c, at, tonic, minor]) => intern(f.shapeFigure(c, at, tonic, minor, names))),
    sevenths: sevenths.map(([c, at, measure, tonic, minor]) => intern(f.seventhFigure(c, at, measure, tonic, minor, names))),
    paths: paths.map(([p, tonic, minor]) => intern(f.progressionFigure([...Theory.PROGRESSIONS, ...Theory.FORMS][p], tonic, minor, names))),
    tensions: tensions.map(([c, tonic, minor]) => intern(f.tensionFigure(c, tonic, minor, names))),
    ladders: ladders.map(([i, tonic, minor]) => intern(f.ladderFigure(Theory.TABLES.variations.starts[i], tonic, minor, names))),
    uppers: uppers.map(([k, tonic, minor]) => intern(f.upperFigure(k, tonic, minor, names))),
    bars: bars.map(([i, tonic]) => intern(f.barsFigure(Theory.BLUES_FORMS[i], tonic, names))),
    blues: blues.map(([c, tonic, scale]) => intern(f.blueFigure(c, tonic, scale, names))) }));
});
"""
# The shared pieces the pure figures of the three pages need, docs/theory_pages.js's gridNote and shapeGrid (the patch,
# where a chord is drawn on it, the voices in words), then each page's own
SHAPE_GRID = r"^  const shapeGrid = .*?^  }\)\(\);$"
GRID_NAMES = "\n  const { SH, gridPatch, place, nearNote, CENTRE, voicesText, size } = shapeGrid;"
SHAPES_CONSTS = ("triadName",)
SHAPES_FUNCTIONS = ("shapeFigure", "seventhFigure")
# The Jazz tab's (docs/jazz.html, figure J1, moved there from the page of shapes): its own figures
JAZZ_CONSTS = ("list", "VT", "RUNG_LABELS")
JAZZ_FUNCTIONS = ("progressionFigure", "tensionFigure", "ladderFigure", "upperFigure")
# The Blues tab's (docs/blues.html, figures B1 to B3): its two pure figures
BLUES_CONSTS = ("list",)
BLUES_FUNCTIONS = ("barsFigure", "blueFigure")
SHAPE_MEASURES = {"halfSteps": "half_steps", "kept": "kept"}


def check_shapes_page(node: str, docs: Path) -> dict[str, tuple[list[str], int, str]]:
    """The page of shapes (docs/shapes.html): its own shapeFigure and seventhFigure, and the Jazz tab's progressionFigure
    (docs/jazz.html), each cut from its page with gridNote, gridPatch, place and the patch SH_BOX and run in Node with
    theory.js, against
    hearsight/shapes.py. "shapes": every shape on every root in the 24 keys, put near the middle (and near a corner in C
    major and A minor):
    the notes, name, chords of the same notes, triads inside, twin, image in the key's mirror (the home note and its
    fifth swapped) and the notes turned over; the drawing: the root on a copy of its note, no copy that fits nearer
    the place asked (rows weighing 3), every note of shapes.footprint at its place by the grid's own steps and on the
    patch, the triangles of shapes.triangles with their triads, the lines and ringed notes. "sevenths": from each
    chord of four notes under both measures in C major, and from the home chord's m7 or maj7 in the 24 keys: the groups and rows of shapes.ranked with each row's notes kept, half steps, largest voice, voices
    (triads.voices), numeral and borrowing in the key (shapes.key_chord), other names among the four-note shapes,
    and a drawing that fits. "shape paths" (Jazz): each preset in the 24 keys: shapes.progression's chords with their
    numerals in the major key and guide tones (shapes.guide_tones), each drawn on the patch near the one before, the
    moves of shapes.steps and of shapes.guide_steps, the words, the key's own sevenths (shapes.key_sevenths). For all three, the patch the key's: one grid for every chord of a
    key (only the light moves), every triangle's corners its triad's notes."""
    from hearsight import shapes  # noqa: PLC0415
    text = theory_text(docs)
    page = guide_page(docs, "shapes.html")
    jazz = guide_page(docs, "jazz.html")
    blues = guide_page(docs, "blues.html")
    kinds = ("shapes", "sevenths", "shape paths", "blues")
    grid_parts = [re.search(FUNCTION.format("gridNote"), text, re.M | re.S), re.search(SHAPE_GRID, text, re.M | re.S)]
    cut = {}
    for name, whole, consts, functions in (("shapes.html", page, SHAPES_CONSTS, SHAPES_FUNCTIONS),
                                           ("jazz.html", jazz, JAZZ_CONSTS, JAZZ_FUNCTIONS),
                                           ("blues.html", blues, BLUES_CONSTS, BLUES_FUNCTIONS)):
        parts = grid_parts + [re.search(rf"^  const {c} = .*$", whole, re.M) for c in consts]
        parts += [re.search(FUNCTION.format(f), whole, re.M | re.S) for f in functions]
        if not all(parts):
            wanted = ("gridNote", "shapeGrid", *consts, *functions)
            missing = [n for n, m in zip(wanted, parts, strict=True) if not m]
            return {k: ([f"docs/{name}: no {', '.join(missing)} in its main script or docs/theory_pages.js"], 1, "") for k in kinds}
        cut[name] = "\n".join(m.group(0) for m in parts[:2]) + GRID_NAMES + "\n" + "\n".join(m.group(0) for m in parts[2:])
    names = list(SHARP_NAMES)
    keys = [(t, minor) for t in range(12) for minor in (False, True)]
    corner = [5, 3]
    shape_cases = [((r, s), at, t, minor) for t, minor in keys for s in shapes.SHAPES for r in range(12)
                   for at in ([0, 0], corner) if at != corner or t in (0, 9)]
    seventh_cases = [((r, s), [0, 0], m, 0, False) for s in shapes.FOUR for r in range(12) for m in SHAPE_MEASURES]
    seventh_cases += [((t, "m7" if minor else "maj7"), [0, 0], m, t, minor) for t, minor in keys for m in SHAPE_MEASURES]
    path_cases = [(p, t, minor) for t, minor in keys for p in range(len(shapes.PROGRESSIONS + shapes.FORMS))]
    got: dict = {}
    tension_cases = [([int(k.chord.root), k.chord.shape], t, minor) for t, minor in keys
                     for k in shapes.key_sevenths(PitchClass(t), "minor" if minor else "major")]
    ladder_cases = [(i, t, minor) for t, minor in keys for i in range(len(variations.STARTS))]
    upper_cases = [(k, t, minor) for t, minor in keys for k in range(len(shapes.UPPER_STRUCTURES))]
    bar_cases = [(i, t) for t in range(12) for i in range(len(shapes.BLUES_FORMS))]
    under = sorted({(int(c.root), c.shape) for t in range(12) for f in shapes.BLUES_FORMS
                    for bar in shapes.blues_bars(f, PitchClass(t)) for c in bar})
    blue_cases = [([int(up(PitchClass(t), Interval(d))), "7"], t, sc) for t in range(12) for d in (0, 5, 7)
                  for sc in shapes.BLUES_SCALES]
    blue_cases += [([r, s], 0, sc) for r, s in under for sc in shapes.BLUES_SCALES]
    none = {"shapes": [], "sevenths": [], "paths": [], "tensions": [], "ladders": [], "uppers": [], "bars": [], "blues": []}
    for name, runs in (("shapes.html", none | {"shapes": shape_cases, "sevenths": seventh_cases}),
                       ("jazz.html", none | {"paths": path_cases, "tensions": tension_cases, "ladders": ladder_cases,
                                             "uppers": upper_cases}),
                       ("blues.html", none | {"bars": bar_cases, "blues": blue_cases})):
        done = subprocess.run([node, "-e", SHAPES_RUNNER], input=json.dumps({
            "code": cut[name], "theory": shared_files(docs)["theory"], "names": names, **runs}),
            capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        if done.returncode:
            return {k: ([f"docs/{name}'s figures failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, "")
                    for k in kinds}
        got |= {k: v for k, v in json.loads(done.stdout).items() if v}
    box = (-6, 6, -3, 3)

    def grid(tonic: int, at: list[int]) -> PitchClass:   # the note at [x, y] of the key's grid, by pads.note's steps
        return pads.note("tonnetz", PitchClass(tonic), ((at[0] + at[1]) // 2, (at[1] - at[0]) // 2))

    def inside(at: list[int]) -> bool:
        return (at[0] - at[1]) % 2 == 0 and box[0] <= at[0] <= box[1] and box[2] <= at[1] <= box[3]

    def as_grid(p: tuple[int, int], at: list[int]) -> list[int]:
        return [at[0] + p[0] - p[1], at[1] + p[0] + p[1]]

    def patch_bad(where: str, patch: dict, tonic: int) -> list[str]:
        bad = []
        if [patch["box"][k] for k in ("left", "right", "bottom", "top")] != list(box):
            bad.append(f"{where}: the patch's box is {patch['box']}")
        for n in patch["notes"]:
            if not inside(n["at"]) or n["pc"] != grid(tonic, n["at"]):
                bad.append(f"{where}: the patch's note {n} is not the grid's")
        for tri in patch["tris"]:
            want = sorted(int(x) for x in triads.notes(triads.Triad(PitchClass(tri["root"]), not tri["min"])))
            if sorted(int(grid(tonic, a)) for a in tri["corners"]) != want or not all(inside(a) for a in tri["corners"]):
                bad.append(f"{where}: the patch's triangle {tri} holds other notes than its chord's")
        return bad

    memo: dict = {}
    drawn: dict[str, tuple] = {}   # each shape's footprint, ringed notes, triangles and lines, worked out once

    @functools.cache   # asked again for every place a shape is asked near
    def fitting(tonic: int, c: shapes.Chord) -> list[list[int]]:
        """The places of the box where `c`'s root lies and its whole footprint fits."""
        offs = drawing(c.shape)[0]
        return [[x, y] for y in range(box[3], box[2] - 1, -1) for x in range(box[0], box[1] + 1)
                if inside([x, y]) and grid(tonic, [x, y]) == c.root and all(inside(as_grid(o, [x, y])) for o in offs)]

    def drawing(shape: str) -> tuple:
        if shape not in drawn:
            drawn[shape] = (shapes.footprint(shape), shapes.ringed(shape), shapes.triangles(shape), shapes.lines(shape))
        return drawn[shape]

    def foot_bad(where: str, foot: dict, c: shapes.Chord, tonic: int, prefer: list[int] | None) -> list[str]:
        at, (offs, rings, tris_of, lines_of) = foot["at"], drawing(c.shape)
        if at is None or not inside(at) or grid(tonic, at) != c.root:
            return [f"{where}: the root drawn at {at}, not on a copy of {names[c.root]}"]
        bad = []
        if prefer is not None:
            fits = fitting(tonic, c)
            d = lambda q: (q[0] - prefer[0]) ** 2 + 3 * (q[1] - prefer[1]) ** 2  # noqa: E731
            if d(at) != min(map(d, fits)):
                bad.append(f"{where}: drawn at {at}, but {min(fits, key=d)} fits nearer {prefer}")
        want = [{"pc": int(x), "at": as_grid(o, at), "root": i == 0, "ringed": o in rings}
                for i, (x, o) in enumerate(zip(shapes.notes(c), offs, strict=True))]
        if foot["notes"] != want or not all(inside(n["at"]) and grid(tonic, n["at"]) == n["pc"] for n in want):
            bad.append(f"{where}: the drawing's notes {foot['notes']}, not shapes.footprint's {want}")
        tris = sorted((" ".join(sorted(",".join(map(str, as_grid(p, at))) for p in shapes.corners(t))),
                       [int(up(c.root, t.triad.root)), "maj" if t.triad.major else "min"]) for t in tris_of)
        if sorted((t["key"], t["triad"]) for t in foot["tris"]) != tris:
            bad.append(f"{where}: the drawing's triangles {foot['tris']}, not shapes.triangles' {tris}")
        if sorted(map(sorted, foot["lines"])) != sorted(sorted([as_grid(p, at), as_grid(q, at)]) for p, q in lines_of):
            bad.append(f"{where}: the drawing's lines are not shapes.lines'")
        return bad

    def one_grid(name: str, cases: list, figs: list, key_of) -> tuple[list[str], int]:
        by: dict = {}
        for case, fig in zip(cases, figs, strict=True):
            by.setdefault(key_of(case), set()).add(fig["patch"])
        return [f"docs/shapes.html, {name} in {names[k[0]]} {'minor' if k[1] else 'major'}: the grid moves when the chord "
                f"changes ({len(v)} grids)" for k, v in by.items() if len(v) != 1], len(by)

    patches = got["patches"]

    for f in ("same_notes", "twin", "mirror_chord", "triads_in", "ranked", "key_chord"):   # worked out once each here
        memo[f] = functools.cache(getattr(shapes, f))
    moves_of = lambda ms: [{"from": int(m.start), "to": int(m.to), "steps": m.steps, "up": m.up} for m in ms]  # noqa: E731
    out = {}
    # Figure A
    bad, n = [], 0
    for fig, ((r, s), at, t, minor) in zip(got["shapes"], shape_cases, strict=True):
        c, tonic = shapes.Chord(PitchClass(r), s), PitchClass(t)
        where = f"docs/shapes.html, shapeFigure {shapes.name(c)} near {at} in {names[t]} {'minor' if minor else 'major'}"
        n += 1
        image = memo["mirror_chord"](c, tonic, up(tonic, 7))
        own = shapes.names_in(c, tonic, "minor" if minor else "major", names)
        named = lambda d: shapes.name(d, shapes.names_in(d, tonic, "minor" if minor else "major", names))  # noqa: B023, E731
        want = {"name": named(c), "notes": [int(x) for x in shapes.notes(c)], "noteNames": [own[x] for x in shapes.notes(c)],
                "same": [named(d) for d in memo["same_notes"](c)[1:]],
                "inside": [own[x] + {"maj": "", "min": "m", "dim": "°", "aug": "+"}[k] for x, k in memo["triads_in"](c)],
                "twin": memo["twin"](s), "image": image and named(image),
                "turned": [names[x] for x in shapes.mirror(c, tonic, up(tonic, 7))]}
        for k, v in want.items():
            if fig[k] != v:
                bad.append(f"{where}: {k} {fig[k]!r}, not {v!r}")
        bad += foot_bad(where, fig["foot"], c, t, at)
        if r == t and s == shapes.SHAPES[0] and at == [0, 0]:
            bad += patch_bad(where, patches[fig["patch"]], t)
    more, m = one_grid("shapeFigure", shape_cases, got["shapes"], lambda x: (x[2], x[3]))
    out["shapes"] = (bad + more, n + m, f"{len(shape_cases)} drawings")
    # Figure B
    bad, n = [], 0
    four = set(shapes.FOUR)
    for fig, ((r, s), at, measure, t, minor) in zip(got["sevenths"], seventh_cases, strict=True):
        c, mode = shapes.Chord(PitchClass(r), s), "minor" if minor else "major"
        where = f"docs/shapes.html, seventhFigure from {shapes.name(c)} by {measure} in {names[t]} {mode}"
        n += 1
        bad += foot_bad(where, fig["foot"], c, t, at)
        groups = memo["ranked"](c, SHAPE_MEASURES[measure])
        spelled = lambda d: shapes.names_in(d, PitchClass(t), mode, names)  # noqa: B023, E731
        named, own = lambda d: shapes.name(d, spelled(d)), spelled(c)  # noqa: B023
        if [len(gr["rows"]) for gr in fig["groups"]] != [len(gr) for gr in groups]:
            bad.append(f"{where}: groups of {[len(gr['rows']) for gr in fig['groups']]}, not shapes.ranked's {[len(gr) for gr in groups]}")
            continue
        for gr, want in zip(fig["groups"], groups, strict=True):
            if gr["distance"] != shapes.distance(want[0], SHAPE_MEASURES[measure]):
                bad.append(f"{where}: a group's distance {gr['distance']}")
            for row, x in zip(gr["rows"], want, strict=True):
                k = memo["key_chord"](x.chord, PitchClass(t), mode)
                exp = {"chord": [int(x.chord.root), x.chord.shape], "kept": [int(y) for y in x.kept], "halfSteps": x.half_steps,
                       "largest": x.largest, "moves": moves_of(x.moves), "numeral": k.numeral, "borrowed": k.borrowed,
                       "name": named(x.chord), "also": [named(d) for d in memo["same_notes"](x.chord)[1:] if d.shape in four],
                       "voices": ", ".join(f"{own[m.start]}→{spelled(x.chord)[m.to]} {'↑' if m.up else '↓'}{STEP_SIZES[m.steps]}" for m in x.moves)}
                for key, v in exp.items():
                    if row[key] != v:
                        bad.append(f"{where}, row {row['name']}: {key} {row[key]!r}, not {v!r}")
                if not all(inside(p["at"]) for p in row["foot"]["notes"]) or grid(t, row["foot"]["at"]) != x.chord.root:
                    bad.append(f"{where}, row {row['name']}: its drawing does not fit the patch")
        if fig["numeral"] != memo["key_chord"](c, PitchClass(t), mode).numeral:
            bad.append(f"{where}: numeral {fig['numeral']}")
    more, m = one_grid("seventhFigure", seventh_cases, got["sevenths"], lambda x: (x[3], x[4]))
    out["sevenths"] = (bad + more, n + m, f"{len(seventh_cases)} figures")
    # Figure J1 (Jazz)
    bad, n = [], 0
    for fig, (p, t, minor) in zip(got["paths"], path_cases, strict=True):
        pr, tonic = (shapes.PROGRESSIONS + shapes.FORMS)[p], PitchClass(t)
        where = f"docs/jazz.html, progressionFigure {pr.name} in {names[t]} {'minor' if minor else 'major'}"
        n += 1
        cs = shapes.progression(pr, tonic)
        if fig["name"] != pr.name or [c["chord"] for c in fig["chords"]] != [[int(c.root), c.shape] for c in cs]:
            bad.append(f"{where}: the chords {[c['chord'] for c in fig['chords']]}")
            continue
        spelled = [shapes.names_in(c, tonic, "major", names) for c in cs]
        for i, (row, c) in enumerate(zip(fig["chords"], cs, strict=True)):
            k = memo["key_chord"](c, tonic, "major")
            if (row["name"], row["numeral"], row["borrowed"]) != (shapes.name(c, spelled[i]), k.numeral, k.borrowed):
                bad.append(f"{where}: chord {i + 1} {row['name']} {row['numeral']} {row['borrowed']}")
            if row["guides"] != [int(x) for x in shapes.guide_tones(c)]:
                bad.append(f"{where}: chord {i + 1}'s guide tones {row['guides']}, not shapes.guide_tones'")
            bad += foot_bad(f"{where}, chord {i + 1}", row["foot"], c, t, fig["chords"][i - 1]["foot"]["at"] if i else [0, 0])
        for i, (mv, x) in enumerate(zip(fig["moves"], shapes.steps(pr, tonic), strict=True)):
            exp = {"kept": [int(y) for y in x.kept], "halfSteps": x.half_steps, "largest": x.largest, "moves": moves_of(x.moves)}
            said = [f"{spelled[i][m.start]}→{spelled[i + 1][m.to]} {'↑' if m.up else '↓'}{STEP_SIZES[m.steps]}" for m in x.moves]
            if any(mv[k] != v for k, v in exp.items()) or f"{x.half_steps} half step" not in mv["words"] or \
                    not all(v in mv["words"] for v in said):
                bad.append(f"{where}: the move {mv['words']!r}, not shapes.steps' {exp}")
        for i, (mv, ms) in enumerate(zip(fig["guideMoves"], shapes.guide_steps(pr, tonic), strict=True)):
            a, b = shapes.guide_tones(cs[i]), shapes.guide_tones(cs[i + 1])
            said = [f"{spelled[i][m.start]}→{spelled[i + 1][m.to]} {'↑' if m.up else '↓'}{STEP_SIZES[m.steps]}" for m in ms]
            if mv["moves"] != moves_of(ms) or mv["kept"] != [int(x) for x in a if x in b] or not all(v in mv["words"] for v in said):
                bad.append(f"{where}: the guide tones' move {mv['words']!r}, not shapes.guide_steps' {moves_of(ms)}")
        own = [([int(k.chord.root), k.chord.shape], k.numeral) for k in shapes.key_sevenths(tonic, "minor" if minor else "major")]
        if [(k["chord"], k["numeral"]) for k in fig["own"]] != own:
            bad.append(f"{where}: the key's sevenths {fig['own']}")
        bad += patch_bad(where, patches[fig["patch"]], t)
    more, m = one_grid("progressionFigure", path_cases, got["paths"], lambda x: (x[1], x[2]))
    # Figure J2 (Jazz): each of the key's sevenths, its tensions and their places
    for fig, (c, t, minor) in zip(got["tensions"], tension_cases, strict=True):
        n += 1
        chord, mode = shapes.Chord(PitchClass(c[0]), c[1]), "minor" if minor else "major"
        where = f"docs/jazz.html, tensionFigure {shapes.name(chord)} in {names[t]} {mode}"
        want = shapes.key_tensions(chord, PitchClass(t), mode)
        got_ts = fig["tensions"]
        if want is None or got_ts is None or [(x["note"], x["name"], x["avoid"]) for x in got_ts] != \
                [(int(w.note), w.name, w.avoid) for w in want]:
            bad.append(f"{where}: tensions {got_ts}, not shapes.key_tensions' {want}")
            continue
        bad += foot_bad(where, fig["foot"], chord, t, [0, 0])
        root = fig["foot"]["at"]
        for x in got_ts:
            d = lambda q: (q[0] - root[0]) ** 2 + 3 * (q[1] - root[1]) ** 2  # noqa: E731
            fits = [[a, b] for b in range(box[3], box[2] - 1, -1) for a in range(box[0], box[1] + 1)
                    if inside([a, b]) and grid(t, [a, b]) == x["note"]]
            if x["at"] not in fits or d(x["at"]) != min(map(d, fits)):
                bad.append(f"{where}: the tension {x['name']} drawn at {x['at']}, not the nearest copy of its note")
        if all(not x["avoid"] for x in got_ts) != ("no avoid note" in fig["say"]):
            bad.append(f"{where}: the words {fig['say']!r} do not say its avoid notes")
    # Figure J3 (Jazz): each start up the ladder in the 24 keys, against variations.ladder written from the major home
    for fig, (i, t, minor) in zip(got["ladders"], ladder_cases, strict=True):
        n += 1
        st = variations.STARTS[i]
        home = next(PitchClass(h) for h in range(12) if up(PitchClass(h), moves.MINOR_HOME) == t) if minor else PitchClass(t)
        where = f"docs/jazz.html, ladderFigure {st.name} in {names[t]} {'minor' if minor else 'major'}"
        want = variations.ladder(st.tri, st.minor, st.loop)
        if [r["id"] for r in fig["rungs"]] != [r.id for r in want]:
            bad.append(f"{where}: rungs {[r['id'] for r in fig['rungs']]}")
            continue
        for r, w in zip(fig["rungs"], want, strict=True):
            chords = [[int(up(home, c.root)), c.quality] for c in w.chart]
            if [c["chord"] for c in r["chords"]] != chords or [k for k, c in enumerate(r["chords"]) if c["added"]] != list(w.changed):
                bad.append(f"{where}, {r['id']}: {[c['chord'] for c in r['chords']]}, not variations.ladder's {chords} {w.changed}")
                continue
            own_names = [shapes.name(x, shapes.names_in(x, home, "major", names)) for x in (shapes.Chord(PitchClass(a), q) for a, q in chords)]
            if [c["name"] for c in r["chords"]] != own_names:
                bad.append(f"{where}, {r['id']}: the names {[c['name'] for c in r['chords']]}, not {own_names}")
            for k, c in enumerate(r["chords"]):
                bad += foot_bad(f"{where}, {r['id']} chord {k + 1}", c["foot"], shapes.Chord(PitchClass(c["chord"][0]), c["chord"][1]), t,
                                r["chords"][k - 1]["foot"]["at"] if k else [0, 0])
        bad += patch_bad(where, patches[fig["patch"]], t)
    # Figure J5 (Jazz): the nine upper structures over the key's V7 in the 24 keys, against shapes.upper_structures
    for fig, (k, t, minor) in zip(got["uppers"], upper_cases, strict=True):
        n += 1
        root = up(PitchClass(t), Interval(7))
        u = shapes.upper_structures(root)[k]
        where = f"docs/jazz.html, upperFigure {u.label} in {names[t]} {'minor' if minor else 'major'}"
        if (fig["label"], fig["dom"], fig["triad"], fig["tensions"], fig["names"]) !=                 (u.label, [int(root), "7"], [int(u.triad.root), u.triad.shape], [int(x) for x in u.tensions], u.names):
            bad.append(f"{where}: {fig['label']} {fig['triad']} {fig['tensions']}, not shapes.upper_structures' {u}")
            continue
        bad += foot_bad(f"{where}, the dominant", fig["domFoot"], shapes.Chord(root, "7"), t, [0, 0])
        bad += foot_bad(f"{where}, the triad", fig["triadFoot"], u.triad, t, fig["domFoot"]["at"])
        own = shapes.names_in(u.triad, PitchClass(t), "minor" if minor else "major", names)   # the triad's: C♯ in A over G7
        if not all(f"{nm} ({own[int(x)]})" in fig["say"] for nm, x in zip(u.names, u.tensions, strict=True)):
            bad.append(f"{where}: the words {fig['say']!r} do not name what it adds")
        bad += patch_bad(where, patches[fig["patch"]], t)
    if len(re.findall(r'class="unheard"', page)) < 2 or 'class="unheard"' not in jazz:
        bad.append("docs/shapes.html or jazz.html: a figure without its mark not yet heard")
    if ".sh-wrap svg .mv-dots { pointer-events: auto; }" not in page:   # the other figures' dots let clicks through
        bad.append("docs/shapes.html: its notes are not buttons (the shared .mv-dots pass clicks through)")
    out["shape paths"] = (bad + more, n + m + 1, f"{len(path_cases)} figures")
    # Figures B1 and B3 (Blues): every form on the 12 home notes, against shapes.blues_bars and key_chord
    bad, n = [], 0
    for fig, (i, t) in zip(got["bars"], bar_cases, strict=True):
        n += 1
        f, tonic = shapes.BLUES_FORMS[i], PitchClass(t)
        where = f"docs/blues.html, barsFigure {f.name} on {names[t]}"
        want = shapes.blues_bars(f, tonic)
        if fig["name"] != f.name or [[c["chord"] for c in bar] for bar in fig["bars"]] != \
                [[[int(c.root), c.shape] for c in bar] for bar in want]:
            bad.append(f"{where}: the bars {[[c['chord'] for c in bar] for bar in fig['bars']]}, not shapes.blues_bars'")
            continue
        flat = [c for bar in fig["bars"] for c in bar]
        for k, (row, c) in enumerate(zip(flat, [c for bar in want for c in bar], strict=True)):
            if (row["name"], row["numeral"]) != (shapes.name(c, shapes.names_in(c, tonic, "major", names)), memo["key_chord"](c, tonic, "major").numeral):
                bad.append(f"{where}: chord {k + 1} {row['name']} {row['numeral']}")
            bad += foot_bad(f"{where}, chord {k + 1}", row["foot"], c, t, flat[k - 1]["foot"]["at"] if k else [0, 0])
        if all(c.shape == "7" for bar in want for c in bar) != fig["say"].startswith("Every chord is a dominant seventh"):
            bad.append(f"{where}: the words {fig['say']!r} do not say whether every chord is a dominant seventh")
        bad += patch_bad(where, patches[fig["patch"]], t)
    more, m = one_grid("barsFigure", bar_cases, got["bars"], lambda x: (x[1], False))
    bad += more
    n += m
    # Figure B2 (Blues): the notes of both blues scales over I7, IV7 and V7 in the 12 keys and over every chord of the
    # forms in C, against shapes.blue_notes; each note of the chord where the drawing has it, another at the nearest copy
    for fig, (c, t, sc) in zip(got["blues"], blue_cases, strict=True):
        n += 1
        chord = shapes.Chord(PitchClass(c[0]), c[1])
        where = f"docs/blues.html, blueFigure {shapes.name(chord)} under the {sc} scale on {names[t]}"
        want = shapes.blue_notes(chord, PitchClass(t), sc)
        if [(x["note"], x["name"], x["role"]) for x in fig["notes"]] != [(int(w.note), w.name, w.role) for w in want]:
            bad.append(f"{where}: notes {fig['notes']}, not shapes.blue_notes' {want}")
            continue
        bad += foot_bad(where, fig["foot"], chord, t, [0, 0])
        root = fig["foot"]["at"]
        own = {n_["pc"]: n_["at"] for n_ in fig["foot"]["notes"]}
        for x in fig["notes"]:
            d = lambda q: (q[0] - root[0]) ** 2 + 3 * (q[1] - root[1]) ** 2  # noqa: E731
            fits = [[a, b] for b in range(box[3], box[2] - 1, -1) for a in range(box[0], box[1] + 1)
                    if inside([a, b]) and grid(t, [a, b]) == x["note"]]
            if x["note"] in own and x["at"] != own[x["note"]]:
                bad.append(f"{where}: the chord's note {x['name']} drawn at {x['at']}, not where the chord has it")
            elif x["note"] not in own and (x["at"] not in fits or d(x["at"]) != min(map(d, fits))):
                bad.append(f"{where}: the note {x['name']} drawn at {x['at']}, not the nearest copy of its note")
        own_names = shapes.names_in(chord, PitchClass(t), "major", names)
        if not all(f"{own_names[w.note]} ({w.name})" in fig["say"] for w in want):
            bad.append(f"{where}: the words {fig['say']!r} do not name its notes as the chord writes them")
        blue = up(chord.root, Interval(4)) in shapes.notes(chord) and any(w.role == "rub" and w.name == "♯9" for w in want)
        if blue != ("the blue third" in fig["say"]):
            bad.append(f"{where}: the words {fig['say']!r} do not name the blue third")
        bad += patch_bad(where, patches[fig["patch"]], t)
    if blues.count('class="unheard"') < 3:
        bad.append("docs/blues.html: a figure without its mark not yet heard")
    out["blues"] = (bad, n, f"{len(bar_cases)} forms and {len(blue_cases)} chords under a scale")
    return out



KEYS_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { code, theory, modes, lines, moves, nears } = JSON.parse(input);
  const Theory = require(theory);
  const f = new Function("Theory", code + "\nreturn { modeFigure, lineFigure, moveItem, nearFigure, pivotFigure };")(Theory);
  process.stdout.write(JSON.stringify({
    modes: modes.map(([home, name, prev, rel]) => f.modeFigure(home, name, prev, rel)),
    lines: lines.map(([loop, home, prefer]) => f.lineFigure(loop, home, prefer)),
    moves: moves.map(([xs, a, b]) => f.moveItem(xs, a, b)),
    nears: nears.map(([home, minor, pick]) => f.nearFigure(home, minor, pick)),
    pivots: nears.map(([home, minor, pick]) => f.pivotFigure(home, minor, pick)), names: Theory.NAMES }));
});
"""
# The page of keys' own pieces its pure figures need (one line each), then its functions
KEYS_CONSTS = ("SH", "MODE_ORDER", "FIFTH", "STRIP", "KY_BOX", "asGrid", "keyOf", "inBox", "CENTRE", "KIND_SHAPE", "list", "signed",
               "KN", "keyName", "relMinor", "keyWords", "PV", "PV_SUFFIX", "PV_SHAPE")
KEYS_FUNCTIONS = ("stripName", "degree", "gridPatch", "place", "moveItem", "stripCells", "modeFigure", "lineFigure", "nearFigure", "pivotFigure")
KEYS_KINDS = ("key modes", "key line", "key grid", "key near", "key pivots", "key taps")


def check_keys_page(node: str, docs: Path) -> dict[str, tuple[list[str], int, str]]:
    """The page of keys and modes (docs/keys.html): its own modeFigure, lineFigure and moveItem, cut from the page with
    gridNote, gridPatch, place, the strip's cells and the patch KY_BOX and run in Node with theory.js, against
    hearsight/modes.py and shapes.py. "key modes": every mode on the 12 home notes, after each mode and none: the notes
    (scales.SCALES), the strip of fifths -6 to +8 (each place's note a fifth apart, modes.line_degree, the three second
    places dashed) with the mode's window of seven (modes.mode_window) and its centre of gravity (modes.line_centre),
    the note changed from the neighbour towards the mode before (modes.changed), the step along the chain
    (modes.chain_step: the note that leaves and the one that comes) at the window's two ends, the characteristic note
    and chords (modes.characteristic, characteristic_chords), the triads with numerals (modes.chords_on,
    shapes.key_chord), the relatives (modes.relatives), darker and brighter (modes.brighter), each note's light and
    each triangle's band (a triad of the mode). "key line": the presets on the 12 home notes with major and minor
    preferred, and 300 made-up loops of any shape on three homes with any mode preferred, against modes.line_reading:
    the mode read, the window, the span, the centre, the modes fitting, the places past the window and how far, inside
    major and minor or not; each chord's places, those past the window, its numeral against the major scale
    (shapes.key_chord) and its drawing on the patch; the words (one mode, or wider with each note past an end); the
    notes lit; moveItem against a list moved by hand. "key grid": the patch the home note's, one for every pick of both
    figures on a home note (only the light moves), every triangle's corners its triad's notes. "key taps": the
    controls can be tapped: the triangles are buttons the notes let taps through to (theory_pages.css by its cascade),
    the loop's chips are dragged without scrolling the page, the strip's rows are buttons, every element the script
    names is in the page, each figure marked heard (what was heard) or not yet heard."""
    from hearsight import shapes  # noqa: PLC0415
    text = theory_text(docs)
    page = guide_page(docs, "keys.html")
    near = guide_page(docs, "otherkeys.html") if (docs / "otherkeys.html").exists() else ""
    page_and_near = page + "\n" + near   # figure 3 (nearFigure and its constants) is on docs/otherkeys.html
    parts = [re.search(FUNCTION.format("gridNote"), text, re.M | re.S)]
    parts += [re.search(rf"^  const {c} = .*$", page_and_near, re.M) for c in KEYS_CONSTS]
    parts += [re.search(FUNCTION.format(f), page_and_near, re.M | re.S) for f in KEYS_FUNCTIONS]
    if not all(parts):
        missing = [n for n, m in zip(("gridNote", *KEYS_CONSTS, *KEYS_FUNCTIONS), parts, strict=True) if not m]
        return {k: ([f"docs/keys.html: no {', '.join(missing)} in its main script"], 1, "") for k in KEYS_KINDS}
    order = list(modes.BRIGHTNESS)
    mode_cases = [(t, m, p, None) for t in range(12) for m in order for p in (None, *order)]
    mode_cases += [(t, m, None, r) for t in (0, 7) for m in order for r in (2, 9)]
    rng = random.Random(7)
    pool = [s for s in shapes.SHAPES if s not in ("aug",)] + ["aug"]
    made = [[[rng.randrange(12), rng.choice(pool)] for _ in range(rng.randint(1, 6))] for _ in range(300)]
    line_cases = [([list(c) for c in chords], t, prefer) for t in range(12) for prefer in ("major", "minor")
                  for _, chords in modes.MIXTURE_LOOPS]
    line_cases += [(loop, (0, 5, 9)[i % 3], order[i % 7]) for i, loop in enumerate(made)]
    line_cases += [([], 0, "major")]
    move_cases = [(list("abcde"), a, b) for a in range(5) for b in range(5)]
    keys24 = [(t, m) for t in range(12) for m in (False, True)]
    near_cases = [(t, m, p) for t, m in keys24 for p in (None, *([u, n] for u, n in keys24))]
    done = subprocess.run([node, "-e", KEYS_RUNNER], input=json.dumps({
        "code": "\n".join(m.group(0) for m in parts), "theory": shared_files(docs)["theory"],
        "modes": mode_cases, "lines": line_cases, "moves": move_cases, "nears": near_cases}),
        capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return {k: ([f"docs/keys.html's figures failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, "")
                for k in KEYS_KINDS}
    got = json.loads(done.stdout)
    box = (-6, 6, -3, 3)
    strip = range(min(modes.LINE_LOWS), max(modes.LINE_LOWS) + 12)   # the strip: -6 to +8

    def grid(tonic: int, at: list[int]) -> PitchClass:   # the note at [x, y] of the home note's grid, by pads.note's steps
        return pads.note("tonnetz", PitchClass(tonic), ((at[0] + at[1]) // 2, (at[1] - at[0]) // 2))

    def inside(at: list[int]) -> bool:
        return (at[0] - at[1]) % 2 == 0 and box[0] <= at[0] <= box[1] and box[2] <= at[1] <= box[3]

    def triad_notes(root: int, minor: bool) -> list[int]:
        return sorted(int(x) for x in triads.notes(triads.Triad(PitchClass(root), not minor)))

    def at_place(home: PitchClass, k: int) -> int:   # the note k fifths from the home note
        return int(up(home, modes.FIFTH * k))

    shape_of = {"maj": "", "min": "m", "dim": "dim"}
    out: dict[str, tuple[list[str], int, str]] = {}
    # Figure 1
    bad, n = [], 0
    for fig, (t, name, prev, rel) in zip(got["modes"], mode_cases, strict=True):
        home, b = PitchClass(t), order.index(name)
        where = f"docs/keys.html, modeFigure {SHARP_NAMES[t]} {name} after {prev} (relative {rel})"
        n += 1
        notes = [int(up(home, d)) for d in modes.SCALES[name][0]]
        win = modes.mode_window(name)
        want = {"notes": notes, "window": list(win), "centre": float(modes.line_centre(range(win[0], win[1] + 1))),
                "darker": modes.brighter(name, -1), "brighter": modes.brighter(name, 1)}
        for k, v in want.items():
            if fig[k] != v:
                bad.append(f"{where}: {k} {fig[k]!r}, not {v!r}")
        cells = [(c["k"], c["pc"], c["degree"], c["edge"], c["inMode"]) for c in fig["cells"]]
        want_cells = [(k, at_place(home, k), modes.line_degree(k), not modes.LINE_LOW <= k < modes.LINE_LOW + 12,
                       win[0] <= k <= win[1]) for k in strip]
        if cells != want_cells or sorted(c["pc"] for c in fig["cells"] if c["inMode"]) != sorted(notes):
            bad.append(f"{where}: the strip of fifths {cells}, not {want_cells}")
        change = None
        if prev is not None and prev != name:
            nb = order[b + (1 if order.index(prev) > b else -1)]
            [(a, was)] = modes.changed(name, nb)
            lower = min(b, order.index(nb))
            leave, come = modes.chain_step(7, 7, lower - 6)
            raised = b > order.index(nb)
            change = {"from": nb, "came": int(up(home, a)), "left": int(up(home, was)), "raised": raised}
            step = (leave, come) if raised else (come, leave)
            got_step = fig["change"] and fig["change"]["step"]
            if fig["change"] and (got_step != {"leave": int(up(home, step[0])), "come": int(up(home, step[1]))}
                                  or got_step["come"] != change["came"] or got_step["leave"] != change["left"]):
                bad.append(f"{where}: the step along the chain {got_step}, not modes.chain_step's or not the note changed")
            # the note that left at one end of the neighbour's window, the one that came at the other end of this one
            ends = [lower - 6, lower + 1] if raised else [lower + 1, lower - 6]
            if fig["change"] and (fig["change"]["cells"] != ends or [at_place(home, k) for k in ends] != [change["left"], change["came"]]):
                bad.append(f"{where}: the places of the note changed {fig['change']['cells']}, not {ends}")
        got_change = fig["change"] and {k: fig["change"][k] for k in ("from", "came", "left", "raised")}
        if got_change != change:
            bad.append(f"{where}: the note changed {got_change}, not modes.changed's {change}")
        d = modes.characteristic(name)
        if fig["characteristic"] != (None if d is None else int(up(home, d))):
            bad.append(f"{where}: the characteristic note {fig['characteristic']}, not {d}")
        cc = [[int(c[0]), shape_of[c[1]]] for c in modes.characteristic_chords(home, name)]
        if fig["charChords"] != cc:
            bad.append(f"{where}: the characteristic chords {fig['charChords']}, not {cc}")
        tri = [([int(r), shape_of[k]], shapes.key_chord(shapes.Chord(r, shape_of[k]), home, name).numeral) for r, k in modes.chords_on(home, name)]
        if [(x["chord"], x["numeral"]) for x in fig["triads"]] != tri:
            bad.append(f"{where}: the triads {[(x['chord'], x['numeral']) for x in fig['triads']]}, not {tri}")
        if [[x["root"], x["mode"]] for x in fig["relatives"]] != [[int(r), m] for r, m in modes.relatives(home, name)]:
            bad.append(f"{where}: the relatives {fig['relatives']}")
        for pc in range(12):
            want_cls = {"in"} if pc in notes else set()
            want_cls |= {c for c, x in (("home", t), ("char", fig["characteristic"]), ("rel", rel),
                                        ("came", change and change["came"]), ("left", change and change["left"])) if x is not None and x == pc}
            if set((fig["look"]["notes"].get(str(pc)) or "").split()) != want_cls:
                bad.append(f"{where}: note {SHARP_NAMES[pc]} lit {fig['look']['notes'].get(str(pc))!r}, not {sorted(want_cls)}")
        for tri_, cls in zip(fig["patch"]["tris"], fig["look"]["tris"], strict=True):
            if (cls == "band") != (set(triad_notes(tri_["root"], tri_["min"])) <= set(notes)):
                bad.append(f"{where}: the triangle {SHARP_NAMES[tri_['root']]}{'m' if tri_['min'] else ''} band {cls!r}")
                break
    out["key modes"] = (bad, n, f"{len(mode_cases)} figures")
    # Figure 2
    bad, n = [], 0
    for fig, (loop, t, prefer) in zip(got["lines"], line_cases, strict=True):
        home = PitchClass(t)
        cs = [shapes.Chord(up(home, d), s) for d, s in loop]
        where = f"docs/keys.html, lineFigure {[shapes.name(c) for c in cs]} on {SHARP_NAMES[t]}, {prefer} preferred"
        n += 1
        if not loop:
            if not fig.get("empty") or fig["chords"]:
                bad.append(f"{where}: no chord, but {fig['chords']}")
            continue
        r = modes.line_reading([shapes.notes(c) for c in cs], home, prefer)
        win = modes.mode_window(r["mode"])
        want = {"mode": r["mode"], "low": r["low"], "span": list(r["span"]), "fits": r["fits"], "window": list(win),
                "centre": float(r["centre"]), "supermode": r["supermode"], "width": r["span"][1] - r["span"][0] + 1,
                "roots": None if r["roots"] is None else list(r["roots"]), "forms": [list(x) for x in r["forms"]]}
        got_ = {k: fig[k] for k in want}
        if got_ != want:
            bad.append(f"{where}: {got_}, not modes.line_reading's {want}")
            continue
        outside = [(o["k"], o["by"]) for o in fig["outside"]]
        if outside != [tuple(x) for x in r["outside"]] or any(o["degree"] != modes.line_degree(o["k"]) for o in fig["outside"]):
            bad.append(f"{where}: past the window {fig['outside']}, not {r['outside']}")
        for i, (row, c) in enumerate(zip(fig["chords"], cs, strict=True)):
            past = sorted({k for k in r["chords"][i] if k is not None and not win[0] <= k <= win[1]})
            exp = {"chord": [int(c.root), c.shape], "places": r["chords"][i], "past": past,
                   "numeral": shapes.key_chord(c, home, "major").numeral}
            for k, v in exp.items():
                if row[k] != v:
                    bad.append(f"{where}, chord {i + 1}: {k} {row[k]!r}, not {v!r}")
            foot = row["foot"]
            if foot["at"] is None or grid(t, foot["at"]) != c.root or [x["pc"] for x in foot["notes"]] != [int(x) for x in shapes.notes(c)] \
                    or not all(inside(x["at"]) and grid(t, x["at"]) == x["pc"] for x in foot["notes"]):
                bad.append(f"{where}, chord {i + 1}: its drawing does not fit the patch")
        first = fig["words"][0]
        if r["fits"]:
            ok = first.startswith("Fits ") and all(m in first for m in r["fits"])
        else:
            ok = first.startswith("Wider than one mode") and f"{r['mode']}, plus" in first and \
                all(re.search(rf"\b{abs(by)}\b", first) for _, by in r["outside"]) and \
                ("flat side" in first) == any(by < 0 for _, by in r["outside"]) and ("sharp side" in first) == any(by > 0 for _, by in r["outside"])
        # the roots' run and the cross-relations, each degree pair named by the line (modes.line_degree)
        runs = [w for w in fig["words"] if w.startswith("Its roots are")]
        crossed = [w for w in fig["words"] if w.startswith("Cross-relations")]
        if r["roots"] is not None:
            lo, hi = r["roots"]
            ok = ok and runs == [f"Its roots are {hi - lo + 1} places in a row, {modes.line_degree(lo)} to {modes.line_degree(hi)}."]
        else:
            ok = ok and not runs
        if r["forms"]:
            # on C, where the names of 12 spell every place of the strip, each pair names one letter twice, the upper
            # a half step higher (spelled by its place: C, C♯; G, G♯; E♭, E), never by the mode read (C, D♭)
            pairs = re.findall(r"\(([A-G][♭♯]*), ([A-G][♭♯]*)\)", crossed[0]) if len(crossed) == 1 else []
            ok = ok and len(crossed) == 1 and all(f"{modes.line_degree(a)}/{modes.line_degree(b)} (" in crossed[0] for a, b in r["forms"]) \
                and len(pairs) == len(r["forms"]) and (t != 0 or all(x[0] == y[0] for x, y in pairs))
        else:
            ok = ok and not crossed
        if not ok or fig["words"][1].startswith("Inside") != r["supermode"]:
            bad.append(f"{where}: the words {fig['words']!r}")
        lit = {int(up(home, d)) for d in modes.SCALES[r["mode"]][0]}
        if {int(k) for k, v in fig["look"]["notes"].items() if "in" in v.split()} != lit:
            bad.append(f"{where}: the notes lit {fig['look']['notes']}, not {r['mode']}'s")
    for res, (xs, a, b) in zip(got["moves"], move_cases, strict=True):
        n += 1
        want_ = xs[:a] + xs[a + 1:]
        want_.insert(b, xs[a])
        if res != want_:
            bad.append(f"docs/keys.html, moveItem({xs}, {a}, {b}): {res}, not {want_}")
    out["key line"] = (bad, n, f"{len(line_cases)} loops, {len(move_cases)} moves")
    # The grid: one per home note, whatever is picked in either figure; each triangle its triad's notes
    bad, n, by_home = [], 0, {}
    for fig, case in zip(got["modes"], mode_cases, strict=True):
        by_home.setdefault(case[0], set()).add(json.dumps(fig["patch"], sort_keys=True))
    for fig, case in zip(got["lines"], line_cases, strict=True):
        by_home.setdefault(case[1], set()).add(json.dumps(fig["patch"], sort_keys=True))
    for t, patches in sorted(by_home.items()):
        n += 1
        if len(patches) != 1:
            bad.append(f"docs/keys.html on {SHARP_NAMES[t]}: the grid moves when a mode, a chord or a loop is picked ({len(patches)} grids)")
            continue
        patch = json.loads(next(iter(patches)))
        if [patch["box"][k] for k in ("left", "right", "bottom", "top")] != list(box):
            bad.append(f"docs/keys.html on {SHARP_NAMES[t]}: the patch's box is {patch['box']}")
        if not all(inside(x["at"]) and x["pc"] == grid(t, x["at"]) for x in patch["notes"]) or not all(
                sorted(int(grid(t, a)) for a in tri["corners"]) == triad_notes(tri["root"], tri["min"]) for tri in patch["tris"]):
            bad.append(f"docs/keys.html on {SHARP_NAMES[t]}: the patch's notes or triangles are not the grid's")
        if not any(x["at"] == [0, 0] and x["pc"] == t for x in patch["notes"]):
            bad.append(f"docs/keys.html on {SHARP_NAMES[t]}: the home note is not in the middle of its grid")
    out["key grid"] = (bad, n, f"{len(by_home)} home notes, {len(mode_cases) + len(line_cases)} picks")
    out["key near"] = check_key_near(got["nears"], near_cases, got["names"])
    out["key pivots"] = check_key_pivots(got["pivots"], near_cases, got["names"])
    # The controls can be tapped
    bad, n = [], 0
    css = (docs / "theory_pages.css").read_text(encoding="utf-8")
    wrap = [("div", "", ("sh-wrap", "ky-wrap")), ("svg", "ka-svg", ())]
    tri_css = css_computed(css, wrap + [("g", "", ())], ("polygon", "", ("tr", "band")), ("pointer-events", "cursor"))
    dots_css = css_computed(css, wrap, ("g", "", ("mv-dots",)), ("pointer-events",))
    chip_css = css_computed(css, [("ol", "kb-loop", ("ky-loop",))], ("li", "", ("ky-chip", "own")), ("touch-action", "cursor"))
    row_css = css_computed(css, [("div", "", ("ks-wrap",)), ("svg", "kb-strip", ())], ("g", "", ("ks-row",)), ("pointer-events", "cursor"))
    for what, got_css, want in (("a triangle of the grid", tri_css, {"cursor": "pointer"}), ("the notes over the triangles", dots_css, {"pointer-events": "none"}),
                                ("a chip of the loop", chip_css, {"touch-action": "none", "cursor": "grab"}),
                                ("a row of the strip", row_css, {"cursor": "pointer"})):
        n += 1
        if any(got_css.get(k) != v for k, v in want.items()) or got_css.get("pointer-events", "auto") == "none" and what in ("a triangle of the grid", "a row of the strip"):
            bad.append(f"docs/keys.html: {what} styled {got_css}, where it needs {want} to be tapped")
    scripts = {}
    for name, whole in (("keys.html", page), ("otherkeys.html", near)):
        script, html = whole[whole.rfind("<script>"):], whole[:whole.rfind("<script>")]
        scripts[name] = script
        for ident in sorted(set(re.findall(r'getElementById\("([\w-]+)"\)', script))):
            n += 1
            if f'id="{ident}"' not in html:
                bad.append(f"docs/{name}: its script names #{ident}, which is not in the page")
    script = scripts["keys.html"]
    for name, fig_id, needed in (("keys.html", "ka-fig", ("data-triad", "data-rel")),
                                 ("keys.html", "kb-fig", ("data-preset", "data-pair", "data-x", "data-i", "data-loop")),
                                 ("otherkeys.html", "kn-fig", ("data-chord",))):
        n += 1
        # each drawn (data-triad="${...}") and read by the handler
        if not all(f'{x}="${{' in scripts[name] and f"dataset.{x[5:]}" in scripts[name] for x in needed):
            bad.append(f"docs/{name}: #{fig_id} draws or reads no button for one of {needed}")
    n += 1
    if 'class="ks-row' not in script or 'role="button" tabindex="0"' not in script:
        bad.append("docs/keys.html: the strip's rows are not buttons")
    n += 1
    if (len(re.findall(r'class="(unheard|heard-mark)"', page)) < 3 or 'data-term="pentatonic">pentatonic</a> triads: not yet heard</span>' not in page
            or 'class="unheard"' not in near):
        bad.append("docs/keys.html or otherkeys.html: a figure without its mark, heard or not yet heard (the pentatonic triads "
                   "not yet heard)")
    out["key taps"] = (bad, n, "the grid, the chips, the strip's rows, the elements named")
    return out

def key_name_pc(name: str) -> int:
    """The pitch class a key's tonic is written as: its letter and any sharps or flats ("F♯m" -> 6)."""
    base = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    return (base + name.count("♯") - name.count("♭")) % 12


def check_key_near(got: list[dict], cases: list[tuple], names: dict) -> tuple[list[str], int, str]:
    """Figure 3 of docs/otherkeys.html (moved there from docs/keys.html), nearFigure, for each home key and each pick (none or any of the 24 keys), against
    modes.py: the 24 keys once, each in the column of modes.key_move from the home key, majors above and each one's
    relative minor below it (modes.key_parent), named with its tonic, the home and the pick marked; the cells the same
    shapes in the same places whatever the key and the pick (the grid never moves); the table: the pick, then Cohn's
    keys from the home key (those modes.kk_correlation answers), each with key_move, shared_notes, lerdahl_distance and
    kk_correlation; the words (before any pick starting "Tap a key"); the cadence played, I IV V I (i iv V i) in the
    home key then in the pick (none when the pick is home), written out as rows (Home key, Key picked), each chord named
    in its key (theory.js's NAMES) with its numeral; the Play button's words, "Play home (C major)" with no other key
    picked, "Play C major, then G major" with one."""
    bad: list[str] = []
    n = 0
    shapes_at: dict[tuple, set[str]] = {}
    for fig, (h, hm, pick) in zip(got, cases, strict=True):
        H = PitchClass(h)
        where = f"docs/otherkeys.html, nearFigure from {SHARP_NAMES[h]} {'minor' if hm else 'major'}, {pick} picked"
        n += 1
        cells = fig["cells"]
        if sorted((c["tonic"], c["minor"]) for c in cells) != sorted((t, m) for t in range(12) for m in (False, True)):
            bad.append(f"{where}: the cells are not the 24 keys once")
            continue
        for c in cells:
            t, m = PitchClass(c["tonic"]), c["minor"]
            shapes_at.setdefault((c["k"], c["row"]), set()).add(c["points"])
            want_k = modes.key_move(H, hm, t, m)
            above = next(x for x in cells if x["k"] == c["k"] and x["row"] == 0)
            if (c["k"] != want_k or c["row"] != int(m) or modes.key_parent(t, m) != above["tonic"]
                    or key_name_pc(c["name"]) != t or c["name"].endswith("m") != m or c["chord"] != f"{t}{'m' if m else 'M'}"
                    or c["home"] != (t == h and m == hm) or c["picked"] != (pick is not None and [t, m] == pick)):
                bad.append(f"{where}: the cell {c}")
                break
        rows = fig["rows"]
        cohn = [(t, m) for t in range(12) for m in (False, True) if modes.kk_correlation(H, hm, PitchClass(t), m) is not None]
        want_keys = ([tuple(pick)] if pick and tuple(pick) != (h, hm) else []) + [k for k in cohn if not pick or k != tuple(pick)]
        if sorted((r["tonic"], r["minor"]) for r in rows) != sorted(want_keys) or (pick and tuple(pick) != (h, hm) and not rows[0]["picked"]):
            bad.append(f"{where}: the table's keys {[(r['tonic'], r['minor']) for r in rows]}, not {want_keys}")
        for r in rows:
            args = (H, hm, PitchClass(r["tonic"]), r["minor"])
            if [r["move"], r["shared"], r["lerdahl"], r["kk"]] != [modes.key_move(*args), modes.shared_notes(*args),
                                                                    modes.lerdahl_distance(*args), modes.kk_correlation(*args)]:
                bad.append(f"{where}: the row {r}")
        cad = lambda k, mi: [[int(k), "m" if mi else ""], [int(up(k, interval(5))), "m" if mi else ""], [int(up(k, interval(7))), ""],
                             [int(k), "m" if mi else ""]]
        spell = lambda k, mi: names["minor" if mi else "major"][int(k)]   # theory.js's NAMES, checked by theory_js_test
        words = lambda k, mi: f"{spell(k, mi)[int(k)]} {'minor' if mi else 'major'}"

        def row(who, k, mi):
            key_names = spell(k, mi)
            return {"who": who, "key": [int(k), mi], "words": words(k, mi), "cells": [
                {"chord": c, "name": key_names[c[0]] + c[1], "numeral": n}
                for c, n in zip(cad(k, mi), ["i", "iv", "V", "i"] if mi else ["I", "IV", "V", "I"], strict=True)]}
        other = pick is not None and tuple(pick) != (h, hm)
        want_rows = [row("Home key", H, hm)] + ([row("Key picked", PitchClass(pick[0]), pick[1])] if other else [])
        n += 1
        if fig["cadences"] != want_rows or fig["seq"] != [c["chord"] for r in want_rows for c in r["cells"]]:
            bad.append(f"{where}: the cadences written out {fig['cadences']}, not {want_rows}")
        n += 1
        want_play = f"Play {words(H, hm)}, then {words(PitchClass(pick[0]), pick[1])}" if other else f"Play home ({words(H, hm)})"
        if fig["play"] != want_play:
            bad.append(f"{where}: the Play button reads {fig['play']!r}, not {want_play!r}")
        if pick is None:
            if not fig["say"].startswith("Tap a key"):
                bad.append(f"{where}: before any pick the words {fig['say']!r} do not start with \"Tap a key\"")
            continue
        t, m = PitchClass(pick[0]), pick[1]
        shared, move = modes.shared_notes(H, hm, t, m), modes.key_move(H, hm, t, m)
        if (t, m) != (H, hm) and shared < 7 and (f"{shared} of 7 notes shared" not in fig["say"]
                                                  or f" {abs(move)} place" not in fig["say"]
                                                  or len(fig["say"].split("new: ")[1].split(",")) + fig["say"].count(" and ") != 7 - shared):
            bad.append(f"{where}: the words {fig['say']!r}")
        if shared == 7 and (t, m) != (H, hm) and "same seven notes" not in fig["say"]:
            bad.append(f"{where}: the words {fig['say']!r}")
    n += 1
    if any(len(v) != 1 for v in shapes_at.values()) or len(shapes_at) != 24:
        bad.append("docs/otherkeys.html, nearFigure: the cells move with the key or the pick")
    return bad, n, f"{len(cases)} figures"


def check_key_pivots(got: list[dict], cases: list[tuple], names: dict) -> tuple[list[str], int, str]:
    """Figure 4 of docs/otherkeys.html, pivotFigure, for each home key and each pick (none or any of the 24 keys),
    against modes.py: the strip's triangles, the same for every pick of a home key, each with its corners on notes that
    are its triad's (pitch.chord_notes) and named in the key's spelling; the home key's triads lit (.a), six in a row
    (its diminished chord is not on the strip), and the other key's (.b) when it is not home, six in a row for the keys
    the figure offers (up to 3 places away; further ones fall partly off the strip); the pivots
    modes.shared_chords in the home key's order, each with theory.numeral in both keys and the way in, home I, the
    pivot, the new key's V and I; the 14 keys to pick, the major key k places along the line (modes.key_move) and its
    relative minor, k from -3 to +3; the words (the count of pivots and the places)."""
    from hearsight import theory  # noqa: PLC0415
    from hearsight.pitch import TRIAD_QUALITY  # noqa: PLC0415
    bad: list[str] = []
    n = 0
    grids: dict[tuple, set[str]] = {}
    for fig, (h, hm, pick) in zip(got, cases, strict=True):
        H = PitchClass(h)
        where = f"docs/otherkeys.html, pivotFigure from {SHARP_NAMES[h]} {'minor' if hm else 'major'}, {pick} picked"
        other = None if pick is None or tuple(pick) == (h, hm) else (PitchClass(pick[0]), pick[1])
        spell = names["minor" if hm else "major"][h]
        n += 1
        grids.setdefault((h, hm), set()).add(json.dumps([[t["id"], t["points"]] for t in fig["tris"]]))
        at = {f"{x['at'][0]},{x['at'][1]}": x["pc"] for x in fig["notes"]}
        own = modes.chords_on(H, modes.MINOR if hm else modes.MAJOR)
        theirs = modes.chords_on(other[0], modes.MINOR if other[1] else modes.MAJOR) if other else ()
        for t in fig["tris"]:
            r, k = PitchClass(t["chord"][0]), t["chord"][1]
            corners = sorted(at.get(q, -1) for q in t["points"].split())
            if (corners != sorted(int(x) for x in chord_notes(r, TRIAD_QUALITY[k])) or t["a"] != ((r, k) in own)
                    or t["b"] != ((r, k) in theirs) or t["name"] != spell[r] + {"maj": "", "min": "m"}[k]):
                bad.append(f"{where}: the triangle {t}")
                break
        n += 1
        lit = [i for i, t in enumerate(fig["tris"]) if t["a"]]
        lit_b = [i for i, t in enumerate(fig["tris"]) if t["b"]]
        if len(lit) != 6 or lit != list(range(lit[0], lit[0] + 6)) or (other and abs(modes.key_move(H, hm, *other)) <= 3 and (len(lit_b) != 6 or lit_b != list(range(lit_b[0], lit_b[0] + 6)))):
            bad.append(f"{where}: the keys' triangles are not six in a row ({lit}, {lit_b})")
        n += 1
        want = [] if not other else [
            {"chord": [int(r), k], "name": spell[r] + {"maj": "", "min": "m", "dim": "°"}[k],
             "here": theory.numeral(r, TRIAD_QUALITY[k], H), "there": theory.numeral(r, TRIAD_QUALITY[k], other[0]),
             "seq": [[h, "m" if hm else ""], [int(r), {"maj": "", "min": "m", "dim": "dim"}[k]],
                     [int(up(other[0], interval(7))), ""], [int(other[0]), "m" if other[1] else ""]]}
            for r, k in modes.shared_chords(H, hm, *other)]
        if fig["pivots"] != want:
            bad.append(f"{where}: the pivots {fig['pivots']}, not {want}")
        n += 1
        keys = sorted((c["k"], c["tonic"], c["minor"]) for c in fig["keys"])
        want_keys = sorted((modes.key_move(H, hm, PitchClass(t), m), t, m) for t in range(12) for m in (False, True)
                           if abs(modes.key_move(H, hm, PitchClass(t), m)) <= 3)
        if keys != want_keys or any(c["picked"] != (pick is not None and [c["tonic"], c["minor"]] == list(pick)) for c in fig["keys"]):
            bad.append(f"{where}: the keys to pick {keys}")
        n += 1
        if other:
            places, count = abs(modes.key_move(H, hm, *other)), len(want)
            ok = ("all seven chords are pivots" in fig["say"]) if places == 0 else (
                f"share {count} chords" in fig["say"] and f"slides {places} place" in fig["say"]) if count else "share no chord" in fig["say"]
        else:
            ok = fig["say"].startswith("Tap another key") if pick is None else fig["say"].endswith("is home: tap another key.")
        if not ok:
            bad.append(f"{where}: the words {fig['say']!r}")
    n += 1
    if any(len(v) != 1 for v in grids.values()):
        bad.append("docs/otherkeys.html, pivotFigure: the strip moves with the pick")
    return bad, n, f"{len(cases)} figures"


def check_pole_solid(run: tuple[str, dict | None, str]) -> tuple[list[str], int, str]:
    """The theory guide's octahedron of H's figure as a solid: its own poleSolid for each of the 24 chords with each
    chord of its P and L cycle at the top, turned to each of SOLID_ANGLES, against Python. The chord and triads.H's;
    the six notes of triads.hexatonic, each at +1 or -1 on one axis, its opposite (triads.opposite) at the other end of
    the same axis, and drawn through the centre from it at any angle, inside the drawing's circle; the eight faces of
    triads.faces (the cycle's six and its two augmented triads), each one's corners pairwise joined (triads.joined) and
    on three different axes, drawn at its corners' places, the chord's and its H's face opposite; the faces back to
    front by depth, every face turned away before every face in front, never a face and its opposite both in front,
    some face in front; an arrow from each note of the chord to its opposite. The figure
    drawn from it: the toggle, the faces as buttons, a drag that turns it."""
    text, got, why = run
    if got is None:
        return [why], 1, ""
    names = list(SHARP_NAMES)
    label = lambda c: names[c.low] + "+" if isinstance(c, triads.Augmented) else names[c.root] + ("" if c.major else "m")  # noqa: E731
    js = lambda c: ({"root": int(c.low), "min": False, "aug": True, "name": label(c)} if isinstance(c, triads.Augmented)  # noqa: E731
                    else {"root": int(c.root), "min": not c.major, "aug": False, "name": label(c)})
    cases = [(t, top, a) for t in triads.TRIADS for top in triads.cycle("P", "L", t) for a in SOLID_ANGLES]
    if len(got["solid"]) != len(cases):
        return [f"the theory guide's poleSolid gave {len(got['solid'])} answers for {len(cases)} cases"], 1, ""
    eye = float(re.search(r"^  const POLE_EYE = ([\d.]+);$", text, re.M).group(1))
    bad: list[str] = []
    n = 0
    for f, (t, top, (turn, tilt)) in zip(got["solid"], cases, strict=True):
        where = f"the theory guide, poleSolid of {label(t)} with {label(top)} at the top, turned {turn:.2f}, tilted {tilt:.2f}"
        h, six = triads.H(t), triads.hexatonic(t)
        n += 1
        if (f["chord"], f["pole"]) != (js(t), js(h)):
            bad.append(f"{where}: {f['chord']['name']} to {f['pole']['name']}, where {label(t)} to {label(h)}")
            continue
        # The corners: one axis for each half-step pair, opposite ends; drawn through the centre, inside the circle
        n += 1
        notes = {p["pc"]: p for p in f["notes"]}
        if sorted(notes) != [int(x) for x in six]:
            bad.append(f"{where}: the notes {[names[p] for p in notes]}, where {[names[x] for x in six]}")
            continue
        axis = lambda v: next((i for i, c in enumerate(v) if c), -1)  # noqa: E731
        wrong = ""
        for x, p in notes.items():
            y = int(triads.opposite(PitchClass(x), t))
            v, w = p["xyz"], notes[y]["xyz"]
            a, b = p["at"], notes[y]["at"]
            if p["opposite"] != y or sorted(map(abs, v)) != [0, 0, 1] or [-c for c in w] != v:
                wrong = f"{names[x]} at {v} and its opposite {names[y]} at {w}, not the two ends of one axis"
            elif not (math.hypot(*a) < 1e-3 and math.hypot(*b) < 1e-3) and not (
                    abs(a[0] * b[1] - a[1] * b[0]) < 2e-3 and a[0] * b[0] + a[1] * b[1] < 0):
                wrong = f"{names[x]} drawn at {a} and its opposite {names[y]} at {b}, not through the centre"
            elif math.hypot(*a) > eye / (eye - 1) + 1e-3:
                wrong = f"{names[x]} drawn at {a}, outside the circle of radius {eye / (eye - 1):.3f}"
            if wrong:
                break
        if wrong:
            bad.append(f"{where}: {wrong}")
            continue
        # The faces: triads.faces, joined corners on three axes, at their places; the chord's and H's opposite
        n += 1
        faces = triads.faces(t)
        want = sorted((js(c)["name"], sorted(int(x) for x in triads.chord_of(c))) for c in faces)
        if sorted((x["name"], sorted(x["corners"])) for x in f["faces"]) != want or len(f["faces"]) != 8 or \
                sum(1 for x in f["faces"] if x["aug"]) != 2:
            bad.append(f"{where}: the faces {[x['name'] for x in f['faces']]}, where {[w[0] for w in want]}")
            continue
        n += 1
        wrong = next((f"{x['name']}: {names[p]} and {names[q]} not joined" for x in f["faces"] for i, p in enumerate(x["corners"])
                      for q in x["corners"][i + 1:] if not triads.joined(PitchClass(p), PitchClass(q), t)), "")
        wrong = wrong or next((f"{x['name']}: corners on the axes {[axis(notes[p]['xyz']) for p in x['corners']]}" for x in f["faces"]
                               if sorted(axis(notes[p]["xyz"]) for p in x["corners"]) != [0, 1, 2]), "")
        wrong = wrong or next((f"{x['name']} drawn at {x['points']}, not at its corners" for x in f["faces"]
                               if x["points"] != [notes[p]["at"] for p in x["corners"]]), "")
        on = [x for x in f["faces"] if x["role"] == "on"]
        far = [x for x in f["faces"] if x["role"] == "pole"]
        if not wrong and (len(on) != 1 or len(far) != 1 or on[0]["name"] != label(t) or far[0]["name"] != label(h) or
                          sorted(far[0]["corners"]) != sorted(int(triads.opposite(PitchClass(p), t)) for p in on[0]["corners"]) or
                          any(x["role"] for x in f["faces"] if x not in on + far)):
            wrong = f"the chord's face {[x['name'] for x in on]} and its H's {[x['name'] for x in far]}, where {label(t)} and {label(h)} opposite"
        if wrong:
            bad.append(f"{where}: {wrong}")
        # Depth: back to front, the faces turned away first, a face and its opposite never both in front
        n += 1
        zs = [x["z"] for x in f["faces"]]
        fronts = [x["front"] for x in f["faces"]]
        opposite = {tuple(sorted(x["corners"])): x for x in f["faces"]}
        both = next((x["name"] for x in f["faces"] if x["front"] and
                     opposite[tuple(sorted(int(triads.opposite(PitchClass(p), t)) for p in x["corners"]))]["front"]), "")
        if zs != sorted(zs) or fronts != sorted(fronts) or both or not any(fronts):
            bad.append(f"{where}: the faces back to front {[(x['name'], x['z'], x['front']) for x in f['faces']]}"
                       + (f", {both} and its opposite both in front" if both else ""))
        n += 1
        if f["axes"] != [{"from": int(x), "to": int(triads.opposite(x, t))} for x in triads.notes(t)]:
            bad.append(f"{where}: the arrows {f['axes']}, where from each note of {label(t)} to its opposite")
    for line in ('<svg id="hp-solid"', 'data-view="solid"', 'data-view="flat"', "f = poleSolid(hp.chosen || top, top, names, hp.turn, hp.tilt);",
                 'role="button" tabindex="0" aria-label="${aria(fc)}"', "#hp-solid { touch-action: none;",
                 'solidEl.addEventListener("pointermove"', "if (svgEl === solidEl && drag.moved) return;",
                 'matchMedia("(prefers-reduced-motion: reduce)")', "    renderSolid();\n  }"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(triads.TRIADS)} chords, {len(cases)} views"


def check_dance_grid(run: tuple[str, dict | None, str]) -> tuple[list[str], int, str]:
    """The theory guide's Cube Dance on the Tonnetz: its own danceGrid against Python: each of the 24 triads once, a
    triangle of the grid with its notes at their places (by the grid's own steps, C at [0, 0]); the lines up-right,
    each one step of a major third after another and holding an augmented triad, in the order of triads.ring, the last
    the first again; each triangle with a side on the line of its augmented triad (triads.region_of), the triangles on
    a line its region (triads.region), and across its two other sides its P and its L (the top row of notes the bottom
    one again); each strip between two lines the P and L cycle of the ring; the notes drawn a second time marked. The
    figure drawn from it: each triangle and each line a button that plays its chord, a click in either drawing
    lighting both, the way played in both."""
    text, got, why = run
    if got is None:
        return [why], 1, ""
    g = got["grid"]
    names = list(SHARP_NAMES)
    bad: list[str] = []
    n = 0
    notes_at = lambda p: grid_note(0, p)  # noqa: E731
    triad = lambda c: triads.Triad(PitchClass(c[0]), c[1] == "maj")  # noqa: E731
    label = lambda t: names[t.root] + ("" if t.major else "m")  # noqa: E731
    ring = triads.ring()
    rows = len(triads.chord_of(triads.AUGMENTED[0]))
    n += 1
    if sorted(triad(t["chord"]) for t in g["tris"]) != sorted(triads.TRIADS):
        bad.append(f"the theory guide, danceGrid: the triangles {[t['name'] for t in g['tris']]} are not the 24 triads once each")
    for t in g["tris"]:
        n += 1
        x = triad(t["chord"])
        wrong = tonnetz_triangle(t["corners"], notes_at, x) or ("" if t["name"] == label(x) else f"named {t['name']}")
        if wrong:
            bad.append(f"the theory guide, danceGrid, {label(x)}: {wrong}")
    # The lines: each point up-right of the one before, a major third above it; the augmented triad of its notes
    points = []
    for k, line in enumerate(g["lines"]):
        n += 1
        (x0, y0), end = line["ends"]
        pts = [(x0 + j, y0 + j) for j in range(rows + 1)]
        points.append(set(pts))
        want = ring[k % len(ring)][0]
        held = [notes_at(p) for p in pts]
        if list(end) != list(pts[-1]) or held[0] != held[-1] or any(up(a, MAJOR_THIRD) != b for a, b in itertools.pairwise(held)) \
                or sorted(set(held)) != sorted(triads.chord_of(want)) or line["chord"] != [int(want.low), "aug"] \
                or line["again"] != (k == len(ring)):
            bad.append(f"the theory guide, danceGrid: line {k} ({line['name']}) from {line['ends'][0]} to {end} holds "
                       f"{[names[p] for p in held]}, where the ring's {k % len(ring)}th augmented triad is {triads.chord_of(want)}")
    n += 1
    if len(g["lines"]) != len(ring) + 1:
        bad.append(f"the theory guide, danceGrid: {len(g['lines'])} lines, where {len(ring)} augmented triads and the first again")
    # Sides: on a line, or across to another triangle, the top row of notes being the bottom one again
    top = rows
    wrap = lambda p: (p[0] - rows, 0) if p[1] == top else tuple(p)  # noqa: E731
    sides: dict[frozenset, list] = {}
    for t in g["tris"]:
        for a, b in itertools.combinations([wrap(p) for p in t["corners"]], 2):
            sides.setdefault(frozenset((a, b)), []).append(triad(t["chord"]))
    for k, t in enumerate(g["tris"]):
        n += 1
        x = triad(t["chord"])
        on = [i for i, pts in enumerate(points) if sum(tuple(p) in pts for p in t["corners"]) == 2]
        across = set()
        for a, b in itertools.combinations(t["corners"], 2):
            if any(tuple(a) in pts and tuple(b) in pts for pts in points):
                continue
            across |= {y for y in sides[frozenset((wrap(a), wrap(b)))] if y != x}
        if len(on) != 1 or g["lines"][on[0]]["chord"] != [int(triads.region_of(x).low), "aug"] \
                or across != {triads.P(x), triads.L(x)}:
            bad.append(f"the theory guide, danceGrid, {label(x)}: a side on the lines {on}, across the others "
                       f"{sorted(map(label, across))}, where on {triads.region_of(x)} and across {label(triads.P(x))} and {label(triads.L(x))}")
        n += 1
        strip = k // (2 * rows)   # each strip: an up and a down triangle on each of its rows
        if {triad(u["chord"]) for u in g["tris"][strip * 2 * rows:(strip + 1) * 2 * rows]} != set(ring[strip][1]):
            bad.append(f"the theory guide, danceGrid: the strip of {label(x)} is not the ring's P and L cycle {strip}")
    for i, (a, _) in enumerate(ring):
        n += 1
        on = {triad(t["chord"]) for t in g["tris"] if any(sum(tuple(p) in points[j] for p in t["corners"]) == 2
                                                         for j in (i, i + len(ring)) if j < len(points))}
        if on != set(triads.region(a)):
            bad.append(f"the theory guide, danceGrid: the triangles on the line of {names[a.low]}+ are {sorted(map(label, on))}, "
                       f"where its region is {sorted(map(label, triads.region(a)))}")
    n += 1
    wrong_notes = [p for p in g["notes"] if notes_at(p["at"]) != p["pc"] or p["again"] != (p["at"][1] == top or p["at"][0] - p["at"][1] == 2 * len(ring))]
    if wrong_notes:
        bad.append(f"the theory guide, danceGrid: the notes {wrong_notes[:3]} are not where the grid's steps put them, or not marked again")
    for line in ('<svg id="dc-grid"', 'data-c="${key}" role="button" tabindex="0" aria-label="${names[t.chord[0]]}',
                 '<g class="dg-aug${l.again ? " again" : ""}${state(key)}" data-c="${key}" role="button" tabindex="0"',
                 'for (const svgEl of dcFig.querySelectorAll("svg"))', 'for (const g of dcFig.querySelectorAll("[data-c]"))',
                 "const g = danceGrid(names)"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(g['tris'])} triangles and {len(g['lines'])} lines"


def check_band_table(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's table of sides in a row, from its own bandRows (cut from the page and run in Node with its
    data block), against Python: a row per setting of the Tonnetz layout in pads.SETTINGS' order, a cell per direction
    (right, up-right, up-left): the step and the most sides in a row with both triangles on the device (pads.bands),
    and along the major thirds (triads.along: P and L) the whole regions of three sides they hold, the cell's words
    saying them; the table filled from bandRows, each step named by the page's stepCell."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, rows = run["text"], run["got"]["bands"]
    bad: list[str] = []
    n = 1
    want_names = [s for s, st_ in pads.SETTINGS.items() if st_.layout == "tonnetz"]
    if [r["name"] for r in rows] != want_names:
        bad.append(f"layouts.html, bandRows: the settings {[r['name'] for r in rows]}, where the Tonnetz ones are {want_names}")
    for r in rows:
        if r["name"] not in pads.SETTINGS:
            continue
        n += 1
        want = [{"step": step, "sides": k, "regions": k // 3 if triads.along(step) == ("P", "L") else None}
                for step, k in pads.bands(r["name"])]
        got = [{x: c[x] for x in ("step", "sides", "regions")} for c in r["cells"]]
        if got != want or r["kept"] != pads.SETTINGS[r["name"]].kept:
            bad.append(f"layouts.html, bandRows, {r['name']}: {got}, where pads.bands gives {want}")
        n += 1
        if any(not c["say"].startswith(f"{c['sides']} sides") or (c["regions"] is not None and f"{c['regions']} whole region" not in c["say"])
               for c in r["cells"]):
            bad.append(f"layouts.html, bandRows, {r['name']}: the cells say {[c['say'] for c in r['cells']]}")
    for line in ('<table id="bands-table">', "for (const row of bandRows())", "stepCell(c.step)",
                 'document.getElementById("bands-table").appendChild(tr);'):
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line}`")
    return bad, n, f"{len(rows)} settings"


FIRST_FUNCTIONS = ("keyClock", "triadFigure", "keyRow", "loopIn", "seventhPair", "bassPair")   # the first tabs' functions checked by check_first_tabs, in the pages' order
KEYS = [(t, minor) for minor in (False, True) for t in range(12)]   # the 24 keys of the bar's menus
LOOP_PLACES = ([0, 4, 5, 3], [0, 1, 2, 3, 4, 5, 6], [5, 3, 0, 4], [6, 6])   # loops of Loops' figure 1, as places in the key
SEVENTH_PAIRS = ("maj7", "7", "m7")   # the sevenths of Richer chords' first figure


def check_first_tabs(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The first tabs' own figures, cut from their pages and run in Node with theory.js, in the 24 keys of the bar's
    menus, against the Python: Notes' keyClock (figures 2 and 3: the key's seven notes from its home up as
    scales.pcs gives them, its home, the line "C major: C D E F G A B" in the key's spelling); Chords' triadFigure
    (figure 1: the major and the minor triad on each root, its notes from the root up as pitch.chord_notes gives
    them, each named and called root, third or fifth with its half steps above the root) and keyRow (figure 2: the
    key's seven chords as modes.chords_on gives them, named "Dm", "B°" in the key's spelling); Loops' loopIn (figures
    1 and 2: the chords at the places asked, each its root, kind, name and numeral as theory.numeral gives it against
    the home note: ♭III in a minor key); Richer chords' seventhPair (its first figure: the home note's triad, then
    the same with a major, dominant or minor seventh, each named and its notes as shapes.name and shapes.notes give
    them, the note added and the line under it) and bassPair (the second small figure: the home note's sixth chord and
    the minor seventh with the same notes, shapes.same_notes, the home key's first, each named with its notes from the
    bass up, and the second written over the first's bass, "Am7/C")."""
    text = theory_text(docs)
    found = {name: re.search(FUNCTION.format(name), text, re.M | re.S) for name in FIRST_FUNCTIONS}
    missing = [name for name, m in found.items() if not m]
    if missing:
        return [f"the first tabs: no function {', '.join(missing)} in their scripts"], 1, ""
    cases = {"keyClock": [[t, minor] for t, minor in KEYS], "triadFigure": [[t, minor] for t, minor in KEYS],
             "keyRow": [[t, minor] for t, minor in KEYS],
             "loopIn": [[t, minor, places] for t, minor in KEYS for places in LOOP_PLACES],
             "seventhPair": [[t, minor, sh] for t, minor in KEYS for sh in SEVENTH_PAIRS],
             "bassPair": [[t, minor] for t, minor in KEYS]}
    done = subprocess.run([node, "-e", FIRST_RUNNER], input=json.dumps({"code": "\n".join(m.group(0) for m in found.values() if m),
                          "theory": shared_files(docs)["theory"], "names": list(FIRST_FUNCTIONS), "cases": cases}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the first tabs' figures failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    for (t, minor), r in zip(KEYS, got["keyClock"], strict=True):
        n += 1
        mode = "minor" if minor else "major"
        scale = [int(up(PitchClass(t), d)) for d in scales.SCALES[mode][0]]
        words = r["names"][t] + f" {mode}: " + " ".join(r["names"][p] for p in scale)
        f = r["got"]
        if f["scale"] != scale or sorted(scale) != scales.pcs(PitchClass(t), mode) or f["home"] != t or f["words"] != words:
            bad.append(f"docs/notes.html, keyClock({SHARP_NAMES[t]} {mode}): {f}, where the scale is {scale}, home {t}, "
                       f"and the line {words!r}")
    suffix = {"maj": "", "min": "m", "dim": "°"}
    for (t, minor), r in zip(KEYS, got["triadFigure"], strict=True):
        n += 1
        own = [int(p) for p in chord_notes(PitchClass(t), "m" if minor else "")]
        notes = [{"pc": p, "name": moves.tone_names(PitchClass(t), "m" if minor else "", r["names"])[p], "part": part, "steps": int(between(PitchClass(t), PitchClass(p)))}
                 for p, part in zip(own, ("root", "third", "fifth"), strict=True)]
        words = " · ".join(x["name"] + " " + x["part"] + (f", {x['steps']} half steps up" if x["steps"] else "") for x in notes)
        if r["got"] != {"notes": notes, "words": words}:
            bad.append(f"docs/chords.html, triadFigure({SHARP_NAMES[t]}, {'minor' if minor else 'major'}): {r['got']}, "
                       f"where the notes are {notes} and the line {words!r}")
    for (t, minor), r in zip(KEYS, got["keyRow"], strict=True):
        n += 1
        want = [{"root": int(root), "kind": kind, "name": r["names"][root] + suffix[kind]}
                for root, kind in modes.chords_on(PitchClass(t), "minor" if minor else "major")]
        if r["got"] != want:
            bad.append(f"docs/chords.html, keyRow({SHARP_NAMES[t]} {'minor' if minor else 'major'}): {r['got']}, where {want}")
    from hearsight import theory  # noqa: PLC0415
    quality = {"maj": "", "min": "m", "dim": "dim"}
    for ((t, minor), places), r in zip(itertools.product(KEYS, LOOP_PLACES), got["loopIn"], strict=True):
        n += 1
        own = modes.chords_on(PitchClass(t), "minor" if minor else "major")
        want = [{"root": int(own[d][0]), "kind": own[d][1], "name": r["names"][own[d][0]] + suffix[own[d][1]],
                 "numeral": theory.numeral(own[d][0], quality[own[d][1]], PitchClass(t))} for d in places]
        if r["got"] != want:
            bad.append(f"docs/loops.html, loopIn({SHARP_NAMES[t]} {'minor' if minor else 'major'}, {places}): {r['got']}, where {want}")
    from hearsight import shapes  # noqa: PLC0415

    def shown(c: "shapes.Chord", names: list[str]) -> dict:
        return {"chord": [int(c.root), c.shape], "name": shapes.name(c, names), "notes": [int(p) for p in shapes.notes(c)], "bass": int(c.root)}
    for ((t, minor), sh), r in zip(itertools.product(KEYS, SEVENTH_PAIRS), got["seventhPair"], strict=True):
        n += 1
        names = r["names"]
        tones = lambda x: moves.tone_names(PitchClass(x["chord"][0]), x["chord"][1], names)  # noqa: B023, E731
        triad = shapes.Chord(PitchClass(t), "m" if sh == "m7" else "")
        a, b = shown(triad, names), shown(shapes.Chord(PitchClass(t), sh), names)
        added = [p for p in b["notes"] if p not in a["notes"]]
        say = (f"{a['name']}: {' '.join(tones(a)[p] for p in a['notes'])}; {b['name']}: {' '.join(tones(b)[p] for p in b['notes'])}, "
               f"{tones(b)[added[0]]} added {int(between(PitchClass(t), PitchClass(added[0])))} half steps above {names[t]}.")
        want = {"chords": [a, b], "added": added, "say": say}
        if len(added) != 1 or r["got"] != want:
            bad.append(f"docs/shapes.html, seventhPair({SHARP_NAMES[t]} {'minor' if minor else 'major'}, {sh}): {r['got']}, where {want}")
    for (t, minor), r in zip(KEYS, got["bassPair"], strict=True):
        n += 1
        names = r["names"]
        major_home = up(PitchClass(t), MINOR_THIRD) if minor else PitchClass(t)
        six = shapes.Chord(major_home, "6")
        same = shapes.same_notes(six)
        pair = [same[1], six] if minor else same[:2]
        chords = [shown(c, names) for c in pair]
        a, b = chords

        def spell(x: dict) -> str:
            own = moves.tone_names(PitchClass(x["chord"][0]), x["chord"][1], names)  # noqa: B023
            return f"{names[x['bass']]} lowest, {' '.join(own[p] for p in x['notes'][1:])} above"
        over = f"{b['name']}/{moves.tone_names(PitchClass(b['chord'][0]), b['chord'][1], names)[a['bass']]}"
        want = {"chords": chords, "over": over, "say": f"{a['name']}: {spell(a)}; {b['name']}: {spell(b)}. {a['name']} has the notes of {over}."}
        if len(same) != 2 or same[1].shape != "m7" or (minor and int(same[1].root) != t) or r["got"] != want:
            bad.append(f"docs/shapes.html, bassPair({SHARP_NAMES[t]} {'minor' if minor else 'major'}): {r['got']}, where {want}")
    return bad, n, f"{len(KEYS)} keys"


def check_home_lines(node: str, docs: Path) -> tuple[list[str], int, str]:
    """The theory guide's loopLines (cut from the page, run in Node with theory.js) on every loop of 1 to 5 chords over
    C, E♭, F, G, A, each of the five as home (A a minor home chord), against loop_shape: the positions line
    (positions_line) and, for four chords, the shape's label (label) and the tail of describe ("arrives on G",
    "keeps moving"), with numerals and without; then the readouts that use it: the positions line before the shape
    where both readings show, labelled, and each reading's own figure with its own line only."""
    import itertools
    text = theory_text(docs)
    found = re.search(FUNCTION.format("loopLines"), text, re.M | re.S)
    if not found:
        return ["the theory guide: no function loopLines in its main script"], 1, ""
    names, roots = list(SHARP_NAMES), (0, 3, 5, 7, 9)
    loops = [[list(c), h, h == 9] for n in range(1, 6) for c in itertools.product(roots, repeat=n) for h in roots]
    done = subprocess.run([node, "-e", HOME_RUNNER], input=json.dumps({"code": found.group(0), "theory": shared_files(docs)["theory"],
                          "names": names, "loops": loops}), capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"the theory guide's loopLines failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    for (c, h, minor), f in zip(loops, got):
        where = f"the theory guide, loopLines on {' '.join(names[r] for r in c)} home {names[h]}"
        n += 1
        want = loop_shape.positions_line([PitchClass(r) for r in c], PitchClass(h), names, minor)
        if f["home"] != want:
            bad.append(f"{where}: {f['home']!r}, where positions_line gives {want!r}")
        n += 1
        sh = loop_shape.shape([(PitchClass(r), 1) for r in c]) if len(c) == 4 else None
        if sh is None:
            if f["label"] is not None or f["arrives"] is not None:
                bad.append(f"{where}: a shape line {f['label']!r}, {f['arrives']!r} where there is no shape")
            continue
        tail = loop_shape.describe(sh, names).split(" — ")[1]
        marked = loop_shape.describe(sh, names, {PitchClass(r): str(r) for r in range(12)}).split(" — ")[1]
        if f["label"] != loop_shape.label(sh) or f["arrives"] != tail or f["marked"] != marked:
            bad.append(f"{where}: {f['label']!r} {f['arrives']!r} / {f['marked']!r}, where {loop_shape.label(sh)!r} "
                       f"{tail!r} / {marked!r}")
    for line in ('<h4 id="home">Home, and the way out and back</h4>', '<li><a href="#home">Home, and the way out and back</a></li>',
                 '<div class="fams" id="home-list" data-seq></div>', "renderHome();",
                 'html += homeLine(lines, name({ root: tonic, min: minor })) + ".</p><p><strong>"',
                 '"</span><small>" +\n        homeLine(lines, name({ root: tonic, min: minor })) + "</small><small>" + lines.arrives',
                 # each reading's own figure shows its own line only: Tagg's worked loops, the loop model's three loops
                 '"</strong><small>" +\n        lines.home + "</small></button>";',
                 'pairs[USED[n][1]] + "</small><small>" +\n        (lines.arrives || "") + "</small></button>";',
                 # the labels of the lines where both readings show
                 '{ content: "home"; }', '{ content: "lands"; }',
                 '"</strong><small>" + g.positionsWord(lines.home) + "</small><small>" + r.shape.label + ", " +\n        lines.arrives',
                 "const lines = loopLines(r.loop, own[0], num);",
                 "playSeq(loop.map((c, i) => ({ chord: c, key: k, i })), true,"):
        n += 1
        if line not in text:
            bad.append(f"the theory guide: no `{line}`")
    return bad, n, f"{len(loops)} loops"


LAYOUT_NAMES = ("exquis", "tonnetz")   # the layouts guide's two layouts (its LAYOUTS), the first its default
# docs/layouts.html's pieces run in Node: one-line constants and functions, then whole functions, in the page's order
LAYOUTS_LINES = ("N", "mod", "pitchIn", "pitch", "key", "touching", "signed", "NS", "HALF", "at", "clear", "MODES", "chordName",
                 "qualityTones", "tonesOf", "VOICINGS", "voicing", "MIDDLE", "ALSO")
LAYOUTS_FUNCTIONS = ("make", "hexPoints", "padsIn", "boxOf", "frame", "fixedSize", "pad", "roomRows", "stripRows", "bandRows", "boardNotes",
                     "completeRange",
                     "modeSweep", "shapeFrame", "drawShape", "panelChord", "layoutPlayed", "homeNote", "storedVoicing",
                     "keepVoicing", "homeRoot", "bestWindow", "inWindow", "worstMove", "progWindow", "shapeRoots",
                     "progChord", "modeKey", "shapeChord", "alsoCalled")
VOICINGS = ("shapes", "smooth")   # the progressions' two voicings, the switch's choices, the first the default
VOICING_KEY = "transcriptor.layoutsVoicing"   # where the page keeps the reader's choice (as JSON)
# A quality's other name under a card's title, typed from Open Music Theory ("Seventh Chords", p. 163: the
# half-diminished seventh chord, written ø7); every other quality has none
ALSO_CALLED = {"m7♭5": ("half-diminished seventh", "ø7")}


def layouts_parts(docs: Path):
    """docs/layouts.html: its text, its data block and the pieces of its script run in Node, as text (or the names
    not found)."""
    text = (docs / "layouts.html").read_text(encoding="utf-8")
    block = re.search(r'<script type="application/json" id="pad-layouts">(.*?)</script>', text, re.S)
    parts = {name: re.search(rf"^  (?:const|function) {name}\b[^\n]*$", text, re.M) for name in LAYOUTS_LINES}
    parts |= {name: re.search(FUNCTION.format(name), text, re.M | re.S) for name in LAYOUTS_FUNCTIONS}
    missing = [n for n, m in parts.items() if not m] + ([] if block else ["the pad-layouts block"])
    code = "\n".join(m.group(0) for m in parts.values() if m)
    return text, json.loads(block.group(1)) if block else None, code, missing


def page_low(text: str) -> str | None:
    """The lowest note a guide plays, as its <body data-gx-low> says (the text the page reads from its dataset)."""
    low = re.search(r'<body data-gx-low="(\d+)"', text)
    return low.group(1) if low else None


def base_for(tonic: int, low: int) -> int:
    """Pad 0 as GuideExquis.baseFor places it: the highest note named `tonic` not above `low`, within the menus' C0 to
    B5."""
    fits = [b for b in range(LOWEST, HIGHEST + 1) if b % len(moves.KEYS) == tonic]
    under = [b for b in fits if b <= low]
    return max(under) if under else min(fits)


def card_on_pads(h: int, layout: str, heard: list[int], low: int) -> tuple[int, list[int]]:
    """What a card of the layouts guide plays on home note `h`, the on-screen Exquis showing `layout`: its drawn
    shape's pads (`heard`: each one's half steps above the root's, shapes.drawn) from its root, the home note; pad 0
    where baseFor puts it under `low`; the root `k` octaves above pad 0, 2 when every note then has a pad of the device
    in that layout (pads.window_notes), else 1. Returns k and the MIDI notes."""
    octave, on = len(moves.KEYS), set(pads.window_notes(layout))
    offsets = [int(d) for d in heard]
    k = 2 if all(2 * octave + d in on for d in offsets) else 1
    return k, [base_for(h, low) + k * octave + d for d in offsets]


SMOOTH_MIDDLE = 5   # a progression's window when the moves tie: from a fourth below the home root (12 notes to the octave)


def in_window(names: list[int], w: int) -> list[int]:
    """Each note name of `names` at its one pitch in the window of an octave from MIDI note `w`, low to high."""
    return sorted(w + int(between(up(PitchClass(0), w), PitchClass(p))) for p in names)


def worst_move(chords: list[list[int]]) -> int:
    """The worst single move round a loop of voiced chords (MIDI notes), the last back to the first included: between
    two chords in a row, each note of the second that the first has not from the first's nearest note, each note of
    the first that the second has not to the second's nearest note; the largest of those distances."""
    worst = 0
    for i, a in enumerate(chords):
        b = chords[(i + 1) % len(chords)]
        worst = max([worst, *(min(abs(x - y) for y in a) for x in b if x not in a),
                     *(min(abs(x - y) for y in b) for x in a if x not in b)])
    return worst


def smooth_loop(h: int, pr: dict, low: int) -> tuple[int, int, list[list[int]]]:
    """A progression of the layouts guide as it sounds on home note `h`, whichever layout the on-screen Exquis shows
    (the owner's rule, "smooth, one octave"): H the home root two octaves above pad 0 (baseFor under `low`); for each
    window [H - s, H - s + 11], s from 0 to 11, every chord's note names (pitch.chord_tones above its root) at their one
    pitch in it, and the loop's worst move; the window kept has the smallest worst move, then the s nearest
    SMOOTH_MIDDLE, then the larger s (the lower window). Returns its bottom note, its worst move and the chords."""
    octave = len(moves.KEYS)
    top = base_for(h, low) + 2 * octave
    names = [[int(up(PitchClass(h), d + int(t))) for t in chord_tones(q)] for d, q, _ in pr["chords"]]
    rank = {s: (worst_move([in_window(c, top - s) for c in names]), abs(s - SMOOTH_MIDDLE), -s) for s in range(octave)}
    s = min(rank, key=lambda x: rank[x])
    return top - s, rank[s][0], [in_window(c, top - s) for c in names]


# The progressions on home note C as the owner's rule voices them, typed by hand: the window's bottom note, the chords
# low to high, the worst move round the loop
SMOOTH_ON_C = {
    "The four-chord loop": ("G3", "G3 C4 E4 / G3 B3 D4 / A3 C4 E4 / A3 C4 F4", 2),
    "The fifties loop": ("B♭3", "C4 E4 G4 / C4 E4 A4 / C4 F4 A4 / B3 D4 G4", 2),
    "ii V I, the I held": ("G3", "A3 C4 D4 F4 / G3 B3 D4 F4 / G3 B3 C4 E4", 2),
    "I IV V, the I held": ("B♭3", "C4 E4 G4 / C4 F4 A4 / B3 D4 G4", 2),
    "The four-chord loop from vi": ("G3", "A3 C4 E4 / A3 C4 F4 / G3 C4 E4 / G3 B3 D4", 2),
    "The minor loop down to V": ("D3", "E♭3 G3 C4 / D3 F3 B♭3 / E♭3 A♭3 C4 / D3 G3 B3", 2),
    "The minor loop by thirds": ("F3", "G3 C4 E♭4 / A♭3 C4 E♭4 / G3 B♭3 E♭4 / F3 B♭3 D4", 2),
    "The Dorian vamp": ("G3", "G3 C4 E♭4 / A3 C4 F4", 2),
    "Round the circle of fifths": ("G3", "A3 C4 E4 / A3 D4 F4 / G3 B3 D4 / G3 C4 E4", 3),
}


def root_moves(roots: list[int]) -> int:
    """The worst root move round a loop: the largest distance in half steps between two roots in a row, the last back
    to the first included."""
    return max(abs(roots[(i + 1) % len(roots)] - r) for i, r in enumerate(roots))


def shape_loop(h: int, pr: dict, low: int) -> tuple[int, int, list[list[int]]] | None:
    """A progression of the layouts guide in its first voicing on home note `h`, whichever layout the on-screen Exquis
    shows (the owner's rule, "the shapes"): each chord its quality's tones (pitch.chord_tones, unfolded) above its root,
    the root lowest, as a card of the map plays it; H the home root two octaves above pad 0 (baseFor under `low`); for
    each window [H - s, H - s + 11], s from 0 to 11, every root at its one pitch in it. Kept: first a window where every
    note has a pad of the device in both layouts (pads.window_notes), then the smallest worst root move (root_moves),
    then the s nearest SMOOTH_MIDDLE, then the larger s (the lower window). Returns its bottom note, its worst root
    move and the chords; None when no window fits."""
    octave = len(moves.KEYS)
    pad0 = base_for(h, low)
    top = pad0 + 2 * octave
    on_both = set(pads.window_notes(LAYOUT_NAMES[0])) & set(pads.window_notes(LAYOUT_NAMES[1]))

    def chords(w: int) -> list[list[int]]:
        return [[in_window([int(up(PitchClass(h), d))], w)[0] + int(t) for t in chord_tones(q)] for d, q, _ in pr["chords"]]

    rank = {s: (root_moves([c[0] for c in chords(top - s)]), abs(s - SMOOTH_MIDDLE), -s) for s in range(octave)
            if all(m - pad0 in on_both for c in chords(top - s) for m in c)}
    if not rank:
        return None
    s = min(rank, key=lambda x: rank[x])
    return top - s, rank[s][0], chords(top - s)


# The progressions on home note C in the first voicing, the shapes, typed by hand: the window of roots' bottom note,
# the chords low to high (the root first), the worst root move round the loop
SHAPES_ON_C = {
    "The four-chord loop": ("F3", "C4 E4 G4 / G3 B3 D4 / A3 C4 E4 / F3 A3 C4", 7),
    "The fifties loop": ("F3", "C4 E4 G4 / A3 C4 E4 / F3 A3 C4 / G3 B3 D4", 5),
    "ii V I, the I held": ("G3", "D4 F4 A4 C5 / G3 B3 D4 F4 / C4 E4 G4 B4", 7),
    "I IV V, the I held": ("A♭3", "C4 E4 G4 / F4 A4 C5 / G4 B4 D5", 7),
    "The four-chord loop from vi": ("F3", "A3 C4 E4 / F3 A3 C4 / C4 E4 G4 / G3 B3 D4", 7),
    "The minor loop down to V": ("G3", "C4 E♭4 G4 / B♭3 D4 F4 / A♭3 C4 E♭4 / G3 B3 D4", 5),
    "The minor loop by thirds": ("G3", "C4 E♭4 G4 / A♭3 C4 E♭4 / E♭4 G4 B♭4 / B♭3 D4 F4", 7),
    "The Dorian vamp": ("G3", "C4 E♭4 G4 / F4 A4 C5", 5),
    "Round the circle of fifths": ("G3", "A3 C4 E4 / D4 F4 A4 / G3 B3 D4 / C4 E4 G4", 7),
}
SHAPES_WORST = 7   # the largest root move the shapes may make, a fifth: on all nine progressions in all 12 keys


def midi_of(name: str) -> int:
    """A MIDI note from its name and octave, middle C being C4: "B♭3" -> 58."""
    return int(named_note(name[:-1])) + (int(name[-1]) + 1) * len(moves.KEYS)


def cut(text: str, start: str):
    """The piece of a guide's main script whose line begins (two spaces in) with `start`: to its closing brace when
    the line opens a block, to the first line ending in ; when it ends in a comma, else that line (or None)."""
    first = re.search(rf"^  {re.escape(start)}[^\n]*$", text, re.M)
    if not first or not first.group(0).endswith(("{", ",")):
        return first
    end = r"^  \}$" if first.group(0).endswith("{") else r";$"
    return re.search(rf"^  {re.escape(start)}.*?{end}", text, re.M | re.S)


def major_key(h: int, names: list[list[str]]) -> dict:
    """The key a layouts guide's figure hands the on-screen Exquis on home note `h`: its major key (Theory.key), the
    note names the page's (theory.js's, checked against the code by scripts/theory_js_test.py)."""
    home = PitchClass(h)
    return {"tonic": h, "scale": [int(up(home, i)) for i in scales.MAJOR_SCALE], "names": names[h],
            "label": f"{names[h][h]} major"}


def check_layouts_panel(node: str, docs: Path) -> tuple[list[str], int, dict]:
    """docs/layouts.html's chords as the sound and the on-screen Exquis get them, in Node (its own shapeChord,
    progChord, panelChord, homeNote, layoutPlayed and modeKey, cut from the page, with the real GuideExquis.baseFor and
    a stand-in for GuideExquis.padLayout). First the facts the drawings rest on, from the data block and
    hearsight/shapes.py: in both layouts every card's shape is shapes.drawn's and its pads play its quality's notes
    (pitch.chord_tones, each in some octave), and every root of a progression's path is the chord's root above the home note, modulo the octave. Then on
    each of the 12 home notes, the on-screen Exquis showing each layout: every card hands its chord on the home note
    (name, root, pitch classes) and the home note's major key, and every chord of every progression its own. A card's
    notes as card_on_pads works them out (pad 0 on baseFor(home, data-gx-low), the home root two octaves up unless a
    note would then have no pad of the device, else one), each on a pad, those of its drawn shape's pads; shown neither
    layout, the Exquis layout's. A progression's in each voicing of the page's switch (progChord, as a chip and the
    loop play it). The shapes, as shape_loop works them out: each chord its root, lowest, and the tones a card of its
    quality plays above it; the roots inside one window of an octave; every note on a pad of both layouts; no root
    move above SHAPES_WORST (the largest found is reported); on C the shapes typed by hand (SHAPES_ON_C). The smooth
    voicing, as smooth_loop works it out, the owner's rule: each chord its note
    names once each, all inside one window of an octave, a note two chords in a row share at one pitch (the last to
    the first too), every note on a pad of both layouts, the window the page picks (progWindow) the rule's, and on C
    the voicings typed by hand (SMOOTH_ON_C). In both, the same notes whichever layout is shown. The voicing on load
    (storedVoicing, the storage refused, empty or holding a choice) and kept (keepVoicing, then read back); the
    switch's two buttons and their wiring. Every note played is in the page's list of notes decoded ahead, its lowest and
    highest. Every mode's key has the home note as tonic, so pad 0 moves only with the home note; the page hands the
    panel a key only from the home note (the cards, the menu's redraw, the progressions with their mode), and the
    chips and the loop play their chords through progChord."""
    from hearsight import shapes  # noqa: PLC0415
    text, data, code, missing = layouts_parts(docs)
    low = page_low(text)
    if missing or low is None:
        return [f"layouts.html: no {', '.join(missing or ['<body data-gx-low>'])} in its main script"], 1, {}
    shown = [*LAYOUT_NAMES, "neither"]
    done = subprocess.run([node, "-e", LAYOUTS_RUNNER], input=json.dumps({"code": code, "data": data, "shared": shared_files(docs),
                                                                          "guide": str(docs / "guide_exquis.js"), "low": low,
                                                                          "shown": shown, "voicingKey": VOICING_KEY},
                                                                         ensure_ascii=False),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"layouts.html's shapeChord, progChord, modeKey and drawShape failed in Node (code {done.returncode}): "
                f"{done.stderr.strip()[-400:]}"], 1, {}
    got = json.loads(done.stdout)
    bad: list[str] = []
    n = 0
    names = got["names"]   # theory.js's, the code's (scripts/theory_js_test.py)
    qualities = [q for g in data["groups"] for q in g["qualities"]]
    for layout in LAYOUT_NAMES:
        for q in qualities:
            n += 1
            heard = [pads.pitch(layout, (a, b)) for a, b in q[layout]]
            if (q[layout] != [list(p) for p in shapes.drawn(layout, q["q"])] or heard != q["heard"]
                    or sorted(d % len(moves.KEYS) for d in heard) != sorted(int(d) for d in chord_tones(q["q"]))):
                bad.append(f"layouts.html, the {q['q'] or 'major'} shape on the {layout} layout is {q[layout]}, playing "
                           f"{heard} above its root: not shapes.drawn's, or not its tones {q['tones']}")
        for pr in data["progressions"]:
            n += 1
            roots = [int(up(PitchClass(0), pads.pitch(layout, (a, b)))) for a, b in pr["pads"][layout]["roots"]]
            if roots != [d for d, _, _ in pr["chords"]]:
                bad.append(f"layouts.html, {pr['name']} on the {layout} layout: the path's roots {roots} above the home "
                           f"note, where the chords' are {[d for d, _, _ in pr['chords']]}")
    lowest = int(low)
    octave = len(moves.KEYS)
    notes_played: set[int] = set()
    on_both = set(pads.window_notes(LAYOUT_NAMES[0])) & set(pads.window_notes(LAYOUT_NAMES[1]))
    qtones = {q["q"]: q["tones"] for q in qualities}   # the half steps above its root a card of each quality plays
    shapes_worst = 0   # the largest root move of the shapes, every progression, home note and layout shown
    for layout in shown:
        played = LAYOUT_NAMES[0] if layout == "neither" else layout   # the Exquis layout when it shows neither
        on = set(pads.window_notes(played))
        for h, run in enumerate(got["played"][layout]):
            home = PitchClass(h)
            want_key = major_key(h, names)
            pad0 = base_for(h, lowest)
            where = f"layouts.html, home note {names[h][h]}, the on-screen Exquis on {layout}"
            for card, q in zip(run["cards"], qualities, strict=True):
                n += 1
                c = card["chord"]
                k, want = card_on_pads(h, played, q["heard"], lowest)
                shape = [want[0] + pads.pitch(played, (a, b)) for a, b in q[played]]
                notes_played |= set(c["notes"])
                if (c["name"] != names[h][h] + q["q"] or c["root"] != h
                        or c["pcs"] != [int(up(home, d)) for d in q["heard"]] or c["notes"] != want
                        or c["notes"] != shape or not all(m - pad0 in on for m in c["notes"]) or card["key"] != want_key):
                    bad.append(f"{where}, card {q['q'] or 'major'}: hands {c} in {card['key']['label']}, where it is "
                               f"{names[h][h] + q['q']} on {h}, the notes {want} (the home root {k} octaves above pad 0 "
                               f"at {pad0}: its shape's pads), in {want_key['label']}")
                n += 1
                other = ALSO_CALLED.get(q["q"])
                want_also = f"{other[0]}, {names[h][h]}{other[1]}" if other else ""
                if card["also"] != want_also:
                    bad.append(f"{where}, card {q['q'] or 'major'}: its line under the title is {card['also']!r}, "
                               f"where it is {want_also!r}")
            for pr, chords in zip(data["progressions"], run["shapes"], strict=True):
                n += 1
                mode_names = got["keyNames"][pr["mode"]][h]
                rule = shape_loop(h, pr, lowest)
                if rule is None:
                    bad.append(f"{where}, {pr['name']} as shapes: no window of roots has every note on a pad of both layouts")
                    continue
                w, worst, want = rule
                problems = [f"chord {i + 1} hands {c}, where it is {want_c} ({mode_names[int(up(home, d))] + q})"
                            for i, (c, want_c, (d, q, _)) in enumerate(zip(chords, want, pr["chords"], strict=True))
                            if c["notes"] != want_c or c["root"] != int(up(home, d))
                            or c["pcs"] != [int(up(home, d + int(t))) for t in chord_tones(q)]
                            or c["name"] != mode_names[int(up(home, d))] + q]
                # the rule's promises, each on its own: a chord is its root, lowest, and its quality's tones above it
                # as a card of that quality plays them; the roots in one window of an octave; a root move at most
                # SHAPES_WORST
                problems += [f"chord {i + 1}'s notes {c['notes']} are not its root and the {q or 'major'} card's tones {qtones[q]}"
                             for i, (c, (_, q, _)) in enumerate(zip(chords, pr["chords"], strict=True))
                             if [m - c["notes"][0] for m in c["notes"]] != qtones[q] or int(up(PitchClass(0), c["notes"][0])) != c["root"]]
                roots = [c["notes"][0] for c in chords]
                if max(roots) - min(roots) >= octave:
                    problems.append(f"the roots {roots}, more than one window of {octave}")
                shapes_worst = max(shapes_worst, root_moves(roots))
                if root_moves(roots) > SHAPES_WORST:
                    problems.append(f"the roots {roots}: a move of {root_moves(roots)} half steps, more than {SHAPES_WORST}")
                loose = [m for c in chords for m in c["notes"] if m - pad0 not in on_both]
                if loose:
                    problems.append(f"the notes {loose} on no pad of one of the layouts")
                notes_played |= {m for c in chords for m in c["notes"]}
                if problems:
                    bad.append(f"{where}, {pr['name']} as shapes (pad 0 at {pad0}, the rule's window from {w}, worst root "
                               f"move {worst}): " + "; ".join(problems[:3]))
            for pr, chords, window in zip(data["progressions"], run["smooth"], run["windows"], strict=True):
                n += 1
                w, worst, want = smooth_loop(h, pr, lowest)
                mode_names = got["keyNames"][pr["mode"]][h]
                problems = [f"chord {i + 1} hands {c}, where it is {want_c} ({mode_names[int(up(home, d))] + q})"
                            for i, (c, want_c, (d, q, _)) in enumerate(zip(chords, want, pr["chords"], strict=True))
                            if c["notes"] != want_c or c["root"] != int(up(home, d))
                            or c["pcs"] != [int(up(home, d + int(t))) for t in chord_tones(q)]
                            or c["name"] != mode_names[int(up(home, d))] + q]
                # the rule's promises, each on its own: a chord is its note names once each; the loop in one window
                # of an octave; a note two chords in a row share at one pitch (the last chord to the first too)
                problems += [f"chord {i + 1}'s notes {c['notes']} are not its note names {c['pcs']} once each"
                             for i, c in enumerate(chords)
                             if sorted(int(up(PitchClass(0), m)) for m in c["notes"]) != sorted(c["pcs"])]
                every = [m for c in chords for m in c["notes"]]
                if max(every) - min(every) >= octave:
                    problems.append(f"the notes {min(every)} to {max(every)}, more than one window of {octave}")
                for i, c in enumerate(chords):
                    after = chords[(i + 1) % len(chords)]
                    at = {int(up(PitchClass(0), m)): m for m in c["notes"]}
                    moved = [(at[pc], m) for m in after["notes"] if (pc := int(up(PitchClass(0), m))) in at and at[pc] != m]
                    if moved:
                        problems.append(f"chords {i + 1} and {(i + 1) % len(chords) + 1} share a note at other pitches {moved}")
                if window != w:
                    problems.append(f"the window from {window}, where the rule picks {w} (worst move {worst})")
                loose = [m for m in every if m - pad0 not in on_both]
                if loose:
                    problems.append(f"the notes {loose} on no pad of one of the layouts")
                notes_played |= set(every)
                if problems:
                    bad.append(f"{where}, {pr['name']} (pad 0 at {pad0}): " + "; ".join(problems[:3]))
    for h in range(octave):
        for v in VOICINGS:
            n += 1
            heard = {layout: got["played"][layout][h][v] for layout in shown}
            if any(x != heard[shown[0]] for x in heard.values()):
                bad.append(f"layouts.html, home note {names[h][h]}: the progressions as {v} sound other notes with the "
                           "on-screen Exquis on another layout")
    on_c = got["played"][shown[0]][0]
    for pr, chords, window in zip(data["progressions"], on_c["smooth"], on_c["windows"], strict=True):
        n += 1
        bottom, voicings, worst = SMOOTH_ON_C.get(pr["name"], ("", "", 0))
        typed = [[midi_of(x) for x in v.split()] for v in voicings.split(" / ")] if voicings else []
        rule = smooth_loop(0, pr, lowest)
        if not typed or [c["notes"] for c in chords] != typed or window != midi_of(bottom) or rule != (midi_of(bottom), worst, typed):
            bad.append(f"layouts.html, {pr['name']} on C: {[c['notes'] for c in chords]} from {window}, the rule "
                       f"{rule}, where the voicings typed are {voicings or 'missing'} from {bottom} (worst move {worst})")
    for pr, chords in zip(data["progressions"], on_c["shapes"], strict=True):
        n += 1
        bottom, voicings, worst = SHAPES_ON_C.get(pr["name"], ("", "", 0))
        typed = [[midi_of(x) for x in v.split()] for v in voicings.split(" / ")] if voicings else []
        rule = shape_loop(0, pr, lowest)
        if not typed or [c["notes"] for c in chords] != typed or rule != (midi_of(bottom), worst, typed):
            bad.append(f"layouts.html, {pr['name']} as shapes on C: {[c['notes'] for c in chords]}, the rule {rule}, "
                       f"where the shapes typed are {voicings or 'missing'}, roots from {bottom} (worst root move {worst})")
    # Where the pads decide the shapes' window, on made-up inputs: the IV with a tone 17 half steps up, then the V, on
    # C. The smallest root move (2) and nearest the middle would be F4 G4, but F4's top note is on no pad of the Exquis
    # layout (40 half steps above pad 0 its highest): F3 G3. On the I, no window fits: the page says so and stops
    n += 1
    top = base_for(0, lowest) + 2 * octave
    if got["madeUp"]["roots"] != [top - 7, top - 5] or "no window" not in str(got["madeUp"]["none"]):
        bad.append(f"layouts.html, the shapes on made-up wide chords on C: the roots {got['madeUp']['roots']}, where "
                   f"they are {[top - 7, top - 5]} (F3 G3); with no window that fits, {got['madeUp']['none']}, where it "
                   "stops with an error")
    # The voicing on load: the shapes when nothing good is kept (or the storage refused), else the choice kept; a
    # choice kept is read back, and with the storage refused the switch still works
    want_loads = {"refused": VOICINGS[0], "empty": VOICINGS[0], "smooth": "smooth", "shapes": "shapes",
                  "another": VOICINGS[0], "not JSON": VOICINGS[0]}
    n += 1
    if dict(got["loads"]) != want_loads:
        bad.append(f"layouts.html, the voicing on load: {dict(got['loads'])}, where it is {want_loads} (shapes by default)")
    n += 1
    if got["keeps"] != [[v, v, json.dumps(v), v] for v in ("smooth", "shapes")] or got["refusedKeep"] != "shapes":
        bad.append(f"layouts.html, the voicing kept (choice, now, stored, read back): {got['keeps']}; with the storage "
                   f"refused {got['refusedKeep']}")
    for h, keys in enumerate(got["modes"]):
        n += 1
        if any(key["tonic"] != h for _, key in keys):
            bad.append(f"layouts.html, home note {names[h][h]}: a mode's key has another tonic "
                       f"({[(m, k['tonic']) for m, k in keys]}): pad 0 would move between sections")
    # The notes decoded ahead: the page's list, every note the figures play and no further
    n += 1
    ahead = re.search(r"for \(let m = (\d+); m <= (\d+); m\+\+\) played\.push\(m\);", text)
    if not ahead or (int(ahead.group(1)), int(ahead.group(2))) != (min(notes_played), max(notes_played)):
        bad.append(f"layouts.html: the notes decoded ahead are {ahead.group(0) if ahead else 'not found'}, where the "
                   f"figures play {min(notes_played)} to {max(notes_played)}")
    # Where a key is handed to the panel: the cards and the redraw in the home note's major key, the progressions in
    # their mode; `home` set by the menu alone
    needed = ('sound(shapeChord(q, home), 1.5, modeKey("major", home));',
              "sound(progChord(pr, i, keyHome), 1.5, modeKey(pr.mode, keyHome));",
              "sound(progChord(card.pr, i, keyHome), beats * BEAT + 0.3, modeKey(card.pr.mode, keyHome));",
              'GuideExquis.show(null, modeKey("major", home));',
              'homeSel.addEventListener("change", () => { home = +homeSel.value; stopAll(); drawHome(); });')
    for line in needed:
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line}`")
    n += 1
    shows = re.findall(r"GuideExquis\.show\((.*?)\);", text)
    if sorted(shows) != sorted(["chord, key, { onsets }", 'null, modeKey("major", home)']):
        bad.append(f"layouts.html hands the panel {shows}: only sound() and the home note's redraw may")
    n += 1
    if re.findall(r"\bhome = (.*?);", text) != ["0", "+homeSel.value"]:
        bad.append("layouts.html sets the home note elsewhere than from its menu")
    # The switch: its two buttons, the shapes first, each keeping its choice when pressed and showing it
    n += 1
    switch = re.findall(r'data-voicing="(\w+)"', text)
    wired = 'b.addEventListener("click", () => { keepVoicing(b.dataset.voicing); showVoicing(); })'
    if switch != list(VOICINGS) or wired not in text:
        bad.append(f"layouts.html: the voicing switch's buttons {switch}, where they are {list(VOICINGS)}, each wired by "
                   f"`{wired}`")
    return bad, n, {"text": text, "data": data, "got": got, "shapes_worst": shapes_worst}


def check_shape_map(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's drawings of chord shapes, drawn by the page's own drawShape in Node: each cut to its own
    shape (the box round it, half a pad more on each side), at its scale (1.05 on the map, 0.75 in the
    progressions); every pad on one grid: each lit pad's hexagon centred where a pale pad at that place is (at(p, r),
    r the pale pads' grid), every line and triangle corner between chord tones on those centres, and each lit pad
    named by its note (the layout's steps, hearsight/pads.py). One menu on the page, the Home note."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, got = run["text"], run["got"]
    names = got["names"][0]   # the names in C major, which drawShape is given here
    bad: list[str] = []
    n = 0
    near = lambda a, b: abs(a[0] - b[0]) <= 0.15 and abs(a[1] - b[1]) <= 0.15  # noqa: E731 (points kept to 0.1 px)
    centre = lambda pts: [sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)]  # noqa: E731

    def patch(shape):   # the pads (a, b) in the box of whole half pads (a - b) and rows (a + b) round the shape, half a pad more
        xs, ys = [a - b for a, b in shape], [a + b for a, b in shape]
        x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, math.floor(min(ys) - 0.5), math.ceil(max(ys) + 0.5)
        return sorted([(x + y) // 2, (y - x) // 2] for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if (x + y) % 2 == 0)

    for d in got["drawings"]:
        where = f"layouts.html, {d['where']} ({d['layout']})"
        n += 1
        if sorted(d["places"]) != patch(d["shape"]) or len(d["hexes"]) != len(d["places"]):
            bad.append(f"{where}: drawn on {len(d['hexes'])} pads at {sorted(d['places'])}, where its own patch is "
                       f"{patch(d['shape'])}")
            continue
        n += 1
        scale = d["width"] / d["viewBox"][2]
        if abs(scale - (d["scale"] or 1.05)) > 0.01:
            bad.append(f"{where}: drawn at {scale:.3f} px a unit, where it is {d['scale'] or 1.05}")
        pale = [h for h in d["hexes"] if "pale" in h["cls"]]
        lit = [h for h in d["hexes"] if "pale" not in h["cls"]]
        far = max(range(len(pale)), key=lambda k: math.hypot(*d["paleUnit"][k]))
        r = math.hypot(*centre(pale[far]["pts"])) / math.hypot(*d["paleUnit"][far])   # the pale pads' grid
        grid = [[u[0] * r, u[1] * r] for u in d["unit"]]                                  # at(p, r) of each chord tone
        n += 1
        if any(not near(centre(h["pts"]), [u[0] * r, u[1] * r]) for h, u in zip(pale, d["paleUnit"], strict=True)):
            bad.append(f"{where}: the pale pads are not on one grid")
        n += 1
        if [h["cls"] for h in lit] != ["pad root"] + ["pad tone"] * (len(d["shape"]) - 1) or any(
                not near(centre(h["pts"]), g) for h, g in zip(lit, grid, strict=True)):
            bad.append(f"{where}: the lit pads centred at {[[round(v, 1) for v in centre(h['pts'])] for h in lit]}, where "
                       f"their places on the grid are {[[round(v, 1) for v in g] for g in grid]}")
        n += 1
        # Each lit pad named by its note, the root on C: the layout's steps from pads.py, the names from the code
        n += 1
        want = [names[int(pads.note(d["layout"], PitchClass(0), (a, b)))] for a, b in d["shape"]]
        if d["labels"] != want:
            bad.append(f"{where}: the pads of {d['shape']} named {d['labels']}, where their notes are {want}")
        ends = [p for line in d["lines"] for p in line] + [p for tri in d["tris"] for p in tri]
        if any(not any(near(p, g) for g in grid) for p in ends):
            bad.append(f"{where}: a line or triangle between chord tones ends off the lit pads' centres "
                       f"({[p for p in ends if not any(near(p, g) for g in grid)][:3]})")
    # The page draws them as run above: the map's cards at drawShape's own scale, the small shapes at 0.75
    n += 1
    calls = re.findall(r"drawShape\((.*?)\);", text)
    if sorted(calls) != sorted(["svg, LAYOUTS[i], q[LAYOUTS[i]], home, names)",
                                'm.querySelector("svg"), layout, P.shapes[i], mod(keyHome + c[0]), names, 0.75']):
        bad.append(f"layouts.html draws chord shapes as {calls}, not as checked here")
    # Each card shows the line alsoCalled gives under its title, hidden when there is none
    n += 1
    if '<h4></h4><p class="aka" hidden></p>' not in text or not re.search(
            r"also = alsoCalled\(q\.q, names\[home\]\);\s*aka\.textContent = also;\s*aka\.hidden = !also;", text):
        bad.append("layouts.html: a card of the map does not show alsoCalled's line under its title")
    # One menu for the whole page
    n += 1
    selects = re.findall(r"<select[^>]*>", text)
    if selects != ['<select id="home-sel">'] or re.search(r"root-sel|key-sel|MAP_BOX", text):
        bad.append(f"layouts.html has the menus {selects} (or a root-sel / key-sel / MAP_BOX left): one, the home note, "
                   "is wanted, and each shape on its own patch")
    lines = sum(len(d["lines"]) + len(d["tris"]) for d in got["drawings"])
    return bad, n, f"{len(got['drawings'])} drawings, {lines} lines and triangles"


def check_complete_range(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's own completeRange, run in Node on every setting of its data block, against Python: the
    notes are pads.window_notes, the run as long as best_layout.complete, every note of it on a pad and the half step
    just below and just above on none; each half step from the lowest note to the highest "in" the run, "out" of it
    but on a pad, or a "gap" on no pad. The figure of section 2 draws the tilted Tonnetz's from it, redrawn with the
    home note, and its HTML holds none of the numbers (they are counted by the page)."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, got = run["text"], run["got"]
    bad: list[str] = []
    n = 0
    for name, r in got["ranges"].items():
        notes = pads.window_notes(name)
        on = set(notes)
        where = f"layouts.html, completeRange({name!r})"
        n += 1
        if r["notes"] != notes or (r["lo"], r["hi"]) != (min(notes), max(notes)):
            bad.append(f"{where}: the notes {r['notes']} from {r['lo']} to {r['hi']}, where window_notes gives {notes}")
            continue
        low, high = r["low"], r["high"]
        n += 1
        if high - low + 1 != best_layout.complete(name):
            bad.append(f"{where}: a run of {high - low + 1} ({low} to {high}), where best_layout.complete is "
                       f"{best_layout.complete(name)}")
        n += 1
        if not all(x in on for x in range(low, high + 1)) or low - 1 in on or high + 1 in on:
            bad.append(f"{where}: {low} to {high} is not a run of notes on pads closed at both ends")
        n += 1
        want = ["gap" if x not in on else "in" if low <= x <= high else "out" for x in range(min(notes), max(notes) + 1)]
        if r["cells"] != want:
            diff = [(x, a, b) for x, a, b in zip(range(min(notes), max(notes) + 1), r["cells"], want, strict=False) if a != b]
            bad.append(f"{where}: the half steps (note, page, wanted) {diff[:5]} (and {len(r['cells'])} cells, "
                       f"{len(want)} wanted)")
    # The figure: drawn from the tilted Tonnetz's range, with the home note; its numbers not typed into its HTML
    needed = ('const RANGE = completeRange("tonnetz");', "    drawRange();\n", 'id="range-board"', 'id="range-strip"',
              'id="range-say"')
    for line in needed:
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line.strip()}`")
    n += 1
    fig = re.search(r'<figure id="range-fig">(.*?)</figure>', text, re.S)
    t = got["ranges"].get("tonnetz")
    typed = sorted({str(v) for v in ((t["low"], t["high"], t["high"] - t["low"] + 1) if t else ())}
                   & set(re.findall(r"\d+", re.sub(r"<[^>]*>", " ", fig.group(1)) if fig else "")))   # its words
    if not fig or typed:
        bad.append(f"layouts.html: the complete range's figure {'is missing' if not fig else f'has {typed} typed in'}")
    return bad, n, f"{len(got['ranges'])} settings"


def check_room_table(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's table of room for chord moves, from its own roomRows (cut from the page and run in Node with
    its data block), against Python: one row per setting in pads.SETTINGS' order, each with the step a pad makes along
    the player's right, up-right and up-left and the longest line of pads (pads.room), and after how many pads the same
    note name comes back (best_layout.comes_back), the words of each cell saying those two numbers; the table filled
    from roomRows, each step named by the page's stepCell."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, rows = run["text"], run["got"]["room"]
    bad: list[str] = []
    n = 1
    if [r["name"] for r in rows] != list(pads.SETTINGS):
        bad.append(f"layouts.html, roomRows: the settings {[r['name'] for r in rows]}, where pads.SETTINGS has {list(pads.SETTINGS)}")
    for r in rows:
        if r["name"] not in pads.SETTINGS:
            continue
        n += 1
        want = [{"step": step, "pads": k, "back": best_layout.comes_back(step)} for step, k in pads.room(r["name"])]
        got = [{x: c[x] for x in ("step", "pads", "back")} for c in r["cells"]]
        if got != want or r["kept"] != pads.SETTINGS[r["name"]].kept:
            bad.append(f"layouts.html, roomRows, {r['name']}: {got}, where pads.room and comes_back give {want}")
        n += 1
        said = [c["say"] for c in r["cells"]]
        if any(f"{c['pads']} pads" not in c["say"] or not c["say"].endswith(f" {c['back']}") for c in r["cells"]):
            bad.append(f"layouts.html, roomRows, {r['name']}: the cells say {said}")
    for line in ('<table id="room-table">', "for (const row of roomRows())", "stepCell(c.step)",
                 'document.getElementById("room-table").appendChild(tr);'):
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line}`")
    return bad, n, f"{len(rows)} settings"


def check_strip_table(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's table of chords in a row, from its own stripRows (cut from the page and run in Node with its
    data block), against Python: a row per setting of the Tonnetz layout in pads.SETTINGS' order, a cell per cycle (L
    and R, P and L, P and R): the step along which a row of triangles walks it (triads.along), the most triangles in a
    row that way (pads.strips) and the cycle's length (triads.cycle), the cell's words saying both; the table filled
    from stripRows, each step named by the page's stepCell."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, rows = run["text"], run["got"]["strips"]
    bad: list[str] = []
    n = 1
    want_names = [s for s, st_ in pads.SETTINGS.items() if st_.layout == "tonnetz"]
    if [r["name"] for r in rows] != want_names:
        bad.append(f"layouts.html, stripRows: the settings {[r['name'] for r in rows]}, where the Tonnetz ones are {want_names}")
    order = [("L", "R"), ("P", "L"), ("P", "R")]
    for r in rows:
        if r["name"] not in pads.SETTINGS:
            continue
        n += 1
        cells = {triads.along(step): (step, k) for step, k in pads.strips(r["name"])}
        want = [{"flips": "".join(f), "step": cells[f][0], "triangles": cells[f][1],
                 "length": len(triads.cycle(*f, triads.TRIADS[0]))} for f in order]
        got = [{x: c[x] for x in ("flips", "step", "triangles", "length")} for c in r["cells"]]
        if got != want or r["kept"] != pads.SETTINGS[r["name"]].kept:
            bad.append(f"layouts.html, stripRows, {r['name']}: {got}, where pads.strips and triads.cycle give {want}")
        n += 1
        if any(f"{c['triangles']} chords" not in c["say"] or not c["say"].endswith(f" {c['length']}") for c in r["cells"]):
            bad.append(f"layouts.html, stripRows, {r['name']}: the cells say {[c['say'] for c in r['cells']]}")
    for line in ('<table id="strips-table">', "for (const row of stripRows())", "stepCell(c.step)",
                 'document.getElementById("strips-table").appendChild(tr);'):
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line}`")
    return bad, n, f"{len(rows)} settings"


MODE_NAMES = ["Lydian", "Ionian", "Mixolydian", "Dorian", "Aeolian", "Phrygian", "Locrian"]  # brightest first
FOURTH, FIFTH = 3, 4   # degrees of the major scale counted from 0: the Lydian tonic, and each next mode's tonic


def mode_sweep() -> tuple[list[int], list[int]]:
    """The seven modes of a major key in one sweep, worked out from scales.MAJOR_SCALE: the notes it plays in half
    steps above the Lydian tonic (the fourth degree), each mode from its tonic up an octave, each next from the fifth
    note of the one before, low to high (a mode's top notes are the next one's first); where each mode's tonic is."""
    scale, octave = list(scales.MAJOR_SCALE), len(moves.KEYS)
    size = len(scale)
    needed = [scale[(FOURTH + i) % size] - scale[FOURTH] + octave * ((FOURTH + i) // size)
              for i in range(FIFTH * (len(MODE_NAMES) - 1) + size + 1)]
    return needed, [FIFTH * k for k in range(len(MODE_NAMES))]


def row_places(notes: list[int], needed: list[int]) -> list[tuple[int, int, list[int]]]:
    """The row places of a setting whose pads play `notes` (pads.window_notes): each pad of pads.WINDOW with the next
    six up-right of it on the device too; the note on it (the Lydian tonic, put there) and the notes needed no pad plays."""
    index, on = {p: i for i, p in enumerate(pads.WINDOW)}, set(notes)
    return [(i, notes[i], [d for d in needed if notes[i] + d not in on]) for i, (a, b) in enumerate(pads.WINDOW)
            if all((a + k, b) in index for k in range(len(MODE_NAMES)))]


def check_mode_sweep(run: dict) -> tuple[list[str], int, str]:
    """docs/layouts.html's own modeSweep, run in Node on every setting of its data block, against the same worked out
    here from pads.window_notes, pads.WINDOW and scales.MAJOR_SCALE: the seven modes of a major key, brightest first,
    each from its tonic up an octave, the first from the Lydian tonic (the fourth degree), each next from the fifth
    note of the one before. The notes needed (in half steps above the Lydian tonic), every row place (a pad with the
    next six up-right of it on the device, the Lydian tonic on it) with the notes no pad plays and those outside the
    complete range, the places that miss nothing. On the tilted Tonnetz: exactly one, the second pad of the long
    middle row, the seven tonics on the seven pads of the row, the top note the complete range's last, every note
    but the lowest inside it, the lowest on a pad outside it with the half step above a gap and not in the scale;
    with the Lydian tonic on pad 0 its second and third notes in the bass corner's gaps. The figure drawn from it,
    redrawn with the home note, its words holding none of those numbers."""
    if not run:
        return ["layouts.html's functions did not run (see panel)"], 1, ""
    text, got = run["text"], run["got"]
    bad: list[str] = []
    n = 1
    if [m.split(" ")[0] for m in got["modeNames"]] != MODE_NAMES:
        bad.append(f"layouts.html: the modes {got['modeNames']}, where brightest first they are {MODE_NAMES}")
    scale, octave, fourth, fifth = list(scales.MAJOR_SCALE), len(moves.KEYS), FOURTH, FIFTH
    size = len(scale)
    needed, starts = mode_sweep()
    for k, s in enumerate(starts):   # each mode is the scale from its own degree, and starts on the last one's fifth note
        n += 1
        steps = [needed[s + j + 1] - needed[s + j] for j in range(size)]
        rotated = [scale[(j + 1) % size] - scale[j] + (octave if j == size - 1 else 0) for j in range(size)]
        want = rotated[(fourth + fifth * k) % size:] + rotated[:(fourth + fifth * k) % size]
        if steps != want or (k and needed[s] - needed[starts[k - 1]] != scale[fifth]):
            bad.append(f"guide_page_test: mode {MODE_NAMES[k]} worked out as steps {steps}, where it is {want}")
    index = {p: i for i, p in enumerate(pads.WINDOW)}
    full_tonnetz = None
    for name, sw in got["sweeps"].items():
        notes, where = pads.window_notes(name), f"layouts.html, modeSweep({name!r})"
        on = set(notes)
        low_r, high_r = got["ranges"][name]["low"], got["ranges"][name]["high"]
        n += 1
        if sw["needed"] != needed or sw["starts"] != starts or sw["lydian"] != scale[fourth]:
            bad.append(f"{where}: the notes needed {sw['needed']} from {sw['starts']}, where they are {needed} from {starts}")
            continue
        places = [{"pad": i, "low": low, "missing": missing,
                   "outside": [d for d in needed if low + d in on and not low_r <= low + d <= high_r]}
                  for i, low, missing in row_places(notes, needed)]
        n += 1
        if sw["places"] != places:
            diff = [(w["pad"], g, w) for g, w in zip(sw["places"], places, strict=False) if g != w]
            bad.append(f"{where}: {len(sw['places'])} row places, {len(places)} wanted; first differences {diff[:3]}")
        n += 1
        full = [p["pad"] for p in places if not p["missing"]]
        if sw["full"] != full:
            bad.append(f"{where}: the places that miss nothing {sw['full']}, where they are {full}")
        if name == "tonnetz":
            full_tonnetz = (places, full, notes, low_r, high_r)
    # The tilted Tonnetz: the one place, and how it sits in the complete range
    n += 1
    if not full_tonnetz:
        bad.append("layouts.html: no sweep for the tilted Tonnetz")
    else:
        places, full, notes, low_r, high_r = full_tonnetz
        if len(full) != 1:
            bad.append(f"tilted Tonnetz: the places that miss nothing are {full}, where one is expected")
        else:
            start = full[0]
            a, b = pads.WINDOW[start]
            low = notes[start]
            sweep = [low + d for d in needed]
            row = sorted(p[0] for p in pads.WINDOW if p[1] == b)
            facts = {
                "the second pad of the long middle row": b == pads.WINDOW[0][1] == pads.WINDOW[-1][1] and row.index(a) == 1,
                "the tonics on the seven pads of the row":
                    [notes[index[(a + k, b)]] for k in range(len(MODE_NAMES))] == [low + needed[s] for s in starts],
                "the top note the complete range's last": sweep[-1] == high_r,
                "every note but the lowest inside the complete range": all(low_r <= v <= high_r for v in sweep[1:]),
                "the lowest on a pad outside it": sweep[0] in notes and sweep[0] < low_r,
                "the half step above the lowest a gap, not in the scale": low + 1 not in notes and needed[1] > 1,
            }
            at_zero = next(p for p in places if p["pad"] == 0)
            facts["with the Lydian tonic on pad 0, its second and third notes missing, in the bass corner"] = (
                at_zero["missing"] == needed[1:3] and all(notes[0] + d < low_r for d in at_zero["missing"]))
            for fact, ok in facts.items():
                n += 1
                if not ok:
                    bad.append(f"tilted Tonnetz's sweep (place pad {start}): not true that {fact}")
    # The figure: drawn from the tilted Tonnetz's sweep, with the home note; its numbers not typed into its HTML
    needed_lines = ('const SWEEP = modeSweep("tonnetz")', "    drawModes();\n", 'id="modes-board"', 'id="modes-chips"',
                    'id="modes-all"', 'id="modes-say"')
    for line in needed_lines:
        n += 1
        if line not in text:
            bad.append(f"layouts.html: no `{line.strip()}`")
    n += 1
    fig = re.search(r'<figure id="modes-fig">(.*?)</figure>', text, re.S)
    sw = got["sweeps"].get("tonnetz")
    numbers = set()
    if sw:
        place = next((p for p in sw["places"] if not p["missing"]), None)
        numbers = {len(sw["needed"]), sw["needed"][-1], len(sw["places"])}
        if place:
            numbers |= {place["pad"], place["low"], place["low"] + sw["needed"][-1]}
            numbers |= {place["low"] + sw["needed"][s] for s in sw["starts"]}
    typed = sorted({str(v) for v in numbers} & set(re.findall(r"\d+", re.sub(r"<[^>]*>", " ", fig.group(1)) if fig else "")))
    if not fig or typed:
        bad.append(f"layouts.html: the modes' figure {'is missing' if not fig else f'has {typed} typed in'}")
    return bad, n, f"{len(got['sweeps'])} settings, {len(got['sweeps'].get('tonnetz', {}).get('places', []))} row places on the tilted Tonnetz"


# The player's pieces of docs/layouts.html, in the page's order, run after LAYOUTS_LINES and LAYOUTS_FUNCTIONS
SWEEP_PARTS = ("const TITLE", "const WORDS", "const majorNames", "const homeSel", "let home", "const SWEEP", "const sweep",
               "const NOTE", "const ORD", "let sweepPads", "function sweepNote", "function lightSweep", "function playSweep",
               'document.getElementById("modes-all").addEventListener', "function drawModes", "const progs", "const BEAT",
               "for (const pr of D.progressions)", "function stop(", "function stopAll", "function play(",
               'homeSel.addEventListener("change"')
SWEEP_SHOWN = "tonnetz"   # the pad layout the on-screen Exquis shows while the player runs (the card's loop sounds the same)
SWEEP_VOICING = VOICINGS[0]   # the voicing the card's loop plays in, the page loaded with no choice kept: the shapes
LYDIAN_LOW = 30   # F♯1: the sweep's Lydian tonic is played from the one of its notes from here up to an octave higher


def check_mode_player(node: str, docs: Path) -> tuple[list[str], int, str]:
    """docs/layouts.html's player of the seven modes in one sweep (sweepNote, lightSweep, playSweep, drawModes, stop,
    stopAll, the progressions' cards, the Home note menu: cut from the page and run in Node by SWEEP_RUNNER, with
    stand-ins for the document, sound and the clock), on each of the 12 home notes, against the same worked out here
    (mode_sweep, row_places on pads.window_notes of the tilted Tonnetz, scales.MAJOR_SCALE). Each mode's chip and the
    sweep's button: the notes handed to sound in order (eight a mode, its tonic up an octave; 56 for the sweep, each
    mode from the fifth note of the one before), each one's MIDI number (the Lydian tonic between MIDI 30 and 41, every
    other note as many half steps above it as on the pads), root, pitch classes and name (the home note's major key's
    names), its length (NOTE + 0.3) and key (the home note's major key: pad 0 stays put); played from the one row place
    that misses nothing: the pad marked now plays the note sounding, the pads marked playing are those of the mode's
    eight notes, the chips and the sweep's button say what plays; one NOTE between two notes, two between two modes,
    and after the last note the player at rest; each note struck as a step of a melody (GuideSound.step: the one before let up under a damper as it sounds), a mode's first marked first, its last before the pause held two beats, the sweep's last marked last (left to ring). Stopped by the same button again, by stopAll, by a progression's card
    started (which plays its loop twice round in SWEEP_VOICING, the on-screen Exquis showing SWEEP_SHOWN: its chords'
    notes as shape_loop works them out, in its mode's key; switched to the smooth voicing after two chords, the rest
    as smooth_loop works them out, to the loop's end), by the Home note's menu; another mode's chip
    plays that mode; the sweep started stops a card playing; a tap on a pad of the figure stops the sweep and plays
    that pad's note. Not checked: the pads' looks (only their
    classes), the caption."""
    text, data, code, missing = layouts_parts(docs)
    pieces = {start: cut(text, start) for start in SWEEP_PARTS}
    missing += [start for start, m in pieces.items() if not m]
    if missing:
        return [f"layouts.html: no {', '.join(missing)} in its main script"], 1, ""
    code += "\n" + "\n".join(m.group(0) for m in pieces.values() if m)
    request = {"code": code, "data": data, "shared": shared_files(docs), "guide": str(docs / "guide_exquis.js"),
               "low": page_low(text), "shown": SWEEP_SHOWN}
    done = subprocess.run([node, "-e", SWEEP_RUNNER], input=json.dumps(request, ensure_ascii=False),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        return [f"layouts.html's player of the modes failed in Node (code {done.returncode}): {done.stderr.strip()[-400:]}"], 1, ""
    got = json.loads(done.stdout)
    names, ms = got["names"], got["NOTE"] * 1000
    needed, starts = mode_sweep()
    size, octave = len(scales.MAJOR_SCALE), len(moves.KEYS)
    notes = pads.window_notes("tonnetz")
    full = [(pad, low) for pad, low, miss in row_places(notes, needed) if not miss]
    if not full or got["NOTE"] <= 0:
        return [f"guide_page_test: no row place of the tilted Tonnetz misses nothing ({full}), or NOTE is {got['NOTE']}"], 1, ""
    low = full[0][1]
    mode = [needed[s:s + size + 1] for s in starts]   # each mode's eight notes, above the Lydian tonic
    bad: list[str] = []
    n = 0
    for h, run in enumerate(got["homes"]):
        home = PitchClass(h)
        lydian = up(home, scales.MAJOR_SCALE[FOURTH])
        bottom = next(m for m in range(LYDIAN_LOW, LYDIAN_LOW + octave) if m % octave == lydian)
        key = major_key(h, names)
        where = f"layouts.html, home note {names[h][h]}"

        def note(d):   # the sweep's note d half steps above the Lydian tonic, as handed to sound
            pc = int(up(lydian, d))
            return {"name": names[h][pc], "root": pc, "pcs": [pc], "notes": [bottom + d]}

        def idle(st):   # the sweep at rest: no timer, nothing lit, the chips off, the button to play
            return (st["timer"] is None and not st["playing"] and not st["now"] and st["chips"] == [False] * len(MODE_NAMES)
                    and st["pressed"] == ["false"] * len(MODE_NAMES) and st["all"] == "▶ Play the sweep")

        def played(what, which, sounds, end=None) -> list[str]:
            """The notes heard from mode `which`'s chip (-1: the sweep's button) against those wanted: what, from
            where, when, and the player at rest after the last."""
            seq = [(k, d) for k in (range(len(MODE_NAMES)) if which < 0 else [which]) for d in mode[k]]
            out = []
            if len(sounds) != len(seq):
                return [f"{where}, {what}: {len(sounds)} notes heard ({[s['notes'] for s in sounds][:10]}), where "
                        f"{len(seq)} are wanted ({[note(d)['notes'] for _, d in seq][:10]})"]
            for i, (s, (k, d)) in enumerate(zip(sounds, seq, strict=True)):
                chord = {f: s[f] for f in ("name", "root", "pcs", "notes")}
                lit = [p for p, v in enumerate(notes) if v - low in mode[k]]
                chips = [i == k for i in range(len(MODE_NAMES))]
                pressed = [str(which == i).lower() for i in range(len(MODE_NAMES))]
                if chord != note(d) or abs(s["seconds"] - (got["NOTE"] + 0.3)) > 1e-9 or s["key"] != key:
                    out.append(f"{where}, {what}, note {i + 1}: hands {chord} for {s['seconds']} s in {s['key']['label']}, "
                               f"where it is {note(d)} for NOTE + 0.3 s in {key['label']}")
                elif s["step"] != {"first": i == 0 or seq[i - 1][0] != k, "last": i == len(seq) - 1,
                                   "beats": 2 if i + 1 < len(seq) and seq[i + 1][0] != k else 1}:
                    out.append(f"{where}, {what}, note {i + 1}: struck {'as ' + str(s['step']) if s['step'] else 'as a chord'}, "
                               "not as a step of a melody shaped as it sits (a mode's first, held over the pause, the last)")
                elif len(s["now"]) != 1 or notes[s["now"][0]] != low + d:
                    out.append(f"{where}, {what}, note {i + 1} ({s['name']}): the pads marked now {s['now']}, where it is "
                               f"a pad playing {low + d} (pad 0 at 0)")
                elif s["playing"] != lit:
                    out.append(f"{where}, {what}, note {i + 1}: the pads marked playing {s['playing']}, where those of "
                               f"{MODE_NAMES[k]} are {lit}")
                elif (s["chips"], s["pressed"], s["all"]) != (chips, pressed, "■ Stop" if which < 0 else "▶ Play the sweep"):
                    out.append(f"{where}, {what}, note {i + 1}: the chips on {s['chips']}, pressed {s['pressed']}, the "
                               f"button '{s['all']}', where {MODE_NAMES[k]}'s chip is on")
                elif i and s["t"] - sounds[i - 1]["t"] != ms * (2 if k != seq[i - 1][0] else 1):
                    out.append(f"{where}, {what}, note {i + 1}: {s['t'] - sounds[i - 1]['t']} ms after the one before, "
                               f"where it is {'two' if k != seq[i - 1][0] else 'one'} NOTE ({ms} ms each)")
                if out:
                    return out
            if end and (not idle(end) or end["pending"] or end["t"] != sounds[-1]["t"] + ms):
                out.append(f"{where}, {what}: after the last note, the player {end} at {end['t']} ms, where it rests "
                           f"(no timer, nothing lit, the chips off) one NOTE after it, at {sounds[-1]['t'] + ms} ms")
            return out

        for which, p in zip([*range(len(MODE_NAMES)), -1], run["plays"], strict=True):
            n += 1 + len(p["after"])
            what = f"{MODE_NAMES[which]}'s chip" if which >= 0 else "the sweep's button"
            bad += played(what, which, p["after"], p["end"])
        for what, sc in run["stops"].items():
            n += 1
            at, after, swept = sc["at"], sc["after"], [s for s in sc["after"] if len(s["pcs"]) == 1]
            if what == "another mode's chip":
                problems = played(f"{MODE_NAMES[2]} switched to {MODE_NAMES[5]}", 5, after, sc["end"])
                problems += [] if sc["timer"] in sc["cleared"] else [f"{where}, {what}: the timer of the mode before not cleared"]
            elif what == "a progression's card":
                ok = idle(at) and sc["timer"] in sc["cleared"] and not swept and after and after[0]["t"] == sc["t"]
                problems = [] if ok else [f"{where}, the sweep playing, {what} started: the sweep {at}, then heard "
                                          f"{[s['name'] for s in after][:8]}, where the sweep stops and the card plays"]
                # the card's loop, twice round, in the default voicing (SWEEP_VOICING), the on-screen Exquis on the
                # Tonnetz layout: its chords as the rule voices them (not on the Tonnetz path) and its key
                pr = data["progressions"][0]
                _, _, want = shape_loop(h, pr, int(page_low(text) or 0)) or (0, 0, [])
                heard = [(s["notes"], s["key"]) for s in after]
                if at["voicing"] != SWEEP_VOICING or heard != [(w, got["keys"][pr["mode"]][h]) for w in want * 2]:
                    problems.append(f"{where}, {pr['name']} played by its card in the {at['voicing']} voicing, the "
                                    f"on-screen Exquis on the {SWEEP_SHOWN} layout: {heard[:4]}, where its chords are "
                                    f"{want} as {SWEEP_VOICING} in the home note's {pr['mode']} key, twice round")
            elif what == "the switch while a card plays":
                # two chords heard as shapes, the switch, then the rest of the two rounds in the smooth voicing
                pr = data["progressions"][0]
                _, _, shaped = shape_loop(h, pr, int(page_low(text) or 0)) or (0, 0, [])
                _, _, smooth = smooth_loop(h, pr, int(page_low(text) or 0))
                heard = [s["notes"] for s in sc["before"]] + [s["notes"] for s in after]
                want = shaped[:2] + (smooth * 2)[2:]
                ok = (heard == want and sc["before"] and sc["before"][0]["voicing"] == SWEEP_VOICING
                      and at["voicing"] == "smooth" and not sc["end"]["pending"] and sc["end"]["cardTimer"] is None)
                problems = [] if ok else [f"{where}, {pr['name']} switched to the smooth voicing after two chords: heard "
                                          f"{heard}, where it is {want}, the loop going on to its end"]
            elif what == "the sweep while a card plays":
                problems = played(what, -1, after, sc["end"])
                if at["cardTimer"] is not None or at["card"] != "▶ Play the loop":
                    problems.append(f"{where}, {what}: the card left with its timer {at['cardTimer']} and its button "
                                    f"'{at['card']}', where it is stopped")
            else:
                home_after = (h + 1) % octave if what == "the Home note menu" else h
                ok = not after and idle(at) and not at["pending"] and sc["timer"] in sc["cleared"] and at["home"] == home_after
                problems = [] if ok else [f"{where}, the sweep playing, {what}: then {at}, heard "
                                          f"{[s['name'] for s in after][:8]}, where it stops (nothing pending, nothing heard)"]
            bad += problems
        # A tap on each pad of the figure, the sweep playing: stopped, each pad's note heard
        taps, at = run["taps"]["after"], run["taps"]["at"]
        n += 1
        if not idle(at) or at["pending"] or len(taps) != len(notes):
            bad.append(f"{where}, the pads tapped while the sweep plays: {len(taps)} notes heard for {len(notes)} pads, "
                       f"the sweep then {at}, where it stops")
            continue
        for p, s in enumerate(taps):
            n += 1
            chord = {f: s[f] for f in ("name", "root", "pcs", "notes")}
            if chord != note(notes[p] - low) or s["seconds"] != 1 or s["key"] != key:
                bad.append(f"{where}, pad {p} tapped: hands {chord} for {s['seconds']} s in {s['key']['label']}, where "
                           f"it is {note(notes[p] - low)} for 1 s in {key['label']}")
    return bad, n, f"{len(got['homes'])} home notes, {sum(len(p['after']) for r in got['homes'] for p in r['plays'])} notes played"


def css_rules(text: str) -> dict[tuple[str, str], dict[str, str]]:
    """The rules of a style sheet: {(media query or "", selector): {property: value}}, a selector list split, a later
    declaration winning (split at the commas outside parentheses: :is(a, b) is one selector). Enough for pages.css,
    guide.css and tokens.css (rules inside @media one level deep)."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    media = re.compile(r"@media([^{]+)\{((?:[^{}]*\{[^{}]*\})*\s*)\}")
    out: dict[tuple[str, str], dict[str, str]] = {}

    def take(part, query):
        for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", part):
            decls = {p.strip(): " ".join(v.split()) for p, v in (d.split(":", 1) for d in body.split(";") if ":" in d)}
            for s in re.split(r",(?![^()]*\))", selectors):
                out.setdefault((query, " ".join(s.split())), {}).update(decls)

    for query, inner in media.findall(text):
        take(inner, " ".join(query.split()))
    take(media.sub("", text), "")
    return out


# The files that read the tokens (tokens.css): none may declare one or name a font family of its own
TOKEN_READERS = ("hearsight/webui/index.html", "hearsight/webui/home.html", "hearsight/webui/study.html",
                 "hearsight/webui/pages.css", *(f"docs/{name}" for name in THEORY), "docs/layouts.html", "docs/moves.html",
                 "docs/proofs.html", "docs/guide.css", *(f"docs/{name}" for name in THEORY_SHARED),
                 "docs/guide_exquis.js", "hearsight/webui/exquis_view.js", "hearsight/webui/instrument_panel.js",
                 "hearsight/webui/panel_host.js", "hearsight/webui/exquis_pads.js", "hearsight/webui/piano_view.js")
APP_PARTS = ":is(.appbar, instrument-panel, exquis-view)"   # the app's own parts, which carry its palette inside a guide


def check_tokens(docs: Path) -> tuple[list[str], int]:
    """hearsight/webui/tokens.css: the two palettes and the fonts, each token defined there once, read everywhere else."""
    webui = ROOT / "hearsight" / "webui"
    root = docs.parent
    path = webui / "tokens.css"
    if not path.exists():
        return ["hearsight/webui/tokens.css is missing"], 1
    text = path.read_text(encoding="utf-8")
    rules = css_rules(text)
    bad: list[str] = []
    n = 0
    dark = "(prefers-color-scheme: dark)"
    palettes = {
        "the app's": [("", ":root:not(.guide)"), (dark, ':root:not(.guide):not([data-theme="light"])'),
                      ("", ':root:not(.guide)[data-theme="dark"]')],
        "the guides'": [("", ":root.guide"), (dark, ':root.guide:not([data-theme="light"])'),
                        ("", ':root.guide[data-theme="dark"]')],
    }
    tokens: set[str] = set()
    for name, (light, media, chosen) in palettes.items():
        n += 3
        blocks = [rules.get(b, {}) for b in (light, media, chosen)]
        if not all(blocks):
            bad.append(f"tokens.css: {name} palette lacks a block (light, dark by the system, dark chosen)")
            continue
        if blocks[1] != blocks[2]:
            bad.append(f"tokens.css: {name} two dark blocks differ: "
                       f"{sorted(k for k in blocks[1].keys() | blocks[2].keys() if blocks[1].get(k) != blocks[2].get(k))}")
        if set(blocks[0]) != set(blocks[1]):
            bad.append(f"tokens.css: {name} light and dark name different tokens: {sorted(set(blocks[0]) ^ set(blocks[1]))}")
        tokens |= {k for k in blocks[0] if k.startswith("--")}
    # the app's parts inside a guide: the same declarations as the app's root, in the three blocks
    for (query, sel), parts in zip(palettes["the app's"], (APP_PARTS, ':root:not([data-theme="light"]) ' + APP_PARTS,
                                                            ':root[data-theme="dark"] ' + APP_PARTS), strict=True):
        n += 1
        if rules.get((query, parts)) != rules.get((query, sel)):
            bad.append(f"tokens.css: {parts} does not get the app's palette as {sel} does")
    fonts = rules.get(("", ":root"), {})
    n += 1
    if set(fonts) != {"--font-app", "--font-guide", "--font-display"}:
        bad.append(f"tokens.css: the fonts' block names {sorted(fonts)}, not --font-app, --font-guide and --font-display")
    tokens |= set(fonts)
    # declared once: in tokens.css, a token is declared only in its palette's blocks (a selector list each)
    declared = re.findall(r"(?<![\w(,-])(--[a-z0-9-]+)\s*:", re.sub(r"/\*.*?\*/", "", text, flags=re.S))
    n += 1
    expected = sum(len(b) for (q, s) in palettes["the app's"] + palettes["the guides'"] for b in [rules.get((q, s), {})]
                   if b) + len(fonts) - sum(1 for (q, s) in palettes["the guides'"] if "color-scheme" in rules.get((q, s), {}))
    if len(declared) != expected:
        bad.append(f"tokens.css: {len(declared)} declarations of tokens where its blocks hold {expected}")
    # the guides' own layout variables: declared in guide.css, set by their scripts (--guide-bar-h, --gx-...)
    layout: set[str] = set()
    for rel in ("docs/guide.css", "docs/guide_exquis.js", "docs/guide_sound.js"):
        if (root / rel).exists():
            src = (root / rel).read_text(encoding="utf-8")
            layout |= set(re.findall(r"(?<![\w(,-])(--[a-z0-9-]+)\s*:", src)) | set(re.findall(r"setProperty\([\"'](--[a-z0-9-]+)", src))
    # what the elements' scripts set on their nodes (exquis_pads.js: --a, --turn), read by their styles
    scripted = {v for rel in TOKEN_READERS if (root / rel).exists()
                for v in re.findall(r"setProperty\([\"'](--[a-z0-9-]+)", (root / rel).read_text(encoding="utf-8"))}
    for rel in TOKEN_READERS:
        f = root / rel
        if not f.exists():
            continue
        src = re.sub(r"/\*.*?\*/", "", f.read_text(encoding="utf-8"), flags=re.S)
        n += 3
        own = set(re.findall(r"(?<![\w(,-])(--[a-z0-9-]+)\s*:", src)) | set(re.findall(r"setProperty\([\"'](--[a-z0-9-]+)", src))
        if own & tokens:
            bad.append(f"{rel}: declares the tokens {sorted(own & tokens)} (tokens.css defines them)")
        mine = own | scripted | (layout if rel.startswith("docs/") else set())   # a name set as a prefix ("--gx-" + d) covers its family
        unknown = {v for v in set(re.findall(r"var\((--[a-z0-9-]+)", src)) - tokens
                   if not any(v == m or (m.endswith("-") and v.startswith(m)) for m in mine)}
        if unknown:
            bad.append(f"{rel}: reads {sorted(unknown)}, neither tokens nor its own")
        if re.search(r"-apple-system|Segoe UI|Roboto|Iowan|Palatino", src):
            bad.append(f"{rel}: names the app's or the guides' font family (tokens.css: --font-app, --font-guide, --font-display)")
    # linked first: the app's pages and the guides
    for rel, href, before in (("hearsight/webui/index.html", "tokens.css", "<style>"),
                              ("hearsight/webui/home.html", "/tokens.css", '<link rel="stylesheet" href="/pages.css">'),
                              ("hearsight/webui/study.html", "/tokens.css", '<link rel="stylesheet" href="/pages.css">'),
                              *((f"docs/{g}", "../hearsight/webui/tokens.css", '<link rel="stylesheet" href="guide.css">')
                                for g in (*GUIDES, *PROOFS))):
        page = (root / rel).read_text(encoding="utf-8")
        head = page.split("</head>", 1)[0]
        link = f'<link rel="stylesheet" href="{href}">'
        n += 2
        first = re.search(r"<link rel=\"stylesheet\"[^>]*>|<style>", head)
        if head.count(link) != 1 or not first or first.group(0) != link or head.find(link) > head.find(before):
            bad.append(f"{rel}: does not link {href} first, before {before}")
        guide = rel.startswith("docs/")
        if (re.search(r"<html[^>]*>", page).group(0) == '<html lang="en" class="guide">') != guide:
            bad.append(f"{rel}: its <html> tag {'lacks' if guide else 'has'} the class guide")
    return bad, n


SITE_NAME = '<a href="/">Hearsight</a>'   # the name in the guides' bar: the site's, not the app's


def check_appbar(docs: Path) -> tuple[list[str], int]:
    """The top of the guides: the block each page begins with and docs/guide.css, against
    hearsight/webui/pages.css (its header rules, the body's font, the quiet button; the colours: check_tokens) and home.html
    (the brand, the menu, the button); the block the same in the three but for the current guide, first in <body>;
    guide.css and the stored theme in each <head>; what guide.css hides outside the app, the column's room."""
    webui = ROOT / "hearsight" / "webui"
    style = (docs / "guide.css").read_text(encoding="utf-8") if (docs / "guide.css").exists() else ""
    page, bar = css_rules((webui / "pages.css").read_text(encoding="utf-8")), css_rules(style)
    bad: list[str] = [] if style else ["docs/guide.css is missing"]
    n = 1

    def same(want, have, where):
        nonlocal n
        n += 1
        off = {p: (v, have.get(p)) for p, v in want.items() if have.get(p) != v}
        if off:
            bad.append(f"{where}: {', '.join(f'{p} {h} where pages.css has {v}' for p, (v, h) in off.items())}")

    for (query, sel), decls in page.items():
        if not query and sel.split()[0] == "header":
            same(decls, bar.get(("", ".appbar" + sel[len("header"):]), {}), f"the bar's {sel}")
    body = page.get(("", "body"), {})
    same({p: body.get(p) for p in ("font", "color")}, bar.get(("", ".appbar"), {}), "the bar's font and colour (body)")
    same(page.get(("", "button"), {}) | page.get(("", "button.quiet"), {}), bar.get(("", ".appbar button"), {}),
         "the bar's button (button.quiet)")
    # Outside the app (no data-app mark): no menu, the name plain text; the column's room before the panel loads
    same({"display": "none"}, bar.get(("", "html:not([data-app]) .appbar nav"), {}), "the menu outside the app")
    same({"pointer-events": "none"}, bar.get(("", "html:not([data-app]) .appbar h1 a"), {}), "the name outside the app")
    same({"padding-right": "var(--gx-w, 360px)"}, bar.get(("(min-width: 1400px)", "html.gx-column body"), {}),
         "the on-screen Exquis's column")

    home = re.search(r"<header>(.*?)</header>", (webui / "home.html").read_text(encoding="utf-8"), re.S)
    links = lambda html: re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', html)  # noqa: E731
    nav = lambda html: re.search(r"<nav>(.*?)</nav>", html, re.S)  # noqa: E731
    button = lambda html: re.findall(r'<button[^>]*title="([^"]+)"[^>]*>([^<]*)</button>', html)  # noqa: E731
    brand = lambda html: re.findall(r"<h1>(.*?)</h1>", html, re.S)  # noqa: E731
    if not home or not nav(home.group(1)):
        return bad + ["home.html's <header> or its <nav> not found"], n + 1
    blocks = {}
    for name in (*GUIDES, *PROOFS):
        text = guide_page(docs, name)
        head = text.split("</head>", 1)[0]
        n += 3
        if not re.search(r'<link rel="stylesheet" href="guide\.css">\s*(<script[^>]*>.*?</script>\s*)*<style>', head, re.S):
            bad.append(f"{name}: guide.css is not linked in <head> before the page's own style")
        theme = re.search(r"<script>\n(// The light / dark choice.*?)</script>", head, re.S)
        if not theme or "transcriptor.theme" not in theme.group(1) or "dataset.theme" not in theme.group(1):
            bad.append(f"{name}: the stored theme is not set by a script in <head>")
        m = re.search(r'<body[^>]*>\n(<div class="guide-top">\n.*?\n</div>\n)', text, re.S)
        if not m:
            bad.append(f"{name}: <body> does not begin with the guides' top block (div.guide-top)")
            continue
        block = m.group(1)
        bar_html = re.search(r'<header class="appbar">(.*?)</header>', block, re.S)
        tabs = re.search(r'<nav class="guides" aria-label="Guides">(.*?)</nav>', block, re.S)
        n += 5
        if not bar_html or not nav(bar_html.group(1)) or not tabs:
            bad.append(f"{name}: the block has no app bar with its menu, or no row of guides")
            continue
        bar_html = bar_html.group(1)
        if links(nav(bar_html).group(1)) != links(nav(home.group(1)).group(1)):
            bad.append(f"{name}: the bar's menu {links(nav(bar_html).group(1))} where home.html has "
                       f"{links(nav(home.group(1)).group(1))}")
        if '<a href="/docs/start.html" aria-current="page">Guides</a>' not in bar_html:
            bad.append(f"{name}: the bar's Guides is not the current page")
        # the name: the guides' site, Hearsight (the app's own pages say Transcriptor, the tool), its link the app's home
        if brand(bar_html) != [SITE_NAME] or brand(home.group(1)) != [SITE_NAME.replace("Hearsight", "Transcriptor")] \
                or button(bar_html) != button(home.group(1)) or 'id="theme-btn"' not in bar_html:
            bad.append(f"{name}: the bar's name and button {brand(bar_html)} {button(bar_html)} where the guides' name is "
                       f"{SITE_NAME} and home.html has {brand(home.group(1))} {button(home.group(1))}, or no #theme-btn")
        current = re.findall(r'<a href="([^"]+)" aria-current="page"[ >]', tabs.group(1))
        tools = re.findall(r'<a href="([^"]+)" aria-current="page">', block.split('class="guide-tools"', 1)[-1])
        # the tutorial (start.html) has no tab of its own: the site's name leads to it
        want = ([], [name]) if name in ("layouts.html", "scales.html") else ([], []) if name == "start.html" else ([name], [])
        if (current, tools) != want:
            bad.append(f"{name}: the row marks {current} as the current tab, the Tools menu {tools}")
        if "guide-sound" in block:
            bad.append(f"{name}: the Sound menu is in the top block, where it scrolls away (it belongs in the sticky bar)")
        blocks[name] = block.replace(' aria-current="page"', "")
        if name in GUIDES:
            bad += check_guide_bar(name, text, m.end())
        elif re.search(r'class="guide-bar"|id="guide-sound"|<script src="(?!guide_site\.js")', text):
            bad.append(f"{name}: a sticky bar, a Sound menu or a script of the guides' (the page of proofs has none)")
        n += 1
    n += 1
    if len(set(blocks.values())) > 1:
        bad.append(f"the top block differs between {', '.join(blocks)} (beyond the current guide)")
    themes = {re.search(r"<script>\n// The light / dark choice.*?</script>", (docs / g).read_text(encoding="utf-8"), re.S).group(0)
              for g in (*GUIDES, *PROOFS) if "// The light / dark choice" in (docs / g).read_text(encoding="utf-8")}
    n += 1
    if len(themes) != 1:
        bad.append("the script in <head> that sets the stored theme is not the same in the guides and the page of proofs")
    bar_bad, bar_n = check_bar_height(style, docs)
    return bad + bar_bad, n + bar_n


# The bar that stays at the top of each guide: its key menus (ids), and the place the Sound menu is built into, at
# its right end, with the sound's status
GUIDE_KEYS = {**{name: ("pl-tonic", "pl-mode") for name in THEORY}, "layouts.html": ("home-sel",), "moves.html": ("key",)}
SOUND_PLACE = ('<span class="gs-place" id="guide-sound" role="group" aria-label="Sound"></span>'
               '<p class="gs-status" id="guide-sound-status" hidden></p>')


def check_guide_bar(name: str, text: str, after: int) -> list[str]:
    """One guide's sticky bar: the only .guide-bar, marked data-gx-clear, right after the top block (a direct child
    of <body>), holding the page's key menus and, at its right end, the Sound menu's place; the Sound menu built
    there and nowhere else."""
    bad = []
    bar = re.match(r'<div class="guide-bar" data-gx-clear>([^\n]*)</div>\n', text[after:])
    if text.count('class="guide-bar"') != 1 or not bar:
        return [f"{name}: not one .guide-bar marked data-gx-clear right after the top block"]
    if any(f'<select id="{k}"' not in bar.group(1) for k in GUIDE_KEYS[name]) or not bar.group(1).endswith(SOUND_PLACE):
        bad.append(f"{name}: the bar does not hold the page's key ({', '.join(GUIDE_KEYS[name])}) and, at its right "
                   "end, the Sound menu's place and status")
    controls = re.findall(r"GuideSound\.controls\(([^,]*),", text)
    if text.count('id="guide-sound"') != 1 or controls not in (['document.getElementById("guide-sound")'], ['$("guide-sound")']):
        bad.append(f"{name}: the Sound menu is built into {controls}, not once into the bar's #guide-sound")
    return bad


# docs/guide_sound.js keeps --guide-bar-h equal to the bar's height: loaded in Node with a stand-in document whose bar
# is 106.4 px tall, then 57 px (its ResizeObserver called); what the root element is given
BAR_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", () => {
  const { path } = JSON.parse(input);
  const set = [];
  let height = 106.4, seen = null;
  const bar = { getBoundingClientRect: () => ({ height }) };
  Object.defineProperty(globalThis, "window", { configurable: true, value: { ResizeObserver: class {
    constructor(f) { this.f = f; } observe(el) { seen = { el, f: this.f }; } } } });
  Object.defineProperty(globalThis, "document", { configurable: true, value: { readyState: "complete",
    querySelector: (s) => (s === ".guide-bar" ? bar : null), documentElement: { style: { setProperty: (k, v) => set.push([k, v]) } } } });
  require(path);
  height = 57; if (seen && seen.el === bar) seen.f();
  process.stdout.write(JSON.stringify(set));
});
"""


def check_bar_height(style: str, docs: Path) -> tuple[list[str], int]:
    """The bar's height as one variable: guide.css gives .guide-bar its sticky rule and --guide-bar-h a value for
    before the script; guide_sound.js keeps the variable equal to the bar's height (in Node); the guides place
    their contents column and the targets of their links with it, no hard-coded height left."""
    bad: list[str] = []
    rules = css_rules(style)
    bar, root = rules.get(("", ".guide-bar"), {}), rules.get(("", ":root"), {})
    if bar.get("position") != "sticky" or "top" not in bar or "background" not in bar or not root.get("--guide-bar-h"):
        bad.append(f"guide.css: .guide-bar is not a sticky bar with a background ({bar}), or --guide-bar-h has no value")
    node = shutil.which("node")
    done = subprocess.run([node, "-e", BAR_RUNNER], input=json.dumps({"path": str(docs / "guide_sound.js")}),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    got = json.loads(done.stdout) if not done.returncode else done.stderr.strip()[-300:]
    if got != [["--guide-bar-h", "107px"], ["--guide-bar-h", "57px"]]:
        bad.append(f"guide_sound.js does not keep --guide-bar-h the bar's height: {got}")
    for name in GUIDES:
        text = guide_page(docs, name).split("</style>", 1)[0]
        if "var(--guide-bar-h)" not in text or re.search(r"\b(57|66|130)px", text):
            bad.append(f"{name}: its contents column or scroll margins do not use --guide-bar-h (or a fixed height is left)")
    return bad, 2 + len(GUIDES)


# docs/guide_theory.js in Node, with a stand-in document whose address is `base` (a file URL: Node imports from files
# what a browser fetches) and a location whose protocol is `protocol`: what it imports, sets and says
LOADER_RUNNER = r"""
let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => { input += c; });
process.stdin.on("end", async () => {
  const { path, protocol, base } = JSON.parse(input);
  const added = [], errors = [], maps = [];
  const element = (tag) => ({ tag, className: "", attrs: {}, textContent: "", setAttribute(k, v) { this.attrs[k] = v; } });
  globalThis.window = {};
  globalThis.location = { protocol };
  globalThis.document = { readyState: "complete", baseURI: base, createElement: element, addEventListener() {},
    documentElement: { hasAttribute: () => false },   // a page as written, not a single-file build (scripts/build_guides.test.mjs)
    querySelector: (s) => (s === ".guide-top" ? { append: (el) => added.push(["block", el]) } : null),
    head: { append: (el) => maps.push(el) }, body: { prepend: (el) => added.push(["body", el]) } };
  console.error = (m) => errors.push(String(m));
  const G = require(path);
  const ok = await G.ready;
  let ran = false;
  await G.run(() => { ran = true; });
  const T = globalThis.Theory, U = globalThis.Util, S = globalThis.SoundPlayer;
  process.stdout.write(JSON.stringify({ ok, ran, errors, disk: G.DISK, places: G.PLACES, vendor: G.VENDOR,
    maps: maps.map((el) => [el.tag, el.type, JSON.parse(el.textContent)]),
    added: added.map(([where, el]) => [where, el.tag, el.className, el.attrs.role || "", el.textContent]),
    theory: T ? [typeof T.N === "number" ? T.N : null, typeof T.numeral === "function" ? T.numeral(10, "maj", 0, T.MAJOR) : null]
      : null,
    util: U && typeof U.esc === "function" ? U.esc("it's <b>") : null,
    player: typeof S === "function" && S.SOUNDFONTS ? Object.keys(S.SOUNDFONTS).join(",") : null }));
});
"""

# The modules that import nothing, each required alone in Node with no window or document: loading them must not
# touch the browser's objects nor set a global; what each exports
BARE_RUNNER = r"""
const fs = require("fs");
const out = JSON.parse(fs.readFileSync(0, "utf8")).map((f) => {
  const before = new Set(Object.keys(globalThis));
  try {
    const m = require(f);
    const added = Object.keys(globalThis).filter((k) => !before.has(k));
    return added.length ? f + ": sets " + added.join(", ") : Object.keys(m).sort().join(",");
  } catch (e) { return f + ": " + e; }
});
process.stdout.write(JSON.stringify(out));
"""


def check_modules(node: str, docs: Path) -> tuple[list[str], int]:
    """theory.js and util.js are ES modules, and how each page has them. The live page: one module script that imports
    both and the instrument panel (instrument_panel.js), sets no globals, no classic tag for either nor for the panel's
    files; the script it loads first (sound.js) defines itself without either. The guides
    (docs/guide_theory.js in Node): served, both imported from ../hearsight/webui/ and set as the globals, each the
    right module, and GuideTheory.run runs; from a published copy, from beside the page; from neither, not run and
    the console says so; opened from disk, nothing imported, nothing run, and one line saying how to open the guide
    (the app or scripts/guides.py) at the end of the top block. The three servers send both as text/javascript (a
    module with another type is refused by the browser): study_web.py (beside the song page, /theory.js, and at the
    guides' path), scripts/guides.py and the live tools' server.py."""
    import functools
    import http.server
    import tempfile

    import guides
    import study_web
    from hearsight.webui import server

    bad: list[str] = []
    webui = docs.parent / "hearsight" / "webui"
    webui = webui if (webui / "theory.js").exists() else ROOT / "hearsight" / "webui"
    live = (webui / "index.html").read_text(encoding="utf-8")
    module = re.search(r'<script type="module">\n(.*?)// ---------- state', live, re.S)
    if re.search(r'<script src="(theory|util)\.js">', live) or live.count('<script type="module">') != 1 or not module:
        bad.append("the live page does not have its code as one module script, or loads theory.js or util.js as classic scripts")
    else:
        head = module.group(1)
        for line in ('import * as Theory from "./theory.js";', 'import * as Util from "./util.js";',
                     'import "./instrument_panel.js";'):
            if line not in head:
                bad.append(f"the live page's module script does not begin with {line!r}")
    if "Object.assign(globalThis" in live or re.search(r'<script src="(exquis_link|instrument_panel|panel_host|exquis_view)\.js">', live):
        bad.append("the live page sets globals, or loads a file of the instrument panel as a classic script")
    # Its import map: "lit" to the copy beside it, before the module script; the copy there
    imap = re.search(r'<script type="importmap">(.*?)</script>', live, re.S)
    lit, smplr = "vendor/lit-core.min.js", "vendor/smplr.min.js"   # (smplr: sound.js imports it for its trial)
    if (not imap or live.find('<script type="importmap">') > live.find('<script type="module">')
            or json.loads(imap.group(1)) != {"imports": {"lit": "./" + lit}} or not (webui / lit).is_file()):
        bad.append(f"the live page's import map is not \"lit\" to ./{lit} before its module, or the copy is not there")
    bare = {str(webui / "sound.js"): "SoundPlayer"}
    done = subprocess.run([node, "-e", BARE_RUNNER], input=json.dumps(list(bare)), capture_output=True, text=True,
                          encoding="utf-8", cwd=ROOT)
    exported = json.loads(done.stdout) if not done.returncode else [done.stderr.strip()[-300:]]
    bad += [f"a module loaded alone in Node: {e}, not exporting {want} only" for e, want in zip(exported, bare.values(), strict=False)
            if e != want]
    if '<script src="sound.js">' in live:
        bad.append("the live page loads sound.js as a classic script")

    path = str(docs / "guide_theory.js")
    want_disk = re.search(r'const DISK = ((?:"[^"]*"\s*\+?\s*)+);', (docs / "guide_theory.js").read_text(encoding="utf-8"))

    def run(protocol, base):
        # (Node's warning that a .js file without a package "type" holds a module is not the page's console)
        done = subprocess.run([node, "--disable-warning=MODULE_TYPELESS_PACKAGE_JSON", "-e", LOADER_RUNNER],
                              input=json.dumps({"path": path, "protocol": protocol, "base": base}),
                              capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        return json.loads(done.stdout) if not done.returncode else {"failed": done.stderr.strip()[-300:]}

    loaded = {"ok": True, "ran": True, "errors": [], "added": [], "theory": [12, "♭VII"], "util": "it&#39;s &lt;b&gt;",
              "player": "fluid,musyng"}

    def lit_found(got, base, place):
        """The import map written (one, before any module): a scope per place, "lit" to the place's copy; and that copy
        a file at the place where this case has the modules (None: nowhere)."""
        from urllib.parse import urljoin, urlparse
        from urllib.request import url2pathname
        vendor = got.get("vendor") or ["?"]
        want = {urljoin(base, at or "./"): {"lit":urljoin(base, at + vendor[0])} for at in got.get("places", [])}
        if got.get("maps") != [["script", "importmap", {"scopes": want}]] or len(want) != 2:
            return f"its import map {got.get('maps')}, not {want}"
        if place is not None and not Path(url2pathname(urlparse(urljoin(base, place + vendor[0])).path)).is_file():
            return f"no copy of Lit at {place + vendor[0]} for the import map"
        return ""

    with tempfile.TemporaryDirectory() as tmp:
        published = Path(tmp) / "published"   # a published copy: the guide with the files beside it, Lit in vendor/
        (published / "vendor").mkdir(parents=True)
        for f in ("theory.js", "theory_tables.js", "theory_triads.js", "theory_modes.js", "theory_shapes.js", "theory_prog.js", "util.js", "sound.js", lit):
            shutil.copy2(webui / f, published / f)
        cases = [("served", "http:", (docs / "start.html").as_uri(), loaded, "../hearsight/webui/"),
                 ("published", "https:", (published / "start.html").as_uri(), loaded, ""),
                 ("neither", "http:", (Path(tmp) / "alone" / "start.html").as_uri(),
                  {"ok": False, "ran": False, "added": [], "theory": None, "util": None, "player": None}, None)]
        for name, protocol, base, want, place in cases:
            got = run(protocol, base)
            if any(got.get(k) != v for k, v in want.items()):
                bad.append(f"guide_theory.js {name}: {got}")
            elif name == "neither" and not (len(got["errors"]) == 1 and "theory.js" in got["errors"][0] and "sound.js" in got["errors"][0]):
                bad.append(f"guide_theory.js with the files nowhere says {got['errors']}")
            elif why := lit_found(got, base, place):
                bad.append(f"guide_theory.js {name}: {why}")
    got = run("file:", (docs / "start.html").as_uri())
    disk = got.get("disk", "")
    if (not got.get("added") or got["added"] != [["block", "p", "guide-disk", "note", disk]] or got.get("ok") is not False
            or got.get("ran") is not False or got.get("theory") is not None or "scripts/guides.py" not in disk
            or "the app" not in disk or len(got.get("errors", [])) != 1 or not want_disk or got.get("maps") != []):
        bad.append(f"guide_theory.js opened from disk: {got}")

    # The servers' type for the two modules (and the guides' loader)
    def kind(port, path):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        conn.request("GET", path)
        r = conn.getresponse()
        r.read()
        conn.close()
        return r.status, r.getheader("Content-Type", "")

    asked = 0
    alone = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(guides.Quiet, directory=str(ROOT / "docs")))
    tool = server.LiveServer(port=0).start()
    lights = exquis_lights.Lights(Keyboard().open, lambda: [])  # never a device
    app = study_web.serve(None, None, 0, lights=lights)
    for httpd in (alone, app):
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        for where, port, paths in (("study_web.py", app.server_address[1], ("/theory.js", "/util.js", "/hearsight/webui/theory.js",
                                                                              "/hearsight/webui/util.js", "/docs/guide_theory.js",
                                                                              f"/{lit}", f"/hearsight/webui/{lit}", f"/{smplr}", f"/hearsight/webui/{smplr}")),
                                   ("guides.py", alone.server_address[1], ("/hearsight/webui/theory.js", "/hearsight/webui/util.js",
                                                                           "/guide_theory.js", f"/hearsight/webui/{lit}", f"/hearsight/webui/{smplr}")),
                                   ("server.py", tool.httpd.server_address[1], ("/theory.js", "/util.js", f"/{lit}", f"/{smplr}"))):
            for path in paths:
                asked += 1
                status, got_kind = kind(port, path)
                if status != 200 or not got_kind.startswith("text/javascript"):
                    bad.append(f"{where} {path}: {status} {got_kind!r}, not text/javascript")
    finally:
        for httpd in (alone, app):
            httpd.shutdown()
            httpd.server_close()
        tool.stop()
        tool.httpd.server_close()
    return bad, 4 + len(bare) + 1 + 4 + 3 + asked


def check_served(docs: Path) -> tuple[list[str], int]:
    """study_web.py's handler on a spare port: the guides' files answer, nothing else of the repository does."""
    import study_web  # the app's server: its handler only (no studio, no live tools, no browser)
    from study_web import IN_APP  # (the <html> tag of a guide on disk, the same tag marked as inside the app)

    import guides  # scripts/guides.py: the guides on this PC (its files only)
    from hearsight.webui import server  # the live tools' page

    webui = ROOT / "hearsight" / "webui"
    found = re.search(r"const COMPONENT = (\[[^\]]*\]);", (docs / "guide_exquis.js").read_text(encoding="utf-8"))
    component = json.loads(found.group(1)) if found else []
    found = re.search(r"const SHARED = (\[[^\]]*\]);", (docs / "guide_theory.js").read_text(encoding="utf-8"))
    theory = json.loads(found.group(1)) if found else []
    found = re.search(r"const VENDOR = (\[[^\]]*\]);", (docs / "guide_theory.js").read_text(encoding="utf-8"))
    theory += json.loads(found.group(1)) if found else []   # Lit, which the guides' import map names
    theory += re.findall(r'^export \* from "\./([a-z_]+[.]js)";$', (webui / "theory.js").read_text(encoding="utf-8"), re.M)  # its parts
    theory.append("vendor/smplr.min.js")   # smplr, which sound.js imports for its trial (engine "smplr")
    for name in GUIDES:   # the stylesheets the guides link from there (tokens.css)
        theory += re.findall(r'<link rel="stylesheet" href="\.\./hearsight/webui/([a-z_]+[.]css)"',
                             (docs / name).read_text(encoding="utf-8"))
    asked = {f"/hearsight/webui/{name}": webui / name for name in component + theory}
    served_bad = [] if len(component) == 7 else [f"guide_exquis.js loads {component}, not the panel's seven files"]
    served_bad += [] if "sound.js" in theory else [f"guide_theory.js loads {theory}, not the shared player"]
    served_bad += [] if "tokens.css" in theory else ["the guides do not link ../hearsight/webui/tokens.css"]
    for where, files in (("study_web.py", study_web.GUIDE_EXQUIS), ("guides.py", guides.EXQUIS_VIEW),
                         ("server.py", {f"/hearsight/webui{f}": f for f in server.FILES})):
        if set(asked) - set(files):
            served_bad.append(f"{where} does not serve {sorted(set(asked) - set(files))} (guide_exquis.js and "
                              "guide_theory.js load them)")
    for name in GUIDES:
        asked[f"/docs/{name}"] = docs / name
        text = (docs / name).read_text(encoding="utf-8")
        for f in (re.findall(r'<script src="([a-z_]+[.]js)"', text) + re.findall(r'href="([a-z_]+[.]html)', text)
                  + re.findall(r'<link rel="stylesheet" href="([a-z_]+[.]css)"', text)):
            if (docs / f).exists():  # a copy of the tree (mutation_test.py) holds the guides and the page of proofs only
                asked[f"/docs/{f}"] = docs / f
    refused = ["/docs/../scripts/study_web.py", "/docs/%2e%2e/scripts/study_web.py", "/docs/sounds/../../scripts/study_web.py",
               "/docs/", "/docs/guide_sound.js.bak", "/hearsight/webui/index.html", "/scripts/study_web.py", "/docs/theory.html/x",
               "/docs/guide.css.bak", "/api/app"]
    sound = docs / "sounds" / "piano.js"
    port = Keyboard()
    lights = exquis_lights.Lights(port.open, lambda: ["Microsoft GS Wavetable Synth 0", "Exquis 2"])  # never a device
    httpd = study_web.serve(None, None, 0, lights=lights)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def get(path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", httpd.server_address[1], timeout=10)
        conn.putrequest("GET" if body is None else "POST", path, skip_accept_encoding=True)  # the path as written
        for k, v in ({} if body is None else {"Content-Type": "application/json", "Content-Length": str(len(body)),
                                               **(headers or {})}).items():
            conn.putheader(k, v)
        conn.endheaders()
        if body is not None:
            conn.send(body)
        r = conn.getresponse()
        answer = r.read()
        conn.close()
        return r.status, r.getheader("Content-Type", ""), answer

    bad: list[str] = []
    try:
        for path, f in asked.items():
            status, kind, body = get(path)
            want = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}[f.suffix]
            # a page comes with the app's mark on its <html> tag, and nothing else changed; any other file as it is
            mine = f.read_bytes().replace(*IN_APP, 1) if f.suffix == ".html" else f.read_bytes()
            if status != 200 or not kind.startswith(want) or body != mine:
                bad.append(f"{path}: {status} {kind}, {'its bytes' if body == mine else 'not its bytes'}")
        for name in (*GUIDES, *PROOFS):   # the mark: on the page served, not in the file (a guide opened from disk is outside)
            status, _, body = get(f"/docs/{name}")
            disk = (docs / name).read_bytes()
            if body.count(IN_APP[1]) != 1 or IN_APP[1] in disk or disk.count(IN_APP[0]) != 1:
                bad.append(f"/docs/{name}: the app's mark {IN_APP[1]!r} {body.count(IN_APP[1])} times on the page served, "
                           f"{disk.count(IN_APP[1])} times in the file, whose <html> tag is there {disk.count(IN_APP[0])} times")
        status, _, _ = get("/docs/sounds/piano.js")
        if status != (200 if sound.exists() else 404):
            bad.append(f"/docs/sounds/piano.js: {status} where the file {'is' if sound.exists() else 'is not'} built")
        for path in refused:
            status, _, _ = get(path)
            if status != 404:
                bad.append(f"{path}: {status}, not refused")
        lit_bad, lit_n = check_lights_served(get, port)
        bad += lit_bad
    finally:
        httpd.shutdown()
        httpd.server_close()
    alone_bad, alone_n = check_lights_alone()
    live_bad, live_n = check_live_relay()
    return (served_bad + bad + alone_bad + live_bad,
            5 + len(asked) + 1 + len(GUIDES) + len(PROOFS) + len(refused) + lit_n + alone_n + live_n)


def check_live_relay() -> tuple[list[str], int]:
    """study_web.relay, the live page from the home network: a stand-in live tool (hearsight/webui/server.py's
    LiveServer) on a spare port, a relay on another; through it the page comes as the tool serves it, an event
    published after the page connected streams on, and with no tool on the far port the connection closes."""
    import study_web
    from hearsight.webui.server import PAGE, LiveServer

    tool = LiveServer(port=0).start()
    tool_port = tool.httpd.server_address[1]
    listener = study_web.relay("127.0.0.1", 0, ("127.0.0.1", tool_port))
    port = listener.getsockname()[1]
    bad: list[str] = []
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/")
        r = conn.getresponse()
        if r.status != 200 or r.read() != PAGE.read_bytes():
            bad.append(f"relay: the live page answers {r.status}, not the tool's page")
        conn.close()
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/events")
        r = conn.getresponse()
        deadline = time.monotonic() + 3
        while not tool.clients and time.monotonic() < deadline:   # the page has connected through the relay
            time.sleep(0.01)
        tool.publish({"type": "chord", "name": "Am"})
        line = r.fp.readline()
        if r.status != 200 or json.loads(line.removeprefix(b"data: ") or b"{}").get("name") != "Am":
            bad.append(f"relay: the event stream gave {r.status} {line!r}, not the chord published")
        conn.close()
    except (OSError, ValueError) as e:
        bad.append(f"relay: {e!r}")
    finally:
        tool.stop()
        tool.httpd.server_close()
    try:   # the tool has gone: the relay closes the connection, never hangs
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/")
        conn.getresponse()
        bad.append("relay: an answer with no live tool on the far port")
    except (http.client.HTTPException, OSError):
        pass
    finally:
        listener.close()
    return bad, 3


class Keyboard:
    """Stands in for the Exquis's MIDI output: what it was sent, as bytes; whether it was opened, closed; `fail`
    makes its sends raise."""

    def __init__(self, fail=False):
        self.got, self.opened, self.closed, self.fail = [], [], 0, fail

    def open(self, name):
        self.opened.append(name)
        return self

    def send(self, msg):
        if self.fail:
            raise OSError("unplugged")
        self.got.append(tuple(msg.bytes()))

    def close(self):
        self.closed += 1


def check_lights_served(get, port) -> tuple[list[str], int]:
    """/api/lights on the running server, its output a stand-in."""
    bad: list[str] = []
    n = 0

    def ask(notes, headers=None, raw=None):
        status, _, body = get("/api/lights", raw if raw is not None else json.dumps({"notes": notes}).encode(), headers)
        return status, json.loads(body)

    def check(ok, text):
        nonlocal n
        n += 1
        if not ok:
            bad.append(text)

    status, _, body = get("/api/lights")
    state = json.loads(body)
    check(status == 200 and state == {"keyboard": True, "name": "Exquis 2", "lit": [], "error": ""} and not port.opened,
          f"GET /api/lights: {status} {state}, opened {port.opened}")
    status, state = ask([67, 60, 64])
    check(status == 200 and port.opened == ["Exquis 2"] and state["lit"] == [60, 64, 67]
          and port.got == [(0x80, p, 0) for p in range(128)] + exquis_lights.messages([], [60, 64, 67]),
          f"lighting C E G: {status} {state}, the keyboard got {port.got[128:]} after {len(port.got[:128])} messages")
    port.got.clear()
    status, state = ask([60, 65, 69])
    check(status == 200 and port.got == exquis_lights.messages([60, 64, 67], [60, 65, 69]) and state["lit"] == [60, 65, 69],
          f"C E G to C F A: {status} {state}, the keyboard got {port.got}")
    for what, notes, headers, raw, code in (("a string", "60", None, None, 400), ("128", [60, 128], None, None, 400),
                                            ("33 notes", list(range(33)), None, None, 400), ("a bool", [True], None, None, 400),
                                            ("-1", [-1], None, None, 400), ("not JSON", None, None, b"notes=60", 400),
                                            ("a list", None, None, b"[60]", 400),
                                            ("another site's page", [60], {"Origin": "http://example.com"}, None, 403),
                                            ("a form", [60], {"Content-Type": "text/plain"}, None, 415)):
        port.got.clear()
        status, state = ask(notes, headers, raw)
        check(status == code and not port.got and "error" in state, f"{what}: {status} {state}, the keyboard got {port.got}")
    port.got.clear()
    status, state = ask([])
    check(status == 200 and port.got == exquis_lights.messages([60, 65, 69], []) and state["lit"] == [],
          f"all off: {status} {state}, the keyboard got {port.got}")
    return bad, n


def check_lights_alone() -> tuple[list[str], int]:
    """exquis_lights.Lights with stand-ins: no keyboard listed; a port whose sends fail; off and close."""
    bad: list[str] = []
    none = exquis_lights.Lights(Keyboard().open, lambda: ["Microsoft GS Wavetable Synth 0"])
    state = none.state()
    if none.want([60]) or not none.state()["error"] or state["keyboard"]:
        bad.append(f"no Exquis listed: lit anyway, or no error said ({none.state()})")
    broken = Keyboard(fail=True)
    lights = exquis_lights.Lights(broken.open, lambda: ["Exquis 2"])
    if lights.want([60]) or broken.closed != 1 or not lights.state()["error"] or lights.state()["lit"]:
        bad.append(f"a port that fails to send: not closed with the error said ({broken.closed} closed, {lights.state()})")
    broken.fail = False
    if not lights.want([60]) or broken.opened != ["Exquis 2", "Exquis 2"] or lights.state()["error"]:
        bad.append(f"after a failed send, the next light does not open the port again ({broken.opened}, {lights.state()})")
    broken.got.clear()
    lights.close()
    if broken.got != [(0x80, 60, 0)] or broken.closed != 2 or lights.state()["lit"]:
        bad.append(f"close(): sent {broken.got}, closed {broken.closed} times, {lights.state()}")
    lights.off()
    if broken.got != [(0x80, 60, 0)] or len(broken.opened) != 2:
        bad.append("off() with the port closed opened it or sent something")
    return bad, 5


def check_triad_level(text: str, answer: dict) -> tuple[list[str], int]:
    """The page at the triad level, before a richer level is picked in the bar: the moves it shows (guideMusic's
    triadMoves) are exactly those whose chords at the triad level are major or minor triads on their own root and whose
    name and words hold no word of a notion of the tab Richer chords (the guides' glossary, whole words, a capital
    exactly); Home and two ways back in each key: I, IV and V named as moves.spelled names the chords of The resolution
    and The amen at the triad level, V → I and IV → I their two chords, lighting the tiles of V then I, IV then I; the
    richer chords off as the page opens and on at any level past Triads, the parts after the cards inside what it
    shows."""
    bad, n = [], 0
    words = [v for g in answer["glossary"] if g["home"] == "shapes.html" for v in g["variants"]]
    def named(t: str) -> bool:
        return any(re.search(rf"(?<![^\W_]){re.escape(v)}(?![^\W_])", t, 0 if re.search("[A-Z]", v) else re.I) for v in words)
    want = [m.id for m in moves.CATALOGUE
            if all(c.quality in ("", "m") and c.bass is None for c in m.at("tri")) and not named(m.name + " " + m.say)]
    n += 1
    if answer["triads"] != want:
        bad.append(f"the moves with triads alone: {answer['triads']}, not {want}")
    by = {m.id: m for m in moves.CATALOGUE}
    for k, got in enumerate(answer["cadence"]):
        n += 1
        back, amen = by["resolution"].at("tri"), by["amen"].at("tri")
        names = [moves.spelled(moves.KEYS[k], c) for c in (back[1], amen[0], back[0])]
        tiles = [["I", names[0]], ["IV", names[1]], ["V", names[2]]]
        moves_want = [["V → I", [names[2], names[0]], [2, 0]], ["IV → I", [names[1], names[0]], [1, 0]]]
        if got["tiles"] != tiles or got["moves"] != moves_want:
            bad.append(f"{moves.KEYS[k]}: Home and two ways back {got}, not {tiles} {moves_want}")
    for line in ('setRicher(l !== "tri");', '<div id="richer-part" data-switch hidden>', "setRicher(false);",
                 'data-term="richer chord"', '<figure class="cad-fig" id="cad-fig">', "renderCadence();"):
        n += 1
        if line not in text:
            bad.append(f"the page lacks `{line}`")
    n += 1
    part = text.find('<div id="richer-part"')
    if not all(part < text.find(f'id="{i}"') < text.find('id="sources"') for i in ("long", "variations", "reading", "minor")) \
            or not text.find('id="cad-fig"') < text.find('id="groups"') < part:
        bad.append("the parts after the cards are not all inside #richer-part, or Home and two ways back not before the cards")
    return bad, n


def page_parts(page: Path) -> tuple[str, str]:
    text = page.read_text(encoding="utf-8")
    block, code = BLOCK.search(text), MUSIC.search(text)
    if not block or not code:
        sys.exit(f"{page.relative_to(ROOT)}: no moves-table block or moves-music script")
    return block.group(2), code.group(1)


def write_block(page: Path) -> None:
    text = page.read_text(encoding="utf-8")
    new = BLOCK.sub(lambda m: m.group(1) + moves.as_json() + m.group(3), text, count=1)
    page.write_text(new, encoding="utf-8", newline="\n")
    print(f"{page.relative_to(ROOT)}: the moves-table block is moves.as_json() ({'changed' if new != text else 'unchanged'})")


def report(name, problems, total, extra="", verbose=False):
    print(f"{name:<12} {total - len(problems)}/{total} as expected{extra}")
    for p in problems[: None if verbose else 6]:
        print(f"    {p}")
    if not verbose and len(problems) > 6:
        print(f"    ... {len(problems) - 6} more (-v)")
    return not problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="every disagreement")
    ap.add_argument("--page", type=Path, default=PAGE, help="another copy of the page (default: %(default)s)")
    ap.add_argument("--write-block", action="store_true", help="write moves.as_json() into the page's block, and stop")
    args = ap.parse_args()
    page = args.page.resolve()
    if args.write_block:
        write_block(page)
        return
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): the guide's code is not checked")
        sys.exit(0)
    start = time.perf_counter()
    docs = page.parent
    block, code = page_parts(page)
    data = json.loads(block)
    keys = range(len(moves.KEYS))
    cases = [(k, m, level) for k in keys for m in moves.CATALOGUE for level in moves.LEVELS]
    strips = [(k, p) for k in keys for p in range(len(moves.PROGRESSIONS))]
    minors = [(k, m, level) for k in keys for m in moves.MINOR_FORMS for level in moves.LEVELS]
    request = {"code": code, "data": data, "cards": [[k, m.id, level] for k, m, level in cases], "strips": strips,
               "minors": [[k, m.id, level] for k, m, level in minors], "shared": shared_files(docs)}

    # Run independent Node/server checks side by side (heaviest first) while RUNNER and Python checks run
    pool = ThreadPoolExecutor(max_workers=max(1, JOBS))
    taps = pool.submit(check_taps, node, docs)
    shapes_f = pool.submit(check_shapes_page, node, docs)
    keys_f = pool.submit(check_keys_page, node, docs)
    layouts_f = pool.submit(check_layouts_panel, node, docs)
    move_f = pool.submit(run_move_figures, node, docs)
    var_f = pool.submit(check_variations, node, page, data, code)
    change_f = pool.submit(check_change_figure, node, docs)
    mirror_f = pool.submit(check_mirror_figure, node, docs)
    torus_f = pool.submit(check_torus_figure, node, docs)
    region_f = pool.submit(check_region_figure, node, docs)
    mode_player_f = pool.submit(check_mode_player, node, docs)
    cycle_f = pool.submit(check_cycle_figure, node, docs)
    tour_f = pool.submit(check_tour_figure, node, docs)
    dance_f = pool.submit(check_dance_figure, node, docs)
    gollin_f = pool.submit(check_gollin_figure, node, docs)
    tower_f = pool.submit(check_towers, node, docs)
    first_f = pool.submit(check_first_tabs, node, docs)
    home_f = pool.submit(check_home_lines, node, docs)
    light_f = pool.submit(check_lights, node, docs)
    relay_f = pool.submit(check_relay, node, docs)
    key_f = pool.submit(check_key, node, docs)
    arp_pad_f = pool.submit(check_arp_pads, node, docs)
    rule_f = pool.submit(check_rule, node, docs)
    pages_f = pool.submit(check_pages, node, docs)
    sound_f = pool.submit(check_guide_sound, node, docs)
    chords_f = pool.submit(check_guide_chords, node, docs)
    theory_f = pool.submit(check_theory_pads, node, docs)
    size_f = pool.submit(check_size, node, docs)
    bar_f = pool.submit(check_appbar, docs)
    tokens_f = pool.submit(check_tokens, docs)
    modules_f = pool.submit(check_modules, node, docs)
    served_f = pool.submit(check_served, ROOT / "docs")   # what the server serves: the repository's guides

    done = subprocess.run([node, "-e", RUNNER], input=json.dumps(request, ensure_ascii=False), capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        pool.shutdown(wait=False)
        print(done.stderr)
        sys.exit(f"the page's guideMusic failed in Node (code {done.returncode})")
    answer = json.loads(done.stdout)
    lo, hi = answer["LO"], answer["HI"]

    # every chord shown, with the Python's chord, key and numeral: (where, key name, chord, page's chord, numeral)
    shown, junctions = [], []
    for (k, m, level), got in zip(cases, answer["cards"]):
        where = f"{moves.KEYS[k]} {m.id} {level}"
        chords = m.at(level)
        shown += [(where, moves.KEYS[k], c, g, moves.numeral(c)) for c, g in zip(chords, got["chords"], strict=True)]
        roots = [(d, s) for d, s in moves.root_moves(m, level)]
        junctions += [(where, j, roots[j], chords[j], chords[j + 1], g) for j, g in enumerate(got["junctions"])]
    labels = json.loads(moves.as_json())["progressions"]
    label_bad, label_n, run_junctions = [], 0, 0
    for (k, p), got in zip(strips, answer["strips"]):
        prog = moves.PROGRESSIONS[p]
        where = f"{moves.KEYS[k]} {prog.name}"
        shown += [(where, moves.KEYS[k], c, g, moves.numeral(c)) for c, g in zip(prog.chords, got["chords"], strict=True)]
        rs = [up(moves.HOME, c.root) for c in prog.chords]
        roots = [(between(a, b), loop_shape.strong(a, b)) for a, b in zip(rs, rs[1:])]
        junctions += [(where, j, roots[j], prog.chords[j], prog.chords[j + 1], g) for j, g in enumerate(got["junctions"])]
        page_labels, page_plain = [g["label"] for g in got["junctions"]], [g["plain"] for g in got["junctions"]]
        label_n += 1
        if page_labels != labels[p]["junctions"]:
            label_bad.append(f"{where}: {page_labels} where the table has {labels[p]['junctions']}")
        # apart from the labels, what moves where no move covers a junction: exactly there, the code's words in this
        # key, a bass run's words with its notes named in it
        home = PitchClass(k)
        want_plain = moves.plain_by_junction([(up(home, c.root), c.quality, None if c.bass is None else
                                               up(home, c.bass)) for c in prog.chords], home)
        run_junctions += sum(moves.RUN_WORDS[0] in w or moves.RUN_WORDS[1] in w for w in page_plain if w)
        if page_plain != want_plain or any((lab is None) == (pl is None) for lab, pl in zip(page_labels, page_plain)):
            label_bad.append(f"{where}: plain {page_plain} where the code gives {want_plain} (labels {page_labels})")
    # the minor forms' cards, in the relative minor of each key: the chords from the major home (names, notes,
    # voicings), the numerals from the minor home (moves.numeral on the form's own chords: V7, i7, ♭VImaj7, iiø7)
    minor_home = moves._note(moves.MINOR_HOME)
    minor_chords = {}
    for (k, m, level), got in zip(minors, answer["minors"]):
        where = f"{moves.KEYS[k]} minor {m.id} {level}"
        own = m.at(level)
        chords = tuple(moves.Chord(between(moves.HOME, up(minor_home, c.root)), c.quality,
                                   None if c.bass is None else between(moves.HOME, up(minor_home, c.bass))) for c in own)
        minor_chords[(k, m.id, level)] = chords
        shown += [(where, moves.KEYS[k], c, g, moves.numeral(o)) for c, o, g in zip(chords, own, got["chords"], strict=True)]
        junctions += [(where, j, d, chords[j], chords[j + 1], g)
                      for j, (d, g) in enumerate(zip(moves.root_moves(m, level), got["junctions"], strict=True))]

    panel_cases = [(k, m.at(level), f"{moves.KEYS[k]} {m.id} {level}", False) for k, m, level in cases]
    panel_cases += [(k, moves.PROGRESSIONS[p].chords, f"{moves.KEYS[k]} {moves.PROGRESSIONS[p].name}", False) for k, p in strips]
    panel_cases += [(k, minor_chords[(k, m.id, level)], f"{moves.KEYS[k]} minor {m.id} {level}", True) for k, m, level in minors]
    panel_f = pool.submit(check_panel, node, docs, panel_cases, answer["cards"] + answer["strips"] + answer["minors"])

    bad = {kind: [] for kind in ("names", "numerals", "note names", "notes", "voicings")}
    for where, key, c, g, num in shown:
        home = PitchClass(moves.KEYS.index(key))
        name, names = moves.spelled(key, c), moves.note_names(key, c)
        if g["name"] != name:
            bad["names"].append(f"{where}: {g['name']} where moves.spelled gives {name}")
        if g["num"] != num:
            bad["numerals"].append(f"{where} {name}: {g['num']} where moves.numeral gives {num}")
        page_names = {int(pc): n for pc, n in g["names"].items()}
        used = {g["bass"]: g["label"][0], **{pc: n for _, pc, n in g["voicing"]}}
        if page_names != {int(pc): n for pc, n in names.items()} or any(names.get(PitchClass(pc)) != n for pc, n in used.items()):
            bad["note names"].append(f"{where} {name}: {sorted(page_names.values())} / shown {sorted(set(used.values()))} "
                                     f"where moves.note_names gives {sorted(names.values())}")
        want = moves.notes(home, c)
        if set(g["notes"]) != want:
            bad["notes"].append(f"{where} {name}: {sorted(g['notes'])} where moves.notes gives {sorted(want)}")
        midis = [mid for mid, _, _ in g["voicing"]]
        held = {g["bass"]} | {pc for _, pc, _ in g["voicing"]}
        if (held != want or g["bassMidi"] % len(moves.KEYS) != g["bass"] or not midis or g["bassMidi"] >= min(midis)
                or not (lo <= g["bassMidi"] and max(midis) <= hi)):
            bad["voicings"].append(f"{where} {name}: bass {g['bassMidi']}, {midis} holds {sorted(held)}, "
                                   f"the chord {sorted(want)} (keyboard {lo}-{hi})")

    tonnetz_bad, tonnetz_n = check_tonnetz(cases, answer["cards"], minors, answer["minors"], minor_chords)

    root_bad, stay_bad, stays = [], [], 0
    for where, j, (d, s), a, b, g in junctions:
        if (g["distance"], g["strong"], g["words"]) != (int(d), s, moves.root_words(d)):
            root_bad.append(f"{where} junction {j}: {g['distance']} {g['strong']} '{g['words']}' where the code gives "
                            f"{int(d)} {s} '{moves.root_words(d)}'")
        key = where.split(" ")[0]
        both = moves.common(a, b, PitchClass(moves.KEYS.index(key)))
        for frm, to, kind, _, text in g["chips"]:
            if kind == "stay":
                stays += 1
                if frm != to or frm not in both:
                    stay_bad.append(f"{where} junction {j}: '{text}' but the chords share {sorted(both)}")

    point_bad, points = [], 0
    for (k, m, level), got in zip(cases, answer["cards"]):
        for p in m.points:
            points += 1
            home = PitchClass(k)
            want = (int(up(home, p.start)), int(up(home, p.end)))
            chips = got["junctions"][p.junction]["chips"]
            if not any((frm, to) == want and kind == "res" and point for frm, to, kind, point, _ in chips):
                point_bad.append(f"{moves.KEYS[k]} {m.id} {level} junction {p.junction}: no accented chip {want} in "
                                 f"{[text for *_, text in chips]}")
    for (k, m, level), got in zip(minors, answer["minors"]):
        for p in m.points:
            points += 1
            tonic = up(PitchClass(k), moves.MINOR_HOME)
            want = (int(up(tonic, p.start)), int(up(tonic, p.end)))
            chips = got["junctions"][p.junction]["chips"]
            if not any((frm, to) == want and kind == "res" and point for frm, to, kind, point, _ in chips):
                point_bad.append(f"{moves.KEYS[k]} minor {m.id} {level} junction {p.junction}: no accented chip {want} in "
                                 f"{[text for *_, text in chips]}")
    # the tendency tones' line under each junction: the Python's words in the key, each note named by its chord
    # (moves.chord_tendency_words), on the cards (catalogue and minor forms, the chords from the major home) and the strips
    def words_at(home, chords):
        return ["; ".join(moves.chord_tendency_words(moves.KEYS[home], a, b)) for a, b in zip(chords, chords[1:])]

    tendency_bad, tendency_n, tendency_lines = [], 0, 0
    tendency_cases = ([(f"{moves.KEYS[k]} {m.id} {level}", k, m.at(level), got) for (k, m, level), got in zip(cases, answer["cards"])]
                      + [(f"{moves.KEYS[k]} {moves.PROGRESSIONS[p].name}", k, moves.PROGRESSIONS[p].chords, got)
                         for (k, p), got in zip(strips, answer["strips"])])
    tendency_cases += [(f"{moves.KEYS[k]} minor {m.id} {level}", k, minor_chords[(k, m.id, level)], got)
                       for (k, m, level), got in zip(minors, answer["minors"])]
    for where, k, chords, got in tendency_cases:
        home = PitchClass(k)
        want = words_at(home, chords)
        page_lines = ["; ".join(j["tendencies"]) for j in got["junctions"]]
        tendency_n += len(want)
        tendency_lines += sum(bool(w) for w in want)
        if page_lines != want:
            tendency_bad.append(f"{where}: {page_lines} where the code gives {want}")
    for (k, p), got in zip(strips, answer["strips"]):
        prog = moves.PROGRESSIONS[p]
        home = PitchClass(k)
        names = [moves.note_names(moves.KEYS[k], c) for c in prog.chords]  # a progression holds no chord twice in a row
        want = ["; ".join(moves.tendency_words(t, home, names[i], names[i + 1]) for t in ts)
                for i, ts in enumerate(moves.tendencies_by_junction(
                    [(up(home, c.root), c.quality, None if c.bass is None else up(home, c.bass)) for c in prog.chords], home))]
        if ["; ".join(j["tendencies"]) for j in got["junctions"]] != want:
            tendency_bad.append(f"{moves.KEYS[k]} {prog.name}: not moves.tendencies_by_junction's {want}")
    page_text = page.read_text(encoding="utf-8")
    tendency_bad += [f"the page lacks {w}" for w in (
        '${j.tendencies.length ? `<p class="tt">${esc(j.tendencies.join("; "))}</p>` : ""}',
        '${j.tendencies.length ? `<span class="tt">${esc(j.tendencies.join("; "))}</span>` : ""}') if w not in page_text]

    # the applied chords on the strips: each tile's mark and words, the line under the strip, against the Python's words
    # in the key (moves.chord_applied_words, moves.chord_left_words); the cards carry none
    applied_bad, applied_n, applied_marks = [], 0, 0
    for (k, p), got in zip(strips, answer["strips"]):
        prog, key = moves.PROGRESSIONS[p], moves.KEYS[k]
        marks = moves.chord_applied_words(key, list(prog.chords), short=True)
        words = moves.chord_applied_words(key, list(prog.chords))
        page_marks = [g["applied"] for g in got["chords"]]
        page_words = [g["appliedWords"] for g in got["chords"]]
        applied_n += len(marks) + 1
        applied_marks += sum(m is not None for m in marks)
        if page_marks != marks or page_words != words:
            applied_bad.append(f"{key} {prog.name}: {page_marks} / {page_words} where the code gives {marks} / {words}")
        if got["left"] != moves.chord_left_words(key, list(prog.chords)):
            applied_bad.append(f"{key} {prog.name}: line '{got['left']}' where the code gives "
                               f"'{moves.chord_left_words(key, list(prog.chords))}'")
    applied_bad += [f"{moves.KEYS[k]} {m.id} {level}: a card with a mark" for (k, m, level), got in zip(cases, answer["cards"])
                    if any(g["applied"] for g in got["chords"]) or got["left"]]
    applied_bad += [f"the page lacks {w}" for w in (
        '${ch.applied ? `<small class="ap" title="${esc(ch.appliedWords)}">${esc(ch.applied)}</small>` : ""}',
        'el.querySelector(".left-line").textContent = left || "";', '<p class="left-line"></p>') if w not in page_text]

    # the minor cards themselves: one per minor form, drawn by renderCard from the page's container, in the minor key
    text = page.read_text(encoding="utf-8")
    minor_bad = [f"the page lacks {w}" for w in ('<div class="cards" id="minor-cards"></div>', "M.minorCard(",
                                                  "M.panelMinorKey(", "D.minor_forms.forEach((m) => renderCard(m, true))")
                 if w not in text]
    if [m["id"] for m in data["minor_forms"]] != [m.id for m in moves.MINOR_FORMS]:
        minor_bad.append(f"the page's minor forms {[m['id'] for m in data['minor_forms']]}")
    for (k, m, level), got in zip(minors, answer["minors"]):
        if len(got["chords"]) != len(m.tri) or [g["name"] for g in got["chords"]] != [
                moves.spelled(moves.KEYS[k], c) for c in minor_chords[(k, m.id, level)]]:
            minor_bad.append(f"{moves.KEYS[k]} minor {m.id} {level}: {[g['name'] for g in got['chords']]}")

    triad_bad, triad_n = check_triad_level(text, answer)

    n_moves = len(moves.CATALOGUE)
    extra = (f" ({len(shown)} chords: {len(keys)} keys × {len(moves.LEVELS)} levels × {n_moves} moves, the progressions "
             f"and the {len(moves.MINOR_FORMS)} minor forms' cards)")
    passed = [
        report("names", bad["names"], len(shown), extra, args.verbose),
        report("numerals", bad["numerals"], len(shown), "", args.verbose),
        report("note names", bad["note names"], len(shown), "", args.verbose),
        report("notes", bad["notes"], len(shown), "", args.verbose),
        report("root moves", root_bad, len(junctions), " (junctions: distance, strong or weak, words)", args.verbose),
        report("voicings", bad["voicings"], len(shown), f" (exactly the chord's notes, the bass lowest, MIDI {lo} to {hi})",
               args.verbose),
        report("tonnetz", tonnetz_bad, tonnetz_n, " (the cards on the Tonnetz: each note once on a pad of its own note, "
               "the root nearest the tonic, a triad one triangle, every note inside the card's window)", args.verbose),
        report("stays", stay_bad, stays, " (chips of a note that stays)", args.verbose),
        report("points", point_bad, points, f" ({sum(len(m.points) for m in moves.CATALOGUE + moves.MINOR_FORMS)} points "
               f"× {len(moves.LEVELS)} levels × {len(keys)} keys, the minor forms' among them)", args.verbose),
        report("labels", label_bad, label_n, f" (the progressions in each key; the plain words in the key, "
               f"{run_junctions} with a bass run's)", args.verbose),
        report("tendencies", tendency_bad, tendency_n + 2, f" (every junction of the cards, the minor forms' and the strips in "
               f"{len(keys)} keys at {len(moves.LEVELS)} levels: the page's line against moves.chord_tendency_words; {tendency_lines} "
               "junctions with a line)", args.verbose),
        report("applied", applied_bad, applied_n + len(cases) + 3, f" (the progressions' strips in {len(keys)} keys: "
               f"each chord's mark and words against moves.chord_applied_words, {applied_marks} marks, the line against "
               "moves.chord_left_words; no card marked)", args.verbose),
        report("minor cards", minor_bad, 5 + len(minors), f" ({len(minors)} cards: the minor forms in the relative minor of "
               f"{len(keys)} keys × {len(moves.LEVELS)} levels, their names and the page's container)", args.verbose),
    ]
    passed.append(report("triad level", triad_bad, triad_n, f" ({len(answer['triads'])} of {n_moves} moves with triads alone; "
                         f"Home and two ways back in {len(keys)} keys; richer chords off at Triads)", args.verbose))
    var_bad, var_n, var_extra = var_f.result()
    passed.append(report("variations", var_bad, var_n, f" ({var_extra})", args.verbose))
    light_bad, light_n = light_f.result()
    relay_bad, relay_n = relay_f.result()
    key_bad, key_n = key_f.result()
    arp_pad_bad, arp_pad_n = arp_pad_f.result()
    passed.append(report("lights", light_bad + relay_bad + key_bad + arp_pad_bad, light_n + relay_n + key_n + arp_pad_n,
                         f" (a guide's panel, an Exquis stand-in: {len(LIGHT_CHORDS)} chords, plugging, switching; the "
                         "messages and the notes left on; through the app: the posts, their order, the fallback to Web "
                         "MIDI, errors; the key on and off, None; an arpeggio's pads and Note Ons at its onsets, out at its end, cut by "
                         "the next chord or a stop, a block at once and out at its end)", args.verbose))
    rule_bad, rule_n = rule_f.result()
    passed.append(report("light rule", rule_bad, rule_n, " (exquis_lights.messages against ExquisLink.lightMessages, "
                         "seeded pairs of note sets)", args.verbose))
    page_bad, page_n = pages_f.result()
    sound_bad, sound_n = sound_f.result()
    passed.append(report("shared sound", page_bad + sound_bad, page_n + sound_n, " (the guides load guide_sound.js, "
                         "the live page and the guides one player, sound.js; the keyboard's switches are the panel's only; "
                         "the electric piano by default, a choice kept; the Sound menu on the player handed by the guides' loader, "
                         "with the smplr trial asked, none, without the site: nothing until the samples are decoded, never the synth unless chosen)",
                         args.verbose))
    chords_bad, chords_n = chords_f.result()
    passed.append(report("chords menu", chords_bad, chords_n, " (the bar's Chords menu: block chords by default, exactly "
                         "as before; arpeggios chosen, stored, read by another page; a chord bass first then rising, "
                         "within half its length, every note to its end; one note and two as before; an arpeggio still "
                         "starting stopped by the next strike, a loop's next chord not)", args.verbose))
    panel_bad, panel_n = panel_f.result()
    theory_bad, theory_n = theory_f.result()
    shapes_bad, shapes_n, layouts_run = layouts_f.result()
    passed.append(report("panel", panel_bad + theory_bad + shapes_bad, panel_n + theory_n + shapes_n, " (what each "
                         "chord hands the on-screen Exquis, and its key; the two scripts in Node, pad 0 placed; the guides "
                         "load it, no pad rule of their own; the theory guide's keyless figures keep the key on the pads; "
                         "the layouts guide's chords on the 12 home notes in both layouts: a card on the pads of its "
                         "shape; a progression as shapes by default, its root lowest and a card's tones above, the "
                         f"roots in the rule's window, the largest root move {layouts_run.get('shapes_worst')}, or "
                         "smooth in one octave, shared notes held, the rule's window; the same in both layouts, every "
                         "note on a pad of both; the choice kept; its keys only from the home note)",
                         args.verbose))
    map_bad, map_n, map_size = check_shape_map(layouts_run)
    passed.append(report("shape map", map_bad, map_n, f" (the layouts guide's chord shapes drawn by its own drawShape: "
                         f"{map_size}; each cut to its own shape, the lit pads and the lines on the pads' grid, each "
                         "lit pad named by its note; the line under a card's title; one menu, the Home note)", args.verbose))
    range_bad, range_n, range_size = check_complete_range(layouts_run)
    passed.append(report("range", range_bad, range_n, f" (the layouts guide's completeRange on {range_size}: the run "
                         "best_layout.complete says, on pads, closed at both ends; in, out and gaps from window_notes; "
                         "the figure drawn from it, its numbers not typed)", args.verbose))
    room_bad, room_n, room_size = check_room_table(layouts_run)
    passed.append(report("room", room_bad, room_n, f" (the layouts guide's roomRows on {room_size}: each direction's "
                         "step and longest line as pads.room gives them, the note name back after best_layout.comes_back "
                         "pads; the table filled from it)", args.verbose))
    strips_bad, strips_n, strips_size = check_strip_table(layouts_run)
    passed.append(report("strips", strips_bad, strips_n, f" (the layouts guide's stripRows on {strips_size}: each cycle's "
                         "chords in a row as pads.strips gives them along the step triads.along names, against the "
                         "cycle's length; the table filled from it)", args.verbose))
    bands_bad, bands_n, bands_size = check_band_table(layouts_run)
    passed.append(report("bands", bands_bad, bands_n, f" (the layouts guide's bandRows on {bands_size}: each direction's "
                         "sides in a row with both triangles on the device as pads.bands gives them, the whole regions "
                         "along the major thirds; the table filled from it)", args.verbose))
    cycles_bad, cycles_n, cycles_size = cycle_f.result()
    passed.append(report("cycles", cycles_bad, cycles_n, f" (the theory guide's cycleFigure on {cycles_size}: the chords "
                         "of triads.cycle and the flips, the corners of each triangle and where they lie on the Tonnetz, the note kept and the note that "
                         "moves at each step, the notes, scale and count under the figure; drawn as buttons, Play once)",
                         args.verbose))
    tours_bad, tours_n, tours_size = tour_f.result()
    passed.append(report("tours", tours_bad, tours_n, f" (the theory guide's tourFigure, tourGrid and tourArrow on "
                         f"{tours_size}: the chords of triads.tour from every chord, what each step says with the key "
                         "stretch of triads.key_stretch and its numerals, the 24 chords once on a patch that no tour "
                         "moves, each arrow across the side of the notes kept; drawn as buttons, Play once)", args.verbose))
    gollin_bad, gollin_n, gollin_size = gollin_f.result()
    passed.append(report("gollin", gollin_bad, gollin_n, f" (the theory guide's gollinFigure on {gollin_size}: the block's "
                         "notes and tetrahedra (shapes.gollin_note, gollin_chord), its chords lit round the one chosen "
                         "(shapes.seventh_flips), the same block for every choice, two tetrahedra at most an edge apart, "
                         "the chain three and two notes kept in turn, the words, the name tags clear of each other and the notes)", args.verbose))
    dance_bad, dance_n, dance_size = dance_f.result()
    passed.append(report("dance", dance_bad, dance_n, f" (the theory guide's danceFigure on {dance_size}: the ring of "
                         "triads.ring, the 48 lines of triads.neighbours, the chords one half step from the one clicked, "
                         "the way of triads.path between two and its half steps; drawn as buttons, the way played)",
                         args.verbose))
    tower_bad, tower_n, tower_size = tower_f.result()
    passed.append(report("towers", tower_bad, tower_n, f" (the theory guide's towerFigure, towerGrid, prismFigure and "
                         f"prismSolid on {tower_size}: the ring of triads.dim_ring, its 48 lines, the way of "
                         "triads.octa_path and its lines; the 24 triads on the grid, each on its diminished seventh "
                         "chord's line; the square antiprism's notes, faces, edges and far chord, flat, on the Tonnetz and "
                         "as a regular solid; drawn as buttons, played)", args.verbose))
    move_run = move_f.result()
    moves_bad, moves_n, moves_size = check_move_figure(move_run)
    passed.append(report("moves", moves_bad, moves_n, f" (the theory guide's moveFigure on {moves_size}: the chord "
                         "triads.FLIPS or MORE lands on, the notes kept, each note's move adding up to triads.half_steps, "
                         "the chains of flips, every triangle on the grid with its notes and sharing a side with the one "
                         "before, the patch, the words; drawn as buttons, Play and Play the chain)", args.verbose))
    pole_bad, pole_n, pole_size = check_pole_figure(move_run)
    passed.append(report("pole", pole_bad, pole_n, f" (the theory guide's poleFigure on {pole_size}: triads.H, the six "
                         "notes of triads.hexatonic and their opposites, the eight faces of triads.faces, each note drawn "
                         "through the centre from its opposite and on a line with no note it is joined to, the strip's "
                         "triangles, lines and notes on the grid, the same for every chord chosen with one top, each arrow "
                         "two rows straight to the opposite; the words; "
                         "drawn as buttons, Play)", args.verbose))
    solid_bad, solid_n, solid_size = check_pole_solid(move_run)
    passed.append(report("solid", solid_bad, solid_n, f" (the theory guide's poleSolid on {solid_size}: triads.H, each "
                         "note of triads.hexatonic and its opposite at the two ends of one axis, drawn through the centre "
                         "at any angle; the eight faces of triads.faces, corners pairwise joined and on three axes, the "
                         "chord's and H's opposite; painted back to front, never a face and its opposite both in front; "
                         "drawn as buttons, turned by a drag)", args.verbose))
    mirror_bad, mirror_n, mirror_size = mirror_f.result()
    passed.append(report("mirror", mirror_bad, mirror_n, f" (the theory guide's mirrorFigure on {mirror_size}: each "
                         "chord of the loop on a triangle holding its notes, its twin triads.mirror's on the half turn of "
                         "it about the middle of two notes pitch.reflect swaps; the key's mode where modes.mirror_mode "
                         "sends it; the readout, the borrowed marks and summary, the chooser's labels and the slide "
                         "against modes.same_home_mode, home_chord_mirror, borrowing, slide; what lights while each "
                         "chord and twin sounds, and the style that draws it lit; the clock; negative harmony with the "
                         "home chord's fifth; drawn, the twelve mirrors and P, L, R)", args.verbose))
    change_bad, change_n, change_size = change_f.result()
    passed.append(report("change", change_bad, change_n, f" (the theory guide's changeFigure on {change_size}: the 23 "
                         "others grouped as triads.ranked groups them under each measure, each with the notes kept, half "
                         "steps, largest voice, flips, steps with fifths and their way, short name and voices of triads, theory.numeral in the key and "
                         "whether it is in its seven notes, the row of move_count that counts it; every triangle of the "
                         "patch its chord's on the grid, at its group's level, the 24 triads in it; the zone of Half "
                         "steps the nine of triads.near with change_label's names, each the nearest copy round the copy "
                         "of the chord nearest the tap whose zone fits the box, as cc_zone finds them; docs/move_counts.js "
                         "has move_count's rows, and the earlier figures' \"Heard in\" numbers are its own)", args.verbose))
    taps_bad, taps_n, taps_size = taps.result()
    passed.append(report("taps", taps_bad, taps_n, f" (the theory guide's figures pressed in happy-dom, {taps_size}: a tap "
                         "plays the one chord tapped, a press not marked data-seq at most one; the key's home chord marked "
                         "on every drawing after each; a tap, play or go leaves the grid, a tap in #cc-fig the chord you "
                         "are on; with arpeggios, each chord bass first then rising within half its length, ending together)", args.verbose))
    shapes_runs = shapes_f.result()
    for kind, what in (("shapes", "every shape on every root against shapes.py: notes, names, same notes, triads inside, twin, "
                        "mirror; the drawing of shapes.footprint on the key's patch, nearest the place asked"),
                       ("sevenths", "the others of shapes.ranked under each measure, with notes kept, half steps, largest voice, "
                        "voices, numeral and borrowing (shapes.key_chord)"),
                       ("shape paths", "the Jazz tab's presets: chords, numerals, guide tones, drawings and moves "
                        "(shapes.progression, steps, guide_tones, guide_steps), the key's sevenths; its tensions "
                        "(shapes.key_tensions), each at the nearest copy of its note; its upper structures over V7 (shapes.upper_structures)"),
                       ("blues", "the Blues tab's twelve-bar forms on the 12 home notes (shapes.blues_bars, key_chord), each chord "
                        "drawn near the one before; both blues scales over each chord (shapes.blue_notes), each note at its place")):
        bad_, n_, size_ = shapes_runs[kind]
        passed.append(report(kind, bad_, n_, f" (docs/shapes.html on {size_}: {what}; one grid per key)", args.verbose))
    keys_runs = keys_f.result()
    for kind, what in (("key modes", "every mode on every home note after each mode, against modes.py: the notes, the strip of "
                        "fifths (line_degree), the window and its centre (mode_window, line_centre), the note changed and "
                        "the step along the chain at the window's ends (changed, chain_step), the characteristic note and "
                        "chords, the triads with numerals, the relatives, the lights"),
                       ("key line", "presets and made-up loops against modes.line_reading: the mode read, window, span, "
                        "centre, modes fitting, places past the window, major + minor, each chord's places and numeral, "
                        "the words, the drawings; moveItem"),
                       ("key grid", "one grid per home note for every pick of both figures, its notes and triangles the grid's"),
                       ("key near", "the 24 keys in the columns of modes.key_move, relative minors under their majors, the "
                        "grid fixed; the table against key_move, shared_notes, lerdahl_distance, kk_correlation; the "
                        "words and the cadence"),
                       ("key pivots", "the strip of the Tonnetz fixed per home key, each triangle's corners its "
                        "triad's notes; the home key's and the other key's triads lit, six in a row each, their pivots "
                        "modes.shared_chords with theory.numeral in both keys and the way in through each; the 14 keys "
                        "to pick in the columns of key_move; the words"),
                       ("key taps", "the triangles and the strip's rows are buttons, the notes let taps through, the chips "
                        "drag without scrolling, every element the script names is in the page")):
        bad_, n_, size_ = keys_runs[kind]
        passed.append(report(kind, bad_, n_, f" (docs/keys.html on {size_}: {what})", args.verbose))
    torus_bad, torus_n, torus_size = torus_f.result()
    passed.append(report("torus", torus_bad, torus_n, f" (the theory guide's torusFigure on {torus_size}: the 24 triads "
                         "once, each on its square of triads.torus_cell with its notes at the places of triads.torus_note, "
                         "the chord chosen and its triads.cycle lit; each side one step, the pair's circles bold; the notes "
                         "of the places, 12 once glued; flat, the Tonnetz's steps; painted back to front; the words; drawn, "
                         "the slider and the pairs)", args.verbose))
    region_bad, region_n, region_size = region_f.result()
    passed.append(report("regions", region_bad, region_n, f" (the theory guide's regionFigure on {region_size}: the 61 "
                         "pads with their notes, the region, where a note may come by a swap on the pads and from which "
                         "pad, why the others cannot, the chords whole, the width, as regions.py says; the words of a "
                         "swap; drawn, the menu and the touchings)", args.verbose))
    grid_bad, grid_n, grid_size = check_dance_grid(move_run)
    passed.append(report("dance grid", grid_bad, grid_n, f" (the theory guide's danceGrid, {grid_size}: the 24 triads "
                         "once on the grid, the lines of major thirds in the ring's order, each triangle on its "
                         "augmented triad's line, its P and L across the other sides, each line's triangles its region, "
                         "each strip a P and L cycle; both drawings lit by one click)", args.verbose))
    first_bad, first_n, first_size = first_f.result()
    passed.append(report("first tabs", first_bad, first_n, f" (the first tabs' own figures on {first_size}: Notes' "
                         "keyClock, the key's notes as scales.pcs gives them from its home, its home and its line; Chords' "
                         "triadFigure, each triad's notes as pitch.chord_notes, named and placed, and keyRow, the key's "
                         "chords as modes.chords_on; Loops' loopIn, a loop's chords and numerals as theory.numeral; Richer chords' "
                         "seventhPair and bassPair, the triad and its seventh, the same notes over two basses, as shapes.py)", args.verbose))
    home_bad, home_n, home_size = home_f.result()
    passed.append(report("home lines", home_bad, home_n, f" (the theory guide's loopLines on {home_size}: Tagg's line "
                         "as loop_shape.positions_line, the shape and where it arrives as loop_shape.describe's tail; "
                         "the readouts show the positions line first)", args.verbose))
    modes_bad, modes_n, modes_size = check_mode_sweep(layouts_run)
    passed.append(report("modes", modes_bad, modes_n, f" (the layouts guide's modeSweep on {modes_size}: the notes "
                         "needed, each row place's missing notes, the one place on the tilted Tonnetz and how it sits "
                         "in the complete range; the figure drawn from it, its numbers not typed)", args.verbose))
    sweep_bad, sweep_n, sweep_size = mode_player_f.result()
    passed.append(report("sweep", sweep_bad, sweep_n, f" (the layouts guide's player of the modes in Node: {sweep_size}; "
                         "each mode and the sweep, their notes, keys, pads lit and timing, the player at rest after; "
                         "stopped by the same button, stopAll, a card (its loop as shapes, the on-screen Exquis on the "
                         "Tonnetz; switched to smooth while it plays), the menu; another "
                         "mode, a card stopped, pads tapped)",
                         args.verbose))
    size_bad, size_n = size_f.result()
    passed.append(report("panel size", size_bad, size_n, " (the panel's size within its placement's limits, what "
                         "is stored)", args.verbose))
    bar_bad, bar_n = bar_f.result()
    passed.append(report("app header", bar_bad, bar_n, " (the top block of the guides: pages.css's header "
                         "rules in guide.css, home.html's menu; the same in the three and the page of proofs, first in "
                         "<body>; guide.css and the stored theme in <head>; outside the app; the column's room; the "
                         "sticky bar under it with the page's key and the Sound menu, its height in --guide-bar-h; none "
                         "on the page of proofs)", args.verbose))
    tokens_bad, tokens_n = tokens_f.result()
    passed.append(report("tokens", tokens_bad, tokens_n, " (tokens.css: the app's and the guides' palettes, light and "
                         "both darks the same, the app's on its parts inside a guide, the fonts; defined once, nowhere "
                         "else; every custom property read is a token or the file's own; linked first by every page)",
                         args.verbose))
    modules_bad, modules_n = modules_f.result()
    passed.append(report("modules", modules_bad, modules_n, " (theory.js, util.js and sound.js as ES modules: the live page's "
                         "module script imports them and the panel and sets no globals, sound.js alone touches nothing "
                         "on load; the guides import "
                         "them served, published, neither, from disk a line saying how to open them; the import maps to "
                         "the copy of Lit; the three servers send them, Lit and smplr as text/javascript)", args.verbose))
    served_bad, served_n = served_f.result()
    pool.shutdown()
    passed.append(report("served", served_bad, served_n, " (study_web.py on a spare port: the guides' files and "
                         "guide.css, the app's mark on the pages, the refusals, /api/lights with a stand-in output, the live page through the relay)",
                         args.verbose))
    print(f"{sum(passed)}/{len(passed)} kinds pass ({time.perf_counter() - start:.1f} s; in Node {answer['ms'] / 1000:.1f} s)")
    sys.exit(len(passed) - sum(passed))


if __name__ == "__main__":
    main()
