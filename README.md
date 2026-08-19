# ComfyUI Hash Phrase

[Hash Phrase](https://github.com/insanityfarm/ComfyUI-HashPhrase) is a small
ComfyUI custom node that converts any string into a deterministic
English phrase.

## Installation

Clone this repository into `ComfyUI/custom_nodes` and install its dependency
using the Python environment that runs ComfyUI:

```bash
git clone https://github.com/insanityfarm/ComfyUI-HashPhrase.git
pip install -r ComfyUI-HashPhrase/requirements.txt
```

Restart ComfyUI, then find **Hash Phrase** under `utils/text`.
Hash Phrase requires ComfyUI 0.28.0 or newer.

## Usage

The node accepts `text`, `word_count`, and `separator`, and returns one
`STRING`, `phrase`. `word_count` defaults to 2 and is clamped to 1–16. Its
number widget provides increment/decrement controls. `separator` defaults to a
space and is limited to 32 characters; both settings can be connected from
other nodes.

Identical inputs and settings produce identical phrases;
words do not repeat within a phrase. Empty and Unicode strings are supported,
and the result does not depend on ComfyUI's workflow seed.

The mapping uses SHA-256 with the versioned domain
`ComfyUI-HashPhrase-v1\0`, followed by selection without replacement from the
EFF long Diceware English wordlist. Its exact dependency is pinned so existing
results remain reproducible.

This creates friendly identifiers, not collision-resistant cryptographic
hashes or secrets.

## Development

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

Hash Phrase is released under the [MIT License](LICENSE) by Parker Smith.
