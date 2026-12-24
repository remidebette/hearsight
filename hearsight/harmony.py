"""Chord and key estimation from note events.

Works on the note-on / note-off events of the live engine (hearsight/live_piano.py), not on
audio, so it inherits the model's note accuracy but needs no extra model.

BeatChordTracker decides the chord once per beat (see hearsight/rhythm.py), from the notes
struck or sounding during that beat:
  - pitch-class profile matched against chord templates, with a bonus when the bass is the
    root, a penalty for rare chord types (aug, dim, sus2...) and for missing chord tones;
  - the shown chord changes only if the new one is clearly better, with a lower bar at the
    start of a loop or bar, where chords usually change; the lead of a new root adds up over
    consecutive beats, so a real change wins at once or keeps winning while a passing bass note
    or a riff that leads for one beat is forgotten;
  - a chord whose notes are a subset of the shown one (C5 while C is shown) does not replace it;
  - a beat with only bass notes keeps the chord if the bass belongs to it, otherwise it shows
    "X (bass)" until the rest of the chord is heard.

KeyTracker: Krumhansl-Kessler major/minor profiles (KK_MAJOR, KK_MINOR: the commonly tabulated values, which
the 1982 paper shows only as a graph) on a long-term, decaying note histogram,
plus how well the recent chords fit each key (tonic and dominant chords count extra). With the
key it chooses a scale (hearsight/scales.py: the natural minor with its G♯ leading tone added or not,
harmonic minor, the modes, Phrygian dominant, pentatonic...), shows it (a minor key's as the natural
minor's seven notes, its leading tone and raised 6th added beside them: scales.shown), spells it (D♭
rather than C♯ in flat keys, C♯ in D minor) and reports the notes actually heard.
"""

import math
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np
import numpy.typing as npt

from hearsight import modes, scales
from hearsight.theory import NoteRole
from hearsight.pitch import (FIFTH, FLAT_FIFTH, FLAT_NAMES, MINOR_THIRD, SHARP_FIFTH, SHARP_NAMES, Interval, Kind, Pitch,
                            PitchClass, Quality, ScaleName, Tonality, between, chord_notes, interval, pc, semitones,
                            tones_of, triad, up, upward)
# The chord tables live with the other words of the theory (hearsight/pitch.py), and are read from here too
from hearsight.pitch import CHORDS as CHORDS, EXTENDED as EXTENDED, chord_tones as chord_tones

# Keys written with flats: F B♭ E♭ A♭ D♭ G♭ major, and their relative minors, a minor third below (pitch
# classes of the 12-note octave, as are the profiles below)
FLAT_MAJOR = set(map(PitchClass, (5, 10, 3, 8, 1, 6)))
FLAT_MINOR = {up(t, interval(-MINOR_THIRD)) for t in FLAT_MAJOR}

MATCHED = [q for q in CHORDS if q != " (bass)"]
# Rare in pop/rock: they need clearer evidence
RARITY = {"aug": 0.10, "dim": 0.06, "dim7": 0.08, "m7♭5": 0.06, "sus2": 0.05, "add9": 0.04, "5": 0.04, "m6": 0.03}

# The key profiles of C. L. Krumhansl and E. J. Kessler, "Tracing the Dynamic Changes in Perceived Tonal Organization
# in a Spatial Representation of Musical Keys", Psychological Review 89/4 (1982): how well each of the 12 notes fits a
# major or minor key, C first. The paper shows them only as a graph (Fig. 2, p. 343) and prints no numbers; these are
# the values commonly tabulated, which agree with that graph. Where the table comes from is not among the sources read
# here: R. Cohn's review of Lerdahl (Music Theory Spectrum 29/1, 2007, p. 111) quotes two of them, F 3.53 and D 3.52
# in C minor, from Krumhansl 1990, p. 30, as Cohn cites it (not read here).
KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
# Sharps or flats in the key signature of each major scale, by tonic: the key k fifths above C has k sharps, the
# key k fifths below k flats (F♯ and G♭, 6 either way, are one key here)
ACCIDENTALS = {up(PitchClass(0), interval(way * k * FIFTH)): k for k in range(7) for way in (1, -1)}
# How a scale is named with its tonic: every scale of a minor key's family is "minor" (scales.shown)
TONALITY_NAMES: dict[str, str] = {name: "minor" for name in scales.MINOR_FAMILY}
HOME_SHARE = 1.5  # the home chord: the first chord, heard this many times more than any other


@dataclass(frozen=True)
class Chord:
    root: PitchClass
    quality: Quality  # key of CHORDS
    bass: PitchClass  # of the lowest note

    @property
    def pitch_classes(self) -> set[PitchClass]:
        return {up(self.root, i) for i in CHORDS[self.quality]}

    def name(self, flats: bool = False, names: list[str] | None = None) -> str:
        names = names or (FLAT_NAMES if flats else SHARP_NAMES)
        text = names[self.root] + self.quality
        if self.bass != self.root and self.bass in self.pitch_classes:
            text += "/" + (self._bass_name(names) or names[self.bass])
        return text

    def _bass_name(self, names: list[str]) -> str | None:
        """The bass written as the chord tone it is, from the root's letter: Emaj7/D♯ (its 7th),
        C♯/G♯ (its 5th), Caug/G♯ (its ♯5), Cdim/G♭ (its ♭5)."""
        above = between(self.root, self.bass)
        degree = scales.DEGREE[above]  # as a scale's note above its tonic: a 4th for the tritone, a 6th for 8
        if above in (FLAT_FIFTH, SHARP_FIFTH) and FIFTH not in CHORDS[self.quality]:
            degree = 5  # ♭5 / ♯5 in a chord without a 5th (with one, ♯11 / ♭13)
        return scales.degree_name(self.bass, names[self.root], degree)


@dataclass(frozen=True)
class Key:
    tonic: PitchClass
    minor: bool

    @property
    def flats(self) -> bool:
        return self.tonic in (FLAT_MINOR if self.minor else FLAT_MAJOR)

    def name(self) -> str:
        names = FLAT_NAMES if self.flats else SHARP_NAMES
        return f"{names[self.tonic]} {'minor' if self.minor else 'major'}"


def chord_score(profile: npt.NDArray[np.float64], root: PitchClass, quality: Quality,
                bass: PitchClass | None) -> np.float64:
    pcs = [up(root, i) for i in CHORDS[quality]]
    inside: np.float64 = profile[pcs].sum()
    missing: np.int64 = sum(profile[pc] < 0.10 for pc in pcs)  # a chord tone needs real weight
    return (inside - 0.6 * (1 - inside) - 0.15 * missing - 0.05 * (len(pcs) - 3) - RARITY.get(quality, 0)
            + (0.08 if bass == root else 0.03 if bass in pcs else 0.0))


def best_chord(profile: npt.NDArray[np.float64], bass: PitchClass | None) -> tuple[np.float64, Chord]:
    """(score, Chord) of the best template for a normalized 12-bin profile."""
    score, chord = max(((chord_score(profile, r, q, bass), Chord(r, q, bass if bass is not None else r))
                        for q in MATCHED for r in map(PitchClass, range(12))), key=lambda s: s[0])
    return score, on_bass(chord)


def on_bass(chord: Chord) -> Chord:
    """A diminished or suspended triad over another bass, named from the bass when a chord on the
    bass has the same notes, or all of them but its 5th (often left out): Adim/C → Cm6 (C E♭ A,
    no G), Dsus4/G → Gsus2. Other chords keep their inversions (Gm/B♭, not B♭6 without its 5th;
    Am7/C, not C6: real charts mostly keep those names)."""
    if chord.bass == chord.root or chord.quality not in ("dim", "sus2", "sus4"):
        return chord
    notes = chord.pitch_classes
    fits = [q for q in MATCHED if q != "5"
            and set(chord_notes(chord.bass, q)) - ({up(chord.bass, FIFTH)} - notes) == notes]
    return Chord(chord.bass, min(fits, key=lambda q: len(CHORDS[q])), chord.bass) if fits else chord


OFF_BEAT = 0.5  # weight of a note struck off the beat (see NoteStore.span)


class NoteEvent(Protocol):
    """What NoteStore reads from a note event (hearsight/live_piano.py NoteEvent)."""

    @property
    def kind(self) -> str: ...  # "on" or "off"
    @property
    def pitch(self) -> Pitch: ...
    @property
    def velocity(self) -> float: ...
    @property
    def time(self) -> float: ...  # onset or offset


class NoteStore:
    """Recent notes with onset, offset (None while sounding), pitch and weight."""

    def __init__(self, keep_s: float = 12.0) -> None:
        self.keep = keep_s
        # [onset, offset or None, pitch, weight]: lists of mixed types, as add() closes a note in place
        self.notes: list[list[Any]] = []

    def add(self, events: Iterable[NoteEvent], now: float) -> None:
        for e in events:
            if e.kind == "on":
                self.notes.append([e.time, None, e.pitch, (max(e.velocity, 20) / 127) ** 0.5])
            else:
                for n in reversed(self.notes):
                    if n[2] == e.pitch and n[1] is None:
                        n[1] = e.time
                        break
        self.notes = [n for n in self.notes if now - n[0] < self.keep]

    def struck_low(self, t: float, within: float = 0.08) -> float:
        """Weight of the bass-register notes (below G3) struck within `within` s of time t."""
        weight: float = sum(w for onset, _, pitch, w in self.notes if pitch < 55 and abs(onset - t) < within)
        return weight

    def span(self, t0: float, t1: float) -> tuple[npt.NDArray[np.float64], PitchClass | None, bool, bool]:
        """Pitch-class profile, bass, and whether non-bass notes were struck, for [t0, t1).

        Struck in the span: full weight plus a bonus (half of both when struck after the first
        third of the beat). Sounding from before: half weight, by overlap.
        A released note rings at least 0.3 s (piano and Rhodes notes are often closed early).
        """
        profile = np.zeros(12)
        struck: list[tuple[Pitch, float]] = []  # (pitch, weight)
        sounding: list[tuple[Pitch, float]] = []
        held: list[tuple[Pitch, float]] = []
        for onset, offset, pitch, w in self.notes:
            if onset >= t1:
                continue
            end = max(offset if offset is not None else t1, onset + 0.3)
            overlap = min(end, t1) - max(onset, t0)
            if overlap <= 0:
                continue
            here = onset >= t0 - 0.08  # the beat grid can land a little after the attack
            # A note struck in the second part of the beat (a passing note, a melody's eighth)
            # counts less than one struck on it
            off = OFF_BEAT if here and onset > t0 + 0.35 * (t1 - t0) else 1.0
            profile[pc(pitch)] += off * (w * (1.0 if here else 0.5) * overlap / (t1 - t0) + (0.5 * w if here else 0))
            (struck if here else sounding).append((pitch, w))
            if not here and overlap >= 0.5 * (t1 - t0):
                held.append((pitch, w))  # struck earlier, still sounding through most of the beat
        # Bass: lowest struck note, or a lower note held under it (arpeggio over a held bass)
        low = sorted(struck + held) if struck else sorted(sounding)
        # The model sometimes adds a quieter phantom an octave below a struck note: skip it as
        # bass, but only if another bass-register note remains to take its place
        loudest = max((w for _, w in low), default=0) ** 2
        while (len(low) > 1 and low[1][0] < 55 and any(p == low[0][0] + 12 for p, _ in low)  # 12: an octave up
               and low[0][1] ** 2 < 0.9 * loudest):
            low = low[1:]
        bass = pc(low[0][0]) if low else None
        pitches = [p for p, _ in struck]
        upper_struck = any(p >= 55 for p in pitches) or (len(pitches) >= 2 and len({pc(p) for p in pitches}) >= 2)
        return profile, bass, bool(pitches), upper_struck


class BeatChordTracker:
    def __init__(self, min_energy: float = 0.25, margin: float = 0.50, margin_at_start: float = 0.15) -> None:
        self.min_energy, self.margin, self.margin_at_start = min_energy, margin, margin_at_start
        self.chord: Chord | None = None
        self.silent = 0
        # (root, summed lead over the shown chord) of the chord gaining
        self.challenger: tuple[PitchClass, float] | None = None

    def on_beat(self, profile: npt.NDArray[np.float64], bass: PitchClass | None, any_struck: bool, upper_struck: bool,
                at_start: bool) -> bool:
        """Decide the chord for one beat. Returns True if the shown chord changed."""
        energy = profile.sum()
        if energy < self.min_energy:
            self.silent += 1
            if self.silent >= 2 and self.chord is not None:
                self.chord = None
                return True
            return False
        self.silent = 0
        p = profile / energy
        old = self.chord

        # The inversion (slash bass) is set when a chord starts; within the chord, a moving bass
        # (broken chords, walking bass) changes it only at the start of a bar or loop
        if any_struck and not upper_struck and bass is not None:
            # Only bass notes struck in this beat
            if old is not None and old.quality != " (bass)" and bass in old.pitch_classes:
                if at_start:
                    self.chord = Chord(old.root, old.quality, bass)  # same chord, maybe a new slash bass
            elif old is None or bass != old.bass:
                self.chord = Chord(bass, " (bass)", bass)
            return self.chord != old

        score, best = best_chord(p, bass)
        if old is None or old.quality == " (bass)":
            self.chord = best
        elif best.pitch_classes <= old.pitch_classes:
            if at_start and bass is not None and bass in old.pitch_classes:
                self.chord = Chord(old.root, old.quality, bass)
        else:
            # The lead of the best chord over the shown one adds up over consecutive beats while
            # the same root leads: a real change wins at once or keeps winning, a passing bass
            # note or a riff leads for a beat and is forgotten
            gain = score - chord_score(p, old.root, old.quality, bass)
            if self.challenger is not None and self.challenger[0] == best.root:
                gain += self.challenger[1]
            self.challenger = (best.root, gain) if gain > 0 else None
            if gain > (self.margin_at_start if at_start else self.margin):
                self.chord, self.challenger = best, None
        if self.chord != old and self.chord is not None and self.chord.root != (old.root if old else None):
            self.challenger = None
        return self.chord != old


SUSPENDED = semitones(2, 5)  # a 2nd or a 4th in place of the 3rd: sus2, sus4


def chord_kind(quality: str) -> Kind | None:
    """What a chord says about the key's mode (KeyTracker; also the triad a chord is scored on): its
    triad (pitch.triad), major, minor or diminished. No say (None) for an augmented triad (its notes
    divide the octave in equal major thirds: the same notes on three roots), for a chord with neither
    a 3rd nor a note in its place (a power chord, a bass alone), and for a text that is no quality. A suspended chord (sus2,
    sus4) counts as major, although it has no 3rd. The numeral's reading is theory.kind."""
    tones = tones_of(quality)
    if tones is None:
        return None
    kind = triad(tones)
    if kind is None:
        return "maj" if set(SUSPENDED) & set(tones) else None
    return None if kind == "aug" else kind


EXTENSION_INTERVALS = semitones(2, 5, 6, 9)  # 9th, 11th, ♯11th, 13th (or 6th)
# Basic chord -> [(extension intervals heard, extended name)], the most specific first. A 13 implies
# the 7th (on a triad the same note is a 6th), and a natural 11 on a major or dominant chord makes
# a sus chord, not an extension: it is never offered.
EXTENSION_RULES: dict[Quality, list[tuple[set[int], Quality]]] = {
    "": [({2, 9}, "6/9"), ({9}, "6"), ({2}, "add9")],
    "6": [({2}, "6/9")],
    "m": [({2}, "madd9"), ({9}, "m6")],
    "7": [({9}, "13"), ({2}, "9")],
    "maj7": [({9}, "maj13"), ({2, 6}, "maj9♯11"), ({6}, "maj7♯11"), ({2}, "maj9")],
    "m7": [({5}, "m11"), ({2}, "m9")],
}


def extend(quality: Quality, heard: Iterable[Interval]) -> Quality:
    """The extended name of a basic chord quality given the extension intervals heard over it
    ("7" + {9} -> "13"), or the quality itself."""
    for needed, name in EXTENSION_RULES.get(quality, []):
        if needed <= set(heard):
            return name
    return quality


def extensions_of(quality: Quality) -> set[Interval]:
    """The colour tones of a chord name, as intervals ("13" -> {9}, "maj9♯11" -> {2, 6}, "m7" -> set())."""
    sixths: dict[Quality, Quality] = {"6": "", "m6": "m", "6/9": ""}
    base = sixths.get(quality)
    if base is not None:
        return set(chord_tones(quality)) - set(CHORDS[base])
    if quality in EXTENDED:
        basics: dict[Quality, Quality] = {"add9": "", "madd9": "m", "9": "7", "13": "7", "maj9": "maj7", "maj13": "maj7",
                                          "maj7♯11": "maj7", "maj9♯11": "maj7", "m9": "m7", "m11": "m7"}
        basic = basics[quality]
        return set(EXTENDED[quality]) - set(CHORDS[basic])
    return set()


class KeyTracker:
    """Key from notes (Krumhansl-Kessler) and from chords (which keys they fit, tonic and dominant).

    Notes alone confuse relative keys (C major and A minor use the same notes); the chords
    decide: a C major key has C and G chords, an A minor key has Am and E.

    Two levels, because a song's tonality almost never changes:
      estimate  the best key on the evidence so far, re-scored every beat
      key       the tonality shown: set once `settle_s` of music agree on an estimate for
                `agree_s`, then changed only when another key leads it by `switch_margin`
                for `switch_s` without interruption (a modulation, not a borrowed chord)
    """

    def __init__(self, tau_s: float = 60.0, settle_s: float = 8.0, agree_s: float = 3.0, switch_s: float = 15.0,
                 switch_margin: float = 0.1) -> None:
        self.tau = tau_s
        self.settle_s, self.agree_s = settle_s, agree_s
        self.switch_s, self.switch_margin = switch_s, switch_margin
        # Note weight per beat (struck and sounding, see NoteStore.span): how long notes sound,
        # not how often they are struck, so a repeated bass note does not outweigh a held chord
        self.hist: npt.NDArray[np.float64] = np.zeros(12)  # decaying, for the key
        self.total: npt.NDArray[np.float64] = np.zeros(12)  # whole session, for the summary
        self.chords: dict[tuple[PitchClass, Kind], float] = {}  # (root, kind) -> decaying beat count
        self.first_chord: tuple[PitchClass, Kind] | None = None  # music often starts on its tonic chord
        self.time = 0.0
        self.start: float | None = None  # time of the first beat with music
        self.estimate: Key | None = None
        self.estimate_since: float | None = None
        self.key: Key | None = None
        self.challenger: Key | None = None
        self.challenger_since: float | None = None
        self.changes = 0  # tonality changes after the first one, for tests
        self.spelling: list[str] | None = None  # names of the 12 pitch classes, fixed with the committed key
        self.choice: Tonality | None = None  # (tonic, scale name) chosen, fixed with the key (see scales.py)
        self.choice_minor: bool | None = None  # whether it was chosen for a minor key (the key's, or the home chord's)
        self.set_challenger: Tonality | None = None
        self.set_challenger_since: float | None = None

    def _decay(self, t: float) -> None:
        if t > self.time:
            f = math.exp(-(t - self.time) / self.tau)
            self.hist *= f
            for k in self.chords:
                self.chords[k] *= f
            self.time = t

    def add_beat(self, profile: npt.NDArray[np.float64], chord: Chord | None, t: float) -> None:
        """One beat: its pitch-class profile and the chord decided for it."""
        self._decay(t)
        self.hist += profile
        self.total += profile
        kind = chord_kind(chord.quality) if chord else None
        if kind:
            assert chord is not None  # a kind comes from a chord
            self.chords[(chord.root, kind)] = self.chords.get((chord.root, kind), 0.0) + 1.0
            if self.first_chord is None:
                self.first_chord = (chord.root, kind)
        if self.start is None and profile.sum() > 0:
            self.start = t
        self._update(t)

    def _chord_fit(self, tonic: PitchClass, minor: bool) -> float:
        total = sum(self.chords.values())
        if total < 2:
            return 0.0
        fit = 0.0
        for (root, kind), w in self.chords.items():
            off = between(tonic, root)
            if (off, kind) in modes.key_chords(minor):  # the key's chords (a minor key's with its V and vii°)
                fit += w
            if off == 0 and kind == ("min" if minor else "maj"):
                fit += w  # the tonic chord
            if off == 7 and kind == "maj":
                fit += w  # the dominant (G for C major, E for A minor)
        fit /= total
        if self.first_chord == (tonic, "min" if minor else "maj"):
            fit += 0.15
        return fit

    def _update(self, t: float) -> None:
        if self.hist.sum() < 3:
            return
        scores = {Key(k, m): float(np.corrcoef(self.hist, np.roll(prof, k))[0, 1]) + self._chord_fit(k, m)
                  for k in map(PitchClass, range(12)) for m, prof in ((False, KK_MAJOR), (True, KK_MINOR))}
        best = max(scores, key=scores.__getitem__)
        if best != self.estimate:
            self.estimate, self.estimate_since = best, t
        if self.key is None:
            # First tonality: enough music, and the estimate has held for a while
            assert self.start is not None and self.estimate_since is not None  # music heard, an estimate made
            if t - self.start >= self.settle_s and t - self.estimate_since >= self.agree_s:
                self._commit(best)
            return
        if best != self.key and scores[best] - scores[self.key] > self.switch_margin:
            if best != self.challenger:
                self.challenger, self.challenger_since = best, t
            elif self.challenger_since is not None and t - self.challenger_since >= self.switch_s:
                self._commit(best)
                self.challenger = None
                self.changes += 1
            return
        self.challenger = None
        # Same key: the scale may still be corrected (e.g. committed before a chord with a new
        # note was heard), by the same rule: the better scale must hold for `switch_s`
        better = self._choose(self.key)
        if better != self.choice:
            if better != self.set_challenger:
                self.set_challenger, self.set_challenger_since = better, t
            elif self.set_challenger_since is not None and t - self.set_challenger_since >= self.switch_s:
                self._show(better)
                self.set_challenger = None
        else:
            self.set_challenger = None

    def _commit(self, key: Key) -> None:
        """Show `key`, and freeze what goes with it until the next change: its scale and the
        spelling (see _choose)."""
        self.key = key
        self._show(self._choose(key))
        self.set_challenger = None

    def home(self) -> tuple[PitchClass, bool] | None:
        """(root, minor) of the chord the music rests on, when it is not the key's tonic: the
        first chord, heard HOME_SHARE times more than any other (E in E Phrygian dominant,
        which the key profiles call A minor). None otherwise."""
        if not self.chords or self.first_chord is None or self.key is None:
            return None
        ranked = sorted(self.chords.items(), key=lambda kv: -kv[1])
        (root, kind), w = ranked[0]
        runner_up = ranked[1][1] if len(ranked) > 1 else 0.0
        if (root, kind) != self.first_chord or root == self.key.tonic or kind not in ("maj", "min"):
            return None
        # A song that starts on and dwells on the IV of a major key or the ♭VI of a minor key (C
        # minor songs opening on A♭) is in that key: a Lydian home is rare
        lydian = between(self.key.tonic, root) == (8 if self.key.minor else 5) and kind == "maj"
        return (root, kind == "min") if w >= HOME_SHARE * runner_up and not lydian else None

    def _choose(self, key: Key) -> Tonality:
        """(tonic, scale name) shown with `key`: the key's tonic (or the home chord's root) and
        the scale that best fits the notes heard (scales.choose)."""
        share = self.total / max(self.total.sum(), 1e-9)
        tonic, minor = self.home() or (key.tonic, key.minor)
        heard_s = self.time - self.start if self.start is not None else 0.0
        return tonic, scales.choose(share, tonic, minor, heard_s)

    def _show(self, choice: Tonality) -> None:
        """Show a scale and spell it: flats or sharps from the nearest key signature, the other
        notes by their degree above the tonic (C♯ rather than D♭ in D harmonic minor; see
        scales.spell). The spelling is the scale chosen's, its added notes included (scales.shown)."""
        self.choice = choice
        notes = scales.pcs(*choice)
        assert self.key is not None  # called once a key is committed
        self.choice_minor = (self.home() or (self.key.tonic, self.key.minor))[1]  # as _choose reads it
        relative_major = self.key.tonic if not self.key.minor else up(self.key.tonic, Interval(3))
        parent = scales.diatonic_parent(notes, prefer=relative_major)
        self.spelling = scales.spell(notes, parent in FLAT_MAJOR, SHARP_NAMES, FLAT_NAMES, choice[0], parent)

    def names_for(self, root: PitchClass, quality: str) -> list[str]:
        """The key's `names`, the chord's root on the letter of its degree (scales.root_names): C♯dim, ♯i°, in C."""
        if not self.key or self.choice is None:
            return self.names
        return scales.root_names(root, quality, PitchClass(int(self.choice[0])), self.scale, self.names)

    def tonality(self) -> str | None:
        """The shown tonality, its tonic and scale: "E♭ minor" (harmonic and melodic minor too, shown as the
        natural minor), "C major", "D Dorian", "E Phrygian dominant"... or None before a key is set."""
        if self.key is None:
            return None
        assert self.choice is not None  # set with the key
        tonic, name = self.choice
        return f"{self.names[tonic]} {TONALITY_NAMES.get(name, name)}"

    def _shown(self) -> tuple[list[PitchClass], list[tuple[PitchClass, NoteRole]]]:
        """(scale, added notes) shown for the choice (scales.shown), or ([], []) before a key is set."""
        if self.key is None or self.choice is None:
            return [], []
        minor = self.key.minor if self.choice_minor is None else self.choice_minor
        return scales.shown(*self.choice, minor)

    @property
    def scale(self) -> list[PitchClass]:
        """Pitch classes of the shown scale (frozen with the key): a minor key's family as the natural minor's
        seven, A B C D E F G in A minor whatever was chosen; [] before a key is set."""
        return self._shown()[0]

    @property
    def added(self) -> list[tuple[PitchClass, NoteRole]]:
        """The notes shown beside the scale, each with its role: [(G♯, "leading tone")] in A minor with its
        leading tone heard; [] for other scales and before a key is set."""
        return self._shown()[1]

    @property
    def leans(self) -> ScaleName | None:
        """The form of minor the added notes lean towards (scales.leans): "harmonic minor" for G♯ alone in A
        minor, "melodic minor" for F♯ and G♯, else None. Words beside the key; the tonality stays "minor"."""
        return scales.leans(self.choice[0], self.added) if self.choice is not None else None

    @property
    def altered(self) -> list[PitchClass]:
        """Notes of the shown scale outside plain major / natural minor (F♯ in A Dorian, F in E Phrygian
        dominant), or []: none in a minor key's family, whose other notes are added instead."""
        if self.key is None or self.choice is None:
            return []
        tonic, name = self.choice
        scale = self.scale
        return [] if scale != scales.pcs(tonic, name) else scales.altered(tonic, name)

    @property
    def names(self) -> list[str]:
        """Spelling of the shown scale: fixed when the key is committed and kept until it
        changes; before that, from the 7-note set closest to the notes so far."""
        if self.spelling is not None:
            return self.spelling
        parent = self._best_parent()
        if parent is not None:
            return FLAT_NAMES if parent in FLAT_MAJOR else SHARP_NAMES
        return FLAT_NAMES if self.key and self.key.flats else SHARP_NAMES

    def _set_fits(self) -> dict[PitchClass, np.float64] | None:
        """{parent: fit} for the 12 diatonic sets: share of notes heard inside minus outside."""
        share = self.total / max(self.total.sum(), 1e-9)
        if share.sum() == 0:
            return None
        fits: dict[PitchClass, np.float64] = {}
        for parent in map(PitchClass, range(12)):
            scale = scales.major_on(parent)
            fits[parent] = sum(share[pc] for pc in scale) - sum(share[pc] for pc in range(12) if pc not in scale)
        return fits

    def _best_parent(self) -> PitchClass | None:
        """Tonic of the major scale whose 7 notes best cover the notes heard (fewer accidentals
        on a tie), or None."""
        fits = self._set_fits()
        if fits is None:
            return None
        return max(fits, key=lambda p: (fits[p], -ACCIDENTALS[p]))

    def notes_heard(self, min_share: float = 0.03) -> list[tuple[str, float]]:
        """[(name, share)] of pitch classes, most frequent first."""
        share = self.total / max(self.total.sum(), 1e-9)
        return [(self.names[pc], float(share[pc])) for pc in np.argsort(share)[::-1] if share[pc] >= min_share]

    def scale_text(self) -> str | None:
        """The shown scale's notes from the tonic, the notes added beside it with the form they lean towards
        (scales.added_words), and the other notes heard outside them: "A B C D E F G, with G♯ (leading tone, as
        in harmonic minor)", "A B C D E F G, with F♯ G♯ (raised 6th and 7th, as in melodic minor), also D♯", or
        None before a key is set."""
        if self.key is None:
            return None
        assert self.choice is not None  # set with the key
        tonic = self.choice[0]
        n = self.names
        scale, added = self._shown()
        text = " ".join(n[p] for p in upward(scale, tonic))
        if added:
            text += f", with {' '.join(n[p] for p, _ in added)} ({scales.added_words(added, self.leans)})"
        share = self.total / max(self.total.sum(), 1e-9)
        beside = set(scale) | {p for p, _ in added}
        outside = [n[pc] for pc in np.argsort(share)[::-1] if pc not in beside and share[pc] >= 0.03]
        return text + (f", also {' '.join(outside)}" if outside else "")
