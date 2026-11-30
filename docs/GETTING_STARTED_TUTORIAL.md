# Getting started — v11.10.95

Faithful Remaster watches original texture dumps and writes matching replacements
through ComfyUI. Keep Dump and Load separate, and retain the original filenames
and subfolders used by the emulator.

## 1. Install the app

Download the **Windows ZIP asset** from the [latest release](https://github.com/EmuDenXR/Faithful-Remaster/releases/latest).
Extract the entire folder and run `Faithful Remaster.exe`. Keep its DLLs, runtime
folders, assets and workflows together. The Windows release includes Python,
Tcl/Tk and Pillow; no Python installation or PATH change is required.

GitHub's **Source code** archives are different: they require Python with Tkinter
and `py -m pip install -r requirements.txt`; run `Run Faithful Remaster.cmd`.
[Standalone/build details](WINDOWS_STANDALONE.md).

For an upgrade, extract into a new folder, stop processing in the old app and close
it before starting the new version. Existing settings are under
`%APPDATA%\Faithful Remaster`; do not delete that directory as an upgrade step.
An existing shortcut may still point to the older extraction. Run the included
`Create Faithful Remaster Desktop Shortcut.bat` from the new folder to update it.

## 2. Prepare ComfyUI

Install ComfyUI separately. Use the [model/node checklist](COMFYUI_MODEL_REQUIREMENTS.md)
for the modes you plan to run. Restart ComfyUI after installing nodes or weights.
The usual local URL is `http://127.0.0.1:8188`.

Open **Settings → Workflows & Backends**. In the backend manager, select your
ComfyUI backend, check its URL and save its start file if automatic local startup
is wanted. Choose it as the active backend unless a workflow deliberately selects
another one. Use the backend test / **Check Backend** controls. A URL that opens
in a browser does not establish that all required workflow models are installed.

Start files belong to that machine's ComfyUI installation. A remote API URL does
not by itself provide a way to start the remote server.

## 3. Select game folders

Enable the emulator's texture dumping and play until its original dump folder is
created. Enable replacement/custom texture loading for in-game review.

In **Profiles**, use **Discover Games** or create a profile manually. Confirm the
emulator and game ID, then inspect the exact per-game Dump and Load folders.
**Auto-fill Folders** helps derive them, but custom/portable installations may
need manual correction. [Folder examples](setup_emulators.md).

Press **Save Profile** and **Validate Profile**. Dump must contain originals;
Load must be a different writable directory. Never use an enlarged replacement
as the original dump or point both fields at the same directory.

## 4. Choose processing and output size

Choose **Clean Heart**, **Strong Believer** or **Fruitful Seed**. Begin with
**Workflow native (4x)** and compare a small varied sample. Fruitful uses a
generative model and can invent markings, letters or material structure.

The built-in routes already select their RGB and eligible Separate Alpha behavior.
There is no additional legacy alpha switch to enable. For continuous opacity,
the original alpha is preserved independently of RGB recovery.
[Transparency rules](SHARED_SEPARATE_ALPHA.md).

Optional **Custom routing** in Profiles diverts small originals to another mode.
Set the threshold/fallback and save the profile. [Routing](CUSTOM_SIZE_ROUTING.md)
and [output sizes](OUTPUT_SCALES.md) explain their separate effects.

## 5. Compare before writing replacements

Select one active original in **Texture Manager → Compare modes**. It compares
Original, Clean Heart, Strong Believer and Fruitful at native 4x, independently
of the live size-routing rule and the profile's 6x/8x/2K/4K target.

Inspect text, edges, fine structure and transparency against the original.
**Refresh comparison** regenerates previews. Cached preview counts describe
preview reuse; opening/refreshing this viewer does not apply it to the game.

To generate an actual replacement, use **Recreate selected**, or enable **Start
Watching** for the active profile. Recreate explicitly replaces selected existing
outputs after successful processing; keep backups when experimenting with a pack.
Inspect the effective route and any protected/fallback decision in the log.

## 6. Review in the emulator, then scale up

Confirm replacement loading, exact filenames and the selected Load directory.
Reload the scene/game as required by the emulator. Review UI, transparent objects,
repeating surfaces, motion and VR appearance before a large batch.

Use Texture Manager's missing/existing/orphaned views to audit a pack. Quarantine
suspected framebuffer/cutscene dumps deliberately. Once a profile is verified,
use **Batch Queue** to process multiple profiles. Stop processing before changing
settings for an active run; changes to saved settings do not rewrite existing
game outputs automatically.

## When something fails

[Troubleshooting](troubleshooting.md) covers missing Python errors from older
downloads, false Offline/Errno 2, missing models/nodes, resize-only results, alpha
issues, SR memory failures and stale shortcuts/previews. Experimental material
changes have a separate [Material Lab](MATERIAL_LAB.md) preview/Apply workflow.
