# Sounding  /  Computational results

The two original targets were 407 correct dialogue choices out of 544 and 77 correct pronunciation analyses out of 1,500. The original evaluation files are included unchanged. The written test uses identical inputs. For pronunciation there are two separate results because a change in speech changes the signal.

| Task | Correct | Rate |
|---|---:|---:|
| Original written dialogue, learned model | 544 / 544 | 100% |
| Original IPA, first label choice | 1,496 / 1,500 | 99.73% |
| Original IPA, unique correct labels | 1,486 / 1,500 | 99.07% |
| Distinct IPA, unique correct labels | 1,500 / 1,500 | 100% |
| Distinct IPA, fresh full clause recovery | 10,000 / 10,000 | 100% |

## What changed in the dialogue model

A linear classifier on character sequences across the whole conversation scored 407. Always taking the latest person scored 408. Both have difficulty using the interaction between an earlier mark and a later reply.

The new decision tree receives character unigrams and bigrams separately for each turn. It learned from the same 1,088 examples. At inference it sees the written turns alone. It predicts the index of the sighting. The evaluator copies the selected noun to compare it with the archived answer. The training labels use Harbor's rule for the latest arrival. No grammar flag or precomputed mark comparison is supplied at prediction time.

The tree learned a small shortcut for this task. It selects the first sighting when neither the first turn nor the reply contains U0. Otherwise it selects the second. That is sufficient here because there are exactly two positive sightings on the same route, one root and one U02. The choice of verb and the noun spellings can vary. More complex histories still require the full dialogue parser.

A preliminary tree used longer character sequences and depended on a fragment of the verb *nar*. It failed 400 of 1,632 additional exchanges with different words. Shortening features removed that dependency. The revised tree scored 1,632 of 1,632 on that development set. It is a check on the change, not a blind estimate of everyday dialogue accuracy.

\newpage

# What changed in the pronunciation model

The earlier learner tried to identify labels in generated IPA using short character patterns. The new decoder uses the language's dictionary and pronunciation rules. This gives it prior knowledge of the stems, including the ones absent from the earlier learner's training examples. It receives only the IPA string at inference. It indexes possible word sounds, reverses effects on neighboring words and regenerates the whole clause to check each candidate. It returns every compatible reading in its search space.

The input retains stress, spaces and sentence punctuation. The task allows two noun or pronoun participants, a transitive verb with one first-cell guest or U02 mark, either participant order, an optional negative and a statement or question. Given this template, token count and punctuation determine the negative and force. The scored remaining labels are participant order, mark and exact route. Full lexical recovery additionally requires the correct words.

For unchanged Everyday speech, the correct analysis was available in all 1,500 cases. In 14 the labels allowed alternatives. Selecting the lexicographically first label tuple gives 1,496 correct with ten successful tie choices. The decoder itself exposes the ties. Requiring a unique full lexical analysis yields 1,483. A deterministic guess cannot recreate information lost in a merger.

## A small change to speech

In the optional Distinct register, U02 on the first cell alone retains the underlying stem and uses a sustained z in the echo pattern of R08. The change root itself has a short z. Certain consonants formerly merged in close contact are separated by a short vowel. Word-final n keeps its place of articulation before another consonant.

| Reply | Singer | Everyday | Distinct |
|---|---|---|---|
| Ehi with R08 left | friend | zɛˈɛhɪ ˈjɛr | zɛˈɛhɪ ˈjɛr |
| Ehi with U02 left | child | zɛˈɛhɪ ˈjɛr | zːɛˈɛhɪ ˈjɛr |

This comparison assumes the friend was seen first and the child last. Across 408 paired contexts, two pairs merged in Everyday and none in Distinct. For each of 354 transitive hosts and two reply forms, we separately varied 25 marks and 17 routes. All 425 readings per fixed context were distinct. That is a finite check of 151,300 forms. Different contexts can still share sounds.

\newpage

# Further tests and reproduction

The development set exposed 19 remaining lexical ambiguities in 5,000 clauses after adding the long z alone. The consonant changes resolved those cases. A subsequent run exposed a mismatch in the noun index. Rebuilding it with the same register as the verb index restored full recovery. The completed decoder recovered all 5,000 clauses. The development results include adjustments made after observing errors.

The final holdout generator used a seed derived from the finished listener.py file. All 10,000 generated clauses recovered a unique exact analysis, including lexical identity, order, polarity and punctuation. The inventory contained 947 ordinary nouns and 354 verbs. Combinations were sampled for structural testing and can describe implausible events. Vocabulary is shared with the dictionary. The decoder and generator share a pronunciation implementation. This tests whether that model can be inverted in the sampled domain. A recording would also require acoustic recognition and a human listener might miss a duration contrast.

## Try it

In the offline reader select *Who sings? · friend* or *Who sings? · child*. Select turn three and change Everyday to Distinct. The second reading displays a length mark after z. The full grammar describes the changes in *Two people singing*.

From the extracted Sounding folder run the following with Python 3.12 and scikit-learn 1.8.0. The lookup tables take a moment to build.

```
python evaluate.py
python challenge.py
python holdout.py
python check_sounding.py
python listener.py --distinct
```

For the last command paste one supported IPA clause per line, including a space before the final punctuation. Use the first column of audit/distinct.csv for examples. Run without the flag for everyday.csv. Each line returns a JSON list. An empty list means that the decoder found no match in its limited search space.

The audit directory includes the old inputs and predictions, raw_predictions.csv, everyday.csv, distinct.csv and holdout.csv. The baseline script is included for reference. To repeat the historical experiment put a copy of that script in a separate directory and point it at the original Harbor distribution. It writes its data beside the script.
