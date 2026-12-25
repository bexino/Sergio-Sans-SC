"""上游巡检：比对三个固定来源的远端版本/摘要，必要时改写 spec.toml 的 pin 并递增版本号。

退出码：0 = 无变化或已成功改写 spec.toml；2 = 无变化；3 = 有变化但改写失败。
实际约定：把结果写到 $GITHUB_OUTPUT（changed=true/false）供工作流判定。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
import urllib.request
from pathlib import Path

SPEC = Path("sergio/spec.toml")


def gh_api(path: str) -> dict:
    out = subprocess.run(
        ["gh", "api", path], capture_output=True, text=True, check=True
    ).stdout
    return json.loads(out)


def download_sha256(url: str, timeout: float = 600.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "sergio-watch"})
    digest = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        while chunk := resp.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    raw = tomllib.loads(SPEC.read_text(encoding="utf-8"))
    sources = raw["sources"]
    archives = sources["archives"]
    changes: list[str] = []
    new_tags = dict(sources)

    # 1) Geist：比对最新 release tag，必要时重算资源 URL 与摘要
    geist_latest = gh_api("repos/vercel/geist-font/releases/latest")["tag_name"]
    if geist_latest != sources["geist_tag"]:
        changes.append(f"geist {sources['geist_tag']} -> {geist_latest}")
        new_tags["geist_tag"] = geist_latest
        assets = gh_api(f"repos/vercel/geist-font/releases/tags/{geist_latest}")["assets"]
        asset = next(a for a in assets if a["name"].startswith("geist-font-") and a["name"].endswith(".zip"))
        url = asset["browser_download_url"]
        sha = download_sha256(url)
        archives["geist"] = {"filename": asset["name"], "url": url, "sha256": sha}

    # 2) Inter：比对最新 release tag
    inter_latest = gh_api("repos/rsms/inter/releases/latest")["tag_name"]
    if inter_latest != sources["inter_tag"]:
        changes.append(f"inter {sources['inter_tag']} -> {inter_latest}")
        new_tags["inter_tag"] = inter_latest
        assets = gh_api(f"repos/rsms/inter/releases/tags/{inter_latest}")["assets"]
        asset = next(a for a in assets if a["name"].lower().startswith("inter-") and a["name"].endswith(".zip"))
        url = asset["browser_download_url"]
        sha = download_sha256(url)
        archives["inter"] = {"filename": asset["name"], "url": url, "sha256": sha}

    # 3) Source Han Sans：release 分支的 TTF 可变字体（内容可就地更新，按摘要判定）
    shs = archives["source_han_sc"]
    actual = download_sha256(shs["url"])
    if actual != shs["sha256"]:
        changes.append(f"source_han_sc sha256 {shs['sha256'][:12]} -> {actual[:12]}")
        archives["source_han_sc"] = {"filename": shs["filename"], "url": shs["url"], "sha256": actual}
        latest = gh_api("repos/adobe-fonts/source-han-sans/releases/latest")["tag_name"]
        new_tags["source_han_tag"] = latest

    out_path = Path(os.environ.get("GITHUB_OUTPUT", "watch-output.txt"))
    summary = " | ".join(changes) if changes else "无变化"
    with out_path.open("a", encoding="utf-8") as fh:
        fh.write(f"changed={'true' if changes else 'false'}\n")
        fh.write(f"summary={summary}\n")
    print(summary)

    if not changes:
        return 0

    # 改写 spec.toml：tags / archives / version
    text = SPEC.read_text(encoding="utf-8")
    for key in ("geist_tag", "inter_tag", "source_han_tag"):
        if key in new_tags:
            text = re.sub(rf'(?m)^{key} = "[^"]+"$', f'{key} = "{new_tags[key]}"', text, count=1)
    for name in ("geist", "inter", "source_han_sc"):
        pin = archives[name]
        text = re.sub(
            rf'(\[sources\.archives\.{name}\]\n(?:.*\n)*?)filename = "[^"]*"\nurl = "[^"]*"\nsha256 = "[0-9a-f]+"',
            lambda m, pin=pin: f'{m.group(1)}filename = "{pin["filename"]}"\nurl = "{pin["url"]}"\nsha256 = "{pin["sha256"]}"',
            text,
            count=1,
        )
    version = re.search(r'(?m)^version = "([^"]+)"$', text).group(1)
    major, minor, patch = (int(x) for x in version.split("."))
    new_version = f"{major}.{minor}.{patch + 1}"
    text = re.sub(r'(?m)^version = "[^"]+"$', f'version = "{new_version}"', text, count=1)
    text = re.sub(r'(?m)^previous_version = "[^"]+"$', f'previous_version = "{version}"', text, count=1)
    SPEC.write_text(text, encoding="utf-8")
    print(f"版本 {version} -> {new_version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
