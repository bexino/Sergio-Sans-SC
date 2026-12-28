# 构建

[![English](https://img.shields.io/badge/lang-English-0C0C0C)](building.md)

## 环境与命令

```bash
python -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.lock

python -m sergio env                              # 环境与锁文件校验
python -m sergio build --subset smoke --variants base --styles upright   # 冒烟 VF
python -m sergio build                            # 2 个发布用 VF（默认只构建 VF）
python -m sergio build woff2                      # 由 VF 编译 2 个 WOFF2（build/fonts/webfonts）
python -m sergio check --ots --ft-mode fast       # 规则 + OTS + FreeType 门禁
python -m sergio package                          # 自动编译 WOFF2 + 1 个确定性 VF ZIP + 1 个小米 MTZ 主题包
python -m sergio mtz                              # 只生成/核验小米 MTZ（build/vf/dist/*.mtz）
```

单字重静态只在需要时本地构建（不进入 Release）：

```bash
python -m sergio build static                     # 12 个 unhinted 静态
python -m sergio build hint                       # 12 个 hinted 静态（需 Node，自动装 Chlorophytum）
```

默认输出根目录为 `build/fonts`，可用 `--out` 覆盖。

## 自动化

| 工作流 | 触发 | 行为 |
| --- | --- | --- |
| `ci.yml` | push / PR | 单元测试 + SC Regular 冒烟 VF 构建 + 规则与 OTS 检查 |
| `release.yml` | push `main` / tag `v*` / 手动 | 矩阵构建 2 个 VF → 规则 + OTS + FreeType 检查 → 自动编译 WOFF2 并打包 VF ZIP、MTZ 与独立 WOFF2 → 创建 Release（含 MTZ 与 WOFF2 附件，描述取自 `RELEASE_NOTES.md`） |
| `upstream-watch.yml` | 每日定时 | 比对三个上游源摘要，变化时递增版本、提交并触发 `release.yml`（随之重新编译并发布 WOFF2） |

## 阶段

`sergio build` 的阶段：`vf`（默认）→ `woff2` → `static` → `hint`。其中 `vf` 与 `woff2` 属于发布产物，
`static` / `hint` 为可选的本地静态构建阶段，不随 Release 发布。各阶段的构建脚本均保留。

### WOFF2

`sergio build woff2` 用 fontTools + Brotli 把 `variable/*.ttf` 压缩为 `<fonts-root>/webfonts/*.woff2`（同名，仅扩展名改为 `.woff2`），
压缩后核对 WOFF2 头部与表目录与源 TTF 一致。`sergio package` 在打包前总是由已通过门禁的 VF 重新编译 WOFF2，
确保每次 Release 的 WOFF2 与当前 VF 同步；WOFF2 同时打进 VF ZIP，并作为独立 `.woff2` 附件随 Release 发布。

### VF（单一真相源）

1. `load_sources`：下载并校验三个源，计算码位边界与来源分工（思源 / Geist / Inter 兜底）。
2. `prepare_base`：Source Han SC VF 子集化、限轴到 `public_to_internal_wght` 的源区间、按该表写入公开
   wght 轴（150–330–700）与 avar 映射（按笔画标定），烘焙 pwid 标点、韩文宽度归一、斜体剪切 9.4°。
3. `merge_latin_glyphs`：Geist VF 限轴到 `latin.wght_map` 的源区间 → 以 UPM 976 声明实现 1.0245 光学缩放 →
   按 `latin.wght_map` 重标公开轴与 avar → 按 spec 烘焙预设特性（当前只烘焙 `ss05` 替代大写 I；`ss03` 保留但不启用）→
   gvar 重参数化到基底公开轴（`ExactCurve` 消除二次取整）→ 以 `geist.` 前缀并入字形并采用其 `.notdef`。
4. `merge_layout`：摘除基底宽度特性、只保留 ZHS 的 locl、摘除基底非最终 GSUB、
   导入 Geist 的 GSUB/GPOS（含 GDEF VarStore 与 MarkGlyphSets 合并）、清理不可达字形；
   随后把 `default_on_features`（当前 `ss11`）的 lookup 并入默认生效的 `ccmp`。
5. `build_calt`：新增 `geist.colon.calt`（上移 102）并以 ChainContextSubst 在数字（含 tnum）之间替换。
6. `merge_fallback_glyphs`：Inter VF（opsz=14、UPM 2048→1000）以 `fb.` 前缀并入，仅写 cmap。
7. `apply_punctuation`：破折号/省略号 ccmp·locl·vert·vrt2、竖排 3em 破折号切分、清理不可达字形。
8. `apply_fixes_and_metadata`：命名（`Sergio Sans SC` / `Sergio-Sans-SC`）、OS/2 自算、STAT、MVAR、
   竖排度量、head 确定性。
9. `apply_chws`：chws_tool 注入 `chws`/`vchw`。
10. `finalize_and_save`：收尾、HVAR 重建、head 边界重算与 `head.yMin/yMax` 裁到 hhea、原子落盘。

### 静态（可选，仅本地）

- `static`：从 VF 实例化命名字重 → 严格去重叠 → 正斜体配对（斜体 CJK 由正体斜切）→ 命名/OS/2/STAT。
- `hint`：ttfautohint（西文）+ Chlorophytum（CJK，按字重 hcfg），斜体 CJK 指令由正体映射复用。

## 缓存

`.build-cache/work/source-archives` 保存校验过的固定来源，`.build-cache/ots` 保存 OTS 工具；
`.build-cache/hint-env` 与 `.build-cache/hint-cache` 保存 Chlorophytum 环境与逐字重增量缓存，
只在本地构建 hinted 静态时才需要。
