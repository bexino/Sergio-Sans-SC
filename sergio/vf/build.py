"""VF 单真相源构建管线：显式有序阶段、前置断言、无全局状态、支持 --subset smoke 与可控并行。"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import time
from typing import Any, Callable

from fontTools.ttLib import TTFont

from ..env import repo_root
from ..sources import SourceStore
from ..spec import Spec, is_pua, load_spec, assign_codepoint_sources
from ..subset import smoke_codepoints
from .base import load_base
from .calt import add_colon_calt
from .chws import add_chws_to_file
from .fallback import LoadedFallback, append_fallback_glyphs, load_fallback
from .fixes import (
    fix_ideograph_gdef_classes,
    fix_os2_unicode_range_bit57,
    prune_unreachable_glyphs,
    recalc_os2_max_context,
)
from .latin import LoadedLatin, append_latin_glyphs, load_latin
from .layout import (
    drop_nonfinal_source_han_gsub,
    drop_width_features,
    finalize_layout,
    import_latin_layout,
    prune_locl_to_languages,
)
from .layout_utils import prune_unreferenced_lookups, remove_empty_lookups
from .metrics import (
    normalize_vertical_metrics,
    optimize_vf_gvar,
    rebuild_vf_hvar_from_gvar,
    rebuild_vf_mvar,
    recalculate_head_bounds_and_lsb,
)
from .names import (
    apply_deterministic_head,
    clamp_head_bbox_to_hhea,
    compute_os2_fields,
    normalize_nonhinting_raster_metadata,
    prune_unreferenced_variable_names,
    rebuild_vf_stat,
    remove_mac_name_records,
    update_vf_names,
    update_vf_style_and_os2,
)
from .punctuation import apply_source_han_punctuation_layout


@dataclass
class VFBuildContext:
    variant: str
    italic: bool
    subset_mode: str
    work_root: Path
    out_path: Path
    spec: Spec
    source_paths: dict[str, Path] = field(default_factory=dict)
    allowed_unicodes: set[int] = field(default_factory=set)
    assignment: dict[int, str] = field(default_factory=dict)
    loaded_latin: LoadedLatin | None = None
    loaded_fallback: LoadedFallback | None = None
    font: TTFont | None = None
    report: dict[str, Any] = field(default_factory=dict)

    def close(self) -> None:
        for attr in ("loaded_latin", "loaded_fallback", "font"):
            obj = getattr(self, attr)
            if obj is not None:
                obj.close()
                setattr(self, attr, None)


def _stage_load_sources(ctx: VFBuildContext) -> None:
    spec = ctx.spec
    variant = spec.variant(ctx.variant)
    store = SourceStore(ctx.work_root, spec)
    ctx.source_paths = store.ensure_vf_sources()

    latin_key = "latin_italic" if ctx.italic else "latin_upright"
    fallback_key = "fallback_italic" if ctx.italic else "fallback_upright"
    ctx.loaded_latin = load_latin(ctx.source_paths[latin_key], spec, variant)
    ctx.loaded_fallback = load_fallback(ctx.source_paths[fallback_key], spec, variant)

    with TTFont(ctx.source_paths["source_han"], lazy=True) as shs:
        shs_cps = set((shs.getBestCmap() or {}).keys())
    latin_cps = set((ctx.loaded_latin.font.getBestCmap() or {}).keys())
    fallback_cps = set((ctx.loaded_fallback.font.getBestCmap() or {}).keys())

    boundary = {cp for cp in (shs_cps | latin_cps | fallback_cps) if not is_pua(cp)}
    assignment = assign_codepoint_sources(
        boundary, shs_cps, latin_cps, fallback_cps, spec.source_han_forced_codepoints
    )
    if ctx.subset_mode == "smoke":
        allowed = boundary & smoke_codepoints(spec)
    else:
        allowed = boundary
    ctx.allowed_unicodes = allowed
    ctx.assignment = {cp: src for cp, src in assignment.items() if cp in allowed}

    counts = {"shs": 0, "latin": 0, "fallback": 0}
    for src in ctx.assignment.values():
        counts[src] += 1
    if ctx.subset_mode == "full":
        expected = {
            "shs": spec.expected_source_han,
            "latin": spec.expected_latin,
            "fallback": spec.expected_fallback,
        }
        if len(boundary) != spec.expected_boundary:
            raise ValueError(f"码位边界 {len(boundary)} 与规格 {spec.expected_boundary} 不符")
        if counts != expected:
            raise ValueError(f"码位分工 {counts} 与规格 {expected} 不符")
    ctx.report["sources"] = {
        "allowed_unicodes": len(allowed),
        "boundary": len(boundary),
        "assignment": counts,
        "latin_bake": ctx.loaded_latin.bake_report,
    }


def _stage_prepare_base(ctx: VFBuildContext) -> None:
    spec = ctx.spec
    variant = spec.variant(ctx.variant)
    keep = {cp for cp, src in ctx.assignment.items() if src == "shs"}
    font, rep = load_base(
        ctx.source_paths["source_han"],
        variant,
        ctx.italic,
        keep,
        spec=spec,
    )
    ctx.font = font
    ctx.report["base"] = rep


def _stage_merge_latin_glyphs(ctx: VFBuildContext) -> None:
    assert ctx.font is not None and ctx.loaded_latin is not None, "前置条件：缺少基底或拉丁层"
    codepoints = {cp for cp, src in ctx.assignment.items() if src == "latin"}
    ctx.report["latin_glyphs"] = append_latin_glyphs(
        ctx.font, ctx.loaded_latin, codepoints, ctx.spec, ctx.spec.variant(ctx.variant)
    )


def _stage_merge_layout(ctx: VFBuildContext) -> None:
    assert ctx.font is not None and ctx.loaded_latin is not None
    rep: dict[str, Any] = {}
    rep.update(drop_width_features(ctx.font, ctx.spec))
    rep.update(prune_locl_to_languages(ctx.font, ctx.spec))
    rep["source_han_nonfinal_gsub_dropped"] = drop_nonfinal_source_han_gsub(ctx.font, ctx.spec)
    rep.update(import_latin_layout(ctx.font, ctx.loaded_latin, ctx.spec, ctx.spec.variant(ctx.variant)))
    # 布局齐备后再清被摘除特性独占的 lookup 与字形（Source Han 的地区 locl 变体即 3 万余字形）
    rep["early_empty_lookups_removed"] = remove_empty_lookups(ctx.font)
    rep["early_unreferenced_lookups_removed"] = prune_unreferenced_lookups(ctx.font)
    rep.update(prune_unreachable_glyphs(ctx.font))
    ctx.report["layout"] = rep
    # 拉丁层已完全并入，提前释放内存
    ctx.loaded_latin.close()
    ctx.loaded_latin = None


def _stage_build_calt(ctx: VFBuildContext) -> None:
    assert ctx.font is not None
    ctx.report["calt"] = add_colon_calt(ctx.font, ctx.spec)


def _stage_merge_fallback_glyphs(ctx: VFBuildContext) -> None:
    assert ctx.font is not None and ctx.loaded_fallback is not None, "前置条件：缺少基底或兜底层"
    codepoints = {cp for cp, src in ctx.assignment.items() if src == "fallback"}
    ctx.report["fallback_glyphs"] = append_fallback_glyphs(
        ctx.font, ctx.loaded_fallback, codepoints, ctx.spec, ctx.spec.variant(ctx.variant)
    )
    ctx.loaded_fallback.close()
    ctx.loaded_fallback = None


def _stage_apply_punctuation(ctx: VFBuildContext) -> None:
    assert ctx.font is not None
    rep = apply_source_han_punctuation_layout(ctx.font, ctx.spec, italic=ctx.italic)
    # 先移除不可达 lookup 再清理孤立字形，防止丢弃的 jp78/fwid 等旧字形叠加拉丁层后超出 65535 GID 上限
    rep["prechws_empty_lookups_removed"] = remove_empty_lookups(ctx.font)
    rep["prechws_unreferenced_lookups_removed"] = prune_unreferenced_lookups(ctx.font)
    rep.update(prune_unreachable_glyphs(ctx.font))
    ctx.report["punctuation"] = rep


def _stage_apply_fixes_and_metadata(ctx: VFBuildContext) -> None:
    assert ctx.font is not None
    spec = ctx.spec
    variant = spec.variant(ctx.variant)
    fixes_rep: dict[str, Any] = {}
    fixes_rep.update(fix_ideograph_gdef_classes(ctx.font))
    fixes_rep.update(fix_os2_unicode_range_bit57(ctx.font))
    ctx.report["fixes"] = fixes_rep

    meta_rep: dict[str, Any] = {}
    meta_rep.update(update_vf_names(ctx.font, variant, ctx.italic, spec))
    update_vf_style_and_os2(ctx.font, variant, ctx.italic, spec)
    meta_rep.update(compute_os2_fields(ctx.font))
    rebuild_vf_stat(ctx.font, variant, ctx.italic, spec)
    meta_rep.update(normalize_vertical_metrics(ctx.font, (spec.latin_prefix(), spec.fallback_prefix())))
    meta_rep.update(rebuild_vf_mvar(ctx.font, spec, variant))
    meta_rep.update(normalize_nonhinting_raster_metadata(ctx.font, spec))
    meta_rep.update(apply_deterministic_head(ctx.font, spec))
    ctx.report["metadata"] = meta_rep


def _stage_apply_chws(ctx: VFBuildContext) -> None:
    assert ctx.font is not None
    ctx.out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = ctx.out_path.with_suffix(".prechws.ttf")
    ctx.font.save(tmp_path, reorderTables=True)
    ctx.font.close()
    ctx.font = None

    ctx.report["chws"] = add_chws_to_file(tmp_path, ctx.spec)
    ctx.font = TTFont(tmp_path, recalcTimestamp=False)
    # 载入后保留 tmp_path 至最终原子替换前删除
    ctx._tmp_prechws = tmp_path  # type: ignore[attr-defined]


def _stage_finalize_and_save(ctx: VFBuildContext) -> None:
    assert ctx.font is not None
    spec = ctx.spec
    fin: dict[str, Any] = {}
    fin.update(remove_mac_name_records(ctx.font))
    fin.update(prune_unreferenced_variable_names(ctx.font))
    fin.update(finalize_layout(ctx.font, spec))
    fin.update(fix_ideograph_gdef_classes(ctx.font))
    fin.update(prune_unreachable_glyphs(ctx.font))
    fin.update(recalculate_head_bounds_and_lsb(ctx.font))
    if spec.clamp_head_bbox:
        fin.update(clamp_head_bbox_to_hhea(ctx.font))
    fin.update(optimize_vf_gvar(ctx.font, ctx.italic))
    fin.update(rebuild_vf_hvar_from_gvar(ctx.font))
    fin.update(recalc_os2_max_context(ctx.font))
    fin.update(fix_os2_unicode_range_bit57(ctx.font))
    fin.update(compute_os2_fields(ctx.font))
    fin.update(apply_deterministic_head(ctx.font, spec))
    fin["glyph_count"] = len(ctx.font.getGlyphOrder())
    fin["codepoint_count"] = len(ctx.font.getBestCmap() or {})
    uvs_tables = [t for t in ctx.font["cmap"].tables if t.format == 14]
    fin["uvs_entries"] = sum(len(v) for t in uvs_tables for v in t.uvsDict.values())
    ctx.report["final"] = fin

    tmp_final = ctx.out_path.with_suffix(".writing.ttf")
    if spec.clamp_head_bbox:
        # 关掉 fontTools 的包围盒重算，保住 clamp 后的 head.yMin/yMax
        ctx.font.recalcBBoxes = False
    ctx.font.save(tmp_final, reorderTables=True)
    ctx.font.close()
    ctx.font = None
    os.replace(tmp_final, ctx.out_path)
    pre_tmp = getattr(ctx, "_tmp_prechws", None)
    if pre_tmp is not None and Path(pre_tmp).exists():
        Path(pre_tmp).unlink()


# 显式阶段顺序表：修改管线只需审视这一张表
VF_STAGES: tuple[tuple[str, Callable[[VFBuildContext], None]], ...] = (
    ("load_sources", _stage_load_sources),
    ("prepare_base", _stage_prepare_base),
    ("merge_latin_glyphs", _stage_merge_latin_glyphs),
    ("merge_layout", _stage_merge_layout),
    ("build_calt", _stage_build_calt),
    ("merge_fallback_glyphs", _stage_merge_fallback_glyphs),
    ("apply_punctuation", _stage_apply_punctuation),
    ("apply_fixes_and_metadata", _stage_apply_fixes_and_metadata),
    ("apply_chws", _stage_apply_chws),
    ("finalize_and_save", _stage_finalize_and_save),
)


def build_one_vf(
    variant: str,
    italic: bool,
    out_dir: Path,
    *,
    work_root: Path | None = None,
    subset_mode: str = "full",
    spec: Spec | None = None,
) -> dict[str, Any]:
    spec = spec or load_spec()
    v = spec.variant(variant)
    wroot = (work_root or (repo_root() / ".build-cache" / "work")).resolve()
    out_path = out_dir.resolve() / spec.variable_filename(v.id, italic)
    ctx = VFBuildContext(
        variant=v.id,
        italic=italic,
        subset_mode=subset_mode,
        work_root=wroot,
        out_path=out_path,
        spec=spec,
    )
    t_all = time.perf_counter()
    stage_timings: dict[str, float] = {}
    try:
        for name, fn in VF_STAGES:
            t0 = time.perf_counter()
            fn(ctx)
            dt = round(time.perf_counter() - t0, 2)
            stage_timings[name] = dt
            print(f"  [{v.id}{'-It' if italic else ''}] {name}: {dt}s", flush=True)
    finally:
        ctx.close()
    return {
        "variant": v.id,
        "italic": italic,
        "subset": subset_mode,
        "filename": out_path.name,
        "size_bytes": out_path.stat().st_size,
        "elapsed_sec": round(time.perf_counter() - t_all, 2),
        "stage_timings": stage_timings,
        **ctx.report,
    }


def _worker_build_one(args: tuple[str, bool, str, str, str]) -> dict[str, Any]:
    variant, italic, out_dir, work_root, subset_mode = args
    return build_one_vf(variant, italic, Path(out_dir), work_root=Path(work_root), subset_mode=subset_mode)


def build_vfs(
    variants: list[str],
    styles: list[str],
    out_root: Path,
    *,
    work_root: Path | None = None,
    subset_mode: str = "full",
    jobs: int = 2,
    spec: Spec | None = None,
) -> dict[str, Any]:
    """并行构建所选 variant 与正斜体的 VF，支持 Ctrl+C 干净终止。"""
    spec = spec or load_spec()
    wroot = (work_root or (repo_root() / ".build-cache" / "work")).resolve()
    vf_dir = out_root.resolve() / "variable"
    vf_dir.mkdir(parents=True, exist_ok=True)

    # 先单进程预检固定来源，避免多进程竞争解包
    store = SourceStore(wroot, spec)
    store.ensure_vf_sources()

    tasks = [
        (v, s == "italic", str(vf_dir), str(wroot), subset_mode)
        for v in variants
        for s in styles
    ]
    t0 = time.perf_counter()
    results: list[dict[str, Any]] = []
    if jobs <= 1 or len(tasks) <= 1:
        for item in tasks:
            res = _worker_build_one(item)
            results.append(res)
            print(f"[vf] {res['filename']} ({res['final']['glyph_count']} glyphs, {res['elapsed_sec']}s)", flush=True)
    else:
        pool = ProcessPoolExecutor(max_workers=min(jobs, len(tasks)))
        try:
            futures = {pool.submit(_worker_build_one, item): item for item in tasks}
            for fut in as_completed(futures):
                res = fut.result()
                results.append(res)
                print(f"[vf] {res['filename']} ({res['final']['glyph_count']} glyphs, {res['elapsed_sec']}s)", flush=True)
        except KeyboardInterrupt:
            pool.shutdown(wait=False, cancel_futures=True)
            raise
        else:
            pool.shutdown(wait=True)

    results.sort(key=lambda r: (spec.variant_order.index(r["variant"]), r["italic"]))
    summary = {
        "stage": "vf",
        "subset": subset_mode,
        "count": len(results),
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "outputs": results,
    }
    (out_root / "vf-build-report.json").write_bytes(
        (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return summary
