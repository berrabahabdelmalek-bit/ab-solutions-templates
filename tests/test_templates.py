"""Tests unitaires pour AB Solutions Templates."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site-generator"))

import studio_server  # noqa: E402


class TestTemplates(unittest.TestCase):
    def test_html_templates_exist_and_are_anonymized(self) -> None:
        idx = ROOT / "html-templates" / "menuiserie-artisan" / "index.html"
        portes = ROOT / "html-templates" / "menuiserie-artisan" / "services" / "portes.html"
        self.assertTrue(idx.exists())
        self.assertTrue(portes.exists())
        content = idx.read_text(encoding="utf-8")
        self.assertIn("[NOM]", content)
        self.assertIn("[VILLE]", content)

    def test_sanitize_filename_blocks_invalid_extensions(self) -> None:
        self.assertEqual(studio_server.sanitize_filename("mon_site.html"), "mon_site.html")
        self.assertEqual(studio_server.sanitize_filename("../evil.html"), "evil.html")
        with self.assertRaises(ValueError):
            studio_server.sanitize_filename("script.py")

    def test_slugify_and_initials(self) -> None:
        self.assertEqual(studio_server.slugify("Électricité Martin & Fils"), "electricite_martin_fils")
        self.assertEqual(studio_server.get_initials("Atelier Bois"), "AB")

    def test_appeler_ia_fallback_structure(self) -> None:
        data = studio_server.appeler_ia("Atelier Test", "Menuiserie", "Lyon", "Sur mesure")
        self.assertIn("meta_title", data)
        self.assertEqual(len(data["services"]), 3)
        self.assertEqual(len(data["faq"]), 3)


if __name__ == "__main__":
    unittest.main()
