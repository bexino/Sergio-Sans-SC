# Sergio Sans SC (切科黑体)

[![简体中文](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-FF5200)](README.zh-CN.md)
[![License: SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-FF5200)](LICENSE)
[![Release](https://img.shields.io/github/v/release/bexino/Sergio-Sans-SC?color=FF5200&label=release)](https://github.com/bexino/Sergio-Sans-SC/releases)
[![Variable font](https://img.shields.io/badge/format-variable%20font-0C0C0C)](docs/assets/weights.png)
[![Codepoints](https://img.shields.io/badge/codepoints-46%2C290-0C0C0C)](#code-point-coverage)

![Sergio Sans SC](docs/assets/poster.png)

**Sergio Sans SC** (Chinese name: **切科黑体**) is a free and open-source typeface family for mixed Chinese and Latin text:

- Inspired by Sarasa Gothic (`Sarasa Gothic`);
- The family is composed of Source Han Sans SC VF, `Geist VF`, and an `Inter VF` fallback;
- Released as true variable fonts (upright and italic) under the SIL Open Font License 1.1.

## At a Glance

```mermaid
%%{init: {'theme':'base','themeCSS':'.node code { background:#DBEAFE; color:#1E40AF; border:1px solid #3B82F6; border-radius:4px; padding:1px 4px; }'}}%%
flowchart TB
    FONT["<b>Sergio Sans SC</b><br/>切科黑体"]
    subgraph META["Font Metadata"]
        direction LR
        A["PostScript prefix: <br/><code>Sergio-Sans-SC</code>"]
        B["Format<br/>Variable font (upright + italic)"]
        C["Language<br/>Simplified Chinese (SC)"]
    end
    subgraph SPEC["Technical Specifications"]
        direction LR
        D["Public wght axis: <br/>150–700 (default 330)"]
        E["Code points: <br/>46,290"]
        F["License: <br/>SIL Open Font License 1.1"]
    end
    subgraph COMPOSE["Font Composition"]
        direction LR
        G["Chinese font: <br/><code>Source Han Sans SC VF</code>"]
        H["Latin font: <br/><code>Geist VF</code>"]
        I["Latin fallback font: <br/>Covers code points not present in Geist<br/><code>Inter VF</code>"]
    end
    FONT --> META
    FONT --> SPEC
    FONT --> COMPOSE
    classDef title fill:#1E3A5F,stroke:#0F2440,color:#FFFFFF,font-size:18px,padding:12px;
    classDef item fill:#FFFFFF,stroke:#94A3B8,color:#1F2937,padding:10px;
    classDef group fill:#F1F5F9,stroke:#CBD5E1,color:#334155;
    class FONT title;
    class A,B,C,D,E,F,G,H,I item;
    class META,SPEC,COMPOSE group;
```

## Comparison

![Comparison: Sergio Sans SC vs. Sarasa Gothic vs. MiSans](docs/assets/comparison.png)

![Glyph comparison: Sergio Sans SC vs. Sarasa Gothic vs. MiSans](docs/assets/glyph-comparison.png)

<details>
<summary>Text version</summary>

| Item | Sergio Sans SC | Sarasa Gothic | Xiaomi MiSans |
| --- | --- | --- | --- |
| License | SIL OFL 1.1 | SIL OFL 1.1 | Free for commercial use (proprietary) |
| Chinese base | Source Han Sans SC VF | Source Han Sans | MiSans (customized by Xiaomi with Monotype and Hanyi) |
| Latin base | Geist VF + Inter fallback | Inter / Iosevka | MiSans Latin |
| Weight system | `wght` 150–700, 6 named instances | 5 static weights | 10 weights + variable font |
| Italic | Geist true italic (Latin); 9.4° oblique (Chinese) | Italic weights provided | Not provided |
| Character coverage | 46,290 code points (Simplified Chinese) | SC, TC, HK, JP, KR, CL | 29,608 characters |
| Xiaomi HyperOS theme package | Provided (`.mtz`) | Not provided | Built-in system font |
| Modification and redistribution | Permitted (OFL 1.1) | Permitted (OFL 1.1) | Not permitted |

</details>

## Preview

![Weight axis: 150 to 700](docs/assets/weights.png)

![Upright and italic](docs/assets/styles.png)

## Download

| Artifact | File |
| --- | --- |
| Variable fonts (including italic and WOFF2) | `Sergio-Sans-SC-VF-1.0.3.zip` |
| WOFF2 web font | `Sergio-Sans-SC-wght.woff2` |
| WOFF2 web font (italic) | `Sergio-Sans-SC-Italic-wght.woff2` |
| Xiaomi HyperOS theme package | `Sergio-Sans-SC-MTZ-1.0.3.mtz` |
| Checksum files | `SHA256SUMS.txt`, `release-manifest.json` |

**[Download the latest build from Releases](https://github.com/bexino/Sergio-Sans-SC/releases)**

> [!NOTE]
> - Static single-weight fonts and hinted fonts are not distributed with Releases; the repository retains the scripts for on-demand local builds.
> - For detailed build, validation, and release procedures, see `docs/building.md` and `docs/validation-and-release.md` in the repository (written in Chinese).

### Command-Line Download

<details>
<summary>Click to expand for details</summary>

- Using the GitHub CLI (Windows, macOS, Linux):

```bash
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-VF-*.zip"
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-MTZ-*.mtz"
gh release download --repo bexino/Sergio-Sans-SC --pattern "*.woff2"
```

- Using `curl` (macOS, Linux):

```bash
VERSION=1.0.3
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-VF-${VERSION}.zip"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-MTZ-${VERSION}.mtz"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-wght.woff2"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-Italic-wght.woff2"
```

- Using PowerShell (Windows):

```powershell
$Version = "1.0.3"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-VF-$Version.zip" -OutFile "Sergio-Sans-SC-VF-$Version.zip"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-MTZ-$Version.mtz" -OutFile "Sergio-Sans-SC-MTZ-$Version.mtz"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-wght.woff2" -OutFile "Sergio-Sans-SC-wght.woff2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-Italic-wght.woff2" -OutFile "Sergio-Sans-SC-Italic-wght.woff2"
```

</details>

## Installation

<details>
<summary>Click to expand for details</summary>

### Windows

1. Extract the archive:

   ```powershell
   Expand-Archive -Path "Sergio-Sans-SC-VF-*.zip" -DestinationPath "Sergio-Sans-SC"
   ```

2. Select `Sergio-Sans-SC[wght].ttf` and `Sergio-Sans-SC-Italic[wght].ttf`, right-click, and choose **Install for all users**.

### macOS

```bash
unzip -o Sergio-Sans-SC-VF-*.zip -d /tmp/sergio-sans-sc
mkdir -p ~/Library/Fonts
cp /tmp/sergio-sans-sc/*.ttf ~/Library/Fonts/
```

Once complete, the fonts will appear in Font Book and in all applications.

### Linux

```bash
unzip -o Sergio-Sans-SC-VF-*.zip -d /tmp/sergio-sans-sc
mkdir -p ~/.local/share/fonts/sergio-sans-sc
cp /tmp/sergio-sans-sc/*.ttf ~/.local/share/fonts/sergio-sans-sc/
fc-cache -f ~/.local/share/fonts
fc-list : family | grep -i "Sergio Sans SC"
```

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

WOFF2 files are compiled automatically from the VF build of each Release and are provided both inside the VF ZIP archive and as standalone downloadable assets.

</details>

## Frequently Asked Questions (FAQ)

<details>
<summary>Click to expand for details</summary>

### Are combining marks positioned with 100% accuracy?

We have kept them as accurate as possible; however, the 117 combining marks (Mn/Me) in the fallback layer have no `mark` or `mkmk` positioning, so when they are set alongside base characters, their placement depends on the renderer's fallback handling.

### Does Sergio Sans SC support Traditional Chinese, Japanese, or Korean?

No. Sergio Sans SC supports Simplified Chinese (SC) only. The Japanese, Korean, Taiwan, and Hong Kong `locl` variants of Source Han have been removed, because retaining them would exceed the 65,535 GID limit.

### Can static weights and the variable font be installed at the same time?

This cannot be guaranteed. Locally built static weights share the same family name as the variable font; when both are installed, the operating system will use only one of them.

### Where can I download the static weights and hinted fonts?

Static weights and hinted fonts are not built or published automatically with Releases; the repository retains the build scripts for local builds when needed.

</details>

## Font Details

<details>
<summary>Click to expand for details</summary>

### Weight Axis

| Item | Value |
| --- | --- |
| Public `wght` axis | **150–700** |
| Default | **330** |
| Compatibility | Consistent with the 10-step weight range of Xiaomi MiSans/HyperOS |

### Named Instances

| Style name | Weight value |
| --- | --- |
| ExtraLight | 200 |
| Light | 250 |
| Regular | 330 |
| SemiBold | 520 |
| Bold | 630 |
| Heavy | 700 |

### Stroke Calibration

| Item | Description |
| --- | --- |
| Latin stroke | ≈ 1.05 × CJK stroke |
| `OS/2.usWeightClass` | Still written according to the standard weight class |

### Italic

| Item | Description |
| --- | --- |
| Latin italic | Uses Geist true italic outlines |
| CJK italic | Sheared from the upright outlines at 9.4° (consistent with Sarasa Gothic) |
| Upright–italic correspondence | Glyph outlines correspond point for point |

### Xiaomi Device Compatibility

| Item | Value |
| --- | --- |
| `head` bounding box | - Clamped to the hhea descent/ascent (consistent with Android `includeFontPadding` line height;<br />- The same approach as Xiaomi MiSans. |
| Build and release | Xiaomi `.mtz` theme package |

### Metrics

| Item | Value |
| --- | --- |
| UPM | 1000 |
| hhea | 967 / −205 / 0 |
| typo | 967 / −205 / 0<br />(with `USE_TYPO_METRICS` set) |
| win | 967 / 205 |
| x-height / cap | 543 / 727 (derived from Geist with a global ×1.0245 optical scaling) |

### Font Features

#### Geist Features

| Stylistic Sets value | Friendly Name | Description | Behaviour |
| --- | --- | --- | --- |
| `ss05` | `Alt I` | Alternate uppercase I | Enabled by default |
| `ss11` | `Contextual brand styles` | The I in a standalone AI becomes Alt I;<br />the 0 in version numbers such as v1.0.0 becomes an alternate digit. | Enabled by default |

#### Custom Features

Colon `calt`: built in; when placed between digits, the colon is automatically raised by 102 units (aligned with the ink centre of Source Han digits).

#### Code Point Coverage

| Item | Value |
| --- | --- |
| Total code points | 46,290 |
| `Source Han Sans` | 44,250 |
| `Geist` | 686 |
| `Inter` fallback | 1,354 |
| Union of the three sources | Private Use Area excluded |

#### Full-Width Punctuation and Dashes

| Feature | Description |
| --- | --- |
| Em dash / ellipsis | ccmp·locl·vert·vrt2 |
| Vertical 3 em dash | Split into three 1 em segments |

</details>

## License

The fonts are distributed under the SIL Open Font License 1.1. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
