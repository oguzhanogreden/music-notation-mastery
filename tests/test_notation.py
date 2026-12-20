import unittest
import xml.etree.ElementTree as ET

from music_notation_mastery.content.note_names import CLEFS, OTTAVA_MIN_LEDGER_LINES
from music_notation_mastery.notation import ledger_lines_outside, musicxml, octave_shift


class NotationTests(unittest.TestCase):
    def test_ledger_lines_outside_the_grand_staff(self):
        cases = {
            ("treble", "F5"): 0, ("treble", "G5"): 0, ("treble", "A5"): 1, ("treble", "C6"): 2,
            ("treble", "G6"): 4, ("treble", "A7"): 8, ("treble", "C3"): 0,
            ("bass", "G2"): 0, ("bass", "E2"): 1, ("bass", "G1"): 3, ("bass", "F1"): 4,
            ("bass", "C1"): 5, ("bass", "C5"): 0,
        }
        for (clef, pitch), lines in cases.items():
            self.assertEqual(ledger_lines_outside(clef, pitch), lines, (clef, pitch))

    def test_octave_shift_threshold(self):
        self.assertEqual(OTTAVA_MIN_LEDGER_LINES, 4)
        # 8va has no card in the current range; check the treble side directly.
        self.assertIsNone(octave_shift("treble", "E6"))
        self.assertEqual(octave_shift("treble", "G6"), "down")
        self.assertEqual(octave_shift("treble", "A7"), "down")
        shifted = {(clef, pitch) for clef, settings in CLEFS.items()
                   for pitch in settings["pitches"] if octave_shift(clef, pitch)}
        self.assertEqual(shifted, {("bass", p) for p in "C1 D1 E1 F1".split()})

    def test_octave_shift_musicxml(self):
        for clef, settings in CLEFS.items():
            for pitch in settings["pitches"]:
                root = ET.fromstring(musicxml(clef, pitch))
                shifts = root.findall(".//direction/direction-type/octave-shift")
                if (clef, pitch) not in {("bass", p) for p in "C1 D1 E1 F1".split()}:
                    self.assertEqual(shifts, [], (clef, pitch))
                    continue
                self.assertEqual([(s.get("type"), s.get("size")) for s in shifts],
                                 [("up", "8"), ("stop", "8")])
                directions = root.findall(".//direction")
                self.assertEqual({d.get("placement") for d in directions}, {"below"})
                self.assertEqual({d.findtext("staff") for d in directions}, {"2"})
                # The start mark precedes the note and the stop mark follows it.
                children = [child.tag for child in root.find(".//measure")]
                note = len(children) - 1 - children[::-1].index("note")
                self.assertEqual(children[note - 1], "direction")
                self.assertEqual(children[note + 1], "direction")
                # <pitch> stays the sounding pitch the answer names.
                self.assertEqual(root.findtext(".//pitch/octave"), pitch[1:])

    def test_pitches_and_musicxml(self):
        expected = {
            "treble": ("1", "C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6".split()),
            "bass": ("2", "C1 D1 E1 F1 G1 A1 B1 C2 D2 E2 F2 G2 A2 B2 C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5".split()),
        }
        for clef, (staff, pitches) in expected.items():
            self.assertEqual(CLEFS[clef]["pitches"], pitches)
            for pitch in pitches:
                root = ET.fromstring(musicxml(clef, pitch))
                self.assertEqual(root.findtext(".//staves"), "2")
                self.assertEqual(
                    [(item.get("number"), item.findtext("sign"), item.findtext("line"))
                     for item in root.findall(".//clef")],
                    [("1", "G", "2"), ("2", "F", "4")],
                )
                self.assertEqual(root.findtext(".//pitch/step"), pitch[0])
                self.assertEqual(root.findtext(".//pitch/octave"), pitch[1:])
                pitched_notes = root.findall(".//note[pitch]")
                self.assertEqual(len(pitched_notes), 1)
                self.assertEqual(pitched_notes[0].findtext("staff"), staff)
                rests = root.findall(".//note[rest]")
                self.assertEqual(len(rests), 1)
                self.assertEqual(rests[0].get("print-object"), "no")
                self.assertNotEqual(rests[0].findtext("staff"), staff)
                self.assertEqual(root.findtext(".//backup/duration"), "4")
                self.assertIsNone(root.find(".//alter"))

