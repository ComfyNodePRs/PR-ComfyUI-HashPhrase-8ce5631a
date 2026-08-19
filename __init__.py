"""ComfyUI entry point for Hash Phrase."""

from .hash_phrase import comfy_entrypoint

WEB_DIRECTORY = "./web"

__all__ = ["comfy_entrypoint", "WEB_DIRECTORY"]
