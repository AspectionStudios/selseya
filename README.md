# Selseya — A Natural Language

![Sel+seya in the manuscript hand](script/selseya.svg)

**Selseya** is the working name for the naturalistic constructed language of *Horrifying Sorrys of Reality*. In its own vocabulary, *sel* means a record or preserved trace and *seya* means a tongue or language. Together they suggest **the language of preserved traces**.

The name is a new compound. Write **Selseya** in English, enter **`Sel+seya`** in the reader, and pronounce it **/ˌsɛlˈsɛja/**. The plus sign marks the boundary between the two roots.

> `Mi{H02:L} halu sel+seya{H02:R}.`  
> I speak Selseya.

## Offline voice studio

[Download Flow 8](https://github.com/AspectionStudios/selseya/releases/tag/flow-8) · [Studio guide](tts/studio/README.md) · [Test results](tts/milestones/flow-8/Results.md) · [Listen to Flow 7 and 8](tts/milestones/flow-8/Compare.wav)

Extract the whole archive and open Speak.html. Select a scene and press Speak. Save NLP data exports the planned reading and timing alongside the WAV. The release includes both voices, local inference and offline verification scripts. The tag `flow-8` preserves this baseline as work continues on `voice-development`.

## Learn Selseya from the beginning

[First voices](beginner/README.md) starts with two signs and builds toward a conversation. Follow eight lessons, trace all 48 signs, compare 18 ways to join two roots and practice with 30 synthetic sound clips.

[Interactive course](beginner/start.html) · [Printable workbook and answers](beginner/First-voices.pdf)

## See how a memory changes a sentence

Download [reader.html](reader.html) and open the saved file in a modern browser. It works offline. Choose **Who sings? · friend** and then **Who sings? · child**. Compare the third turn in each scene.

| Reply | Meaning | How the singer is found |
|---|---|---|
| `Ehi{R08:L} yer.` | The friend sings. | Recall the sighting marked with the change root on the left. |
| `Ehi{U02:L} yer.` | The child sings. | Recall the most recent arrival on the left. |

The everyday pronunciations coincide. Choose **Distinct** to see the pronunciation difference. A longer *z* signals the second reading. The script runs right to left. Its Latin transcription follows speaking order from left to right.

## Start with the Sounding edition

| For | Open |
|---|---|
| The current sources and their authority | [Canonical data](CANON.md) |
| The grammar and literary texts | [Book](grammar.pdf) · [Editable text](grammar.md) |
| The 1,900 dictionary entries | [Lexicon](lexicon.tsv) · [Usage](usage.tsv) |
| The 48 signs and three hands | [Sign chart](script/all-48.pdf) · [Writing styles](script/three-hands.png) |
| Spatial writing | [Field guide](guide.pdf) · [Root intersections](manuscript/joins.pdf) |
| A play in nine movements | [The Salt Ledger](manuscript/salt.pdf) |
| Learning and testing | [Reader guide](GUIDE.md) · [Computational evaluation](audit/Report.pdf) |

Run `python check_canon.py` from the repository root with Python 3.12 to verify the reference inventory and name. For the original computational experiments see [the evaluation notes](audit/Report.md). Those results cover generated inputs in specified constructions. Human fluency and recorded speech recognition remain unmeasured.
