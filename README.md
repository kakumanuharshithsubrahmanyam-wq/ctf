# ctf

## Flag

```
UNI6CTF{the_recognition_phrase_is_stop}
```

## How it was recovered

The numbered strip is a **book cipher** on the handbill (`word//letter`, punctuation ignored). Two letter-index slips on the short words `of` and `for` complete the opening English:

```
the recognition phrase is stop
```

That is the first full sentence on the note. Telegram-style `STOP` here is the passphrase itself, not a pointer at the handbill’s closing slogan.

`python3 decode.py` prints the letter stream and the flag. `python3 -m unittest test_decode.py` checks the key, the recovered opening sentence, and the flag constant.
