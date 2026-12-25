"""小米 MTZ 可变字体主题包：description.xml + fonts/<theme entry>（确定性 ZIP）。

HyperOS 只在 `/data/system/theme/fonts/MI_Theme_VF.ttf` 存在时启用可变主题字体路径，
且主题自带字重表必须恰好 10 个值才会被 `FontSettings.checkFontVarWeight()` 采用，
故 description.xml 的 <fontWeight> 直接取 spec 的 [xiaomi].font_weight_table。
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
from typing import Any
import zipfile

from .package import ZIP_EXTERNAL_ATTR, ZIP_TIMESTAMP, atomic_replace_path, sha256_file
from .spec import Spec, load_spec

DESCRIPTION_MEMBER = "description.xml"
# 预览图资产（取自既有可用 MTZ；HyperOS 主题管理器缺少 preview 会导入失败）
ASSET_DIR = Path(__file__).with_name("assets") / "xiaomi_mtz"
PREVIEW_MEMBERS: tuple[tuple[str, str], ...] = (
    ("preview/preview_fonts_0.jpg", "preview_fonts_0.jpg"),
    ("preview/preview_fonts_small_0.jpg", "preview_fonts_small_0.jpg"),
)


def preview_assets() -> list[tuple[str, bytes]]:
    """返回 (成员路径, 字节) 列表；缺失预览图资产直接报错，避免产出无法导入的 MTZ。"""
    out: list[tuple[str, bytes]] = []
    for member, filename in PREVIEW_MEMBERS:
        path = ASSET_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(f"缺少 MTZ 预览图资产：{path}")
        out.append((member, path.read_bytes()))
    return out


def xiaomi_weight_table(spec: Spec) -> list[int]:
    table = [int(v) for v in spec.xiaomi["font_weight_table"]]
    if len(table) != 10:
        raise ValueError(f"Xiaomi 字重表必须恰好 10 个值（系统 checkFontVarWeight 才采用主题表），实际 {len(table)}")
    if table != sorted(table) or len(set(table)) != len(table):
        raise ValueError(f"Xiaomi 字重表必须严格递增：{table}")
    limit = spec.variant("base").public_limit
    if (table[0], table[-1]) != (limit[0], limit[2]):
        raise ValueError(f"Xiaomi 字重表端点 {table[0]}/{table[-1]} 必须等于公开轴 {limit[0]}/{limit[2]}")
    return table


def theme_font_entry(spec: Spec) -> str:
    return str(spec.xiaomi.get("theme_font_entry") or "Roboto-Regular.ttf")


def render_description_xml(spec: Spec) -> str:
    table = xiaomi_weight_table(spec)
    title = str(spec.xiaomi.get("title") or spec.family("base"))
    description = str(spec.xiaomi.get("description") or f"{title} 可变字体")
    weight_text = ",".join(str(v) for v in table)
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
        "<theme>\n"
        "<version><![CDATA[1.00]]></version>\n"
        "<uiVersion>10</uiVersion>\n"
        f"<author><![CDATA[{title}]]></author>\n"
        f"<designer><![CDATA[{title}]]></designer>\n"
        f"<title><![CDATA[{title}]]></title>\n"
        f"<description><![CDATA[{description}]]></description>\n"
        f"<fontWeight>{weight_text}</fontWeight>\n"
        "<authors>\n"
        f'<author locale="zh_CN"><![CDATA[{title}]]></author>\n'
        "</authors>\n"
        "<designers>\n"
        f'<designer locale="zh_CN"><![CDATA[{title}]]></designer>\n'
        "</designers>\n"
        "<titles>\n"
        f'<title locale="zh_CN"><![CDATA[{title}]]></title>\n'
        "</titles>\n"
        "<descriptions>\n"
        f'<description locale="zh_CN"><![CDATA[{description}]]></description>\n'
        "</descriptions>\n"
        "</theme>\n"
    )


def mtz_filename(spec: Spec, variant: str = "base") -> str:
    return f"{spec.variant(variant).file_prefix}-MTZ-{spec.version}.mtz"


def build_mtz(
    font_root: Path,
    out_path: Path,
    spec: Spec | None = None,
    variant: str = "base",
) -> dict[str, Any]:
    """由正体 VF 生成 MTZ：description.xml + fonts/<entry> + preview 预览图，内容确定性。"""
    spec = spec or load_spec()
    vf = font_root.resolve() / "variable" / spec.variable_filename(variant, False)
    if not vf.is_file():
        raise FileNotFoundError(f"缺少正体 VF：{vf}")
    xml = render_description_xml(spec).encode("utf-8")
    font_bytes = vf.read_bytes()
    entry = theme_font_entry(spec)
    previews = preview_assets()
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_name(out_path.name + ".writing")
    members: list[dict[str, Any]] = []
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        payloads = [(DESCRIPTION_MEMBER, xml), (f"fonts/{entry}", font_bytes), *previews]
        for name, payload in payloads:
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.create_system = 3
            info.external_attr = ZIP_EXTERNAL_ATTR
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, payload)
            members.append({"name": name, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    atomic_replace_path(tmp, out_path)
    return {
        "filename": out_path.name,
        "size": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
        "member_count": len(members),
        "members": members,
    }


def verify_mtz(mtz_path: Path, spec: Spec | None = None, font_root: Path | None = None) -> dict[str, Any]:
    """只读核验 MTZ：成员精确、description.xml 字重表合法、内嵌字体与源 VF 一致。"""
    spec = spec or load_spec()
    mtz_path = mtz_path.resolve()
    entry = theme_font_entry(spec)
    expected_members = [DESCRIPTION_MEMBER, f"fonts/{entry}"] + [member for member, _ in PREVIEW_MEMBERS]
    with zipfile.ZipFile(mtz_path, "r") as zf:
        names = zf.namelist()
        if names != expected_members:
            raise ValueError(f"MTZ 成员不符：期望 {expected_members}，实际 {names}")
        xml = zf.read(DESCRIPTION_MEMBER).decode("utf-8")
        found = re.search(r"<fontWeight>([^<]+)</fontWeight>", xml)
        if not found:
            raise ValueError("MTZ description.xml 缺少 <fontWeight>")
        values = [int(v) for v in found.group(1).split(",")]
        if values != xiaomi_weight_table(spec):
            raise ValueError(f"MTZ 字重表与 spec 不符：{values}")
        font_bytes = zf.read(f"fonts/{entry}")
    if font_root is not None:
        vf = font_root.resolve() / "variable" / spec.variable_filename("base", False)
        if vf.is_file() and hashlib.sha256(vf.read_bytes()).hexdigest() != hashlib.sha256(font_bytes).hexdigest():
            raise ValueError("MTZ 内嵌字体与当前构建的正体 VF 不一致")
    return {"verified_mtz": mtz_path.name, "font_weight_table": values, "font_bytes": len(font_bytes)}
