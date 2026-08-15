# Forensic encoding layers

Recovered from a workstation sample that stacked several encodings instead of a single cipher.

## Ciphertext

See `cipher.txt`.

## Original message

```
UNI6CTF{H0w_D0_Y0u_Kn0w_Exp1ot3r}
```

## Layers (outside → inside)

1. **Base92** (thenoviceoof alphabet: `!`, `#`–`_`, `a`–`}`).  
   Output is a padded RFC 4648 Base32 string beginning `46ZIDZ5S…` and ending in `====`.
2. **Base32**.  
   Output is 132 bytes of UTF-8 for 44 CJK Unified Ideographs in `U+7C2B`–`U+7C87`.
3. **UTF-8**, then a Unicode offset: each code point is `U+7C00 + byte`.
4. **Subtract 9** from every payload byte, bringing the range into printable ASCII.
5. **ROT47**.
6. **ROT13** (letters only), which restores a standard Base64 alphabet.
7. **Base64**, yielding the plaintext flag.

Run:

```bash
pip install -r requirements.txt
python3 decode.py
python3 -m unittest test_decode.py
```
