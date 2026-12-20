"""Natural-note ranges and stable deck identifiers."""

DECK_NAME = "Music Notation Mastery"
DECK_ID = 1715014201
# A note this many ledger lines or more above the treble staff is written 8va,
# and one as far below the bass staff 8vb. Ledger lines between the staves stay.
# Up to and including 3 ledger lines are read directly (a piano teacher's
# guidance), so octave signs start at 4.
OTTAVA_MIN_LEDGER_LINES = 4
# Keep these IDs and note GUID inputs stable across rebuilds.
CLEFS = {
    "treble": {
        "staff": 1,
        "core_pitches": "C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6".split(),
        "pitches": "C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6".split(),
    },
    "bass": {
        "staff": 2,
        "core_pitches": "C2 D2 E2 F2 G2 A2 B2 C3 D3 E3 F3 G3 A3 B3 C4".split(),
        "pitches": "C1 D1 E1 F1 G1 A1 B1 C2 D2 E2 F2 G2 A2 B2 C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5".split(),
    },
}
