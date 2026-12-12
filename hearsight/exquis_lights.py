"""The Exquis lights through the PC: the notes a page asks for light their pads on the keyboard plugged in here.

The guides light each chord they play on the Exquis itself (the instrument panel's link,
hearsight/webui/exquis_link.js). A browser does it alone through Web MIDI, but only on the PC the keyboard is plugged into, in Chrome or Edge, at a local address: a phone on the
home network has no MIDI at all. So the app relays (scripts/study_web.py, /api/lights): the page says which notes
it wants lit, and this module, on the PC, sends the keyboard what changes.

The method, measured on the device for the live page (PLAN.md, section D): plain Note On (0x90, pitch, 127) and
Note Off (0x80, pitch, 0) on channel 1, no SysEx and no Developer Mode, light every pad of that note on the
keyboard's own layout, always in the same green whatever the velocity or channel (the root can't be told apart
there: the pages show it); the pads keep playing as usual, and the keyboard's own app can stay connected (Windows
shares the port).
  - messages(lit, want): the messages from the notes lit to the notes wanted, the offs first, each sorted. A copy
    of ExquisLink.lightMessages (hearsight/webui/exquis_link.js): scripts/guide_page_test.py compares the two.
  - Lights: the output and the notes lit on it, for the server's request threads (a lock). The output is the
    connected one whose name holds "exquis" (any case), opened only when first asked to light, never at import
    or when the server starts; opening it sends Note Off for all 128 notes first (a page or a server stopped
    while lit may have left some on). want(notes) then sends only the changes; off() puts out what it lit;
    close() also lets the port go. A send or an open that fails closes the port, says why in plain words
    (state()["error"]), and the next want() opens it again. How outputs are listed and opened are parameters
    (mido's by default): the tests give stand-ins and never touch a device.

Limits: one keyboard (the first output named Exquis), one set of lit notes shared by every page that asks (the
last page to post wins). A keyboard unplugged while lit is noticed only when a send fails, which some drivers
never report: then the state still names it.
"""

import threading
from collections.abc import Callable, Iterable
from typing import Any, Protocol, TypedDict

import mido

NOTE_ON, NOTE_OFF, VELOCITY = 0x90, 0x80, 127  # channel 1; the light is the same green at any velocity
MIDI_NOTES = 128
NAME = "exquis"  # an output whose name holds this, in any case, is the keyboard


def messages(lit: Iterable[int], want: Iterable[int]) -> list[tuple[int, int, int]]:
    """From the notes lit to the notes wanted: Note Off for those to go out, then Note On for those to light,
    each in rising order; nothing for a note in both."""
    was, now = set(lit), set(want)
    return [(NOTE_OFF, p, 0) for p in sorted(was - now)] + [(NOTE_ON, p, VELOCITY) for p in sorted(now - was)]


class Output(Protocol):
    """What Lights needs of a MIDI output (mido's ports have it)."""

    def send(self, msg: Any) -> None: ...

    def close(self) -> None: ...


class State(TypedDict):
    keyboard: bool  # an output named Exquis is listed (or open)
    name: str | None  # its name
    lit: list[int]  # the notes lit on it, rising
    error: str  # what went wrong last, in plain words, or ""


class Lights:
    """The keyboard's lights, shared by the server's request threads."""

    def __init__(self, open_output: Callable[[str], Output] = mido.open_output,  # ty: ignore[missing-attribute]
                 list_outputs: Callable[[], list[str]] = mido.get_output_names) -> None:  # ty: ignore[missing-attribute]
        self._open, self._list = open_output, list_outputs
        self._lock = threading.Lock()
        self._port: Output | None = None
        self._name: str | None = None
        self._lit: set[int] = set()
        self._error = ""

    def _listed(self) -> str | None:
        """The first output named Exquis, without opening anything."""
        try:
            return next((n for n in self._list() if NAME in n.lower()), None)
        except Exception:  # noqa: BLE001: no MIDI backend, or the driver failed: no keyboard
            return None

    def _send(self, msgs: Iterable[tuple[int, int, int]]) -> bool:
        assert self._port is not None
        try:
            for m in msgs:
                self._port.send(mido.Message.from_bytes(list(m)))
            return True
        except Exception as e:  # noqa: BLE001: the driver's error, whatever its type, is said on the page
            self._drop(f"The keyboard stopped answering ({e}): press the button to try again.")
            return False

    def _drop(self, error: str) -> None:
        if self._port is not None:
            try:
                self._port.close()
            except Exception:  # noqa: BLE001: closing a port that failed may fail too
                pass
        self._port, self._lit, self._error = None, set(), error

    def want(self, notes: Iterable[int]) -> bool:
        """Light exactly these notes (MIDI 0 to 127), opening the keyboard first if needed: whether it worked."""
        wanted = set(notes)
        with self._lock:
            if self._port is None:
                name = self._listed()
                if name is None:
                    self._lit, self._error = set(), "No Exquis is connected to the PC: plug it in, then press the button again."
                    return False
                try:
                    self._port, self._name = self._open(name), name
                except Exception as e:  # noqa: BLE001: said on the page
                    self._drop(f"The PC could not open {name} ({e}): close what else uses it, then press again.")
                    return False
                self._error = ""
                if not self._send((NOTE_OFF, p, 0) for p in range(MIDI_NOTES)):
                    return False
            if not self._send(messages(self._lit, wanted)):
                return False
            self._lit = wanted
            return True

    def off(self) -> None:
        """Put out every note lit; nothing is opened for it."""
        with self._lock:
            if self._port is not None and self._send(messages(self._lit, ())):
                self._lit = set()

    def close(self) -> None:
        """Put the lights out and let the port go (the server stopping)."""
        self.off()
        with self._lock:
            self._drop("")

    def state(self) -> State:
        """Whether a keyboard is there (the port open, else an output named Exquis listed), its name, the notes lit
        and the last error."""
        with self._lock:
            name = self._name if self._port is not None else self._listed()
            return {"keyboard": name is not None, "name": name, "lit": sorted(self._lit), "error": self._error}
