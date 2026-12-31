# 验证与发布

[![English](https://img.shields.io/badge/lang-English-0C0C0C)](validation-and-release.md)

## 规则门禁（`sergio check`）

全部为**自洽断言**，不读取任何上游静态成品：

- 结构：必需表、无 DSIG、UPM 1000、head.fontRevision/lowestRecPPEM/flags、字形数 ≤ 64511、
  `head.yMin/yMax` 裁到 hhea（Android `includeFontPadding` 行高一致）。
- 垂直度量：hhea 967/-205/0、typo 967/-205/0、win 967/205、USE_TYPO_METRICS、
  `sxHeight=543`、`sCapHeight=727`（证明 1.0245 光学缩放生效）。
- 命名与 OS/2：nameID 1/2/4/5/6/16/17、nameID 0/3/13/14、achVendID、fsType=0、usWeightClass、
  usMaxContext、ulUnicodeRange bit57、码页 bit31、xAvgCharWidth；
  nameID 25 等于家族 PostScript 前缀，且 nameID 1/4/6/16/25 不出现去空格的连写驼峰。
- 码位：cmap 恰好 46290 项、无私用区、UVS 存在；特性烘焙按 `spec.latin.bake_features` 断言——
  `ss05` 已烘焙（U+0049 指向 ss05 目标字形）、`ss03` 未启用（U+006C 保持原版 l）。
  默认开启特性（`default_on_features`）：`ss11` 的 lookup 必须并入 `ccmp`。
- `OS/2.usWeightClass` 按规范字重类断言（与公开轴坐标解耦）；fvar 轴区间 = `public_limit`（150/330/700），
  命名实例坐标 = 字重表 `base_value`。
- 变分：fvar 仅 wght 且区间等于 variant.public_limit、avar 锚点、6 个命名实例、
  MVAR/HVAR、gvar 覆盖率、kern/mark/chws/tnum/vert 特性存在。
- 排版行为（HarfBuzz）：calt 冒号仅在数字之间替换且上移 102、箭头连字、
  tnum 全等宽 / 默认比例、AV 字偶距、chws 压缩相邻标点、全角标点 1000 步进。

二进制门禁（`checks/binary.py`）：

- `check_ots`：OTS 消毒；
- `scan_freetype_pedantic`：FreeType 严格模式全字形 × 字号扫描（`fast` 39 字号 / `full` 120 字号），
  要求 0 执行中止。

## 发布

`release.yml` 在推送到 `main`、推送 tag `v*` 或手动触发时执行：

1. 2 个 VF（base 家族 × 正/斜，矩阵作业）；
2. `sergio check --scope vf --ft-mode fast --ots --write-gate`；
3. `sergio package --woff2-jobs 2` 由已通过门禁的 VF 自动重新编译 WOFF2，生成 1 个确定性 VF ZIP（含 TTF + WOFF2）、1 个小米 MTZ 主题包、2 个独立 `.woff2` 附件、`SHA256SUMS.txt`、`release-manifest.json` 与 `RELEASE_NOTES.md`；
4. 自动打 tag `v<version>` 并 `gh release create` 上传全部产物（ZIP、MTZ、WOFF2、清单文件；已存在的 Release 则 `gh release upload --clobber` 覆盖更新）。

已发布的 Release 不再改写描述：重复运行只刷新上传的附件。新版本的 Release 描述按提交历史自动生成，统一为纯英文格式：自上一个 tag 以来的每个提交生成一行 `- <description>.`（去掉 conventional commit 前缀，跳过版本号提交），随后是 `---` 与指向 README 下载章节的中英文链接。首个版本写 `- Initial release.`；上游 pin 自动同步写 `- Keep up with upstream updates.`。若发布 tag 已存在，则以该 tag 的提交作为区间终点，后续 push 不会影响已发布版本的描述。

### WOFF2 网页字体

`sergio build woff2`（以及 `sergio package` 自动执行）用 fontTools + Brotli 把 `variable/*.ttf` 压缩为 `webfonts/*.woff2`：

- 文件名沿用 VF 主名（`Sergio-Sans-SC[wght].woff2`、`Sergio-Sans-SC-Italic[wght].woff2`）；
- 压缩后核对 WOFF2 头部与表目录与源 TTF 一致（签名、长度、sfnt flavor、表数量与表标签；WOFF2 编码会丢弃 `DSIG`）；
- 每次 Release 都由已通过检查的 VF 重新编译 WOFF2，打进 VF ZIP 并作为独立附件发布，记录在 `release-manifest.json` 的 `assets` 与 `SHA256SUMS.txt` 中。

### 小米 MTZ 主题包

`sergio mtz`（或 `sergio package`）由正体 VF 生成 `Sergio-Sans-SC-MTZ-<version>.mtz`：

- 成员：`description.xml`、`fonts/Roboto-Regular.ttf`、`preview/preview_fonts_0.jpg`、`preview/preview_fonts_small_0.jpg`
  （HyperOS 主题管理器缺少 preview 会导入失败；预览图复用仓库资产 `sergio/assets/xiaomi_mtz/`，不每次重生成）；
- `description.xml` 的 `<fontWeight>` 恰好 10 个值（`spec.xiaomi.font_weight_table`，MiSans 同域 150–700）；
  系统 `FontSettings.checkFontVarWeight()` 只在长度恰为 10 时采用主题自带表；
- 打包后由 `verify_mtz()` 只读核验（成员精确、字重表合法、内嵌字体与当前 VF 一致）。

单字重静态（unhinted / hinted）不在发布范围内；如需，用 `sergio build static` / `sergio build hint`
在本地构建。打包门禁要求检查标记启用 OTS 且 `ft_mode` 为 `fast` 或 `full`。

`upstream-watch.yml` 每日比对三个上游源的远端状态；一旦变化就递增 `spec.toml` 的
`version`（`previous_version` 记录上一版）并触发 `release.yml`。

## 版本号

`version` 形如 `MAJOR.MINOR.PATCH`，`head.revision` 写为 `MAJOR.MM` + `PP`（例：`1.2.3` → `1.0203`）。
