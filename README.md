# Fragmented key

A complete key was split across several files, then mixed with decoys
and a Base64 layer. The visible half is only a skeleton:

```
31.278N75.779E@%???#????6*(?$Si
```

Not every fragment is useful. The west-longitude line, the extra `@G`
prefix, the digit `5` variants, the `$Se` ending, and the CR/LF splice
in `key5` are noise.

## Recovered locator

```
31.278N75.779E@%Gur#Saran6*(^$Si
```

That string is the majority vote among candidates that still match the
half-key skeleton. It also appears intact — Base64-encoded — in
`fragments/key6.txt`. The name field is five letters (`Saran`), not the
four `?` shown in the skeleton (“half give half find key”).

## OSINT

`31.278N, 75.779E` is GNA University, Sri Hargobindgarh, Phagwara
(Wikidata Q26157910: 31.278811°N, 75.779606°E). `Gur#Saran` matches
Chairman S. Gursaran Singh. Decoy names (Naman, Sarun, Samar, Sarin)
do not.

## Flag

```
UNI6CTF{GNA_UNIVERSITY}
```

## Run

```bash
python3 assemble.py
python3 -m unittest test_assemble.py
```
