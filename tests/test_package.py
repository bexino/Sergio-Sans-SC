"""打包计划与确定性 ZIP 测试（发布只含可变字体与小米 MTZ）。"""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import zipfile

from sergio.package import PackagePlan, _write_deterministic_zip, build_package_plans
from sergio.spec import load_spec


def _populate(root: Path, spec) -> None:
    vf_dir = root / "variable"
    vf_dir.mkdir(parents=True, exist_ok=True)
    web_dir = root / "webfonts"
    web_dir.mkdir(parents=True, exist_ok=True)
    for key in spec.variant_order:
        for italic in (False, True):
            (vf_dir / spec.variable_filename(key, italic)).write_bytes(b"vf-" + key.encode())
            (web_dir / spec.woff2_filename(key, italic)).write_bytes(b"woff2-" + key.encode())


class PackageTest(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = load_spec()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _populate(self.root, self.spec)
        self.project = Path(__file__).resolve().parents[1]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_plan_count_matches_variant_count(self) -> None:
        plans = build_package_plans(self.root, self.spec, self.project)
        self.assertEqual(len(plans), len(self.spec.variant_order))
        self.assertEqual(len(plans), 1)

    def test_plan_names(self) -> None:
        plans = build_package_plans(self.root, self.spec, self.project)
        names = {p.filename for p in plans}
        ver = self.spec.version
        self.assertEqual(names, {f"Sergio-Sans-SC-VF-{ver}.zip"})

    def test_vf_zip_member_counts(self) -> None:
        plans = {p.filename: p for p in build_package_plans(self.root, self.spec, self.project)}
        ver = self.spec.version
        plan = plans[f"Sergio-Sans-SC-VF-{ver}.zip"]
        fonts = [n for _p, n in plan.members if n.endswith(".ttf")]
        self.assertEqual(len(fonts), 2)
        self.assertEqual(
            sorted(fonts),
            sorted(
                [
                    self.spec.variable_filename("base", False),
                    self.spec.variable_filename("base", True),
                ]
            ),
        )
        # 文档成员：LICENSE.txt / NOTICE.md / README.md；字体成员：TTF + WOFF2
        docs = [n for _p, n in plan.members if not n.endswith((".ttf", ".woff2"))]
        self.assertEqual(sorted(docs), ["LICENSE.txt", "NOTICE.md", "README.md"])
        web = [n for _p, n in plan.members if n.endswith(".woff2")]
        self.assertEqual(
            sorted(web),
            sorted(
                [
                    self.spec.woff2_filename("base", False),
                    self.spec.woff2_filename("base", True),
                ]
            ),
        )

    def test_zip_is_deterministic(self) -> None:
        plans = {p.filename: p for p in build_package_plans(self.root, self.spec, self.project)}
        plan = plans[f"Sergio-Sans-SC-VF-{self.spec.version}.zip"]
        out_a = self.root / "a.zip"
        out_b = self.root / "b.zip"
        _write_deterministic_zip(plan, out_a, self.spec.version)
        _write_deterministic_zip(plan, out_b, self.spec.version)
        self.assertEqual(out_a.read_bytes(), out_b.read_bytes())

    def test_zip_timestamps_are_fixed(self) -> None:
        plans = {p.filename: p for p in build_package_plans(self.root, self.spec, self.project)}
        plan = plans[f"Sergio-Sans-SC-VF-{self.spec.version}.zip"]
        out = self.root / "ts.zip"
        _write_deterministic_zip(plan, out, self.spec.version)
        with zipfile.ZipFile(out) as zf:
            self.assertEqual({i.date_time for i in zf.infolist()}, {(1980, 1, 1, 0, 0, 0)})

    def test_missing_vf_member_raises(self) -> None:
        vf_dir = self.root / "variable"
        next(vf_dir.iterdir()).unlink()
        with self.assertRaises(FileNotFoundError):
            build_package_plans(self.root, self.spec, self.project)

    def test_release_notes_template_is_used_verbatim(self) -> None:
        from sergio.package import _render_release_notes

        template = (self.project / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        rendered = _render_release_notes(self.spec, [], [], project_root=self.project)
        expected = template.replace("{{version}}", self.spec.version).replace("{{tag}}", f"v{self.spec.version}")
        self.assertEqual(rendered, expected)
        self.assertIn(f"v{self.spec.version}", rendered)
        self.assertNotIn("{{", rendered)

    def test_missing_woff2_member_raises(self) -> None:
        web_dir = self.root / "webfonts"
        next(web_dir.iterdir()).unlink()
        with self.assertRaises(FileNotFoundError):
            build_package_plans(self.root, self.spec, self.project)


if __name__ == "__main__":
    unittest.main()
