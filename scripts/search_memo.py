"""Answers the checks ask for thousands of times, kept once found (in the checking process only).

- The breadth-first searches of hearsight/triads.py: the ring of P and R cycles joined by the diminished seventh
  chords (dim_region, octa_neighbours, octa_steps: the towers of the theory guide) and the steps with fifths
  (steps_with_fifths: "Where can I go from this chord?"), each found by searching from scratch; the checks of the
  browser's copy (theory_js_test.py) and of the guides (guide_page_test.py) ask them for every pair of chords, again
  and again.
- Small functions asked a million times for a few thousand different inputs by the properties (theory_props_test.py):
  how far a voice goes (triads.step: 144 pairs of notes), a chart's chord seen from the home note (moves._seen) and
  the dominant kind between two chords' readings (moves._dominant_kind).

`keep()` replaces them, in the checking process only, by copies that remember each answer: the same answers (what is
returned is only read: a number, a tuple, or a list no caller changes), found once. The modules' own calls go through
them too, as Python looks a module's functions up when it calls them. An input that cannot be a key (a set among the
arguments) is answered as before, not remembered. A planted mistake (scripts/mutation_test.py) is still seen: the
copies remember what the changed code answers.

A check that asks other functions again and again hands them to `keep` too (guide_page_test.py: what the change
and shapes figures are compared with, the same pair of chords in every key and under every measure).

Usage (in a check, before its first call):
  import search_memo
  search_memo.keep()
"""

import functools

from hearsight import moves, triads

KEPT = {triads: ("dim_region", "octa_neighbours", "octa_steps", "steps_with_fifths", "step"),
        moves: ("_seen", "_dominant_kind")}


def remembering(f):
    """`f` with its answers kept by its arguments; arguments that cannot be a key go straight to `f`."""
    kept = functools.cache(f)

    @functools.wraps(f)
    def g(*args):
        try:
            return kept(*args)
        except TypeError:   # an unhashable argument (or f's own TypeError: raised again by f)
            return f(*args)
    g.remembers = True   # type: ignore[attr-defined]
    return g


def keep(also=None):
    """Put the remembering copies in place (once: a second call changes nothing); `also` {module: names} adds a
    check's own to them."""
    for module, names in {**KEPT, **(also or {})}.items():
        for name in names:
            f = getattr(module, name)
            if not getattr(f, "remembers", False):
                setattr(module, name, remembering(f))
