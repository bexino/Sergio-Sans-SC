"""GitHub Release 描述统一格式生成测试。"""
from __future__ import annotations

from pathlib import Path
import subprocess
import tempfile
import unittest

from sergio.release_notes import (
    DOWNLOAD_LINKS,
    INITIAL_DESCRIPTION,
    MAINTENANCE_DESCRIPTION,
    UPSTREAM_DESCRIPTION,
    describe_commits,
    describe_from_subject,
    is_upstream_sync,
    render_notes,
    render_release_notes,
)


class DescribeTest(unittest.TestCase):
    def test_strips_conventional_prefix_and_normalizes(self) -> None:
        self.assertEqual(describe_from_subject("feat: 支持中文名"), "支持中文名。")
        self.assertEqual(describe_from_subject("fix: 空 cmap 崩溃。"), "空 cmap 崩溃。")
        self.assertEqual(describe_from_subject("feat(vf): 新增 woff2 构建"), "新增 woff2 构建。")
        self.assertEqual(describe_from_subject("feat: 保留 WOFF2 大小写"), "保留 WOFF2 大小写。")

    def test_skips_version_bump_and_upstream_sync(self) -> None:
        self.assertIsNone(describe_from_subject("chore: 版本号升至 1.0.3"))
        self.assertIsNone(describe_from_subject("chore: bump version to 1.0.3"))
        self.assertIsNone(describe_from_subject("chore: 同步上游字体 pin（geist v1 -> v2）"))
        self.assertIsNone(describe_from_subject("chore: 上游字体更新并同步 pin（geist）"))
        self.assertIsNone(describe_from_subject(""))

    def test_upstream_detection(self) -> None:
        self.assertTrue(is_upstream_sync("chore: sync upstream font pins (inter 4.0 -> 4.1)"))
        self.assertTrue(is_upstream_sync("chore: 同步上游字体 pin（geist v1 -> v2）"))
        self.assertTrue(is_upstream_sync("chore: 上游字体更新并同步 pin（geist）"))
        self.assertFalse(is_upstream_sync("feat: sync upstream-ish thing"))
        self.assertFalse(is_upstream_sync("chore: 更新文档"))


class DescribeCommitsTest(unittest.TestCase):
    def test_initial_release(self) -> None:
        self.assertEqual(describe_commits([], has_previous_tag=False), [INITIAL_DESCRIPTION])
        self.assertEqual(describe_commits(["chore: 初始提交"], has_previous_tag=False), [INITIAL_DESCRIPTION])

    def test_upstream_sync_collapses_to_fixed_description(self) -> None:
        subjects = ["chore: 同步上游字体 pin（geist v1 -> v2）", "docs: 完善文档说明"]
        self.assertEqual(describe_commits(subjects, has_previous_tag=True), [UPSTREAM_DESCRIPTION])

    def test_collects_commits_and_dedupes(self) -> None:
        subjects = [
            "feat: 新增 WOFF2 构建",
            "chore: 版本号升至 1.0.3",
            "fix: 空 cmap 崩溃",
            "feat: 新增 WOFF2 构建",
        ]
        self.assertEqual(
            describe_commits(subjects, has_previous_tag=True),
            ["新增 WOFF2 构建。", "空 cmap 崩溃。"],
        )

    def test_empty_range_falls_back(self) -> None:
        self.assertEqual(
            describe_commits(["chore: 版本号升至 1.0.3"], has_previous_tag=True),
            [MAINTENANCE_DESCRIPTION],
        )


class RenderTest(unittest.TestCase):
    def test_render_exact_layout(self) -> None:
        expected = (
            "- 支持中文名。\n"
            "\n"
            "---\n"
            "\n"
            f"{DOWNLOAD_LINKS}\n"
        )
        self.assertEqual(render_notes(["支持中文名。"]), expected)
        self.assertEqual(
            DOWNLOAD_LINKS,
            "[下载说明](https://github.com/bexino/Sergio-Sans-SC/blob/main/README.zh-CN.md#%E4%B8%8B%E8%BD%BD)",
        )


class GitHistoryTest(unittest.TestCase):
    def _run(self, root: Path, *args: str) -> None:
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

    def _commit(self, root: Path, subject: str, filename: str, content: str) -> None:
        (root / filename).write_text(content, encoding="utf-8")
        self._run(root, "add", filename)
        self._run(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", subject)

    def test_history_driven_notes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._run(root, "init", "-q")
            self._commit(root, "chore: 初始提交", "a.txt", "a")
            self.assertEqual(render_release_notes(root, "1.0.0"), render_notes([INITIAL_DESCRIPTION]))

            self._run(root, "tag", "v1.0.0")
            self._commit(root, "feat: 支持中文名", "b.txt", "b")
            self._run(root, "tag", "v1.0.1")
            # 后续文档提交不得改写已打 tag 版本的说明。
            self._commit(root, "docs: 完善文档说明", "c.txt", "c")
            self.assertEqual(render_release_notes(root, "1.0.1"), render_notes(["支持中文名。"]))

            self._commit(root, "chore: 同步上游字体 pin（geist v1 -> v2）", "d.txt", "d")
            self.assertEqual(render_release_notes(root, "1.0.2"), render_notes([UPSTREAM_DESCRIPTION]))


if __name__ == "__main__":
    unittest.main()
