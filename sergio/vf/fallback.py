"""Inter VF 兜底层：仅并入字形与 cmap，不导入任何 OpenType 特性。"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib.instancer import instantiateVariableFont

from ..spec import Spec, VariantSpec
from .latin import append_glyphs, assert_public_axis_ready
from .variations import rebase_weight_axis, remap_gvar


@dataclass
class LoadedFallback:
    font: TTFont
    source_path: Path

    def close(self) -> None:
        self.font.close()


def load_fallback(fallback_vf: Path, spec: Spec, variant: VariantSpec) -> LoadedFallback:
    """载入 Inter VF：固定 opsz、限轴到字重映射的源区间、UPM 2048 缩放到 1000（不做光学缩放），再重标公开轴。"""
    opsz = int(spec.fallback["opsz"])
    weight_map = spec.latin_wght_map()
    pub_min, pub_def, pub_max = variant.public_limit
    source_limit = (weight_map[pub_min], weight_map[pub_def], weight_map[pub_max])
    with TTFont(fallback_vf) as raw:
        font = instantiateVariableFont(
            raw,
            {"opsz": opsz, "wght": source_limit},
            inplace=False,
            optimize=True,
        )
    if [a.axisTag for a in font["fvar"].axes] != ["wght"]:
        raise ValueError("兜底层固定 opsz 后必须只剩 wght 轴")
    scale_upem(font, 1000)
    rebase_weight_axis(font, variant.public_limit, weight_map, source_limit)
    return LoadedFallback(font=font, source_path=fallback_vf)


def append_fallback_glyphs(
    base: TTFont,
    loaded: LoadedFallback,
    cmap_codepoints: set[int],
    spec: Spec,
    variant: VariantSpec,
) -> dict[str, Any]:
    assert_public_axis_ready(base, spec, variant)
    font = loaded.font
    report: dict[str, Any] = {}
    if "gvar" in font and "fvar" in font and "fvar" in base:
        report.update(remap_gvar(font, base, exact=None))
    report.update(
        append_glyphs(base, font, spec.fallback_prefix(), cmap_codepoints, adopt_source_notdef=False)
    )
    return report
