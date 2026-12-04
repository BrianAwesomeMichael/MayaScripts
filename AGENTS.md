# READ FIRST — AI agents and people: do not edit this folder directly

**The source of truth for this code is the Git repository:**

> https://github.com/BrianAwesomeMichael/MayaScripts.git

The shared network folder (`Z:\_SharedResources\Maya`, also
`\\192.168.1.14\Projects2\_SharedResources\Maya`) is the **live Maya
environment** that the whole team loads from. Several people and AI agents have
edited it at the same time, and they overwrote each other's changes. To stop
that from happening:

## Rules

1. **Do not edit, create, or delete files in the shared folder directly.**
   This applies to every AI agent (Claude Code, Codex, Cursor, Copilot, etc.).
   If you were opened in this folder, stop and use a local clone.
2. **Work in your own clone:**
   ```sh
   git clone https://github.com/BrianAwesomeMichael/MayaScripts.git
   cd MayaScripts
   git checkout -b <your-name>/<short-description>
   ```
3. **Pull before you start, commit small, and push your branch.** Open a pull
   request into `main`. Do not force-push to `main`.
4. **Updating the shared folder:** after changes are merged into `main`, run
   only this in the shared folder:
   ```sh
   git pull --ff-only
   ```
   Never hand-copy files into it. If `git status` in the shared folder shows
   local changes, someone has edited it directly. Commit those changes to a
   branch, or ask the owner, before you pull. Do not discard them.

## What is tracked

Tracked: `scripts/`, `icons/`, `hotkeys/`, `presets/`, `shelves/`, `prefs/`,
`sourceImages/` (scripts load these images), `assets/` (the shader and lighting
library that the Assets menu reads), the Python plugins in
`plugins/<year>/*.py`, and `userSetup.mel`.

**Not tracked** (see `.gitignore`): `Modules/`, `bifrost/`, and the packaged
plugins in `plugins/` that include compiled `.mll` files (CrossWrap, OpenBool).
These are external or third-party programs. Large binary data in
`AssetManager/` and `*.mb` scenes outside `assets/` is also not tracked, and
neither are two files over GitHub's 100 MB limit:
`sourceImages/med_005_xxl.hdr` and `assets/Shaders/Metals/Metal.ma`.
Do not add these to the repo.

## Maya node IDs

Before you create a Maya node or assign an `MTypeId`, read and follow
`Z:\_SharedResources\Programs\Maya\Plugins\NODE_IDS_RULES.md`. Record the ID in
`Z:\_SharedResources\Programs\Maya\Plugins\NODE_IDS.csv`.
