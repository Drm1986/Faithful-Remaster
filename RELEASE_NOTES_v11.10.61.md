# Faithful Remaster v11.10.61

Create Rules custom rule UI update.

## Changed

- Added a dedicated **Resolution** mode selector: **Any** or **Custom**.
- **Any** is the default, so Type-based rules such as Sparse alpha or Cinematic EFB can be created without entering a resolution.
- **Custom** enables exact resolution matching such as `80x80`, `640x368`, or `1024x512`.

## Safety

- No rule is forced to Universal.
- Game-specific remains the default scope.
- No permanent deletion; Create Rules still use exclusion or reversible quarantine only.
