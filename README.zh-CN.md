# Sergio Sans SC（切科黑体）

[![English](https://img.shields.io/badge/lang-English-0C0C0C)](README.md)
![中文名 切科黑体](https://img.shields.io/badge/%E4%B8%AD%E6%96%87%E5%90%8D-%E5%88%87%E7%A7%91%E9%BB%91%E4%BD%93-0C0C0C)
[![License: SIL OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-FF5200)](LICENSE)
[![Release](https://img.shields.io/github/v/release/bexino/Sergio-Sans-SC?color=FF5200&label=release)](https://github.com/bexino/Sergio-Sans-SC/releases)
[![Variable font](https://img.shields.io/badge/format-variable%20font-0C0C0C)](docs/assets/weights.png)
[![Codepoints](https://img.shields.io/badge/codepoints-46%2C290-0C0C0C)](#码位覆盖)
[![Xiaomi HyperOS MTZ](https://img.shields.io/badge/Xiaomi-HyperOS%20MTZ-FF5200)](#小米-hyperos-mtz)

![Sergio Sans SC](docs/assets/poster.png)

**Sergio Sans SC（切科黑体）** 是一款免费开源的中英混排字体族，由更纱黑体（`Sarasa Gothic`）启发。家族由思源黑体简体可变字体（`Source Han Sans SC VF`）、`Geist VF` 与 `Inter VF` 兜底组成，以真正的可变字体形式（正体 + 斜体）发布，采用 SIL Open Font License 1.1 授权。

## 组成

| 项目 | 字体 |
| --- | --- |
| 中文字体 | `Source Han Sans SC VF` |
| 西文字体 | `Geist VF` |
| 西文兜底字体（补充 `Geist` 未覆盖的码位） | `Inter VF` |

## 一览

| 项目 | 内容 |
| --- | --- |
| 家族 | `Sergio Sans SC`（切科黑体） |
| PostScript 前缀 | `Sergio-Sans-SC` |
| 形式 | 可变字体（正体 + 斜体） |
| 语言 | 简体中文（SC） |
| 公开 `wght` 轴 | 150–700（默认 330） |
| 码位数 | 46,290 |
| 许可 | SIL Open Font License 1.1 |

## 预览

![字重轴：150 到 700](docs/assets/weights.png)

![正体与斜体](docs/assets/styles.png)

## 下载

以下示例使用版本 `1.0.2`。请将版本号替换为 [Releases 页面](https://github.com/bexino/Sergio-Sans-SC/releases) 上的最新版本。

### 下载指令

使用 GitHub CLI（Windows、macOS、Linux）：

```bash
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-VF-*.zip"
gh release download --repo bexino/Sergio-Sans-SC --pattern "Sergio-Sans-SC-MTZ-*.mtz"
gh release download --repo bexino/Sergio-Sans-SC --pattern "*.woff2"
```

使用 `curl`（macOS、Linux）：

```bash
VERSION=1.0.2
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-VF-${VERSION}.zip"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-MTZ-${VERSION}.mtz"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC%5Bwght%5D.woff2"
curl -L -O "https://github.com/bexino/Sergio-Sans-SC/releases/download/v${VERSION}/Sergio-Sans-SC-Italic%5Bwght%5D.woff2"
```

使用 PowerShell（Windows）：

```powershell
$Version = "1.0.2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-VF-$Version.zip" -OutFile "Sergio-Sans-SC-VF-$Version.zip"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-MTZ-$Version.mtz" -OutFile "Sergio-Sans-SC-MTZ-$Version.mtz"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC%5Bwght%5D.woff2" -OutFile "Sergio-Sans-SC[wght].woff2"
Invoke-WebRequest -Uri "https://github.com/bexino/Sergio-Sans-SC/releases/download/v$Version/Sergio-Sans-SC-Italic%5Bwght%5D.woff2" -OutFile "Sergio-Sans-SC-Italic[wght].woff2"
```

## 安装

### Windows

1. 解压压缩包：

   ```powershell
   Expand-Archive -Path "Sergio-Sans-SC-VF-1.0.2.zip" -DestinationPath "Sergio-Sans-SC"
   ```

2. 选中 `Sergio-Sans-SC[wght].ttf` 与 `Sergio-Sans-SC-Italic[wght].ttf`，右键，选择 **为所有用户安装**。

### macOS

```bash
unzip -o Sergio-Sans-SC-VF-1.0.2.zip -d /tmp/sergio-sans-sc
mkdir -p ~/Library/Fonts
cp /tmp/sergio-sans-sc/*.ttf ~/Library/Fonts/
```

完成后字体即会出现在 Font Book 以及所有应用中。

### Linux

```bash
unzip -o Sergio-Sans-SC-VF-1.0.2.zip -d /tmp/sergio-sans-sc
mkdir -p ~/.local/share/fonts/sergio-sans-sc
cp /tmp/sergio-sans-sc/*.ttf ~/.local/share/fonts/sergio-sans-sc/
fc-cache -f ~/.local/share/fonts
fc-list : family | grep -i "Sergio Sans SC"
```

### 小米 HyperOS（MTZ）

1. 将主题包复制到设备：

   ```bash
   adb push Sergio-Sans-SC-MTZ-1.0.2.mtz /sdcard/Download/
   ```

2. 在设备上用系统主题管理器（主题）打开 `.mtz` 文件导入主题，然后应用字体。

主题包内嵌正体可变字体、必需的预览图，以及与 MiSans 一致的 10 档 `fontWeight` 字重表（150–700）。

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

## 对比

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

![对比：Sergio Sans SC（切科黑体）vs. 更纱黑体 vs. 小米 MiSans](docs/assets/comparison.zh-CN.png)

## 常见问题（FAQ）

### 组合符号的定位正确吗？

并非全部正确。兜底层的 117 个组合符号（Mn/Me）没有 `mark` 或 `mkmk` 定位，与基字混排时，其位置依赖渲染器的回退处理。

### 支持繁体中文、日文或韩文吗？

不支持。Sergio Sans SC（切科黑体）仅支持简体中文（SC）。Source Han 的日本、韩国、台湾、香港 `locl` 变体已摘除，因为保留它们会超出 65,535 的 GID 上限。

### 静态字重和可变字体可以同时安装吗？

无法保证。本地构建的静态字重与可变字体共用同一家族名，同时安装时操作系统只会择一使用。

### 静态字重和 Hinted 字体在哪里下载？

静态字重和 Hinted 字体不随 Release 自动构建与发布；仓库保留构建脚本，需要时请本地自行构建。

## 字体细节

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
| hhea | 969 / −241 / 0 |
| typo | 968 / −241 / 0<br />（并置位 `USE_TYPO_METRICS`） |
| win | 968 / 241 |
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

## 发布产物

| 类别 | 文件 |
| --- | --- |
| 可变字体 | `Sergio-Sans-SC[wght].ttf` |
| 可变字体（斜体） | `Sergio-Sans-SC-Italic[wght].ttf` |
| 网页字体（WOFF2） | `Sergio-Sans-SC[wght].woff2` |
| 网页字体（WOFF2，斜体） | `Sergio-Sans-SC-Italic[wght].woff2` |
| 小米 MTZ 主题包 | `Sergio-Sans-SC-MTZ-<version>.mtz` |

- WOFF2 网页字体在每次 Release 时由 VF 自动编译（同时打进 VF ZIP 并作为独立附件发布）。

## 许可

字体按 SIL Open Font License 1.1 分发，见 [LICENSE](LICENSE) 与 [NOTICE.zh-CN.md](NOTICE.zh-CN.md)。

## 开发文档

构建、验证与发布流程见 [docs/building.zh-CN.md](docs/building.zh-CN.md) 与 [docs/validation-and-release.zh-CN.md](docs/validation-and-release.zh-CN.md)。
