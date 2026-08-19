"""Deterministic hash-to-phrase conversion independent of ComfyUI."""

import hashlib
from functools import lru_cache


# Changing this changes every input -> phrase mapping. Keep it fixed forever
# for version 1 of the mapping algorithm.
_HASH_DOMAIN = b"ComfyUI-HashPhrase-v1\x00"
_WORDLIST_NAME = "en_eff"
_EXPECTED_WORD_COUNT = 7776
DEFAULT_WORD_COUNT = 2
MIN_WORD_COUNT = 1
MAX_WORD_COUNT = 16
DEFAULT_SEPARATOR = " "
MAX_SEPARATOR_LENGTH = 32


@lru_cache(maxsize=1)
def _load_words() -> tuple[str, ...]:
    """Load, validate, and cache the EFF long Diceware wordlist."""
    from diceware.wordlist import WordList, get_wordlist_path

    path = get_wordlist_path(_WORDLIST_NAME)
    if path is None:
        raise RuntimeError(
            f"Could not locate Diceware wordlist {_WORDLIST_NAME!r}. "
            "Make sure diceware==1.0.1 is installed."
        )

    words = tuple(WordList(path))
    if len(words) != _EXPECTED_WORD_COUNT:
        raise RuntimeError(
            f"Unexpected {_WORDLIST_NAME!r} wordlist size: expected "
            f"{_EXPECTED_WORD_COUNT}, got {len(words)}."
        )
    if len(set(words)) != len(words):
        raise RuntimeError(
            f"The {_WORDLIST_NAME!r} wordlist contains duplicate entries."
        )
    if len(words) < MAX_WORD_COUNT:
        raise RuntimeError("The wordlist does not contain enough unique words.")
    return words


def clamp_word_count(word_count: int) -> int:
    """Coerce and clamp a word count to the supported range."""
    try:
        word_count = int(word_count)
    except (TypeError, ValueError, OverflowError):
        word_count = DEFAULT_WORD_COUNT
    return max(MIN_WORD_COUNT, min(MAX_WORD_COUNT, word_count))


def truncate_separator(separator: str) -> str:
    """Coerce a separator to text and limit it to the UI's maximum length."""
    if not isinstance(separator, str):
        separator = str(separator)
    return separator[:MAX_SEPARATOR_LENGTH]


def string_to_phrase(
    text: str,
    word_count: int = DEFAULT_WORD_COUNT,
    separator: str = DEFAULT_SEPARATOR,
) -> str:
    """Convert a value to a deterministic phrase of distinct words."""
    if not isinstance(text, str):
        text = str(text)

    word_count = clamp_word_count(word_count)
    separator = truncate_separator(separator)
    digest = hashlib.sha256(_HASH_DOMAIN + text.encode("utf-8")).digest()
    value = int.from_bytes(digest, byteorder="big", signed=False)
    available = list(_load_words())
    selected = []

    for _ in range(word_count):
        value, index = divmod(value, len(available))
        selected.append(available.pop(index))

    return separator.join(selected)
