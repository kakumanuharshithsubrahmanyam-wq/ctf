# ctf

## Flag

```
UNI6CTF{the_voice_of_a_free_people_can_never_be_silenced}
```

## How it was recovered

The numbered strip is a **book cipher** on the handbill: each `word//letter` pair selects one letter (punctuation ignored; `hand bill` is two words; the typo `th` counts as a word).

Decoded letters (with two short-word index slips `of`/`for` that complete English):

```
the recognition phrase is stop … that voice can never be chained … destroy this note
```

`that voice` is not the flag text. It points at the handbill’s closing line — the recognition phrase comrades would actually speak:

**The voice of a free people can never be silenced.**

`python3 decode.py` prints the letter stream and the flag. `python3 -m unittest test_decode.py` checks the key, the recovered cipher phrase, and the flag constant.
