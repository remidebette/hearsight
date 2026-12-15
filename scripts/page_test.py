"""Check the live page's own music code against the Python, outside the browser.

The page (hearsight/webui/index.html) draws the Exquis pads, the chord triangles and the key's chords, names
the chords with Roman numerals and lights the keyboard, in its own JavaScript; the pads are its instrument
panel's (<instrument-panel>, hearsight/webui/instrument_panel.js, and its host panel_host.js): the on-screen Exquis,
the element <exquis-view> (exquis_view.js) whose drawing is exquis_pads.js, and the link to the physical one,
exquis_link.js, the only code that talks to the keyboard.
scripts/page_test.js loads the drawing as a module on a stand-in root, pulls the page's sections out by their comment
lines (or takes a file whole) and runs them in Node with stubs; this script sends it the keys as the server sends them (each scale of hearsight/scales.py on each tonic, spelled by scales.spell as
harmony.KeyTracker does) and checks what comes back, one line per part:

  numerals     every chord the page lists for a key (keyTriads), on all 12 tonics of every scale the server
               can choose (scales.SCALES, 27: the 7 modes, harmonic and melodic minor, the other seven-note
               scales, the minor scales with a raised 7th added, pentatonic, blues and symmetric ones), as it is
               shown (scales.shown: a minor key's family as the natural minor, its leading tone and raised 6th
               added): its numeral (degreeNumeral) against theory.numeral, case and °/+ included; the chords
               listed for a seven-note scale against the scale's own (modes.chords_on for a mode, the triads
               stacked on its steps for the others), and for a minor key's family exactly a minor key's nine
               with its leading tone added (modes.key_chords: E and G♯° in A minor, no C+), the mode's seven
               without; on C, the chords listed for the blues, major blues and whole-tone scales (OTHER_SIZES);
               for every key the list itself against modes.key_triads (theory.scale_triads, and the V and vii°
               with the leading tone added: the same chords, none twice, the base rule and the copies a
               symmetric scale's moves make), also on 310
               made-up scales of 2 to 11 notes (MADE_UP_COUNT seeded sets and SYMMETRIC_SETS). Both count a
               note of a seven-note scale by its step from the tonic (not by the letters of the names the
               server sends, which write B♯ as C), every other note by its semitones, the flat 5th of a scale
               holding the 4th as a 5th (theory.degree_in): any difference fails, on scales of every size
  degrees      each of the 12 notes in every key, and on the made-up scales: the page's degree (degreeName) and
               numeral (degreeNumeral) against theory.degree and theory.numeral, and the degree shown under
               each pad's name
  pads         each layout of the page (PAD_LAYOUTS) with pad 0 on C1, C2, F2, C3 and C4, at the four
               rotations: the note on every one of the 61 pads, where the player sees it (padNotes) and where
               it is drawn (drawExquis, turned), against pads.py: the device's pads (WINDOW), the setting
               kept for the layout (SETTINGS), how the device is held (held) and each pad's note (device_pitch)
  triangles    every copy of each key's chords that the page finds (keyChords), on both layouts: exactly the
               pads pads.shape gives from every pad of the root, each copy once, root position close voicing
               (root, +3 or +4, +7; the lines +3 +6, +4 +8). On the Tonnetz layout every three touching pads
               that make a major or minor triad are found (90 such triangles on the 61 pads); on the Exquis
               layout no three touching pads make one. Each of the 24 chords' own triangle with no key
               (chordTriangles) is one of its copies
  compaction   on the Tonnetz layout, each key with pad 0 on its tonic (the live page's placement) and on C2 (a
               study page may put any note there), with nothing played (no chord, then each of its major and
               minor chords as the chord), and with each played on its lowest and on its highest copy: every
               chord of the key drawn once; with nothing played, the same home arrangement each time, the
               chord on its copy there; the roots in one 12-semitone window that holds the reference root
               (the tonic chord's at home, else the chord played), but a chord with no copy in that window
               (cut off by the pads' edge), drawn on the copy nearest it; the span of the chords drawn at
               most SPAN_LIMITS
  sequence     C F G Am Dm G C in C major, pad 0 on C2, nothing played: C back on the same pad, G too, and
               each chord kept in place when redrawn
  untouched    with the triangles off, the drawing holds none of the triangles' shapes and labels (each layout,
               rotation, labels, key and chord); with them on, the same as off once the triangles' own shapes and
               labels are removed; switched off after a run with them on, as if never on
  lights       "light my Exquis" (the panel's switch, its link, the page's notes sounding handed to it on a
               timer) with a fake MIDI output: all notes off at start (and when switched on or plugged back
               in, then the notes sounding), only the changes sent, Note Off when a note ends, every note off
               when switched off, a chord pointed at lit on every note of it instead of the notes sounding,
               the reviewed time's notes, the notes lit at a page's close turned off, nothing sent while
               unplugged, a failing output; every message Note On 0x90 or Note Off 0x80, channel 1
  keysync      "key on my Exquis" beside the lights, the page's keys handed to the panel, on a fake Web MIDI access (an output that records, an input that
               answers as the device does) and a fake timer: switched on, Developer Mode on the other buttons only
               (mask 20) and the device's root, scale number and degrees asked for (06 07 08), the page's key sent
               once all three answered (or after the 1 s wait when none does); for each key shown, the root (06)
               and the 12 degrees from the tonic (08) only where they differ from what was last sent (a repeat,
               a relative minor, a mode moved to another tonic, another scale on the same tonic, scales of 6 and
               7 notes; a minor key with its leading tone added sends its seven, as the one chosen without it),
               the degrees against device_degrees and four written out by hand; "listening…" sends
               nothing; the device's keep-alive, button presses, answers of the wrong size and values reported
               later ignored; its Refresh (03) answered with the mask and the key; switched off or the page closed,
               what answered put back (06 07 08 in that order) then mask 00, mask 00 alone when nothing answered;
               off, nothing sent; entered again when back from the browser's cache and when plugged back in; a
               failing output; SysEx asked for once ({sysex: true}) and the lights' own access left without it,
               with their handler; opened with the switch left on, back on at once; the keyboard's notes (Snapshot,
               09) asked for on entering and on each Refresh
  padsync      the on-screen Exquis following the keyboard's note layout: the key sync above answered with Snapshots
               made here from the device's settings (pads.SETTINGS: the device's own Exquis layout from D♯1, the tilted
               Tonnetz from D2 and D♯1, an octave up and down, another header and colours), handed to the view's
               followDevice: the page's layout that is the setting's (pads.SETTINGS, kept) taken with pad 0's note and
               the bottom row of 6, following the song off, every pad's note the keyboard's (padNotes), the rotation
               the user's; drawn again only when a setting changes; a layout the page doesn't draw (the chromatic
               setting, the Tonnetz held straight, a drum layout) leaves the user's settings, its steps said under the
               buttons; answers of the wrong size or not 7-bit ignored; asked again every 2 s once it has answered,
               not before nor while off; switched off or unplugged, the user's settings back
  keyread     "key from my Exquis": the keyboard's own key read: switched on, the mask, the root
               and degrees asked for (06, 08) and the pads (09); the key from the pads' colours (the app's, A minor,
               over the keyboard's stored D Phrygian), at any brightness (D Dorian dimmed), a note lit green or a pad pressed kept from
               the key read before on that tonic (left out with none), a made-up scale named by its degrees; the
               display off or two tonics keep the last; the poll and Refresh ask again; the Gets alone after the 1 s
               wait; its Settings or Sound menu open (Refresh 00, 01): the menu's zone taken (04, 05), nothing
               asked, its changes (06, 07) kept and no Snapshot read; closed (Refresh 7F): the other buttons taken
               back, the key sent with those changes (the root, the scale's number, else the degrees read before)
               and asked again; the page's key never sent; turned to page → Exquis and back, off (mask 00 alone), unplugged;
               the view showing the keyboard's key ("key from your Exquis: …") and the page's again after; opened
               with it left on, and with the old stored true (page → Exquis)
  handover    two pages with the panel on one keyboard, a stand-in BroadcastChannel between them: "key on my Exquis"
               on page A, then "key from my Exquis" on page B: B enters at once, A, told, steps aside without a
               word to the keyboard (its switches off, a note under its buttons, its store left), handing over the
               keyboard's own key it kept, which B puts back and reads; the keyboard's menu closed: A silent; A on
               again: B steps aside; B on page → Exquis: A steps aside again, and B switched off puts back the
               keyboard's own key A had kept, not A's key it found there
  devices     the "Keyboard" chooser of More settings with both switches, on a fake Web MIDI holding two Exquis, a
               synth listed first and an Exquis under another name: the list (automatic, the outputs connected,
               those not named Exquis marked; before any access a note; a choice kept from an earlier visit listed,
               marked while not connected, and nothing else used meanwhile); automatic on the first output named
               Exquis, the other one named in the tooltips; a name chosen used by both switches and kept; the key's
               input of the output's name, else the single input named Exquis, else none; a choice while both are
               on clearing the old output's lights and putting its own key back (06 07 08, mask 00) before the new
               one starts; the warning for a device not named Exquis (the select's and both switches' tooltips);
               "No Exquis among: ..." when none is named Exquis. None: chosen while both are on, the lights put
               out and the keyboard's own key put back, then nothing sent (notes, a key, the Snapshot's timer)
               and the switches greyed out with their reason, until automatic starts both again; kept from an
               earlier visit with both switches left on, MIDI never asked for and nothing sent until another
               choice. The page itself holds no device code (no Developer Mode SysEx, no lights relay)
  youtube      a study page's YouTube video: the video id read from each kind of link (watch, youtu.be, music,
               embed, shorts, a bare id) and none from others; the offset a tap on a beat 1 gives (the nearest
               bar start put there), taps averaged when they agree and started afresh when one is a beat off,
               the chords moved by a bar; the player adapter (YouTubeAudio) on a fake YT.Player and clock:
               nothing started before Play (seeks before the first play kept for it, as seekTo on a cued video
               would play it), the time never going back while playing and within YT_STEADY of the video's
               (reports every 250 ms) or YT_NOISY (reports ±40 ms off, at 0.5x), a seek taken at once while
               the player still reports the old time, at most 0.5 s past the last report in a stall, seeks under
               50 ms not sent, the paused time as reported, and the player's own play and pause told from the
               page's
  falling      the keyboard strip and the roll's falling view: each key's place and width (keyX, keyWidth) on a
               strip of 52 white keys against the piano's (white keys side by side, a 1 px gap after each, the
               black keys 0.62 of a white key wide, centred 0.01 of a key left of the line between their white
               neighbours), and the keys drawKeyboard draws (the same places, in pitch order); the key found at
               each key's middle (pitchAtX); on the road (roadOf), the hit line (0 s ahead) on the canvas's bottom
               edge at scale 1 with every key on its own x, farther times higher and smaller, each second nearer
               taller than the one behind it, the farthest time shown at the top edge and the vanishing point
               above the canvas (never reached), and the time read back from each height
  popout       the chord panel's pop-out window (Document Picture-in-Picture) on a fake DOM: the button hidden without
               the API; with a fake one, a double click opens one window, at the panel's width (320-480 px) by 300 px
               the first time and at the size left after; the window's own copy of the panel (nothing moved
               between the documents) with the page's styles, its theme and a key and tempo line that follow the
               page's, the page's panel hidden behind a note; the page's changes through $ carried over to the copy
               (an element's content, a text node, its attributes), the copy's last chords clicked and pointed at
               handled by the page's handlers; a second click, or the window's own close, takes the copy away,
               shows the page's panel again and stops watching the page
  sound        the notes' player the page and the guides share (hearsight/webui/sound.js), on stand-ins
               (scripts/sound_world.js: Web Audio, an offline context that decodes, the Cache API, fetch, the cut
               files beside a page): a soundfont file read (each note's mp3 under its MIDI number) against
               scripts/guide_sounds.py's reading, a file that is not one refused; an instrument fetched once and
               kept (a second player finds it, with no Cache API each fetches); the cut file beside the page tried
               first, the site when it is missing, never without `beside`; no audio context before start(), the
               chain (compressor, the volume squared, the limiter, the trim); a note of an instrument downloading
               silent, one decoding played late (unless stop() came), one decoded at once (ahead 0) with its level
               and fade, one outside the range, undecodable or of a failed instrument on the synth (its voice, the
               guides' too, 20 ms ahead), one given ahead of its time (at its time; decoded after it, shorter),
               retry(); stop() fading every note; the volume; the MIDI output (a
               program change per channel and program, the channel's volume, Note On, a timed Note Off, All Notes
               Off on stop and on another output, a failing one). The page's own "the notes' sound" section on it:
               its synth, its instruments silent while loading then sampled at the audio clock's time (no delay
               added), a family whose instrument fails on the synth with the status line saying so, the MIDI output
               getting the family's channel and program and no audio; the replay's queue (the notes up to 1.5 s
               ahead of the cursor, each at its time, never twice, from the cursor after a silence, a jump skipped,
               at speed 2, not past the end; the MIDI output's notes at their time only), and its steps run by a
               worker's timer alone, as in a hidden tab (the cursor moved, the notes queued; another speed starts
               over), the page's own timer where there is no Worker

Measured, compaction: the pitch span of the key's chords drawn, from the lowest note to the
highest, as triangles / with the lines of the diminished and augmented chords:

  pad 0 on the tonic, nothing played   21 / 27   (C major 17 / 20: vii° 3 semitones below the others' octave
                                                  of roots; C minor 17 / 27: ii° 10 above it; C Mixolydian
                                                  21 / 21: ii 4 above it)
  pad 0 on the tonic, a chord played   27 / 34   (31 before the half-whole diminished scales came
                                                  to list all 16 of their triads: 34 with a chord played on them)
  pad 0 on C2, nothing played          27 / 31   (G♯ Locrian dominant, a chord cut off by the edge)
  pad 0 on C2, a chord played          27 / 34

All within an octave of roots but the chords cut off by the edge: with pad 0 on the tonic and nothing played,
the major keys' vii°, the minor keys' ii° and the Mixolydian keys' ii are outside the octave (the 61 pads hold
a piece of the Tonnetz, and a chord has a copy only where its three pads are all on it); with a chord played
near the top or the bottom of the pads, many more. The spans above are the limits (SPAN_LIMITS).

Limits: the pads with five pads in the bottom row (layout.bottom 5) are not checked (pads.py does not model
them). The pads section runs with stubs for the DOM, the stored settings and the played notes (the fills and
the hands are not drawn); the lights and the key on the device with a fake Web MIDI access and timer (what the
device does with the messages was measured on it, PLAN.md section D, not here).

Node is needed (it is not a Python package): without it the script says so and passes, as spec_test.py
does without Lean. About 5 s; no browser, no audio, no network.

Usage:
  uv run scripts/page_test.py [-v] [--page out/index_try.html] [--view out/webui_try/exquis_pads.js]
      -v: every disagreement and exception, not only the first few
      --page, --view: check another copy of the page or of the view's drawing (a change being tried; the drawing's
      copy beside theory.js and util.js, which it imports)
      exit code: the number of parts that fail
"""

import argparse
import base64
import json
import math
import random
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import guide_sounds  # noqa: E402
import search_memo  # noqa: E402
search_memo.keep()
from hearsight import modes, pads, scales, theory  # noqa: E402
from hearsight.harmony import FLAT_MAJOR, TONALITY_NAMES  # noqa: E402
from hearsight.pitch import (FLAT_NAMES, LETTERS, MINOR_THIRD, SHARP_NAMES, TRIAD_QUALITY,  # noqa: E402
                            Interval, PitchClass, between, is_minor, pc, up, upward)

PAGE = ROOT / "hearsight" / "webui" / "index.html"
VIEW = ROOT / "hearsight" / "webui" / "exquis_pads.js"
HOST = ROOT / "hearsight" / "webui" / "panel_host.js"   # it imports the link, exquis_link.js, beside it
SOUND = ROOT / "hearsight" / "webui" / "sound.js"
LOADER = ROOT / "scripts" / "page_test.js"
# The page's chord kinds, as pitch.Kind (and the quality theory.numeral reads)
KIND = {"major": "maj", "minor": "min", "dim": "dim", "aug": "aug"}
# A triad's third and fifth above its root, by the page's kind (12 notes to the octave, as pitch.CHORDS)
THIRDS = {"major": (4, 7), "minor": (3, 7), "dim": (3, 6), "aug": (4, 8)}
BASES = [24, 36, 41, 48, 60]           # bottom-left notes tried for the pads (C1, C2, F2, C3, C4)
ROTATIONS = [0, 90, 180, 270]
# The widest the key's chords drawn may span, in semitones from their lowest note to their highest: (triangles, with
# the lines of the diminished and augmented chords), by where pad 0 is and whether a chord is played. The values
# measured (module docstring); a chord cut off by the pads' edge is drawn outside the octave and
# widens them
SPAN_LIMITS = {("tonic", False): (21, 27), ("tonic", True): (27, 34), ("C2", False): (27, 31), ("C2", True): (27, 34)}
# The chords the page lists for scales that are not of seven notes, on C, by their numerals: those whose 3rd and
# 5th are two and four degrees up, the degrees being the plain ones but for a flat 5th (two notes may share one: E♭
# and E in major blues, so C and Cm are both listed), and their copies moved by a distance that moves the scale
# onto itself. Blues, its G♭ a flat 5th (♭5), lists the four triads it holds; the whole-tone scale its six
# augmented triads, where the degrees alone find the two on ♭VI and ♭VII (G♯ C E and A♯ D F♯)
OTHER_SIZES = {"blues": ["i", "i°", "♭III", "♭iii"], "major blues": ["I", "i", "vi", "vi°"],
               "whole tone": ["I+", "II+", "III+", "♯IV+", "♭VI+", "♭VII+"]}
# Made-up scales of other sizes for the comparison with theory.scale_triads: seeded sets of 3 to 11 notes holding
# the tonic, on a tonic cycling through the 12, and the symmetric sets (each a set fixed by a move)
MADE_UP_SEED, MADE_UP_COUNT = 0, 300
SYMMETRIC_SETS = [[0, 6], [0, 4, 8], [0, 3, 6, 9], [0, 1, 6, 7], [0, 2, 6, 8], [0, 3, 4, 7, 8, 11],
                  [0, 1, 4, 5, 8, 9], [0, 2, 3, 4, 6, 7, 8, 10, 11], [0, 1, 2, 6, 7, 8], [0, 1, 3, 4, 6, 7, 9, 10]]


def key_of(tonic, name):
    """The "key" event's fields for scale `name` chosen on `tonic`, the key minor when the scale has a minor 3rd
    only, shown (scales.shown: a minor key's family as the natural minor's seven, its other notes added) and
    spelled as harmony.KeyTracker shows and spells it."""
    notes = scales.pcs(PitchClass(tonic), name)
    intervals = scales.SCALES[name][0]
    minor = is_minor(intervals)
    prefer = up(PitchClass(tonic), MINOR_THIRD) if minor else PitchClass(tonic)
    parent = scales.diatonic_parent(notes, prefer=prefer)
    names = scales.spell(notes, parent in FLAT_MAJOR, SHARP_NAMES, FLAT_NAMES, PitchClass(tonic), parent)
    scale, added = scales.shown(PitchClass(tonic), name, minor)
    return {"tonic": tonic, "scale": scale, "added": [[p, role] for p, role in added],
            "leans": scales.leans(PitchClass(tonic), added),
            "altered": scales.altered(PitchClass(tonic), name) if scale == notes else [], "names": names,
            "key": f"{names[tonic]} {TONALITY_NAMES.get(name, name)}", "id": f"{names[tonic]} {name}",
            "scale_name": name}


def made_up_keys():
    """Keys on made-up scales (MADE_UP_COUNT seeded sets, then SYMMETRIC_SETS), named with sharps: for the page's
    list of chords and its degrees against the Python on sets the server never sends."""
    rng = random.Random(MADE_UP_SEED)
    sets = [sorted({0, *rng.sample(range(1, 12), rng.randint(2, 10))}) for _ in range(MADE_UP_COUNT)] + SYMMETRIC_SETS
    keys = []
    for i, s in enumerate(sets):
        tonic = PitchClass(i % 12)
        notes = sorted(up(tonic, Interval(x)) for x in s)
        keys.append({"tonic": tonic, "scale": notes, "altered": [], "names": SHARP_NAMES,
                     "key": f"{SHARP_NAMES[tonic]} made-up", "id": f"{SHARP_NAMES[tonic]} {{{','.join(map(str, s))}}}",
                     "scale_name": None})
    return keys


def scale_chords(tonic, name):
    """The chords of a seven-note scale on `tonic` as {(root, page kind)}: modes.chords_on for a mode, else the
    triad on each step from the notes two and four steps up (those that are major, minor, diminished or
    augmented); None for a scale of another size."""
    if name is None:
        return None
    if name in scales.BRIGHTNESS:
        return {(root, k) for root, kind in modes.chords_on(PitchClass(tonic), name)
                for k in KIND if KIND[k] == kind}
    at = upward(set(scales.pcs(PitchClass(tonic), name)), PitchClass(tonic))
    if len(at) != scales.SIZE:
        return None
    by_thirds = {v: k for k, v in THIRDS.items()}
    step = lambda i, n: at[(i + n) % scales.SIZE]  # noqa: E731  (the note n scale steps above step i)
    found = {(at[i], by_thirds.get((between(at[i], step(i, 2)), between(at[i], step(i, 4)))))
             for i in range(scales.SIZE)}
    return {(r, k) for r, k in found if k}


def run_node(node, page, view, request):
    host, sound = view.with_name("panel_host.js"), view.with_name("sound.js")
    if not host.exists():   # a copy of the drawing tried elsewhere: the repository's host, link and player
        host, sound = HOST, SOUND
    done = subprocess.run([node, str(LOADER), str(page), str(view), str(host), str(sound)], input=json.dumps(request),
                          capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if done.returncode:
        print(done.stderr)
        sys.exit(f"page_test.js failed (code {done.returncode})")
    return json.loads(done.stdout)


def report(name, ok, total, extra="", problems=(), verbose=False):
    print(f"{name:<11} {ok}/{total} as expected{extra}")
    for p in list(problems)[: None if verbose else 6]:
        print(f"    {p}")
    if not verbose and len(problems) > 6:
        print(f"    ... {len(problems) - 6} more (-v)")
    return ok == total


# ---------- 1. numerals ----------
def letters_per_step(k):
    """Whether the key's names write its scale on seven different letters, one per step: scales.spell falls back
    to another name where C♭, F♭, E♯, B♯ or a double accidental would be needed (B for the C♭ of G♭ major). The
    page reads degrees by scale steps, so it must agree on both; the count shows that both kinds are tested (the
    page once read letters and listed wrong chords on the others)."""
    return len(k["scale"]) == len(LETTERS) and len({k["names"][p][0] for p in k["scale"]}) == len(LETTERS)


def chord_name(k, root, kind):
    return k["names"][root] + {"major": "", "minor": "m", "dim": "dim", "aug": "aug"}[kind]


def check_numerals(keys, answer, verbose):
    ok = total = 0
    problems = []
    for k, got in zip(keys, answer):
        tonic, scale = k["tonic"], k["scale"]
        spelled = "" if letters_per_step(k) else f"  [spelled {' '.join(k['names'][p] for p in upward(scale, tonic))}]"
        for t in got["triads"]:
            total += 1
            want = theory.numeral(PitchClass(t["root"]), TRIAD_QUALITY[KIND[t["kind"]]], PitchClass(tonic), scale)
            if want == t["numeral"]:
                ok += 1
            else:
                problems.append(f"{k['id']}: {t['name']} page {t['numeral']}, Python {want}{spelled}")
        # the list itself against modes.key_triads (theory.scale_triads, and the V and vii° when the leading tone is
        # added beside the scale): the same chords, none twice
        total += 1
        page = [(t["root"], KIND[t["kind"]]) for t in got["triads"]]
        python = modes.key_triads(PitchClass(tonic), scale, [p for p, _ in k.get("added", [])])
        if sorted(page) == sorted(python) and len(set(page)) == len(page):
            ok += 1
        else:
            name = lambda c: k["names"][c[0]] + {"maj": "", "min": "m", "dim": "dim", "aug": "aug"}[c[1]]  # noqa: E731
            problems.append(f"{k['id']}: page lists {', '.join(map(name, page)) or 'nothing'}; "
                            f"Python {', '.join(map(name, python)) or 'nothing'}")
        # scales of other sizes: the chords listed on C, by numeral
        if tonic == 0 and k["scale_name"] in OTHER_SIZES:
            total += 1
            listed = sorted(t["numeral"] for t in got["triads"])
            if listed == sorted(OTHER_SIZES[k["scale_name"]]):
                ok += 1
            else:
                problems.append(f"{k['id']}: chords listed {listed}, expected {sorted(OTHER_SIZES[k['scale_name']])}")
        # the chords listed: a seven-note scale's own; for a minor key's family (shown as the natural minor), exactly
        # a minor key's nine with the leading tone added (modes.key_chords: E and G♯° in A minor, no C+), the minor
        # mode's seven without
        have = {(t["root"], t["kind"]) for t in got["triads"]}
        expected = scale_chords(tonic, k["scale_name"])
        if k["scale_name"] in scales.MINOR_FAMILY:
            ours = modes.key_chords(True) if k["added"] else modes.chords(scales.MINOR)
            expected = {(up(PitchClass(tonic), d), page_kind) for d, kind in ours for page_kind in KIND if KIND[page_kind] == kind}
        if expected is not None:
            total += 1
            if have == expected and len(got["triads"]) == len(have):
                ok += 1
            else:
                lacks = sorted(chord_name(k, *c) for c in expected - have)
                adds = sorted(chord_name(k, *c) for c in have - expected)
                problems.append(f"{k['id']}: chords listed lack {', '.join(lacks) or 'none'}"
                                f"{', add ' + ', '.join(adds) if adds else ''}{spelled}")
    made_up = sum(k["scale_name"] is None for k in keys)
    extra = (f" ({len(keys) - made_up} keys and {made_up} on made-up scales, "
             f"{sum(letters_per_step(k) for k in keys)} spelled one letter per step)")
    return report("numerals", ok, total, extra, problems, verbose)


def check_degrees(keys, answer, verbose):
    """Each of the 12 notes in each key: the page's degree (degreeName) against theory.degree and its numeral's
    degree (degreeNumeral) against theory.numeral of a major chord; the pads' degree labels, by the name above
    them, against theory.degree, every note of the 12 being on the pads; each pad's class (tonic, scale, altered,
    added beside the scale, plain) and the legend's "added G♯ (leading tone, as in harmonic minor)" (scales.added_words
    with the form they lean towards)."""
    ok = total = 0
    problems = []
    for k, got in zip(keys, answer):
        tonic, scale = PitchClass(k["tonic"]), k["scale"]
        total += 1
        want = [theory.degree(pc(p), tonic, scale) for p in range(12)]
        want_n = [theory.numeral(pc(p), "", tonic, scale) for p in range(12)]
        by_name = {k["names"][p]: p for p in range(12)}
        pads_ = {by_name[n]: d for n, d in got["pads"]}
        errs = [f"{k['names'][p]} page {a}/{b}, Python {c}/{d}"
                for p, (a, b, c, d) in enumerate(zip(got["names"], got["numerals"], want, want_n)) if (a, b) != (c, d)]
        errs += [f"pad {k['names'][p]} shows {d}, Python {want[p]}" for p, d in sorted(pads_.items()) if d != want[p]]
        if len(pads_) != 12:
            errs.append(f"degrees shown on {len(pads_)} of the 12 notes")
        # each pad drawn as what its note is: the tonic, a scale note (altered or not), a note added beside the scale
        # (a plain pad, marked), or a plain pad; the legend names the altered and the added notes
        added = {p: role for p, role in k.get("added", [])}
        for p in range(12):
            cls = set(got["classes"].get(str(p), "").split())
            want_cls = {"pad"} | ({"scale"} if p in scale else set()) | ({"altered"} if p in k["altered"] else set()) \
                | ({"added"} if p in added else set()) | ({"tonic"} if p == tonic else set())
            if cls != want_cls:
                errs.append(f"pad {k['names'][p]} drawn {' '.join(sorted(cls))}, expected {' '.join(sorted(want_cls))}")
        words = scales.added_words([(PitchClass(p), role) for p, role in k.get("added", [])], k.get("leans"))
        legend = (f"added <i>{' '.join(k['names'][p] for p in added)}</i> ({words})", bool(added))
        if added and (got["added"]["text"], got["added"]["shown"]) != legend or not added and got["added"]["shown"]:
            errs.append(f"legend {got['added']}, expected {legend}")
        if errs:
            problems.append(f"{k['id']}: {'; '.join(errs[:4])}")
        else:
            ok += 1
    changed = sum(theory.degree(pc(p), PitchClass(k["tonic"]), k["scale"]) != theory.degree(pc(p), PitchClass(k["tonic"]))
                  for k in keys for p in k["scale"])
    marked = sum(bool(k.get("added")) for k in keys)
    return report("degrees", ok, total, f" (12 notes and the pads in each; {changed} notes named by their step "
                  f"otherwise than by their semitones; {marked} keys with notes added beside the scale, their pads "
                  "and legend)", problems, verbose)


# ---------- 2. pads ----------
def note_name(n):
    """A MIDI note's name: 60 is C4 (MIDI's octaves of 12 notes)."""
    return f"{SHARP_NAMES[pc(n)]}{n // 12 - 1}"


def check_pads(answer, verbose):
    half, row = answer["HALF"], answer["ROW"]
    ok = total = 0
    problems = []
    layouts = answer["layouts"]
    for run in answer["runs"]:
        kept = [s for s in pads.SETTINGS.values() if s.layout == run["layout"] and s.kept]
        total += 1
        if len(kept) != 1 or len(run["pads"]) != len(pads.WINDOW) or run["drawn"] != len(pads.WINDOW):
            problems.append(f"{run['layout']}: {len(kept)} kept settings, {len(run['pads'])} pads, "
                            f"{run['drawn']} drawn")
            continue
        setting, base, rot = kept[0], run["base"], math.radians(run["rotation"])
        p0 = run["pads"][0]
        bad = []
        for i, (device_pad, p) in enumerate(zip(pads.WINDOW, run["pads"])):
            a, b = pads.held(device_pad, setting.turns)
            note = base + pads.device_pitch(setting.steps, device_pad)
            # seen: (a, b) is a - b half pads right and a + b rows up of pad 0; the player's layout has the same note
            dx, dr = (a - b) * half, -(a + b) * row
            sx, sy = dx * math.cos(rot) - dr * math.sin(rot), dx * math.sin(rot) + dr * math.cos(rot)
            if (p["id"] != i or p["note"] != note or base + pads.pitch(run["layout"], (a, b)) != note
                    or (p["x"], p["r"]) != (a - b, a + b) or p["title"] != note_name(note)
                    or abs(p["sx"] - p0["sx"] - sx) > 0.2 or abs(p["sy"] - p0["sy"] - sy) > 0.2):
                bad.append(f"pad {i}: page {note_name(p['note'])} at ({p['x']}, {p['r']}), Python {note_name(note)} at "
                           f"({a - b}, {a + b})")
        if bad:
            problems.append(f"{run['layout']} base {note_name(base)} rotation {run['rotation']}: " + "; ".join(bad[:3]))
        else:
            ok += 1
    extra = (f" ({', '.join(layouts)}; bottom-left {', '.join(map(note_name, BASES))}; rotations "
             f"{', '.join(map(str, ROTATIONS))}; 61 pads each)")
    return report("pads", ok, total, extra, problems, verbose)


# ---------- 3. triangles ----------
def seen(pad):
    """A pad (a, b) of pads.py as the page has it: a - b half pads right and a + b rows up."""
    a, b = pad
    return a - b, a + b


TOUCHING = {seen(n) for n in pads.NEIGHBOURS}


def all_touch(layout, quality):
    """Whether the three pads of a chord's shape (pads.shape) touch each other."""
    _, (x1, r1), (x2, r2) = map(seen, pads.shape(layout, quality))
    return {(x1, r1), (x2, r2), (x2 - x1, r2 - r1)} <= TOUCHING


def copies_of(at, root, shape):
    """Every copy of a chord on the pads: the shape from each pad of its root, where all its pads are there."""
    found = set()
    for (x, r), p in at.items():
        vs = [at.get((x + dx, r + dr)) for dx, dr in shape]
        if pc(p["note"]) == root and all(vs):
            found.add(tuple(v["id"] for v in vs))
    return found


def check_triangles(keys, chords, answer, verbose):
    """`chords`: the page's chords of each key ({id: {(root, kind)}}, keyTriads), whose copies are looked for
    (whether they are the key's right chords is the numerals part's)."""
    ok = total = 0
    problems = []
    touching_triads = {}
    for run in answer:
        lay, where = run["layout"], f"{run['layout']} pad 0 {note_name(run['base'])}"
        at = {(p["x"], p["r"]): p for p in run["pads"]}
        note = {p["id"]: p["note"] for p in run["pads"]}
        shape = {k: [seen(ab) for ab in pads.shape(lay, TRIAD_QUALITY[KIND[k]])] for k in THIRDS}
        # three pads touching each other: from each pad, the triangle pointing up and the one pointing down
        small = set()
        for (x, r) in at:
            for third in ((x + 1, r + 1), (x + 1, r - 1)):
                if (x + 2, r) in at and third in at:
                    small.add(frozenset(at[q]["id"] for q in ((x, r), (x + 2, r), third)))
        triads = set()
        for tri in small:
            lo, mid, hi = sorted(note[i] for i in tri)
            if (mid - lo, hi - lo) in (THIRDS["major"], THIRDS["minor"]):
                triads.add(tri)
        touching_triads[lay] = len(triads)
        by_key = {}
        for c in run["copies"]:
            by_key.setdefault(c["key"], []).append((c["root"], c["kind"], tuple(c["ids"])))
        found = set()
        for k in keys:
            total += 1
            have = by_key.get(k["id"], [])
            want = {(root, kind, ids) for root, kind in chords[k["id"]] for ids in copies_of(at, root, shape[kind])}
            voiced = all(tuple(note[i] - note[ids[0]] for i in ids[1:]) == THIRDS[kind] for _, kind, ids in have)
            if set(have) == want and len(have) == len(want) and voiced:
                ok += 1
            else:
                problems.append(f"{where}, {k['id']}: {len(have)} copies found, {len(set(have) - want)} not expected, "
                                f"{len(want - set(have))} missed, root position close voicing: {voiced}")
            found |= {frozenset(ids) for _, kind, ids in have if kind in ("major", "minor")}
        # the Tonnetz: every three touching pads that make a triad are found, and every triangle found is such;
        # the Exquis: no three touching pads make one, and no triangle found touches
        total += 1
        tonnetz = all(all_touch(lay, q) for q in ("", "m"))
        if (triads and found == triads) if tonnetz else (not triads and not found & small):
            ok += 1
        else:
            problems.append(f"{where}: {len(triads)} touching triads, {len(found)} triangles found, "
                            f"{len(found & triads)} of them touching triads")
        for own in run["own"]:   # each chord's own triangle with no key: one of its copies
            total += 1
            if own["ids"] and tuple(own["ids"]) in copies_of(at, own["root"], shape[own["kind"]]):
                ok += 1
            else:
                problems.append(f"{where}: {SHARP_NAMES[own['root']]} {own['kind']} drawn on pads {own['ids']}")
    extra = f" (touching pads that make a triad: {', '.join(f'{k} {v}' for k, v in touching_triads.items())})"
    return report("triangles", ok, total, extra, problems, verbose)


# ---------- 4. compaction ----------
def outside_window(lo, roots, copies):
    """The chords whose root is outside the window of 12 semitones from `lo`, when each has no copy inside it
    and is drawn on a copy nearest it; None when one of them has a copy inside or is drawn further."""
    def off(r):
        return max(lo - r, r - (lo + 11), 0)
    out = []
    for name, root in roots.items():
        if not off(root):
            continue
        if any(not off(r) for r in copies[name]) or off(root) != min(map(off, copies[name])):
            return None
        out.append(name)
    return out


def chords_drawn(scene):
    """The key's chords drawn in a scene: (name, triangle or line, its notes from low to high)."""
    return [(d["title"].split(" (")[0], d["shape"], sorted(d["notes"])) for d in scene["drawn"]]


def check_compaction(keys, answer, verbose):
    """`keys`: the request's keys, with the bottom-left note (base) of each."""
    ok = total = 0
    problems, cut_off = [], Counter()
    widest = {}   # (where pad 0 is, played?, "triangle" or "all") -> (span, where)
    for k, res in zip(keys, answer):
        copies = {}
        for c in res["copies"]:
            copies.setdefault(c["name"], []).append(c["root"])
        placed = "tonic" if pc(k["base"]) == k["tonic"] else "C2"
        home = sorted(map(str, chords_drawn(next(s for s in res["scenes"] if s["label"] == "home"))))
        for scene in res["scenes"]:
            total += 1
            played = scene["played"]
            where = f"{k['id']} (pad 0 {note_name(res['base'])}), {scene['label']}"
            drawn = chords_drawn(scene)
            errs = []
            if Counter(n for n, _, _ in drawn) != Counter(res["triads"]):
                errs.append(f"drawn {sorted(n for n, _, _ in drawn)}, the key has {sorted(res['triads'])}")
            # nothing played: the chords at home, the chord on its copy there; played: around the chord played
            if not played:
                ref = res["home"]["note"] if res["home"] else None
                if sorted(map(str, drawn)) != home:
                    errs.append("not the home arrangement")
                own = scene["own"] and sorted(scene["own"])
                if own and all(ns != own for _, _, ns in drawn):
                    errs.append(f"the chord on {scene['own']}, not on its copy at home")
            else:
                ref = scene["own"][0] if scene["own"] else None
            if drawn and ref is not None:
                roots = {n: notes[0] for n, _, notes in drawn}   # root position: the root is the lowest
                fits = [w for w in (outside_window(lo, roots, copies) for lo in range(ref - 11, ref + 1))
                        if w is not None]
                if not fits:
                    errs.append(f"roots {sorted(roots.values())} in no octave holding {note_name(ref)}")
                elif min(fits, key=len):
                    out = set(min(fits, key=len))
                    cut_off[placed, played, "a triangle" if any(s == "triangle" for n, s, _ in drawn if n in out)
                            else "lines only"] += 1
            for kind in ("triangle", "all"):
                notes = [n for _, shape, ns in drawn if kind == "all" or shape == kind for n in ns]
                span = max(notes) - min(notes) if notes else 0
                if span > widest.get((placed, played, kind), (-1, ""))[0]:
                    widest[placed, played, kind] = (span, where)
                limit = SPAN_LIMITS[placed, played][kind == "all"]
                if span > limit:
                    errs.append(f"{'triangles' if kind == 'triangle' else 'with lines'} span {span} > {limit}")
            if errs:
                problems.append(f"{where}: {'; '.join(errs)}")
            else:
                ok += 1

    def spans(placed, played):
        return "/".join(str(widest.get((placed, played, kind), (0, ""))[0]) for kind in ("triangle", "all"))
    extra = (f" ({len(answer)} keys; spans, triangles/with lines: pad 0 on the tonic {spans('tonic', False)}, "
             f"played {spans('tonic', True)}; on C2 {spans('C2', False)}, played {spans('C2', True)}; "
             f"{sum(cut_off.values())} scenes draw a chord cut off by the edge outside the octave)")
    passed = report("compaction", ok, total, extra, problems, verbose)
    if verbose:
        for (placed, played, kind), (span, where) in sorted(widest.items()):
            print(f"    widest, pad 0 on {placed}, {'played' if played else 'nothing played'}, {kind}: {span} "
                  f"({where})")
        for (placed, played, what), n in sorted(cut_off.items()):
            print(f"    chords outside the octave ({what}), pad 0 on {placed}, "
                  f"{'played' if played else 'nothing played'}: {n} scenes")
    return passed


# ---------- 5. sequence ----------
SEQUENCE = [("C", 0, False), ("F", 5, False), ("G", 7, False), ("Am", 9, True), ("Dm", 2, True), ("G", 7, False),
            ("C", 0, False)]


def check_sequence(answer, verbose):
    ok = total = 0
    problems = []
    for step in answer:
        total += 1
        if step["ids"] and step["ids"] == step["again"]:
            ok += 1
        else:
            problems.append(f"{step['name']}: on pads {step['ids']}, redrawn on {step['again']}")
    for name in ("C", "G"):
        total += 1
        places = {tuple(s["ids"] or ()) for s in answer if s["name"] == name}
        if len(places) == 1:
            ok += 1
        else:
            problems.append(f"{name} on {len(places)} places: {sorted(places)}")
    path = " ".join(f"{s['name']}@{note_name(s['note'])}" if s["note"] is not None else s["name"] for s in answer)
    return report("sequence", ok, total, f" ({path})", problems, verbose)


# ---------- 6. untouched ----------
def check_untouched(answer, verbose):
    a = answer
    problems = [f"first different: {d}" for d in a["firstDiff"]]
    ok, total = a["offSame"] + a["onSame"] + a["afterSame"], a["off"] + a["on"] + a["after"]
    extra = (f" (off {a['offSame']}/{a['off']}, on less the triangles {a['onSame']}/{a['on']}, "
             f"off after on {a['afterSame']}/{a['after']})")
    return report("untouched", ok, total, extra, problems, verbose)


# ---------- 7. lights ----------
def off(*ps):
    return [[0x80, p, 0] for p in ps]


def on(*ps):
    return [[0x90, p, 127] for p in ps]


DM = [p for p in range(128) if pc(p) in (2, 5, 9)]   # D F A: every note of D minor
ALL_OFF = off(*range(128))
# Each step of page_test.js's run: what must be sent (in order), and the notes lit after it (None: not checked)
LIGHTS = {
    "opened with the lights on": (ALL_OFF, []),
    "opened with the lights off": ([], None),
    "switched on": (ALL_OFF, None),
    "nothing sounding": ([], None),
    "C E G struck (and a voice note, not shown)": (on(60, 64, 67), [60, 64, 67]),
    "held": ([], [60, 64, 67]),
    "E released": (off(64), [60, 67]),
    "F added": (on(65), [60, 67, 65]),
    "Dm pointed at": (off(60, 67) + on(*[p for p in DM if p != 65]), DM),
    "still pointed at": ([], None),
    "pointer gone": (off(*[p for p in DM if p != 65]) + on(60, 67), [60, 67, 65]),
    "reviewing at 0.5 s": (off(65) + on(64), [60, 64, 67]),
    "back to live": (off(64) + on(65), [60, 67, 65]),
    "page closed": (off(60, 65, 67), None),
    "switched off": (ALL_OFF, []),
    "off, notes still sounding": ([], None),
    "unplugged": ([], None),
    "plugged back in": (ALL_OFF + on(60, 65, 67), [60, 65, 67]),   # the notes sounding lit at once
    "lit again": ([], [60, 65, 67]),
    "send fails": ([], None),
}
STATE = {"opened with the lights on": lambda s: s.get("interval") == 30 and s.get("asked") == 1,
         "opened with the lights off": lambda s: s.get("asked") == 0,
         "switched on": lambda s: s.get("pressed") == "true", "switched off": lambda s: s.get("pressed") == "false",
         "unplugged": lambda s: s.get("text") == "Exquis not found",
         "send fails": lambda s: s.get("out") is False and bool(s.get("error"))}


def check_lights(answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    for label, (sent, lit) in LIGHTS.items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        if s["sent"] != sent:
            errs.append(f"sent {len(s['sent'])} messages {s['sent'][:4]}..., expected {len(sent)} {sent[:4]}...")
        if lit is not None and sorted(s.get("lit", [])) != sorted(lit):
            errs.append(f"lit {sorted(s.get('lit', []))}, expected {sorted(lit)}")
        if label in STATE and not STATE[label](s):
            errs.append(f"state {({k: v for k, v in s.items() if k not in ('sent', 'lit', 'label')})}")
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    total += 1
    statuses = Counter(m[0] for s in answer for m in s["sent"])
    if set(statuses) <= {0x80, 0x90}:
        ok += 1
    else:
        problems.append(f"status bytes {sorted(map(hex, statuses))}: not Note On / Off on channel 1")
    extra = f" ({sum(statuses.values())} messages, all Note On 0x90 / Note Off 0x80: channel 1)"
    return report("lights", ok, total, extra, problems, verbose)


# ---------- 8. the key on the device ----------
DEV_HEAD = [0xF0, 0x00, 0x21, 0x7E, 0x7F]   # the Exquis's Developer Mode SysEx (the manufacturer's spec)


def dev(cmd, *data):
    return [*DEV_HEAD, cmd, *data, 0xF7]


def device_degrees(tonic, scale):
    """The device's scale message for a key: 1 for each of the 12 semitones above the tonic that is in the scale
    (the keyboard's own octave of 12 notes)."""
    return [int(any(between(PitchClass(tonic), PitchClass(p)) == i for p in scale)) for i in range(12)]


MASK_ON, MASK_OFF, GETS, SNAP = dev(0x00, 0x20), dev(0x00, 0x00), [dev(0x06), dev(0x07), dev(0x08)], dev(0x09)
ENTER = [MASK_ON, *GETS, SNAP]   # entering: the mask, the device's key asked for, then its notes (Snapshot)
PHRYGIAN = [1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0]       # the device's own key in page_test.js: D Phrygian, number 5
OWN_BACK = [dev(0x06, 2), dev(0x07, 5), dev(0x08, *PHRYGIAN), MASK_OFF]
# Degrees written out by hand, to check device_degrees itself
KNOWN_DEGREES = {"C major": [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1], "A minor": [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0],
                 "D Dorian": [1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0], "G major": [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1]}
# The keys shown one after the other once on: a repeat, a relative minor (same notes, another root), a mode, the
# same mode on another tonic (the root alone moves), the same tonic in another scale (the degrees alone), scales of
# other sizes, and "listening…" (no key: nothing sent)
KEY_SEQUENCE = [(0, "major"), (0, "major"), (9, "minor"), (2, "Dorian"), (7, "Dorian"), (7, "major"), None,
                (3, "harmonic minor"), (3, "minor + leading tone"), (6, "Lydian"), (11, "Locrian"), (0, "blues"),
                (0, "whole tone")]


def key_named(name):
    tonic, scale = {"C major": (0, "major"), "A minor": (9, "minor"), "D Dorian": (2, "Dorian"), "G major": (7, "major")}[name]
    return key_of(tonic, scale)


def keysync_request():
    listening = {"tonic": None, "scale": [], "key": "listening…"}
    return {"keys": {n: key_named(n) for n in KNOWN_DEGREES},
            "sequence": [key_of(*k) if k else listening for k in KEY_SEQUENCE]}


def keysync_expected(request):
    """What each step of page_test.js's run must send, in order, and the state after it (fields checked)."""
    def key(k, root=True, degrees=True):
        return ([dev(0x06, k["tonic"])] if root else []) + ([dev(0x08, *device_degrees(k["tonic"], k["scale"]))] if degrees else [])
    keys = request["keys"]
    on, off = {"pressed": "true", "text": "key on my Exquis"}, {"pressed": "false", "text": "key on my Exquis"}
    want = {
        "opened with the key off": ([], {"asked": 0, "stored": False}),
        "a key while off": ([], {}),
        "switched on": (ENTER, {"asked": 1, "request": {"sysex": True}, **on, "stored": True, "timers": [1000]}),
        "other messages from the device": ([], {}),
        "root answered": ([], {"timers": [1000]}),
        "all answered": (key(keys["C major"]), {"timers": []}),
        "a value reported after the reading": ([], {}),
    }
    last = keys["C major"]
    for i, k in enumerate(request["sequence"]):
        if k["tonic"] is None:
            want[f"key {i}"] = ([], {})
            continue
        want[f"key {i}"] = (key(k, k["tonic"] != last["tonic"],
                                device_degrees(k["tonic"], k["scale"]) != device_degrees(last["tonic"], last["scale"])), {})
        last = k
    want.update({
        "Refresh, entering the menu": ([MASK_ON, *key(last), SNAP], {}),
        "Refresh, leaving the menu": ([MASK_ON, *key(last), SNAP], {}),
        "switched off": (OWN_BACK, {**off, "stored": False}),
        "off: a key and a Refresh": ([], {}),
        "switched on again": (ENTER, {"asked": 1, **on}),
        "nothing answered, the wait over": (key(keys["D Dorian"]), {"timers": []}),
        "switched off, nothing had answered": ([MASK_OFF], off),
        "switched off, two had answered": ([dev(0x06, 4), dev(0x08, *KNOWN_DEGREES["C major"]), MASK_OFF], off),
        "page closed": (OWN_BACK, {}),
        "back from the cache": (ENTER, {}),
        "unplugged": ([], {"pressed": "false", "text": "Exquis not found"}),
        "a key while unplugged": ([], {}),
        "plugged back in": (ENTER, on),
        "answered again": (key(keys["A minor"]), {}),
        "send fails": ([], {"out": False}),
        "lights switched on": ([], {"requests": [{"sysex": True}, {"sysex": False}], "separate": True,
                                    "lightsHandler": "lightsFind", "keyHandler": "keyDevFind", "lightsOut": True,
                                    "lightsSysex": 0}),
        "opened with the key on": (ENTER, {"asked": 1, "request": {"sysex": True}, **on}),
    })
    return want


def check_keysync(request, answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    for label, (sent, fields) in keysync_expected(request).items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        if s["sent"] != sent:
            errs.append(f"sent {[bytes(m).hex(' ') for m in s['sent']]}, expected {[bytes(m).hex(' ') for m in sent]}")
        errs += [f"{k} {s.get(k)!r}, expected {v!r}" for k, v in fields.items() if s.get(k) != v]
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    # Each step's tooltip: the switch's own words, then its state
    for label, words in (("switched on", "Now showing the key on Exquis 2 (its answers from Exquis 1)."), ("unplugged", "No Exquis connected."),
                         ("send fails", "the keyboard stopped answering")):
        total += 1
        title = steps.get(label, {}).get("title", "")
        if title.startswith("pb-key tooltip") and title.endswith(words):
            ok += 1
        else:
            problems.append(f"{label}: tooltip {title!r}, expected to end with {words!r}")
    # The degrees themselves, against the ones written out by hand
    for name, degrees in KNOWN_DEGREES.items():
        total += 1
        k = request["keys"][name]
        if device_degrees(k["tonic"], k["scale"]) == degrees:
            ok += 1
        else:
            problems.append(f"{name}: degrees {device_degrees(k['tonic'], k['scale'])}, written {degrees}")
    total += 1
    sent = [m for s in answer for m in s["sent"]]
    if all(m[:5] == DEV_HEAD and m[-1] == 0xF7 and m[5] in (0x00, 0x06, 0x07, 0x08, 0x09) for m in sent):
        ok += 1
    else:
        problems.append("a message that is not Developer Mode's mask, root, scale number, degrees or Snapshot")
    extra = (f" ({len(sent)} SysEx messages: mask, the device's key read and put back, root and degrees for "
             f"{sum(1 for k in request['sequence'] if k['tonic'] is not None)} keys)")
    return report("keysync", ok, total, extra, problems, verbose)


# ---------- 9. the keyboard's own layout ----------
PADS_ASK_MS = 2000   # the page asks for the keyboard's notes this often, once it has answered
# The user's own settings in page_test.js: each differs from what the keyboard decides, so that taking them and putting
# them back both show; the rotation is the user's throughout
PAD_USER = {"pads": "tonnetz", "base": 48, "bottom": 5, "auto": True, "rotation": 90}
LED = ("pads", "base", "bottom", "auto")   # what the keyboard decides
# Snapshot headers as the device sent them (PLAN.md section D): its Exquis layout (slot 1), slot 7, a layout the Exquis
# app pushed
SNAP_HEADS = {"slot 1": [0x00, 0x01, 0x01, 0x0E, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00],
              "slot 7": [0x00, 0x01, 0x01, 0x0E, 0x00, 0x06, 0x01, 0x01, 0x00, 0x00, 0x00],
              "the app's": [0x00, 0x01, 0x30, 0x0E, 0x00, 0x00, 0x01, 0x01, 0x00, 0x00, 0x00]}
# The page's layouts are the device settings the player settled on (pads.SETTINGS), each held as the page draws it
PAGE_LAYOUT = {name: setting.layout for name, setting in pads.SETTINGS.items() if setting.kept}
LAYOUT_WORDS = {"exquis": "the Exquis layout", "tonnetz": "the tilted Tonnetz"}
DRUMS = [36 + i // 4 for i in range(len(pads.WINDOW))]   # four pads to a note, as a drum layout: no steps give it
# The keyboard's answers in page_test.js: (setting, None for the drums; pad 0's note; header; colour shade). D♯1 is
# pad 0 on the device's own Exquis layout, D2 on the tilted Tonnetz of its slot 7; an octave up and down; settings
# the page doesn't draw (pads.SETTINGS: the chromatic one, the Tonnetz held straight)
PAD_SNAPSHOTS = {"exquis from D#1": ("exquis", 27, "slot 1", 0), "exquis from D#1, the app's": ("exquis", 27, "the app's", 5),
                 "tonnetz from D2": ("tonnetz", 38, "slot 7", 0), "tonnetz from D#1": ("tonnetz", 27, "the app's", 0),
                 "tonnetz from D3": ("tonnetz", 50, "slot 7", 0), "exquis from D#0": ("exquis", 15, "slot 1", 0),
                 "chromatic": ("chromatic", 36, "slot 1", 0), "tonnetz held straight": ("tonnetz_straight", 48, "slot 1", 0),
                 "drums": (None, 36, "slot 1", 0)}


def snapshot_notes(name):
    setting, pad0, _, _ = PAD_SNAPSHOTS[name]
    return DRUMS if setting is None else [pad0 + n for n in pads.window_notes(setting)]


def snapshot(notes, head, shade):
    """The device's Snapshot answer: the header, then each pad's note and a colour R G B (made up, 0 to 127)."""
    return dev(0x09, *head, *(b for i, n in enumerate(notes) for b in (n, (3 * n + shade) % 128, 2 * i % 128, 127 - i)))


def padsync_request():
    snaps = {name: snapshot(snapshot_notes(name), SNAP_HEADS[head], shade)
             for name, (_, _, head, shade) in PAD_SNAPSHOTS.items()}
    whole = snaps["exquis from D#1"]
    # A byte short (pad 0's blue gone: every later pad's bytes shift), one too many, pad 1's note 128
    snaps |= {"short": whole[:20] + whole[21:], "long": whole[:-1] + [0x00, 0xF7],
              "not 7-bit": whole[:21] + [0x80] + whole[22:]}
    return {"user": PAD_USER, "key": key_named("C major"), "askMs": PADS_ASK_MS, "snapshots": snaps}


def padsync_expected():
    """What each step of page_test.js's padsync run must send and show: the settings, the drawings so far, the note
    under the buttons, and for a layout taken the notes of the pads (padNotes), the keyboard's own."""
    user = {k: PAD_USER[k] for k in LED}
    now = {"layout": dict(user), "leading": False, "draws": 0, "note": ""}
    pad = {p: i for i, p in enumerate(pads.WINDOW)}
    right, up_right = pad[(1, -1)], pad[(1, 0)]   # the pads right of and up-right of pad 0

    def shown(sent=(), notes=None):
        fields = {"layout": {**now["layout"], "rotation": PAD_USER["rotation"]}, "draws": now["draws"],
                  "note": now["note"], "noteHidden": not now["note"]}
        if notes is not None:
            fields["padNotes"] = notes
        return list(sent), fields

    def answer(name):
        notes, page = snapshot_notes(name), PAGE_LAYOUT.get(PAD_SNAPSHOTS[name][0])
        if page:
            want = {"pads": page, "base": notes[0], "bottom": 6, "auto": False}
            now["note"] = f"Laid out as on the keyboard: {LAYOUT_WORDS[page]}, pad 0 on {note_name(notes[0])}."
        else:
            steps = (notes[right] - notes[0], notes[up_right] - notes[0], notes[up_right] - notes[right])
            want = user
            now["note"] = ("The keyboard's layout isn't one the page draws: {:+d} right, {:+d} up-right, {:+d} up-left "
                           "from pad 0. The pads keep the page's settings.").format(*steps)
        if want != now["layout"] or bool(page) != now["leading"]:
            now["draws"] += 1
        now["layout"], now["leading"] = dict(want), bool(page)
        return shown(notes=notes if page else None)

    def back():   # the keyboard stops leading
        if now["leading"]:
            now["draws"] += 1
        now.update(layout=dict(user), leading=False, note="")
        return shown()

    c_major = [dev(0x06, 0), dev(0x08, *KNOWN_DEGREES["C major"])]
    return {
        "opened": shown(), "switched on": shown(ENTER), "tick, no answer yet": shown(),
        "Exquis layout from D#1": answer("exquis from D#1"), "the same again": answer("exquis from D#1"),
        "the same notes, another header and colours": answer("exquis from D#1, the app's"),
        "tick": shown([SNAP]), "Refresh": shown([MASK_ON, *c_major, SNAP]),
        "tilted Tonnetz from D2": answer("tonnetz from D2"), "tilted Tonnetz from D#1": answer("tonnetz from D#1"),
        "tilted Tonnetz an octave up": answer("tonnetz from D3"), "Exquis layout an octave down": answer("exquis from D#0"),
        "a layout the page doesn't draw": answer("chromatic"), "another the page doesn't draw": answer("tonnetz held straight"),
        "a drum layout": answer("drums"), "Exquis layout again": answer("exquis from D#1"),
        "garbled answers": shown(), "tick, still answering": shown([SNAP]),
        "switched off": (OWN_BACK, back()[1]), "off: a tick and an answer": shown(),
        "on again, tick before an answer": shown(), "on again, tilted Tonnetz from D2": answer("tonnetz from D2"),
        "unplugged": back(),
    }


def check_padsync(answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    expected = padsync_expected()
    for label, (sent, fields) in expected.items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        if s["sent"] != sent:
            errs.append(f"sent {[bytes(m).hex(' ') for m in s['sent']]}, expected {[bytes(m).hex(' ') for m in sent]}")
        errs += [f"{k} {s.get(k)!r}, expected {v!r}" for k, v in fields.items() if s.get(k) != v]
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    taken = sum(1 for _, fields in expected.values() if "padNotes" in fields)
    return report("padsync", ok, total, f" ({len(PAD_SNAPSHOTS)} keyboard layouts, taken pad for pad {taken} times, "
                  "3 garbled answers)", problems, verbose)


# ---------- 9b. the keyboard's own key read ----------
# The colours the keyboard's scale display gives its pads (firmware 3.1, PLAN.md section D): the tonic's on every pad
# of the tonic, the scale's on its other notes, dark elsewhere; a pad lit by "light my Exquis" is green, one pressed
# white (both made up here: any colour that is neither)
TONIC_RGB, SCALE_RGB, DARK_RGB = (0x7E, 0x5F, 0x40), (0x57, 0x23, 0x67), (0, 0, 0)
GREEN_RGB, WHITE_RGB = (0, 0x7F, 0), (0x7F, 0x7F, 0x7F)
READ = [MASK_ON, dev(0x06), dev(0x08), SNAP]   # Exquis → page: the mask, the root and degrees asked for, the pads


def scale_pcs(tonic, name):
    return sorted(int(p) for p in scales.pcs(PitchClass(tonic), name))


def shown_snapshot(tonic, scale, bright=1.0, lit=(), pressed=(), tonics=None):
    """The Snapshot of the keyboard's Exquis layout from D♯1 with its scale display on: `scale` the pitch classes it
    lights (None: the display off), `tonics` the notes in the tonic's colour (default: the tonic), `lit` the notes
    whose every pad is green, `pressed` the pads (by number) that are white."""
    notes = snapshot_notes("exquis from D#1")
    tonics = {tonic} if tonics is None else set(tonics)

    def colour(i, note):
        pc = note % 12
        if i in pressed:
            return WHITE_RGB
        if pc in lit:
            return GREEN_RGB
        rgb = DARK_RGB if scale is None or pc not in scale else TONIC_RGB if pc in tonics else SCALE_RGB
        return tuple(int(c * bright) for c in rgb)
    return dev(0x09, *SNAP_HEADS["the app's"], *(b for i, n in enumerate(notes) for b in (n, *colour(i, n))))


def keyread_request():
    a_minor, e_harm = scale_pcs(9, "minor"), scale_pcs(4, "harmonic minor")
    c_pads = [i for i, n in enumerate(snapshot_notes("exquis from D#1")) if n % 12 == 0]
    return {"page": {**key_named("C major"), "label": "C major"}, "askMs": PADS_ASK_MS, "snapshots": {
        "A minor": shown_snapshot(9, a_minor),
        "A minor, dimmer": shown_snapshot(9, a_minor, bright=0.5),
        "A minor, its E lit green and a C pressed": shown_snapshot(9, a_minor, lit=(4,), pressed=c_pads[:1]),
        "D Dorian, dimmer": shown_snapshot(2, scale_pcs(2, "Dorian"), bright=0.4),
        "E harmonic minor, its B lit green": shown_snapshot(4, e_harm, lit=(11,)),
        "E harmonic minor": shown_snapshot(4, e_harm),
        "a made-up scale on F": shown_snapshot(5, [5, 6, 9, 0]),
        "display off": shown_snapshot(0, None),
        "two tonics": shown_snapshot(2, scale_pcs(2, "major"), tonics=(2, 7)),
        "G minor": shown_snapshot(7, scale_pcs(7, "minor")),
    }}


def keyread_expected():
    """What each step of page_test.js's keyread run must send and show: the key read ({tonic, scale}), the line under
    the buttons, the key on the view, the listener's calls (labels, None when it stops)."""
    def read(tonic, pcs):
        return {"tonic": tonic, "scale": sorted(pcs)}

    a_min, e_harm, d_phr = read(9, scale_pcs(9, "minor")), read(4, scale_pcs(4, "harmonic minor")), read(2, scale_pcs(2, "Phrygian"))
    e_no_b = read(4, [p for p in scale_pcs(4, "harmonic minor") if p != 11])   # its B unknown, no earlier E: left out
    made_up = read(5, [5, 6, 9, 0])
    reading = {"dir": "exquis", "stored": "exquis", "pressedIn": "true", "pressedKey": "false", "textIn": "key from my Exquis"}
    off = {"dir": None, "stored": False, "pressedIn": "false", "pressedKey": "false", "read": None, "note": None,
           "viewKey": "C major"}

    def shows(k, label, heard=None):
        return {"read": k, "note": f"key from your Exquis: {label}", "viewKey": label,
                "heard": [label] if heard is None else heard}
    same = {"heard": []}
    return {
        "opened, the page's key shown": ([], {**off, "heard": [None]}),   # the listener told at once: none
        "switched on": (READ, {**reading, "read": None, "note": None, "viewKey": "C major", "timers": [1000], "heard": []}),
        "its stored key answered, the pads awaited": ([], {"read": None, "timers": [1000], "heard": []}),
        "the pads show A minor (the app's)": ([], {**shows(a_min, "A minor"), "timers": []}),
        "the page's key again": ([], {**shows(a_min, "A minor", []), "stored": "exquis"}),
        "tick": ([dev(0x06), dev(0x08), SNAP], same),
        "the same, dimmer": ([], shows(a_min, "A minor", [])),
        "A minor, its E lit green and a C pressed": ([], shows(a_min, "A minor", [])),
        "D Dorian, dimmer": ([], shows(read(2, scale_pcs(2, "Dorian")), "D Dorian")),
        "E harmonic minor, its B lit green, first seen": ([], shows(e_no_b, "E (1 2 ♭3 4 ♭6 7)")),
        "its menu opened and closed, the B unknown": ([dev(0x00, 0x04), MASK_ON, dev(0x06, 4), *READ[1:]],
                                                      shows(e_no_b, "E (1 2 ♭3 4 ♭6 7)", [])),   # the root alone back
        "E harmonic minor": ([], shows(e_harm, "E harmonic minor")),
        "a made-up scale on F": ([], shows(made_up, "F (1 ♭2 3 5)")),
        "the scale display off": ([], shows(made_up, "F (1 ♭2 3 5)", [])),
        "two notes in the tonic's colour": ([], shows(made_up, "F (1 ♭2 3 5)", [])),
        "Refresh": (READ, same),
        "another stored key answered": ([], shows(made_up, "F (1 ♭2 3 5)", [])),
        # Its menu: the menu's zone taken while open, nothing asked, the changes kept and sent once it closes, with
        # the rest of the key read before (the made-up scale's shape from the new root; G minor's root)
        "its Settings menu opened": ([dev(0x00, 0x04)], {**reading, **shows(made_up, "F (1 ♭2 3 5)", [])}),
        "a tick, the menu open": ([], same),
        "the root turned to G in the menu": ([], shows(made_up, "F (1 ♭2 3 5)", [])),
        "a Snapshot, the menu open": ([], shows(made_up, "F (1 ♭2 3 5)", [])),   # the menu's own key, not read
        "its menu closed": ([MASK_ON, dev(0x06, 7), dev(0x08, *device_degrees(5, made_up["scale"])), *READ[1:]], same),
        "the pads show G minor": ([], shows(read(7, scale_pcs(7, "minor")), "G minor")),
        "its Sound menu opened": ([dev(0x00, 0x05)], same),
        "the scale's number changed in the menu": ([], same),
        "its menu closed again": ([MASK_ON, dev(0x06, 7), dev(0x07, 2), *READ[1:]], same),
        "turned the other way": ([MASK_OFF, *ENTER], {"dir": "page", "stored": True, "pressedKey": "true",
                                                      "pressedIn": "false", "read": None, "note": None,
                                                      "viewKey": "C major", "heard": [None]}),
        "turned back": ([MASK_OFF, *READ], {**reading, "read": None, "timers": [1000], "heard": []}),
        "its stored key answered": ([], {"read": None, "heard": []}),
        "no pads answered, the wait over": ([], {**shows(d_phr, "D Phrygian"), "timers": []}),
        "switched off": ([MASK_OFF], {**off, "heard": [None]}),
        "off: a tick and an answer": ([], {**off, "heard": []}),
        "unplugged": ([], {"read": None, "note": None, "viewKey": "C major", "heard": [None], "textIn": "Exquis not found"}),
        "plugged back in": (READ, {**reading, "read": None, "timers": [1000]}),
        "opened with it left on": (READ, {**reading, "read": None}),
        "opened with the key on, kept before there were two ways": (ENTER, {"dir": "page", "stored": True,
                                                                             "pressedKey": "true", "pressedIn": "false"}),
    }


def check_keyread(answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    for label, (sent, fields) in keyread_expected().items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        if s["sent"] != sent:
            errs.append(f"sent {[bytes(m).hex(' ') for m in s['sent']]}, expected {[bytes(m).hex(' ') for m in sent]}")
        errs += [f"{k} {s.get(k)!r}, expected {v!r}" for k, v in fields.items() if s.get(k) != v]
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    # The switch's tooltip while reading, and the page's key (C major) never written
    total += 1
    title = steps.get("switched on", {}).get("titleIn", "")
    if title.startswith("pb-key-in tooltip") and title.endswith("Now reading the key from Exquis 2 (its answers from Exquis 1)."):
        ok += 1
    else:
        problems.append(f"switched on: tooltip {title!r}")
    total += 1
    sent = [m for s in answer for m in s["sent"]]
    if all(m[:5] == DEV_HEAD and m[-1] == 0xF7 and m not in (dev(0x06, 0), dev(0x08, *C_DEGREES)) for m in sent):
        ok += 1
    else:
        problems.append("the page's key written to the keyboard, or a message not Developer Mode's")
    writes = sum(1 for m in sent if m[5] in (0x06, 0x07, 0x08) and len(m) > 7)
    return report("keyread", ok, total, f" ({len(keyread_request()['snapshots'])} scale displays read, "
                  f"{len(sent)} SysEx messages, {writes} of them the keyboard's key sent back after its menu)", problems, verbose)

# ---------- 9b. two pages, one keyboard ----------
YIELDED = ("key switched off here: another page turned its key switch on (one page drives the keyboard's key at a "
           "time)")


def handover_expected():
    """What each page of page_test.js's handover run must send at each step, and its switches after: the last page
    to turn a key switch on drives the key, the other steps aside without a word to the keyboard and hands over the
    keyboard's own key it kept (page → Exquis), which the newcomer puts back (Exquis → page: at once, then reads it)."""
    phrygian = [dev(0x06, 2), dev(0x07, 5), dev(0x08, *PHRYGIAN)]   # the keyboard's own key, kept by A
    page_key = [dev(0x06, 0), dev(0x08, *C_DEGREES)]
    on = {"dir": "page", "pressedKey": "true", "pressedIn": "false", "stored": True, "note": None}
    reading = {"dir": "exquis", "pressedKey": "false", "pressedIn": "true", "stored": "exquis", "note": None}
    aside = {"dir": None, "pressedKey": "false", "pressedIn": "false", "note": YIELDED}   # its store as the other set it
    off = {"dir": None, "pressedKey": "false", "pressedIn": "false", "stored": False, "note": None}
    return {
        "A: key on my Exquis": ({"sent": ENTER, **on}, None),
        "A: the keyboard's own key answered, the page's sent": ({"sent": page_key, **on}, None),
        "B opened, its key off": ({"sent": []}, {"sent": [], **off}),
        "B: key from my Exquis, A not told yet": ({"sent": [], **on}, {"sent": READ, **reading}),
        "A steps aside": ({"sent": [], **aside, "stored": True}, {"sent": [], **reading}),
        "B puts the keyboard's own key back and reads it": ({"sent": []}, {"sent": [*phrygian, *READ[1:]], **reading}),
        "the keyboard's menu opened and closed: A sends nothing": (
            {"sent": [], **aside}, {"sent": [dev(0x00, 0x04), MASK_ON, *READ[1:]], **reading}),
        "A: key on again, B not told yet": ({"sent": ENTER, **on}, {"sent": [], **reading}),
        "B steps aside": ({"sent": [], **on}, {"sent": [], **aside, "stored": "exquis"}),
        "A answered: the page's key sent, B silent": ({"sent": page_key, **on}, {"sent": [], **aside}),
        "B: key on my Exquis, A not told yet": ({"sent": [], **on}, {"sent": ENTER, **on}),
        "B answered with A's key (C major), its own sent": ({"sent": [], **on}, {"sent": page_key, **on}),
        "A steps aside, handing over D Phrygian": ({"sent": [], **aside, "stored": True}, {"sent": [], **on}),
        "B keeps D Phrygian to put back": ({"sent": []}, {"sent": [], **on}),
        "B switched off: the keyboard's own key back, not A's": ({"sent": [], **aside}, {"sent": [*phrygian, MASK_OFF], **off}),
        "A closed after stepping aside": ({"sent": []}, {"sent": []}),
    }


def check_handover(answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    hexed = lambda ms: [bytes(m).hex(" ") for m in ms]
    for label, want in handover_expected().items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        for name, fields in zip("AB", want):
            got = s[name]
            if fields is None:
                continue
            for k, v in fields.items():
                if (got or {}).get(k) != v:
                    errs.append(f"{name} {k} {hexed(got[k]) if k == 'sent' else got.get(k)!r}, expected "
                                f"{hexed(v) if k == 'sent' else v!r}")
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    return report("handover", ok, total, " (two pages, one keyboard: the last to turn a key switch on drives it)",
                  problems, verbose)


# ---------- 10. the keyboard chosen ----------
AUTO = ["", "Automatic (the first named Exquis)", False]
NONE = ["∅", "None (nothing sent to a keyboard)", False]   # ExquisLink.NONE: no output is named so
NOTE = [None, "turn on a switch to list the devices", True]
NONE_TEXT = "None is chosen in More settings (Keyboard): nothing is sent to a keyboard."
LISTED = [AUTO, NONE, ["Piano", "Piano (not named Exquis)", False], ["Exquis A", "Exquis A", False],
          ["Exquis B", "Exquis B", False], ["Hub port 3", "Hub port 3 (not named Exquis)", False]]
OTHERS = " It is the first named Exquis; Exquis B can be chosen in More settings (Keyboard)."
LIGHTS_USE = "the lights will play their notes on it (a synth would sound them)"
KEY_USE = "the key's SysEx is meant only for an Exquis"
SELECT_USE = "the lights will play their notes on it, and the key's SysEx is meant only for an Exquis"
C_DEGREES = KNOWN_DEGREES["C major"]
PAGE_KEY = [dev(0x06, 0), dev(0x08, *C_DEGREES)]   # the page's key in page_test.js: C major


def to(name, messages):
    return [[name, m] for m in messages]


def enter(name):
    return to(name, ENTER)


def not_exquis(name, use):
    return f"\n{name}, chosen in More settings, isn't named Exquis: {use}."


def devices_expected():
    """What each step of page_test.js's run must send (to which output, in order), and the fields after it: the
    select's options, value and tooltip, the output (and the key's input) each switch uses, the end of their
    tooltips (fields ending in End)."""
    a_own = [dev(0x06, 2), dev(0x07, 5), dev(0x08, *PHRYGIAN), MASK_OFF]      # Exquis A's own key put back
    b_own = [dev(0x06, 4), dev(0x07, 1), dev(0x08, *C_DEGREES), MASK_OFF]    # Exquis B's
    hub_lights, hub_key = not_exquis("Hub port 3", LIGHTS_USE), not_exquis("Hub port 3", KEY_USE)
    piano = ["Piano", "Piano (not named Exquis)", False]
    return {
        "before any access": ([], {"options": [AUTO, NONE, NOTE], "value": "", "lightsOut": None, "keyOut": None,
                                   "lightsDisabled": False, "keyDisabled": False, "asked": 0}),
        # automatic: the first output named Exquis, not the synth listed before it; the other one named in the tooltip
        "lights on, automatic": (to("Exquis A", ALL_OFF), {
            "options": LISTED, "lightsOut": "Exquis A", "lightsEnd": f"Now lighting the notes on Exquis A.{OTHERS}"}),
        "key on, automatic": (enter("Exquis A"), {
            "keyOut": "Exquis A", "keyIn": "Exquis A",
            "keyEnd": f"Now showing the key on Exquis A (its answers from Exquis A).{OTHERS}"}),
        "Exquis A answered": (to("Exquis A", PAGE_KEY), {}),
        # chosen while both are on: the old one's lights cleared and its own key put back before the new one's start
        "Exquis B chosen": (to("Exquis A", ALL_OFF) + to("Exquis B", ALL_OFF) + to("Exquis A", a_own) + enter("Exquis B"), {
            "value": "Exquis B", "stored": "Exquis B", "lightsOut": "Exquis B", "keyOut": "Exquis B", "keyIn": "Exquis B",
            "lightsEnd": "\nNow lighting the notes on Exquis B.",
            "keyEnd": "\nNow showing the key on Exquis B (its answers from Exquis B).", "selectTitle": "exquis-device tooltip"}),
        "Exquis B answered": (to("Exquis B", PAGE_KEY), {}),
        # an Exquis under another name, no input of its name and two named Exquis: no input; warned of
        "Hub port 3 chosen": (to("Exquis B", ALL_OFF) + to("Hub port 3", ALL_OFF) + to("Exquis B", b_own), {
            "lightsOut": "Hub port 3", "keyOut": "Hub port 3", "keyIn": None, "keyText": "Exquis not found",
            "options": LISTED, "selectTitle": "exquis-device tooltip" + not_exquis("Hub port 3", SELECT_USE),
            "keyEnd": "\nNo input found for Hub port 3, to read its answers: none of its name, and not exactly one named "
                      "Exquis. Inputs: Piano, Exquis A, Exquis B." + hub_key,
            "lightsEnd": "\nNow lighting the notes on Hub port 3." + hub_lights}),
        # one input named Exquis left: that one
        "input Exquis B unplugged": (enter("Hub port 3"), {
            "keyIn": "Exquis A", "keyText": "key on my Exquis",
            "keyEnd": "\nNow showing the key on Hub port 3 (its answers from Exquis A)." + hub_key}),
        "the wait over": (to("Hub port 3", PAGE_KEY), {}),
        # an input of the output's own name comes first: left (nothing had answered: mask 00 alone), entered again
        "input Hub port 3 plugged in": (to("Hub port 3", [MASK_OFF]) + enter("Hub port 3"), {"keyIn": "Hub port 3"}),
        "Piano chosen": (to("Hub port 3", ALL_OFF) + to("Piano", ALL_OFF) + to("Hub port 3", [MASK_OFF]) + enter("Piano"), {
            "lightsOut": "Piano", "keyOut": "Piano", "keyIn": "Piano",
            "lightsEnd": "\nNow lighting the notes on Piano." + not_exquis("Piano", LIGHTS_USE),
            "keyEnd": "\nNow showing the key on Piano (its answers from Piano)." + not_exquis("Piano", KEY_USE)}),
        "automatic again": (to("Piano", ALL_OFF) + to("Exquis A", ALL_OFF) + to("Piano", [MASK_OFF]) + enter("Exquis A"), {
            "value": "", "stored": "", "lightsOut": "Exquis A", "keyOut": "Exquis A", "keyIn": "Exquis A",
            "selectTitle": "exquis-device tooltip"}),
        "no Exquis, both on": ([], {
            "lightsText": "Exquis not found", "keyText": "Exquis not found",
            "options": [AUTO, NONE, piano, ["Hub port 3", "Hub port 3 (not named Exquis)", False]],
            "lightsEnd": "\nNo Exquis among: Piano, Hub port 3. Choose it in More settings (Keyboard).",
            "keyEnd": "\nNo Exquis among: Piano, Hub port 3. Choose it in More settings (Keyboard)."}),
        # a choice kept from an earlier visit stays listed, before any access and while not plugged in; nothing else used
        "remembered, before any access": ([], {"options": [AUTO, NONE, ["Exquis C", "Exquis C", False], NOTE], "value": "Exquis C"}),
        "remembered, lights on": ([], {
            "options": [AUTO, NONE, piano, ["Exquis A", "Exquis A", False], ["Exquis C", "Exquis C (not connected)", False]],
            "value": "Exquis C", "lightsOut": None, "lightsText": "Exquis not found",
            "lightsEnd": "\nExquis C (chosen in More settings) is not connected. Connected: Piano, Exquis A."}),
        "Exquis C plugged in": (to("Exquis C", ALL_OFF), {
            "lightsOut": "Exquis C",
            "options": [AUTO, NONE, piano, ["Exquis A", "Exquis A", False], ["Exquis C", "Exquis C", False]]}),
        # None while both are on: the lights put out and Exquis A's own key put back, then nothing until another choice
        "None chosen": (to("Exquis A", ALL_OFF) + to("Exquis A", a_own), {
            "value": "∅", "stored": None, "lightsOut": None, "keyOut": None, "keyIn": None, "lightsDisabled": True,
            "keyDisabled": True, "lightsText": "light my Exquis", "keyText": "key on my Exquis",
            "lightsEnd": "\n" + NONE_TEXT, "keyEnd": "\n" + NONE_TEXT}),
        "None: notes, a key, a tick": ([], {"lightsOut": None, "keyOut": None}),
        # automatic again: the notes sounding lit, the key entered
        "automatic, from None": (to("Exquis A", ALL_OFF + on(60, 64)) + enter("Exquis A"), {
            "value": "", "stored": "", "lightsOut": "Exquis A", "keyOut": "Exquis A", "lightsDisabled": False,
            "keyDisabled": False}),
        # None kept, both left on: nothing asked at the start nor later, nothing sent; the switches say why
        "opened with None, both left on": ([], {
            "options": [AUTO, NONE, NOTE], "value": "∅", "asked": 0, "lightsDisabled": True, "keyDisabled": True,
            "lightsText": "light my Exquis", "keyText": "key on my Exquis",
            "lightsEnd": "\n" + NONE_TEXT, "keyEnd": "\n" + NONE_TEXT}),
        "opened with None: notes and a key": ([], {"asked": 0}),
        "None: both switched off and on again": ([], {"asked": 0, "lightsEnd": "\n" + NONE_TEXT, "keyEnd": "\n" + NONE_TEXT}),
        # another choice: both switches start, MIDI asked for then (the lights' access, then the key's with SysEx)
        "automatic, from None at the start": (to("Exquis A", ALL_OFF + on(60)) + enter("Exquis A"), {
            "asked": 2, "lightsOut": "Exquis A", "keyOut": "Exquis A", "lightsDisabled": False}),
    }


def check_devices(answer, verbose):
    ok = total = 0
    problems = []
    steps = {s["label"]: s for s in answer}
    for label, (sent, fields) in devices_expected().items():
        total += 1
        s = steps.get(label)
        if s is None:
            problems.append(f"{label}: not run")
            continue
        errs = []
        if s["sent"] != sent:
            i = next((i for i, (x, y) in enumerate(zip(s["sent"], sent)) if x != y), min(len(s["sent"]), len(sent)))
            errs.append(f"sent {len(s['sent'])} messages, expected {len(sent)}; from message {i}: "
                        f"{s['sent'][i:i + 2]}, expected {sent[i:i + 2]}")
        for k, v in fields.items():
            if k.endswith("End"):   # a tooltip's last words
                got = s.get(k[:-3] + "Title", "")
                if not got.endswith(v):
                    errs.append(f"{k[:-3]}Title {got!r}, expected to end with {v!r}")
            elif s.get(k) != v:
                errs.append(f"{k} {s.get(k)!r}, expected {v!r}")
        if errs:
            problems.append(f"{label}: {'; '.join(errs)}")
        else:
            ok += 1
    # The page holds no device code: the panel's link is the only code that talks to the keyboard
    total += 1
    page = PAGE.read_text(encoding="utf-8")
    held = [w for w in ("0x7E", "/api/lights", "pb-device", "exquis-device", "exquisLights", "exquisKey") if w in page]
    if held:
        problems.append(f"index.html holds device code ({', '.join(held)}): the panel's link only talks to the keyboard")
    else:
        ok += 1
    sent = sum(len(s["sent"]) for s in answer)
    extra = (f" ({sent} messages on five pages: automatic, two Exquis, an Exquis under another name, a synth, "
             f"none named Exquis, a choice not plugged in, None chosen and kept)")
    return report("devices", ok, total, extra, problems, verbose)


# ---------- 11. YouTube ----------
YT_STEADY, YT_NOISY = 0.02, 0.05      # s: worst gap between the adapter's time and the video's (after 0.5 s)
VIDEO = "abcdefghijk"
LINKS = {"https://www.youtube.com/watch?v=abcdefghijk&t=42s": VIDEO, "youtu.be/abcdefghijk?si=x": VIDEO,
         "https://music.youtube.com/watch?v=abcdefghijk&list=RD": VIDEO, "https://www.youtube.com/embed/abcdefghijk": VIDEO,
         "https://youtube.com/shorts/abcdefghijk": VIDEO, "https://m.youtube.com/live/abcdefghijk?feature=x": VIDEO,
         " abcdefghijk ": VIDEO, "https://vimeo.com/123456789": None, "not a link": None,
         "https://www.youtube.com/watch?v=short": None, "https://example.com/watch?v=abcdefghijk": None}
# Bars at 0.5 2.5 4.5 6.5 9.0 s, offset 10 (scripts/page_test.js)
YT_EXPECTED = {
    "taps": {"near": 10.6, "far": 9.5, "agree": 10.6, "restart": 11.1, "four": 10.65},
    "bars": {"later": 12, "earlier": 8, "lastLater": 12, "firstEarlier": 8, "longer": 12.5},
    "notReady": {"time": -10, "rejected": True},
    "start": {"late": 2.5, "early": -10},
    "keptBeforeReady": {"time": 30, "calls": 0},
    "cued": {"time": 40, "calls": []},
    "played": {"calls": [["seekTo", 50], ["playVideo"]]},
    "small": {"calls": []},
    "paused": {"time": 40, "calls": [["pauseVideo"]]},
    "events": {"seen": ["external play", "external pause", "ended"], "muted": True, "ended": True},
}


def check_youtube(answer, verbose):
    problems = []
    ok = total = 0

    def expect(label, got, want, close=1e-9):
        nonlocal ok, total
        total += 1
        same = (abs(got - want) <= close if isinstance(want, (int, float)) and not isinstance(want, bool)
                and isinstance(got, (int, float)) else got == want)
        if same:
            ok += 1
        else:
            problems.append(f"{label}: {got!r}, expected {want!r}")

    for (link, want), got in zip(LINKS.items(), answer["ids"]):
        expect(f"link {link.strip()!r}", got, want)
    for part in ("taps", "bars"):
        for k, want in YT_EXPECTED[part].items():
            expect(f"{part} {k}", answer[part][k], want)
    a = answer["adapter"]
    for step, fields in YT_EXPECTED.items():
        if step in ("taps", "bars"):
            continue
        for k, want in fields.items():
            expect(f"{step} {k}", a[step][k], want)
    for run, limit in (("steady", YT_STEADY), ("noisy", YT_NOISY)):
        expect(f"{run}: never back", a[run]["back"], 0)
        expect(f"{run}: within {limit} s", a[run]["worst"] <= limit, True)
    expect("seek while playing: sent", a["seek"]["calls"], [["seekTo", 90]])
    expect("seek while playing: taken at once", a["seek"]["first"], 90, 1e-6)
    expect("seek while playing: never back", a["seek"]["stats"]["back"], 0)
    expect(f"seek while playing: within {YT_STEADY} s", a["seek"]["stats"]["worst"] <= YT_STEADY, True)
    expect("stall: at most 0.5 s past the report", a["stall"]["past"] <= 0.5 + 1e-9, True)
    extra = (f" ({len(LINKS)} links; worst time gap {1000 * a['steady']['worst']:.0f} ms steady, "
             f"{1000 * a['noisy']['worst']:.0f} ms with noisy reports)")
    return report("youtube", ok, total, extra, problems, verbose)


# ---------- 12. the keyboard strip and the falling view ----------
STRIP_WIDTH = 1040                     # px: 20 px a white key
STRIP_PITCHES = [21, 22, 23, 24, 25, 59, 60, 61, 66, 70, 106, 107, 108]
ROAD = [1040, 300, 10, 0.3]            # the roll's width and height, seconds ahead at the top, the scale there
AHEADS = [0, 0.25, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
BLACK = {1, 3, 6, 8, 10}               # the black keys' pitch classes (12 notes to the octave)


def piano_key(p, width):
    """A key's left edge and width on a strip of the piano's 88 keys (A0 to C8), from the piano's own layout."""
    ww = width / 52
    below = sum(1 for q in range(21, p) if q % 12 not in BLACK)   # white keys below p
    if p % 12 in BLACK:   # on the line between its white neighbours (below * ww), 0.01 of a key to its left
        return (below - 0.01) * ww - 0.31 * ww, 0.62 * ww
    return below * ww, ww - 1


def check_falling(answer, verbose):
    problems = []
    ok = total = 0

    def expect(label, good, detail=""):
        nonlocal ok, total
        total += 1
        if good:
            ok += 1
        else:
            problems.append(f"{label}{': ' + detail if detail else ''}")

    close = lambda a, b: abs(a - b) <= 1e-6  # noqa: E731
    for p in STRIP_PITCHES:
        got, (x, w) = answer["keys"][str(p)], piano_key(p, STRIP_WIDTH)
        expect(f"key {note_name(p)}", close(got["x"], x) and close(got["w"], w),
               f"x {got['x']:.2f} width {got['w']:.2f}, expected {x:.2f} {w:.2f}")
    drawn = answer["drawn"]
    order = [p for p in range(21, 109) if p % 12 not in BLACK] + [p for p in range(21, 109) if p % 12 in BLACK]
    expect("keys drawn: 52 white then 36 black", len(drawn) == 88
           and [r["colour"] == "#26262b" for r in drawn] == [p % 12 in BLACK for p in order], f"{len(drawn)} drawn")
    wrong = [note_name(p) for p, r in zip(order, drawn) if not (close(r["x"], piano_key(p, STRIP_WIDTH)[0])
                                                              and close(r["w"], piano_key(p, STRIP_WIDTH)[1]))]
    expect("keys drawn where the piano has them", not wrong, ", ".join(wrong[:6]))
    lost = [note_name(int(p)) for p, got in answer["middles"].items() if got != int(p)]
    expect("each key's middle reads as that key", len(answer["middles"]) == 88 and not lost, ", ".join(lost[:6]))
    expect("no key off the strip", answer["offStrip"] == [None, None], str(answer["offStrip"]))
    W, H, span, _ = ROAD
    road = answer["road"]
    pts = road["points"]
    hit = pts[0]
    expect("hit line on the bottom edge at scale 1", hit["ahead"] == 0 and close(hit["y"], H) and close(hit["scale"], 1),
           f"y {hit['y']}, scale {hit['scale']}")
    off = [note_name(p) for p, x in zip(STRIP_PITCHES, hit["keys"]) if not close(x, piano_key(p, W)[0])]
    expect("on the hit line, each key's lane on its key", not off, ", ".join(off))
    expect("farther: higher and smaller", all(b["y"] < a["y"] and b["scale"] < a["scale"] for a, b in zip(pts, pts[1:])))
    expect("farther: lanes closer to the middle", all(abs(xb - W / 2) < abs(xa - W / 2) - 1e-9 for a, b in zip(pts, pts[1:])
                                                    for xa, xb in zip(a["keys"], b["keys"]) if abs(xa - W / 2) > 1))
    per_s = [(a["y"] - b["y"]) / (b["ahead"] - a["ahead"]) for a, b in zip(pts, pts[1:])]
    expect("each second nearer taller (perspective, not linear)", all(b < a for a, b in zip(per_s, per_s[1:])),
           " ".join(f"{v:.0f}" for v in per_s))
    expect(f"{span} s ahead at the top edge", pts[-1]["ahead"] == span and close(pts[-1]["y"], 0), f"y {pts[-1]['y']}")
    expect("vanishing point above the canvas", road["vanishY"] < 0 and all(q["y"] > road["vanishY"] for q in pts),
           f"at {road['vanishY']:.1f}")
    expect("time read back from the height", all(close(q["back"], q["ahead"]) for q in pts))
    first = pts[0]["y"] - next(q for q in pts if q["ahead"] == 1)["y"]
    extra = (f" ({len(STRIP_PITCHES)} keys, 88 drawn; road {W}x{H} px, {span} s ahead: the first second "
             f"{first:.0f} px, the last {per_s[-1]:.0f}; vanishing point {-road['vanishY']:.0f} px above)")
    return report("falling", ok, total, extra, problems, verbose)


# ---------- 13. the pop-out window ----------
# What the page's pop-out section does on page_test.js's fake DOM and fake Document Picture-in-Picture: the page
# holds a video panel, the chord panel and the Exquis panel in that order, the key A minor at 96 bpm, the dark theme
POP_PAGE = ["video-panel", "chord-panel", "exquis-wrap"]
POP_EXPECTED = {
    "noApi": {"hidden": True},
    "open": {"hidden": False, "requests": 1, "size": {"width": 480, "height": 300}, "pressed": "true", "inPip": True,
             "copy": ["", "chord-line", "chord-notes", "chord-why", "history", "pop-line"], "copied": "G",
             "className": "panel", "page": ["video-panel", "chord-away", "chord-panel", "exquis-wrap"],
             "panelHidden": True, "stillOnPage": True, "styles": 3, "linked": "http://127.0.0.1:8767/tokens.css", "popout": True, "theme": "dark", "title": "Chord",
             "line": "A minor · 96 bpm", "found": True},
    "history": {"handled": [["click", "chip-1"], ["move", "chip-1"], ["leave"]]},
    "updates": {"chord": "Am", "notes": "A · C · E", "whyAttrs": {"id": "chord-why", "class": "minor"}, "chips": 2,
                "sameHistory": True, "line": "A minor · 96 bpm"},
    "followed": {"line": "C major", "theme": "light", "noTheme": None, "tempo": "C major · 120 bpm"},
    "closed": {"popWin": False, "pressed": "false", "page": POP_PAGE, "same": True, "panelHidden": False,
               "pipEmpty": True, "watching": 0, "chord": "F"},
    "again": {"size": {"width": 420, "height": 250}, "open": True, "chord": "F", "back": True, "popWin": False},
}
POP_LABELS = {
    "noApi hidden": "without the API the button is hidden",
    "open requests": "a double click opens one window",
    "open size": "the first size: the panel's width within 320-480 px, 300 px high",
    "open inPip": "the window holds its own panel",
    "open copy": "the window's panel: the page's parts, then the key and tempo line",
    "open copied": "the window's panel shows what the page's showed",
    "open page": "a note before the page's panel",
    "open panelHidden": "the page's panel hidden meanwhile",
    "open stillOnPage": "the page's panel stays on the page",
    "open styles": "the page's two style elements copied",
    "open theme": "the page's theme copied",
    "open line": "the key and tempo line",
    "open found": "$ finds the page's own elements",
    "history handled": "the copy's last chords clicked, pointed at and left: the page's handlers",
    "updates chord": "a change through $ reaches the copy's chord",
    "updates notes": "a text change reaches the copy's chord's notes",
    "updates whyAttrs": "attributes added and removed on the page: the same on the copy",
    "updates chips": "a chord added to the last chords: in the copy",
    "updates sameHistory": "the copy's last chords keep their element (and their handlers)",
    "updates line": "the copy's own key and tempo line untouched by the mirror",
    "followed line": "the line follows the key, an unknown tempo left out",
    "followed theme": "the theme followed",
    "followed noTheme": "the theme followed back to the system's",
    "closed page": "closed: the note gone, the page as it was",
    "closed panelHidden": "closed: the page's panel shown again",
    "closed pipEmpty": "closed: the copy taken out of the window",
    "closed watching": "closed: nothing watched any more",
    "closed chord": "closed: updates reach the panel on the page",
    "again size": "opened again at the size left",
    "again chord": "opened again: a copy of the panel as it is now",
    "again back": "closed by the window's own button: the page's panel back",
}


def check_popout(answer, verbose):
    problems = []
    ok = total = 0
    for part, fields in POP_EXPECTED.items():
        for k, want in fields.items():
            total += 1
            got = answer[part].get(k)
            if got == want:
                ok += 1
            else:
                label = POP_LABELS.get(f"{part} {k}", f"{part} {k}")
                problems.append(f"{label}: {got!r}, expected {want!r}")
    total += 1
    if answer["size"] == {"width": 420, "height": 250}:
        ok += 1
    else:
        problems.append(f"the size left is remembered: {answer['size']!r}")
    total += 1
    if answer["crossed"] == []:
        ok += 1
    else:
        problems.append(f"elements moved between the page and the window: {answer['crossed']!r}")
    return report("popout", ok, total, " (the chord panel copied to a fake Picture-in-Picture window, mirrored, closed, twice)",
                  problems, verbose)


# ---------- 15. the notes' player ----------
# A soundfont file as gleitz/midi-js-soundfonts writes them (a script, a trailing comma), each note's mp3 made-up bytes
# naming it ("bad": bytes that do not decode), with names that are not notes (C#4, Cb4, H2) and a note that is not
# audio; the site's URLs the page and the guides use
FONT_NOTES = {"A0": "A0", "C4": "C4", "Db4": "Db4", "D4": "bad", "E4": "E4", "B7": "B7", "C#4": "x", "Cb4": "x", "H2": "x"}
FONT_SITE = guide_sounds.SITE
KEYS_URL = f"{FONT_SITE}acoustic_grand_piano-mp3.js"   # the live page's keys by default (fluid/acoustic_grand_piano)
BASS_URL = f"{FONT_SITE}electric_bass_finger-mp3.js"   # its bass as stored below: not on the stand-in site
QUIET = 0.0001


def b64(text):
    return base64.b64encode(text.encode("latin-1")).decode()


def sound_request():
    entries = [f'"{name}": "{guide_sounds.PREFIX}{b64(label)}"' for name, label in FONT_NOTES.items()]
    entries.append('"F4": "not a data URI"')
    font = ('if (typeof(MIDI) === "undefined") var MIDI = {};\nif (typeof(MIDI.Soundfont) === "undefined") MIDI.Soundfont = {};\n'
            "MIDI.Soundfont.electric_piano_1 = {\n" + ",\n".join(entries) + ",\n}\n")
    return {"url": f"{FONT_SITE}electric_piano_1-mp3.js", "other": f"{FONT_SITE}acoustic_grand_piano-mp3.js", "font": font,
            "cut": {"60": b64("cut60")},
            "page": {"keys": KEYS_URL, "stored": {"instrument.bass": "fluid/electric_bass_finger", "soundSource": "samples"}}}


def font_notes(font):
    """{MIDI note: base64 mp3} as scripts/guide_sounds.py reads the file: each MIDI note's name in the soundfont (its
    rule, from the note to the name: the other way round from sound.js's), kept when it is an mp3 data URI."""
    table = guide_sounds.table(font)
    got = {}
    for midi in range(128):
        name = guide_sounds.NAMES[midi % len(guide_sounds.NAMES)] + str(midi // len(guide_sounds.NAMES) - 1)
        if table.get(name, "").startswith(guide_sounds.PREFIX):
            got[str(midi)] = table[name][len(guide_sounds.PREFIX):]
    return got


def rounded(x):
    """Floats to 6 places, all the way down (the times are sums of seconds)."""
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, list):
        return [rounded(v) for v in x]
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    return x


def synth_nodes(midi, t, seconds, peak, voice):
    """The nodes the simple synth makes for a note at `t`: its envelope's gain, then each partial's oscillator and gain."""
    attack, decay, sustain, release, partials = voice
    env = [["set", QUIET, t], ["exp", peak, t + attack]]
    if sustain < 1:
        env.append(["exp", peak * sustain, t + max(attack + 0.012, min(seconds, decay))])
    env.append(["exp", QUIET, t + seconds + release])
    nodes = [{"kind": "gain", "gain": env}]
    for mult, amp, wave in partials:
        nodes += [{"kind": "oscillator", "start": t, "stop": t + seconds + release + 0.05, "type": wave,
                   "frequency": 440 * 2 ** ((midi - 69) / 12) * mult}, {"kind": "gain", "gain": amp}]
    return nodes


PAGE_VOICE = (0.008, 0.5, 0.35, 0.25, [(1, 1, "triangle"), (2, 0.25, "sine")])   # sound.js's default: the live page's
GUIDE_VOICE = (0.02, 0.5, 1, 0.4, [(1, 1, "triangle")])                           # docs/guide_sound.js's OPTIONS


def sample_nodes(name, t, seconds, level, fade):
    return [{"kind": "source", "start": t, "stop": t + seconds + fade + 0.05, "buffer": name},
            {"kind": "gain", "gain": [["set", level, t], ["set", level, t + seconds], ["lin", 0, t + seconds + fade]]}]


def sound_expected(req):
    url, other = req["url"], req["other"]
    peak = 0.15 * (0.4 + 0.6 * min(1, 90 / 110))   # the page's notePeak(90)
    lv = {"synth": 0.12, "sample": 0.06}
    chain = [{"kind": "compressor", "threshold": -24, "knee": 30, "ratio": 12, "attack": 0.003, "release": 0.25},
             {"kind": "gain", "gain": 1.5 ** 2},
             {"kind": "compressor", "threshold": -8, "knee": 0, "ratio": 20, "attack": 0, "release": 0.1},
             {"kind": "gain", "gain": 0.8}]
    a, b = "a", "b"
    return {
        "parsed": font_notes(req["font"]),
        "notFont": "not a soundfont file",
        "soundfonts": {"fluid": FONT_SITE, "musyng": FONT_SITE.replace("FluidR3_GM", "MusyngKite")},
        "engines": {"list": ["own", "smplr"], "none": "own", "asked": "smplr", "other": "own", "noSearch": "own"},
        "first": {"state": "loading", "same": True, "after": "ready", "notes": sorted(int(k) for k in font_notes(req["font"])),
                  "states": ["loading", "ready"], "fetched": [url], "put": [url], "cacheNames": ["transcriptor-sounds-v1"]},
        "kept": {"state": "ready", "fetched": 1},
        "noCache": {"state": "ready", "fetched": 2},
        "beside": {"state": "ready", "notes": [60], "scripts": ["sounds/epiano.js"], "fetched": []},
        "besideMissing": {"state": "ready", "scripts": ["sounds/epiano.js", "sounds/piano.js"], "fetched": [other]},
        "notBeside": {"scripts": 2, "state": "failed"},
        "beforeStart": {"contexts": 0},
        "start": True,
        "resumed": "running",
        "chain": chain,
        "chainTo": [[1], [2], [3], ["destination"]],
        "loading": {"how": "silent", "made": [], "has": False},
        "decoded": {"how": "sample", "made": sample_nodes("C4", 10, 1, 0.06, 0.2), "has": True},
        "delayed": {"how": "sample", "made": sample_nodes("C4", 10.75, 1, 0.06, 0.2),
                    "synth": {"how": "synth", "made": synth_nodes(69, 10.75, 1, 0.12, PAGE_VOICE)},
                    "early": {"how": "late", "then": sample_nodes("B7", 10.75, 1, 0.06, 0.2)},
                    "lateBy": {"how": "late", "then": sample_nodes("A0", 10.5, 0.7, 0.06, 0.2)}},
        # the nearest note held, up to an octave away (A0, 9 half steps below), played faster; further, the synth
        "outside": {"how": "sample", "made": [dict(sample_nodes("A0", 10, 1, 0.06, 0.2)[0], rate=2 ** (9 / 12)), *sample_nodes("A0", 10, 1, 0.06, 0.2)[1:]],
                    "far": {"how": "synth", "made": synth_nodes(5, 10, 1, 0.12, PAGE_VOICE)}},
        "bad": {"how": "late", "then": 0, "again": "synth", "load": False},
        "load": {"has": False, "loaded": True, "after": True},
        "stopped": {"how": "late", "then": 0},
        "failed": {"state": "failed", "how": "synth", "made": ["gain", "oscillator", "gain", "oscillator", "gain"]},
        "retried": {"asked": "loading", "fetched": 2},
        "volume": {"before": 1.5 ** 2, "events": [["target", 4, 10.5, 0.02]]},
        "guideSynth": synth_nodes(69, 10.02, 1.1, 0.22, GUIDE_VOICE),
        "guideLimit": -6,
        "none": {"start": False, "how": "none"},
        "midi": {"none": False, "first": True, "failing": False, "sent": [
            [a, 0xC1, 33, None], [a, 0xB1, 7, 127, None], [a, 0x91, 60, 100, None], [a, 0x81, 60, 0, "timed"],
            [a, 0x91, 62, 100, None], [a, 0x81, 62, 0, "timed"],
            [a, 0xC1, 34, None], [a, 0xB1, 7, 127, None], [a, 0x91, 64, 90, None], [a, 0x81, 64, 0, "timed"],
            [a, 0xB1, 7, 64, None],
            [a, "clear"], [a, 0xB1, 123, 0, None],
            [a, 0xC2, 0, None], [a, 0xB2, 7, 64, None], [a, 0x92, 65, 127, None], [a, 0x82, 65, 0, "timed"],
            [a, 0xB2, 7, 127, None],
            [a, 0x92, 67, 127, None], [a, 0x82, 67, 0, "timed"],
            [a, "clear"], [a, 0xB2, 123, 0, None],
            [b, 0xC2, 0, None], [b, 0xB2, 7, 127, None], [b, 0x92, 69, 100, None], [b, 0x82, 69, 0, "timed"],
            [b, "clear"], [b, 0xB2, 123, 0, None]]},
        "page": {
            "engines": ["own", "smplr"],   # the player asked for by the page's address: ours, smplr's for ?sound-engine=smplr
            "peak": peak, "sampleLevel": 0.5,
            "synth": synth_nodes(64, 10, 0.5, peak, PAGE_VOICE),
            "fetchedOnSynth": 0,
            "loading": {"made": 0, "status": "loading piano…"},
            "fetched": [KEYS_URL], "decoded": ["C4", "E4"],
            "sample": sample_nodes("C4", 10, 0.5, 0.5 * peak, 0.2),
            "failed": {"made": ["gain", "oscillator", "gain", "oscillator", "gain"],
                       "status": "couldn't download finger bass: simple synth instead", "bad": True},
            "midi": {"made": 0, "sent": [[0xC1, 33, None], [0xB1, 7, 127, None], [0x91, 40, 100, None], [0x81, 40, 0, "timed"],
                                         [0xC0, 0, None], [0xB0, 7, 127, None], [0x90, 60, 100, None], [0x80, 60, 0, "timed"]]},
            "midiNone": {"made": ["source", "gain"],
                         "status": "no MIDI output: instruments instead · couldn't download finger bass: simple synth instead"},
            # the replay's queue: keys notes at 10.2, 11.0, 11.6 and 12.4 s (60, 61, 63, 64), a bass note at 11.3 (not
            # shown), 0.5 s long; [start on the audio clock (10 s now), pitch, length]
            "queue": {
                "first": [[10.2, 60, 0.5], [11.0, 61, 0.5]],   # cursor 10: up to 11.5
                "next": [[11.35, 63, 0.5]],                    # cursor 10.25: 11.5 to 11.75, 1.35 s ahead
                "again": [],                                   # cursor 10.3: nothing twice
                "silenced": [[10.5, 61, 0.5], [11.1, 63, 0.5]],   # after a silence, from the cursor (10.5)
                "jumped": [],                                  # cursor 13, past the queue's end: 12.4 skipped
                "faster": [[10.1, 60, 0.25], [10.5, 61, 0.25], [10.8, 63, 0.25], [11.2, 64, 0.25]],   # speed 2: 3 s ahead
                "end": [[10.2, 60, 0.5]],                      # not past the end (10.5)
                "midiAt": [], "midiThen": [[60, None]], "midiJumped": [],   # MIDI: at its time, untimed; a jump skips
            },
            # the replay on its timer alone (no frames): a worker's, every 250 ms, no page timer; 1 s later the cursor
            # at 11 s, queued to the song's end; another speed silences (the queue starts over); 0.5 s at speed 2:
            # 12 s; stopped: no more. With no Worker, the page's own timer, every 250 ms
            "timer": {"periods": [], "worker": ["blob:ticker"],
                      "code": [["setInterval(() => postMessage(0), 250);", "text/javascript"]],
                      "first": [[11, 1, 100]], "speedChange": ["silence"], "faster": [[12, 2, 100]],
                      "stopped": ["silence"], "after": {"queued": [], "t": 12, "playing": None}},
            "noWorker": {"periods": [250], "worker": [],
                         "code": [["setInterval(() => postMessage(0), 250);", "text/javascript"]]},
        },
    }


SOUND_LABELS = {
    "parsed": "the soundfont file read (sound.js's parse against guide_sounds.py's reading)",
    "notFont": "a file that is not a soundfont refused",
    "soundfonts": "the soundfonts' sites",
    "engines": "the engine a page's address asks for: our own unless ?sound-engine=smplr (the smplr trial)",
    "first": "an instrument fetched from the site and kept in the Cache API",
    "kept": "a second player finds the instrument kept (no second fetch)",
    "noCache": "with no Cache API, each player fetches",
    "beside": "the cut file beside the page, tried first (no fetch)",
    "besideMissing": "a cut file missing: the site",
    "notBeside": "no cut file tried without `beside`",
    "beforeStart": "no audio context before start()",
    "start": "start() with Web Audio",
    "resumed": "the context resumed",
    "chain": "the chain: compressor, volume (its square), limiter at -8 dB, trim",
    "chainTo": "the chain's connections",
    "loading": "a note of an instrument still downloading: silent",
    "decoded": "a decoded note: its sample at once (ahead 0), its level, its fade",
    "delayed": "a note given ahead of its time: at its time, sampled, on the synth, decoded before it or after it (shorter)",
    "outside": "a note outside the instrument's range: the nearest note held, up to an octave away, at the note's pitch; further, the synth",
    "bad": "a note that does not decode: nothing then, the synth after",
    "load": "load() and has()",
    "stopped": "a note still decoding when stop() comes: silent",
    "failed": "an instrument that cannot be fetched: the synth",
    "retried": "retry(): an instrument that failed fetched again",
    "volume": "the volume: the gain's square, smoothed",
    "guideSynth": "the guides' synth voice, 20 ms ahead",
    "guideLimit": "the guides' limiter at -6 dB",
    "none": "no Web Audio: start() false, nothing played",
    "midi": "the MIDI output's messages",
    "page": "the live page's notes",
}


def check_sound(request, answer, verbose):
    problems = []
    ok = total = 0
    want = sound_expected(request)
    for k, expected in want.items():
        total += 1
        got = answer.get(k)
        if rounded(got) == rounded(expected):
            ok += 1
            continue
        if isinstance(expected, dict) and isinstance(got, dict):   # name the fields that differ
            for f in expected:
                if rounded(got.get(f)) != rounded(expected[f]):
                    problems.append(f"{SOUND_LABELS[k]}: {f} is {got.get(f)!r}, expected {expected[f]!r}")
        else:
            problems.append(f"{SOUND_LABELS[k]}: {got!r}, expected {expected!r}")
    # A note decoded a moment after it was asked for: its sample started then, for what is left of its length
    total += 1
    late = answer["decoding"]
    then = late["then"]
    end = then[1]["gain"][-1] if len(then) == 2 and isinstance(then[1].get("gain"), list) else None
    if (late["how"] == "late" and late["now"] == 0 and [n["kind"] for n in then] == ["source", "gain"]
            and then[0].get("buffer") == "C4" and then[0].get("start") == 10 and end and end[0] == "lin" and 11.0 < end[2] <= 11.2):
        ok += 1
    else:
        problems.append(f"a note still decoding: {late!r}, expected nothing at once, then its sample, a little shorter")
    # stop() fades what sounds: a sample and a synth note, faded from the time of the call over 0.1 s, their sources stopped then
    total += 1
    faded = answer["stop"]
    sources = [n for n in faded if n["kind"] in ("source", "oscillator")]
    envelopes = [n["gain"] for n in faded if n["kind"] == "gain" and isinstance(n.get("gain"), list)]
    if (len(sources) == 3 and all(abs(n.get("stop", 0) - 10.6) < 1e-9 for n in sources) and len(envelopes) == 2
            and all(rounded(e[-2:]) == [["hold", 10.5], ["lin", 0, 10.6]] for e in envelopes)):
        ok += 1
    else:
        problems.append(f"stop(0.1) at 10.5 s: {faded!r}, expected every source stopped at 10.6 and each note's gain held, then down to 0")
    # release(after, tau) lets go what sounds under a damper: each gain held at the moment and taken to 0 by
    # setTargetAtTime with that time constant, the sources stopped 6 tau later; a later call sooner brings it forward,
    # one later leaves it; a note that would start after the moment is stopped at its start, its gain 0 then
    total += 2
    rel = answer["release"]
    sources = [n for n in rel if n["kind"] in ("source", "oscillator")]
    envelopes = [n["gain"] for n in rel if n["kind"] == "gain" and isinstance(n.get("gain"), list)]
    damped = [["hold", 22.0], ["target", 0, 22.0, 0.3], ["hold", 20.6], ["target", 0, 20.6, 0.09]]
    # the first two sounding (a sample, a synth note): damped at 22 under 0.3, brought forward to 20.6 under 0.09; the
    # third, due at 21, let go at 22 at first, then never started (20.6 comes before it)
    if (len(sources) == 5 and all(abs(n.get("stop", 0) - (20.6 + 6 * 0.09)) < 1e-9 for n in sources[:3])
            and all(n.get("stop") == 21 for n in sources[3:]) and len(envelopes) == 3
            and all(rounded(e[-4:]) == rounded(damped) for e in envelopes[:2])
            and rounded(envelopes[2][-4:]) == rounded([["hold", 22.0], ["target", 0, 22.0, 0.3], ["cancel", 21], ["set", 0, 21]])):
        ok += 1
    else:
        problems.append(f"release(1.5, 0.3) then (0.1, 0.09), (0.2, 0.09) at 20.5 s: {rel!r}, expected the two notes "
                        "sounding held at 22 under tau 0.3, then brought forward to 20.6 under 0.09, the later call ignored, "
                        "their sources stopped at 21.14; the note due at 21 stopped at its start, its gain 0")
    unstarted = answer["releaseUnstarted"]
    src = [n for n in unstarted if n["kind"] == "oscillator"]
    env = [n["gain"] for n in unstarted if n["kind"] == "gain" and isinstance(n.get("gain"), list)]
    if len(src) == 2 and all(n.get("stop") == 21.5 for n in src) and env and rounded(env[0][-2:]) == [["cancel", 21.5], ["set", 0, 21.5]]:
        ok += 1
    else:
        problems.append(f"release before a note starts: {unstarted!r}, expected it stopped at its start (21.5), its gain 0 then")
    return report("sound", ok, total, " (sound.js on stand-ins: the parser, the cache, both sources, the synth, the "
                  "MIDI output; the live page's notes queued at their time on a timer, its engine from its address; "
                  "release under a damper)", problems, verbose)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-v", "--verbose", action="store_true", help="every disagreement and exception")
    ap.add_argument("--page", type=Path, default=PAGE, help="another copy of the page (default: %(default)s)")
    ap.add_argument("--view", type=Path, default=VIEW, help="another copy of the view's drawing (default: %(default)s)")
    args = ap.parse_args()
    node = shutil.which("node")
    if not node:
        print("Node is not installed (no node on PATH): the page's code is not checked")
        sys.exit(0)
    start = time.perf_counter()
    keys = [key_of(t, name) for name in scales.SCALES for t in range(12)]
    placed = [{**k, "base": base} for k in keys for base in sorted({36 + k["tonic"], 36})]
    c_major = next(k for k in keys if k["tonic"] == 0 and k["scale_name"] == "major")
    chords = [{"name": n, "root": r, "minor": m} for n, r, m in SEQUENCE]
    some = ("C major", "A minor", "A minor + leading tone", "A harmonic minor", "D Dorian", "B Locrian", "C whole tone")
    listed = keys + made_up_keys()   # the lists of chords and the degrees: also on made-up scales
    request = {
        "numerals": listed, "bases": BASES, "rotations": ROTATIONS, "triangles": keys, "compaction": placed,
        "sequence": {"key": c_major, "base": 36, "chords": chords},
        "untouched": {"keys": [{**k, "base": 36 + k["tonic"]} for k in keys if k["id"] in some]
                      + [{"tonic": None, "scale": [], "names": None, "key": "–", "base": 48}],
                      "chords": [None] + chords[:5]},
        "youtube": list(LINKS),
        "falling": {"width": STRIP_WIDTH, "pitches": STRIP_PITCHES, "road": ROAD, "aheads": AHEADS},
        "keysync": keysync_request(),
        "padsync": padsync_request(),
        "keyread": keyread_request(),
        "sound": sound_request(),
    }
    answer = run_node(node, args.page, args.view, request)
    chords = {k["id"]: {(t["root"], t["kind"]) for t in got["triads"]} for k, got in zip(keys, answer["numerals"])}
    passed = [
        check_numerals(listed, answer["numerals"], args.verbose),
        check_degrees(listed, answer["degrees"], args.verbose),
        check_pads(answer["pads"], args.verbose),
        check_triangles(keys, chords, answer["triangles"], args.verbose),
        check_compaction(placed, answer["compaction"], args.verbose),
        check_sequence(answer["sequence"], args.verbose),
        check_untouched(answer["untouched"], args.verbose),
        check_lights(answer["lights"], args.verbose),
        check_keysync(request["keysync"], answer["keysync"], args.verbose),
        check_padsync(answer["padsync"], args.verbose),
        check_keyread(answer["keyread"], args.verbose),
        check_handover(answer["handover"], args.verbose),
        check_devices(answer["devices"], args.verbose),
        check_youtube(answer["youtube"], args.verbose),
        check_falling(answer["falling"], args.verbose),
        check_popout(answer["popout"], args.verbose),
        check_sound(request["sound"], answer["sound"], args.verbose),
    ]
    node_s = ", ".join(f"{k} {v / 1000:.1f}" for k, v in answer["ms"].items())
    print(f"{sum(passed)}/{len(passed)} parts pass ({time.perf_counter() - start:.1f} s; in Node, s: {node_s})")
    sys.exit(len(passed) - sum(passed))


if __name__ == "__main__":
    main()


