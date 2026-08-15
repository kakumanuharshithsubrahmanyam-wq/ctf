# ctf

## Flag

```
uni6ctf{that_voice_can_never_be_chained}
```

## How it was recovered

The numbered strip is a **book cipher** on the handbill (`word//letter`). It decodes to:

```
the recognition phrase is stop uniiixctf that voice can never be chained … this note
```

`uniiixctf` is the flag prefix encoded from the key text (no digit `6`, so `x` plus extra `i`s). That prefix is **lowercase** `uni6ctf{...}`, not `UNI6CTF{...}`. The payload is the phrase that follows: **that voice can never be chained**.

`python3 decode.py` prints the letter stream and the flag. `python3 -m unittest test_decode.py` checks the key, the recovered phrase, and the flag constant.
