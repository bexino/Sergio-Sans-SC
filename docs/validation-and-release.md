# Validation and Release

[![简体中文](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-FF5200)](validation-and-release.zh-CN.md)

## Rule gates (`sergio check`)

All checks are **self-consistency assertions**; no upstream static build artifacts are read.

- Structure: required tables, no DSIG, UPM 1000, `head.fontRevision`/`lowestRecPPEM`/`flags`, glyph count ≤ 64511,
  and `head.yMin/yMax` clamped to hhea (consistent with Android `includeFontPadding` line height).
- Vertical metrics: hhea 967/-205/0, typo 967/-205/0, win 967/205, `USE_TYPO_METRICS`,
  `sxHeight=543`, `sCapHeight=727` (proving the 1.0245 optical scaling is in effect).
- Naming and OS/2: nameID 1/2/4/5/6/16/17, nameID 0/3/13/14, `achVendID`, `fsType=0`, `usWeightClass`,
  `usMaxContext`, `ulUnicodeRange` bit57, code page bit31, and `xAvgCharWidth`;
  nameID 25 equals the family PostScript prefix, and nameID 1/4/6/16/25 contains no space-stripped camel case.
- Code points: cmap has exactly 46290 entries, no Private Use Area, and UVS is present; feature baking is asserted
  according to `spec.latin.bake_features` — `ss05` is baked (U+0049 maps to the ss05 target glyph) and `ss03`
  is not enabled (U+006C remains the original `l`).
  For features enabled by default (`default_on_features`), the `ss11` lookups must be merged into `ccmp`.
- `OS/2.usWeightClass` is asserted according to the standard weight class (decoupled from public axis coordinates);
  the fvar axis range equals `public_limit` (150/330/700), and named instance coordinates equal the weight table's `base_value`.
- Variations: fvar has only `wght` and its range equals `variant.public_limit`, `avar` anchors, 6 named instances,
  MVAR/HVAR, gvar coverage, and the presence of `kern`/`mark`/`chws`/`tnum`/`vert` features.
- Layout behaviour (HarfBuzz): the calt colon is substituted and raised by 102 only between digits, arrow ligatures,
  `tnum` is fully tabular / proportional by default, AV kerning, `chws` compresses adjacent punctuation, and full-width
  punctuation advances in 1000-unit steps.

Binary gates (`checks/binary.py`):

- `check_ots`: OTS sanitisation;
- `scan_freetype_pedantic`: strict FreeType scan of all glyphs × font sizes (`fast`: 39 sizes / `full`: 120 sizes),
  requiring 0 execution aborts.

## Release

`release.yml` runs on push to `main`, tag `v*`, or manual dispatch:

1. Build the 2 VFs (base family × upright/italic, matrix job);
2. `sergio check --scope vf --ft-mode fast --ots --write-gate`;
3. `sergio package --woff2-jobs 2` auto-recompiles WOFF2 from the gated VFs and produces 1 deterministic VF ZIP (TTF + WOFF2), 1 Xiaomi MTZ theme package, 2 standalone `.woff2` assets, `SHA256SUMS.txt`, `release-manifest.json`, and `RELEASE_NOTES.md`;
4. Automatically create tag `v<version>` and upload all artifacts (ZIP, MTZ, WOFF2, manifest files) with `gh release create` (or `gh release upload --clobber` for an existing release).

A release that is already published keeps its original body: re-runs only refresh the uploaded assets and never rewrite the description. The body of a new release is generated from the commit history in a fixed English-only format: one `- <description>.` bullet per commit since the previous tag (the conventional-commit prefix is stripped, version-bump commits are skipped), a `---` rule, and the download links to the README download sections. The first release renders as `- Initial release.`; an automated upstream pin sync renders as `- Keep up with upstream updates.`. When the release tag already exists, its commit is used as the range end, so later pushes do not affect the notes of an already published release.

### WOFF2 web fonts

`sergio build woff2` (and automatically `sergio package`) compresses `variable/*.ttf` into `webfonts/*.woff2` using fontTools + Brotli:

- The WOFF2 files keep the VF basenames (`Sergio-Sans-SC[wght].woff2`, `Sergio-Sans-SC-Italic[wght].woff2`);
- After compression, the WOFF2 header and table directory are checked against the source TTF (signature, length, sfnt flavor, table count and tags; `DSIG` is dropped by WOFF2 encoding);
- Every Release recompiles WOFF2 from the checked VFs, bundles them inside the VF ZIP, and attaches them as standalone assets listed under `assets` in `release-manifest.json` and in `SHA256SUMS.txt`.

### Xiaomi MTZ theme package

`sergio mtz` (or `sergio package`) generates `Sergio-Sans-SC-MTZ-<version>.mtz` from the upright VF:

- Members: `description.xml`, `fonts/Roboto-Regular.ttf`, `preview/preview_fonts_0.jpg`,
  `preview/preview_fonts_small_0.jpg`
  (the HyperOS Theme Manager fails to import without previews; the preview images reuse the repository assets
  in `sergio/assets/xiaomi_mtz/` and are not regenerated on every run);
- `<fontWeight>` in `description.xml` contains exactly 10 values (`spec.xiaomi.font_weight_table`, the same domain as MiSans, 150–700);
  the system's `FontSettings.checkFontVarWeight()` uses the theme's own table only when its length is exactly 10;
- After packaging, `verify_mtz()` performs a read-only check (exact members, valid weight table, embedded font identical to the current VF).

Single-weight statics (unhinted / hinted) are out of release scope; when needed, build them locally with
`sergio build static` / `sergio build hint`. The packaging gate requires check markers with OTS enabled and
`ft_mode` set to `fast` or `full`.

`upstream-watch.yml` compares the remote state of the three upstream sources daily; whenever it changes, it increments
`version` in `spec.toml` (`previous_version` records the previous version) and triggers `release.yml`.

## Version numbers

`version` has the form `MAJOR.MINOR.PATCH`; `head.fontRevision` is written as `MAJOR.MM` + `PP` (for example, `1.2.3` → `1.0203`).
