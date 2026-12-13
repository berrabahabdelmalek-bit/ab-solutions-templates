"""Tests unitaires pour AB Solutions Templates."""

from __future__ import annotations

import re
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


# Placeholders autorisés dans les templates HTML livrés (à remplacer par
# l'utilisateur ou par le script de personnalisation). Tout autre crochet
# majuscule est considéré comme une coquille / un oubli.
PLACEHOLDERS_AUTORISES = {
    "NOM", "NOM ENTREPRISE", "DOMAINE", "TÉLÉPHONE", "EMAIL", "VILLE",
    "CODE_POSTAL", "ADRESSE", "COMMUNE_2", "COMMUNE_3", "COMMUNE_4",
    "COMMUNE_5", "COMMUNE_6", "RAISON SOCIALE", "SIRET",
    "LAT", "LON", "BBOX",
}
EXTENSIONS_TEXTE = {".html", ".md", ".py", ".tsx", ".ts", ".yml", ".yaml", ".txt"}
DOSSIERS_IGNORES = {".git", "node_modules", "dist", "__pycache__"}


def fichiers_texte():
    for chemin in ROOT.rglob("*"):
        if chemin.is_file() and chemin.suffix in EXTENSIONS_TEXTE:
            if not DOSSIERS_IGNORES.intersection(chemin.parts):
                yield chemin


class TestAntiCoquille(unittest.TestCase):
    def test_aucune_coquille_de_domaine(self) -> None:
        """Le domaine est absolutionsweb.fr (avec un s), jamais sans."""
        fautifs = [
            str(c.relative_to(ROOT))
            for c in fichiers_texte()
            if ("absolution" + "web.fr") in c.read_text(encoding="utf-8", errors="ignore")
        ]
        self.assertEqual(fautifs, [], f"Coquille de domaine dans : {fautifs}")

    def test_placeholders_html_connus_uniquement(self) -> None:
        """Aucun placeholder [XXX] inconnu/oublié dans les templates HTML."""
        inconnus = {}
        for chemin in (ROOT / "html-templates").rglob("*.html"):
            contenu = chemin.read_text(encoding="utf-8")
            for nom in re.findall(r"\[([A-ZÀ-Ÿ][A-ZÀ-Ÿ0-9_ ]*)\]", contenu):
                if nom not in PLACEHOLDERS_AUTORISES:
                    inconnus.setdefault(str(chemin.relative_to(ROOT)), set()).add(nom)
        self.assertEqual(inconnus, {}, f"Placeholders inconnus : {inconnus}")

    def test_template_generateur_sans_placeholder_crochet(self) -> None:
        """template_pro.html n'utilise que des placeholders {{...}}."""
        contenu = (ROOT / "site-generator" / "template_pro.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"\[[A-ZÀ-Ÿ][A-ZÀ-Ÿ0-9_ ]*\]", contenu), [])
        self.assertIn("https://absolutionsweb.fr", contenu)


if __name__ == "__main__":
    unittest.main()
