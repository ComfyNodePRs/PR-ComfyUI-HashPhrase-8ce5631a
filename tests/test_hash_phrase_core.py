import unittest
from unittest.mock import patch

import hash_phrase_core


class HashPhraseCoreTests(unittest.TestCase):
    def setUp(self):
        self.words = tuple(f"word-{index}" for index in range(32))
        self.word_patch = patch.object(
            hash_phrase_core, "_load_words", return_value=self.words
        )
        self.word_patch.start()
        self.addCleanup(self.word_patch.stop)

    def test_same_input_has_stable_default_result(self):
        first = hash_phrase_core.string_to_phrase("hello")
        second = hash_phrase_core.string_to_phrase("hello")

        self.assertEqual(first, second)
        self.assertEqual(len(first.split()), 2)

    def test_words_do_not_repeat(self):
        result = hash_phrase_core.string_to_phrase(
            "repeat-check", word_count=16
        ).split()

        self.assertEqual(len(result), len(set(result)))

    def test_non_string_input_is_converted(self):
        self.assertEqual(
            hash_phrase_core.string_to_phrase(42),
            hash_phrase_core.string_to_phrase("42"),
        )

    def test_unicode_and_empty_strings_are_supported(self):
        self.assertEqual(len(hash_phrase_core.string_to_phrase("").split()), 2)
        self.assertEqual(len(hash_phrase_core.string_to_phrase("café 🐈").split()), 2)

    def test_word_count_is_configurable(self):
        for count in (1, 2, 7, 16):
            with self.subTest(count=count):
                result = hash_phrase_core.string_to_phrase(
                    "count-check", word_count=count
                )
                self.assertEqual(len(result.split()), count)

    def test_word_count_is_clamped(self):
        low = hash_phrase_core.string_to_phrase("clamp", word_count=-100)
        high = hash_phrase_core.string_to_phrase("clamp", word_count=100)

        self.assertEqual(len(low.split()), 1)
        self.assertEqual(len(high.split()), 16)

    def test_invalid_word_count_uses_default(self):
        self.assertEqual(
            hash_phrase_core.string_to_phrase("invalid", word_count="invalid"),
            hash_phrase_core.string_to_phrase("invalid", word_count=2),
        )

    def test_separator_is_configurable(self):
        result = hash_phrase_core.string_to_phrase(
            "separator", word_count=3, separator="::"
        )

        self.assertEqual(len(result.split("::")), 3)

    def test_empty_separator_is_supported(self):
        words = hash_phrase_core.string_to_phrase(
            "separator", word_count=2, separator="|"
        ).split("|")

        self.assertEqual(
            hash_phrase_core.string_to_phrase(
                "separator", word_count=2, separator=""
            ),
            "".join(words),
        )

    def test_separator_is_truncated_to_32_characters(self):
        long_separator = "x" * 40

        result = hash_phrase_core.string_to_phrase(
            "separator", word_count=2, separator=long_separator
        )

        self.assertIn("x" * 32, result)
        self.assertNotIn("x" * 33, result)


class HashPhraseCompatibilityTests(unittest.TestCase):
    def test_version_one_golden_vectors(self):
        expected = {
            "": "rebuttal untie unchain segment",
            "hello": "document flatness backyard ruckus",
            "café 🐈": "yelp flounder emphasize constrain",
        }

        for text, phrase in expected.items():
            with self.subTest(text=text):
                self.assertEqual(
                    hash_phrase_core.string_to_phrase(text, word_count=4), phrase
                )


if __name__ == "__main__":
    unittest.main()
