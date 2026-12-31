# Sergio Sans SC（切科黑体）

[![English](https://img.shields.io/badge/lang-English-0C0C0C)](README.md)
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

## 对比

![对比：Sergio Sans SC（切科黑体）vs. 更纱黑体 vs. 小米 MiSans](docs/assets/comparison.zh-CN.png)

![字形对比：Sergio Sans SC（切科黑体）vs. 更纱黑体 vs. 小米 MiSans](docs/assets/glyph-comparison.png)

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

## 预览

![字重轴：150 到 700](docs/assets/weights.png)

![正体与斜体](docs/assets/styles.png)

## 下载

| 产物                      | 文件                                      |
| ------------------------- | ----------------------------------------- |
| 可变字体（含斜体与woff2） | `Sergio-Sans-SC-VF-1.0.3.zip`             |
| WOFF2 网页字体            | `Sergio-Sans-SC-wght.woff2`               |
| WOFF2 网页字体（斜体）    | `Sergio-Sans-SC-Italic-wght.woff2`        |
| 小米 HyperOS 主题包       | `Sergio-Sans-SC-MTZ-1.0.3.mtz`            |
| 校验文件                  | `SHA256SUMS.txt`、`release-manifest.json` |

**[从 Releases 下载最新构建](https://github.com/bexino/Sergio-Sans-SC/releases)**

> [!NOTE]
> - 单字重静态字体与 hinted 字体不随 Release 发布，仓库保留脚本供本地按需构建。
> - 详细的构建、验证与发布流程见仓库 `docs/building.zh-CN.md` 与 `docs/validation-and-release.zh-CN.md`。

###  命令行下载

<details>
<summary>点击展开查看详情</summary>

- 使用 GitHub CLI（Windows、macOS、Linux）：

```bash
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-VF-*.zip"
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-MTZ-*.mtz"
gh release download --repo bexino/Sergio-Sans-SC --pattern "*.woff2"
```

- 使用 `curl`（macOS、Linux）：

```bash
VERSION=1.0.3
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-VF-${VERSION}.zip"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-MTZ-${VERSION}.mtz"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-wght.woff2"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-Italic-wght.woff2"
```

- 使用 PowerShell（Windows）：

```powershell
$Version = "1.0.3"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-VF-$Version.zip" -OutFile "Sergio-Sans-SC-VF-$Version.zip"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-MTZ-$Version.mtz" -OutFile "Sergio-Sans-SC-MTZ-$Version.mtz"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-wght.woff2" -OutFile "Sergio-Sans-SC-wght.woff2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-Italic-wght.woff2" -OutFile "Sergio-Sans-SC-Italic-wght.woff2"
```

</details>

## 安装

<details>
<summary>点击展开查看详情</summary>

### Windows

1. 解压压缩包：

   ```powershell
   Expand-Archive -Path "Sergio-Sans-SC-VF-*.zip" -DestinationPath "Sergio-Sans-SC"
   ```

2. 选中 `Sergio-Sans-SC[wght].ttf` 与 `Sergio-Sans-SC-Italic[wght].ttf`，右键，选择 **为所有用户安装**。

### macOS

```bash
unzip -o Sergio-Sans-SC-VF-*.zip -d /tmp/sergio-sans-sc
mkdir -p ~/Library/Fonts
cp /tmp/sergio-sans-sc/*.ttf ~/Library/Fonts/
```

完成后字体即会出现在 Font Book 以及所有应用中。

### Linux

```bash
unzip -o Sergio-Sans-SC-VF-*.zip -d /tmp/sergio-sans-sc
mkdir -p ~/.local/share/fonts/sergio-sans-sc
cp /tmp/sergio-sans-sc/*.ttf ~/.local/share/fonts/sergio-sans-sc/
fc-cache -f ~/.local/share/fonts
fc-list : family | grep -i "Sergio Sans SC"
```

### Web（CSS）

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

WOFF2 由每次 Release 的 VF 自动编译生成，既包含在 VF ZIP 内，也作为独立附件提供下载。

</details>

## 常见问题（FAQ）

<details>
<summary>点击展开查看详情</summary>

### 组合符号的定位100%正确吗？

我们已经尽可能保持正确，但兜底层的 117 个组合符号（Mn/Me）没有 `mark` 或 `mkmk` 定位，与基字混排时，其位置依赖渲染器的回退处理。

### 支持繁体中文、日文或韩文吗？

不支持。Sergio Sans SC（切科黑体）仅支持简体中文（SC）。Source Han 的日本、韩国、台湾、香港 `locl` 变体已摘除，因为保留它们会超出 65,535 的 GID 上限。

### 静态字重和可变字体可以同时安装吗？

无法保证。本地构建的静态字重与可变字体共用同一家族名，同时安装时操作系统只会择一使用。

### 静态字重和 Hinted 字体在哪里下载？

静态字重和 Hinted 字体不随 Release 自动构建与发布；仓库保留构建脚本，需要时请本地自行构建。

</details>

## 字体细节

<details>
<summary>点击展开查看详情</summary>

### 字重轴

| 项目 | 内容 |
| --- | --- |
| 公开 `wght` 轴 | **150–700** |
| 默认 | **330** |
| 兼容性 | 与小米 MiSans/HyperOS 的 10 档字重域一致 |

### 命名实例

| 样式名称 | 字重值 |
| --- | --- |
| ExtraLight | 200 |
| Light | 250 |
| Regular | 330 |
| SemiBold | 520 |
| Bold | 630 |
| Heavy | 700 |

### 笔画标定

| 项目 | 说明 |
| --- | --- |
| 西文笔画 | ≈ 1.05 × 中文笔画 |
| `OS/2.usWeightClass` | 仍按规范字重类写入 |

### 斜体

| 项目 | 说明 |
| --- | --- |
| 西文斜体 | 使用 Geist 真斜体轮廓 |
| 中文斜体 | 由正体按 9.4° 剪切（与更纱一致） |
| 正斜体对应 | 正斜体字形逐点对应 |

### 小米设备兼容

| 项 | 值 |
| --- | --- |
| `head` 包围盒 | - 裁到 hhea 的 descent/ascent（Android `includeFontPadding` 行高一致；<br />- 与小米 MiSans 同做法。 |
| 构建发布 | 小米 `.mtz` 主题包 |

### 度量

| 项 | 值 |
| --- | --- |
| UPM | 1000 |
| hhea | 967 / −205 / 0 |
| typo | 967 / −205 / 0<br />（并置位 `USE_TYPO_METRICS`） |
| win | 967 / 205 |
| x-height / cap | 543 / 727（源自 Geist 整体 ×1.0245 光学缩放） |

### 字体特性

#### Geist 特性

| Stylistic Sets 值 | Friendly Name | 描述 | 行为 |
| --- | --- | --- | --- |
| `ss05` | `Alt I` | 替代大写 I | 默认生效 |
| `ss11` | `Contextual brand styles` | 独立的 AI 中 I 变为 Alt I；<br />v1.0.0 等版本号里的 0 变为替代数字。 | 默认生效 |

#### 自建特性

冒号 `calt`：内建，位于数字之间时自动上移 102（对齐思源数字墨迹中心）。

#### 码位覆盖

| 项目 | 数值 |
| --- | --- |
| 码位总数 | 46290 个 |
| `Source Han Sans` | 44250 |
| `Geist` | 686 |
| `Inter` 兜底 | 1354 |
| 三源并集 | 去私用区 |

#### 全角标点与破折号

| 特性 | 说明 |
| --- | --- |
| 破折号/省略号 | ccmp·locl·vert·vrt2 |
| 竖排 3em 破折号 | 切分为三段 1em |

</details>

## 许可

字体按 SIL Open Font License 1.1 分发，见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。