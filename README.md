# Fragmented key

A complete key was split across several files, then mixed with decoys
and a Base64 layer. The visible half is only a skeleton:

```
31.278N75.779E@%???#????6*(?$Si
```

Not every fragment is useful. The west-longitude line, the extra `@G`
prefix, the digit `5` variants, the `$Se` ending, and the CR/LF splice
in `key5` are noise.

## Flag

```
UNI6CTF{31.278N75.779E@%Gur#Saran6*(^$Si}
```

The inner payload is the recovered key:

```
31.278N75.779E@%Gur#Saran6*(^$Si
```

That string is the unique majority vote among candidates that still
match the half-key skeleton (east longitude, digit `6`, suffix `$Si`).
It also appears intact — Base64-encoded — in `fragments/key6.txt`.

The four `?` after `#` in the skeleton are themselves incomplete: the
name field is five letters (`Saran`), not four. The hint on the half-key
file is “half give half find key.”

Coordinates `31.278N, 75.779E` resolve to Palahi, Phagwara tahsil,
Kapurthala, Punjab, India.

## Run

```bash
python3 assemble.py
python3 -m unittest test_assemble.py
```
