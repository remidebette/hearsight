"""The breadth-first searches of hearsight/triads.py kept once found, for the checks that ask them thousands of times.

The ring of P and R cycles joined by the diminished seventh chords (dim_region, octa_neighbours, octa_steps: the
towers of the theory guide) and the steps with fifths (steps_with_fifths: "Where can I go from this chord?") are found
by searching from scratch each time; the checks of the browser's copy (theory_js_test.py) and of the guides
(guide_page_test.py) ask them for every pair of chords, again and again, which took most of their time. `keep()`
replaces them, in the checking process only, by copies that remember each answer: the same answers (a list returned is
only read), found once. triads.py's own calls go through them too, as it looks its functions up when it calls them.
A planted mistake (scripts/mutation_test.py) is still seen: the copies remember what the changed code answers.

Usage (in a check, before its first search):
  import search_memo
  search_memo.keep()
"""

import functools

from hearsight import triads

SEARCHES = ("dim_region", "octa_neighbours", "octa_steps", "steps_with_fifths")


def keep():
    """Put the remembering copies in place (once: a second call changes nothing)."""
    for name in SEARCHES:
        f = getattr(triads, name)
        if not hasattr(f, "cache_info"):
            setattr(triads, name, functools.cache(f))
