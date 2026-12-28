# Contrast experiments

The edition treats source readings, designed contrasts, and executable checks as three kinds of evidence. The source readings are retained in their original notation. The executable contrasts test the consistency of the new rules. They do not stand in for additional listeners.

## Source comparisons

| Test | Result | Consequence for the edition |
|---|---|---|
| Four center attachments in the Ma/Ne × Z/K design | 4/4 had effects on both sides of the base | Central bilateral realization is the productive default. |
| Horizontal Ma versus Ne | A simple suffix rule works for four horizontal Ma trials and fails on three of the four horizontal Ne trials | Direction cannot determine the entire surface form independently of the base. The reference grammar preserves inherited realizations as lexical readings and treats vowel mappings as a productive analogy. |
| Three routes to upper right | All three outputs differ for Ma+Z | The two sequential routes and direct diagonal have three junction shapes. |
| Repeated first control | G02 and G07 retain 2–1–2 with different pronunciations | The edition distinguishes grouping from choice of oral realization. |
| Reversal and recitation | G22A and G22B were read right to left despite reflection | A fixed right-to-left convention is useful. Physical position remains a separate attribute of fusion. |
| Six trio permutations | All confirmed three contacts on the middle word and a middle–final group. Only three report both outside counts. | The middle–final grouping guides these readings. Counts alone cannot supply the missing values. |
| Full, reordered, and deletion lines | Some high-contact words never anchor, and some zero-contact words change the whole line | Grouping, influence, contact and anchoring are distinct. |
| Implicit argument and record | Standalone Mãt signals an unfinished target, Asnakazé can invoke an unstated earlier experience, and Mazkad can inherit unstated self-knowledge | The discourse model represents an implicit dependency in all three cases. |

## Productive contrasts

Run `python experiments.py`. It exercises every legal fusion class and position, rejects illegal positions and index values, verifies the transcript SVGs and corpus counts, checks inherited citation readings and each lexeme's productive reading, tests phrasal sandhi and manuscript vocabulary, and reproduces the native inscription from the source text.

| Contrast | Expected result |
|---|---|
| **ma{U02:UR}**, **ma{U02:R>U}**, **ma{U02:U>R}** | /maˈmaza/, /ˈmɛzɛ/, /ˈmaza/. All end in the same signed quadrant, with three scope histories and visibly distinguishable junctions. |
| **ma{C01:C}**, **ma{C02:C}** | /kəˈmaka/, /məˈmama/. Shared invariant, distinct central contour and reflex. |
| **shen kul** vs. **shen. kul** | /ʃɛŋ kul/ vs. /ʃɛn. kul/. Phrase sandhi stops at an overt clause boundary. |
| Plain statement vs. signed left and right presentation | The proposition remains “the tree fell” through opposite stances. |
| **Nekū — Mãt — Lous** vs. **Nekū — Lous — Mãt** | The first narrows before establishing an action domain. The second narrows a domain already restricted to action. |
| **Nekū — Nekū** vs. **Nekū — mi{H02:L} melu shen{H02:R}** | The first bounds the open meaning. The second fills it. |
| **Hoyoyin — Asnakazé — Thiel — Nekū** | A presupposed earlier experience survives Thiel and grounds the purpose that Nekū opens. |
| **Waggamashami — Ettu — Hoyoyin** vs. **Hoyoyin — Ettu — Waggamashami** | Experiential acknowledgment vs. a question about identity. |

The reference phonology does not predict fresh readings of the entire source corpus. The inherited readings and irregular experiments describe part of a recitation tradition with genuinely variable realization. The broad IPA transcriber describes the productive register. The scope model handles selected constructions. Ordinary noun phrases, larger semantic trajectories, discourse anchoring in unrestricted sentences, and recitation beyond the documented patterns are described in the reference grammar and interpreted by readers.

## Second edition trials

The new construction was tested on eight transitive relations in six word orders each. Each permutation preserves the source and target and gives an ordered pair in the final two positions. Switching the participants’ attachment sides reverses their roles. Changing only the perspective of the relation leaves both roles intact. This is a design consistency check. The extension of the creator’s grouping preferences to these new lines remains an editorial hypothesis.

The first pronunciation trial merged **mor** and **mar** on either side, and on the target side also merged **na** with **nol**, **del** with **dol**, and **zom** with **zem**. Careful H02 speech now preserves the stem vowel and separates adjacent lateral consonants at the boundary. A scan across the current individual nominal, pronominal and question-word stems finds no duplicate readings within either side. This does not establish uniqueness across arbitrary compounds or connected speech.

Run **python speech.py conversations.txt** for a trace. The reader recognizes selected constructions. It stores the speakers as A and B so that **ti** and **mi** can change with the turn. It also keeps a record after an orbit ends. The 24 contact comparisons are retrieval checks against recorded rows. Missing counts remain null. New event readings have no inferred contact count. The ordinary sentence examples are written predictions. Their naturalness has yet to be independently judged.

## Third edition

Run `python fieldwork.py` to regenerate the readings of all forty turns and the anchor comparison. Each scene starts a fresh conversation. Tests check speaker changes, missing roles, recovery after invalid replies, location retained across a short answer, evidentials, numerals, preduction, physical and recollected memory, and sandhi with and without a pause. The role test covers all six orders for 204 verbs marked transitive in the complete collection. It tests role preservation independently of semantic plausibility.

The construction model was fitted using the evidence in the grammar. Choosing every maximum gives four exact anchor sets out of twelve. The first model fits eleven. The revised model treats a final transition or closure as a boundary in long runs and fits twelve. The seven-word row motivated this revision. The additional eight-word check is against a prior interpretation. The comparison is descriptive. Forecasts on other material remain proposals. A forecast can appear alongside a recorded sequence, whose original contact counts remain independent.

## Reference edition

The original 40-turn suite now tests 1,224 orders of transitive events. The literary suite checks the directions of embedded arguments, the scope of denial over reports, the interpretation of continued motion, an incorrect relative and an incomplete coordination, 36 fresh compounds, and the native render of all 45 literary turns. These are construction and regression checks. The new stories and regular sound changes are authored extensions. They supply material for reading and performance. They do not constitute independent native-speaker judgments.

## The bell with no tongue

The keeper and passenger exchange 96 turns. The regional comparison repeats them with conventional local substitutions. **verify.py** compares sentence force across the two readings, checks carried roles, prevents a failed reply from consuming an open purpose, and tests both orders of the two constraints with explicit and presupposed grounding. It also tests a correction without overwriting the original account. **history.py** applies the same sequence of changes to 54 invented earlier stems. Two additional forms in the tests check application outside that table. These checks measure the results of a constructed grammar and the coherence of its texts. The comparison does not claim independent speaker validation.
