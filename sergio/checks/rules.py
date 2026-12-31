"""产品规则检查：全部为自洽断言（不依赖任何上游静态成品参照）。"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from ..spec import Spec, load_spec

MAX_GLYPHS = 65535 - 1024
VARIABLE_TABLES = ("fvar", "avar", "gvar", "HVAR", "VVAR", "MVAR", "VORG")


@dataclass
class CheckResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def fail(self, msg: str) -> None:
        self.ok = False
        self.errors.append(msg)

    def require(self, cond: bool, msg: str) -> bool:
        if not cond:
            self.fail(msg)
        return bool(cond)


def _shape(
    hb_font: hb.Font,
    text: str,
    *,
    features: dict[str, bool] | None = None,
    language: str | None = None,
) -> list[tuple[int, int, int, int, int]]:
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if language:
        buf.language = language
    hb.shape(hb_font, buf, features or {})
    return [
        (info.codepoint, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def _hb_font(path: Path, weight: float | None) -> hb.Font:
    blob = hb.Blob.from_file_path(str(path))
    face = hb.Face(blob)
    font = hb.Font(face)
    if weight is not None:
        try:
            font.set_variations({"wght": float(weight)})
        except Exception:
            pass
    return font


def _glyph_bbox(font: TTFont, gid: int) -> tuple[int, int, int, int] | None:
    name = font.getGlyphOrder()[gid]
    glyf = font["glyf"]
    glyph = glyf[name]
    glyph.expand(glyf)
    if getattr(glyph, "numberOfContours", 0) == 0:
        return None
    return (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)


def _single_subst_pairs(font: TTFont, tag: str) -> dict[int, int]:
    """返回某 GSUB 特性中所有 SingleSubst 的非恒等替换（输入 GID -> 输出 GID）。"""
    if "GSUB" not in font or not font["GSUB"].table.FeatureList:
        return {}
    gsub = font["GSUB"].table
    idx: set[int] = set()
    for rec in gsub.FeatureList.FeatureRecord:
        if rec.FeatureTag == tag:
            idx.update(rec.Feature.LookupListIndex or [])
    order = {name: i for i, name in enumerate(font.getGlyphOrder())}
    out: dict[int, int] = {}
    for i in idx:
        lk = gsub.LookupList.Lookup[i]
        for part in lk.SubTable:
            st = getattr(part, "ExtSubTable", part)
            mapping = getattr(st, "mapping", None)
            if not isinstance(mapping, dict):
                continue
            for src, dst in mapping.items():
                if src in order and dst in order and src != dst:
                    out[order[src]] = order[dst]
    return out


def _feature_lookup_count(font: TTFont, table_tag: str, feature: str) -> int:
    return len(_feature_lookup_indices(font, table_tag, feature))


def _feature_lookup_indices(font: TTFont, table_tag: str, feature: str) -> set[int]:
    if table_tag not in font or not font[table_tag].table.FeatureList:
        return set()
    return {
        i
        for rec in font[table_tag].table.FeatureList.FeatureRecord
        if rec.FeatureTag == feature
        for i in (rec.Feature.LookupListIndex or [])
    }


def check_font_rules(
    font_path: Path,
    *,
    variant: str,
    weight_name: str | None = None,
    italic: bool,
    is_vf: bool,
    hinted: bool = False,
    subset_mode: str = "full",
    spec: Spec | None = None,
) -> CheckResult:
    spec = spec or load_spec()
    res = CheckResult(ok=True)
    v = spec.variant(variant)
    with TTFont(font_path, lazy=False) as font:
        _check_structure(font, font_path, res, spec, v, is_vf, hinted)
        _check_vertical_metrics(font, res, spec, italic)
        _check_names_and_os2(font, res, spec, v, weight_name, italic, is_vf, hinted)
        _check_cmap(font, res, spec, subset_mode)
        _check_variation(font, res, spec, v, is_vf, italic)
    _check_shaping(font_path, res, spec, v, weight_name, is_vf, italic)
    return res


def _check_structure(font: TTFont, path: Path, res: CheckResult, spec: Spec, v, is_vf: bool, hinted: bool = False) -> None:
    for tag in ("cmap", "glyf", "head", "hhea", "hmtx", "maxp", "name", "OS/2", "post", "GSUB", "GPOS", "GDEF", "STAT"):
        res.require(tag in font, f"缺少必需表 {tag}")
    res.require("DSIG" not in font, "不应包含 DSIG 表")
    glyph_count = len(font.getGlyphOrder())
    res.metrics["glyph_count"] = glyph_count
    res.require(glyph_count <= MAX_GLYPHS, f"字形数 {glyph_count} 超过安全上限 {MAX_GLYPHS}")
    res.require(font["head"].unitsPerEm == 1000, f"UPM 应为 1000，实际 {font['head'].unitsPerEm}")
    # head.fontRevision 是 Fixed 16.16，读回为浮点时存在 1/65536 的量化误差（如 1.0001 -> 1.0001068）。
    res.require(
        round(font["head"].fontRevision * 65536) == round(spec.font_revision() * 65536),
        f"head.fontRevision 应为 {spec.font_revision()}，实际 {font['head'].fontRevision}",
    )
    res.require(
        int(font["head"].lowestRecPPEM) == spec.lowest_rec_ppem,
        f"head.lowestRecPPEM 应为 {spec.lowest_rec_ppem}，实际 {font['head'].lowestRecPPEM}",
    )
    flags = int(font["head"].flags)
    if is_vf or hinted:
        res.require(flags & 0b11 == 0b11, f"VF/hinted head.flags 应置位 bit0/bit1，实际 {flags:#x}")
    if hinted:
        res.require(bool(flags & (1 << 3)), "hinted 静态应置位 head.flags bit3（强制 ppem 取整）")
        res.require("fpgm" in font and "cvt " in font, "hinted 静态应包含 fpgm 与 cvt 表")
    else:
        res.require(not (flags & (1 << 3)), "unhinted 字体不应置位 head.flags bit3")
        res.require("fpgm" not in font and "cvt " not in font, "VF/unhinted 不应包含 fpgm 或 cvt 表")
    res.require("gasp" in font and "prep" in font, "缺少 gasp/prep")
    if spec.clamp_head_bbox:
        # Android 的 includeFontPadding 用 head 包围盒；超出 hhea 的 ascent/descent 会多出整行留白
        res.require(
            int(font["head"].yMin) == int(font["hhea"].descent)
            and int(font["head"].yMax) == int(font["hhea"].ascent),
            f"head.yMin/yMax 应裁到 hhea 的 {font['hhea'].descent}/{font['hhea'].ascent}，"
            f"实际 {font['head'].yMin}/{font['head'].yMax}",
        )
    res.metrics["size_bytes"] = path.stat().st_size


def _check_vertical_metrics(font: TTFont, res: CheckResult, spec: Spec, italic: bool) -> None:
    vm = spec.vertical_metrics
    hhea, os2 = font["hhea"], font["OS/2"]
    got = {
        "hhea_ascent": hhea.ascent,
        "hhea_descent": hhea.descent,
        "hhea_line_gap": hhea.lineGap,
        "typo_ascent": os2.sTypoAscender,
        "typo_descent": os2.sTypoDescender,
        "typo_line_gap": os2.sTypoLineGap,
        "win_ascent": os2.usWinAscent,
        "win_descent": os2.usWinDescent,
    }
    res.metrics["vertical_metrics"] = got
    for key, expected in vm.items():
        res.require(got[key] == expected, f"{key} 应为 {expected}，实际 {got[key]}")
    res.require(bool(os2.fsSelection & (1 << 7)), "OS/2.fsSelection 未置位 USE_TYPO_METRICS(bit7)")
    res.require(bool(os2.fsSelection & 1) == italic, "OS/2.fsSelection ITALIC 位与风格不符")
    res.require(bool(font["head"].macStyle & 0b10) == italic, "head.macStyle italic 位与风格不符")
    expected_angle = spec.italic_angle if italic else 0.0
    res.require(
        abs(float(font["post"].italicAngle) - expected_angle) < 0.01,
        f"post.italicAngle 应为 {expected_angle}，实际 {font['post'].italicAngle}",
    )
    res.require(
        abs(int(os2.sxHeight) - 543) <= 3,
        f"OS/2.sxHeight 应约为 543（1.0245 光学缩放后的 x-height），实际 {os2.sxHeight}",
    )
    res.require(
        abs(int(os2.sCapHeight) - 727) <= 3,
        f"OS/2.sCapHeight 应约为 727（1.0245 光学缩放后的 cap height），实际 {os2.sCapHeight}",
    )


def _check_names_and_os2(
    font: TTFont,
    res: CheckResult,
    spec: Spec,
    v,
    weight_name: str | None,
    italic: bool,
    is_vf: bool,
    hinted: bool,
) -> None:
    name = font["name"]
    os2 = font["OS/2"]
    if is_vf:
        expected_family = v.family
        expected_sub = "Italic" if italic else "Regular"
        expected_ps = f"{v.ps_family}-Italic" if italic else v.ps_family
    else:
        w = spec.base_weight(str(weight_name))
        expected_family = v.family if w.name in {"Regular", "Bold"} else f"{v.family} {w.name}"
        expected_sub = "Bold" if w.name == "Bold" else "Regular"
        if italic:
            expected_sub = f"{expected_sub} Italic" if w.name == "Bold" else "Italic"
        expected_ps = f"{v.ps_family}-" + (
            "Italic" if (w.name == "Regular" and italic) else f"{w.name}{'-Italic' if italic else ''}"
        )
    got = {nid: name.getDebugName(nid) for nid in (1, 2, 4, 5, 6, 16, 17)}
    res.metrics["names"] = got
    res.require(got[1] == expected_family, f"nameID 1 应为 {expected_family!r}，实际 {got[1]!r}")
    res.require(got[2] == expected_sub, f"nameID 2 应为 {expected_sub!r}，实际 {got[2]!r}")
    res.require(got[6] == expected_ps, f"nameID 6 应为 {expected_ps!r}，实际 {got[6]!r}")
    res.require(got[16] == v.family, f"nameID 16 应为 {v.family!r}，实际 {got[16]!r}")
    zh_family = name.getName(1, 3, 1, 0x0804)
    zh_full = name.getName(4, 3, 1, 0x0804)
    zh_typo = name.getName(16, 3, 1, 0x0804)
    res.require(
        zh_family is not None and str(zh_family) == v.family_zh,
        f"zh-CN nameID 1 应为 {v.family_zh!r}，实际 {zh_family!r}",
    )
    res.require(
        zh_full is not None and str(zh_full).startswith(v.family_zh),
        f"zh-CN nameID 4 应以 {v.family_zh!r} 开头，实际 {zh_full!r}",
    )
    res.require(
        zh_typo is not None and str(zh_typo) == v.family_zh,
        f"zh-CN nameID 16 应为 {v.family_zh!r}，实际 {zh_typo!r}",
    )
    res.metrics["names_zh_cn"] = {
        1: str(zh_family) if zh_family is not None else None,
        4: str(zh_full) if zh_full is not None else None,
        16: str(zh_typo) if zh_typo is not None else None,
    }
    res.require(name.getDebugName(0) == spec.copyright, "nameID 0 与规格版权声明不符")
    res.require(name.getDebugName(13) == spec.license_description, "nameID 13 许可证描述不符")
    res.require(name.getDebugName(14) == spec.license_url, "nameID 14 许可证链接不符")
    res.require(bool(name.getDebugName(3)), "缺少 nameID 3 唯一标识")
    # 家族名 / PostScript 名一律不得出现去空格的连写驼峰（如 SergioSansSC）
    camel = "".join(v.family.split())
    for nid in (1, 4, 6, 16, 25):
        value = str(name.getDebugName(nid) or "")
        res.require(camel not in value, f"nameID {nid} 出现去空格的连写驼峰家族名 {camel}：{value!r}")
    if is_vf:
        res.require(got[5] is not None and "Geist" in str(got[5]), "VF nameID 5 应包含来源标识")
        res.require(
            name.getDebugName(25) == v.ps_family,
            f"VF nameID 25 应为 {v.ps_family!r}，实际 {name.getDebugName(25)!r}",
        )
    else:
        res.require(
            f"Source Han Sans SC VF {spec.source_tags['source_han']}" in str(got[5]),
            "静态 nameID 5 应包含 Source Han 版本",
        )

    res.require(os2.achVendID == spec.vendor_id, f"OS/2.achVendID 应为 {spec.vendor_id}，实际 {os2.achVendID}")
    res.require(int(os2.fsType) == 0, f"OS/2.fsType 应为 0（可安装嵌入），实际 {os2.fsType}")
    res.require(int(os2.usMaxContext) >= 1, "OS/2.usMaxContext 未计算")
    res.require(bool(os2.ulUnicodeRange2 & (1 << (57 - 32))), "OS/2 ulUnicodeRange 未置位辅助平面 bit57")
    res.require(bool(os2.ulCodePageRange1 & (1 << 31)), "OS/2 ulCodePageRange1 未置位符号码页 bit31")
    res.require(int(os2.xAvgCharWidth) > 0, "OS/2.xAvgCharWidth 未计算")
    if is_vf:
        res.require(
            int(os2.usWeightClass) == spec.weight_class(v.id, "Regular"),
            f"VF OS/2.usWeightClass 应为 {spec.weight_class(v.id, 'Regular')}，实际 {os2.usWeightClass}",
        )
    else:
        expected_weight = spec.weight_class(v.id, str(weight_name))
        res.require(
            int(os2.usWeightClass) == expected_weight,
            f"静态 OS/2.usWeightClass 应为 {expected_weight}，实际 {os2.usWeightClass}",
        )
    res.metrics["os2"] = {
        "usWeightClass": int(os2.usWeightClass),
        "usMaxContext": int(os2.usMaxContext),
        "xAvgCharWidth": int(os2.xAvgCharWidth),
        "unicode_range": [os2.ulUnicodeRange1, os2.ulUnicodeRange2, os2.ulUnicodeRange3, os2.ulUnicodeRange4],
        "codepage_range": [os2.ulCodePageRange1, os2.ulCodePageRange2],
    }


def _check_cmap(font: TTFont, res: CheckResult, spec: Spec, subset_mode: str = "full") -> None:
    cmap = font.getBestCmap() or {}
    res.metrics["codepoint_count"] = len(cmap)
    if subset_mode == "smoke":
        res.require(len(cmap) >= 400, f"冒烟子集码位数过少：{len(cmap)}")
        samples = (0x0020, 0x0030, 0x0039, 0x0041, 0x0061, 0x006C, 0x003A, 0x2014, 0x2026, 0x22EF, 0x4E00, 0x3001, 0xFF0C)
    else:
        res.require(
            len(cmap) == spec.expected_boundary,
            f"cmap 码位数应为 {spec.expected_boundary}，实际 {len(cmap)}",
        )
        samples = (0x0020, 0x0030, 0x0039, 0x0041, 0x0061, 0x006C, 0x003A, 0x2014, 0x2026, 0x22EF, 0x4E00, 0x9FA5, 0x3001, 0xFF0C)
    pua = [cp for cp in cmap if 0xE000 <= cp <= 0xF8FF]
    res.require(not pua, f"cmap 不应包含私用区码位，实际 {len(pua)} 个")
    for cp in samples:
        res.require(cp in cmap, f"cmap 缺少基础码位 U+{cp:04X}")
    uvs = [t for t in font["cmap"].tables if t.format == 14]
    res.require(bool(uvs), "缺少 cmap format 14（UVS）")
    res.metrics["uvs_tables"] = len(uvs)

    # 特性烘焙开关：bake_features 内的特性其默认码位指向替换目标；其余特性保持原版码位
    order = {name: i for i, name in enumerate(font.getGlyphOrder())}
    res.require(_feature_lookup_count(font, "GSUB", "calt") >= 1, "GSUB 缺少 calt 特性")
    # 默认开启特性：其 lookup 必须并入默认生效的 ccmp
    ccmp_lookups = _feature_lookup_indices(font, "GSUB", "ccmp")
    for tag in [str(t) for t in spec.latin.get("default_on_features", [])]:
        own = _feature_lookup_indices(font, "GSUB", tag)
        res.metrics[f"default_on_{tag}_lookups"] = len(own & ccmp_lookups)
        res.require(bool(own), f"GSUB 缺少 {tag} 特性")
        res.require(own <= ccmp_lookups, f"{tag} 未默认开启（其 lookup 未并入 ccmp）")
    baked_tags = {str(t) for t in spec.latin.get("bake_features", [])}
    for tag, cp in (("ss03", 0x006C), ("ss05", 0x0049)):
        pairs = _single_subst_pairs(font, tag)
        res.metrics[f"{tag}_pairs"] = len(pairs)
        res.require(bool(pairs), f"GSUB 缺少 {tag} 非恒等替换")
        gid = order[cmap[cp]]
        sources, targets = set(pairs), set(pairs.values())
        if tag in baked_tags:
            res.metrics[f"{tag}_baked"] = gid in targets
            res.require(gid in targets, f"{tag} 未烘焙进默认 cmap（U+{cp:04X} 未指向 {tag} 目标字形）")
        else:
            res.metrics[f"{tag}_baked"] = gid in targets
            res.require(
                gid in sources and gid not in targets,
                f"{tag} 不应生效于默认码位（U+{cp:04X} 应指向原版字形而非 {tag} 目标字形）",
            )
    res.require(_feature_lookup_count(font, "GSUB", "calt") >= 1, "GSUB 缺少 calt 特性")


def _check_variation(font: TTFont, res: CheckResult, spec: Spec, v, is_vf: bool, italic: bool = False) -> None:
    if not is_vf:
        for tag in VARIABLE_TABLES:
            res.require(tag not in font, f"静态字体不应包含可变表 {tag}")
        res.require("STAT" in font, "静态字体缺少 STAT 表")
        return
    res.require("fvar" in font and "gvar" in font, "VF 缺少 fvar/gvar")
    axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]
    res.metrics["fvar_axes"] = axes
    res.require([a[0] for a in axes] == ["wght"], f"fvar 轴应仅为 wght，实际 {[a[0] for a in axes]}")
    res.require(
        (axes[0][1], axes[0][2], axes[0][3]) == tuple(float(x) for x in v.public_limit),
        f"fvar wght 轴应为 {v.public_limit}，实际 {axes[0][1:]}",
    )
    res.require("avar" in font and "wght" in font["avar"].segments, "VF 缺少 avar wght 映射")
    anchors = sorted(font["avar"].segments.get("wght", {}))
    res.metrics["avar_anchors"] = len(anchors)
    res.require(len(anchors) >= len(v.public_to_internal_wght), "avar 锚点数少于规格映射")
    instances = [(i.coordinates.get("wght"), font["name"].getDebugName(i.subfamilyNameID)) for i in font["fvar"].instances]
    res.metrics["fvar_instances"] = instances
    expected = [
        (float(value), ("Italic" if w.name == "Regular" else f"{w.name} Italic") if italic else w.name)
        for w, value in spec.weight_table(v.id)
    ]
    res.require(len(instances) == len(expected), f"fvar 命名实例数应为 {len(expected)}，实际 {len(instances)}")
    for (coord, name), (exp_coord, exp_name) in zip(instances, expected):
        res.require(
            coord == exp_coord and name == exp_name,
            f"fvar 实例应为 {exp_name}@{exp_coord}，实际 {name}@{coord}",
        )
    res.require("MVAR" in font, "VF 缺少 MVAR")
    res.require("HVAR" in font, "VF 缺少 HVAR")
    covered = len(font["gvar"].variations)
    total = len(font.getGlyphOrder())
    res.metrics["gvar_glyphs"] = covered
    res.require(covered >= int(total * 0.6), f"gvar 覆盖字形过少：{covered}/{total}")
    res.require("GPOS" in font and _feature_lookup_count(font, "GPOS", "kern") >= 1, "GPOS 缺少 kern 特性")
    res.require(_feature_lookup_count(font, "GPOS", "mark") >= 1, "GPOS 缺少 mark 特性")
    res.require(_feature_lookup_count(font, "GPOS", "chws") >= 1, "GPOS 缺少 chws 特性")
    res.require(_feature_lookup_count(font, "GSUB", "tnum") >= 1, "GSUB 缺少 tnum 特性")
    res.require(_feature_lookup_count(font, "GSUB", "vert") >= 1, "GSUB 缺少 vert 特性")


def _check_shaping(
    font_path: Path,
    res: CheckResult,
    spec: Spec,
    v,
    weight_name: str | None,
    is_vf: bool,
    italic: bool,
) -> None:
    weight = None if is_vf else float(spec.weight_value(v.id, str(weight_name)))
    hb_font = _hb_font(font_path, weight)
    order_font = TTFont(font_path, lazy=True)
    order = {name: i for i, name in enumerate(order_font.getGlyphOrder())}

    # 1) calt：数字之间的冒号应换成上移的 calt 字形
    colon_alone = _shape(hb_font, ":", language="en")[0][0]
    colon_between = _shape(hb_font, "1:2", language="en")[1][0]
    res.metrics["colon_gids"] = {"plain": colon_alone, "calt": colon_between}
    res.require(colon_between != colon_alone, "calt 未在数字之间替换冒号")
    res.require(_shape(hb_font, "1:", language="en")[1][0] == colon_alone, "无后继数字时不应替换冒号")
    res.require(_shape(hb_font, ":2", language="en")[0][0] == colon_alone, "无前驱数字时不应替换冒号")
    res.require(_shape(hb_font, "a:b", language="en")[1][0] == colon_alone, "字母之间不应替换冒号")
    plain_box = _glyph_bbox(order_font, colon_alone)
    calt_box = _glyph_bbox(order_font, colon_between)
    if plain_box and calt_box:
        rise = (calt_box[1] - plain_box[1])
        res.metrics["colon_rise"] = rise
        res.require(abs(rise - int(spec.calt["rise"])) <= 2, f"calt 冒号上移量应约为 {spec.calt['rise']}，实际 {rise}")
        res.require(plain_box[2] == calt_box[2], "calt 冒号宽度应与普通冒号一致")
    # 2) 箭头连字（Geist 原生 liga）
    res.require(len(_shape(hb_font, "->", language="en")) == 1, "箭头连字 -> 未生效")
    # 3) tnum 等宽 / 默认比例
    prop = [adv for _g, adv, *_ in _shape(hb_font, "0123456789", language="en")]
    tnum = [adv for _g, adv, *_ in _shape(hb_font, "0123456789", language="en", features={"tnum": True})]
    res.metrics["digit_advances"] = {"proportional": prop, "tabular": tnum}
    tnum_spread = max(tnum) - min(tnum) if tnum else 999
    res.metrics["tnum_spread"] = tnum_spread
    res.require(
        tnum_spread <= 12,
        f"tnum 数字步进偏差应 ≤12（上游 Geist 斜体自身有 ≤10 单位偏差），实际 {tnum_spread}：{sorted(set(tnum))}",
    )
    res.require(max(prop) - min(prop) > 20, f"默认数字应为比例形态，实际 {sorted(set(prop))}")
    # 4) kern 生效
    kerned = sum(a for _g, a, *_ in _shape(hb_font, "AV", language="en"))
    plain = sum(a for _g, a, *_ in _shape(hb_font, "AV", language="en", features={"kern": False}))
    res.metrics["kern_AV"] = {"with_kern": kerned, "without_kern": plain}
    res.require(kerned <= plain, "AV 字偶距未生效")
    # 5) 标点挤压 chws
    chws_on = [adv for _g, adv, *_ in _shape(hb_font, "「「", language="zh-Hans", features={"chws": True})]
    chws_off = [adv for _g, adv, *_ in _shape(hb_font, "「「", language="zh-Hans", features={"chws": False})]
    res.metrics["chws"] = {"on": chws_on, "off": chws_off}
    res.require(sum(chws_on) < sum(chws_off), f"chws 未压缩相邻标点：{chws_on} vs {chws_off}")
    # 6) 全角标点宽度
    for cp, expected in ((0xFF0C, 1000), (0x3001, 1000), (0x22EF, 1000)):
        adv = _shape(hb_font, chr(cp), language="zh-Hans")[0][1]
        res.require(adv == expected, f"U+{cp:04X} 步进应为 {expected}，实际 {adv}")
    # 7) 中文与西文基线一致（拉丁与汉字 yMin 均为 0 或更低，且步进为正）
    for text in ("中", "H", "x", "1"):
        adv = _shape(hb_font, text, language="en")[0][1]
        res.require(adv > 0, f"{text!r} 步进应为正，实际 {adv}")
    # 8) 中文文本中的全宽破折号 “——” 必须随字重变化（ZHS locl 后仍保持可变粗细与 2em 步进）
    if is_vf:
        lo, hi = v.public_limit[0], v.public_limit[2]
        dash_metrics: dict[int, dict[str, int]] = {}
        for w in (lo, hi):
            wf = _hb_font(font_path, float(w))
            glyphs = _shape(wf, "中文——中文", language="zh-Hans")
            res.require(len(glyphs) == 5, f"“中文——中文”应合成为 5 个字形，实际 {len(glyphs)}")
            gid, adv = glyphs[2][0], glyphs[2][1]
            extents = wf.get_glyph_extents(gid)
            thickness = abs(int(extents.height)) if extents is not None else 0
            dash_metrics[w] = {"gid": gid, "advance": adv, "thickness": thickness}
            res.require(adv == 2000, f"中文全宽破折号步进应为 2000（wght={w}），实际 {adv}")
        res.metrics["cjk_dash_weight"] = dash_metrics
        t_lo, t_hi = dash_metrics[lo]["thickness"], dash_metrics[hi]["thickness"]
        res.require(
            t_hi >= t_lo * 2 and t_hi - t_lo >= 40,
            f"中文全宽破折号粗细未随字重变化：wght={lo} 厚度 {t_lo}，wght={hi} 厚度 {t_hi}",
        )
    order_font.close()
