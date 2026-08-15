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

`Gur#Saran` looks like Chairman S. Gursaran Singh of GNA University,
which sits on the same pin. That pattern is a decoy: the challenge said
not every pattern is real.

## OSINT

`31.278N, 75.779E` is the village **Sri Hargobindgarh**, Phagwara
tahsil, Kapurthala, Punjab — named for Guru Hargobind, the 6th Sikh
Guru (Chhevin Patshahi). The skeleton’s fixed `6` matches that.

## Flag

```
uni6{SRI_HARGOBINDGARH}
```

UNI6CTF 1.0’s rule book uses `uni6{...}`.

## Run

```bash
python3 assemble.py
python3 -m unittest test_assemble.py
```
