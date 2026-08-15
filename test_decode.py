#!/usr/bin/env python3
import unittest

import decode


class BookCipherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.words = decode.load_handbill()
        self.pairs = decode.load_cipher()

    def test_handbill_word_count(self) -> None:
        self.assertEqual(len(self.words), 141)
        self.assertEqual(self.words[125], "th")  # intentional missing 'e'
        self.assertEqual(self.words[128], "next")
        self.assertEqual(self.words[78], "hand")
        self.assertEqual(self.words[79], "bill")

    def test_cipher_pair_count(self) -> None:
        self.assertEqual(len(self.pairs), 79)
        self.assertEqual(self.pairs[0], (26, 1))
        self.assertEqual(self.pairs[-1], (94, 2))

    def test_core_phrase_from_raw_pairs(self) -> None:
        raw = decode.decode(self.words, self.pairs, intended=False).lower()
        self.assertIn("voicecanneverbechained", raw)
        self.assertIn("thisnote", raw)

    def test_intended_english(self) -> None:
        intended = decode.decode(self.words, self.pairs, intended=True).lower()
        self.assertTrue(intended.startswith("therecognitionphraseisstop"))
        self.assertIn("voicecanneverbechained", intended)
        self.assertTrue(intended.endswith("thisnote"))

    def test_flag_constant(self) -> None:
        self.assertEqual(
            decode.FLAG,
            "UNI6CTF{the_voice_of_a_free_people_can_never_be_silenced}",
        )

    def test_lookup_bounds(self) -> None:
        self.assertEqual(decode.lookup(self.words, 23, 1), "v")
        self.assertEqual(decode.lookup(self.words, 101, 1), "c")
        with self.assertRaises(IndexError):
            decode.lookup(self.words, 126, 3)


if __name__ == "__main__":
    unittest.main()
