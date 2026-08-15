# ctf

## Flag

```
UNI6CTF{QR_M9s5er_Tr1ver4a_W1nn7r}
```

## How it was recovered

The challenge archive (`UNI6CTF_QR.zip`) contains:

- `challenge.png` — a 40×25 grid of 1,000 QR codes
- `flag.zip` — password-protected archive with `final_flag/flag.txt`
- `readme.txt` — hints that one voice among a thousand is a key, and that the truth hides beneath the surface

Almost every QR code decodes to a decoy message (`Access denied.`, `Keep looking.`, and similar). One cell does not decode as a QR code. In the white margin on the scanline above that cell, near-white pixels (`254` vs `255`) hide an LSB bitstream that reads:

```
11:Freedom1947
```

`Freedom1947` is the password for `flag.zip`. Extracting it yields the flag above.
