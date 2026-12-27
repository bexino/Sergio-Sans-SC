"""VF（及静态共用）的命名、fvar 实例、STAT、OS/2、行高度量、光栅控制与确定性 head 元数据。"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from fontTools.misc.fixedTools import otRound
from fontTools.misc.timeTools import epoch_diff
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.ttLib.tables.ttProgram import Program

from ..env import head_modified_timestamp
from ..spec import Spec, VariantSpec, load_spec

LOCALIZED_FAMILY_NAME_IDS = frozenset({1, 2, 4, 16, 17})
ZH_CN_LANG_ID = 0x0804


def set_name_record(font: TTFont, name_id: int, value: str) -> None:
    name_table = font["name"]
    existing = [r for r in name_table.names if r.nameID == name_id]
    if existing:
        for rec in existing:
            name_table.setName(value, name_id, rec.platformID, rec.platEncID, rec.langID)
    else:
        name_table.setName(value, name_id, 3, 1, 0x0409)


def remove_mac_name_records(font: TTFont) -> dict[str, int]:
    if "name" not in font:
        return {"mac_name_records_removed": 0}
    before = len(font["name"].names)
    font["name"].names = [r for r in font["name"].names if r.platformID != 1]
    return {"mac_name_records_removed": before - len(font["name"].names)}


def update_project_legal_names(font: TTFont, spec: Spec) -> None:
    set_name_record(font, 0, spec.copyright)
    set_name_record(font, 13, spec.license_description)
    set_name_record(font, 14, spec.license_url)
    font["name"].names = [
        r for r in font["name"].names if r.nameID not in spec.source_only_legal_name_ids
    ]


def drop_foreign_family_names(font: TTFont, spec: Spec) -> dict[str, int]:
    before = len(font["name"].names)
    font["name"].names = [
        r
        for r in font["name"].names
        if r.nameID not in LOCALIZED_FAMILY_NAME_IDS
        or r.platformID != 3
        or r.langID in (0x0409, ZH_CN_LANG_ID)
    ]
    return {"foreign_family_names_removed": before - len(font["name"].names)}


def set_zh_cn_family_names(font: TTFont, variant: VariantSpec, italic: bool) -> None:
    """写入 zh-CN 本地化家族名（nameID 1/4/16），英文记录保持不变。"""
    name_table = font["name"]
    family_zh = variant.family_zh
    full_zh = f"{family_zh} Italic" if italic else family_zh
    for nid, val in ((1, family_zh), (4, full_zh), (16, family_zh)):
        name_table.setName(val, nid, 3, 1, ZH_CN_LANG_ID)


def _instance_names(variant: VariantSpec, weight_name: str, italic: bool) -> tuple[str, str]:
    """返回 (子族名, PostScript 名)。"""
    ps_family = variant.ps_family
    if weight_name == "Regular":
        return ("Italic" if italic else "Regular"), (f"{ps_family}-Italic" if italic else ps_family)
    suffix = "Italic" if italic else ""
    return f"{weight_name}{' Italic' if italic else ''}", f"{ps_family}-{weight_name}{suffix}"


def update_fvar_instances(font: TTFont, variant: VariantSpec, italic: bool, spec: Spec) -> None:
    name_table = font["name"]
    instances: list[NamedInstance] = []
    for w, value in spec.weight_table(variant.id):
        sub, ps = _instance_names(variant, w.name, italic)
        existing = next(
            (
                item
                for item in font["fvar"].instances
                if item.coordinates == {"wght": float(value)}
                and item.flags == 0
                and name_table.getDebugName(item.subfamilyNameID) == sub
                and name_table.getDebugName(item.postscriptNameID) == ps
            ),
            None,
        )
        if existing is not None:
            instances.append(existing)
            continue
        inst = NamedInstance()
        inst.coordinates = {"wght": float(value)}
        inst.flags = 0
        inst.subfamilyNameID = name_table.addName(sub, platforms=((3, 1, 0x0409),))
        inst.postscriptNameID = name_table.addName(ps, platforms=((3, 1, 0x0409),))
        instances.append(inst)
    font["fvar"].instances = instances


def update_vf_names(font: TTFont, variant: VariantSpec, italic: bool, spec: Spec | None = None) -> dict[str, Any]:
    spec = spec or load_spec()
    sub = "Italic" if italic else "Regular"
    family = variant.family
    ps_family = variant.ps_family
    full = f"{family} Italic" if italic else family
    ps = f"{ps_family}-Italic" if italic else ps_family
    # 变体 PostScript 前缀：空格一律用横杠，禁止去空格的连写驼峰（如 SergioSansSC）
    var_ps_prefix = "-".join(part for part in ps_family.replace("-", " ").split() if part)
    ver_str = (
        f"Version {spec.opentype_version()}; project {spec.version}; "
        f"Source Han Sans SC VF {spec.source_tags['source_han']} + Geist {spec.source_tags['geist']} "
        f"+ Inter {spec.source_tags['inter']}"
    )

    for nid, val in (
        (1, family),
        (2, sub),
        (4, full),
        (5, ver_str),
        (6, ps),
        (16, family),
        (17, sub),
        (25, var_ps_prefix),
    ):
        set_name_record(font, nid, val)
    font["name"].setName(f"{ps};{spec.version}", 3, 3, 1, 0x0409)
    update_project_legal_names(font, spec)
    if "fvar" in font:
        update_fvar_instances(font, variant, italic, spec)
    removed_mac = remove_mac_name_records(font)
    removed_foreign = drop_foreign_family_names(font, spec)
    set_zh_cn_family_names(font, variant, italic)
    return {"vf_family": family, "vf_version_string": ver_str, **removed_mac, **removed_foreign}


def weight_ranges(values: list[int]) -> list[tuple[int, int]]:
    """按相邻字重中点给出 STAT 轴值区间。"""
    out: list[tuple[int, int]] = []
    for i, v in enumerate(values):
        lo = v if i == 0 else (values[i - 1] + v + 1) // 2
        hi = v if i == len(values) - 1 else (v + values[i + 1]) // 2
        out.append((lo, hi))
    return out


def rebuild_vf_stat(font: TTFont, variant: VariantSpec, italic: bool, spec: Spec | None = None) -> None:
    spec = spec or load_spec()
    table = spec.weight_table(variant.id)
    ranges = weight_ranges([value for _w, value in table])
    weight_values = [
        {
            "nominalValue": value,
            "rangeMinValue": lo,
            "rangeMaxValue": hi,
            "name": w.name,
            "flags": w.flags,
        }
        for (w, value), (lo, hi) in zip(table, ranges)
    ]
    axes = [
        {"tag": "wght", "name": "Weight", "values": weight_values},
        {
            "tag": "ital",
            "name": "Italic",
            "values": [
                {
                    "value": 1 if italic else 0,
                    "name": "Italic" if italic else "Roman",
                    **({"linkedValue": 1} if not italic else {}),
                    "flags": 0x2 if not italic else 0,
                }
            ],
        },
    ]
    buildStatTable(font, axes)
    remove_mac_name_records(font)


def apply_vertical_metrics(font: TTFont, spec: Spec) -> None:
    vm = spec.vertical_metrics
    hhea = font["hhea"]
    os2 = font["OS/2"]
    hhea.ascent = vm["hhea_ascent"]
    hhea.descent = vm["hhea_descent"]
    hhea.lineGap = vm["hhea_line_gap"]
    os2.sTypoAscender = vm["typo_ascent"]
    os2.sTypoDescender = vm["typo_descent"]
    os2.sTypoLineGap = vm["typo_line_gap"]
    os2.usWinAscent = vm["win_ascent"]
    os2.usWinDescent = vm["win_descent"]


def update_caret_slope(font: TTFont) -> None:
    hhea = font["hhea"]
    angle = float(font["post"].italicAngle)
    hhea.caretSlopeRise = 1000
    if angle:
        hhea.caretSlopeRun = otRound(math.tan(math.radians(-angle)) * hhea.caretSlopeRise)
    else:
        hhea.caretSlopeRun = 0
    hhea.caretOffset = 0


def measure_height(font: TTFont, glyph_name: str) -> int | None:
    if "glyf" not in font or glyph_name not in font["glyf"].glyphs:
        return None
    glyph = font["glyf"][glyph_name]
    glyph.expand(font["glyf"])
    y_max = getattr(glyph, "yMax", None)
    return int(y_max) if y_max else None


def update_vf_style_and_os2(
    font: TTFont,
    variant: VariantSpec,
    italic: bool,
    spec: Spec | None = None,
) -> None:
    spec = spec or load_spec()
    os2 = font["OS/2"]
    os2.version = max(int(os2.version), 4)
    os2.usWeightClass = spec.weight_class(variant.id, "Regular")
    os2.achVendID = spec.vendor_id
    os2.fsType = 0
    os2.usDefaultChar = 0
    os2.usBreakChar = 0x20
    os2.panose.bWeight = max(1, min(10, 1 + int(os2.usWeightClass) // 100))
    thickness, position = spec.underline(variant.id, "Regular")
    os2.yStrikeoutSize = thickness
    os2.yStrikeoutPosition = max(1, -position // 2)

    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS
    os2.fsSelection &= ~((1 << 0) | (1 << 5) | (1 << 6))
    font["head"].macStyle &= ~0b11
    if italic:
        font["head"].macStyle |= 0b10
        os2.fsSelection |= 1 << 0
        font["post"].italicAngle = spec.italic_angle
    else:
        os2.fsSelection |= 1 << 6
        font["post"].italicAngle = 0.0

    prefix = spec.latin_prefix()
    x_height = measure_height(font, f"{prefix}x")
    cap_height = measure_height(font, f"{prefix}H")
    if x_height:
        os2.sxHeight = x_height
    if cap_height:
        os2.sCapHeight = cap_height

    apply_vertical_metrics(font, spec)
    update_caret_slope(font)


def compute_os2_fields(font: TTFont) -> dict[str, Any]:
    """自算 OS/2 的码位区间、码页、平均字宽（不依赖任何上游成品）。"""
    os2 = font["OS/2"]
    os2.recalcUnicodeRanges(font)
    os2.recalcCodePageRanges(font)
    # 保留符号码页位（与 Sarasa 一致的 bit 31）
    os2.ulCodePageRange1 |= 1 << 31
    os2.ulCodePageRange2 = 0
    os2.recalcAvgCharWidth(font)
    return {
        "os2_unicode_range": [
            os2.ulUnicodeRange1, os2.ulUnicodeRange2, os2.ulUnicodeRange3, os2.ulUnicodeRange4,
        ],
        "os2_codepage_range": [os2.ulCodePageRange1, os2.ulCodePageRange2],
        "os2_x_avg_char_width": int(os2.xAvgCharWidth),
    }


def normalize_nonhinting_raster_metadata(font: TTFont, spec: Spec | None = None) -> dict[str, Any]:
    """为 VF 与 unhinted 静态设置 smart dropout gasp/prep、head.flags=3（清除 bit 2/3）并复位 maxp；断言无逐字形指令。"""
    spec = spec or load_spec()
    for g in font["glyf"].glyphs.values():
        g.expand(font["glyf"])
        if hasattr(g, "program") and g.program.getBytecode():
            raise ValueError("字体含有逐字形 hint，不能按 nonhinting 覆盖 prep/gasp")
    for tag in ("fpgm", "cvt "):
        if tag in font:
            del font[tag]
    font["gasp"] = newTable("gasp")
    font["gasp"].version = 1
    font["gasp"].gaspRange = {0xFFFF: spec.gasp_range_all}
    font["prep"] = newTable("prep")
    font["prep"].program = Program()
    font["prep"].program.fromBytecode(spec.smart_dropout_prep)
    # 无逐字形指令字体：置位 bit 0（基线 y=0）与 bit 1（lsb 在 x=0），清除 bit 2 与 bit 3（不强制 ppem 取整）
    font["head"].flags = (int(font["head"].flags) & ~((1 << 2) | (1 << 3))) | (1 << 0) | (1 << 1)
    maxp = font["maxp"]
    maxp.maxZones = 1
    maxp.maxTwilightPoints = 0
    maxp.maxStorage = 0
    maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = 0
    maxp.maxStackElements = 1
    maxp.maxSizeOfInstructions = 0
    return {"nonhinting_gasp_all": spec.gasp_range_all, "nonhinting_prep": spec.smart_dropout_prep.hex()}


def _referenced_name_ids(font: TTFont) -> set[int]:
    referenced: set[int] = set()
    visited: set[int] = set()

    def visit(val: Any) -> None:
        if val is None or isinstance(val, (str, bytes, int, float, bool)) or id(val) in visited:
            return
        visited.add(id(val))
        if isinstance(val, (list, tuple)):
            for item in val:
                visit(item)
            return
        fields = val if isinstance(val, dict) else getattr(val, "__dict__", {})
        for k, item in fields.items():
            if str(k).endswith("NameID") and isinstance(item, int) and 0 < item < 0xFFFF:
                referenced.add(item)
            visit(item)
        start = fields.get("FirstParamUILabelNameID", 0)
        count = fields.get("NumNamedParameters", 0)
        if count and isinstance(start, int) and isinstance(count, int) and 256 <= start:
            referenced.update(range(start, start + count))

    for tag in ("fvar", "STAT", "GSUB", "GPOS"):
        if tag in font:
            tbl = font[tag]
            if hasattr(tbl, "ensureDecompiled"):
                tbl.ensureDecompiled()
            visit(tbl)
    return referenced


def prune_unreferenced_variable_names(font: TTFont) -> dict[str, int]:
    referenced = _referenced_name_ids(font)
    removed = {r.nameID for r in font["name"].names if r.nameID >= 256 and r.nameID not in referenced}
    font["name"].names = [r for r in font["name"].names if r.nameID not in removed]
    return {"unreferenced_name_ids_removed": len(removed)}


def clamp_head_bbox_to_hhea(font: TTFont) -> dict[str, Any]:
    """把 head.yMin/yMax 裁到 hhea 的 descent/ascent。

    Skia 的 fTop/fBottom 取自 head 包围盒，Android 的 includeFontPadding 因此把包围盒
    超出 ascent/descent 的部分算成行首/行尾留白。把 head 裁到 hhea 后，行盒与小米 MiSans 一致。
    """
    head, hhea = font["head"], font["hhea"]
    before = [int(head.yMin), int(head.yMax)]
    head.yMin = int(hhea.descent)
    head.yMax = int(hhea.ascent)
    # 关闭 recalcBBoxes 后 maxp.recalc 不再代劳，这里自行保证 bit0（基线 y=0）与 bit1（lsb 在 x=0）
    head.flags = (int(head.flags) & ~0b1100) | 0b11
    return {"head_bbox_before": before, "head_bbox_after": [int(head.yMin), int(head.yMax)]}


def apply_deterministic_head(font: TTFont, spec: Spec | None = None) -> dict[str, Any]:
    """设置确定性 head.fontRevision、head.lowestRecPPEM 与 head.modified，清除 DSIG/BASE。"""
    spec = spec or load_spec()
    for tag in ("DSIG", "BASE"):
        if tag in font:
            del font[tag]
    font["head"].fontRevision = spec.font_revision()
    font["head"].lowestRecPPEM = spec.lowest_rec_ppem
    unix_ts = head_modified_timestamp(spec.head_modified_timestamp)
    font["head"].modified = unix_ts - epoch_diff
    return {"head_font_revision": spec.font_revision(), "head_modified_unix": unix_ts}
