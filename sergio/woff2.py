"""WOFF2 网页字体编译：由发布用 VF TTF 压缩生成并做只读结构核验。

WOFF2 是 VF TTF 的派生发布产物，不单独作为字体真相源：
每次 Release 打包前都会自动重新编译，保证与当前 VF 完全同步。
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import struct
import time
from typing import Any

from fontTools.ttLib import woff2

from .package import atomic_replace_path, sha256_file
from .spec import Spec

WEBFONTS_DIRNAME = "webfonts"
WOFF2_SIGNATURE = b"wOF2"


def webfonts_dir(font_root: Path) -> Path:
    return font_root / WEBFONTS_DIRNAME


def woff2_path(font_root: Path, spec: Spec, variant: str, italic: bool) -> Path:
    return webfonts_dir(font_root) / spec.woff2_filename(variant, italic)


def _read_woff2_directory(path: Path) -> dict[str, Any]:
    """只读解析 WOFF2 头部与表目录，不触发 brotli 解压。"""
    data = path.read_bytes()
    if len(data) < 48:
        raise ValueError(f"WOFF2 文件过短：{path}")
    signature, flavor, length, num_tables, reserved, total_sfnt_size = struct.unpack_from(">4sIIHHI", data, 0)
    if signature != WOFF2_SIGNATURE:
        raise ValueError(f"WOFF2 签名无效：{path}")
    if length != len(data):
        raise ValueError(f"WOFF2 头部长度 {length} 与实际文件大小 {len(data)} 不一致：{path}")
    if reserved != 0:
        raise ValueError(f"WOFF2 头部保留字段非零：{path}")
    tags: list[str] = []
    offset = 48
    entry_cls = woff2.WOFF2DirectoryEntry
    max_size = woff2.woff2DirectoryEntryMaxSize
    for _ in range(num_tables):
        if offset >= len(data):
            raise ValueError(f"WOFF2 表目录被截断：{path}")
        entry = entry_cls()
        left = entry.fromString(data[offset : offset + max_size])
        offset += max_size - len(left)
        tags.append(str(entry.tag))
    return {
        "flavor": flavor,
        "length": length,
        "num_tables": num_tables,
        "total_sfnt_size": total_sfnt_size,
        "table_tags": tags,
    }


def _read_ttf_directory(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    if len(data) < 12:
        raise ValueError(f"TTF 文件过短：{path}")
    sfnt_version, num_tables = struct.unpack_from(">IH", data, 0)
    tags: list[str] = []
    for i in range(num_tables):
        tag = data[12 + i * 16 : 16 + i * 16].decode("latin-1")
        tags.append(tag)
    return {"flavor": sfnt_version, "num_tables": num_tables, "table_tags": tags}


def verify_woff2(src_ttf: Path, woff2_file: Path) -> dict[str, Any]:
    """核验 WOFF2 头部/表目录与源 TTF 一致（只读、无解压）。"""
    if not src_ttf.is_file():
        raise FileNotFoundError(f"缺少源 VF：{src_ttf}")
    if not woff2_file.is_file():
        raise FileNotFoundError(f"缺少 WOFF2 文件：{woff2_file}")
    woff = _read_woff2_directory(woff2_file)
    ttf = _read_ttf_directory(src_ttf)
    # WOFF2 的 flavor 字段等于源 sfnt 版本（TrueType 为 0x00010000）
    if woff["flavor"] != ttf["flavor"]:
        raise ValueError(f"WOFF2 flavor 与源 TTF 不一致：{woff2_file.name}")
    # WOFF2 编码会丢弃 DSIG 表，因此源表目录需先排除 DSIG 再比对
    src_tags = sorted(t for t in ttf["table_tags"] if t != "DSIG")
    if woff["num_tables"] != len(src_tags):
        raise ValueError(f"WOFF2 表数量与源 TTF 不一致：{woff2_file.name}")
    if sorted(woff["table_tags"]) != src_tags:
        raise ValueError(f"WOFF2 表目录与源 TTF 不一致：{woff2_file.name}")
    return {
        "ok": True,
        "num_tables": woff["num_tables"],
        "size": woff2_file.stat().st_size,
        "sha256": sha256_file(woff2_file),
    }


def _compress_job(args: tuple[str, str]) -> dict[str, Any]:
    src_str, dst_str = args
    return compile_woff2(Path(src_str), Path(dst_str))


def compile_woff2(src_ttf: Path, dst_woff2: Path) -> dict[str, Any]:
    """把单个 VF TTF 压缩为确定性 WOFF2，并核验产物结构。"""
    src_ttf = src_ttf.resolve()
    dst_woff2 = dst_woff2.resolve()
    if not src_ttf.is_file():
        raise FileNotFoundError(f"缺少源 VF：{src_ttf}")
    dst_woff2.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst_woff2.with_name(dst_woff2.name + ".writing")
    t0 = time.perf_counter()
    try:
        woff2.compress(str(src_ttf), str(tmp))
        atomic_replace_path(tmp, dst_woff2)
    finally:
        if tmp.exists():
            tmp.unlink()
    verified = verify_woff2(src_ttf, dst_woff2)
    return {
        "filename": dst_woff2.name,
        "source": src_ttf.name,
        "source_size": src_ttf.stat().st_size,
        "size": verified["size"],
        "sha256": verified["sha256"],
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }


def compile_webfonts(
    font_root: Path,
    spec: Spec,
    *,
    jobs: int = 1,
    force: bool = True,
) -> list[dict[str, Any]]:
    """编译全部发布 VF 的 WOFF2 到 <font_root>/webfonts/。

    force=False 时跳过已存在且不早于源 TTF 的 WOFF2；force=True（默认）总是重新编译，
    确保 Release 自动打包时 WOFF2 与当前 VF 同步。
    """
    font_root = font_root.resolve()
    vf_dir = font_root / "variable"
    tasks: list[tuple[str, str]] = []
    for key in spec.variant_order:
        for italic in (False, True):
            src = vf_dir / spec.variable_filename(key, italic)
            if not src.is_file():
                raise FileNotFoundError(f"缺少源 VF，无法编译 WOFF2：{src}")
            dst = woff2_path(font_root, spec, key, italic)
            if not force and dst.is_file() and dst.stat().st_mtime >= src.stat().st_mtime:
                continue
            tasks.append((str(src), str(dst)))
    if not tasks:
        return []
    if jobs > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=min(jobs, len(tasks))) as pool:
            return list(pool.map(_compress_job, tasks))
    return [_compress_job(task) for task in tasks]
