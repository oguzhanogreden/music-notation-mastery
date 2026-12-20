"""Generate MusicXML for pitch identification."""

from .content.note_names import CLEFS, OTTAVA_MIN_LEDGER_LINES


def _step(pitch: str) -> int:
    """Diatonic position: one step per line or space."""
    return "CDEFGAB".index(pitch[0]) + 7 * int(pitch[1:])


def ledger_lines_outside(clef: str, pitch: str) -> int:
    """Ledger lines above the treble staff, or below the bass staff."""
    if clef == "treble":
        return max(0, _step(pitch) - _step("F5")) // 2
    if clef == "bass":
        return max(0, _step("G2") - _step(pitch)) // 2
    raise ValueError(f"Unsupported clef: {clef}")


def octave_shift(clef: str, pitch: str) -> str | None:
    """MusicXML octave-shift type, or None for a note written where it sounds.

    MusicXML keeps <pitch> as the sounding pitch; the type says which way the
    printed note moves from it: "down" is 8va, "up" is 8vb.
    """
    if ledger_lines_outside(clef, pitch) < OTTAVA_MIN_LEDGER_LINES:
        return None
    return "down" if clef == "treble" else "up"


def _octave_shift_direction(shift: str, placement: str, staff: int) -> str:
    return (f'<direction placement="{placement}"><direction-type>'
            f'<octave-shift type="{shift}" size="8" number="1"/>'
            f"</direction-type><staff>{staff}</staff></direction>")


def musicxml(clef: str, pitch: str) -> str:
    settings = CLEFS[clef]
    if pitch not in settings["pitches"]:
        raise ValueError(f"Unsupported {clef} pitch: {pitch}")
    notes = []
    for staff in (1, 2):
        start = stop = ""
        if staff == settings["staff"]:
            note = f"<note><pitch><step>{pitch[0]}</step><octave>{pitch[1:]}</octave></pitch>"
            shift = octave_shift(clef, pitch)
            if shift:
                placement = "above" if shift == "down" else "below"
                start = _octave_shift_direction(shift, placement, staff)
                stop = _octave_shift_direction("stop", placement, staff)
        else:
            # Keep the other staff present without introducing a visible rest.
            note = '<note print-object="no"><rest/>'
        notes.append(f"{start}{note}<duration>4</duration><voice>{staff}</voice>"
                     f"<type>whole</type><staff>{staff}</staff></note>{stop}")
    staff_notes = "<backup><duration>4</duration></backup>".join(notes)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Note</part-name></score-part></part-list>
  <part id="P1"><measure number="1">
    <attributes>
      <divisions>1</divisions>
      <key><fifths>0</fifths></key>
      <time><beats>4</beats><beat-type>4</beat-type></time>
      <staves>2</staves>
      <clef number="1"><sign>G</sign><line>2</line></clef>
      <clef number="2"><sign>F</sign><line>4</line></clef>
    </attributes>
    {staff_notes}
    <barline location="right"><bar-style>none</bar-style></barline>
  </measure></part>
</score-partwise>"""
