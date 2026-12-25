"""Geist VF 载入：限轴、1.0245 光学缩放、按 spec 烘焙预设特性（当前 ss05）、gvar 重参数化与字形并入。"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from fontTools.misc.fixedTools import otRound
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap
from fontTools.varLib.varStore import VarStoreInstancer

from ..spec import Spec, VariantSpec, load_spec
from .base import _single_sub_mapping, _unicode_cmap_tables, weight_axis
from .layout_utils import inherit_glyph_aliases
from .variations import ExactCurve, rebase_weight_axis, remap_gvar

VALUE_DEVICE_FIELDS = (
    ("XPlacement", "XPlaDevice"),
    ("YPlacement", "YPlaDevice"),
    ("XAdvance", "XAdvDevice"),
    ("YAdvance", "YAdvDevice"),
)


def prefixed(name: str, prefix: str) -> str:
    return name if name == ".notdef" else f"{prefix}{name}"


def anchor_slots(font: TTFont) -> Iterator[tuple[str, Any, Any, Any]]:
    """遍历 GPOS 中所有非空 Anchor 槽位，返回 (glyph_name, owner, field_or_index, anchor)。"""
    if "GPOS" not in font or not font["GPOS"].table.LookupList:
        return
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for outer in lookup.SubTable:
            part = getattr(outer, "ExtSubTable", outer)
            for cov_attr, arr_attr, rec_attr, field in (
                ("MarkCoverage", "MarkArray", "MarkRecord", "MarkAnchor"),
                ("Mark1Coverage", "Mark1Array", "MarkRecord", "MarkAnchor"),
                ("BaseCoverage", "BaseArray", "BaseRecord", "BaseAnchor"),
                ("Mark2Coverage", "Mark2Array", "Mark2Record", "Mark2Anchor"),
            ):
                if not hasattr(part, cov_attr):
                    continue
                for gname, rec in zip(getattr(part, cov_attr).glyphs, getattr(getattr(part, arr_attr), rec_attr)):
                    val = getattr(rec, field)
                    if isinstance(val, list):
                        for idx, anchor in enumerate(val):
                            if anchor is not None:
                                yield gname, val, idx, anchor
                    elif val is not None:
                        yield gname, rec, field, val
            if hasattr(part, "LigatureCoverage"):
                for gname, attach in zip(part.LigatureCoverage.glyphs, part.LigatureArray.LigatureAttach):
                    for comp in attach.ComponentRecord:
                        for idx, anchor in enumerate(comp.LigatureAnchor):
                            if anchor is not None:
                                yield gname, comp.LigatureAnchor, idx, anchor
            if hasattr(part, "EntryExitRecord"):
                for gname, rec in zip(part.Coverage.glyphs, part.EntryExitRecord):
                    for field in ("EntryAnchor", "ExitAnchor"):
                        anchor = getattr(rec, field)
                        if anchor is not None:
                            yield gname, rec, field, anchor


def collect_ot_variation_devices(obj: Any, seen: set[int] | None = None) -> list[Any]:
    if seen is None:
        seen = set()
    if obj is None or isinstance(obj, (str, int, float, bool, bytes)):
        return []
    oid = id(obj)
    if oid in seen:
        return []
    seen.add(oid)
    if isinstance(obj, ot.Device) and getattr(obj, "DeltaFormat", None) == 0x8000:
        return [obj]
    if isinstance(obj, dict):
        values = [*obj.keys(), *obj.values()]
    elif isinstance(obj, (list, tuple, set)):
        values = list(obj)
    elif hasattr(obj, "__dict__"):
        values = [v for k, v in vars(obj).items() if not k.startswith("_") and k not in {"reader", "font"}]
    else:
        values = []
    out: list[Any] = []
    for v in values:
        out.extend(collect_ot_variation_devices(v, seen))
    return out


def variable_value_slots(table: Any) -> list[tuple[Any, str, str]]:
    slots: list[tuple[Any, str, str]] = []
    seen: set[int] = set()

    def visit(val: Any) -> None:
        if val is None or isinstance(val, (str, int, float, bool, bytes)) or id(val) in seen:
            return
        seen.add(id(val))
        if isinstance(val, ot.ValueRecord):
            for field, dev_field in VALUE_DEVICE_FIELDS:
                dev = getattr(val, dev_field, None)
                if dev is not None and getattr(dev, "DeltaFormat", None) == 0x8000:
                    slots.append((val, field, dev_field))
            return
        if hasattr(val, "ensureDecompiled"):
            val.ensureDecompiled()
        if isinstance(val, dict):
            items = list(val.values())
        elif isinstance(val, (list, tuple)):
            items = list(val)
        elif hasattr(val, "__dict__"):
            items = [v for k, v in vars(val).items() if not k.startswith("_") and k not in {"reader", "font"}]
        else:
            items = []
        for item in items:
            visit(item)

    visit(table)
    return slots


@dataclass
class LoadedLatin:
    font: TTFont
    source_path: Path | None
    fixed_axes: dict[str, float]
    original_gpos: tuple[Any, list[Any], dict[float, float], int] | None
    original_scale: float
    unscaled_gpos_store: tuple[Any, float] | None
    anchor_fractions: dict[int, tuple[Any, float, float]]
    value_fractions: dict[tuple[int, str], tuple[Any, float]]
    bake_report: dict[str, int]
    weight_map: dict[float, float] | None = None

    def close(self) -> None:
        self.font.close()

    def __enter__(self) -> LoadedLatin:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def original_instancers(self, weights: list[float]) -> list[Any] | None:
        if self.original_gpos is None:
            return None
        store, axes, segments, _upem = self.original_gpos
        out = []
        for w in weights:
            loc = {}
            for axis in axes:
                if axis.axisTag == "wght":
                    wght = piecewiseLinearMap(w, self.weight_map) if self.weight_map else w
                    val = normalizeValue(wght, (axis.minValue, axis.defaultValue, axis.maxValue))
                    loc["wght"] = piecewiseLinearMap(val, segments) if segments else val
                else:
                    fixed = self.fixed_axes.get(axis.axisTag, axis.defaultValue)
                    loc[axis.axisTag] = normalizeValue(fixed, (axis.minValue, axis.defaultValue, axis.maxValue))
            out.append(VarStoreInstancer(store, axes, loc))
        return out

    @contextmanager
    def exact_curve(self) -> Iterator[ExactCurve | None]:
        """读取未缩放原始来源的浮点坐标，避免 1.0245 光学缩放的二次取整累积误差。"""
        if self.source_path is None:
            yield None
            return
        with TTFont(self.source_path) as orig:
            yield ExactCurve(orig, self.original_scale, self.fixed_axes, self.weight_map)


def _capture_original_gpos(font: TTFont) -> tuple[Any, list[Any], dict[float, float], int] | None:
    store = getattr(font["GDEF"].table, "VarStore", None) if "GDEF" in font and "GPOS" in font else None
    if store is None:
        return None
    seg = dict(font["avar"].segments.get("wght", {})) if "avar" in font else {}
    return copy.deepcopy(store), copy.deepcopy(font["fvar"].axes), seg, int(font["head"].unitsPerEm)


def bake_latin_features(font: TTFont, spec: Spec) -> dict[str, int]:
    """把 spec 指定的 Geist 预设特性（当前 ss05 替代大写 I）烘焙进默认 cmap，并让别名继承全部布局规则。"""
    tags = [str(t) for t in spec.latin.get("bake_features", [])]
    aliases: dict[str, set[str]] = {}
    for tag in tags:
        for src, dst in _single_sub_mapping(font, tag).items():
            if dst in font["glyf"].glyphs:
                aliases.setdefault(src, set()).add(dst)
    if not aliases:
        return {"latin_baked_glyphs": 0, "latin_baked_cmap_entries": 0}

    baked = 0
    for tbl in _unicode_cmap_tables(font):
        for cp, gname in list(tbl.cmap.items()):
            dst = aliases.get(gname)
            if dst:
                tbl.cmap[cp] = sorted(dst)[0]
                baked += 1
    # 别名继承：kern/liga/ccmp 等规则继续覆盖新字形（如 f + I 的上下文规则继续作用于烘焙后的 I.ss05）
    inherit_glyph_aliases(font, aliases)
    return {"latin_baked_glyphs": len(aliases), "latin_baked_cmap_entries": baked}


def load_latin(latin_vf: Path, spec: Spec, variant: VariantSpec) -> LoadedLatin:
    """载入 Geist VF：限轴到字重映射的源区间、按 1.0245 光学缩放、重标公开轴并烘焙预设特性。"""
    factor = float(spec.latin["optical_scale"])
    source_upem = int(spec.latin["scale_source_upem"])
    weight_map = spec.latin_wght_map()
    pub_min, pub_def, pub_max = variant.public_limit
    geist_limit = (weight_map[pub_min], weight_map[pub_def], weight_map[pub_max])
    with TTFont(latin_vf) as raw:
        original_gpos = _capture_original_gpos(raw)
        latin = instantiateVariableFont(
            raw,
            {"wght": geist_limit},
            inplace=False,
            optimize=True,
        )
    unscaled_store = (
        copy.deepcopy(latin["GDEF"].table.VarStore)
        if "GDEF" in latin and getattr(latin["GDEF"].table, "VarStore", None) is not None
        else None
    )
    scale = 1000 / latin["head"].unitsPerEm
    unscaled_anchors = [
        (anchor, anchor.XCoordinate, anchor.YCoordinate)
        for _g, _o, _f, anchor in anchor_slots(latin)
    ]
    unscaled_values = (
        [(rec, field, getattr(rec, field, 0) or 0) for rec, field, _dev in variable_value_slots(latin["GPOS"].table)]
        if "GPOS" in latin
        else []
    )
    # 以「声明 UPM = 976 → scale_upem 回 1000」实现 1000/976 = 1.024590 的整体光学缩放
    latin["head"].unitsPerEm = source_upem
    scale_upem(latin, 1000)
    actual_scale = 1000 / source_upem
    if abs(actual_scale - factor) > 1e-4:
        raise ValueError(f"光学缩放 {factor} 与 UPM 声明 {source_upem} 不一致：{actual_scale}")
    anchor_fractions = {
        id(a): (a, x * scale - a.XCoordinate, y * scale - a.YCoordinate)
        for a, x, y in unscaled_anchors
    }
    value_fractions = {
        (id(rec), field): (rec, val * scale - (getattr(rec, field, 0) or 0))
        for rec, field, val in unscaled_values
    }
    rebase_weight_axis(latin, variant.public_limit, weight_map, geist_limit)
    bake_rep = bake_latin_features(latin, spec)
    return LoadedLatin(
        font=latin,
        source_path=latin_vf,
        fixed_axes={},
        original_gpos=original_gpos,
        original_scale=actual_scale,
        unscaled_gpos_store=(unscaled_store, scale) if unscaled_store is not None else None,
        anchor_fractions=anchor_fractions,
        value_fractions=value_fractions,
        bake_report=bake_rep,
        weight_map=weight_map,
    )


def assert_public_axis_ready(base: TTFont, spec: Spec, variant: VariantSpec) -> None:
    if "fvar" not in base or "avar" not in base or "wght" not in base["avar"].segments:
        raise RuntimeError("并入拉丁层前必须先在基底字体上暴露公开 wght 轴与 avar 映射")
    axis = weight_axis(base)
    actual = (axis.minValue, axis.defaultValue, axis.maxValue)
    if actual != variant.public_limit:
        raise RuntimeError(f"基底公开轴期望 {variant.public_limit}，实际 {actual}")


def adopt_notdef(base: TTFont, source: TTFont) -> dict[str, int]:
    """采用来源（缩放后）的 .notdef，并清掉基底 .notdef 的 gvar 增量。"""
    src = source["glyf"][".notdef"]
    src.expand(source["glyf"])
    if src.isComposite():
        raise ValueError("来源 .notdef 不能是复合字形")
    glyph = copy.deepcopy(src)
    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    base["glyf"].glyphs[".notdef"] = glyph
    glyph.recalcBounds(base["glyf"])
    adv, lsb = source["hmtx"].metrics[".notdef"]
    if lsb != glyph.xMin:
        lsb = glyph.xMin
    base["hmtx"].metrics[".notdef"] = (otRound(adv), otRound(lsb))
    if "vmtx" in base:
        y_max = getattr(glyph, "yMax", 0)
        base["vmtx"].metrics[".notdef"] = (1000, otRound(880 - y_max))
    if "gvar" in base:
        base["gvar"].variations.pop(".notdef", None)
    return {"notdef_advance": otRound(adv), "notdef_contours": int(glyph.numberOfContours)}


def append_glyphs(
    base: TTFont,
    source: TTFont,
    prefix: str,
    cmap_codepoints: set[int],
    *,
    adopt_source_notdef: bool,
) -> dict[str, Any]:
    """把 source 的字形（含 gvar 与步进）以 prefix 前缀并入 base，并按给定码位写 cmap。"""
    report: dict[str, Any] = {}
    src_order = source.getGlyphOrder()
    src_set = set(src_order)
    existing = set(base.getGlyphOrder())
    rename = {name: prefixed(name, prefix) for name in src_order if name != ".notdef"}

    base_before = len(base.getGlyphOrder())
    new_order = list(base.getGlyphOrder())
    for src_name in src_order:
        if src_name == ".notdef":
            continue
        dst_name = rename[src_name]
        if dst_name in existing:
            continue
        g = copy.deepcopy(source["glyf"][src_name])
        g.expand(source["glyf"])
        if g.isComposite():
            for comp in g.components:
                if comp.glyphName in src_set:
                    comp.glyphName = rename[comp.glyphName]
        base["glyf"].glyphs[dst_name] = g
        base["hmtx"].metrics[dst_name] = copy.deepcopy(source["hmtx"].metrics.get(src_name, (0, 0)))
        if "vmtx" in base:
            base["vmtx"].metrics[dst_name] = (1000, 0)
        if "gvar" in base and "gvar" in source:
            base["gvar"].variations[dst_name] = copy.deepcopy(source["gvar"].variations.get(src_name, []))
        new_order.append(dst_name)
    base.setGlyphOrder(new_order)
    if "maxp" in base:
        base["maxp"].numGlyphs = len(new_order)

    source_cmap = source.getBestCmap() or {}
    base_cmap = base.getBestCmap() or {}
    writable = {cp for cp in cmap_codepoints if cp in source_cmap and cp not in base_cmap}
    remapped = 0
    for tbl in _unicode_cmap_tables(base):
        for cp, src_name in source_cmap.items():
            if cp > 0xFFFF and tbl.format in {0, 2, 4, 6}:
                continue
            if cp in writable and src_name in rename:
                tbl.cmap[cp] = rename[src_name]
                remapped += 1

    if adopt_source_notdef:
        report.update(adopt_notdef(base, source))
    report.update({
        "prefix": prefix,
        "base_glyphs_before": base_before,
        "appended_glyphs": len(rename),
        "remapped_cmap_entries": remapped,
        "cmap_codepoints": len(writable),
    })
    return report


def append_latin_glyphs(
    base: TTFont,
    loaded: LoadedLatin,
    cmap_codepoints: set[int],
    spec: Spec,
    variant: VariantSpec,
) -> dict[str, Any]:
    assert_public_axis_ready(base, spec, variant)
    latin = loaded.font
    report: dict[str, Any] = {}
    if "gvar" in latin and "fvar" in latin and "fvar" in base:
        with loaded.exact_curve() as exact:
            report.update(remap_gvar(latin, base, exact=exact))
    report.update(append_glyphs(base, latin, spec.latin_prefix(), cmap_codepoints, adopt_source_notdef=True))
    return report
