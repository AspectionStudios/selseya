# Canonical data

**Sounding** is the baseline edition for this repository. The Git tag `sounding` records the initial import. Subsequent accepted revisions belong on `main`. Each earlier edition is a historical snapshot. Do not concatenate their dictionaries or count their repeated examples as new evidence.

## Where to make a change

| Area | Authoritative files | Derived material |
|---|---|---|
| Grammar, spelling and reading conventions | [grammar.md](grammar.md) | grammar.pdf, guide.pdf |
| Released dictionary | [lexicon.tsv](lexicon.tsv) | usage.tsv, reader dictionary |
| Conventional compounds, regional forms and sayings | [families.tsv](families.tsv), [local-forms.tsv](local-forms.tsv), [sayings.tsv](sayings.tsv) | reader exercises and examples |
| Sign inventory and drawing rules | [script/strokes.txt](script/strokes.txt), [hands.py](hands.py), [language.py](language.py) | sign sheets and rendered examples |
| Spatial interpretation and conversation | [speech.py](speech.py), [continuity.py](continuity.py), [spatial.py](spatial.py), [trajectory.py](trajectory.py), [ellipsis.py](ellipsis.py), [pairing.py](pairing.py) | scene readings, pair-readings.tsv |
| Pronunciation | language.py, [voice.py](voice.py), [cadence.py](cadence.py), pairing.py | IPA strings and listener indexes |
| Literary and practice material | salt.txt, river.tsv, harbor.tsv, lessons.tsv, scenes.tsv, embed.py | offline reader and printed books |

The lexicon is the complete runtime table. Its first 1,200 entries are retained by the historical builders. Edit voices-source.txt for the next 400 and tide-words.txt for the last 300 before rebuilding those sections. Run build_voices.py followed by build_tide.py in a working copy and review the diff. The name *Sel+seya* uses two existing entries. It adds no dictionary row.

## Resolving disagreement

Use the recorded judgments and drawings in [evidence](evidence/) for what the creator actually supplied. Preserve conflicting observations. See [traceability](TRACEABILITY.md) for how the design developed. The original chat and turn index remain outside version control. Tests can verify the drawings from their archived checksums independently.

Use the grammar for the intended system and the Python modules for current executable behavior. Report disagreements with a minimal example and resolve them explicitly in the grammar, implementation and tests together. The original release log in verification.txt describes the full private Sounding build. The new repository name and its illustration are editorial additions.

Voices added regional and familiar usage, Tide added shared references and the play, Harbor added question repair, and Sounding added the Distinct pronunciation and inverse decoder. Everyday remains the default. The baseline includes all four developments.
