/* The guides as one site, the journey's tabs from docs/start.html to docs/proofs.html: what the top block of every
   page needs beyond its HTML, and the old addresses of the parts that moved. A classic script read in each guide's
   <head> (docs/*.html), before the page is drawn.

   - An old address goes on: an address of a part that moved to another page (theory.html#mirror, keys.html#kn-fig,
     loops.html#all-24) is replaced by the page that holds it now, at once and when such an address is given to the
     page already open (MOVED: the old page, then each new page with the ids it took). theory.html holds nothing now:
     an address of it with no part that moved, or none, goes to the first tab (`rest`: start.html).
   - Once the page is read: the contents (the fold of nav.toc) open where they stand beside the text (from 1100 px wide, as the
     pages' stylesheets place them), and the Tools menu closed by a click elsewhere or Escape.
   - The chips: a notion named before its tab introduces it is written <a class="term" data-term="mode">modes</a>;
     its link (its home: GuideSite.homeOf) and its definition come from GuideSite.GLOSSARY, and a tap shows the
     definition in a small note under it with a link to its tab. The order of the notions along the journey is
     checked by scripts/term_order.mjs (a ratchet: scripts/term_order.test.mjs).
   - Other languages: a page of the public site in another language (scripts/i18n.mjs writes it under fr/ and so on)
     carries its scripts' words in window.GUIDE_I18N ({lang, base, dict}); GuideSite.t(english, {name})
     gives the translation, or the English when there is none (and on every English page), with each {name} filled in.
     The glossary's definitions and the tabs' names go through it too.
   - Note names: the reader picks letters (C D E, as in English) or fixed-do names (Do Ré Mi, as taught in France and
     elsewhere) in the bar's Names menu, kept (localStorage hearsight.noteNames; by default Do Ré Mi on a page in French,
     letters otherwise). The pages and their figures are written with letters; with Do Ré Mi chosen, GuideSite.watchNames
     rewrites every note and chord name the page shows (text, and the title and aria-label read aloud), as it is drawn
     and each time a figure redraws (a MutationObserver), in the page and in the shadow roots the instrument panel's
     elements hand it: C → Do, F♯m7 → Fa♯m7, F/G → Fa/Sol. A name is a capital A to G standing alone or followed only
     by an accidental, a chord's quality or its numbers ("C", "B♭", "Am7", "Csus4", "G7"); on an English page a capital
     A followed by a word in small letters is the article and stays (a French page has none: « à »), as do the sources (details.src), code, the user's own
     input fields, and what is marked data-letters. Changing the menu reloads the page.
   Pure: GuideSite.target(page, hash) is the address an old one goes on to (null: it stays), run in Node by
   scripts/guide_site.test.mjs against every page's ids.
   Limits: the page is named by the last part of its address, so a page served under another name (a prettified
   address on a public site) is not forwarded. */
var GuideSite = (function () {
  // The tabs of the journey, in order: [page, plain name, classic term, the one word the tab row shows (the name and
  // the term are its title, read on hover)]; every page's top block is written with them,
  // and the Previous and Next links at the foot of each (scripts/guide_site.test.mjs checks both). TOOLS: the guides'
  // pages of the Tools menu at the row's right end, after the app's two (the live listener and study mode)
  const JOURNEY = [["start.html", "Start", "", "Start"], ["notes.html", "Notes", "notes, half steps", "Notes"], ["chords.html", "Chords", "triads", "Chords"],
    ["loops.html", "Loops", "progressions", "Loops"], ["keys.html", "Bright and dark", "keys and modes", "Modes"],
    ["moves.html", "Moves that work", "chord moves, cadences", "Moves"], ["change.html", "The grid of chords", "Tonnetz", "Grid"],
    ["shapes.html", "Richer chords", "sevenths", "Sevenths"], ["otherkeys.html", "Other keys", "modulation", "Keys"],
    ["blues.html", "Blues", "twelve bars, the blues scale", "Blues"], ["jazz.html", "Jazz", "guide tones, two-five-one", "Jazz"],
    ["chains.html", "Math fun", "cycles, tours, the mirror", "Math"], ["proofs.html", "What is proved", "Lean, sources", "Proofs"]];
  // The row itself is short (compose, play, then the books): Sketchpad, the Tonnetz game, then the Docs menu holding
  // every page of the journey but the tutorial, in its order. The tutorial (start.html) has no tab: the site's name
  // leads to it. SKETCH and GAME are written as tabs of the journey ([page, plain name, classic term, words shown]).
  const SKETCH = ["sketch.html", "Sketchpad", "write a chord loop", "Sketchpad"];
  const GAME = ["tonnetz.html", "The Tonnetz game", "levels, quiz", "Tonnetz Game"], TONNETZ = GAME[0];
  const DOCS = JOURNEY.filter(([p]) => p !== "start.html");
  const TOOLS = [["tree.html", "Harmony trees"], ["scales.html", "Scale network"], ["layouts.html", "Exquis layouts"]];
  const INTERNALS = [["architecture.html", "How the code fits together"], ["scoring.html", "How the scoring works"]];
  // The public site (scripts/build_guides.mjs --site, `npm run site`): the repository its footer and its links to the
  // repository's files lead to (empty: the links to the repository's files become plain text and the footer names no
  // repository). Change it here, and only here
  const SITE_REPO = "https://github.com/remidebette/hearsight";
  // Each page of the public site in one sentence, its description for search engines (the journey's tabs, then the others)
  const ABOUT = {
    "start.html": "Visualize harmony: watch piano notes unfold into a playable chord grid, try loops, and explore twelve interactive guides.",
    "notes.html": "Twelve notes on a playable clock: half and whole steps, sharps and flats, scales, keys, and the circle of fifths.",
    "chords.html": "Build and hear major and minor triads on any note, the seven chords of a key, and all 24 triads on one grid.",
    "loops.html": "Build a chord loop, swap chords live, and hear the same loop in Roman numerals in any key.",
    "keys.html": "Slide between the seven modes from brightest to darkest and hear loops that live in each.",
    "moves.html": "Hear cadences and classic chord moves in any key, on piano or Tonnetz.",
    "tonnetz.html": "Learn the Tonnetz in short playable levels: find half steps, octaves, fifths and thirds by ear and by eye.",
    "change.html": "Explore the Tonnetz chord grid: every triangle a triad, and three single-note flips to its neighbours.",
    "shapes.html": "Go beyond triads: seventh chords, richer shapes on the grid, and slash chords.",
    "otherkeys.html": "Hear nearby keys, test cadences across keys, and see modulation and transposition.",
    "blues.html": "Play the twelve-bar blues and its variants on the chord grid, and hear the blues scale rub against each chord.",
    "jazz.html": "Play seventh chords in a row: the two-five-one, its tritone sub, and the guide tones that lead each chord to the next.",
    "chains.html": "Play with harmonic geometry: flip cycles, 24-chord tours, the torus, and negative harmony.",
    "proofs.html": "Which music-theory rules are machine-checked in Lean, and the sources behind these guides.",
    "sketch.html": "Write a chord loop on the Tonnetz or by name, hear it, and try variations.",
    "tree.html": "See which chord waits for which: a chord progression drawn as a tree, its strong bars helping choose it.",
    "scales.html": "Move between 336 seven-note modes one note at a time: Tymoczko's network of diatonic, melodic and harmonic scales.",
    "layouts.html": "Compare the upright Exquis and tilted Tonnetz pad layouts, chord shapes, and progressions.",
    "architecture.html": "How Transcriptor fits together: the live listener, models, guides, and checks.",
    "scoring.html": "How Transcriptor scores what it hears against known answers.",
    "live.html": "The live listener names chords as your computer plays; it runs locally on your machine.",
    "theory.html": "Redirects old theory-guide addresses to their current pages."};
  const MOVED = {"theory.html":{"ids":{"start.html":["guide-pages"],"notes.html":["clock","f1-t"],"chords.html":["all-24","all-chords","all-chords-t"],"change.html":["best-layout","best-table","exquis","f5-t","f6-t","flips","loop-rule","mv-flips","mv-more","near","shared","tonnetz"],"chains.html":["ap-fig","ap-flat","ap-flat-t","ap-play","ap-say","ap-solid","ap-solid-t","ap-strip","ap-strip-t","chains","cy-fig","cy-notes","cy-play","cy-say","cy-svg","cy-t","cycles","dc-fig","dc-grid","dc-grid-t","dc-play","dc-say","dc-svg","dc-t","dim7","hp-fig","hp-oct","hp-oct-t","hp-play","hp-say","hp-solid","hp-solid-t","hp-strip","hp-strip-t","hubs","mi-axis","mi-clock","mi-clock-t","mi-fig","mi-play","mi-play-twin","mi-say","mi-scale","mi-svg","mi-t","mi-table","mi-turn","mirror","pole","to-fig","to-glue","to-play","to-roll","to-say","to-svg","to-t","torus","tw-fig","tw-grid","tw-grid-t","tw-play","tw-say","tw-svg","tw-t"],"loops.html":["ah-ink","ah-strong","ah-weak","both","both-loops","f3-t","f4-t","fam-guests","fam-kinds","fam-list","fam-once","fam-rule","families","families-fig","home","home-fig","home-list","loops","meet","model","model-limits","ord-0","ord-1","ord-2","ord-3","ord-all","ord-last","ord-list","ord-say","orders","orders-fig","pages","pl-clear","pl-from","pl-grid","pl-loop","pl-run","pl-say","play","play-board","playground","rest","roles","shuttles","strong","tagg","tagg-claims","tagg-limits","thumb","two-loops","weak-fig","wk-clock","wk-root"],"proofs.html":["sources"],"keys.html":["md-check","md-count","md-filters","md-guests","md-home","md-list","md-mode","md-more","md-notes","md-own","modes","modes-fig","pin-clear","pin-fig","pin-grid","pin-home","pin-loop","pin-say"]},"rest":"start.html"},"loops.html":{"ids":{"chords.html":["all-24","all-chords","all-chords-t"],"keys.html":["md-check","md-count","md-filters","md-guests","md-home","md-list","md-mode","md-more","md-notes","md-own","modes","modes-fig","pin-clear","pin-fig","pin-grid","pin-home","pin-loop","pin-say"]}},"keys.html":{"ids":{"otherkeys.html":["near","kn-fig","kn-svg","kn-t","kn-say","kn-play","kn-cad","kn-table"]}},"shapes.html":{"ids":{"jazz.html":["progressions","sc-fig","sc-presets","sc-svg","sc-t","sc-prev","sc-next","sc-play","sc-say","sc-steps","sc-key","sc-key-title"]}}};
  // The glossary: each notion of the journey, its words as the pages write them (variants; `patterns`: regular
  // expressions for symbols, the numerals and the flips' letters), its home (the tab that introduces it, and the id of
  // the element there when there is one) and a one-sentence definition for a beginner. A chip, <a class="term"
  // data-term="mode">modes</a>, gets its link and definition from here; scripts/term_order.mjs finds the uses of each
  // term before its home (here rather than in a JSON file: a classic script is read from disk and in the single-file
  // builds as it is, with no fetch)
  const GLOSSARY = [
    {"term": "half step", "variants": ["half step", "half steps", "half-step", "semitone", "semitones"], "home": "notes.html", "id": "clock", "def": "The smallest distance between two notes here: from one key of a piano to the very next, black or white."},
    {"term": "whole step", "variants": ["whole step", "whole steps", "whole tone", "whole tones"], "home": "notes.html", "id": "steps", "def": "Two half steps: from C to D, or from E to F♯."},
    {"term": "interval", "variants": ["interval", "intervals"], "home": "notes.html", "id": "steps", "def": "The distance between two notes, counted in half steps or named (a third, a fifth)."},
    {"term": "octave", "variants": ["octave", "octaves"], "home": "notes.html", "id": "clock", "def": "The distance from a note to the next note of the same name, twelve half steps up: once round the clock."},
    {"term": "pitch class", "variants": ["pitch class", "pitch classes"], "home": "notes.html", "id": "clock", "def": "A note whatever its octave: every C on the keyboard is the one pitch class C."},
    {"term": "clock", "variants": ["clock", "clocks"], "home": "notes.html", "id": "clock", "def": "The twelve notes drawn round a circle like the hours, so that going past the last brings you back to the first."},
    {"term": "sharp and flat", "variants": ["sharp", "sharps", "flat", "flats"], "home": "notes.html", "id": "steps", "def": "♯ (sharp) raises a note by a half step and ♭ (flat) lowers it: F♯ is the key just above F, B♭ the key just below B."},
    {"term": "circle of fifths", "variants": ["circle of fifths", "round by fifths"], "home": "notes.html", "id": "fifths", "def": "The twelve notes in the order met by going up a fifth each time: C, G, D, A and on, back to C."},
    {"term": "third", "variants": ["third", "thirds", "3rd", "3rds", "major third", "major thirds", "minor third", "minor thirds", "major 3rd", "minor 3rd"], "home": "notes.html", "id": "steps", "def": "A distance of three half steps (a minor third, C to E♭) or four (a major third, C to E); chords are built by stacking them."},
    {"term": "fourth", "variants": ["fourth", "fourths", "4th", "4ths"], "home": "notes.html", "id": "steps", "def": "A distance of five half steps, from C up to F."},
    {"term": "fifth", "variants": ["fifth", "fifths", "5th", "5ths"], "home": "notes.html", "id": "steps", "def": "A distance of seven half steps, from C up to G."},
    {"term": "tritone", "variants": ["tritone", "tritones"], "home": "notes.html", "id": "steps", "def": "A distance of six half steps, half the octave, from C to F♯."},
    {"term": "chord", "variants": ["chord", "chords"], "home": "chords.html", "def": "Three or more notes played together."},
    {"term": "triad", "variants": ["triad", "triads"], "home": "chords.html", "id": "three-notes", "def": "A chord of three notes: a root, a third above it and a fifth above it."},
    {"term": "root", "variants": ["root", "roots"], "home": "chords.html", "id": "three-notes", "def": "The note a chord is named after and built up from: C is the root of C major and of C minor."},
    {"term": "major", "variants": ["major"], "home": "chords.html", "id": "three-notes", "def": "A major chord stacks a major third and then a minor third on its root (C E G); a major key has a major chord as its home."},
    {"term": "minor", "variants": ["minor"], "home": "chords.html", "id": "three-notes", "def": "A minor chord stacks a minor third and then a major third on its root (A C E); a minor key has a minor chord as its home."},
    {"term": "arpeggio", "variants": ["arpeggio", "arpeggios"], "home": "chords.html", "id": "three-notes", "def": "A chord's notes played one after another instead of all at once."},
    {"term": "piano key", "variants": ["piano key", "piano keys", "white key", "white keys", "black key", "black keys", "white or black key"], "home": "start.html", "def": "One of the keys of a piano's keyboard, each playing one note (not the key of a song)."},
    {"term": "loop", "variants": ["loop", "loops"], "home": "start.html", "def": "A few chords played in turn and repeated, round and round."},
    {"term": "progression", "variants": ["progression", "progressions", "chord progression", "chord progressions"], "home": "loops.html", "id": "make", "def": "A series of chords, one after another; a loop is a progression that repeats."},
    {"term": "tonic", "variants": ["tonic", "tonics", "home chord", "home chords", "home note"], "home": "notes.html", "id": "key", "def": "The chord, or the note, that a piece treats as home: where its loops start and come back to."},
    {"term": "numeral", "variants": ["numeral", "numerals", "Roman numeral", "Roman numerals"], "patterns": ["(?<![\\p{L}\\p{N}])[♭♯]?(?:VII|VI|IV|III|II|V|vii|vi|iv|iii|ii|v|i|I(?! [a-z]))(?:maj7|m7|ø7|°7|7|°|ø|\\+)?(?![\\p{L}\\p{N}'’])"], "home": "loops.html", "id": "numerals", "def": "A chord written by its place above home instead of its name: in C, I is C, IV is F and vi is A minor (capitals for major, small letters for minor)."},
    {"term": "strong and weak moves", "variants": ["strong move", "strong moves", "weak move", "weak moves", "root move", "root moves", "strong root move", "strong root moves", "weak root move", "weak root moves"], "home": "loops.html", "id": "strong", "def": "How a chord's root goes to the next one: by a step, a fourth or a fifth is called strong here; by a third, a tritone or not at all, weak."},
    {"term": "loop model", "variants": ["loop model"], "home": "loops.html", "id": "model", "def": "This guide's way of reading a loop from how its roots move, with no key: where a run of strong moves starts and where it arrives."},
    {"term": "role", "variants": ["signpost", "signposts", "destination", "destinations", "connector", "connectors"], "home": "loops.html", "id": "roles", "def": "The part a chord plays in a loop, from the moves into and out of it: a signpost starts a run of strong moves, a destination ends it, a connector passes it on."},
    {"term": "shuttle", "variants": ["shuttle", "shuttles"], "home": "loops.html", "id": "shuttles", "def": "A loop of only two chords, going back and forth."},
    {"term": "key", "variants": ["key", "keys"], "home": "notes.html", "id": "key", "def": "A scale's seven notes and their home note together: the key of C major is the white keys, with C as home."},
    {"term": "scale", "variants": ["scale", "scales"], "home": "notes.html", "id": "key", "def": "Notes played in order, one after another, from the home note up to the next one of the same name; a key's scale has seven."},
    {"term": "mode", "variants": ["mode", "modes", "modal"], "home": "keys.html", "def": "One of seven ways to use the same seven notes with a different one as home, each with its own name (Ionian, Dorian and so on)."},
    {"term": "Ionian", "variants": ["Ionian"], "home": "keys.html", "def": "The mode of the white keys from C to C: the major scale."},
    {"term": "Dorian", "variants": ["Dorian"], "home": "keys.html", "def": "The mode of the white keys from D to D: a minor scale with its sixth note a half step higher."},
    {"term": "Phrygian", "variants": ["Phrygian"], "home": "keys.html", "def": "The mode of the white keys from E to E: a minor scale with its second note a half step lower."},
    {"term": "Lydian", "variants": ["Lydian"], "home": "keys.html", "def": "The mode of the white keys from F to F: a major scale with its fourth note a half step higher."},
    {"term": "Mixolydian", "variants": ["Mixolydian"], "home": "keys.html", "def": "The mode of the white keys from G to G: a major scale with its seventh note a half step lower."},
    {"term": "Aeolian", "variants": ["Aeolian", "natural minor"], "home": "keys.html", "def": "The mode of the white keys from A to A: the natural minor scale."},
    {"term": "Locrian", "variants": ["Locrian"], "home": "keys.html", "def": "The mode of the white keys from B to B, the only one whose home chord is diminished."},
    {"term": "line of fifths", "variants": ["line of fifths"], "home": "keys.html", "def": "The notes in a row a fifth apart (… F C G D A E B …) that never comes back round, so that F♯ and G♭ have places of their own."},
    {"term": "centre of gravity", "variants": ["centre of gravity"], "home": "keys.html", "def": "One place on the line of fifths that sums up where a mode's notes, or a loop's chords, sit on it."},
    {"term": "diatonic", "variants": ["diatonic"], "home": "keys.html", "def": "Made only of the key's own seven notes."},
    {"term": "chromatic", "variants": ["chromatic"], "home": "keys.html", "def": "Using notes from outside the key, or moving by half steps."},
    {"term": "borrowed chord", "variants": ["borrowed chord", "borrowed chords", "borrowed", "borrowing", "borrows", "mode mixture", "mixture"], "home": "keys.html", "id": "loop-line", "def": "A chord taken from another mode on the same home note, such as B♭ (♭VII) in C major, taken from C minor."},
    {"term": "relative key", "variants": ["relative minor", "relative major", "relative key", "relative keys", "relative minors", "relative majors"], "home": "keys.html", "id": "mode-names", "def": "The minor key with the same notes as a major key, its home a minor third lower: A minor is the relative minor of C major."},
    {"term": "parallel key", "variants": ["parallel minor", "parallel major", "parallel key", "parallel keys"], "home": "keys.html", "id": "mode-names", "def": "The major and the minor key on the same home note: C minor is the parallel minor of C major."},
    {"term": "cadence", "variants": ["cadence", "cadences", "plagal", "authentic cadence", "deceptive cadence", "perfect cadence"], "home": "moves.html", "id": "cadence", "def": "A move of two or three chords that ends a phrase, such as V to I (authentic) or IV to I (plagal)."},
    {"term": "dominant", "variants": ["dominant", "dominants", "dominant seventh", "dominant sevenths"], "home": "moves.html", "id": "cadence", "def": "The chord on the fifth note of a key (V: G in C), often with a seventh added (G7); it leads back to home."},
    {"term": "subdominant", "variants": ["subdominant"], "home": "moves.html", "id": "cadence", "def": "The chord on the fourth note of a key (IV: F in C)."},
    {"term": "two-five", "variants": ["two-five", "two-fives", "two-five-one", "ii-V", "ii-V-I"], "home": "moves.html", "def": "The chord on the key's second note, then the dominant (Dm7 G7 in C), usually going on to home."},
    {"term": "leading note", "variants": ["leading note", "leading notes", "leading tone", "leading tones", "leading-tone"], "home": "moves.html", "id": "cadence", "def": "The note a half step below home (B in C), which tends to rise to it."},
    {"term": "tendency tone", "variants": ["tendency tone", "tendency tones"], "home": "moves.html", "id": "tendency-tones", "def": "A note of a chord that leans towards a nearby note of the next chord, such as the leading note rising or a seventh falling."},
    {"term": "applied chord", "variants": ["applied chord", "applied chords", "applied dominant", "applied dominants", "secondary dominant", "secondary dominants"], "home": "moves.html", "id": "applied-chords", "def": "A chord put in front of another to lead into it as if that chord were home: D7 before G in C is the V of G."},
    {"term": "tritone substitution", "variants": ["tritone substitution", "tritone substitutions", "tritone substitute", "tritone substitutes", "tritone sub"], "home": "moves.html", "id": "applied-chords", "def": "A dominant seventh chord replaced by the one a tritone away, which holds the same two notes a tritone apart: D♭7 for G7."},
    {"term": "substitution", "variants": ["substitution", "substitutions", "substitute", "substitutes"], "home": "moves.html", "id": "variations", "def": "Putting one chord in the place of another that does the same job."},
    {"term": "tonicization", "variants": ["tonicization"], "home": "moves.html", "def": "Treating a chord other than home as home for a moment, by leading into it with its own dominant."},
    {"term": "Tonnetz", "variants": ["Tonnetz"], "home": "change.html", "id": "tonnetz", "def": "A grid of notes, a fifth apart one way and a third apart the others, where every triangle is a major or minor chord and two triangles side by side share two notes."},
    {"term": "flip", "variants": ["flip", "flips", "flipped", "flipping", "P, L and R", "P, L, R"], "patterns": ["(?<![\\p{L}\\p{N}'’&/.-])[PLR](?![\\p{L}\\p{N}'’&/-])"], "home": "change.html", "id": "flips", "def": "Moving one note of a triad by a step or two, keeping the other two, to reach a neighbouring triad; the three flips are named P, L and R."},
    {"term": "voice leading", "variants": ["voice leading", "voice-leading", "voice", "voices"], "home": "change.html", "def": "How each note of one chord goes to a note of the next, each line of notes being a voice."},
    {"term": "mediant", "variants": ["mediant", "mediants", "chromatic mediant", "chromatic mediants"], "home": "change.html", "def": "A chord whose root is a third away from another's; a chromatic mediant also brings notes from outside the key (C to E major)."},
    {"term": "richer chord", "variants": ["richer chord", "richer chords"], "home": "shapes.html", "def": "A chord with more than a plain major or minor triad in it: a seventh or a colour note added, or a note of the triad changed, as in suspended and diminished chords."},
    {"term": "seventh", "variants": ["seventh", "sevenths", "seventh chord", "seventh chords", "7th", "7ths"], "home": "shapes.html", "id": "sevenths", "def": "A fourth note added a seventh above a triad's root, giving a seventh chord such as G7 or Cmaj7."},
    {"term": "diminished", "variants": ["diminished"], "home": "shapes.html", "id": "shapes", "def": "A triad of two minor thirds stacked (B D F); with one more minor third on top, a diminished seventh chord."},
    {"term": "half-diminished", "variants": ["half-diminished"], "home": "shapes.html", "id": "shapes", "def": "A diminished triad with a minor seventh on top (B D F A), written ø7 or m7♭5."},
    {"term": "augmented", "variants": ["augmented"], "home": "shapes.html", "id": "shapes", "def": "A triad of two major thirds stacked (C E G♯)."},
    {"term": "suspended", "variants": ["suspended", "sus", "sus2", "sus4"], "home": "shapes.html", "id": "shapes", "def": "A chord whose third is replaced by the second or the fourth note above its root (Csus4 is C F G)."},
    {"term": "colour note", "variants": ["colour note", "colour notes", "ninth", "ninths", "eleventh", "elevenths", "thirteenth", "thirteenths", "9th", "11th", "13th"], "home": "shapes.html", "id": "shapes", "def": "A note added above a chord's seventh (a ninth, an eleventh or a thirteenth) to colour it."},
    {"term": "slash chord", "variants": ["slash chord", "slash chords"], "home": "shapes.html", "id": "bass", "def": "A chord written with its bass note after a slash, such as F/G: F major over a G in the bass."},
    {"term": "inversion", "variants": ["inversion", "inversions"], "home": "shapes.html", "id": "bass", "def": "A chord played with a note other than its root in the bass."},
    {"term": "voicing", "variants": ["voicing", "voicings"], "home": "shapes.html", "id": "bass", "def": "Which octave each note of a chord is played in, and which notes are doubled or left out."},
    {"term": "modulation", "variants": ["modulation", "modulations", "modulate", "modulates"], "home": "otherkeys.html", "id": "moving", "def": "Moving from one key to another inside a piece."},
    {"term": "transposition", "variants": ["transposition", "transpositions", "transpose", "transposed", "transposes", "transposing"], "home": "otherkeys.html", "id": "moving", "def": "Moving every note up or down by the same distance, which plays the same loop in another key."},
    {"term": "pentatonic", "variants": ["pentatonic"], "home": "otherkeys.html", "id": "pentatonic", "def": "A scale of five notes, such as C D E G A."},
    {"term": "twelve-bar blues", "variants": ["twelve-bar blues", "12-bar blues", "twelve-bar form", "twelve-bar forms"], "home": "blues.html", "id": "twelve-bars", "def": "A form of twelve bars on three dominant seventh chords, I7, IV7 and V7: four bars of I, two of IV, two of I, then V, IV and I."},
    {"term": "blues scale", "variants": ["blues scale", "blues scales", "major blues scale"], "home": "blues.html", "id": "blues-scale", "def": "A scale of six notes, 1 ♭3 4 ♯4 5 ♭7 (C E♭ F F♯ G B♭): the minor pentatonic with a passing note between 4 and 5."},
    {"term": "blue note", "variants": ["blue note", "blue notes"], "home": "blues.html", "id": "blue-notes", "def": "A note of the blues that clashes with the chord under it, mostly ♭3 against 3 or ♭7 against 7, often sung or bent between the two."},
    {"term": "guide tone", "variants": ["guide tone", "guide tones", "guide-tone", "guide-tone line", "guide-tone lines"], "home": "jazz.html", "id": "guide-tones", "def": "The third and the seventh of a chord, the two notes that say what kind of chord it is; from one seventh chord to the next they mostly stay or move a half step."},
    {"term": "tension", "variants": ["tension note", "tension notes", "tensions"], "home": "jazz.html", "id": "tensions", "def": "A note of the key added above a seventh chord for colour, named by its distance above the root: the 9th, the 11th or the 13th."},
    {"term": "avoid note", "variants": ["avoid note", "avoid notes"], "home": "jazz.html", "id": "tensions", "def": "A tension a half step above a note of the chord: held over the chord it rubs and pulls back down, like F over Cmaj7."},
    {"term": "cycle", "variants": ["cycle", "cycles"], "home": "chains.html", "id": "cycles", "def": "A chain of flips that comes back to the chord it started from."},
    {"term": "hexatonic", "variants": ["hexatonic"], "home": "chains.html", "id": "cycles", "def": "Of six notes: the cycle of P and L flips uses six notes only, two augmented triads."},
    {"term": "octatonic", "variants": ["octatonic"], "home": "chains.html", "id": "dim7", "def": "A scale of eight notes, half and whole steps in turn; the cycle of P and R flips stays inside one."},
    {"term": "Weitzmann region", "variants": ["Weitzmann region", "Weitzmann regions", "Weitzmann"], "home": "chains.html", "id": "hubs", "def": "The six chords around an augmented triad, each one half step from it in one note."},
    {"term": "torus", "variants": ["torus"], "home": "chains.html", "id": "torus", "def": "The surface of a ring: the grid of chords, whose opposite edges join, rolls up into one."},
    {"term": "mirror", "variants": ["mirror", "mirrors", "negative harmony"], "home": "chains.html", "id": "mirror", "def": "Every note turned upside down about a fixed point, which turns major chords into minor ones; songwriters call it negative harmony."},
    {"term": "Lean", "variants": ["Lean"], "home": "proofs.html", "def": "A programming language in which a computer checks mathematical proofs; the guides' rules are stated and proved in it."},
    {"term": "theorem", "variants": ["theorem", "theorems"], "home": "proofs.html", "def": "A statement proved true from definitions; here each one is checked by a computer."}];
  // The page's language and its scripts' words (scripts/i18n.mjs): t(english, vars) is the text to show
  const I18N = (typeof window !== "undefined" && window.GUIDE_I18N) || { lang: "en", base: "", dict: {} };
  function t(s, vars) {
    const out = Object.prototype.hasOwnProperty.call(I18N.dict, s) ? I18N.dict[s] : s;
    return vars ? out.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : out;
  }
  // Note names (see the head of this file): "letters" or "solfege"
  const NAMES_KEY = "hearsight.noteNames";
  let noteNames = I18N.lang === "fr" ? "solfege" : "letters";
  try { const kept = typeof localStorage !== "undefined" && localStorage.getItem(NAMES_KEY); if (kept === "letters" || kept === "solfege") noteNames = kept; } catch (e) { /* no storage */ }
  const DO = { C: "Do", D: "Ré", E: "Mi", F: "Fa", G: "Sol", A: "La", B: "Si" };
  // A note or chord name in letters: the letter, an accidental, a quality, numbers (alterations: ♭5, ♯11), nothing else
  const NAME = /(?<![\p{L}\p{N}'’#_-])([A-G])(?=[♯♭𝄪𝄫]?(?:maj|min|dim|aug|sus|add|m|M|ø|°|\+)?(?:\d+)?(?:[♯♭]\d+)*(?![\p{L}\p{N}'’_]))/gu;
  // On an English page "A chord" is the article, "A minor" a note; French has no article A (« à » takes its accent)
  const ARTICLE = I18N.lang === "en" ? /^A (?!(?:minor|major|flat|sharp|m)\b)\p{Ll}/u : /(?!)/;
  const solfege = (text) => text.replace(NAME, (m, l, at, all) => (l === "A" && ARTICLE.test(all.slice(at, at + 12)) ? m : DO[l]));
  // (.fig-n: a figure's number, "Figure B1", is no note)
  const SKIP = "script, style, code, textarea, input, details.src, cite, kbd, [data-letters], .lang-switch, .fig-n";
  function convert(node) {
    if (node.nodeType === 3) {
      const p = node.parentElement;
      if (p && p.closest && p.closest(SKIP)) return;
      const out = solfege(node.data);
      if (out !== node.data) node.data = out;
      return;
    }
    if (node.nodeType !== 1 && node.nodeType !== 11) return;
    if (node.nodeType === 1) {
      if (node.closest(SKIP)) return;
      for (const a of ["title", "aria-label"]) {
        const v = node.getAttribute(a);
        if (v) { const out = solfege(v); if (out !== v) node.setAttribute(a, out); }
      }
    }
    for (const k of node.childNodes) convert(k);
  }
  // Rewrites a root's names now and as it changes (Do Ré Mi chosen only)
  function watchNames(root) {
    if (noteNames !== "solfege" || !root || typeof MutationObserver === "undefined") return;
    convert(root);
    new MutationObserver((list) => {
      for (const m of list) {
        if (m.type === "characterData") convert(m.target);
        else if (m.type === "attributes") convert(m.target);
        else for (const n of m.addedNodes) convert(n);
      }
    }).observe(root, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["title", "aria-label"] });
  }
  // The bar's Names menu, after the key's
  function namesMenu() {
    const bar = document.querySelector(".guide-bar");
    if (!bar || bar.querySelector(".names-pick")) return;
    const span = document.createElement("span");
    span.className = "names-pick";
    span.setAttribute("data-letters", "");
    const label = document.createElement("label"), sel = document.createElement("select");
    label.htmlFor = sel.id = "note-names";
    label.textContent = t("Names");
    for (const [v, words] of [["letters", "C D E"], ["solfege", "Do Ré Mi"]]) sel.add(new Option(words, v, false, v === noteNames));
    sel.addEventListener("change", () => {
      try { localStorage.setItem(NAMES_KEY, sel.value); } catch (e) { /* no storage */ }
      location.reload();
    });
    span.append(label, sel);
    const key = bar.querySelector(".keypick");
    key ? key.after(span) : bar.prepend(span);
  }
  // The address `page#hash` goes on to (the search kept by the caller), or null when it stays
  function target(page, hash) {
    const here = MOVED[page];
    if (!here) return null;
    for (const to in here.ids) if (here.ids[to].includes(hash)) return to + (hash ? "#" + hash : "");
    return here.rest || null;
  }
  // The page open, as a file name: the site's address itself (the public site's index.html is Start) is start.html
  const here = () => {
    const p = decodeURIComponent(location.pathname.split("/").pop() || "");
    return p === "" || p === "index.html" ? "start.html" : p;
  };
  // A term's home as an address: its page, and its element's id when it has one
  const homeOf = (g) => g.home + (g.id ? "#" + g.id : "");
  // The chips: each a.term[data-term] gets its home as link and its definition as title; a tap opens a small note under
  // it (the definition and a link to its tab), a second tap on the chip follows its link, Escape or a tap elsewhere
  // closes the note. Without a script the chip is a plain link to its home.
  function chips() {
    const by = Object.fromEntries(GLOSSARY.map((g) => [g.term, g]));
    let pop = null, from = null;
    const close = () => {
      if (!pop) return;
      pop.remove();
      from.setAttribute("aria-expanded", "false");
      pop = from = null;
    };
    for (const a of document.querySelectorAll("a.term[data-term]")) {
      const g = by[a.dataset.term];
      if (!g) continue;
      a.href = homeOf(g);
      a.title = t(g.def);
      a.setAttribute("aria-expanded", "false");
      a.addEventListener("click", (e) => {
        if (from === a) return;
        e.preventDefault();
        close();
        pop = document.createElement("span");
        pop.className = "term-pop";
        pop.id = "term-pop";
        pop.setAttribute("role", "note");
        const def = document.createElement("span"), go = document.createElement("a");
        def.textContent = t(g.def);
        const tab = JOURNEY.find((t) => t[0] === g.home);
        go.href = homeOf(g);
        go.textContent = (g.home === here() ? t("Further down this page") : t("Its tab: {name}", { name: t(tab[1]) })) + " →";
        pop.append(def, " ", go);
        document.body.append(pop);
        const r = a.getBoundingClientRect(), w = pop.offsetWidth;
        pop.style.top = r.bottom + scrollY + 6 + "px";
        pop.style.left = Math.max(16, Math.min(r.left, document.documentElement.clientWidth - w - 16)) + scrollX + "px";
        a.setAttribute("aria-expanded", "true");
        a.setAttribute("aria-controls", "term-pop");
        from = a;
      });
    }
    document.addEventListener("click", (e) => { if (pop && !pop.contains(e.target) && !(from && from.contains(e.target))) close(); });
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape" || !pop) return;
      const back = from;
      close();
      back.focus();
    });
  }
  function goOn() {
    const to = target(decodeURIComponent(location.pathname.split("/").pop() || ""), decodeURIComponent(location.hash.slice(1)));
    if (!to) return;
    const [page, hash] = to.split("#");
    location.replace(page + location.search + (hash ? "#" + hash : ""));
  }
  // The tabs on the way up: once the top block (.guide-top) has scrolled out of view, scrolling up shows a copy of its
  // row of tabs fixed at the top (html.gt-peeking, guide.css; --gt-peek its height, for the sticky bar to sit under
  // it), scrolling down hides it, and it goes for good once the top block is back in view. The copy is inert while
  // hidden, so that the keyboard and screen readers meet one row of tabs
  function peek() {
    const top = document.querySelector(".guide-top"), row = top && top.querySelector(".guide-row nav.guides");
    if (!row) return;
    const box = document.createElement("div");
    box.className = "gt-peek";
    const copy = document.createElement("div");
    copy.className = "guide-row";
    copy.appendChild(row.cloneNode(true));
    box.appendChild(copy);
    box.inert = true;
    document.body.appendChild(box);
    const root = document.documentElement;
    let last = scrollY, shown = false;
    const show = (on) => {
      if (on === shown) return;
      shown = on;
      box.inert = !on;
      if (on) {
        root.style.setProperty("--gt-peek", box.offsetHeight + "px");
        const tab = box.querySelector("a[aria-current]"), nav = tab && tab.parentElement;
        if (nav && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = tab.offsetLeft - (nav.clientWidth - tab.offsetWidth) / 2;
      }
      root.classList.toggle("gt-peeking", on);
    };
    addEventListener("scroll", () => {
      const y = scrollY;
      if (top.getBoundingClientRect().bottom > 0) show(false);
      else if (y < last - 6) show(true);
      else if (y > last + 6) show(false);
      if (Math.abs(y - last) > 6) last = y;
    }, { passive: true });
  }
  if (typeof location !== "undefined" && typeof addEventListener === "function") {
    goOn();
    addEventListener("hashchange", goOn);
    addEventListener("DOMContentLoaded", () => {
      chips();
      namesMenu();
      watchNames(document.documentElement);
      const toc = document.querySelector("nav.toc > details");
      if (toc && matchMedia("(min-width: 1100px)").matches) toc.open = true;
      // the Docs menu names the page open beside its word ("Docs · Chords"), so that the row still says where the
      // reader is
      for (const docs of document.querySelectorAll("details.guide-docs")) {
        const on = docs.querySelector("a[aria-current]");
        if (on && !docs.querySelector(".gd-here")) {
          const here = document.createElement("span");
          here.className = "gd-here";
          here.textContent = on.textContent;
          docs.querySelector("summary").append(here);
        }
      }
      peek();
      // the menus (Docs, Tools) close at a click elsewhere or Escape, and one opening closes the other
      const menus = [...document.querySelectorAll("details.guide-tools, details.guide-docs")];
      document.addEventListener("click", (e) => { for (const m of menus) if (m.open && !m.contains(e.target)) m.open = false; });
      document.addEventListener("keydown", (e) => {
        const m = menus.find((x) => x.open);
        if (e.key === "Escape" && m) { m.open = false; m.querySelector("summary").focus(); }
      });
    });
  }
  return { JOURNEY, SKETCH, GAME, TONNETZ, DOCS, TOOLS, INTERNALS, SITE_REPO, ABOUT, MOVED, GLOSSARY, homeOf, target, t, lang: I18N.lang, base: I18N.base,
    get noteNames() { return noteNames; }, solfege, watchNames };
})();
