# Fragmented key

The uploaded text files are only the first layer: a password, mixed with
decoys, for `inner.rar`.

## Layer 1 — RAR password

Half-key skeleton:

```
31.278N75.779E@%???#????6*(?$Si
```

Majority vote among skeleton-matching payloads:

```
31.278N75.779E@%Gur#Saran6*(^$Si
```

That unlocks `inner.rar` → `secret/H1.jpg` … `H7.jpg`.

## Layer 2 — images

The seven files are JPEGs/WebPs stuffed with decoy `UNI6{...}` strings
(`TRY_AGAIN_NOT_THIS`, `DECOY_FLAG_KEEP_GOING`, `WRONG_PATH_5678`,
`john_doe_is_not_the_flag`, fake hashes, etc.).

H4 embeds three Base64 near-misses:

```
uni6{dalbir_singh_suhag_arup_raha_sunil_lanba_}
uni6{dalbir_singh_suhag_arup_raha_sunil_lanba_uri_surgical_strike}
uni6{dalbir_singh_sunil_lanba_uri_surgical_strike}
```

Same trick as the password fragments: one is truncated, one drops a
name, one is complete. Majority vote is the three Indian service chiefs
in office on 29 Sep 2016 (Uri surgical strike): General Dalbir Singh
Suhag, Air Chief Marshal Arup Raha, Admiral Sunil Lanba.

## Flag

```
uni6{dalbir_singh_suhag_arup_raha_sunil_lanba_uri_surgical_strike}
```

## Run

```bash
python3 assemble.py
python3 -m unittest test_assemble.py
```
