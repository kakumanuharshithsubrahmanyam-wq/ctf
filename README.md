# ctf

## Flag

```
UNI6CTF{that_voice_can_never_be_chained}
```

## How it was recovered

The two jacket items are a **book cipher**. Each pair `word//letter` on the numbered strip selects one letter from the handbill, counting words left-to-right, top-to-bottom (punctuation ignored). `hand bill` is two words. The typo `th` is a real word in the key (`plants th seed`).

Raw letters:

```
therecfgnitionphoaseisstopuniiixctfthavoicecanneverbechaineddtopddssroythisnote
```

Two letter-index slips on the short words `of` and `for` (`3//2`→`3//1`, `19//2`→`19//3`) complete ordinary English. In telegram style, `STOP` marks a full stop. `uniiixctf` is the author’s stand-in for `UNI6CTF` — the handbill has no digit `6`, so `if`/`is`/`in` plus `next[3]=x` were used instead.

```
the recognition phrase is STOP UNI6CTF that voice can never be chained ... this note
```

The recognition phrase — the flag payload — is **that voice can never be chained**.

`python3 decode.py` prints the raw stream, the intended stream, and the flag. `python3 -m unittest test_decode.py` checks the key length, the recovered core phrase, and the flag constant.
