"""The pitch a bent note reaches, read from the pitch wheel of a MIDI file.

A tab writes a bent note at the fret it is held on, and the bend apart, as pitch-wheel events on the note's channel.
What sounds, and so what counts for the chord, the key and the scale, is the pitch reached.

  wheels   the wheel of each channel through a file, in semitones
  rests    how far from the written pitch a note rests: the level the wheel holds longest while the note sounds. A quick
           bend and release, or a vibrato, keeps the written note; a string bent before it is struck counts only where
           it is; a bend that glides evenly, never resting, keeps the end nearest the written note
  reached  the pitch that makes, or None where the note rests between two of the MIDI's pitches (a quarter tone): it is
           then no note of the keyboard, and is not rounded to one

These are our choices for reading a file, not a theorem or a rule of a book. The levels are in the MIDI's own steps, the
semitone: nothing here counts the notes of an octave. What does is what the callers count into, 12 pitch classes, from
which a note between two pitches is left out (a clock of 24 would have a place for a quarter tone).

Limits: the wheel moves every note of its channel, as it does when played. A wheel's reach is 2 semitones unless the file
says another (registered parameter 0).
"""

from bisect import bisect_left, bisect_right
from collections.abc import Iterable, Sequence
from typing import Any

from hearsight.pitch import Pitch

Wheel = list[tuple[float, float]]   # (time, semitones from the written pitch), in order

NEAR = 0.25        # semitones: levels this close are one resting place, a vibrato's swing included
LIKE = 0.05        # of the note's length: resting places held as long as each other to this count as equal
OFF = 1 / 3        # semitones from the nearest pitch: farther is between two (a quarter tone is 0.5; a bend sung or
#                    pushed a little short or far still reaches its note)


def wheels(messages: Iterable[tuple[float, Any]]) -> dict[int, Wheel]:
    """{channel: its wheel} from a file's messages [(time, mido message)], in order. A channel's wheel counts whatever
    the track it is written in."""
    out: dict[int, Wheel] = {}
    reach: dict[int, int] = {}
    parameter: dict[tuple[int, int], int] = {}   # (channel, 100 or 101): the registered parameter being set
    for t, m in messages:
        if m.type == "control_change" and m.control in (100, 101):
            parameter[m.channel, m.control] = m.value
        elif m.type == "control_change" and m.control == 6 and parameter.get((m.channel, 100)) == parameter.get((m.channel, 101)) == 0:
            reach[m.channel] = m.value
        elif m.type == "pitchwheel":
            out.setdefault(m.channel, []).append((t, m.pitch / 8192 * reach.get(m.channel, 2)))
    return out


def rests(wheel: Sequence[tuple[float, float]], start: float, end: float) -> float:
    """Semitones from the written pitch where a note from `start` to `end` rests longest."""
    first = bisect_right(wheel, start, key=lambda x: x[0])
    inside = wheel[first:bisect_left(wheel, end, key=lambda x: x[0])]
    times = [start, *(t for t, _ in inside), end]
    levels = [wheel[first - 1][1] if first else 0.0, *(v for _, v in inside)]
    held = [(v, b - a) for v, a, b in zip(levels, times, times[1:]) if b > a]
    if not held:
        return levels[-1]
    places = []   # (time held, level) of the resting place round each level
    for v, _ in held:
        near = [(w, d) for w, d in held if abs(w - v) <= NEAR]
        long = sum(d for _, d in near)
        places.append((long, sum(w * d for w, d in near) / long))
    most = max(long for long, _ in places) - LIKE * (end - start)
    return min((level for long, level in places if long >= most), key=abs)


def reached(written: Pitch, wheel: Sequence[tuple[float, float]], start: float, end: float) -> Pitch | None:
    """The pitch a note reaches, or None where it rests between two."""
    by = rests(wheel, start, end) if wheel else 0.0
    return None if abs(by - round(by)) > OFF else Pitch(written + round(by))
