# First voices

A beginner course in Selseya, using the Sounding edition. Start without a dictionary or programming tools.

**[Download the interactive course](https://raw.githubusercontent.com/AspectionStudios/selseya/beginner-curriculum/beginner/start.html)** · **[Read the 12-page workbook](First-voices.pdf)**

If GitHub shows source text, open [start.html](start.html) and choose **Download raw file**. Open the saved HTML in a browser. It contains the illustrations, exercises and sound clips and works offline. The workbook is a printable companion. The answer key begins on page 11.

## A first week

| Session | Learn | Try it without a model |
|---|---|---|
| 1 | Lessons 1 and 2 · direction and roles | Draw *mi* from memory. Reverse who sees whom by swapping the two role marks. |
| 2 | Lessons 3 and 4 · sides and corners | Place the same voice in each corner. Give a reason for each choice. |
| 3 | Lesson 5 · three upper rights | Listen to a direct corner and both bent routes. Explain which impression comes first. |
| 4 | Lesson 6 · the center | Draw a crossing and an overlay. Explain which one keeps conflicting accounts separate. |
| 5 | Lesson 7 · picking up a memory | Reverse the two sightings. Predict the singer before checking the answer. |
| 6 | Lesson 8 · movement | Trace a bend in one beat, then the same two steps in separate beats. |
| 7 | Reading · three scenes | Cover the translations. Write your own fourth scene and tell a partner why the reply works. |

Try a few **Practice** items after each session. The 216 items combine 12 guest roots with 18 placements on the first cell of *melu*. Each works in both directions. **Shuffle unsolved** draws from the remaining items. Correct answers count once per item across both modes. Progress uses local storage when available. Drawings are temporary.

**Writing** follows the manuscript skeletons in [strokes.txt](../script/strokes.txt). The stroke sequence is a suggested practice order. **Listen** gives 12 single words and the 18 voice joins. The synthetic clips use eSpeak NG with approximated vowels and stress. Use the printed IPA for reference. They are teaching aids, with no claim of native-speaker validation.

## Speak a new line

[**Selseya Speak**](../tts/README.md) can synthesize a phrase you write. Hear the [Fenrir](../tts/am_fenrir.wav) and [Heart](../tts/af_heart.wav) samples. Each reads the name, “I see a friend,” the three upper-right routes and the two singer replies. Compare the length of the z in the final pair.

## Continue in the full language

Open the main [offline reader](../reader.html) to edit sentences. Start with *Who sings? · friend* and *Who sings? · child*. Compare Everyday and Distinct. Read [the quadrant plates](../manuscript/quadrants.pdf) for orbit and interruption, then [the paired roots](../manuscript/joins.pdf) to compare all three hands. The [grammar](../grammar.md) explains where the examples come from.

## Build and check

From the repository root with Python 3.12, run `python beginner/build.py`. This uses the supplied audio.json, checks native spellings by decoding unlabeled vectors and builds the standalone file. The original script, lexicon and parser remain the reference.

Run `python beginner/check.py` with Playwright, PyMuPDF and Chromium at /usr/bin/chromium to exercise the offline course and regenerate the PDF. Optional audio regeneration uses `python beginner/voice_samples.py` on Linux with espeakng-loader 0.2.4 and FFmpeg. Only the generated audio is embedded.
