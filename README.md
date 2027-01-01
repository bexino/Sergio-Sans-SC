# Sergio Sans SC（切科黑体）

[![English](https://img.shields.io/badge/lang-English-0C0C0C)](README.EN.md)
[![License: SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-FF5200)](LICENSE)
[![Release](https://img.shields.io/github/v/release/bexino/Sergio-Sans-SC?color=FF5200&label=release)](https://github.com/bexino/Sergio-Sans-SC/releases)
[![Variable font](https://img.shields.io/badge/format-variable%20font-0C0C0C)](docs/assets/weights.png)
[![Codepoints](https://img.shields.io/badge/codepoints-46%2C290-0C0C0C)](#码位覆盖)

![Sergio Sans SC](docs/assets/poster.png)

**Sergio Sans SC（切科黑体）** 是一款免费开源的中英混排字体族：

- 由更纱黑体（`Sarasa Gothic`）启发；
- 家族由思源黑体简体可变字体（`Source Han Sans SC VF`）、`Geist VF` 与 `Inter VF` 兜底组成；
- 以真正的可变字体形式（正体 + 斜体）发布，采用 SIL Open Font License 1.1 授权。

## 一览

```mermaid
%%{init: {'theme':'base','themeCSS':'.node code { background:#DBEAFE; color:#1E40AF; border:1px solid #3B82F6; border-radius:4px; padding:1px 4px; }'}}%%
flowchart TB
    FONT["<b>Sergio Sans SC</b><br/>切科黑体"]
    subgraph META["字体元信息"]
        direction LR
        A["PostScript 前缀：<br/><code>Sergio-Sans-SC</code>"]
        B["形式：<br/>可变字体（正体 + 斜体）"]
        C["语言：<br/>简体中文（SC）"]
    end
    subgraph SPEC["技术规格"]
        direction LR
        D["公开 wght 轴：<br/>150–700（默认 330）"]
        E["码位数：<br/>46,290"]
        F["许可：<br/>SIL Open Font License 1.1"]
    end
    subgraph COMPOSE["字体组成"]
        direction LR
        G["中文字体：<br/><code>Source Han Sans SC VF</code>"]
        H["西文字体：<br/><code>Geist VF</code>"]
        I["西文兜底字体：<br/>补充 Geist 未覆盖码位<br/><code>Inter VF</code>"]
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

## 预览

![字重预览](docs/assets/weights.png)

![正体与斜体](docs/assets/styles.png)

## 对比

![数据对比](docs/assets/comparison.zh-CN.png)

![字形对比](docs/assets/glyph-comparison.png)

<details>
<summary>文字版</summary>

| 项目 | Sergio Sans SC（切科黑体） | 更纱黑体 Sarasa Gothic | 小米 MiSans |
| --- | --- | --- | --- |
| 授权 | SIL OFL 1.1 | SIL OFL 1.1 | 免费商用（专有授权） |
| 中文基底 | 思源黑体 SC VF | 思源黑体 | MiSans（小米联合蒙纳、汉仪定制） |
| 西文基底 | Geist VF + Inter 兜底 | Inter / Iosevka | MiSans Latin |
| 字重体系 | `wght` 150–700，6 个命名实例 | 5 个静态字重 | 10 字重 + 可变字体 |
| 斜体 | Geist 真斜体（西文）；9.4° 斜切（中文） | 提供斜体字重 | 未提供 |
| 字符覆盖 | 46,290 个码位（简体中文） | SC、TC、HK、JP、KR、CL | 29,608 个字符 |
| 小米 HyperOS 主题包 | 提供（`.mtz`） | 未提供 | 系统内置字体 |
| 修改与再分发 | 允许（OFL 1.1） | 允许（OFL 1.1） | 不允许 |

</details>

## 文档

### [安装](docs/INSTALL.md)

### [常见问题](docs/FAQ.md)

---

### [字体细节](docs/details.md)

### [构建](docs/building.md)

### [验证与发布](docs/validation-and-release.md)

---

### [贡献者](docs/CONTRIBUTORS.md)

---

## 许可

- 字体按 SIL Open Font License 1.1 分发；  
- 详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。