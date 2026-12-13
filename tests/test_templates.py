"""Tests unitaires pour AB Solutions Templates."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path as _Path
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site-generator"))
sys.path.insert(0, str(ROOT / "html-templates"))

import personnaliser  # noqa: E402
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
        # Sans clé API : fallback local, AUCUN appel réseau (T4).
        client_interdit = mock.Mock()
        client_interdit.chat.completions.create.side_effect = AssertionError(
            "appel réseau interdit en fallback"
        )
        with mock.patch.object(studio_server, "NVIDIA_API_KEY", ""), \
                mock.patch.object(studio_server, "client", client_interdit):
            data = studio_server.appeler_ia("Atelier Test", "Menuiserie", "Lyon", "Sur mesure")
        client_interdit.chat.completions.create.assert_not_called()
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


def cfg_test(**surcharges):
    cfg = {
        "nom": "Atelier Test",
        "activite": "Menuiserie",
        "zone": "Lyon, Villeurbanne",
        "tel": "06 12 34 56 78",
        "email": "contact@atelier-test.fr",
        "adresse": "1 rue des Tests, Lyon",
        "template_id": "2",
        "color_hex": "#6366f1",
        "has_simulateur": True,
        "data": studio_server.contenu_fallback("Atelier Test", "Menuiserie", "Lyon"),
    }
    cfg.update(surcharges)
    return cfg


class TestGenerationFallback(unittest.TestCase):
    def generer(self, **surcharges):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cfg = cfg_test(output_dir=tmp.name, **surcharges)
        resultat = studio_server.compiler_site(cfg)
        page = (_Path(tmp.name) / resultat["filename"]).read_text(encoding="utf-8")
        mentions = (_Path(tmp.name) / resultat["mentions_filename"]).read_text(encoding="utf-8")
        return resultat, page, mentions

    def test_generation_fallback_assertions_html(self) -> None:
        resultat, page, mentions = self.generer()
        self.assertFalse(resultat["production"])
        self.assertIn("Atelier Test", page)
        self.assertIn("https://absolutionsweb.fr", page)
        self.assertNotIn("absolution" + "web.fr", page)
        # Aucun placeholder non résolu, aucun CDN non épinglé
        self.assertEqual(re.findall(r"\{\{[A-Z_]+\}\}", page), [])
        self.assertNotIn("@latest", page)
        self.assertIn("lucide@0.468.0", page)
        self.assertIn("cdn.tailwindcss.com/3.4.17", page)
        # Formulaire Netlify réel, sans alert de démo
        self.assertIn('data-netlify="true"', page)
        self.assertIn('name="form-name" value="contact"', page)
        self.assertIn('name="telephone"', page)
        self.assertNotIn("mode demo", page)
        # Mentions légales générées et liées
        self.assertIn(resultat["mentions_filename"], page)
        self.assertIn("Mentions légales", mentions)
        self.assertIn("Atelier Test", mentions)
        # Version éditeur : outils présents
        self.assertIn("btnEditMode", page)
        self.assertIn("inspectorPanel", page)

    def test_export_production_nettoye(self) -> None:
        _, page, _ = self.generer(export_production=True)
        for interdit in ("btnEditMode", "inspectorPanel", "drag-handle-bar",
                         "deplacerBlocSec", "Sortable", "EDITOR:START",
                         "section-draggable", "inspect-node", "@latest"):
            self.assertNotIn(interdit, page, interdit)
        # Le contenu et le formulaire restent
        self.assertIn("Atelier Test", page)
        self.assertIn('data-netlify="true"', page)
        self.assertIn("mentions-legales-", page)
        # Simulateur présent -> html2pdf conservé, sinon retiré
        self.assertIn("html2pdf", page)
        _, page_sans, _ = self.generer(export_production=True, has_simulateur=False)
        self.assertNotIn("html2pdf", page_sans)

    def test_xss_echappe_partout(self) -> None:
        payload = '<script>alert("xss")</script>'
        data = studio_server.contenu_fallback(payload, "Menuiserie", "Lyon")
        data["hero_h1"] = payload
        data["services"][0]["titre"] = payload
        data["faq"][0]["q"] = payload
        data["communes"] = [payload]
        _, page, mentions = self.generer(
            nom=payload, activite=payload, zone=payload, tel=payload,
            email=payload, adresse=payload, data=data,
            block1=payload, color_hex="red;}</style>" + payload,
        )
        self.assertNotIn(payload, page)
        self.assertNotIn(payload, mentions)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("#6366f1", page)  # couleur invalide -> défaut

    def test_bloc_libre_brut_sur_demande_explicite(self) -> None:
        _, page, _ = self.generer(block1="<b>widget</b>")
        self.assertNotIn("<b>widget</b>", page)
        self.assertIn("&lt;b&gt;widget&lt;/b&gt;", page)
        _, page_brute, _ = self.generer(block1="<b>widget</b>", blocks_raw=True)
        self.assertIn("<b>widget</b>", page_brute)


class TestValidationEntrees(unittest.TestCase):
    def test_youtube_id(self) -> None:
        self.assertEqual(studio_server.valider_youtube_id("dQw4w9WgXcQ"), "dQw4w9WgXcQ")
        self.assertEqual(
            studio_server.valider_youtube_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=3"),
            "dQw4w9WgXcQ")
        self.assertEqual(
            studio_server.valider_youtube_id("https://youtu.be/dQw4w9WgXcQ"), "dQw4w9WgXcQ")
        for invalide in ("", "court", 'x" onerror="alert(1)', "https://evil.example/embed/dQw4w9WgXcQ"):
            with self.assertRaises(ValueError):
                studio_server.valider_youtube_id(invalide)

    def test_url_http_uniquement(self) -> None:
        self.assertEqual(studio_server.valider_url_http("https://exemple.fr/v.mp4"),
                         "https://exemple.fr/v.mp4")
        for invalide in ("javascript:alert(1)", "data:text/html,x", "//exemple.fr/v.mp4",
                         'https://exemple.fr/"onerror="x'):
            with self.assertRaises(ValueError):
                studio_server.valider_url_http(invalide)

    def test_reponse_ia_validee_par_champ(self) -> None:
        fallback = studio_server.contenu_fallback("A", "Menuiserie", "Lyon")
        data = studio_server.valider_contenu_ia({
            "meta_title": "Titre IA valide",
            "hero_h1": 42,                      # type faux -> fallback
            "services": [{"icon": 'x" onclick="y', "titre": "S1", "desc": "D1"},
                         "pas un dict", {"titre": "", "desc": ""}],
            "communes": ["Lyon", 123, ""],
            "faq": "pas une liste",
        }, fallback)
        self.assertEqual(data["meta_title"], "Titre IA valide")
        self.assertEqual(data["hero_h1"], fallback["hero_h1"])
        self.assertEqual(len(data["services"]), 3)       # complété par fallback
        self.assertEqual(data["services"][0]["icon"], "sparkles")
        self.assertEqual(data["communes"], ["Lyon"])
        self.assertEqual(len(data["faq"]), 3)
        self.assertEqual(studio_server.valider_contenu_ia("nimporte quoi", fallback)["hero_h1"],
                         fallback["hero_h1"])


class TestProtectionPost(unittest.TestCase):
    def entetes(self, **kw):
        base = {"Host": "127.0.0.1:8080", "Origin": "http://127.0.0.1:8080",
                "X-Studio-Token": "jeton-test", "Content-Type": "application/json"}
        base.update(kw)
        return base

    def verifier(self, headers):
        return studio_server.verifier_requete_post(headers, token="jeton-test", port=8080)

    def test_requete_legitime(self) -> None:
        ok, code, _ = self.verifier(self.entetes())
        self.assertTrue(ok)
        self.assertEqual(code, 200)

    def test_origine_tierce_refusee(self) -> None:
        ok, code, _ = self.verifier(self.entetes(Origin="https://site-malveillant.example"))
        self.assertFalse(ok)
        self.assertEqual(code, 403)

    def test_host_tiers_refuse(self) -> None:
        ok, code, _ = self.verifier(self.entetes(Host="evil.example"))
        self.assertFalse(ok)
        self.assertEqual(code, 403)

    def test_jeton_absent_ou_faux_refuse(self) -> None:
        for headers in (self.entetes(**{"X-Studio-Token": ""}),
                        self.entetes(**{"X-Studio-Token": "mauvais"})):
            ok, code, _ = self.verifier(headers)
            self.assertFalse(ok)
            self.assertEqual(code, 401)

    def test_content_type_json_requis(self) -> None:
        ok, code, _ = self.verifier(self.entetes(**{"Content-Type": "text/plain"}))
        self.assertFalse(ok)
        self.assertEqual(code, 415)


class TestPersonnaliser(unittest.TestCase):
    VALEURS = {
        "nom": "Plomberie Dupont & Fils",
        "domaine": "https://www.plomberie-dupont.fr/",
        "telephone": "06 12 34 56 78",
        "email": "contact@plomberie-dupont.fr",
        "ville": "Lyon", "code_postal": "69001",
        "adresse": "1 rue des Tests", "siret": "123 456 789 00010",
        "commune_2": "Villeurbanne", "commune_3": "Bron",
        "commune_4": "Vaulx-en-Velin", "commune_5": "Décines",
        "commune_6": "Meyzieu", "lat": 45.7640, "lon": 4.8357,
    }

    def test_personnalisation_complete_sans_restant(self) -> None:
        for template in personnaliser.TEMPLATES:
            with tempfile.TemporaryDirectory() as tmp:
                sortie = _Path(tmp) / "site"
                restants = personnaliser.personnaliser(
                    template, sortie, dict(self.VALEURS))
                self.assertEqual(restants, [], template)
                index = (sortie / "index.html").read_text(encoding="utf-8")
                self.assertIn("Plomberie Dupont &amp; Fils", index)
                self.assertIn("www.plomberie-dupont.fr", index)
                self.assertIn("tel:+33612345678", index)
                self.assertIn("marker=45.764000,4.835700", index)
                self.assertIn("bbox=4.6557,45.6940,5.0157,45.8340", index)
                self.assertEqual(
                    re.findall(r"\[[A-ZÀ-Ÿ][A-ZÀ-Ÿ0-9_ ]*\]", index), [])

    def test_valeurs_manquantes_signalees(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                personnaliser.personnaliser(
                    "plombier", _Path(tmp) / "site", {"nom": "X"})

    def test_domaine_et_email_valides(self) -> None:
        self.assertEqual(personnaliser.valider_domaine("https://www.exemple.fr/"),
                         "exemple.fr")
        with self.assertRaises(ValueError):
            personnaliser.valider_domaine("pas un domaine")
        with self.assertRaises(ValueError):
            personnaliser.valider_email("pas-un-email")

    def test_nouveaux_templates_metiers(self) -> None:
        for template, schema in (("plombier", "Plumber"), ("coiffeur", "HairSalon")):
            index = ROOT / "html-templates" / template / "index.html"
            mentions = ROOT / "html-templates" / template / "mentions-legales.html"
            self.assertTrue(index.exists(), template)
            self.assertTrue(mentions.exists(), template)
            contenu = index.read_text(encoding="utf-8")
            self.assertIn(f'"@type": "{schema}"', contenu)
            self.assertIn('data-netlify="true"', contenu)
            self.assertIn("srcset=", contenu)
            self.assertIn("bbox=[BBOX]", contenu)


if __name__ == "__main__":
    unittest.main()
