"""ComfyUI custom_node: append COMFYUI_OUTPUT_SUFFIX to filename_prefix.

When multiple ComfyUI instances share a single output directory (typical multi-GPU
setup with one ComfyUI process per GPU), each instance's SaveImage counter scans
the shared dir and can pick the same N → second writer overwrites the first.

This node monkey-patches `folder_paths.get_save_image_path` at import time to
append `os.environ['COMFYUI_OUTPUT_SUFFIX']` (e.g. `_0`, `_1`) to the prefix
before counter resolution. Each instance writes into its own counter space:
  instance with SUFFIX=_0 → 2026-05-03-cyberrealistic_t2i_0_00001_.png
  instance with SUFFIX=_1 → 2026-05-03-cyberrealistic_t2i_1_00001_.png

If the env var is empty/unset, the patch is a no-op (idempotent at process level).

Set COMFYUI_OUTPUT_SUFFIX in your systemd unit / launch env. Example:
  Environment=COMFYUI_OUTPUT_SUFFIX=_0
"""

import logging
import os

logger = logging.getLogger(__name__)

try:
    import folder_paths

    if not getattr(folder_paths.get_save_image_path, "_output_suffix_wrapped", False):
        _orig = folder_paths.get_save_image_path

        def _wrapped(filename_prefix, output_dir, image_width=0, image_height=0):
            sfx = os.environ.get("COMFYUI_OUTPUT_SUFFIX", "")
            if sfx and not filename_prefix.endswith(sfx):
                filename_prefix = filename_prefix + sfx
            return _orig(filename_prefix, output_dir, image_width, image_height)

        _wrapped._output_suffix_wrapped = True
        folder_paths.get_save_image_path = _wrapped
        logger.info(
            f"ComfyUI-OutputSuffix: wrapped get_save_image_path "
            f"(suffix={os.environ.get('COMFYUI_OUTPUT_SUFFIX', '')!r})"
        )
    else:
        logger.info("ComfyUI-OutputSuffix: already wrapped, skipping")
except Exception as e:
    logger.warning(f"ComfyUI-OutputSuffix failed to load: {e}")

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}
