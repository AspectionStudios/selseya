# Selseya Voice Studio · Flow 8

See Results.md for the Flow 8 audio comparison, Save NLP data and the included offline Python verifier.
Extract the whole folder. Open Speak.html in desktop Chrome or Edge and wait for the voice files to load. Choose When the fever broke, select Quiet exchange and press Speak. The result plays after all turns finish rendering. Use Save WAV for a 24 kHz mono recording. The examples synthesize locally each time.

For dialogue, start each line with A: or B: followed by a space. Speaker A uses the voice you select and B takes the other voice. Consecutive lines from one speaker are read together. Add punctuation at the end of each sentence. Text without labels defaults to A. Choose a shorter example on slower computers. A long reading may take several times its playback length to generate.

    A: Mi{H02:L} melu{U02:UL} shen{H02:R}.
    B: Asnakazé mey{H02:L}?
    A: Nei.
    A: Naye mey{H02:L} melu{U02:UR} shen{H02:R}.

If local HTML files are blocked and Python is available, run the following inside the extracted directory and visit http://127.0.0.1:8765/Speak.html

    python -m http.server 8765 --bind 127.0.0.1

A local server was used for the Chromium test. It was stopped after the files loaded and networking disabled before synthesis. No online speech service, account or model download is needed. The first load expands large model files in memory.

## Compare two readings

Choose a scene, press Speak and then Keep take. Change the cast, line directions or tempo and press Speak again. Each player pauses the other. The kept take has its own WAV download. Restore settings and script copies the earlier settings into the editor. Use Replace kept take to swap it out. Reloading or closing the tab clears both takes.

The three cast buttons change only speaker assignment and delivery. Quiet exchange starts with Heart, with both speakers warm. Contrasting voices gives the second speaker a livelier response. Trade places starts with Fenrir, with Heart replying more quietly. The same controls are available individually.

In the text beneath the native script, gold shows the word the planner chose to emphasize. The ‖ symbol shows an extra break that the planner placed inside a long line. It does not appear in the original writing. Try Ten cues to hear how the phrase groups follow the relationships between words. The guide shows intended phrasing, not measurements from the recording.

## How it works

Flow 7 adjusts vowel color with the selected speaker’s own voice profile and a smooth filter. A short-term memory of recent turns can influence how quickly and strongly a speaker comes in. In warm and lively deliveries, a question containing an interrogative word receives a different emphasis from a yes-or-no question. These are interpretations for performance. They leave the word forms and script intact.

The embedded Selseya code plans pronunciation, renders the signs and supplies cadence scores. A first pass through the duration predictor places the sounds. The second pass changes pitch before decoding and uses adjusted durations. The player then applies smooth gain changes. Familiarity follows exact word spellings from the immediately preceding phrase across speakers. Questions, short replies and repeated openings affect timing. The fourth visit in the reopening example has its own emphasis. These performance choices remain experimental. Synthetic English-trained voices can still color vowels, taps and inherited cues. Phrase replay boundaries are estimated.

The browser model includes an added frequency multiplier and a separate duration-only graph from modified Kokoro. See NOTICES.txt and Apache-2.0 for attribution. No training took place.

## Source

The source directory contains the new code for the beginner-curriculum branch of AspectionStudios/selseya. Copy its tts directory over the checkout to rebuild. Prepare the model and browser dependencies described in tts/README.md. Run from the repository root with the root and tts on PYTHONPATH.

    python tts/studio/graphs.py tts/assets
    python tts/studio/build.py tts/assets
    python tts/studio/check.py
    python tts/studio/verify.py tts/studio/offline "A correction"

The planner test uses synthetic frame counts. The browser test uses actual inference and needs Playwright with Chromium. The optional Python renderer uses the same delivery rules and may differ slightly in timing and sound. Pass it a prepared assets directory and a text filename. It writes a WAV beside the text with the same stem, replacing any existing WAV of that name.

## Flow 4 changes

Use Six endings to audition statement, disclosure, lament, command, inquiry and ritual seal in that order. The model receives familiar punctuation as a sound proxy, while the script and performance planner preserve the original signs. Pitch and loudness curves are performance choices. They do not define new rules for the language. Short repeated phrases use separate synthesis passes. The Cancel control discards the current render and reloads the local voice. Browser replay cuts move to a nearby quiet point when possible.

Inputs are limited to 900 characters, 24 phrases per uninterrupted speaker turn, 40 words and 300 model symbols per phrase. Even within these bounds, long clauses can sound mechanical or drift on the last syllable. Some force contrasts are subtle. Study and Animated are the most demanding combination. Chromium on a desktop is the tested environment.

To repeat the stress tests, use the repository setup above. Use a fresh directory for wavecheck outputs, since existing results there are replaced.

    python tts/studio/endurance.py tts/assets
    python tts/studio/timercheck.py tts/assets
    python tts/studio/wavecheck.py tts/assets test-output
    python tts/studio/verify.py tts/studio/offline "Rapid replies" "Six endings" "One corner"

## Directing a scene in Flow 5

Choose When the sound fades, set Speaker A to Heart, A delivery to Warm and B delivery to Lively. Leave tempo at Natural and expression at Balanced. Listen to the silence after the question and the quieter affirmative Nei. To compare the same casting with the earlier version choose Flow 4 and Match A.

Warm lets a short response take time and softens the end of the phrase. Lively comes in sooner with stronger changes in pitch and emphasis. When consecutive lines have the same number of words and one changes, the new word receives extra attention. In other cases the voice follows the existing Selseya prominence rules and highlights certain response particles. The controls apply to the performance only. They do not alter spelling or establish new grammatical rules. There is no added creak effect.


## Flow 6 · A quiet yes

Open Listen.html to compare performances. To perform the final scene, open Speak.html, choose A quiet yes and set Speaker A to Heart, A delivery to Warm and B delivery to Lively. Leave the register at Distinct, tempo at Natural and expression at Balanced. Click in a line to set or clear a direction. The optional [hesitant], [urgent], [relieved] and [gentle] notes go after the speaker label and before the words. Each note covers the line and is removed before pronunciation and script rendering. Notes count toward the text limit. A one-word reply can be voiced in the same breath as the explanation on the following line. In that case timing and pitch change per phrase while the speaker style is shared.

The original scene is When the sound fades in the root pairs collection. The direction is one interpretation. The spelling and signs have not changed. The spatial emphasis feature compares successive phrases with a common stem and different attachment marks. It highlights a vowel near the first changed sound. It cannot resolve every contrast, especially ones neutralized in speech.

Flow 5 could overwrite the second speaker's setting after the opening line. The selector now remains independent through successive turns. Castcheck verifies settings and directions. The planner checks use simulated frame counts. Listening remains subjective and occasional consonant artifacts remain possible. The examples in Takes are separate renders and can differ slightly from browser playback.

    python tts/studio/castcheck.py
    python tts/studio/verify.py tts/studio/offline "A quiet yes"


## Additional checks for Flow 7

    python tts/studio/rhythmcheck.py
    python tts/studio/reactioncheck.py
    python tts/studio/verify.py tts/studio/offline "Rapid replies" "Ten cues" "When the fever broke"
