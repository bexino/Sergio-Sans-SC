# Building

[![简体中文](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-FF5200)](building.zh-CN.md)

## Environment and commands

```bash
python -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.lock

python -m sergio env                              # Verify the environment and lock file
python -m sergio build --subset smoke --variants base --styles upright   # Smoke-test VF
python -m sergio build                            # The 2 release VFs (VF only by default)
python -m sergio build woff2                      # Compile the 2 VFs to WOFF2 (build/fonts/webfonts)
python -m sergio check --ots --ft-mode fast       # Rule, OTS, and FreeType gates
python -m sergio package                          # Auto-compile WOFF2 + 1 deterministic VF ZIP + 1 Xiaomi MTZ
python -m sergio mtz                              # Generate/verify only the Xiaomi MTZ (build/vf/dist/*.mtz)
```

Static weights are built locally only when needed and are not included in Releases:

```bash
python -m sergio build static                     # 12 unhinted static instances
python -m sergio build hint                       # 12 hinted static instances (requires Node; installs Chlorophytum automatically)
```

The default output root is `build/fonts`; override it with `--out`.

## Automation

| Workflow | Trigger | Behaviour |
| --- | --- | --- |
| `ci.yml` | push / PR | Unit tests + smoke VF build for SC Regular + rule and OTS checks |
| `release.yml` | push `main` / tag `v*` / manual | Matrix build of the 2 VFs → rule, OTS, and FreeType checks → auto-compile WOFF2 and package the VF ZIP, MTZ, and standalone WOFF2 → create a Release (including the MTZ and WOFF2 assets; body generated from the commits since the previous tag) |
| `upstream-watch.yml` | daily schedule | Compare the digests of the three upstream sources; on change, increment the version, commit, and trigger `release.yml` (which also rebuilds and republishes WOFF2) |

## Stages

The stages of `sergio build` are: `vf` (default) → `woff2` → `static` → `hint`. `vf` and `woff2` produce release artifacts; `static` and `hint` are optional local static build stages and are not published with Releases. The build scripts for all stages are retained.

### WOFF2

`sergio build woff2` compresses `variable/*.ttf` into `<fonts-root>/webfonts/*.woff2` with fontTools + Brotli (same basename, `.woff2` extension). After compression, the WOFF2 header and table directory are verified against the source TTF. `sergio package` always recompiles WOFF2 from the gated VFs before packaging, so every Release publishes WOFF2 that matches the current VFs; the files are bundled inside the VF ZIP and also attached to the Release as standalone `.woff2` assets.

### VF (single source of truth)

1. `load_sources`: Download and verify the three sources, and compute code point boundaries and source responsibilities (Source Han / Geist / Inter fallback).
2. `prepare_base`: Subset Source Han SC VF, limit its axis to the source range of `public_to_internal_wght`, and write the public `wght` axis (150–330–700) and the `avar` mapping according to that table (calibrated by stroke). Bake pwid punctuation, normalise Hangul widths, and shear italics at 9.4°.
3. `merge_latin_glyphs`: Limit the Geist VF axis to the source range of `latin.wght_map` → implement 1.0245 optical scaling with UPM 976 declared → remap the public axis and `avar` according to `latin.wght_map` → bake the preset features specified in the spec (currently only `ss05` for the alternate uppercase I; `ss03` is retained but not enabled) → reparameterise `gvar` onto the underlying public axis (using `ExactCurve` to eliminate quadratic rounding) → merge glyphs under the `geist.` prefix and adopt its `.notdef`.
4. `merge_layout`: Remove the base width features, keep only ZHS `locl`, remove non-final base GSUB, import Geist's GSUB/GPOS (including the GDEF VarStore and MarkGlyphSets merge), and remove unreachable glyphs; then merge the lookups of `default_on_features` (currently `ss11`) into the default-on `ccmp`.
5. `build_calt`: Add `geist.colon.calt` (raised by 102) and substitute it between digits (including `tnum`) with ChainContextSubst.
6. `merge_fallback_glyphs`: Merge Inter VF (opsz=14, UPM 2048→1000) under the `fb.` prefix and write cmap only.
7. `apply_punctuation`: Em dash / ellipsis ccmp · locl · vert · vrt2, split vertical 3 em dashes, and remove unreachable glyphs.
8. `apply_fixes_and_metadata`: Naming (`Sergio Sans SC` / `Sergio-Sans-SC`), self-computed OS/2, STAT, MVAR, vertical metrics, and deterministic `head`.
9. `apply_chws`: Inject `chws`/`vchw` with chws_tool.
10. `finalize_and_save`: Finalise, rebuild HVAR, recompute `head` bounds and clamp `head.yMin/yMax` to hhea, and write atomically.

### Static (optional, local only)

- `static`: Instantiate the named weights from the VF → strict de-overlap → upright/italic pairing (CJK italic is sheared from the upright style) → naming / OS/2 / STAT.
- `hint`: ttfautohint (Latin) + Chlorophytum (CJK, per-weight hcfg); italic CJK instructions are reused from the upright mapping.

## Cache

`.build-cache/work/source-archives` stores the verified fixed sources, and `.build-cache/ots` stores the OTS tool. `.build-cache/hint-env` and `.build-cache/hint-cache` store the Chlorophytum environment and the per-weight incremental cache; they are needed only when building hinted static fonts locally.
