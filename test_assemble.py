#!/usr/bin/env python3
import pathlib
import unittest

import assemble

FRAGMENTS = pathlib.Path(__file__).with_name("fragments")


class AssembleTests(unittest.TestCase):
    def test_halfkey_is_only_a_skeleton(self) -> None:
        text = (FRAGMENTS / "halfkey.txt").read_text(encoding="utf-8")
        self.assertIn("half give half find key", text)
        self.assertIn("31.278N75.779E@%???#????6*(?$Si", text)
        decoded = assemble.extract_candidates(text)
        self.assertTrue(any("???" in item for item in decoded))

    def test_base64_layer_on_key6(self) -> None:
        text = (FRAGMENTS / "key6.txt").read_text(encoding="utf-8")
        decoded = assemble.extract_candidates(text)
        self.assertIn(assemble.RECOVERED_KEY, decoded)

    def test_key5_newline_is_noise(self) -> None:
        text = (FRAGMENTS / "key5.txt").read_text(encoding="utf-8")
        decoded = assemble.extract_candidates(text)
        self.assertTrue(any("\r" in item or "\n" in item for item in decoded))
        self.assertFalse(any(assemble.matches_skeleton(item) for item in decoded))

    def test_west_coordinate_and_extra_g_are_dropped(self) -> None:
        self.assertFalse(
            assemble.matches_skeleton("31.278N75.779W@%Gur#Saran2*(#$Si")
        )
        self.assertFalse(
            assemble.matches_skeleton("31.278N75.779E@G%Gar#Naman6*(^$Si")
        )
        self.assertFalse(
            assemble.matches_skeleton("31.278N75.779E@%Gur#Saran5*(^$Si")
        )

    def test_skeleton_keeps_east_digit_six(self) -> None:
        self.assertFalse(
            assemble.matches_skeleton("31.278N75.779E@%???#????6*(?$Si")
        )
        self.assertTrue(assemble.matches_skeleton("31.278N75.779E@%Gar#Naman6*(^$Si"))
        self.assertTrue(assemble.matches_skeleton("31.278N75.779E@%Gun#Sarun6*(^$Si"))
        self.assertTrue(assemble.matches_skeleton(assemble.RECOVERED_KEY))

    def test_majority_vote_recovers_key(self) -> None:
        result = assemble.assemble(FRAGMENTS)
        self.assertEqual(result["key"], assemble.RECOVERED_KEY)
        self.assertGreaterEqual(len(result["signal"]), 3)

    def test_flag_from_inner_rar_images(self) -> None:
        self.assertEqual(
            assemble.FLAG,
            "uni6{dalbir_singh_suhag_arup_raha_sunil_lanba_uri_surgical_strike}",
        )
        self.assertEqual(assemble.RECOVERED_KEY, "31.278N75.779E@%Gur#Saran6*(^$Si")

    def test_recovered_key_fills_the_halfkey_wildcards(self) -> None:
        skeleton = "31.278N75.779E@%???#????6*(?$Si"
        key = assemble.RECOVERED_KEY
        self.assertTrue(key.startswith("31.278N75.779E@%"))
        self.assertTrue(key.endswith("6*(^$Si"))
        self.assertEqual(len(key), len(skeleton) + 1)  # name is 5 letters, not 4
        self.assertEqual(key[16:19], "Gur")
        self.assertEqual(key[20:25], "Saran")


if __name__ == "__main__":
    unittest.main()
