"""小米 MTZ 主题包生成与核验测试。"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
import zipfile

from sergio.mtz import (
    build_mtz,
    mtz_filename,
    render_description_xml,
    verify_mtz,
    xiaomi_weight_table,
)
from sergio.spec import load_spec


class MtzTest(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = load_spec()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        vf_dir = self.root / "variable"
        vf_dir.mkdir(parents=True, exist_ok=True)
        self.vf = vf_dir / self.spec.variable_filename("base", False)
        self.vf.write_bytes(b"vf-payload")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_weight_table_is_ten_values(self) -> None:
        table = xiaomi_weight_table(self.spec)
        self.assertEqual(len(table), 10)
        self.assertEqual(table, [150, 200, 250, 305, 340, 400, 480, 540, 630, 700])

    def test_description_xml_contains_table(self) -> None:
        xml = render_description_xml(self.spec)
        self.assertIn("<fontWeight>150,200,250,305,340,400,480,540,630,700</fontWeight>", xml)
        self.assertIn("<title><![CDATA[切科黑体]]></title>", xml)
        self.assertIn("<description><![CDATA[https://github.com/bexino/Sergio-Sans-SC]]></description>", xml)

    def test_mtz_filename(self) -> None:
        self.assertEqual(mtz_filename(self.spec), f"Sergio-Sans-SC-MTZ-{self.spec.version}.mtz")

    def test_build_and_verify(self) -> None:
        out = self.root / "dist" / mtz_filename(self.spec)
        record = build_mtz(self.root, out, self.spec)
        self.assertEqual(record["member_count"], 4)
        with zipfile.ZipFile(out) as zf:
            self.assertEqual(
                zf.namelist(),
                [
                    "description.xml",
                    "fonts/Roboto-Regular.ttf",
                    "preview/preview_fonts_0.jpg",
                    "preview/preview_fonts_small_0.jpg",
                ],
            )
            self.assertEqual(zf.read("fonts/Roboto-Regular.ttf"), b"vf-payload")
            self.assertEqual({i.date_time for i in zf.infolist()}, {(1980, 1, 1, 0, 0, 0)})
            for member in ("preview/preview_fonts_0.jpg", "preview/preview_fonts_small_0.jpg"):
                self.assertGreater(len(zf.read(member)), 1000)
        verified = verify_mtz(out, self.spec, font_root=self.root)
        self.assertEqual(verified["font_weight_table"][0], 150)

    def test_preview_assets_exist_and_are_png(self) -> None:
        from sergio.mtz import preview_assets

        assets = preview_assets()
        self.assertEqual(
            [m for m, _ in assets], ["preview/preview_fonts_0.jpg", "preview/preview_fonts_small_0.jpg"]
        )
        for _member, data in assets:
            # 文件名沿用既有 MTZ 的 .jpg，实际内容为 PNG（HyperOS 主题管理器按内容读取）
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"), "预览图必须是 PNG")

    def test_missing_preview_asset_raises(self) -> None:
        # 没有 preview 的 MTZ 会被 HyperOS 主题管理器拒绝导入
        import sergio.mtz as mtz_mod

        saved = mtz_mod.ASSET_DIR
        try:
            mtz_mod.ASSET_DIR = self.root / "no-assets"
            with self.assertRaises(FileNotFoundError):
                build_mtz(self.root, self.root / "no-preview.mtz", self.spec)
        finally:
            mtz_mod.ASSET_DIR = saved
    def test_build_is_deterministic(self) -> None:
        a = self.root / "a.mtz"
        b = self.root / "b.mtz"
        build_mtz(self.root, a, self.spec)
        build_mtz(self.root, b, self.spec)
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_missing_vf_raises(self) -> None:
        self.vf.unlink()
        with self.assertRaises(FileNotFoundError):
            build_mtz(self.root, self.root / "x.mtz", self.spec)

    def test_bad_weight_table_raises(self) -> None:
        broken = replace(self.spec, xiaomi={**self.spec.xiaomi, "font_weight_table": [150, 200, 300, 400, 500, 600, 700]})
        with self.assertRaises(ValueError):
            build_mtz(self.root, self.root / "bad.mtz", broken)

    def test_verify_detects_mismatched_font(self) -> None:
        out = self.root / "dist" / mtz_filename(self.spec)
        build_mtz(self.root, out, self.spec)
        self.vf.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            verify_mtz(out, self.spec, font_root=self.root)


if __name__ == "__main__":
    unittest.main()
