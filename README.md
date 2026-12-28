# Sergio Sans SC (切科黑体)

![简体中文](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-FF5200)
![中文名 切科黑体](https://img.shields.io/badge/%E4%B8%AD%E6%96%87%E5%90%8D-%E5%88%87%E7%A7%91%E9%BB%91%E4%BD%93-0C0C0C)
![License: SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-FF5200)
![Release](https://img.shields.io/github/v/release/bexino/Sergio-Sans-SC?color=FF5200\&label=release)
![Variable font](https://img.shields.io/badge/format-variable%20font-0C0C0C)
![Codepoints](https://img.shields.io/badge/codepoints-46%2C290-0C0C0C)
![Xiaomi HyperOS MTZ](https://img.shields.io/badge/Xiaomi-HyperOS%20MTZ-FF5200)
![Sergio Sans SC](docs/assets/poster.png)

**Sergio Sans SC** (Chinese name: **切科黑体**) is a free and open-source mixed-script typeface family for Simplified Chinese and Latin text, inspired by Sarasa Gothic. It combines Source Han Sans SC VF with Geist VF and an Inter VF fallback, and is distributed as a true variable font family (upright and italic) under the SIL Open Font License 1.1.

## Composition

| Role                                                       | Typeface                |
| ---------------------------------------------------------- | ----------------------- |
| Chinese                                                    | `Source Han Sans SC VF` |
| Latin                                                      | `Geist VF`              |
| Latin fallback (covers code points not present in `Geist`) | `Inter VF`              |

## At a glance

| Item               | Value                            |
| ------------------ | -------------------------------- |
| Family             | `Sergio Sans SC` (切科黑体)          |
| PostScript prefix  | `Sergio-Sans-SC`                 |
| Format             | Variable font (upright + italic) |
| Language           | Simplified Chinese (SC)          |
| Public `wght` axis | 150–700 (default 330)            |
| Code points        | 46,290                           |
| License            | SIL Open Font License 1.1        |

## Preview

![Weight axis: 150 to 700](docs/assets/weights.png)

![Upright and italic styles](docs/assets/styles.png)

## Download

The examples below use version `1.0.2`. Replace the version number with the latest release shown on the [Releases page](https://github.com/bexino/Sergio-Sans-SC/releases).

### Download commands

Using the GitHub CLI (Windows, macOS, and Linux):

```bash
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-VF-*.zip"
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-MTZ-*.mtz"
gh release download --repo bexino/Sergio-Sans-SC --pattern "*.woff2"
```

Using `curl` (macOS and Linux):

```bash
VERSION=1.0.2
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-VF-${VERSION}.zip"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-MTZ-${VERSION}.mtz"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC%5Bwght%5D.woff2"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-Italic%5Bwght%5D.woff2"
```

Using PowerShell (Windows):

```powershell
$Version = "1.0.2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-VF-$Version.zip" -OutFile "Sergio-Sans-SC-VF-$Version.zip"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-MTZ-$Version.mtz" -OutFile "Sergio-Sans-SC-MTZ-$Version.mtz"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC%5Bwght%5D.woff2" -OutFile "Sergio-Sans-SC[wght].woff2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-Italic%5Bwght%5D.woff2" -OutFile "Sergio-Sans-SC-Italic[wght].woff2"
```

## Installation

### Windows

1. Extract the archive:
   ```powershell
   Expand-Archive -Path "Sergio-Sans-SC-VF-1.0.2.zip" -DestinationPath "Sergio-Sans-SC"
   ```
2. Select `Sergio-Sans-SC[wght].ttf` and `Sergio-Sans-SC-Italic[wght].ttf`, right-click, and choose **Install for all users**.

### macOS

```bash
unzip -o Sergio-Sans-SC-VF-1.0.2.zip -d /tmp/sergio-sans-sc
mkdir -p ~/Library/Fonts
cp /tmp/sergio-sans-sc/*.ttf ~/Library/Fonts/
```

The fonts are then available in Font Book and in all applications.

### Linux

```bash
unzip -o Sergio-Sans-SC-VF-1.0.2.zip -d /tmp/sergio-sans-sc
mkdir -p ~/.local/share/fonts/sergio-sans-sc
cp /tmp/sergio-sans-sc/*.ttf ~/.local/share/fonts/sergio-sans-sc/
fc-cache -f ~/.local/share/fonts
fc-list : family | grep -i "Sergio Sans SC"
```

### Xiaomi HyperOS (MTZ)

1. Copy the theme package to the device:
   ```bash
   adb push Sergio-Sans-SC-MTZ-1.0.2.mtz /sdcard/Download/
   ```
2. On the device, open the `.mtz` file with the system Theme Manager (Themes) to import the theme, then apply the font.

The package embeds the upright variable font, required preview images, and the 10-step `fontWeight` table shared with MiSans (150–700).

### Web (CSS)

```css
@font-face {
  font-family: "Sergio Sans SC";
  src: url("Sergio-Sans-SC[wght].woff2") format("woff2"),
       url("Sergio-Sans-SC[wght].ttf") format("truetype");
  font-weight: 150 700;
  font-style: normal;
}

@font-face {
  font-family: "Sergio Sans SC";
  src: url("Sergio-Sans-SC-Italic[wght].woff2") format("woff2"),
       url("Sergio-Sans-SC-Italic[wght].ttf") format("truetype");
  font-weight: 150 700;
  font-style: italic;
}
```

WOFF2 files are compiled automatically from the release VFs during every Release and are attached both inside the VF ZIP and as standalone downloads.

## Comparison

| Item                            | Sergio Sans SC (切科黑体)                       | Sarasa Gothic           | MiSans                               |
| ------------------------------- | ------------------------------------------- | ----------------------- | ------------------------------------ |
| License                         | SIL OFL 1.1                                 | SIL OFL 1.1             | Free commercial, proprietary         |
| Chinese base                    | Source Han Sans SC VF                       | Source Han Sans         | Xiaomi-led custom (Monotype / Hanyi) |
| Latin base                      | Geist VF + Inter fallback                   | Inter / Iosevka         | MiSans Latin                         |
| Weight system                   | `wght` 150–700, 6 named instances           | 5 static weights        | 10 weights + variable font           |
| Italic                          | Geist true italic (Latin); 9.4° oblique CJK | Italic weights          | Not offered                          |
| Coverage                        | 46,290 code points (SC)                     | SC, TC, HK, JP, KR, CL  | 29,608 characters                    |
| Xiaomi HyperOS theme package    | Provided (`.mtz`)                           | Not provided            | Built-in system font                 |
| Modification and redistribution | Permitted under OFL 1.1                     | Permitted under OFL 1.1 | Not permitted                        |

![Comparison: Sergio Sans SC (切科黑体) vs. Sarasa Gothic vs. MiSans](docs/assets/comparison.png)

## FAQ

### Are combining marks positioned correctly?

Not in all cases. The 117 combining marks (Mn/Me) in the Inter fallback layer have no `mark` or `mkmk` positioning. When they are set together with base characters, their placement depends on the text renderer's fallback behaviour.

### Does Sergio Sans SC (切科黑体) support Traditional Chinese, Japanese, or Korean?

No. Sergio Sans SC (切科黑体) supports Simplified Chinese (SC) only. The Japanese, Korean, Taiwan, and Hong Kong `locl` variants of Source Han Sans are removed, because retaining them would exceed the 65,535 GID limit.

### Can the static weights and the variable font be installed at the same time?

Not reliably. Locally built static weights and the variable font share the same family name, so the operating system selects only one of them when both are installed.

### Where can I fetch the static weights and hinted fonts?

The static weights and hinted fonts are not built or published automatically with Releases. The build scripts remain in the repository for local builds if you need it.

## Font details

### Weight axis

| Item               | Value                                                       |
| ------------------ | ----------------------------------------------------------- |
| Public `wght` axis | **150–700**                                                 |
| Default            | **330**                                                     |
| Compatibility      | Matches the 10-step weight scale of Xiaomi MiSans / HyperOS |

### Named instances

| Style name | Weight value |
| ---------- | ------------ |
| ExtraLight | 200          |
| Light      | 250          |
| Regular    | 330          |
| SemiBold   | 520          |
| Bold       | 630          |
| Heavy      | 700          |

### Stroke calibration

| Item                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| Latin stroke         | ≈ 1.05 × CJK stroke                                  |
| `OS/2.usWeightClass` | Still written according to the standard weight class |

### Italic

| Item                          | Description                                                        |
| ----------------------------- | ------------------------------------------------------------------ |
| Latin italic                  | Geist true italic outlines                                         |
| CJK italic                    | Upright outlines sheared at 9.4° (the same angle as Sarasa Gothic) |
| Upright–italic correspondence | Glyph outlines correspond point for point                          |

### Xiaomi compatibility

| Item                | Value                                                                                                                                      |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `head` bounding box | - Clamped to the hhea descent/ascent (consistent with Android `includeFontPadding` line height;<br />- The same approach as Xiaomi MiSans. |
| Build and release   | Xiaomi `.mtz` theme package                                                                                                                |

### Metrics

| Item                  | Value                                                                  |
| --------------------- | ---------------------------------------------------------------------- |
| UPM                   | 1000                                                                   |
| hhea                  | 969 / −241 / 0                                                         |
| typo                  | 968 / −241 / 0<br />(with `USE_TYPO_METRICS` set)                      |
| win                   | 968 / 241                                                              |
| x-height / cap height | 543 / 727 (from Geist scaled overall ×1.0245 for optical compensation) |

### Font features

#### Geist features

| Stylistic set | Friendly name             | Description                                                                                                     | Behaviour          |
| ------------- | ------------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------ |
| `ss05`        | `Alt I`                   | Alternate uppercase I                                                                                           | Enabled by default |
| `ss11`        | `Contextual brand styles` | The I in an isolated AI becomes Alt I;<br />the 0 in version numbers such as v1.0.0 becomes an alternate digit. | Enabled by default |

#### Built-in features

Colon `calt`: built in; when a colon is placed between digits, it is automatically raised by 102 units (aligned with the ink centre of Source Han digits).

#### Code point coverage

| Item                       | Count                     |
| -------------------------- | ------------------------- |
| Total code points          | 46,290                    |
| `Source Han Sans`          | 44,250                    |
| `Geist`                    | 686                       |
| `Inter` fallback           | 1,354                     |
| Union of the three sources | Private Use Area excluded |

#### Full-width punctuation and dashes

| Feature            | Description                    |
| ------------------ | ------------------------------ |
| Em dash / ellipsis | ccmp · locl · vert · vrt2      |
| Vertical 3 em dash | Split into three 1 em segments |

## Release artifacts

| Category                 | File                               |
| ------------------------ | ---------------------------------- |
| Variable font            | `Sergio-Sans-SC[wght].ttf`         |
| Variable font (italic)   | `Sergio-Sans-SC-Italic[wght].ttf`  |
| Web font (WOFF2)         | `Sergio-Sans-SC[wght].woff2`       |
| Web font (WOFF2, italic) | `Sergio-Sans-SC-Italic[wght].woff2` |
| Xiaomi MTZ theme package | `Sergio-Sans-SC-MTZ-<version>.mtz` |

- WOFF2 web fonts are compiled automatically from the VFs on every Release (also bundled inside the VF ZIP and attached as standalone assets).

## License

The fonts are distributed under the SIL Open Font License 1.1. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Development documentation

For the build, validation, and release processes, see [docs/building.md](docs/building.md) and [docs/validation-and-release.md](docs/validation-and-release.md).
