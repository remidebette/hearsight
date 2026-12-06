"""Writing a MIDI file: messages placed at absolute ticks, saved as tracks of time differences.

A MIDI track stores each message's time as the ticks since the message before it. The scripts that
write MIDI (the rendered test sets, a sheet's parts) place their messages on one clock and sort them;
`midi_track` turns that list into a track and `save_midi` writes the file. Which channel each part
gets, and how the drum channel (10, numbered 9) is kept out of the way, stays with each caller.

    track = midi_track([(round(t * 960), msg) for t, msg in timed], head=[tempo, program])
    save_midi(path, [track])          # 480 ticks a beat: at 120 bpm, 960 ticks a second
"""

import os
from collections.abc import Iterable

import mido


def midi_track(timed: Iterable[tuple[int, mido.Message]], head: Iterable[mido.Message] = ()) -> mido.MidiTrack:
    """A track of `head` (messages at tick 0, as they are) then `timed`, [(absolute tick, message)] in the
    order given (sorted by the caller), each message copied with the ticks since the one before."""
    track = mido.MidiTrack(head)
    last = 0
    for tick, msg in timed:
        track.append(msg.copy(time=tick - last))
        last = tick
    return track


def save_midi(path: str | os.PathLike[str], tracks: Iterable[mido.MidiTrack], ticks_per_beat: int = 480) -> None:
    mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    mid.tracks.extend(tracks)
    mid.save(path)
