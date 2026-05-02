# ComfyUI-OutputSuffix

Tiny ComfyUI custom_node that appends `$COMFYUI_OUTPUT_SUFFIX` to every
`filename_prefix` before SaveImage's counter resolution.

## Why

When multiple ComfyUI instances share a single `--output-directory` (e.g. a
multi-GPU host running one ComfyUI process per GPU), `SaveImage` and friends
scan the shared dir for the highest existing counter and pick `max+1`. Two
processes can race on the same counter, and the second writer silently
overwrites the first.

Setting a per-instance suffix gives each ComfyUI its own counter space inside
the shared directory:

| Instance | env | filename |
|----------|-----|----------|
| GPU 0    | `COMFYUI_OUTPUT_SUFFIX=_0` | `2026-05-03-flux_t2i_0_00001_.png` |
| GPU 1    | `COMFYUI_OUTPUT_SUFFIX=_1` | `2026-05-03-flux_t2i_1_00001_.png` |

Counters are now scoped per `<prefix>_0` and `<prefix>_1`, so they cannot
collide.

## Install

```bash
cd /opt/ComfyUI/custom_nodes
git clone https://github.com/svilendotorg/ComfyUI-OutputSuffix.git
```

Or via ComfyUI Manager → Install via Git URL.

## Configure

Set the env var in your systemd unit (or however you launch ComfyUI):

```ini
[Service]
Environment=COMFYUI_OUTPUT_SUFFIX=_0
```

If the env var is unset or empty, the node is a no-op — safe to install
regardless of whether you actually need the feature.

## How it works

At import time the node monkey-patches `folder_paths.get_save_image_path` to
append the suffix to `filename_prefix` before delegating to the original
implementation. Idempotent — re-importing or installing alongside another
copy is harmless.

## Compatibility

- ComfyUI: any version with `folder_paths.get_save_image_path` (everything in
  the last several years).
- No additional dependencies.
