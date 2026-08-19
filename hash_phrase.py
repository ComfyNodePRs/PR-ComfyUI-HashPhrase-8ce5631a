"""ComfyUI V3 node and extension registration for Hash Phrase."""

from comfy_api.latest import ComfyAPI, ComfyExtension, io

from .hash_phrase_core import (
    DEFAULT_SEPARATOR,
    DEFAULT_WORD_COUNT,
    MAX_SEPARATOR_LENGTH,
    MAX_WORD_COUNT,
    MIN_WORD_COUNT,
    string_to_phrase,
)


NODE_ID = "HashPhrase_HashPhrase"
LEGACY_NODE_ID = "HashPhrase"


class HashPhrase(io.ComfyNode):
    """Convert arbitrary text to a deterministic phrase."""

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id=NODE_ID,
            display_name="Hash Phrase",
            category="utils/text",
            description=(
                "Converts an arbitrary string into a deterministic phrase "
                "using SHA-256 and the EFF Diceware wordlist."
            ),
            inputs=[
                io.String.Input("text", default="", multiline=True),
                io.Int.Input(
                    "word_count",
                    default=DEFAULT_WORD_COUNT,
                    min=MIN_WORD_COUNT,
                    max=MAX_WORD_COUNT,
                    step=1,
                    display_mode=io.NumberDisplay.number,
                    tooltip="Number of words (1–16).",
                ),
                io.String.Input(
                    "separator",
                    default=DEFAULT_SEPARATOR,
                    multiline=True,
                    tooltip=(
                        f"Text inserted between words; limited to "
                        f"{MAX_SEPARATOR_LENGTH} characters."
                    ),
                ),
            ],
            outputs=[
                io.String.Output(display_name="phrase"),
            ],
        )

    @classmethod
    def execute(cls, text: str, word_count: int, separator: str) -> io.NodeOutput:
        return io.NodeOutput(string_to_phrase(text, word_count, separator))


class HashPhraseExtension(ComfyExtension):
    async def on_load(self) -> None:
        api = ComfyAPI()
        await api.node_replacement.register(
            io.NodeReplace(
                new_node_id=NODE_ID,
                old_node_id=LEGACY_NODE_ID,
                old_widget_ids=["text"],
                input_mapping=[
                    {"new_id": "text", "old_id": "text"},
                    {"new_id": "word_count", "set_value": 4},
                    {"new_id": "separator", "set_value": " "},
                ],
                output_mapping=[{"new_idx": 0, "old_idx": 0}],
            )
        )

    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [HashPhrase]


async def comfy_entrypoint() -> HashPhraseExtension:
    return HashPhraseExtension()
