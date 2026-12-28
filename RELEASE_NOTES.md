# Sergio Sans SC（切科黑体）v{{version}}

**Sergio Sans SC（切科黑体）** 是一款免费开源的中英混排可变字体族：中文为 `Source Han Sans SC VF`，西文为 `Geist VF`（光学缩放 1.0245、烘焙 `ss05` 替代大写 I、自建 `calt` 数字间冒号居中），`Geist` 未覆盖的西文码位由 `Inter VF` 兜底；公开 `wght` 轴 150–700（默认 330，与小米 MiSans 同域），共 46,290 个码位，提供正体与斜体，采用 SIL Open Font License 1.1 授权。

## 下载产物

| 产物 | 文件 | 说明 |
| --- | --- | --- |
| 可变字体包 | `Sergio-Sans-SC-VF-{{version}}.zip` | 含正/斜体 TTF 与自动编译的 WOFF2，以及 `LICENSE.txt`、`NOTICE.md`、`README.md` |
| WOFF2 网页字体 | `Sergio-Sans-SC[wght].woff2` | 正体，可直接用于 `@font-face` |
| WOFF2 网页字体（斜体） | `Sergio-Sans-SC-Italic[wght].woff2` | 斜体，可直接用于 `@font-face` |
| 小米 HyperOS 主题包 | `Sergio-Sans-SC-MTZ-{{version}}.mtz` | 内嵌正体 VF 与 10 档 `fontWeight` 字重表（150–700） |
| 校验文件 | `SHA256SUMS.txt`、`release-manifest.json` | 全部产物的 SHA-256 与元数据 |

## 网页引用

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

## 安装

- **Windows**：解压 `Sergio-Sans-SC-VF-{{version}}.zip`，选中 `Sergio-Sans-SC[wght].ttf` 与 `Sergio-Sans-SC-Italic[wght].ttf`，右键选择“为所有用户安装”。
- **macOS / Linux**：解压后把两个 TTF 复制到 `~/Library/Fonts/`（macOS）或 `~/.local/share/fonts/sergio-sans-sc/`（Linux，随后执行 `fc-cache -f`）。
- **小米 HyperOS**：将 `.mtz` 复制到设备后用系统主题管理器打开导入并应用字体。

## 说明

- 单字重静态字体与 hinted 字体不随 Release 发布，仓库保留脚本供本地按需构建。
- 更详细的构建、验证与发布流程见仓库 `docs/building.zh-CN.md` 与 `docs/validation-and-release.zh-CN.md`。
- 字体按 SIL Open Font License 1.1 分发，见仓库 `LICENSE` 与 `NOTICE.zh-CN.md`。
