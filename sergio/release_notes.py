"""Generate GitHub Release bodies in the unified format.

Every release body is English only and contains nothing beyond the description
bullets and the download links:

    - <description>

    ---

    [Download Instructions](...) / [下载说明](...)

Descriptions come from the commits since the previous release tag, with the
conventional-commit prefix stripped. Upstream pin-sync commits collapse into a
single fixed description, and the first release uses "Initial release.".
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
from typing import Sequence

DOWNLOAD_LINKS = (
    "[Download Instructions](https://github.com/bexino/Sergio-Sans-SC#download)"
    " / "
    "[下载说明](https://github.com/bexino/Sergio-Sans-SC/blob/main/README.zh-CN.md#%E4%B8%8B%E8%BD%BD)"
)
INITIAL_DESCRIPTION = "Initial release."
UPSTREAM_DESCRIPTION = "Keep up with upstream updates."
MAINTENANCE_DESCRIPTION = "Maintenance update."

_CONVENTIONAL_PREFIX = re.compile(r"^[A-Za-z]+(?:\([^)]*\))?!?:\s*(?P<summary>.+)$")
_UPSTREAM_SYNC = re.compile(r"^(?:chore(?:\([^)]*\))?!?:\s*)?(?:sync upstream\b|上游字体更新)")
_VERSION_BUMP = re.compile(r"^(?:chore(?:\([^)]*\))?!?:\s*)?bump (?:the )?version\b", re.IGNORECASE)


def is_upstream_sync(subject: str) -> bool:
    """Return True when the commit is an automated upstream pin sync."""
    return bool(_UPSTREAM_SYNC.match(subject.strip()))


def describe_from_subject(subject: str) -> str | None:
    """Turn a commit subject into a release-note description, or None to skip it."""
    text = subject.strip()
    if not text or is_upstream_sync(text) or _VERSION_BUMP.match(text):
        return None
    match = _CONVENTIONAL_PREFIX.match(text)
    if match:
        text = match.group("summary").strip()
    text = text.rstrip(" .")
    if not text:
        return None
    return f"{text[:1].upper()}{text[1:]}."


def describe_commits(subjects: Sequence[str], *, has_previous_tag: bool) -> list[str]:
    """Build the ordered, de-duplicated description list for one release."""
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
    """Render descriptions plus the fixed download links block."""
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
    """Render the release notes for ``v<version>`` from the repository history.

    When the tag already exists its commit is used as the range end, so later
    pushes do not rewrite the notes of an already published release.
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
