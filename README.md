erzyl-speech-bench

This is the open scoring code behind Erzyl's speech benchmark, which measures how well speech models understand Kenyan speech: English, Swahili and Sheng, often mixed in one sentence.

Give it what was said and what a model wrote, and it works out how many words the model got wrong.

What is open and what is private

- Open, in this repo - the score: how text is cleaned up, which spellings count as the same word, how mistakes are counted, and the tests
- Private - the audio clips, the reference transcripts, what each model wrote, the saved results and the website

The score is open so anyone can check how our numbers are worked out, or use the same score on their own transcripts. The data is private to protect speakers. We have no recordings of our own yet, only a sample of FLEURS, a public set by Google. When we do record people, they need to be able to withdraw, and nothing pushed to a public repo can be fully taken back.

Why a score of its own

Most speech models are tested on clean English. That is not how Kenyans actually talk. A student is more likely to say something like this:

> Manze, lecturer alisema assignment ni due kesho na bado sijaanza.

Sheng has no fixed spelling, and everyday Swahili gets written in more than one way too. If the reference says `poa` and the model writes `powa`, it heard the right word and should not lose marks. An ordinary error score counts that as a mistake. This one doesn't.

How to use it

You need Python 3.12 or newer.

```
pip install git+https://github.com/erzyl-labs/erzyl-speech-bench
```

From Python, pass pairs of what was said and what the model wrote, one pair for each clip.

```python
from erzyl_score import score_texts

scores = score_texts([
    ("assignment ni due kesho", "assignment need you kesho"),
    ("niko poa", "niko powa"),
])
print(scores["wer"])
```

Two of the six words are wrong, so this prints `0.3333333333333333`.

From the command line, use two text files with one clip on each line, in the same order. A blank line in the second file means the model heard nothing.

```
python -m erzyl_score references.txt transcripts.txt
```

What comes out

- `wer` - word error rate: the words missed, added or misheard, divided by the words that were said. 0 is perfect and lower is better
- `median_wer` - the word error rate of the clip in the middle, so a few bad clips barely move it
- `wer_capped` and `median_wer_capped` - the same two, but no clip can count for more than 100%, for models that get stuck repeating a word
- `cer` - character error rate, the same idea counted in letters
- names ending in `_range` - where the score would land 95 times in 100 with other clips of the same kind, or `null` with fewer than 10 clips

The command line also prints a version for the spelling map and one for the scoring code. Only compare scores when both are the same.

[docs/scoring.md](docs/scoring.md) explains each step and its limits.

How to help

If you speak Swahili or Sheng, the most useful thing you can do is add spellings to [erzyl_score/spelling_map.json](erzyl_score/spelling_map.json). [CONTRIBUTING.md](CONTRIBUTING.md) explains how. Please don't send audio, or transcripts of people speaking.

What is in here

- `erzyl_score/` - the scoring code and the spelling map
- `docs/` - how scoring works
- `tests/` - checks with scores worked out by hand

Licence

The code and the spelling map are under the [Apache License 2.0](LICENSE). The licence covers what is in this repo, not the private data or the website.
