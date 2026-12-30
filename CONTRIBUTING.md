Contributing

Thank you for helping. You don't need to write code to be useful here: if you speak Swahili or Sheng, the spelling map is a good place to start.

Growing the spelling map

`erzyl_score/spelling_map.json` lists different spellings of the same word, so a model isn't marked wrong for a spelling.

```json
{"chosen spelling": ["variant", "another variant"]}
```

Add a spelling only when all of these are true.

- It is the same word said the same way, just written differently. `kesho` and `tomorrow` are a translation, and `matatu` and `mathree` are two words for one thing. Neither pair belongs in the map.
- It is not also an ordinary English or Swahili word of its own. Sheng `fiti` can't list `fit` as a variant, because then a model that heard the English word would be scored as if it heard the Sheng one.
- It is one word, in lowercase, with no punctuation or apostrophes.
- It is not already in the map. A spelling listed twice stops the script with an error.

If you are not sure two spellings are the same word, open an issue and ask. A missing variant can be added later, but a wrong one hides mistakes.

Changing the map changes scores, so say in your pull request which words you added.

Changing how scores are worked out

Open an issue first, because every saved score has to be worked out again afterwards. Add a test with a score you worked out by hand.

Before you open a pull request

```
pip install -e .
python -m unittest discover -s tests -t . -v
```

GitHub runs the same tests on every push.

Never commit any of these

- Audio of any kind
- Transcripts of people speaking, or what a model wrote for them
- Names, phone numbers or other personal details, in files or in issues
- API keys

`.gitignore` blocks audio and `.env` files, but check `git status` before you commit all the same. Deleting a file in a later commit doesn't remove it from the history.

Contributions are shared under the [Apache License 2.0](LICENSE), the same as the rest of the repo.
