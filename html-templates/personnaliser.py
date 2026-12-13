#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Personnalise un template HTML AB Solutions sans toucher à l'original.

Copie le dossier du template vers la sortie et remplace les placeholders
([NOM], [DOMAINE], [VILLE], carte OpenStreetMap [LAT]/[LON]/[BBOX], …).

Exemples :
    python personnaliser.py --template plombier --sortie ../mon-site \
        --nom "Plomberie Dupont" --domaine plomberie-dupont.fr \
        --telephone "06 12 34 56 78" --email contact@plomberie-dupont.fr \
        --ville Lyon --code-postal 69001 --adresse "1 rue des Tests" \
        --lat 45.7640 --lon 4.8357

    python personnaliser.py --config mon-entreprise.json --sortie ../mon-site

Le fichier JSON de configuration utilise les mêmes clés que les options
(nom, domaine, telephone, email, ville, code_postal, adresse, siret,
raison_sociale, commune_2 … commune_6, lat, lon, template).
Les options en ligne de commande priment sur le fichier.

Par défaut, le script échoue s'il reste des placeholders non remplacés
(--autoriser-restants pour passer outre, en connaissance de cause).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
TEMPLATES = ("menuiserie-artisan", "plombier", "coiffeur")

# Coordonnées par défaut (Lyon) si --lat/--lon ne sont pas fournis.
LAT_DEFAUT, LON_DEFAUT = 45.7640, 4.8357

CHAMPS = (
    "nom", "raison_sociale", "domaine", "telephone", "email", "ville",
    "code_postal", "adresse", "siret",
    "commune_2", "commune_3", "commune_4", "commune_5", "commune_6",
)


def valider_domaine(valeur: str) -> str:
    domaine = valeur.strip().lower()
    domaine = re.sub(r"^https?://", "", domaine)
    domaine = re.sub(r"^www\.", "", domaine).rstrip("/")
    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+", domaine):
        raise ValueError(f"Domaine invalide : {valeur!r} (ex. mon-entreprise.fr)")
    return domaine


def valider_email(valeur: str) -> str:
    valeur = valeur.strip()
    if not re.fullmatch(r"[^@\s\"'<>]+@[^@\s\"'<>]+\.[^@\s\"'<>]+", valeur):
        raise ValueError(f"Email invalide : {valeur!r}")
    return valeur


def telephone_href(telephone: str) -> str:
    """Numéro pour les liens tel: (+33… si numéro français en 0X)."""
    chiffres = re.sub(r"[^0-9+]", "", telephone)
    if re.fullmatch(r"0[1-9]\d{8}", chiffres):
        return "+33" + chiffres[1:]
    return chiffres


def bbox_osm(lat: float, lon: float) -> str:
    """Boîte englobante OpenStreetMap autour du point (environ 25 × 15 km)."""
    return f"{lon - 0.18:.4f},{lat - 0.07:.4f},{lon + 0.18:.4f},{lat + 0.07:.4f}"


def construire_remplacements(valeurs: dict) -> dict:
    """Placeholders -> valeurs échappées, prêtes à insérer dans le HTML."""
    remplacements = {}
    nom = valeurs.get("nom", "")
    if nom:
        remplacements["[NOM]"] = html.escape(nom, quote=True)
        remplacements["[NOM ENTREPRISE]"] = html.escape(nom, quote=True)
    if valeurs.get("raison_sociale"):
        remplacements["[RAISON SOCIALE]"] = html.escape(valeurs["raison_sociale"], quote=True)
    elif nom:
        remplacements["[RAISON SOCIALE]"] = html.escape(nom, quote=True)
    if valeurs.get("domaine"):
        remplacements["[DOMAINE]"] = valider_domaine(str(valeurs["domaine"]))
    if valeurs.get("telephone"):
        tel = str(valeurs["telephone"]).strip()
        # Lien tel: d'abord (numéro normalisé), affichage ensuite.
        remplacements["tel:[TÉLÉPHONE]"] = "tel:" + telephone_href(tel)
        remplacements["[TÉLÉPHONE]"] = html.escape(tel, quote=True)
    if valeurs.get("email"):
        remplacements["[EMAIL]"] = html.escape(valider_email(str(valeurs["email"])), quote=True)
    for champ, placeholder in (
        ("ville", "[VILLE]"), ("code_postal", "[CODE_POSTAL]"),
        ("adresse", "[ADRESSE]"), ("siret", "[SIRET]"),
        ("commune_2", "[COMMUNE_2]"), ("commune_3", "[COMMUNE_3]"),
        ("commune_4", "[COMMUNE_4]"), ("commune_5", "[COMMUNE_5]"),
        ("commune_6", "[COMMUNE_6]"),
    ):
        if valeurs.get(champ):
            remplacements[placeholder] = html.escape(str(valeurs[champ]).strip(), quote=True)

    lat = float(valeurs.get("lat", LAT_DEFAUT))
    lon = float(valeurs.get("lon", LON_DEFAUT))
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError(f"Coordonnées invalides : lat={lat}, lon={lon}")
    remplacements["[LAT]"] = f"{lat:.6f}"
    remplacements["[LON]"] = f"{lon:.6f}"
    remplacements["[BBOX]"] = bbox_osm(lat, lon)
    return remplacements


def personnaliser(template: str, sortie: Path, valeurs: dict,
                  autoriser_restants: bool = False) -> list:
    """Copie le template et remplace les placeholders. Retourne les restants."""
    source = BASE / template
    if not source.is_dir():
        raise ValueError(
            f"Template inconnu : {template!r} (choix : {', '.join(TEMPLATES)})")
    if sortie.exists() and any(sortie.iterdir()):
        raise ValueError(f"Le dossier de sortie existe et n'est pas vide : {sortie}")

    remplacements = construire_remplacements(valeurs)
    shutil.copytree(source, sortie, dirs_exist_ok=True)

    restants = {}
    for fichier in sorted(sortie.rglob("*.html")):
        contenu = fichier.read_text(encoding="utf-8")
        for placeholder, valeur in remplacements.items():
            contenu = contenu.replace(placeholder, valeur)
        fichier.write_text(contenu, encoding="utf-8")
        for nom in re.findall(r"\[([A-ZÀ-Ÿ][A-ZÀ-Ÿ0-9_ ]*)\]", contenu):
            restants.setdefault(nom, set()).add(str(fichier.relative_to(sortie)))

    if restants and not autoriser_restants:
        details = "; ".join(
            f"[{nom}] dans {', '.join(sorted(fichiers))}"
            for nom, fichiers in sorted(restants.items()))
        raise ValueError(
            "Placeholders non remplacés (fournir les valeurs manquantes ou "
            f"--autoriser-restants) : {details}")
    return sorted(restants)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Personnalise un template HTML AB Solutions.")
    parser.add_argument("--template", choices=TEMPLATES,
                        default="menuiserie-artisan")
    parser.add_argument("--sortie", required=True,
                        help="dossier de destination (créé, doit être vide ou absent)")
    parser.add_argument("--config", help="fichier JSON de configuration")
    parser.add_argument("--autoriser-restants", action="store_true",
                        help="ne pas échouer s'il reste des placeholders")
    for champ in CHAMPS:
        parser.add_argument("--" + champ.replace("_", "-"), dest=champ)
    parser.add_argument("--lat", type=float, help="latitude (carte OSM)")
    parser.add_argument("--lon", type=float, help="longitude (carte OSM)")
    args = parser.parse_args(argv)

    valeurs = {}
    if args.config:
        valeurs.update(json.loads(Path(args.config).read_text(encoding="utf-8")))
    for champ in CHAMPS + ("lat", "lon", "template"):
        valeur = getattr(args, champ, None)
        if valeur is not None:
            valeurs[champ] = valeur

    try:
        restants = personnaliser(
            valeurs.get("template", "menuiserie-artisan"),
            Path(args.sortie), valeurs,
            autoriser_restants=args.autoriser_restants)
    except (ValueError, OSError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1

    print(f"Site personnalisé dans {args.sortie}")
    if restants:
        print("Placeholders restants (autorisés) : "
              + ", ".join(f"[{n}]" for n in restants))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
