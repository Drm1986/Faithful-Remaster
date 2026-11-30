# Emulator folders and mapping

Use the exact game-specific **Dump** and **Load/Replacement** folders selected by
the emulator. The layouts below are examples supported by the app's discovery
logic; portable installations and plugins can change their base directory.
Open the emulator's own texture directory/settings when in doubt.

| Profile | Original dump example | Replacement example |
| --- | --- | --- |
| Dolphin | `%APPDATA%\Dolphin Emulator\Dump\Textures\<GAME_ID>` | `%APPDATA%\Dolphin Emulator\Load\Textures\<GAME_ID>` |
| RMG / GLideNHQ | `<RMG user root>\Cache\texture_dump\<GAME>\GLideNHQ` | `<RMG user root>\Data\hires_texture\<GAME>` |
| Project64 / compatible plugin | `<Project64>\Plugin\texture_dump\<GAME>\GLideNHQ` | `<Project64>\Plugin\hires_texture\<GAME>` |
| PPSSPP | `<memory stick>\PSP\TEXTURES\<GAME_ID>\new` | `<memory stick>\PSP\TEXTURES\<GAME_ID>` |
| PCSX2 | `<texture root>\<GAME_SERIAL>\dumps` | `<texture root>\<GAME_SERIAL>\replacements` |
| DuckStation | `<configured texture root>\<GAME_SERIAL>\dumps` | `<configured texture root>\<GAME_SERIAL>\replacements` |
| Azahar / Citra layout | `<user root>\dump\textures\<TITLE_ID>` | `<user root>\load\textures\<TITLE_ID>` |
| Flycast | `<data root>\texdump\<GAME_ID>` | `<data root>\textures\<GAME_ID>` |

Enable dumping to obtain originals, and replacement loading to review outputs.
Discovery can accept a global dump root or an existing game's dump folder.
Review every derived path before saving. Ambiguous custom PlayStation layouts
may require choosing PCSX2 or DuckStation. Unknown game names can be entered
manually; metadata lookup is not a requirement for valid texture mapping.

Keep originals and replacements separate. Faithful Remaster retains relative
filenames/subfolders rather than inventing new texture IDs. PPSSPP's `new`
subfolder is a special case inside the texture pack root; choose that actual
dump leaf rather than the whole pack as input.

Azahar profiles support automatic `pack.json` synchronization. Keep it enabled
when the emulator requires that file, and confirm the game's Title ID and custom
texture path using the emulator itself. Follow any emulator-specific replacement
format/size requirements; Faithful Remaster does not change those requirements.

[First processing test](GETTING_STARTED_TUTORIAL.md#5-compare-before-writing-replacements)
 · [Troubleshooting](troubleshooting.md)
