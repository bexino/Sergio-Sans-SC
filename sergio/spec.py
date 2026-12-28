"""从 spec.toml 加载只读规格数据并提供纯函数派生查询。"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
import tomllib
from typing import Any


SPEC_PATH = Path(__file__).with_name("spec.toml")

# 字重上限：Source Han 与 Geist 的 wght 轴上限均为 900
MAX_WEIGHT = 900


@dataclass(frozen=True)
class WeightSpec:
    """字重表条目：base_value 为公开 wght 轴坐标，weight_class 为 OS/2.usWeightClass。"""
    name: str
    base_value: int
    weight_class: int
    flags: int
    hcfg: str


@dataclass(frozen=True)
class VariantSpec:
    id: str
    order: int
    family: str
    family_zh: str
    ps_family: str
    file_prefix: str
    public_limit: tuple[int, int, int]
    public_to_internal_wght: dict[int, int]

    def weight_value(self, base_value: int) -> int:
        return min(base_value, MAX_WEIGHT)


@dataclass(frozen=True)
class ArchivePin:
    key: str
    filename: str
    url: str
    sha256: str


@dataclass(frozen=True)
class DifferenceSpec:
    id: str
    kind: str
    title: str
    basis: str


@dataclass(frozen=True)
class Spec:
    version: str
    previous_version: str
    vendor_id: str
    head_modified_timestamp: int
    italic_angle: float
    copyright: str
    license_description: str
    license_url: str
    source_only_legal_name_ids: frozenset[int]
    smart_dropout_prep: bytes
    gasp_range_all: int
    lowest_rec_ppem: int

    source_han_limit: tuple[int, int]
    clamp_head_bbox: bool
    vertical_metrics: dict[str, int]

    weights: tuple[WeightSpec, ...]
    variants: dict[str, VariantSpec]
    variant_order: tuple[str, ...]
    underline_thickness: dict[int, int]
    underline_position: dict[int, int]

    latin: dict[str, Any]
    fallback: dict[str, Any]
    calt: dict[str, Any]

    dash_cmap_codepoints: frozenset[int]
    dash_locl_codepoints: frozenset[int]
    ellipsis_codepoint: int
    cjk_ellipsis_codepoint: int
    source_han_forced_codepoints: frozenset[int]
    cjk_locl_languages: tuple[str, ...]
    ui_autohint_options: tuple[str, ...]
    ui_autohint_unscaled: frozenset[int]
    sanitizer_pwid: dict[int, str]
    expected_boundary: int
    expected_source_han: int
    expected_latin: int
    expected_fallback: int

    features: dict[str, frozenset[str]]
    archives: dict[str, ArchivePin]
    node_version: str
    node_sha256: dict[str, str]
    ots_version: str
    ots_sha256: dict[str, str]
    source_tags: dict[str, str]
    differences: tuple[DifferenceSpec, ...]
    xiaomi: dict[str, Any]

    # ---- 派生查询 ----

    def opentype_version(self) -> str:
        return opentype_version(self.version)

    def font_revision(self) -> float:
        return float(self.opentype_version())

    def variant(self, key: str) -> VariantSpec:
        if key not in self.variants:
            raise ValueError(f"未知 variant {key!r}，可选：{', '.join(self.variant_order)}")
        return self.variants[key]

    def base_weight(self, name: str) -> WeightSpec:
        for item in self.weights:
            if item.name.lower() == name.lower():
                return item
        valid = ", ".join(item.name for item in self.weights)
        raise ValueError(f"未知字重 {name!r}，可选：{valid}")

    def weight_value(self, variant: str, name: str) -> int:
        return self.variant(variant).weight_value(self.base_weight(name).base_value)

    def weight_class(self, variant: str, name: str) -> int:
        """OS/2.usWeightClass（规范字重类，与公开轴坐标解耦）。"""
        return self.base_weight(name).weight_class

    def weight_table(self, variant: str) -> list[tuple[WeightSpec, int]]:
        """按基础字重顺序返回 (字重规格, 该 variant 下的公开字重值)。"""
        v = self.variant(variant)
        return [(item, v.weight_value(item.base_value)) for item in self.weights]

    def weight_by_value(self, variant: str, value: int) -> WeightSpec:
        for item, w in self.weight_table(variant):
            if w == value:
                return item
        raise ValueError(f"variant {variant} 没有公开字重 {value}")

    def _interpolate(self, table: dict[int, int], value: int) -> int:
        points = sorted(table)
        if value <= points[0]:
            return table[points[0]]
        if value >= points[-1]:
            return table[points[-1]]
        for lo, hi in zip(points, points[1:]):
            if lo <= value <= hi:
                if value == lo:
                    return table[lo]
                if value == hi:
                    return table[hi]
                ratio = (value - lo) / (hi - lo)
                return round(table[lo] + (table[hi] - table[lo]) * ratio)
        raise ValueError(value)

    def underline(self, variant: str, name: str) -> tuple[int, int]:
        """返回 (下划线粗细, 下划线位置)，随字重线性插值。"""
        value = self.weight_value(variant, name)
        return (
            self._interpolate(self.underline_thickness, value),
            self._interpolate(self.underline_position, value),
        )

    def family(self, variant: str) -> str:
        return self.variant(variant).family

    def ps_family(self, variant: str) -> str:
        return self.variant(variant).ps_family

    def variable_filename(self, variant: str, italic: bool) -> str:
        prefix = self.variant(variant).file_prefix
        return f"{prefix}-Italic[wght].ttf" if italic else f"{prefix}[wght].ttf"

    def woff2_filename(self, variant: str, italic: bool) -> str:
        """WOFF2 网页字体文件名：与 VF 同名，仅扩展名改为 .woff2。"""
        return self.variable_filename(variant, italic).removesuffix(".ttf") + ".woff2"

    def static_filename(self, variant: str, weight_name: str, italic: bool) -> str:
        prefix = self.variant(variant).file_prefix
        w = self.base_weight(weight_name).name
        if italic:
            style = "Italic" if w == "Regular" else f"{w}Italic"
        else:
            style = w
        return f"{prefix}-{style}.ttf"

    def static_dirname(self, variant: str, hinted: bool, version: str | None = None) -> str:
        prefix = self.variant(variant).file_prefix
        kind = "TTF" if hinted else "TTF-Unhinted"
        return f"{prefix}-{kind}-{version or self.version}"

    def static_dir(self, root: Path, variant: str, hinted: bool, version: str | None = None) -> Path:
        return root / "static" / self.static_dirname(variant, hinted=hinted, version=version)

    def latin_prefix(self) -> str:
        return str(self.latin["prefix"])

    def fallback_prefix(self) -> str:
        return str(self.fallback["prefix"])

    def latin_wght_map(self) -> dict[float, float]:
        """公开 wght 轴坐标 -> Geist 内部字重（锚点表，供拉丁层 avar 与精确曲线重映射使用）。"""
        raw = self.latin.get("wght_map", {})
        return {float(k): float(v) for k, v in sorted(raw.items(), key=lambda kv: float(kv[0]))}


def opentype_version(version: str) -> str:
    """将 1.2.3 转为 OpenType head.fontRevision 字符串 1.0203。"""
    parts = version.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"版本号 {version!r} 必须为 MAJOR.MINOR.PATCH")
    major, minor, patch = (int(p) for p in parts)
    if not (0 <= minor <= 99 and 0 <= patch <= 99):
        raise ValueError(f"版本号 {version!r} 的 MINOR/PATCH 必须在 0-99 之间")
    return f"{major}.{minor:02d}{patch:02d}"


def parse_utc_timestamp(iso_text: str) -> int:
    dt = datetime.fromisoformat(iso_text.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


@lru_cache(maxsize=4)
def load_spec(path: Path = SPEC_PATH) -> Spec:
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    proj = raw["project"]
    axes = raw["axes"]
    cps = raw["codepoints"]
    feats = raw["features"]
    srcs = raw["sources"]

    weights = tuple(
        WeightSpec(
            name=item["name"],
            base_value=int(item["base_value"]),
            weight_class=int(item.get("weight_class", item["base_value"])),
            flags=int(item["flags"]),
            hcfg=str(item["hcfg"]),
        )
        for item in raw["weights"]
    )

    variants: dict[str, VariantSpec] = {}
    for key, item in raw["variants"].items():
        variants[key] = VariantSpec(
            id=key,
            order=int(item["order"]),
            family=str(item["family"]),
            family_zh=str(item.get("family_zh") or item["family"]),
            ps_family=str(item["ps_family"]),
            file_prefix=str(item["file_prefix"]),
            public_limit=tuple(int(x) for x in item["public_limit"]),
            public_to_internal_wght={int(k): int(v) for k, v in item["public_to_internal_wght"].items()},
        )
    variant_order = tuple(sorted(variants, key=lambda k: variants[k].order))

    archives = {
        key: ArchivePin(
            key=key,
            filename=item["filename"],
            url=item["url"],
            sha256=item["sha256"].lower(),
        )
        for key, item in srcs["archives"].items()
    }

    differences = tuple(
        DifferenceSpec(id=item["id"], kind=item["kind"], title=item["title"], basis=item["basis"])
        for item in raw["differences"]
    )

    return Spec(
        version=proj["version"],
        previous_version=proj["previous_version"],
        vendor_id=proj["vendor_id"],
        head_modified_timestamp=parse_utc_timestamp(proj["head_modified_utc"]),
        italic_angle=float(proj["italic_angle"]),
        copyright=proj["copyright"],
        license_description=proj["license_description"],
        license_url=proj["license_url"],
        source_only_legal_name_ids=frozenset(int(x) for x in proj["source_only_legal_name_ids"]),
        smart_dropout_prep=bytes.fromhex(proj["smart_dropout_prep_hex"]),
        gasp_range_all=int(proj["gasp_range_all"]),
        lowest_rec_ppem=int(proj["lowest_rec_ppem"]),
        source_han_limit=tuple(int(x) for x in axes["source_han_limit"]),
        clamp_head_bbox=bool(raw.get("head_bbox", {}).get("clamp_y_to_hhea", False)),
        vertical_metrics={k: int(v) for k, v in raw["vertical_metrics"].items()},
        weights=weights,
        variants=variants,
        variant_order=variant_order,
        underline_thickness={int(k): int(v) for k, v in raw["underline"]["thickness"].items()},
        underline_position={int(k): int(v) for k, v in raw["underline"]["position"].items()},
        latin=dict(raw["latin"]),
        fallback=dict(raw["fallback"]),
        calt=dict(raw["calt"]),
        dash_cmap_codepoints=frozenset(int(x) for x in cps["dash_cmap"]),
        dash_locl_codepoints=frozenset(int(x) for x in cps["dash_locl"]),
        ellipsis_codepoint=int(cps["ellipsis"]),
        cjk_ellipsis_codepoint=int(cps["cjk_ellipsis"]),
        source_han_forced_codepoints=frozenset(int(x) for x in cps["source_han_forced"]),
        cjk_locl_languages=tuple(str(x) for x in cps["cjk_locl_languages"]),
        ui_autohint_options=tuple(str(x) for x in cps["ui_autohint_options"]),
        ui_autohint_unscaled=frozenset(int(x) for x in cps["ui_autohint_unscaled"]),
        sanitizer_pwid={int(k, 0): str(v) for k, v in cps["sanitizer_pwid"].items()},
        expected_boundary=int(cps["expected_boundary"]),
        expected_source_han=int(cps["expected_source_han"]),
        expected_latin=int(cps["expected_latin"]),
        expected_fallback=int(cps["expected_fallback"]),
        features={k: frozenset(str(x) for x in v) for k, v in feats.items()},
        archives=archives,
        node_version=srcs["node_version"],
        node_sha256={k: v.lower() for k, v in srcs["node_sha256"].items()},
        ots_version=srcs["ots_version"],
        ots_sha256={k: v.lower() for k, v in srcs["ots_sha256"].items()},
        source_tags={
            "source_han": srcs["source_han_tag"],
            "geist": srcs["geist_tag"],
            "inter": srcs["inter_tag"],
        },
        differences=differences,
        xiaomi=dict(raw.get("xiaomi", {})),
    )


# ---- 码位分类纯函数（沿用 Sarasa 边界语义）----

def is_ideograph(c: int) -> bool:
    return (
        0x2E80 <= c <= 0x2FFF
        or 0x3192 <= c <= 0x319F
        or 0x31C0 <= c <= 0x31EF
        or 0x3400 <= c <= 0x4DBF
        or 0x4E00 <= c <= 0x9FFF
        or 0xF900 <= c <= 0xFA6F
        or 0x20000 <= c <= 0x3FFFF
    )


def is_western(c: int) -> bool:
    return (c < 0x2000 and c != 0x00B7) or (0x2070 <= c <= 0x218F)


def is_korean(c: int) -> bool:
    return (
        0x1100 <= c <= 0x11FF
        or 0xAC00 <= c <= 0xD7AF
        or 0x3130 <= c <= 0x318F
        or 0x3200 <= c <= 0x321E
        or 0xFFA1 <= c <= 0xFFDC
        or 0x3260 <= c <= 0x327F
        or 0xA960 <= c <= 0xA97F
        or 0xD7B0 <= c <= 0xD7FF
    )


def is_kana(c: int) -> bool:
    return (
        0x3040 <= c <= 0x30FF
        or 0x31F0 <= c <= 0x31FF
        or 0xFF65 <= c <= 0xFF9F
        or 0x1B000 <= c <= 0x1B16F
    )


def is_enclosed_alphanumerics(c: int) -> bool:
    return 0x20DD <= c <= 0x20DE or 0x2460 <= c <= 0x24FF or 0x2776 <= c <= 0x2788


def is_pua(c: int) -> bool:
    return 0xE000 <= c <= 0xF8FF


def is_fe_misc(c: int) -> bool:
    return (
        0x3003 <= c <= 0x3007
        or 0x3012 <= c <= 0x3013
        or 0x3020 <= c <= 0x33FF
        or 0x1AFF0 <= c <= 0x1B12F
        or 0x1F000 <= c <= 0x1F2FF
    )


def is_locale_dependent_fwid_punct(c: int) -> bool:
    return c in {
        0xFF01, 0xFF08, 0xFF09, 0xFF0C, 0xFF0E, 0xFF1A,
        0xFF1B, 0xFF3B, 0xFF3D, 0xFF5B, 0xFF5D, 0xFF1F,
    }


def is_ws(c: int) -> bool:
    return (
        (((0x2000 <= c <= 0x200F) or (0x20A0 <= c < 0x3000)) and not (0x2E3A <= c <= 0x2E3B))
        or (0xFF01 <= c <= 0xFF5E and not is_locale_dependent_fwid_punct(c))
    )


def source_han_overrides_latin(c: int, forced: frozenset[int] = frozenset({0x22EF})) -> bool:
    """该码位是否应由 Source Han 承担（中文语义优先于西文层）。"""
    return (
        c in forced
        or is_ideograph(c)
        or is_korean(c)
        or is_enclosed_alphanumerics(c)
        or is_pua(c)
        or (not is_western(c) and not is_ws(c) and not is_fe_misc(c))
    )


def use_latin_codepoint(c: int, forced: frozenset[int] = frozenset({0x22EF})) -> bool:
    """该码位是否应由西文层（Geist / Inter 兜底）承担。"""
    return not source_han_overrides_latin(c, forced)


def assign_codepoint_sources(
    boundary: set[int],
    source_han: set[int],
    latin: set[int],
    fallback: set[int],
    forced: frozenset[int] = frozenset({0x22EF}),
) -> dict[int, str]:
    """决定每个码位的来源：shs / latin / fallback。

    顺序：思源承担中文语义 -> Geist 覆盖 -> 西文语义的 Inter 兜底 -> 思源兜住其余
    -> Inter 兜住剩余。任何码位都必须有来源。
    """
    out: dict[int, str] = {}
    for cp in sorted(boundary):
        if cp in source_han and not use_latin_codepoint(cp, forced):
            out[cp] = "shs"
        elif cp in latin:
            out[cp] = "latin"
        elif cp in fallback and use_latin_codepoint(cp, forced):
            out[cp] = "fallback"
        elif cp in source_han:
            out[cp] = "shs"
        elif cp in fallback:
            out[cp] = "fallback"
        else:
            raise ValueError(f"码位 U+{cp:04X} 没有任何来源")
    return out


def codepoint_category(c: int) -> str:
    """报告使用的粗粒度码位分类。"""
    if 0x30 <= c <= 0x39:
        return "digit"
    if c in {0x2014, 0x2015, 0x2025, 0x2026, 0x22EF, 0x2E3A, 0x2E3B, 0xFE31}:
        return "dash_ellipsis"
    if is_ideograph(c):
        return "ideograph"
    if is_korean(c):
        return "hangul"
    if is_kana(c):
        return "kana"
    if is_western(c):
        return "western"
    return "symbol_punct"
