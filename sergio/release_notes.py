"""按统一格式生成 GitHub Release 描述。

发布说明一律使用中文，只包含描述条目与下载链接：

    - <描述>。

    ---

    [下载说明](...)

描述取自上一个发布 tag 以来的提交，去掉 `<type>:` 前缀。上游 pin 同步提交折叠为
单条固定描述，首个版本使用“首次发布。”。
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
from typing import Sequence

DOWNLOAD_LINKS = (
    "[下载说明](https://github.com/bexino/Sergio-Sans-SC/blob/main/README.zh-CN.md#%E4%B8%8B%E8%BD%BD)"
)
INITIAL_DESCRIPTION = "首次发布。"
UPSTREAM_DESCRIPTION = "同步上游字体更新。"
MAINTENANCE_DESCRIPTION = "维护性更新。"

_CONVENTIONAL_PREFIX = re.compile(r"^[A-Za-z]+(?:\([^)]*\))?!?:\s*(?P<summary>.+)$")
_UPSTREAM_SYNC = re.compile(r"^(?:chore(?:\([^)]*\))?!?:\s*)?(?:sync upstream\b|同步上游字体|上游字体更新)")
_VERSION_BUMP = re.compile(r"^(?:chore(?:\([^)]*\))?!?:\s*)?(?:bump (?:the )?version\b|版本号)", re.IGNORECASE)


def is_upstream_sync(subject: str) -> bool:
    """判断提交是否为自动化的上游 pin 同步。"""
    return bool(_UPSTREAM_SYNC.match(subject.strip()))


def describe_from_subject(subject: str) -> str | None:
    """把提交标题转为发布说明条目；返回 None 表示跳过该提交。"""
    text = subject.strip()
    if not text or is_upstream_sync(text) or _VERSION_BUMP.match(text):
        return None
    match = _CONVENTIONAL_PREFIX.match(text)
    if match:
        text = match.group("summary").strip()
    text = text.rstrip(" .。")
    if not text:
        return None
    if text[-1] not in "。！？!?":
        text += "。"
    return text


def describe_commits(subjects: Sequence[str], *, has_previous_tag: bool) -> list[str]:
    """为单个 Release 生成有序且去重后的描述列表。"""
    if not has_previous_tag:
        return [INITIAL_DESCRIPTION]
    cleaned = [s.strip() for s in subjects if s.strip()]
    if cleaned and is_upstream_sync(cleaned[0]):
        return [UPSTREAM_DESCRIPTION]
    descriptions: list[str] = []
    for subject in cleaned:
        description = describe_from_subject(subject)
        if description and description not in descriptions:
            descriptions.append(description)
    return descriptions or [MAINTENANCE_DESCRIPTION]


def render_notes(descriptions: Sequence[str]) -> str:
    """渲染描述条目及固定的下载链接区块。"""
    bullets = "\n".join(f"- {d}" for d in descriptions)
    return f"{bullets}\n\n---\n\n{DOWNLOAD_LINKS}\n"


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def render_release_notes(project_root: Path, version: str) -> str:
    """根据仓库提交历史渲染 ``v<version>`` 的发布说明。

    当 tag 已存在时以其提交作为区间终点，后续 push 不会改写已发布版本的说明。
    """
    root = Path(project_root).resolve()
    tag = f"v{version}"
    has_tag = _git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 0
    target = tag if has_tag else "HEAD"
    prev = _git(root, "describe", "--tags", "--abbrev=0", f"--exclude={tag}", target)
    if prev.returncode != 0 or not prev.stdout.strip():
        return render_notes([INITIAL_DESCRIPTION])
    log = _git(root, "log", "--no-merges", "--format=%s", f"{prev.stdout.strip()}..{target}")
    if log.returncode != 0:
        return render_notes([INITIAL_DESCRIPTION])
    subjects = [line for line in log.stdout.splitlines() if line.strip()]
    return render_notes(describe_commits(subjects, has_previous_tag=True))
