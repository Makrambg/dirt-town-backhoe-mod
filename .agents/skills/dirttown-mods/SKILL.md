---
name: dirttown-mods
description: Build, modify, package, and troubleshoot native Dirt Town vehicle and attachment mods, including TOML manifests, Luau machine scripts, Blender meshes, rigging, and in-game verification.
---

# Dirt Town mods

- For a new vehicle or attachment, a format migration, or a load failure, use the [native mod reference](references/native-mods.md). Start with a working example for the target game build and the closest machine or attachment type.
- For changes to the existing 3CX Backhoe Loader or shovel, use the [3CX pipeline reference](references/3cx-pipeline.md). It maps generated files back to source and shows which checks cover the change.
- Trace manifest entries to item TOML, and item references to shipped meshes, rigs, scripts, and other assets. Check IDs and file names against the package. Keep stable IDs on updates and unique IDs on new items.
- Verify the edited behavior with the narrowest applicable local check. Record the target game build, commands and results, package path when requested, and any pending live check. Treat a preview as evidence of geometry and motion only. Confirm ground contact, handling, digging, attachment behavior, and save compatibility in Dirt Town when applicable.
