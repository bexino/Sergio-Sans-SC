"""命令行入口：env / build / check / package / bump。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Sequence

from .env import check_environment, repo_root
from .spec import SPEC_PATH, load_spec


def _parse_csv(raw: str | None, valid: Sequence[str], *, flag: str) -> list[str]:
    if raw is None:
        return list(valid)
    items = [x.strip() for x in raw.split(",") if x.strip()]
    lowered = {v.lower(): v for v in valid}
    out: list[str] = []
    for item in items:
        if item.lower() not in lowered:
            raise SystemExit(f"{flag} 的取值 {item!r} 无效，可选：{', '.join(valid)}")
        out.append(lowered[item.lower()])
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sergio", description="Sergio Sans SC 字体构建与发布工具链")
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("env", help="检查 Python 环境与锁文件一致性")
    p_env.set_defaults(func=_cmd_env)

    p_build = sub.add_parser(
        "build",
        help="构建 VF（默认）与 WOFF2；static/hint 为可选本地静态阶段，不随 Release 发布",
    )
    p_build.add_argument("stage", nargs="?", default="vf", choices=["vf", "woff2", "static", "hint", "all"])
    p_build.add_argument("--variants", default=None, help="base（默认全部）")
    p_build.add_argument("--styles", default="upright,italic", help="upright,italic")
    p_build.add_argument("--weights", default=None, help="ExtraLight,Light,Regular,SemiBold,Bold,Heavy")
    p_build.add_argument("--subset", default="full", choices=["full", "smoke"])
    p_build.add_argument("--jobs", type=int, default=2)
    p_build.add_argument("--out", default=None, help="字体输出根目录（默认 build/fonts）")
    p_build.add_argument("--work-root", default=None)
    p_build.add_argument("--hint-jobs", type=int, default=8)
    p_build.set_defaults(func=_cmd_build)

    p_check = sub.add_parser("check", help="对成品执行规则门禁")
    p_check.add_argument("--fonts-root", default=None)
    p_check.add_argument("--variants", default=None)
    p_check.add_argument("--weights", default=None)
    p_check.add_argument("--scope", default="all", choices=["vf", "static", "all"])
    p_check.add_argument("--ft-mode", default="skip", choices=["skip", "fast", "full"])
    p_check.add_argument("--subset", default="full", choices=["full", "smoke"])
    p_check.add_argument("--ots", action="store_true", help="执行 OTS 消毒校验")
    p_check.add_argument("--hint-gate", action="store_true", help="对 hinted 静态执行 hint 位移门")
    p_check.add_argument("--jobs", type=int, default=4)
    p_check.add_argument("--write-gate", action="store_true", help="检查通过后写入打包门标记") 
    p_check.add_argument("--report", default=None)
    p_check.set_defaults(func=_cmd_check)

    p_pkg = sub.add_parser("package", help="打包发布用 VF ZIP + 小米 MTZ + WOFF2（确定性）")
    p_pkg.add_argument("--fonts-root", default=None)
    p_pkg.add_argument("--dist", default=None)
    p_pkg.add_argument("--woff2-jobs", type=int, default=1, help="WOFF2 并行编译进程数")
    p_pkg.add_argument("--no-gate", action="store_true", help="跳过检查门标记校验")
    p_pkg.set_defaults(func=_cmd_package)

    p_mtz = sub.add_parser("mtz", help="生成小米 MTZ 可变字体主题包（独立发布产物）")
    p_mtz.add_argument("--fonts-root", default=None)
    p_mtz.add_argument("--out", default=None, help="输出 .mtz 路径（默认 <fonts-root>/dist/<prefix>-MTZ-<version>.mtz）")
    p_mtz.set_defaults(func=_cmd_mtz)

    p_bump = sub.add_parser("bump", help="按指定部分递增 spec 版本号")
    p_bump.add_argument("--part", default="patch", choices=["major", "minor", "patch"])
    p_bump.set_defaults(func=_cmd_bump)

    return parser


def _cmd_env(args: argparse.Namespace) -> int:
    result = check_environment()
    print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
    return 0 if result.ok else 1


def _fonts_root(args: argparse.Namespace) -> Path:
    return Path(args.out if getattr(args, "out", None) else (repo_root() / "build" / "fonts")).resolve()


def _cmd_build(args: argparse.Namespace, spec) -> int:
    from .static.hint import build_hinted_statics
    from .static.instance import build_unhinted_statics
    from .vf.build import build_vfs

    variants = _parse_csv(args.variants, spec.variant_order, flag="--variants")
    styles = _parse_csv(args.styles, ["upright", "italic"], flag="--styles")
    weight_names = [w.name for w in spec.weights]
    weights = _parse_csv(args.weights, weight_names, flag="--weights")
    out_root = _fonts_root(args)
    work_root = Path(args.work_root).resolve() if args.work_root else None

    if args.stage in ("vf", "all"):
        print(f"[build] VF: variants={variants} styles={styles} subset={args.subset}", flush=True)
        build_vfs(variants, styles, out_root, work_root=work_root, subset_mode=args.subset, jobs=args.jobs, spec=spec)
    if args.stage in ("woff2", "all"):
        from .woff2 import compile_webfonts

        print(f"[build] WOFF2: jobs={args.jobs}", flush=True)
        for rec in compile_webfonts(out_root, spec, jobs=args.jobs, force=True):
            print(f"  {rec['filename']}  {rec['source_size']} -> {rec['size']} bytes  ({rec['elapsed_sec']}s)", flush=True)
    if args.stage in ("static", "all"):
        print(f"[build] unhinted 静态: variants={variants} weights={weights}", flush=True)
        build_unhinted_statics(out_root, out_root, variants, styles, weights, jobs=args.jobs, spec=spec)
    if args.stage in ("hint", "all"):
        print(f"[build] hinted 静态: variants={variants} weights={weights}", flush=True)
        build_hinted_statics(
            out_root, out_root, variants, styles, weights,
            work_root=work_root, jobs=args.jobs, chloro_jobs=args.hint_jobs, spec=spec,
        )
    return 0


def _cmd_check(args: argparse.Namespace, spec) -> int:
    from .checks.binary import (
        check_hinted_unhinted_parity,
        check_ots,
        check_vf_static_parity,
        scan_freetype_pedantic,
    )
    from .checks.rules import CheckResult, check_font_rules
    from .sources import SourceStore

    variants = _parse_csv(args.variants, spec.variant_order, flag="--variants")
    weights = _parse_csv(args.weights, [w.name for w in spec.weights], flag="--weights")
    root = Path(args.fonts_root).resolve() if args.fonts_root else _fonts_root(args)
    report: dict[str, dict] = {}
    failures: list[str] = []

    def record(label: str, res: CheckResult) -> None:
        report[label] = {"ok": res.ok, "errors": res.errors, "metrics": res.metrics}
        if not res.ok:
            failures.append(label)
            for err in res.errors[:6]:
                print(f"  [FAIL] {label}: {err}", flush=True)

    ots_exe: Path | None = None
    if args.ots:
        store = SourceStore(Path(args.fonts_root).resolve().parent / ".build-cache" / "work" if args.fonts_root else repo_root() / ".build-cache" / "work", spec)
        ots_exe = store.ensure_ots(repo_root() / ".build-cache" / "ots")

    def run_ots(path: Path, label: str) -> None:
        if ots_exe is not None:
            record(f"{label}::ots", check_ots(path, ots_exe))
        if args.ft_mode != "skip" and path.suffix == ".ttf":
            record(f"{label}::freetype", scan_freetype_pedantic(path, mode=args.ft_mode, workers=args.jobs))

    vf_dir = root / "variable"
    for key in variants:
        if args.scope in ("vf", "all"):
            for italic in (False, True):
                path = vf_dir / spec.variable_filename(key, italic)
                if not path.is_file():
                    report[f"vf::{path.name}"] = {"ok": True, "errors": [], "metrics": {}, "skipped": "文件未构建"}
                    continue
                label = f"vf::{path.name}"
                print(f"[check] {label}", flush=True)
                record(label, check_font_rules(path, variant=key, italic=italic, is_vf=True, subset_mode=args.subset, spec=spec))
                run_ots(path, label)
        if args.scope in ("static", "all"):
            for hinted in (True, False):
                sdir = spec.static_dir(root, key, hinted=hinted)
                for w_name in weights:
                    for italic in (False, True):
                        path = sdir / spec.static_filename(key, w_name, italic)
                        if not path.is_file():
                            report[f"static::{path.name}"] = {"ok": True, "errors": [], "metrics": {}, "skipped": "文件未构建"}
                            continue
                        label = f"static::{path.name}"
                        print(f"[check] {label}", flush=True)
                        record(
                            label,
                            check_font_rules(
                                path,
                                variant=key,
                                weight_name=w_name,
                                italic=italic,
                                is_vf=False,
                                hinted=hinted,
                                subset_mode=args.subset,
                                spec=spec,
                            ),
                        )
                        run_ots(path, label)
            # hinted / unhinted 逐对一致性
            for w_name in weights:
                for italic in (False, True):
                    hinted_path = spec.static_dir(root, key, hinted=True) / spec.static_filename(key, w_name, italic)
                    unhinted_path = spec.static_dir(root, key, hinted=False) / spec.static_filename(key, w_name, italic)
                    if hinted_path.is_file() and unhinted_path.is_file():
                        record(
                            f"parity::{hinted_path.name}",
                            check_hinted_unhinted_parity(hinted_path, unhinted_path),
                        )
            # VF 与 unhinted 静态
            for w_name in weights:
                value = spec.weight_value(key, w_name)
                for italic in (False, True):
                    vf_path = vf_dir / spec.variable_filename(key, italic)
                    st_path = spec.static_dir(root, key, hinted=False) / spec.static_filename(key, w_name, italic)
                    if vf_path.is_file() and st_path.is_file():
                        record(
                            f"vf_static::{st_path.name}",
                            check_vf_static_parity(
                                vf_path, st_path, value, workers=args.jobs, check_raster=args.ft_mode != "skip"
                            ),
                        )

    if not failures and args.write_gate:
        from .package import write_check_gate

        write_check_gate(root, spec, ft_mode=args.ft_mode, skipped_ots=not args.ots)

    out = Path(args.report).resolve() if args.report else root / "check-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(
        (json.dumps({"ok": not failures, "failures": failures, "checks": report}, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    )
    print(f"[check] 结果写入 {out}；失败项 {len(failures)}", flush=True)
    return 0 if not failures else 1


def _cmd_package(args: argparse.Namespace, spec) -> int:
    from .package import package_release

    root = Path(args.fonts_root).resolve() if args.fonts_root else _fonts_root(args)
    dist = Path(args.dist).resolve() if args.dist else root / "dist"
    summary = package_release(
        root, dist, project_root=repo_root(), require_check_gate=not args.no_gate, spec=spec,
        woff2_jobs=args.woff2_jobs,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def _cmd_mtz(args: argparse.Namespace, spec) -> int:
    from .mtz import build_mtz, mtz_filename, verify_mtz

    root = Path(args.fonts_root).resolve() if args.fonts_root else _fonts_root(args)
    out = Path(args.out).resolve() if args.out else root / "dist" / mtz_filename(spec)
    record = build_mtz(root, out, spec)
    verified = verify_mtz(out, spec, font_root=root)
    print(json.dumps({"mtz": record, "verify": verified}, ensure_ascii=False, indent=2))
    return 0

def _cmd_bump(args: argparse.Namespace, spec) -> int:
    major, minor, patch = (int(x) for x in spec.version.split("."))
    if args.part == "major":
        major, minor, patch = major + 1, 0, 0
    elif args.part == "minor":
        minor, patch = minor + 1, 0
    else:
        patch += 1
    new_version = f"{major}.{minor}.{patch}"
    text = SPEC_PATH.read_text(encoding="utf-8")
    text = re.sub(r'(?m)^version = "[^"]+"$', f'version = "{new_version}"', text, count=1)
    text = re.sub(r'(?m)^previous_version = "[^"]+"$', f'previous_version = "{spec.version}"', text, count=1)
    SPEC_PATH.write_text(text, encoding="utf-8")
    print(new_version)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    spec = load_spec()
    if args.command == "env":
        return _cmd_env(args)
    return args.func(args, spec)


if __name__ == "__main__":
    sys.exit(main())
