"""YourMT3+'s habits: what band mode corrects in this model's notes.

These are corrections for one model, not facts about music. They may be useless or harmful on
another: measure a new model without them first (`notes_worker.py --no-habits`) and keep only what
it needs. Other corrections of the same kind are marked "Model habit" where they live, listed in
PLAN.md (section E, Model habits).

bass_octave: YourMT3+ often names a bass note an octave too high, taking its second harmonic for
the note; the pitch name is right. The low band settles it: a bass note moves down an octave when
the spectrum just after its onset is clearly stronger there. Only down: a bass note's harmonics are
often stronger than the note, so "stronger an octave up" means nothing (moving up lost a quarter
of the score). On rendered songs, in the worker: the bass part's F1 39.8% → 49.3%, all notes
60.5% → 61.2% (too small to prove on all notes; PLAN.md). 100 ms of audio is enough, the least a
note has when it is sent.

held_again: YourMT3+ decodes each 2 s window on its own, and a note held across windows is often
cut differently in each: a later window ends it and starts it again, or places its onset in the
newest audio. The worker then sends a second note of the same pitch while the first still sounds:
a held chord or pad comes out as repeated chords. A new note of an instrument that holds its notes
(organ, strings, ensembles, winds, synths: SUSTAINED) is dropped when a note of its pitch was heard
sounding at most HELD_S before its onset and the energy at its pitch (harmonics 1-3) in the 0.1 s
after the onset is no more than in the 0.1 s before it (pitch_rise, received audio only): no new
attack. Replayed offline on the worker's own windows (out/, the dev songs), on 8 rendered songs:
F1 57.7% → 57.9%, precision 63.0% → 64.1%, recall 54.7% → 54.3%, re-struck or doubled notes 3828 →
3539; on the real recordings the same trade (a seventh fewer re-strikes, precision up a little more
than recall down, F1 unchanged; the figures in data/notes/). Not for piano, guitar or bass:
re-striking a ringing string can lower its energy, and with every instrument F1 fell to 53.5% on
the rendered songs. Without the energy test recall fell three times as much on the recordings;
joining only the open notes a window no longer finds (same instrument or not) lost F1 there.
Measured, not kept: recall falls about as much as precision rises (the official runs, PLAN.md), so
the worker uses it only with `--held-again`.
"""

import numpy as np

BASS_PROGRAMS = range(32, 40)  # General MIDI
OCTAVE_RATIO = 1.5  # how much stronger the octave below must be (1.2-2: within a point or two)
LOOK_S = 0.2  # audio read after the onset, or what has been received: 0.1 s at least
LEAST_S = 0.05
LOWEST = 28  # E1, the lowest string of a bass
FFT_SIZE = 8192  # ~2 Hz a bin at 16 kHz, zero-padded


def energy(power, freqs, pitch):
    """The strongest bin within 0.6 semitone of `pitch`."""
    f = 440.0 * 2 ** ((pitch - 69) / 12)
    lo, hi = np.searchsorted(freqs, (f * 2 ** (-0.05), f * 2 ** 0.05))
    return float(power[lo:max(hi, lo + 1)].max())


def bass_octave(audio, sr, pitch):
    """The pitch of a bass note from `audio` starting at its onset: `pitch`, or 1-2 octaves down."""
    audio = audio[:int(LOOK_S * sr)]
    if len(audio) < LEAST_S * sr:
        return pitch
    power = np.abs(np.fft.rfft(audio * np.hanning(len(audio)), FFT_SIZE)) ** 2
    freqs = np.fft.rfftfreq(FFT_SIZE, 1 / sr)
    for _ in range(2):
        if pitch - 12 < LOWEST or energy(power, freqs, pitch - 12) <= OCTAVE_RATIO * energy(power, freqs, pitch):
            break
        pitch -= 12
    return pitch


HELD_S = 0.25  # how lately the pitch was heard sounding for a new note of it to be the same note
FALL = 1.0     # largest energy ratio, after the onset over before, of a note held (no new attack)
SUSTAINED = frozenset(range(16, 24)) | frozenset(range(40, 96))  # General MIDI: organs, strings, ensembles, winds, synths
RISE_S = 0.1   # audio compared after the onset, and before it (ending GAP_S before the onset)
GAP_S = 0.03


def pitch_rise(audio, sr, at, pitch):
    """The energy at `pitch` (harmonics 1-3) in the RISE_S after sample `at` of `audio` over the RISE_S before it,
    ending GAP_S before `at`: under 1 when the pitch only fades, well over 1 when it is struck."""
    freqs = np.fft.rfftfreq(FFT_SIZE, 1 / sr)

    def at_pitch(seg):
        if len(seg) == 0:
            return 0.0
        power = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), FFT_SIZE)) ** 2
        # harmonics 1, 2 and 3: the pitch, the octave and the twelfth above (equal temperament's, within energy()'s band)
        return sum(energy(power, freqs, pitch + step) for step in (0, 12, 19) if 440.0 * 2 ** ((pitch + step - 69) / 12) < sr / 2 - 200)

    after = audio[at:at + int(RISE_S * sr)]
    before = audio[max(at - int((GAP_S + RISE_S) * sr), 0):max(at - int(GAP_S * sr), 0)]
    return (at_pitch(after) + 1e-9) / (at_pitch(before) + 1e-9)


def held_again(onset, heard_until, program, rise):
    """Whether a new note at `onset` is a held note of its pitch decoded again: an instrument that holds its notes
    (`program` in SUSTAINED), its pitch heard sounding until `heard_until` (None: not yet), at most HELD_S before
    the onset, and `rise()` (pitch_rise, asked only then) at most FALL."""
    return program in SUSTAINED and heard_until is not None and onset - heard_until <= HELD_S and rise() <= FALL
