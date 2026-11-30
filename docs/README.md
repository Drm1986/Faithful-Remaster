# Faithful Remaster documentation

Current user guides for **v11.10.95**. The Windows release is standalone; ComfyUI,
custom nodes and model weights are installed separately.

## Start here

1. [Install and process your first textures](GETTING_STARTED_TUTORIAL.md)
2. [Required models and ComfyUI nodes](COMFYUI_MODEL_REQUIREMENTS.md)
3. [Emulator folders and filename mapping](setup_emulators.md)
4. [Troubleshooting](troubleshooting.md)

## Daily use

| Topic | Guide |
| --- | --- |
| Native 4x, exact 6x/8x, 2K/4K and overrides | [Output resolution](OUTPUT_SCALES.md) |
| Main workflow and small-texture fallback | [Custom routing](CUSTOM_SIZE_ROUTING.md) |
| Cutout alpha, continuous opacity, effects and lettering | [Transparency](SHARED_SEPARATE_ALPHA.md) |
| Official SeedVR2 setup and limits | [Fruitful Seed](FRUITFUL_ZERO_NOISE.md) |
| Optional Restore/Enhance and material previews | [Material Lab](MATERIAL_LAB.md) |

## Development and validation

- [Standalone Windows build and extracted-ZIP checks](WINDOWS_STANDALONE.md)
- [Release checklist](GITHUB_RELEASE_CHECKLIST.md)
- [General recovery routing rules](GENERAL_RECOVERY_ROUTING.md)
- [Frozen backend connectivity fix](FROZEN_BACKEND_CONNECTIVITY.md)
- [Contributing / bug reports](../CONTRIBUTING.md)
- [Changelog](../CHANGELOG.md)

[Archived development notes and screenshots](archive/README.md) describe earlier
builds or experiments. Their old filenames remain available so existing links
continue to work. They are not current setup instructions. Local validation paths
and copyrighted test inputs mentioned there are not included in the public ZIP.

Online guides may receive corrections after a release. Documentation inside an
already downloaded ZIP is a snapshot; use this index for the maintained guidance.
