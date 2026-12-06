"""General MIDI programs by family: one table of the standard's groups, and the two ways we name them.

General MIDI numbers its 128 sounds (programs 0-127 here, 1-128 in its own list) in 16 groups of
eight (`GROUPS`). Two views name a note's family from its program:
  reference_family  the reference scores' families (hearsight/reference.py): the ensemble group is
                    strings, but for choir aahs, voice oohs and synth voice (52-54), which are "voice"
  band_family       band mode's display (models/band/notes.py): keyboards (piano, chromatic percussion,
                    organ) are "keys", ensembles "strings" with the choir and voice programs, brass, reed
                    and pipe "winds", leads, pads and effects "synth"
The choir differs on purpose: a reference names a sung part, while band mode's note model (YourMT3+)
decodes choir on its strings channel, so band mode shows it with the strings (it finds singing voice
under programs 100/101: notes.py, a Model habit).
"""

# The 16 groups of eight programs, in order: group k holds programs 8k to 8k + 7
GROUPS = ("piano", "chromatic percussion", "organ", "guitar", "bass", "strings", "ensemble", "brass",
          "reed", "pipe", "synth lead", "synth pad", "synth effects", "ethnic", "percussive", "sound effects")
VOICE_PROGRAMS = range(52, 55)  # choir aahs, voice oohs, synth voice (in the ensemble group)

_REFERENCE = {"chromatic percussion": "mallets", "ensemble": "strings", "synth effects": "synth pad",
              "ethnic": "other", "percussive": "other", "sound effects": "other"}
_BAND = {"piano": "keys", "chromatic percussion": "keys", "organ": "keys", "ensemble": "strings", "brass": "winds",
         "reed": "winds", "pipe": "winds", "synth lead": "synth", "synth pad": "synth", "synth effects": "synth",
         "ethnic": "other", "percussive": "other", "sound effects": "other"}


def group(program: int) -> str:
    """The General MIDI group of a program (0-127)."""
    return GROUPS[program // 8]


def programs(*groups: str) -> frozenset[int]:
    """The programs of these groups."""
    return frozenset(p for p in range(8 * len(GROUPS)) if group(p) in groups)


def reference_family(program: int) -> str:
    """A reference's family of a program (0-127): piano, mallets, organ, guitar, bass, strings, voice, brass, reed,
    pipe, synth lead, synth pad, other."""
    if program in VOICE_PROGRAMS:
        return "voice"
    return _REFERENCE.get(group(program), group(program))


def band_family(program: int) -> str:
    """Band mode's display family of a program (0-127): keys, guitar, bass, strings, winds, synth, other."""
    return _BAND.get(group(program), group(program))


KEY_PROGRAMS = programs("piano", "chromatic percussion", "organ")  # band mode's "keys": 0-23
BASS_PROGRAMS = programs("bass")  # 32-39
