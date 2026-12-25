"""自建 calt：数字之间的冒号自动垂直居中。"""
from __future__ import annotations

import copy

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

from ..spec import Spec
from .base import _single_sub_mapping, _unicode_cmap_tables


def _coverage(font: TTFont, glyphs: set[str]) -> ot.Coverage:
    order = {name: i for i, name in enumerate(font.getGlyphOrder())}
    cov = ot.Coverage()
    cov.glyphs = sorted(glyphs, key=lambda g: order[g])
    return cov


def _clone_raised_glyph(font: TTFont, src_name: str, dst_name: str, rise: int) -> None:
    """复制字形并整体上移 rise（gvar 增量保持不变，从而在所有字重上同步上移）。"""
    glyf = font["glyf"]
    src = glyf[src_name]
    src.expand(glyf)
    glyph = copy.deepcopy(src)
    if glyph.isComposite():
        # 复合字形：直接上移各组件偏移，gvar 组件增量保持不变
        for comp in glyph.components:
            comp.y = comp.y + rise
    else:
        glyph.coordinates = type(glyph.coordinates)(
            [(x, y + rise) for x, y in glyph.coordinates]
        )
    glyph.recalcBounds(glyf)
    glyf.glyphs[dst_name] = glyph
    font["hmtx"].metrics[dst_name] = copy.deepcopy(font["hmtx"].metrics[src_name])
    if "vmtx" in font:
        font["vmtx"].metrics[dst_name] = copy.deepcopy(font["vmtx"].metrics.get(src_name, (1000, 0)))
    if "gvar" in font:
        font["gvar"].variations[dst_name] = copy.deepcopy(font["gvar"].variations.get(src_name, []))
    if "VORG" in font and src_name in font["VORG"].VOriginRecords:
        font["VORG"].VOriginRecords[dst_name] = copy.deepcopy(font["VORG"].VOriginRecords[src_name])
    order = list(font.getGlyphOrder())
    order.append(dst_name)
    font.setGlyphOrder(order)
    if "maxp" in font:
        font["maxp"].numGlyphs = len(order)


def _digit_glyphs(font: TTFont, spec: Spec) -> set[str]:
    cmap = font.getBestCmap() or {}
    digits = {cmap[cp] for cp in range(0x30, 0x3A) if cp in cmap}
    for tag in (str(t) for t in spec.calt.get("digit_features", [])):
        mapping = _single_sub_mapping(font, tag)
        digits |= {mapping[g] for g in list(digits) if g in mapping}
    return digits


def _append_lookup(font: TTFont, lookup: ot.Lookup) -> int:
    gsub = font["GSUB"].table
    gsub.LookupList.Lookup.append(lookup)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    return len(gsub.LookupList.Lookup) - 1


def add_colon_calt(font: TTFont, spec: Spec) -> dict[str, int]:
    """新增 <prefix>colon.calt 字形并以 ChainContextSubst(Format 3) 挂到 calt 特性。"""
    prefix = spec.latin_prefix()
    source_glyph = f"{prefix}{spec.calt['source_glyph']}"
    target_glyph = f"{source_glyph}.{spec.calt['glyph_suffix']}"
    rise = int(spec.calt["rise"])
    if source_glyph not in font["glyf"].glyphs:
        raise ValueError(f"缺少冒号字形 {source_glyph}")
    if "GSUB" not in font or not font["GSUB"].table.LookupList:
        raise ValueError("缺少 GSUB，无法挂载 calt")

    _clone_raised_glyph(font, source_glyph, target_glyph, rise)

    single = ot.Lookup()
    single.LookupType = 1
    single.LookupFlag = 0
    sub = ot.SingleSubst()
    sub.mapping = {source_glyph: target_glyph}
    single.SubTable = [sub]
    single.SubTableCount = 1
    single_idx = _append_lookup(font, single)

    digits = _digit_glyphs(font, spec)
    chain = ot.Lookup()
    chain.LookupType = 6
    chain.LookupFlag = 0
    st = ot.ChainContextSubst()
    st.Format = 3
    st.BacktrackCoverage = [_coverage(font, digits)]
    st.BacktrackGlyphCount = 1
    st.InputCoverage = [_coverage(font, {source_glyph})]
    st.InputGlyphCount = 1
    st.LookAheadCoverage = [_coverage(font, digits)]
    st.LookAheadGlyphCount = 1
    record = ot.SubstLookupRecord()
    record.SequenceIndex = 0
    record.LookupListIndex = single_idx
    st.SubstLookupRecord = [record]
    st.SubstCount = 1
    chain.SubTable = [st]
    chain.SubTableCount = 1
    chain_idx = _append_lookup(font, chain)

    attached = 0
    for rec in font["GSUB"].table.FeatureList.FeatureRecord:
        if rec.FeatureTag != str(spec.calt["feature"]):
            continue
        if chain_idx in rec.Feature.LookupListIndex:
            continue
        rec.Feature.LookupListIndex = [*rec.Feature.LookupListIndex, chain_idx]
        rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)
        attached += 1
    if attached == 0:
        raise ValueError("GSUB 中不存在 calt 特性记录，无法挂载冒号居中规则")
    return {
        "calt_colon_glyph": 1,
        "calt_digit_glyphs": len(digits),
        "calt_feature_records": attached,
    }
