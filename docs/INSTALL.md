# 下载与安装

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
> - 详细的构建、验证与发布流程见仓库 `docs/building.md` 与 `docs/validation-and-release.md`。

---

<details>
<summary>命令行下载</summary>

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



<details>
<summary>安装教程</summary>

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