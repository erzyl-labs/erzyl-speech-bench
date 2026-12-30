Scoring

A model is scored on how far its text is from the correct transcript. Both texts go through the same normalizer first, so the score is about words and not about capital letters, commas or spelling habits.

The normalizer

It applies these steps in order, in `erzyl_score/normalizer.py`.

- Unicode characters are brought to one standard form (NFKC).
- Everything becomes lowercase.
- Apostrophes are removed without leaving a space, so `ng'ombe` becomes `ngombe` and `don't` becomes `dont`.
- All other punctuation becomes a space, and repeated spaces become one.
- Each word is looked up in `erzyl_score/spelling_map.json`. A known variant is replaced by the one spelling we chose for that word.

The spelling map

Sheng has no fixed spelling, and people write everyday Swahili in more than one way. The map lists the spellings that count as the same word.

```json
{"chosen spelling": ["variant", "another variant"]}
```

The chosen spelling is only a label for matching. It does not mean the other spellings are wrong. [CONTRIBUTING.md](../CONTRIBUTING.md) explains how to add to the map.

Word error rate

Word error rate (WER) counts the words a model got wrong, missed or added, and divides that by the number of words in the correct transcript.

Say the transcript is `assignment ni due kesho` and the model writes `assignment need you kesho`. Two of the four words are wrong, so the WER is 0.5.

Average, median and capped

Every score is given four ways, because one bad clip can say too much.

- `wer` - the average: all the wrong words divided by all the words said. This is the usual way to report WER, and a long clip counts for more than a short one.
- `median_wer` - every clip gets its own WER, and this is the one in the middle. A few bad clips barely move it, and every clip counts the same.
- `wer_capped` and `median_wer_capped` - the same two, but no clip can count for more wrong words than it has words, so none goes past 1.

The cap is there because a speech model sometimes gets stuck and repeats one word many times. A clip like that can have a WER of 10 or more on its own. If `wer` is much higher than `wer_capped`, that is what happened.

The range

Each score has a range beside it, such as `wer_range`. We redraw the clips at random 1000 times, allowing repeats, score each redraw, and keep the middle 95%. It shows how much the score depends on which clips we happened to have. When the ranges of two models overlap a lot, the difference between them could be luck.

With fewer than 10 clips there is no range, because it would say more about luck than about the model. The range only covers the choice of clips. It can't show how a model does on a kind of speech that isn't in them.

Character error rate

Character error rate (CER) is the same idea counted in characters, spaces included. It is gentler on small slips: writing `kesha` for `kesho` is a whole wrong word in WER but one wrong character in CER.

Reading the numbers

- 0 is perfect and lower is better.
- Values can go above 1 when a model adds many words that nobody said.

Language mixes

Our benchmark scores each mix of languages on its own, such as `english`, `sheng` or `english+sheng+swahili`, to show whether a model does worse on Sheng than on English. To do the same with your own clips, score each group separately.

Limits

- The map only holds single words. Two spellings that differ by a space, such as one word written as two, still count as errors.
- Digits and spelled-out numbers don't match, so `20` against `twenty` is an error.
- Punctuation inside a word or number splits it. `M-Pesa` becomes `m pesa` and doesn't match `mpesa`, and `1,000` becomes `1 000` and doesn't match `1000`.
- A variant that is not in the map yet counts as an error. Scores will be harsher on Sheng than they should be until the map grows.
- Scores made with different versions of the spelling map or the scoring code are not comparable. `python -m erzyl_score` prints a version for each, worked out from their contents, so they change by themselves.
- A score only says how a model did on the clips it was given.
