[TOC]

# Sergio Sans SC

## 简介

> 由更纱黑体 (`Sarasa Gothic`) 启发的中英混排字体族。

### 组成

| 项目 | 字体 |
|------|------|
| 中文字体 | `Source Han Sans SC VF` |
| 西文字体 | `Geist VF` |
| 西文兜底字体（补充`Geist`未覆盖的码位） | `Inter VF` |

### 信息

| 项目 | 内容 |
| --- | --- |
| 家族 | `Sergio Sans SC` |
| PostScript 前缀 | `Sergio-Sans-SC` |
| 形式 | 可变字体（正体 + 斜体） |
| 语言 | 简体中文（SC） |

## 字体细节

### 字重轴

| 项目 | 内容 |
| --- | --- |
| 公开 `wght` 轴 | **150–700** |
| 默认 | **330** |
| 兼容性 | 与小米 MiSans/HyperOS 的 10 档字重域一致 |

### 命名实例

| 样式名称 | 字重值 |
|---------|--------|
| ExtraLight | 200 |
| Light | 250 |
| Regular | 330 |
| SemiBold | 520 |
| Bold | 630 |
| Heavy | 700 |

### 笔画标定

| 项目                 | 说明               |
| -------------------- | ------------------ |
| 西文笔画             | ≈ 1.05 × 中文笔画  |
| `OS/2.usWeightClass` | 仍按规范字重类写入 |

### 斜体

| 项目       | 说明                             |
| ---------- | -------------------------------- |
| 西文斜体   | 使用 Geist 真斜体轮廓            |
| 中文斜体   | 由正体按 9.4° 剪切（与更纱一致） |
| 正斜体对应 | 正斜体字形逐点对应               |

### 小米设备兼容

| 项   | 值   |
| ---- | ---- |
| `head` 包围盒 | - 裁到 hhea 的 descent/ascent（Android `includeFontPadding` 行高一致；<br />- 与小米 MiSans 同做法。 |
| 构建发布 | 小米 `.mtz`主题包 |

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
| `ss05`  | `Alt I` | 替代大写 I | 默认生效 |
| `ss11` | `Contextual brand styles` | 独立的 AI 中 I 变为 Alt I；<br />v1.0.0 等版本号里的 0 变为替代数字。 | 默认生效 |

#### 自建特性

冒号`calt`：内建，位于数字之间时自动上移 102（对齐思源数字墨迹中心）。

##### 码位覆盖

| 项目 | 数值 |
|------|------|
| 码位总数 | 46290 个 |
| `Source Han Sans` | 44250 |
| `Geist` | 686 |
| `Inter` 兜底 | 1354 |
| 三源并集 | 去私用区 |

##### 全角标点与破折号

| 特性 | 说明 |
|------|------|
| 破折号/省略号 | ccmp·locl·vert·vrt2 |
| 竖排 3em 破折号 | 切分为三段 1em |

### 已知限制

- 兜底层的 117 个组合符号（Mn/Me）没有 mark/mkmk 定位，与基字混排时依赖渲染器回退。
- 仅简体中文：Source Han 的日/韩/台/港 `locl` 变体被摘除（否则超出 65535 GID 上限）。
- 本地构建的静态与 VF 共用家族名，同时安装时由系统择一。

## 发布产物

| 类别 | 文件 |
| --- | --- |
| 可变字体 | `Sergio-Sans-SC[wght].ttf` |
| 可变字体（斜体） | `Sergio-Sans-SC-Italic[wght].ttf` |
| 小米 MTZ 主题包 | `Sergio-Sans-SC-MTZ-<version>.mtz` |

#### 静态字重和 Hinted 字体

- 不随 Release 自动构建与发布；
- 仓库保留构建脚本，需要时本地自行构建。

## 许可

字体按 SIL Open Font License 1.1 分发，见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。

## 开发文档

构建、验证与发布流程见 [docs/构建.md](docs/构建.md) 与 [docs/验证与发布.md](docs/验证与发布.md)。