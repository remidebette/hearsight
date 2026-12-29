"""Study analysis: a whole song's notes at once -> beats, bars, chords, key, loop.

The live Analyzer (hearsight/analysis.py) decides as the music arrives and can't take back what it
showed. When the whole song is known (study mode, a file, a reference MIDI), every decision can
use the past and the future:

  tempo    autocorrelation of the onset train over the whole song (bass notes weigh more), with
           the live tracker's tempo prior; then beats by dynamic programming (Ellis 2007): the beat
           sequence that best lands on onsets while keeping the period, so drift and gaps are
           bridged and the phase is chosen once for the whole song;
  chords   segments of 1-8 beats by dynamic programming: each segment is one chord, scored as the
           live tracker scores a beat (harmony.chord_score: the 15 chord types, plus 9th, 11th
           and 13th chords) but on the summed notes of all its beats, with the bass of its first
           beat; each segment costs CHANGE, less on a bar's first beat. Judged over its whole
           length, a chord is held through a moving bass or a riff (judged beat by beat, the
           chord followed them), and it changes where the harmony really moves;
  bars     the bar length (2, 3 or 4 beats) and its first beat: where chords change and bass notes
           are struck most (chords are labelled again once the bars are known);
  key      KeyTracker's evidence (Krumhansl-Kessler on the notes, the chords' fit) over the whole
           song, with its scale and spelling (hearsight/scales.py);
  loop     per beat, the chords' local repeat length (the smallest period over which the roots
           around it repeat).

With `grid` (beat times, beat in bar, beats per bar), the beats and bars are taken as given (a
reference MIDI's own), so only the chords and the key are estimated. With `key` (a harmony.Key from
a model that heard the recording), the key is taken as given too, and the notes choose its scale.

Also the musical summaries the study report (scripts/study_report.py) shows: chords per bar with
their extensions from the notes, sections from repeated chord blocks, the bass line's role, and
which instruments carry the harmony.
"""

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import NotRequired, Protocol, TypedDict, cast

import numpy as np
import numpy.typing as npt

from hearsight import harmony
from hearsight.harmony import CHORDS, MATCHED, Chord, Key, KeyTracker, extend
from hearsight.pitch import Interval, Pitch, PitchClass, Quality, between, pc, up
from hearsight.theory import NoteRole

FPS = 100
CHANGE = 0.6  # cost of each chord segment (score units of harmony.chord_score, times beats)
CHANGE_AT_BAR = 0.04  # for a segment starting on a bar's first beat
NO_CHORD = -0.2  # score of "no chord" on a beat with notes; silent beats score it 0


class Note(Protocol):
    """What the study reads from a note (hearsight/reference.py Note)."""

    @property
    def onset(self) -> float: ...  # seconds
    @property
    def offset(self) -> float: ...
    @property
    def pitch(self) -> Pitch: ...
    @property
    def velocity(self) -> float: ...
    @property
    def track(self) -> str: ...
    @property
    def family(self) -> str: ...  # "bass", "voice", "keys"... (reference.family)
    @property
    def between(self) -> bool: ...  # it rests between two pitches (a quarter tone): no pitch class counts it


@dataclass
class Study:
    beats: npt.NDArray[np.float64]
    beat_in_bar: npt.NDArray[np.int_]
    beats_per_bar: int
    bpm: float
    chords: list[Chord | None]  # harmony.Chord or None, per beat
    profiles: npt.NDArray[np.float64]  # (beats, 12) pitch-class weight per beat
    basses: list[PitchClass | None]  # bass pitch class per beat, or None
    loops: list[int | None]  # local chord repeat length per beat, or None
    key: Key  # harmony.Key
    tonic: PitchClass  # the shown tonality's tonic
    tonality: str | None
    scale_text: str | None
    scale: list[PitchClass]  # the scale shown (scales.shown: a minor key's seven)
    added: list[tuple[PitchClass, NoteRole]]  # the notes shown beside it, with their roles (the leading tone...)
    leans: str | None  # the form of minor they lean towards (scales.leans: harmonic minor, melodic minor)
    altered: list[PitchClass]
    names: list[str]  # spelling of the 12 pitch classes

    @property
    def loop(self) -> int | None:
        found = [p for p in self.loops if p]
        return Counter(found).most_common(1)[0][0] if found else None

    def chord_name(self, chord: Chord | None) -> str:
        return chord.name(names=self.names) if chord else "N.C."


# ---------- beats ----------

def onset_train(notes: Iterable[Note], end: float) -> npt.NDArray[np.float64]:
    x = np.zeros(int(end * FPS) + 2)
    for n in notes:
        i = int(n.onset * FPS)
        if 0 <= i < len(x):
            x[i] += (max(n.velocity, 20) / 127) * (1.6 if n.pitch < 55 else 1.0)
    kernel = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)
    return np.convolve(x, kernel, mode="same")


def global_period(x: npt.NDArray[np.float64], min_bpm: float = 50, max_bpm: float = 200,
                  prior_bpm: float = 120) -> float:
    """Beat period in frames from the whole song's autocorrelation, as the live tracker scores
    it (prior around 120 bpm, support from the double and the half lag).

    Limit: a beat is only scored when the song holds two of it (its double lag), so a song shorter
    than two beats of the slowest tempo (about 2.4 s at 50 bpm) is scored on the faster tempos only.
    With no tempo it can score, silence, or onsets that repeat at no tempo (a single note or chord),
    the prior tempo is returned: one or two notes don't make a beat."""
    prior_lag = FPS * 60 / prior_bpm
    lags = np.arange(int(FPS * 60 / max_bpm), int(FPS * 60 / min_bpm) + 1)
    lags = lags[2 * lags < len(x)]
    if len(lags) == 0:
        return prior_lag
    f = np.fft.rfft(x - x.mean(), 2 * len(x))
    ac = np.fft.irfft(f * np.conj(f))[: len(x)]
    if ac[0] <= 0:
        return prior_lag  # silence
    ac = ac / ac[0]
    prior = np.exp(-0.5 * (np.log2(prior_lag / lags) / 0.6) ** 2)
    score = (np.clip(ac[lags], 0, None) + 0.5 * np.clip(ac[2 * lags], 0, None)
             + 0.5 * np.clip(ac[np.round(lags / 2).astype(int)], 0, None)) * prior
    if not score.any():
        return prior_lag  # nothing repeats at any tempo (a single note): no evidence against the prior
    i = int(np.argmax(score))
    lag = float(lags[i])
    if 0 < i < len(lags) - 1:
        a, b, c = float(score[i - 1]), float(score[i]), float(score[i + 1])
        if a - 2 * b + c < 0:
            lag += 0.5 * (a - c) / (a - 2 * b + c)
    return lag


def track_beats(x: npt.NDArray[np.float64], period: float, tightness: float = 100.0) -> npt.NDArray[np.float64]:
    """Dynamic-programming beat tracking (Ellis 2007) on the onset train."""
    n = len(x)
    local = x / (x.std() + 1e-9)
    score = local.copy()
    back = np.full(n, -1)
    lo, hi = int(round(period / 2)), int(round(2 * period))
    taus = np.arange(lo, hi + 1)
    penalty = -tightness * np.log(taus / period) ** 2
    for t in range(hi, n):
        cand = score[t - taus] + penalty
        k = int(np.argmax(cand))
        if cand[k] > 0:
            score[t] = local[t] + cand[k]
            back[t] = t - taus[k]
    # the last beat: the best score in the final period, then follow the pointers back
    last = n - hi + int(np.argmax(score[n - hi:])) if n > hi else int(np.argmax(score))
    beats = [last]
    while back[beats[-1]] >= 0:
        beats.append(back[beats[-1]])
    beats = np.array(beats[::-1]) / FPS
    # extend over the silences at both ends at the found period
    p = period / FPS
    head = np.arange(beats[0] - p, -1e-9, -p)[::-1]
    return np.concatenate([head, beats])


# ---------- chords ----------

def beat_profiles(notes: Iterable[Note],
                  beats: npt.NDArray[np.float64]) -> tuple[npt.NDArray[np.float64], list[PitchClass | None]]:
    """Pitch-class weight per beat (as NoteStore.span: sounding time, plus a bonus when struck)
    and the bass (lowest note held through most of the beat, else the lowest struck)."""
    edges = np.append(beats, beats[-1] + (beats[-1] - beats[-2] if len(beats) > 1 else 0.5))
    prof = np.zeros((len(beats), 12))
    low: list[list[tuple[Pitch, float, bool]]] = [[] for _ in beats]  # (pitch, held share)
    for n in notes:
        if n.between:
            continue
        w = (max(n.velocity, 20) / 127) ** 0.5
        k0 = max(int(np.searchsorted(edges, n.onset, side="right")) - 1, 0)
        k1 = min(int(np.searchsorted(edges, max(n.offset, n.onset + 0.3), side="left")), len(beats))
        for k in range(k0, k1):
            t0, t1 = edges[k], edges[k + 1]
            overlap = min(max(n.offset, n.onset + 0.3), t1) - max(n.onset, t0)
            if overlap <= 0:
                continue
            struck = t0 - 0.08 <= n.onset < t1
            prof[k, pc(n.pitch)] += w * (overlap / (t1 - t0)) + (0.5 * w if struck else 0)
            low[k].append((n.pitch, overlap / (t1 - t0), struck))
    basses: list[PitchClass | None] = []
    for cands in low:
        held = [p for p, share, struck in cands if share >= 0.5 or struck]
        basses.append(pc(min(held)) if held else None)
    return prof, basses


# Extended chords are candidates too, so a G9 voiced G B D F A is not taken for its upper notes
# (Dm6 = D F A B); a chord found as one is kept as its basic chord (G7), and the report adds the
# colour tones back from the notes (colour())
AS_BASIC: dict[Quality, Quality] = {"9": "7", "13": "7", "m9": "m7", "m11": "m7", "maj9": "maj7", "6/9": "6",
                                    "madd9": "m"}
EXTENDED_COST = 0.03
STATES = [(r, q) for q in [*MATCHED, *AS_BASIC] for r in map(PitchClass, range(12))]
TEMPLATES = np.array([[1.0 if between(r, PitchClass(p)) in harmony.chord_tones(q) else 0.0 for p in range(12)]
                      for r, q in STATES])
ROOTS = np.array([r for r, _ in STATES])
COSTS = np.array([0.05 * (len(harmony.chord_tones(q)) - 3) + harmony.RARITY.get(q, 0) + (EXTENDED_COST if q in AS_BASIC else 0)
                  for _, q in STATES])
SPANS = (1, 2, 3, 4, 6, 8)  # chord lengths in beats


def template_scores(p: npt.NDArray[np.float64], bass: PitchClass | None) -> npt.NDArray[np.float64]:
    """harmony.chord_score for every (root, quality) at once, on a normalized profile."""
    inside = TEMPLATES @ p
    missing = TEMPLATES @ (p < 0.10)
    bonus = np.zeros(len(STATES)) if bass is None else np.where(ROOTS == bass, 0.08, 0.03 * TEMPLATES[:, bass])
    scores: npt.NDArray[np.float64] = inside - 0.6 * (1 - inside) - 0.15 * missing - COSTS + bonus
    return scores


def label_chords(prof: npt.NDArray[np.float64], basses: Sequence[PitchClass | None],
                 bar_pos: npt.NDArray[np.int_] | None = None, per_bar: int = 4) -> list[Chord | None]:
    """Chords as segments of 1-8 beats (dynamic programming): each segment is scored on the
    summed notes of its beats with the bass of its first beat, times its length; each segment
    costs CHANGE, less when it starts a bar (CHANGE_AT_BAR) or half a bar."""
    n = len(prof)
    best = np.full(n + 1, -np.inf)
    best[0] = 0.0
    back: list[tuple[int, int | None] | None] = [None] * (n + 1)  # (segment start, STATES index or None)
    cum = np.vstack([np.zeros(12), np.cumsum(prof, axis=0)])
    for k in range(1, n + 1):
        for length in SPANS:
            a = k - length
            if a < 0:
                break
            if bar_pos is None:
                cost = CHANGE
            else:
                pos = bar_pos[a]
                cost = CHANGE_AT_BAR if pos == 0 else (CHANGE + CHANGE_AT_BAR) / 2 if 2 * pos == per_bar else CHANGE
                if length > 1 and pos % 2 == 1 and per_bar % 2 == 0:
                    cost += CHANGE  # a held chord rarely starts on an off-beat
            p = cum[k] - cum[a]
            energy = p.sum()
            if energy < 0.25 * length:
                value, chord = 0.0, None
            else:
                s = template_scores(p / energy, basses[a])
                i = int(np.argmax(s))
                value, chord = (s[i], i) if s[i] > NO_CHORD else (NO_CHORD, None)
            total = best[a] + length * value - cost
            if total > best[k]:
                best[k], back[k] = total, (a, chord)
    chords: list[Chord | None] = [None] * n
    k = n
    while k > 0:
        segment = back[k]
        assert segment is not None  # every k >= 1 is reached: a 1-beat segment always scores
        a, i = segment
        if i is not None:
            r, q = STATES[i]
            q = AS_BASIC.get(q, q)
            tones = {up(r, x) for x in CHORDS[q]}
            for j in range(a, k):
                b = basses[a]
                chords[j] = Chord(r, q, b if b is not None and b in tones else r)
        k = a
    return chords


def find_bars(chords: Sequence[Chord | None], basses: Sequence[PitchClass | None], x: npt.NDArray[np.float64],
              beats: npt.NDArray[np.float64]) -> tuple[int, int]:
    """(beats per bar, phase): where chord changes and struck bass notes fall most."""
    def changed(now: Chord | None, before: Chord | None) -> bool:
        return now is not None and (before is None or now.root != before.root)
    changes = np.array([k > 0 and changed(chords[k], chords[k - 1]) for k in range(len(chords))], np.float64)
    accent = np.array([x[int(t * FPS)] if 0 <= int(t * FPS) < len(x) else 0 for t in beats])
    accent = accent / (accent.mean() + 1e-9)
    best = (-1, 4, 0)
    for n in (4, 3, 2):
        for phase in range(min(n, len(beats))):  # a song of fewer beats than a bar: only the phases it has
            idx = np.arange(phase, len(beats), n)
            # share of the changes on this bar position, plus the accent there, against the mean
            s = changes[idx].sum() / max(changes.sum(), 1) * n + 0.3 * accent[idx].mean()
            s -= {4: 0.0, 3: 0.15, 2: 0.25}[n]  # 4/4 unless the evidence is clear
            if s > best[0]:
                best = (s, n, phase)
    return best[1], best[2]


def local_loops(roots: Sequence[PitchClass | None], max_period: int = 32) -> list[int | None]:
    """Per beat, the smallest period p (2..max_period beats) over which the roots of the 2p beats
    around it repeat (90% equal, more than one root), or None."""
    n = len(roots)
    out: list[int | None] = [None] * n
    for k in range(n):
        for p in range(2, max_period + 1):
            a, b = k - p, k + p
            if a < 0 or b > n:
                continue
            pairs = [(roots[j], roots[j + p]) for j in range(a, k) if roots[j] is not None and roots[j + p] is not None]
            if len(pairs) >= 0.8 * p and np.mean([x == y for x, y in pairs]) >= 0.9 and len(set(roots[a:b]) - {None}) > 1:
                out[k] = p
                break
    return out


def analyse(notes: Iterable[Note],
            grid: tuple[npt.NDArray[np.float64], npt.NDArray[np.int_], Iterable[int]] | None = None,
            key: Key | None = None) -> Study:
    notes = sorted(notes, key=lambda n: n.onset)
    end = max((n.offset for n in notes), default=0.0) + 1.0  # no notes: a second of silence, no chord
    x = onset_train(notes, end)
    if grid is not None:
        beats, beat_in_bar, per_bar = grid
        beats = np.asarray(beats)
        bpm = float(60 / np.median(np.diff(beats)))
        per_bar = int(Counter(per_bar).most_common(1)[0][0])
    else:
        period = global_period(x)
        beats = track_beats(x, period)
        bpm = float(60 * FPS / period)
    prof, basses = beat_profiles(notes, beats)
    chords = label_chords(prof, basses)
    if grid is None:
        per_bar, phase = find_bars(chords, basses, x, beats)
        beat_in_bar = (np.arange(len(beats)) - phase) % per_bar
    chords = label_chords(prof, basses, np.asarray(beat_in_bar), per_bar)

    kt = KeyTracker(tau_s=1e9)
    for k, t in enumerate(beats):
        kt.add_beat(prof[k], chords[k], float(t))
    if key:
        kt.first_chord = None  # a given key stands: no home chord overrules its tonic (KeyTracker.home)
    kt._commit(key or kt.estimate or harmony.Key(PitchClass(0), False))
    assert kt.key is not None and kt.choice is not None  # both set by _commit
    return Study(beats, np.asarray(beat_in_bar), per_bar, bpm, chords, prof, basses,
                 local_loops([c.root if c else None for c in chords]), kt.key, kt.choice[0], kt.tonality(),
                 kt.scale_text(), kt.scale, kt.added, kt.leans, kt.altered, kt.names)


# ---------- musical summaries, for the study report ----------

EXT_SHARE = 0.08  # an extension needs this share of the chord instruments' note time in the chord
SEVENTH_SHARE = 0.12  # a 7th heard this much over a triad makes it a 7th chord
LEADS = ("voice", "synth lead", "reed", "brass")  # melody lines: not used for extensions


class Bar(TypedDict):
    """A bar of bar_chart()."""
    start: float
    end: float
    beats: int | np.intp
    first_beat: int | np.intp
    chords: list[tuple[int, Chord | None, Quality | None]]  # (beats, chord, quality with its colour tones)


class Section(TypedDict):
    """A section of sections() (unit and times are set once the sections are merged)."""
    bar: int
    bars: int
    letter: str
    role: str
    unit: NotRequired[int]
    times: NotRequired[int]


class BassRole(TypedDict):
    """What bass_role() returns."""
    role: str
    share: dict[str, float]
    per_beat: float
    stepwise: float
    line: list[str]


class Carrier(TypedDict):
    """A track of carriers()."""
    track: str
    family: str
    role: str
    notes: int
    poly: float
    fit: float
    bars: float
    low: Pitch
    high: Pitch


def pc_time(notes: Iterable[Note], t0: float, t1: float) -> npt.NDArray[np.float64]:
    """Sounding time per pitch class in [t0, t1)."""
    w = np.zeros(12)
    for n in notes:
        if n.onset < t1 and n.offset > t0 and not n.between:
            w[pc(n.pitch)] += min(n.offset, t1) - max(n.onset, t0)
    return w


def colour(notes: Iterable[Note], t0: float, t1: float, chord: Chord) -> Quality:
    """The chord's quality with the colour tones the chord instruments play over it: a 7th over
    a triad, then 9ths, 11ths and 13ths (harmony.extend), e.g. "m" -> "m7" -> "m9"."""
    upper = [n for n in notes if n.family not in LEADS and n.family != "bass" and n.onset < t1 and n.offset > t0]
    w = pc_time(upper, t0, t1)
    if w.sum() == 0:
        return chord.quality
    share = {i: w[up(chord.root, Interval(i))] / w.sum() for i in range(12)}
    quality = chord.quality
    if quality == "" and share[10] >= SEVENTH_SHARE:
        quality = "7"
    elif quality == "" and share[11] >= SEVENTH_SHARE:
        quality = "maj7"
    elif quality == "m" and share[10] >= SEVENTH_SHARE:
        quality = "m7"
    tones = set(CHORDS.get(quality, ()))
    heard = {i for i in harmony.EXTENSION_INTERVALS if i not in tones and share[i] >= EXT_SHARE}
    return extend(quality, heard)


def voicing(notes: Iterable[Note], t0: float, t1: float) -> list[Pitch] | None:
    """The chord instruments' most common set of 3+ notes struck together (within 40 ms) in
    [t0, t1), as sorted MIDI pitches, or None."""
    upper = sorted((n for n in notes if not n.between and n.family not in LEADS and n.family != "bass" and t0 - 0.05 <= n.onset < t1),
                   key=lambda n: n.onset)
    groups: Counter[tuple[Pitch, ...]] = Counter()
    current: list[Note] = []
    for n in upper + [None]:
        if current and (n is None or n.onset - current[0].onset > 0.04):
            if len({x.pitch for x in current}) >= 3:
                groups[tuple(sorted({x.pitch for x in current}))] += 1
            current = []
        if n is not None:
            current.append(n)
    return list(groups.most_common(1)[0][0]) if groups else None


def bar_chart(study: Study, notes: Iterable[Note]) -> list[Bar]:
    """The song in bars: [{"start", "end", "beats", "first_beat", "chords": [(beats, Chord or
    None, quality with its colour tones)]}]. A chord held over a bar line is repeated in the next
    bar; its colour is taken from its whole length."""
    starts = list(np.flatnonzero(study.beat_in_bar == 0))
    if not starts or starts[0] != 0:
        starts = [0] + starts
    edges = np.append(study.beats, study.beats[-1] + np.median(np.diff(study.beats)))
    colours: dict[int, tuple[int, Quality]] = {}  # first beat of a chord run -> its quality with colour tones
    k = 0
    while k < len(study.chords):
        k1 = k
        while k1 < len(study.chords) and study.chords[k1] == study.chords[k]:
            k1 += 1
        chord = study.chords[k]
        if chord is not None:
            colours[k] = (k1, colour(notes, edges[k], edges[k1], chord))
        k = k1
    run_of: dict[int, Quality] = {}
    for k0, (k1, q) in colours.items():
        for j in range(k0, k1):
            run_of[j] = q
    bars: list[Bar] = []
    for i, a in enumerate(starts):
        b = starts[i + 1] if i + 1 < len(starts) else len(study.beats)
        cells: list[tuple[int, Chord | None, Quality | None]] = []  # (beats, chord, quality with its colour tones)
        for j in range(a, b):
            c = study.chords[j]
            if cells and cells[-1][1] == c:
                cells[-1] = (cells[-1][0] + 1, cells[-1][1], cells[-1][2])
            else:
                cells.append((1, c, run_of.get(j)))
        bars.append({"start": float(edges[a]), "end": float(edges[b]), "beats": cast(int | np.intp, b - a),
                     "first_beat": a, "chords": cells})
    return bars


def _bar_label(bar: Bar) -> tuple[PitchClass | None, ...]:
    """A bar's harmony for repetition: the chord root on each beat (the roots alone give fewer,
    cleaner sections than root and triad, and agree as well with the sheets' sections)."""
    out: list[PitchClass | None] = []
    for length, c, _ in bar["chords"]:
        out += [c.root if c else None] * length
    return tuple(out)


def _similar(a: Sequence[tuple[PitchClass | None, ...]], b: Sequence[tuple[PitchClass | None, ...]]) -> float:
    """Share of beats with the same harmony in two runs of bar labels (the shorter one tiled)."""
    if not a or not b:
        return 0.0
    n = max(len(a), len(b))
    pairs = [(x, y) for i in range(n) for x, y in zip(a[i % len(a)], b[i % len(b)])]
    return float(np.mean([x == y for x, y in pairs])) if pairs else 0.0


def sections(bars: Sequence[Bar], min_similar: float = 0.6, named: dict[int, str] | None = None) -> list[Section]:
    """Sections from repeated chord blocks: [{"bar": first bar, "bars": n, "unit": bars of the
    chords' own repeat inside it, "times": repeats of that unit, "letter": "A"..., "role": a
    guess}]. The song is cut in phrases of 4 or 8 bars (8 unless 4 repeats clearly better),
    starting where phrases repeat best (an intro may be shorter); phrases with the same chords
    (`min_similar` of their beats, a shorter one tiled) get the same letter wherever they are,
    and neighbours with the same letter make one section. Roles from repetition only: a block
    that fills most of the song is the main loop; of the letters that come back, the two with
    the most bars are the verse (heard first) and the chorus; a short section heard once is the
    intro (first), the outro (last) or a bridge (between). With `named` ({first bar: name}, from a
    model that heard the song's form), the song is cut there and those names are the roles; the
    letters still say which chords come back."""
    labels = [_bar_label(b) for b in bars]
    n = len(labels)

    def cut(phrase: int, offset: int) -> list[tuple[int, int]]:
        edges = sorted({0, *range(offset, n, phrase), n})
        return list(zip(edges, edges[1:]))

    def repetition(blocks: list[tuple[int, int]]) -> float:
        """Share of the bars in a phrase that comes back elsewhere (weighed by how alike)."""
        return sum((b - a) * max((_similar(labels[a:b], labels[c:d]) for c, d in blocks if (c, d) != (a, b)), default=0)
                   for a, b in blocks) / max(n, 1)
    if named:
        edges = sorted({0, *named, n})
        blocks = list(zip(edges, edges[1:]))
    else:
        best = {p: max((cut(p, o) for o in range(p)), key=repetition) for p in (4, 8)}
        blocks = best[8] if repetition(best[8]) >= repetition(best[4]) - 0.05 else best[4]
    patterns: list[list[tuple[PitchClass | None, ...]]] = []
    raw: list[Section] = []
    for a, b in blocks:
        unit = labels[a:b]
        if all(x is None for lab in unit for x in lab):
            letter = "–"
        else:
            match = next((k for k, p in enumerate(patterns) if _similar(unit, p) >= min_similar), None)
            if match is None:
                patterns.append(unit)
                match = len(patterns) - 1
            letter = chr(ord("A") + match % 26) + (str(match // 26) if match >= 26 else "")
        role = named.get(a, "") if named else ""
        if raw and raw[-1]["letter"] == letter and raw[-1]["role"] == role:
            raw[-1]["bars"] += b - a
        else:
            raw.append({"bar": a, "bars": b - a, "letter": letter, "role": role})
    for s in raw:
        # the chords' own repeat inside the section: 1, 2 or 4 bars played over and over
        own = labels[s["bar"]:s["bar"] + s["bars"]]
        s["unit"] = next((u for u in (1, 2, 4) if s["bars"] % u == 0 and s["bars"] > u
                          and _similar(own[:u], own) >= 0.9), min(s["bars"], 8))
        s["times"] = s["bars"] // s["unit"] if s["bars"] % s["unit"] == 0 else 1
    if named:
        return raw
    count = Counter(s["letter"] for s in raw)
    size: Counter[str] = Counter()
    for s in raw:
        size[s["letter"]] += s["bars"]
    recurring = [x for x, _ in size.most_common() if count[x] >= 2 and x != "–"][:2]
    order = sorted(recurring, key=lambda x: next(k for k, s in enumerate(raw) if s["letter"] == x))
    names = dict(zip(order, ("verse?", "chorus?"))) if len(order) == 2 else {order[0]: "main loop"} if order else {}
    main = next((x for x, bars_of in size.items() if bars_of >= 0.6 * n and x != "–"), None)
    if main:
        names = {main: "main loop"}
    for k, s in enumerate(raw):
        role = names.get(s["letter"], "")
        if not role and s["letter"] != "–" and count[s["letter"]] == 1 and s["bars"] <= max(8, 0.15 * n):
            role = "intro" if k == 0 else "outro" if k == len(raw) - 1 else "bridge?" if order else ""
        if role == "bridge?" and k and raw[k - 1]["role"] == "bridge?":
            role = "…"  # one-off sections in a row: one bridge
        s["role"] = role
    return raw


def bass_line(notes: Sequence[Note]) -> list[Note]:
    """The bass instrument's notes, or without one the lowest notes (a pianist's left hand)."""
    bass = [n for n in notes if n.family == "bass"]
    return bass or [n for n in notes if n.pitch < 52 and n.family not in LEADS]


def bass_role(notes: Sequence[Note], study: Study, bars: Sequence[Bar], first: int, count: int) -> BassRole | None:
    """How the bass works over bars [first, first + count): its role in words, the shares behind
    it, and the line itself (note names, first 2 bars), or None with too few notes."""
    t0, t1 = bars[first]["start"], bars[min(first + count, len(bars)) - 1]["end"]
    line = [n for n in bass_line(notes) if t0 <= n.onset < t1 and not n.between]
    if len(line) < 3:
        return None
    edges = np.append(study.beats, np.inf)
    kinds: Counter[str] = Counter()
    for n in line:
        k = min(max(int(np.searchsorted(edges, n.onset + 0.03, side="right")) - 1, 0), len(study.chords) - 1)
        c = study.chords[k]
        i = between(c.root, pc(n.pitch)) if c else None
        kinds["other" if c is None else "root" if i == 0 else "fifth" if i == 7 else "third" if i in (3, 4)
              else "chord tone" if pc(n.pitch) in c.pitch_classes else "passing"] += 1
    share = {k: v / len(line) for k, v in kinds.items()}
    steps = [abs(b.pitch - a.pitch) for a, b in zip(line, line[1:])]
    stepwise = float(np.mean([0 < s <= 2 for s in steps]))
    octaves = float(np.mean([s == 12 for s in steps]))  # 12 half steps: an octave
    per_beat = len(line) / max((t1 - t0) / np.median(np.diff(study.beats)), 1)
    top_pc, top_n = Counter(pc(n.pitch) for n in line).most_common(1)[0]
    last = bars[min(first + count, len(bars)) - 1]
    b0, b1 = bars[first]["first_beat"], last["first_beat"] + last["beats"]
    roots = {c.root for c in study.chords[int(b0):int(b1)] if c}
    if top_n / len(line) >= 0.7 and roots - {top_pc}:
        role = f"pedal: {study.names[top_pc]} held under the changing chords"
    elif per_beat >= 0.9 and stepwise >= 0.45:
        role = "walking: about a note per beat, moving by steps from chord to chord"
    elif share.get("root", 0) >= 0.7:
        role = "roots" + (", jumping octaves" if octaves >= 0.25 else "") + (", on every beat or more" if per_beat >= 0.9 else "")
    elif share.get("root", 0) + share.get("fifth", 0) >= 0.75:
        role = "root and fifth"
    elif share.get("passing", 0) >= 0.3:
        role = "a melodic riff, with passing notes between the chord tones"
    else:
        role = "a riff on the chord tones"
    # each note with its octave number, 12 half steps an octave (C4 is MIDI 60)
    shown = [" ".join(f"{study.names[pc(n.pitch)]}{n.pitch // 12 - 1}" for n in line if b["start"] <= n.onset < b["end"]) or "–"
             for b in bars[first:first + 2]]
    return {"role": role, "share": share, "per_beat": per_beat, "stepwise": stepwise, "line": shown}


def carriers(notes: Sequence[Note], study: Study, bars: Sequence[Bar]) -> list[Carrier]:
    """Per track: its role (bass line, chords, arpeggios or riff on the chord tones, melody), how
    many of its notes sound at once, the share of its note time on the chord tones, the share of
    bars it plays in and its range. Bass first, then chords, riffs, melodies."""
    edges = np.append(study.beats, np.inf)
    starts = np.array([b["start"] for b in bars])
    out: list[Carrier] = []
    for track in sorted({n.track for n in notes}):
        own = [n for n in notes if n.track == track]
        inside = total = 0.0
        for n in own:
            k = min(max(int(np.searchsorted(edges, n.onset + 0.03, side="right")) - 1, 0), len(study.chords) - 1)
            c = study.chords[k]
            if n.between:
                continue
            total += n.offset - n.onset
            inside += (n.offset - n.onset) if c is not None and pc(n.pitch) in c.pitch_classes else 0
        on = np.array([n.onset for n in own])
        off = np.array([n.offset for n in own])
        poly = float(np.mean([np.sum((on <= t + 0.03) & (off > t + 0.03)) for t in on]))
        played = len(set(np.searchsorted(starts, on, side="right") - 1))
        fit = inside / total if total else 0.0
        fam = own[0].family
        if fam == "bass":
            role = "bass line"
        elif fam == "voice":
            role = "voice (melody)"
        elif poly >= 2.5:
            role = f"chords ({poly:.0f} notes at once)"
        elif poly >= 1.6:
            role = "chords in two or three notes"
        elif fit >= 0.75:
            role = "arpeggios or a riff on the chord tones"
        else:
            role = "melody or lead line"
        pitches = [n.pitch for n in own]
        out.append({"track": track, "family": fam, "role": role, "notes": len(own), "poly": poly, "fit": fit,
                    "bars": played / max(len(bars), 1), "low": min(pitches), "high": max(pitches)})
    rank = {"bass line": 0, "chords": 1, "arpeggios": 2}
    return sorted(out, key=lambda r: (next((v for k, v in rank.items() if r["role"].startswith(k)), 3), -r["bars"]))
