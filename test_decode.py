#!/usr/bin/env python3
import pathlib
import unittest

import decode

CIPHER = pathlib.Path(__file__).with_name("cipher.txt").read_text(encoding="ascii").strip()


class PeelTests(unittest.TestCase):
    def test_known_layers(self) -> None:
        layers = decode.peel(CIPHER)
        b32 = layers["layer1_base92"]
        self.assertTrue(b32.decode("ascii").startswith("46ZIDZ5S"))
        self.assertTrue(b32.decode("ascii").endswith("===="))
        self.assertEqual(len(layers["layer3_utf8_cjk"]), 44)
        self.assertTrue(all(0x7C00 <= ord(ch) <= 0x7C87 for ch in layers["layer3_utf8_cjk"]))
        self.assertEqual(len(layers["layer4_codepoint_offset"]), 44)
        self.assertIn(b"A04/KM}", layers["layer4_codepoint_offset"])
        self.assertIn(b"AB4/KM}", layers["layer4_codepoint_offset"])

    def test_plaintext(self) -> None:
        layers = decode.peel(CIPHER)
        self.assertEqual(layers["plaintext"], decode.FLAG)
        self.assertEqual(layers["layer7_rot13"], "VU5JNkNURntIMHdfRDBfWTB1X0tuMHdfRXhwMW90M3J9")

    def test_rot47_roundtrip(self) -> None:
        sample = r"""xwd(pIpwt28'+&BDt"~Dyv~`z_89+&BDtzF;+yh_+b(h"""
        self.assertEqual(decode.rot47(decode.rot47(sample)), sample)


if __name__ == "__main__":
    unittest.main()
