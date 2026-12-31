"""WOFF2 编译与核验测试（使用极小的合成 TTF，避免依赖真实大字体）。"""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from sergio.spec import load_spec
from sergio.woff2 import (
    compile_webfonts,
    compile_woff2,
    verify_woff2,
    webfonts_dir,
    woff2_path,
)


def _make_tiny_ttf(path: Path, family: str = "Tiny Test") -> None:
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder([".notdef", "A"])
    fb.setupCharacterMap({0x41: "A"})

    pen = TTGlyphPen(None)
    empty = pen.glyph()
    pen = TTGlyphPen(None)
    pen.moveTo((100, 0))
    pen.lineTo((100, 700))
    pen.lineTo((600, 700))
    pen.lineTo((600, 0))
    pen.closePath()
    glyph_a = pen.glyph()

    fb.setupGlyf({".notdef": empty, "A": glyph_a})
    fb.setupHorizontalMetrics({".notdef": (500, 0), "A": (700, 0)})
    fb.setupHorizontalHeader(ascent=900, descent=-100)
    fb.setupNameTable({"familyName": family, "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    fb.save(str(path))


class Woff2Test(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = load_spec()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.ttf = self.root / "Tiny.ttf"
        _make_tiny_ttf(self.ttf)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_compile_and_verify(self) -> None:
        out = self.root / "Tiny.woff2"
        record = compile_woff2(self.ttf, out)
        self.assertTrue(out.is_file())
        self.assertEqual(record["source"], "Tiny.ttf")
        self.assertEqual(record["size"], out.stat().st_size)
        self.assertTrue(out.read_bytes().startswith(b"wOF2"))
        verified = verify_woff2(self.ttf, out)
        self.assertTrue(verified["ok"])
        self.assertEqual(verified["sha256"], record["sha256"])

    def test_compile_is_deterministic(self) -> None:
        a = self.root / "a.woff2"
        b = self.root / "b.woff2"
        compile_woff2(self.ttf, a)
        compile_woff2(self.ttf, b)
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_verify_detects_bad_length(self) -> None:
        out = self.root / "Tiny.woff2"
        compile_woff2(self.ttf, out)
        # 篡改 WOFF2 长度字段必须被核验发现
        data = bytearray(out.read_bytes())
        data[8:12] = (len(data) + 4).to_bytes(4, "big")
        bad = self.root / "bad.woff2"
        bad.write_bytes(bytes(data))
        with self.assertRaises(ValueError):
            verify_woff2(self.ttf, bad)

    def test_compile_webfonts_builds_all_styles(self) -> None:
        vf_dir = self.root / "variable"
        vf_dir.mkdir(parents=True, exist_ok=True)
        for key in self.spec.variant_order:
            for italic in (False, True):
                _make_tiny_ttf(vf_dir / self.spec.variable_filename(key, italic))
        records = compile_webfonts(self.root, self.spec, jobs=1, force=True)
        self.assertEqual(len(records), 2 * len(self.spec.variant_order))
        for key in self.spec.variant_order:
            for italic in (False, True):
                path = woff2_path(self.root, self.spec, key, italic)
                self.assertTrue(path.is_file())
                self.assertEqual(path.parent, webfonts_dir(self.root))

    def test_package_release_auto_compiles_woff2(self) -> None:
        import json
        import zipfile

        from sergio.package import package_release

        vf_dir = self.root / "variable"
        vf_dir.mkdir(parents=True, exist_ok=True)
        for key in self.spec.variant_order:
            for italic in (False, True):
                _make_tiny_ttf(vf_dir / self.spec.variable_filename(key, italic))
        dist = self.root / "dist"
        manifest = package_release(
            self.root,
            dist,
            project_root=Path(__file__).resolve().parents[1],
            require_check_gate=False,
            spec=self.spec,
            woff2_jobs=1,
        )
        self.assertEqual(manifest["asset_count"], 2)
        names = {a["filename"] for a in manifest["assets"]}
        self.assertEqual(
            names,
            {
                "Sergio-Sans-SC-wght.woff2",
                "Sergio-Sans-SC-Italic-wght.woff2",
            },
        )
        for name in names:
            self.assertTrue((dist / "webfonts" / name).is_file())
            self.assertNotIn("[", name)
            self.assertNotIn("]", name)
        on_disk = json.loads((dist / "release-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk["asset_count"], 2)
        zip_path = dist / f"Sergio-Sans-SC-VF-{self.spec.version}.zip"
        with zipfile.ZipFile(zip_path) as zf:
            members = set(zf.namelist())
        self.assertIn(self.spec.woff2_filename("base", False), members)
        self.assertIn(self.spec.woff2_filename("base", True), members)

    def test_compile_webfonts_missing_source_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            compile_webfonts(self.root, self.spec, jobs=1, force=True)


if __name__ == "__main__":
    unittest.main()
