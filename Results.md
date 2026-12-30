# Selseya Flow 8

Open Speak.html in desktop Chrome or Edge after extracting the complete archive. Select Short and long z, then Speak. Save NLP data exports the current take. The JSON includes speaker, text, canonical reading, approximate performance pronunciation, acting cue and start/end seconds. Traditional cues keep their original pronunciation guides in reading. The audio and JSON share the same timeline. No speech recognizer generates the text.

## Checks against the archived data

| Test | Result |
|---|---|
| Canonical pronunciation matched archived text including separated punctuation | 13,000 / 13,000 |
| Distinct original clauses, unique full recovery | 1,500 / 1,500 |
| Distinct held-out clauses, unique full recovery | 10,000 / 10,000 |
| Everyday unique full recovery | 1,483 / 1,500 |
| Everyday intended reading among candidates | 1,500 / 1,500 |
| Dialogue answer matched archived grammar and tree prediction | 544 / 544 |
| Source and reconstructed turns gave identical parser output | 543 / 543 in each register across 143 scenes |

The existing listener used only the canonical reading to recover marked clauses. Its template covers two participants and one marked transitive verb. Everyday retained the exact same candidate sets, including 17 ambiguous full readings. The earlier 1,486 figure concerns labels alone. Dialogue testing used Studio text with speaker order and compared against archived predictions. It did not refit the old classifier. Matching this corpus tests consistency with existing rules. It cannot establish that every new sentence is grammatical.

Four offline Chromium WAV and JSON pairs covered 14 phrases. The bundled validator verified timing endpoints, performance and canonical readings and rejected 16 deliberately damaged fields. The two isolated Ehi replies need antecedents. Replaying the exported texts as B after the archived sightings recovered shen (friend) for R08 and mey (child) for U02. The marked question returned lena as source, rima as target, beru as relation, R01 above, negative and interrogative. Browser tests loaded via a temporary loopback server, then went offline. The final initial-z change was retested on Short and long z and Marked question. Ten cues and Fever were exported before that change and have no initial long z.

## What you can hear

Flow 8 removes the extra schwa after a final tap. Expressive deliveries can follow stress through clusters, recognize more vowel targets and give adjacent vowels in cue sequences extra time. The word-initial long z at the start of a render group extends the frication by crossfading short segments of that same voice. Extending the neural duration alone could cause a repeated vowel. Other positions still use neural duration. A faint sound can remain before z, particularly in Heart. These English-trained voices approximate Selseya.

The audio-only probe distinguishes just two isolated Ehi replies. It counts 5 ms steps with high second-difference energy in the initial 600 ms. This is a proxy for frication, sensitive to other sounds. A cutoff learned on one voice was applied to the other. The original three speeds gave 22/24 and two additional speeds with frozen cutoffs gave 14/16. All 20 matched pairs had a higher value for the long z. Four recordings crossed the wrong absolute threshold. This small synthetic test cannot measure open speech recognition, human comprehension or overall naturalness.

## Reproduce offline

Inside NLP with Python 3.11 or later, run the following without extra packages.

    python ingest.py
    python ingest.py "examples/final8-Marked question.json"
    python verify_exports.py
    python probe.py

You can pass your own exported JSON to ingest.py. An empty marked_analyses list means no match under that narrow template. The grammar field uses the script and may need preceding turns or whole sentences. Do not use the JSON as proof of what can be heard. The included code under source is a snapshot of the voice changes. The browser already contains model and runtime files. Native rebuilding requires the original repository and separate build assets.
