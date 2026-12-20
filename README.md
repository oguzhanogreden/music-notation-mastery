# Music Notation Mastery

An Anki deck generated with Python, managed by [uv](https://docs.astral.sh/uv/).
[OpenSheetMusicDisplay](https://github.com/opensheetmusicdisplay/opensheetmusicdisplay)
renders the notation as PNGs; [genanki](https://github.com/kerrickstaley/genanki)
bundles the cards and images into an `.apkg` file. Cards work offline.

## Pitch identification

51 cards, one for each natural note in these ranges, including ledger lines:

| Tagged group | Range | Cards |
| --- | --- | --- |
| Treble clef::Core | C4–C6 | 15 |
| Bass clef::Core | C2–C4 | 15 |
| Treble clef::Extended | C3–B3 | 7 |
| Bass clef::Extended | C1–B1 and D4–C5 | 14 |

Start with the 30 Core cards, then introduce the 21 Extended cards as needed.
All cards live in one deck, **Music Notation Mastery**, with no sub-decks.
Tags let you filter by `treble` / `bass`, `core` / `extended`, note letter
(`note_C` through `note_B`), and octave (`octave_1` through `octave_6`).
Every note also has the `pitch` tag.
Together these cover 36 unique natural pitches from C1 to C6 (five octaves),
with C3–C5 practiced in both clefs.

The front shows a grand staff (treble above bass) with a single whole note on
the staff being tested; the other staff stays empty. The answer shows the letter,
scientific pitch name (middle C is C4), clef, and a piano graphic highlighting the
exact key on an 88-key keyboard with a larger close-up. The answer also plays
a three-second piano MP3, with Anki’s replay control. Focus on the letter first;
the octave is included as a reference. There are no accidentals or time signatures.

Notes far outside the grand staff are written the way a player meets them: with
an octave sign instead of many ledger lines. A note that would need
`OTTAVA_MIN_LEDGER_LINES` (currently 4) or more ledger lines above the treble
staff is written an octave lower under an 8va mark; one that far below the bass
staff is written an octave higher under 8vb. Ledger lines between the staves are
kept, since there a player changes clef rather than using an octave sign. In the
current range this marks four bass cards with 8vb: C1, D1, E1 and F1, drawn
where C2–F2 sit. No treble note reaches 8va (C6 needs two ledger lines). The
MusicXML keeps the sounding pitch, so the answer still names C1–F1. Change the
threshold in `src/music_notation_mastery/content/note_names.py` and the
expectations in `tests/test_notation.py`; note GUIDs do not change.
## Build

Install uv and Node.js 22 or newer (with npm), then run from this directory:

```sh
uv sync --locked
npm ci --prefix renderer
uv run build
```

Import `build/music-notation-mastery.apkg` in Anki using **File → Import**.
Individual images are in `build/media/`. Dependencies are downloaded at setup;
subsequent builds run locally without a browser or network access.

Python generates the MusicXML and assembles the deck. The small Node.js helper
in `renderer/render_notes.mjs` runs OpenSheetMusicDisplay using jsdom and canvas.

Deck/model IDs and note GUIDs remain stable across builds. Keep them unchanged
when editing content so Anki can recognize existing notes on reimport. To adjust
the ranges, edit the pitch lists in `CLEFS` in `src/music_notation_mastery/content/note_names.py` and their test
expectations. Existing cards may retain their previous deck placement on reimport;
use the Anki browser to move existing pitch cards into **Music Notation Mastery**.
Reimporting does not remove older notes: delete unwanted rhythm and time-signature
notes in Anki, then delete the empty sub-decks. Old tags may also remain on reimport;
remove obsolete `part_01` and `note_names` tags in the browser if desired.

## Check

```sh
uv run python -m unittest discover -s tests -v
node --test tests/test_pianos.mjs
```

The checks render all 51 notation images and 36 shared piano images and inspect the packaged database and media,
including pitches, clefs, card counts, media references, and stable note IDs.

## Project structure

- `src/music_notation_mastery/content/`: learning content; currently natural-note ranges.
- `src/music_notation_mastery/notation.py`: MusicXML generation.
- `src/music_notation_mastery/anki.py`: card templates, stable note IDs, and packaging.
- `src/music_notation_mastery/build.py`: rendering and package build orchestration.
- `src/music_notation_mastery/cli.py`: the `build` command.
- `renderer/`: Node.js notation renderer and its dependencies.
- `tests/`: notation and package checks.
- `build/`: generated media and deck files (ignored by Git).

Run builds from this source checkout; the Python build uses the renderer beside
`src/`. The scope is natural-note pitch identification only.

Piano answer graphics are generated offline by `renderer/render_pianos.mjs` using
[piano-chart](https://github.com/ailon/piano-chart), with svgdom providing SVG layout
and canvas producing PNGs. No runtime JavaScript or network is required in Anki.
The note-name model appends a `Piano` field while preserving existing field order
and note GUIDs. When reimporting, allow Anki to update the note type and templates
if prompted so the new answer field appears.

Packaged media filenames include a hash of their contents. When an image changes,
its filename and the note's image reference change together, allowing reimports
to update the graphic without changing the note GUID or its learning history.

## Piano audio

36 MP3 clips are bundled in `assets/audio/`, shared by the 51 note-name cards.
Playback is on the answer side only and works offline. Audio uses Anki's normal
playback preferences. Existing note GUIDs are preserved; the note type appends a
`Sound` field. Allow note and note-type updates when reimporting.

Source: **Salamander Grand Piano V3 by Alexander Holm**, licensed under
[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
See `assets/audio/README.md` and `assets/audio/LICENSE.txt` for provenance and
license details. Attribution is also included in the deck description.
Clips use velocity layer 8, are repitched by at most one semitone where needed,
trimmed to three seconds, faded, mixed to mono, and encoded as 128 kbps MP3.

Normal builds use the bundled files. To regenerate them, install FFmpeg and run:

```sh
uv run python -m music_notation_mastery.audio
```

The first regeneration downloads the required original FLACs into
`build/audio-sources/`; subsequent regenerations reuse them.
