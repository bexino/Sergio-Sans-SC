"""规格模型与命名规则的纯函数测试。"""
from __future__ import annotations

import unittest

from sergio.spec import (
    assign_codepoint_sources,
    load_spec,
    opentype_version,
    use_latin_codepoint,
)


class SpecModelTest(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = load_spec()

    def test_single_variant(self) -> None:
        self.assertEqual(self.spec.variant_order, ("base",))

    def test_weight_table_base(self) -> None:
        values = [v for _w, v in self.spec.weight_table("base")]
        self.assertEqual(values, [200, 250, 330, 520, 630, 700])

    def test_weight_class_is_os2_standard(self) -> None:
        self.assertEqual(
            [w.weight_class for w in self.spec.weights], [200, 300, 400, 600, 700, 900]
        )
        self.assertEqual(self.spec.weight_class("base", "Regular"), 400)
        self.assertEqual(self.spec.weight_value("base", "Regular"), 330)

    def test_public_axis_limits(self) -> None:
        # 公开轴取 MiSans/Xiaomi 域
        self.assertEqual(self.spec.variant("base").public_limit, (150, 330, 700))

    def test_public_to_internal_mapping(self) -> None:
        mapping = self.spec.variant("base").public_to_internal_wght
        self.assertEqual(mapping[330], 415)
        self.assertEqual(mapping[400], 492)
        self.assertEqual(mapping[700], 900)
        # 锚点必须覆盖公开轴端点并单调递增
        self.assertIn(150, mapping)
        self.assertIn(700, mapping)
        keys = sorted(mapping)
        self.assertEqual([mapping[k] for k in keys], sorted(mapping[k] for k in keys))
        self.assertGreaterEqual(min(mapping.values()), 250)
        self.assertLessEqual(max(mapping.values()), 900)

    def test_latin_weight_map(self) -> None:
        wmap = self.spec.latin_wght_map()
        limit = self.spec.variant("base").public_limit
        self.assertIn(limit[0], wmap)
        self.assertIn(limit[1], wmap)
        self.assertIn(limit[2], wmap)
        keys = sorted(wmap)
        self.assertEqual([wmap[k] for k in keys], sorted(wmap[k] for k in keys))
        self.assertGreaterEqual(min(wmap.values()), 100)
        self.assertLessEqual(max(wmap.values()), 900)
        # 与思源层同一组公开锚点，便于按档标定
        self.assertEqual(set(wmap), {float(k) for k in self.spec.variant("base").public_to_internal_wght})

    def test_xiaomi_weight_table(self) -> None:
        table = [int(v) for v in self.spec.xiaomi["font_weight_table"]]
        # 系统 checkFontVarWeight() 要求恰好 10 个值
        self.assertEqual(len(table), 10)
        self.assertEqual(table, sorted(table))
        limit = self.spec.variant("base").public_limit
        self.assertEqual((table[0], table[-1]), (limit[0], limit[2]))

    def test_family_and_filenames(self) -> None:
        self.assertEqual(self.spec.family("base"), "Sergio Sans SC")
        self.assertEqual(self.spec.ps_family("base"), "Sergio-Sans-SC")
        self.assertEqual(self.spec.variable_filename("base", False), "Sergio-Sans-SC[wght].ttf")
        self.assertEqual(self.spec.variable_filename("base", True), "Sergio-Sans-SC-Italic[wght].ttf")
        self.assertEqual(self.spec.woff2_filename("base", False), "Sergio-Sans-SC[wght].woff2")
        self.assertEqual(self.spec.woff2_filename("base", True), "Sergio-Sans-SC-Italic[wght].woff2")
        self.assertEqual(self.spec.static_filename("base", "Regular", False), "Sergio-Sans-SC-Regular.ttf")
        self.assertEqual(self.spec.static_filename("base", "Regular", True), "Sergio-Sans-SC-Italic.ttf")
        self.assertEqual(self.spec.static_filename("base", "SemiBold", True), "Sergio-Sans-SC-SemiBoldItalic.ttf")
        self.assertEqual(self.spec.static_dirname("base", hinted=True), f"Sergio-Sans-SC-TTF-{self.spec.version}")
        self.assertEqual(
            self.spec.static_dirname("base", hinted=False), f"Sergio-Sans-SC-TTF-Unhinted-{self.spec.version}"
        )

    def test_no_camel_case_naming(self) -> None:
        """家族名只允许带空格写法；不能把它去空格连写成驼峰（SergioSansSC）。"""
        family = self.spec.family("base")
        self.assertEqual(family, "Sergio Sans SC")
        camel = "".join(family.split())
        self.assertNotIn(camel, self.spec.ps_family("base"))
        self.assertNotIn(camel, self.spec.variant("base").file_prefix)
        self.assertEqual(self.spec.ps_family("base"), family.replace(" ", "-"))

    def test_bake_features(self) -> None:
        """ss05（替代大写 I）烘焙为默认形态；ss03（替代小写 l）保留但不启用。"""
        self.assertEqual([str(t) for t in self.spec.latin.get("bake_features", [])], ["ss05"])
        self.assertIn("ss03", self.spec.latin["gsub"])
        self.assertIn("ss05", self.spec.latin["gsub"])

    def test_default_on_features(self) -> None:
        """ss11（Contextual brand styles）默认开启：其 lookup 并入默认生效的 ccmp。"""
        self.assertEqual([str(t) for t in self.spec.latin.get("default_on_features", [])], ["ss11"])
        self.assertIn("ss11", self.spec.latin["gsub"])

    def test_underline_interpolation(self) -> None:
        self.assertEqual(self.spec.underline("base", "Regular"), (68, -169))
        self.assertEqual(self.spec.underline("base", "Bold"), (92, -157))

    def test_opentype_version(self) -> None:
        self.assertEqual(opentype_version("1.0.0"), "1.0000")
        self.assertEqual(opentype_version("1.2.3"), "1.0203")
        with self.assertRaises(ValueError):
            opentype_version("1.0")
        with self.assertRaises(ValueError):
            opentype_version("1.100.0")

    def test_codepoint_classifier(self) -> None:
        # 中文语义码位优先思源
        self.assertFalse(use_latin_codepoint(0x4E2D))
        self.assertFalse(use_latin_codepoint(0x2014))
        self.assertFalse(use_latin_codepoint(0x00B7))
        # 西文码位由西文层承担
        self.assertTrue(use_latin_codepoint(0x0041))
        self.assertTrue(use_latin_codepoint(0x1E9E))

    def test_codepoint_source_assignment(self) -> None:
        boundary = {0x4E2D, 0x2014, 0x0041, 0x1E9E, 0x0401}
        shs = {0x4E2D, 0x2014}
        latin = {0x0041}
        fallback = {0x1E9E, 0x0401}
        got = assign_codepoint_sources(boundary, shs, latin, fallback)
        self.assertEqual(got[0x4E2D], "shs")
        self.assertEqual(got[0x2014], "shs")     # 破折号归中文语义
        self.assertEqual(got[0x0041], "latin")
        self.assertEqual(got[0x1E9E], "fallback")  # Geist 未覆盖的西文走兜底
        self.assertEqual(got[0x0401], "fallback")  # 西里尔归西文层，Geist 无则兜底

    def test_codepoint_source_missing_raises(self) -> None:
        with self.assertRaises(ValueError):
            assign_codepoint_sources({0x0041}, set(), set(), set())

    def test_expected_counts_are_consistent(self) -> None:
        self.assertEqual(
            self.spec.expected_boundary,
            self.spec.expected_source_han + self.spec.expected_latin + self.spec.expected_fallback,
        )

    def test_source_pins_are_sha256(self) -> None:
        for key in ("source_han_sc", "geist", "inter"):
            pin = self.spec.archives[key]
            self.assertEqual(len(pin.sha256), 64, key)
            self.assertTrue(pin.url.startswith("https://"), key)

    def test_latin_and_fallback_config(self) -> None:
        self.assertAlmostEqual(float(self.spec.latin["optical_scale"]), 1.0245)
        self.assertEqual(self.spec.latin_prefix(), "geist.")
        self.assertEqual(self.spec.fallback_prefix(), "fb.")
        self.assertEqual(int(self.spec.calt["rise"]), 102)


if __name__ == "__main__":
    unittest.main()
