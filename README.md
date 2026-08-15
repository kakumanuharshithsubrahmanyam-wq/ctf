# ctf

## Flag

```
uni6ctf{stop}
```

## How it was recovered

The numbered strip is a **book cipher** on the handbill (`word//letter`). The opening sentence is:

```
the recognition phrase is stop
```

The later slogan `that voice can never be chained` is in the note, but it is not the flag. The recognition phrase the note names is **stop**. The prefix is lowercase `uni6ctf{...}` (encoded in the strip as `uniiixctf`).

`python3 decode.py` prints the letter stream and the flag. `python3 -m unittest test_decode.py` checks the key, the opening sentence, and the flag constant.
