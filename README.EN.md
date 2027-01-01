# Sergio Sans SC (切科黑体)

[![简体中文](https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-FF5200)](README.md)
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

## Preview

![Weight axis](docs/assets/weights.png)

![Upright and italic](docs/assets/styles.png)

## Comparison

![Comparison](docs/assets/comparison.png)

![Glyph comparison](docs/assets/glyph-comparison.png)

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

## [Documentation](README.md#文档)

> [!IMPORTANT]
> 
> These documents are written exclusively in Simplified Chinese.

## License

- The fonts are distributed under the SIL Open Font License 1.1.  
- See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
