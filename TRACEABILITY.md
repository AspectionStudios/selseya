# What carries through to a conversation

The six headings in the request at lines 3771–3776 of evidence/transcript.txt organize this check. The full transcript and turn index remain private. The 19 drawings are in evidence/. The later chat supplies the continuation rows, the correction about grouping and the choice of three hands. The ten-word line predates the editorial vocabulary.

## 1. Phonology

Read *Sounds and pronunciation* alongside the register. In the reader change speech setting while keeping one inscription selected. Everyday speech has connected forms. Expanded speech retains cue spellings. Careful and upland are authored variants. There are no voice recordings. The program compares ten citation forms, thirty spatial examples, twenty-seven recorded grades and combinations and one clarification with the original cues. It expands KZK and ignores capitalization for this check. The spatial examples helped determine the rules. The distinction between a fitted rule and a stored reading matters for a new word. See voice.py, language.py, cadence.py, readings.py and test_integral.py.

## 2. Graphemics

In the reader enter a line in one hand and read it again in another. The same 24 roots, 12 fusions, six force signs, four historical vowels and two sacred forms persist across all three hands. The 144 individual vector drawings are preserved from the preceding approved set. See script/, qa/, verify_hands.py and native_test.py. The test removes sign labels, reconstructs from grouped vector paths and compares the re-rendering. It tolerates the loss of transcription case. Photographs, arbitrary path rewrites and identification of anonymous handwriting are outside its scope. Some early sheets mentioned in the transcript left no embedded image. See evidence/RECOVERY.md. Distinctness checks cover this inventory and the comparisons in qa/. They cannot prove worldwide uniqueness.

## 3. Fusion and invariant reality

Consult lines 559–608 and 2563 for the invariant and the two center readings. Try *Two accounts of a voice*. The event key keeps speaker-resolved participants and predicate together across the change of viewpoint. C01 retrieves the common event. C02 exposes separate positive and negative accounts. An observer cannot settle the dispute by moving a sign. The same physical reading order applies in all three hands. See spatial.py, continuity.py and native.py. Reverse the two steps in a bent joint, then try the direct corner. test_return.py checks contrasts at identical destinations.

## 4. Morphology and the quadrants

Lines 3835–3942 give the positions. Lines 4224–4438 supply an unbroken orbit through a change of identity. Lines 4491–4528 leave the listener's starting position free. Try *Which experience do you mean?* and change the fifth turn to DR. The excursion went there but began elsewhere. The correction and the new action must respect the departure. See the last grammar chapter, binding.py, field.py and trajectory.py. test_integral.py removes the contact lookup and exercises each speaker, each of 17 placements and all ten words separately and together. New inflections, precise equivalences and endpoint restrictions are editorial decisions.

## 5. Syntax, focus and memory

Lines 5189–5364 motivate recursion and the contrast among alternating, grouped and nested forms. Lines 5467–5576 motivate successive visits, a change of anchor and the continuing influence of Lous. Lines 5624–5738 include internal zeros and removal trials. The continuation adds preferred middle positions, grouping, uncertain simultaneous timing and a confirmed zero on Lambu. The archival table retains an early description of proximity as simultaneous in Contact 13. The reader follows the subsequent correction. A still grouping by itself has no duration.

Open Contact 01 through Contact 24. Compare the evidence and fitted calculation separately. The model agrees at 111 of 119 numeric positions including inferences. It misses eight in five trials. Inspect estimated-contacts.tsv to locate every difference. The reader preserves the trial value where known. A zero still lets the word operate. A question mark withholds a judgment. Changing a mark does not authorize a fresh measured count.

The inherited opening can leave an action outstanding across speakers. Ordinary participant marks specify who can supply it. Rejected replies leave the prior state available. In test_living.py vary all six orders of a three-part clause, the departure and the speaker. In test_integral.py test questions, interruptions, older memories and seeded combinations. usage.tsv supplies an exercise per entry. Grammatical fit alone cannot establish idiomatic use. The small English drafting aid covers a subset of this grammar.

## 6. History

Read *The history behind the script* with the first two register plates. history.py gives the proposed developments. The register follows each of the ten modern readings through its changes. Compare the same phrase in the three hands. These are fictional histories and editorial drawings. All 33 written trials, including alternate preferences, remain available for comparison in the register.

## Reproducing this edition

Run usage.py and make_reader.py from this directory with Python 3.11 or later. Run check_living.py with Playwright and Chromium installed. For the books see README.md. verification.txt records the tests on the extracted distribution. The browser tests exercise the reader with networking disabled. A separate learner would be needed to establish ease of acquisition or unprompted comprehension. A protocol is in *Testing this edition with another reader*.

## Extension requested after the transcript

All ordinary letters now serve as hosts and guests. The special inventory at lines 2536–2547 survives alongside the new construction. The source judgments about Ma + Z constrain the old forms. They do not independently attest the new root responses. See *Writing one root through another* in the grammar. The four added words contain the previously unused ee root in a lexical stem.

Run test_pairs.py for the isolated readings, three-hand round trips, scope and conversation repairs. pair_clauses.py tests each ordered pair and placement in a clause with a host taken from the dictionary. ink_test.py uses PyMuPDF to test each physical intersection by rasterizing its two strokes separately. It also checks the rendered centers for duplicates. pair_book.py builds the final ten plates from the compositor. The printable matrices show all intersections and overlays. The reader compares all 18 forms in context. No claim of human reading speed or real-world historical attestation follows from these checks.

## Voices

The later request for vocabulary, idioms, irregularity, dialects and testing led to the Voices edition. The new linguistic conventions are editorial. The earlier speaker evidence and all Roots entries remain intact. The 400 additions consist of 362 entries grouped by domain plus 38 local alternatives. The 36 inflected stems and the 16 familiar expressions are outside that headword count.

The reader, command-line conversation and assessment use the same parser. See varieties.py for normalization before a turn and local realization after it. local-forms.tsv and sayings.tsv hold the alternatives. river.tsv supplies translations for 78 turns in 18 conversations. test_voices.py checks regional replays, negatives, grade selection, idiomatic scope and changes of speaker. trial.py tests new items against manually specified readings after removing labels from native inscriptions. Assessment input items are excluded from the supplied conversation examples by an exact line check. This is a software check within the same project. No independent person participated. The separate assessment and production rubric support such a study without inventing its outcome.

## Tide

The earlier placement experiments motivate selecting a particular act after a conversational interruption. The nine forms and their rules are editorial choices. See ellipsis.py, speech.py, the chapter Speaking across a pause, and turns 34 and 53 of salt.txt. Test_tide.py (lowercase filename) contrasts selection by root and by destination. The archived transcript remains verbatim.

The 300 added dictionary rows come from tide-words.txt and build_tide.py. The hundred conventional readings in families.tsv are counted separately. The play and the partner exercise are authored here. Test_partners.py (lowercase filename) checks possible exchanges after removing labels from rendered signs. The test has access to the same sign inventory and parser. It measures consistency. Human participant results would require separate evidence.

## Harbor

The repeat request already occurs in At the clinic. Extending senuy to an indexed question, and allowing guesses followed by repair, are editorial decisions. See speech.py functions reopen and exchange, harbor.tsv, the chapter Returning to a question, and the offline reply controls. test_harbor.py compares outcomes with fixed expectations after removing SVG labels. It uses the project decoder. No human performance data were collected.

## Sounding

The Distinct pronunciation is a new editorial convention prompted by the Harbor NLP audit. See pairing.py, language.py, cadence.py and trajectory.py. The earlier contact evidence and spellings remain unchanged. See listener.py for the inverse model and evaluate.py for the turn-aware learner. The numeric and phonetic results in audit/ use synthetic inputs.
