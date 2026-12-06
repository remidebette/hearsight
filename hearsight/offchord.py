"""Notes heard over the shown chord that are not in it, and what each one does in the key.

For the live page's "off the chord" widget. The chord shown is never changed by these notes:
the widget only explains them. Each note is read against the shown chord and the shown key's
scale (hearsight/theory.py note_role): a colour tone (9th, 11th, 13th), a scale note passing by,
or, outside the scale, a leading tone, a blue note, a borrowed or raised 6th, a chromatic
approach to a chord tone or a plain chromatic note. The chord itself gets its numeral in the key
(ii7, V7) and, when it leaves the scale, the usual reason (theory.outside: borrowed chord,
dominant of a minor key...).

Which notes count, against transcription noise (a stray detection, or the next chord's notes
heard before the display changes, about a beat late):
  - struck after the chord began (from its first beat, `since`), not left over from before;
  - heard: its pitch class struck `strikes` times within the chord (or, if `hold_s` is set, one
    note held that long: off by default, it listed more false notes on rendered progressions);
  - struck at least `settle_s` ago, which leaves the display time to move to the next chord
    before that chord's notes are counted against this one;
  - not sung (voice notes are a melody's, and the note model hides them by default) and not drums.
scripts/offchord_test.py measured the settings (PLAN.md): 2 strikes and 0.3 s settle list 0.08
notes per chord on rendered progressions where only chord tones are played (all noise), against
0.28 without the settle and 0.73 with 1 strike.
The list is rebuilt from the notes kept when a new chord comes, so notes that arrived before the
chord event (the display is a beat or so late) are counted for the chord they belong to.

Limits: the next chord is unknown live, so a secondary dominant is only "probably V of x" (a major
chord a 5th above a scale note); a note is named against the chord shown, which may be a beat late
or wrong; and against the scale shown, so over a pentatonic scale the key's 4th and 7th count as
outside.

Standard library only: used by keys mode and band mode.
"""

from collections.abc import Collection, Hashable, Iterable
from typing import Literal, TypedDict, cast

from hearsight import theory
from hearsight.pitch import Pitch, PitchClass, between, is_minor, pc as pitch_class

# Instrument families are the note model's words ("keys", "guitar", "bass", "voice"...), plain text here
SKIP_FAMILIES: tuple[str, ...] = ("voice", "drums")
# A note kept: (key, pitch, onset, offset or None, family), stored as a list (note_off sets its offset)
NoteRow = tuple[Hashable, Pitch, float, float | None, str]
# The shown key: (tonic, minor, scale, names)
ShownKey = tuple[PitchClass, bool, set[PitchClass], list[str]]


class ShownChord(TypedDict):
    name: str
    root: PitchClass
    quality: str  # as shown, extensions included: any text, not only a pitch.Quality
    pcs: set[PitchClass]
    since: float


class OffNote(TypedDict):
    """A note off the chord, as the page reads it."""
    pc: PitchClass
    name: str
    degree: str
    role: theory.NoteRole
    why: str
    outside: bool
    count: int
    families: list[str]


class Harmony(TypedDict):
    chord: str | None
    numeral: str | None
    why: str | None
    notes: list[OffNote]


class HarmonyEvent(Harmony):
    """The "harmony" event sent to the page as JSON."""
    type: Literal["harmony"]
    now: float


class OffChordNotes:
    def __init__(self, strikes: int = 2, settle_s: float = 0.3, hold_s: float | None = None, keep_s: float = 12.0,
                 early_s: float = 0.05) -> None:
        self.hold_s, self.strikes, self.settle_s = hold_s, strikes, settle_s
        self.keep_s, self.early_s = keep_s, early_s
        self.reset()

    def reset(self) -> None:
        self.notes: list[NoteRow] = []  # [key, pitch, onset, offset or None, family]
        self.chord: ShownChord | None = None  # {"name", "root", "quality", "pcs", "since"}
        self.key: ShownKey | None = None  # (tonic, minor, scale, names)
        self.sent: Harmony | None = None

    # ---------- inputs ----------
    def set_key(self, tonic: PitchClass | None, scale: Collection[PitchClass], names: Iterable[str]) -> None:
        """The shown key: its tonic, scale (pitch classes) and spelling; tonic None before a key."""
        if tonic is None or not scale:
            self.key = None
            return
        self.key = (tonic, is_minor({between(tonic, p) for p in scale}), set(scale), list(names))

    def set_chord(self, name: str, root: PitchClass | None, quality: str | None, pcs: Iterable[PitchClass], since: float,
                  refines: bool = False) -> None:
        """The chord shown, from `since` (the beat it began on). A refinement of the same chord
        (A5 → Am, G7 → G13, a guess confirmed) keeps the time it began."""
        if root is None or quality is None or quality.strip() == "(bass)":
            self.chord = None
            return
        if refines and self.chord and self.chord["root"] == root:
            since = self.chord["since"]
        self.chord = {"name": name, "root": root, "quality": quality, "pcs": set(pcs), "since": since}

    def note_on(self, key: Hashable, pitch: Pitch, onset: float, family: str = "keys",
                offset: float | None = None) -> None:
        """A note struck. `key` closes it later (keys mode: the pitch; band mode: the note's id)."""
        if family in SKIP_FAMILIES:
            return
        self.notes.append(cast(NoteRow, [key, pitch, onset, offset, family]))

    def note_off(self, key: Hashable, t: float) -> None:
        for n in reversed(self.notes):
            if n[0] == key and n[3] is None:
                cast(list[object], n)[3] = t
                return

    # ---------- output ----------
    def heard(self, now: float) -> dict[PitchClass, tuple[int, list[str]]]:
        """{pitch class: (strikes, families)} of the notes off the shown chord heard since it began."""
        c = self.chord
        self.notes = [n for n in self.notes if (n[3] if n[3] is not None else now) > now - self.keep_s]
        strikes: dict[PitchClass, int]
        families: dict[PitchClass, set[str]]
        strikes, held, families = {}, set(), {}
        for _, pitch, on, off, family in self.notes:
            pc = pitch_class(pitch)
            assert c is not None  # heard() needs a chord shown: c["since"] below already failed without one
            if on < c["since"] - self.early_s or on > now - self.settle_s or pc in c["pcs"]:
                continue
            strikes[pc] = strikes.get(pc, 0) + 1
            families.setdefault(pc, set()).add(family)
            if self.hold_s is not None and (off if off is not None else now) - on >= self.hold_s:
                held.add(pc)
        return {pc: (k, sorted(families[pc])) for pc, k in strikes.items() if k >= self.strikes or pc in held}

    def event(self, now: float) -> HarmonyEvent | None:
        """The "harmony" event for the page when what it shows has changed, else None:
        the chord's numeral in the key, why it leaves the scale (if it does), and the notes off it
        (outside the scale first), each with its degree in the key, its role and a short reason."""
        content: Harmony
        if self.chord is None or self.key is None:
            content = {"chord": self.chord["name"] if self.chord else None, "numeral": None, "why": None, "notes": []}
        else:
            tonic, minor, scale, names = self.key
            c = self.chord
            notes: list[OffNote] = []
            for pc, (count, families) in self.heard(now).items():
                role, why = theory.note_role(pc, c["root"], c["pcs"], tonic, minor, scale)
                notes.append({"pc": pc, "name": names[pc], "degree": theory.degree(pc, tonic, scale), "role": role,
                              "why": why, "outside": pc not in scale, "count": count, "families": families})
            notes.sort(key=lambda n: (not n["outside"], -n["count"], between(c["root"], n["pc"])))
            content = {"chord": c["name"], "numeral": theory.numeral(c["root"], c["quality"], tonic, scale),
                       "why": theory.outside(c["root"], c["quality"], c["pcs"], tonic, minor, scale, names),
                       "notes": notes}
        if content == self.sent:
            return None
        self.sent = content
        return {"type": "harmony", "now": now, **content}
