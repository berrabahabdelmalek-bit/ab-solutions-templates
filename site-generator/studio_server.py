# -*- coding: utf-8 -*-
"""
A.B SOLUTIONS STUDIO — Serveur local de génération de sites
Architecture multi-templates avec IA (API compatible OpenAI / NVIDIA NIM).

Sécurité (outil local, écoute 127.0.0.1 uniquement) :
- POST protégés par jeton local (injecté dans les pages servies) +
  contrôle des en-têtes Host / Origin, taille de requête bornée.
- Tout contenu utilisateur ou IA est échappé (html.escape) avant
  insertion dans le HTML généré ; les blocs libres ne sont insérés en
  HTML brut que sur demande explicite (blocks_raw).
- Réponse IA validée champ par champ, repli local sans réseau si la
  clé API est absente.
- Écritures atomiques (fichier temporaire + os.replace).
"""

import hashlib
import hmac
import html as html_lib
import http.server
import json
import os
import re
import secrets
import tempfile
import unicodedata
import webbrowser
from http.server import ThreadingHTTPServer
from urllib.parse import unquote, urlparse

try:
    from dotenv import load_dotenv
except ImportError:  # dépendance optionnelle : le fallback reste utilisable
    def load_dotenv(*_args, **_kwargs):
        return False

try:
    from openai import OpenAI
except ImportError:  # idem : génération locale sans clé ni réseau
    OpenAI = None

# =========================================================
# CHARGEMENT DE LA CONFIGURATION (.env)
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "studio.env"))

PORT = int(os.getenv("PORT", "8080"))
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3-super-120b-a12b")

# Jeton local anti-CSRF : généré à chaque démarrage (ou STUDIO_TOKEN).
# Il est injecté dans les pages servies par ce serveur ; un site web
# tiers ne peut ni le lire (same-origin policy) ni l'envoyer.
STUDIO_TOKEN = os.getenv("STUDIO_TOKEN") or secrets.token_urlsafe(32)

MAX_BODY_BYTES = 5 * 1024 * 1024  # 5 Mio max par requête POST
FICHIERS_RESERVES = {"studio.html", "template_pro.html"}

if not NVIDIA_API_KEY:
    print("[ATTENTION] Cle NVIDIA_API_KEY absente du fichier studio.env")
    print("Le generateur basculera automatiquement sur le mode fallback.\n")

client = None
if OpenAI is not None and NVIDIA_API_KEY:
    client = OpenAI(base_url=NVIDIA_BASE_URL, api_key=NVIDIA_API_KEY)

# =========================================================
# EXTENSIONS SERVIES EN HTTP (whitelist securite)
# =========================================================
ALLOWED_EXT = {
    ".html", ".htm", ".css", ".js", ".mjs",
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico",
    ".woff", ".woff2", ".ttf", ".otf",
    ".mp4", ".webm", ".mp3",
    ".pdf", ".json", ".xml", ".txt",
}

# =========================================================
# THEMES ARCHITECTURAUX (classes Tailwind + police reelle)
# =========================================================
STYLES_THEMES = {
    "1": ("bg-slate-950 text-slate-100 font-jakarta",   "theme-minimal"),
    "2": ("bg-slate-950 text-indigo-100 font-space",    "theme-cyber"),
    "3": ("bg-slate-900 text-slate-100 font-jakarta",   "theme-bento"),
    "4": ("bg-slate-950 text-slate-200 font-inter",     "theme-glass"),
    "5": ("bg-amber-50 text-slate-950 font-space",      "theme-brutalist"),
    "6": ("bg-stone-950 text-stone-200 font-playfair",  "theme-luxury"),
    "7": ("bg-[#1c1917] text-[#fed7aa] font-playfair",  "theme-artisan"),
    "8": ("bg-zinc-950 text-zinc-100 font-space",       "theme-btp"),
}


# =========================================================
# UTILITAIRES
# =========================================================
def esc(valeur) -> str:
    """Échappe une valeur pour insertion HTML (texte ou attribut)."""
    return html_lib.escape("" if valeur is None else str(valeur), quote=True)


def slugify(s: str) -> str:
    """Transforme une chaine en slug sans accents ni caracteres speciaux."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return s or "site"


def get_initials(nom: str) -> str:
    """Retourne jusqu'a 2 initiales a partir du nom d'entreprise."""
    parts = [p for p in re.split(r"\s+", (nom or "").strip()) if p]
    if not parts:
        return "AB"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


def sanitize_filename(name: str) -> str:
    """Nettoie un nom de fichier pour empecher toute traversee de repertoire."""
    name = os.path.basename(name or "")
    name = re.sub(r"[^a-zA-Z0-9._-]", "_", name)
    if not name.lower().endswith((".html", ".htm")):
        raise ValueError("Extension de fichier non autorisee")
    return name


def valider_couleur(valeur, defaut="#6366f1") -> str:
    """N'accepte qu'une couleur hexadécimale #rrggbb."""
    valeur = str(valeur or "").strip()
    return valeur if re.fullmatch(r"#[0-9a-fA-F]{6}", valeur) else defaut


def valider_icone(valeur, defaut="sparkles") -> str:
    """Nom d'icône Lucide : minuscules, chiffres et tirets uniquement."""
    valeur = str(valeur or "").strip().lower()
    return valeur if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", valeur) else defaut


def tel_href(tel) -> str:
    """Version sûre d'un numéro pour un lien tel: (+ et chiffres)."""
    nettoye = re.sub(r"[^0-9+]", "", str(tel or ""))
    if nettoye.startswith("+"):
        nettoye = "+" + nettoye[1:].replace("+", "")
    else:
        nettoye = nettoye.replace("+", "")
    return nettoye


_YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def valider_youtube_id(valeur) -> str:
    """Valide un ID YouTube (11 caractères) ou l'extrait d'une URL YouTube.

    Lève ValueError si l'ID est invalide : rien d'autre qu'un ID propre
    ne peut finir dans l'URL d'embed de l'iframe.
    """
    valeur = str(valeur or "").strip()
    if _YOUTUBE_ID_RE.match(valeur):
        return valeur
    parsed = urlparse(valeur)
    hote = (parsed.hostname or "").lower()
    candidat = ""
    if hote in {"www.youtube.com", "youtube.com", "m.youtube.com",
                "www.youtube-nocookie.com", "youtube-nocookie.com"}:
        if parsed.path == "/watch":
            from urllib.parse import parse_qs
            candidat = (parse_qs(parsed.query).get("v") or [""])[0]
        elif parsed.path.startswith(("/embed/", "/shorts/", "/live/")):
            candidat = parsed.path.split("/")[2] if len(parsed.path.split("/")) > 2 else ""
    elif hote == "youtu.be":
        candidat = parsed.path.lstrip("/").split("/")[0]
    if _YOUTUBE_ID_RE.match(candidat or ""):
        return candidat
    raise ValueError("Identifiant YouTube invalide (11 caracteres attendus)")


def valider_url_http(valeur) -> str:
    """N'accepte qu'une URL http(s) sans espace ni guillemet."""
    valeur = str(valeur or "").strip()
    parsed = urlparse(valeur)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL invalide : seuls http:// et https:// sont acceptes")
    if any(c in valeur for c in ' \t\r\n"\'<>`'):
        raise ValueError("URL invalide : caracteres interdits")
    return valeur


def construire_media_html(cfg) -> str:
    """HTML du média hero, construit uniquement depuis des valeurs validées."""
    if not cfg.get("has_video"):
        return (
            '<img src="https://images.unsplash.com/photo-1581092160607-ee22621dd758'
            '?auto=format&fit=crop&w=1200&q=80" '
            'srcset="https://images.unsplash.com/photo-1581092160607-ee22621dd758'
            '?auto=format&fit=crop&w=640&q=80 640w, '
            'https://images.unsplash.com/photo-1581092160607-ee22621dd758'
            '?auto=format&fit=crop&w=1200&q=80 1200w" '
            'sizes="(max-width: 1024px) 100vw, 50vw" width="1200" height="675" '
            'alt="Illustration" class="w-full h-full object-cover">'
        )
    if str(cfg.get("v_type", "1")) == "1":
        video_id = valider_youtube_id(cfg.get("v_media", ""))
        return (
            f'<iframe class="w-full h-full" title="Video de presentation" '
            f'src="https://www.youtube-nocookie.com/embed/{video_id}" '
            f'loading="lazy" allowfullscreen></iframe>'
        )
    url = valider_url_http(cfg.get("v_media", ""))
    return (
        f'<video controls class="w-full h-full object-cover">'
        f'<source src="{esc(url)}" type="video/mp4"></video>'
    )


def ecrire_atomique(chemin: str, contenu: str) -> None:
    """Écrit un fichier de façon atomique (temporaire + os.replace)."""
    dossier = os.path.dirname(os.path.abspath(chemin))
    os.makedirs(dossier, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dossier, prefix=".tmp-", suffix=".html")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(contenu)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, chemin)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# =========================================================
# CONTENU : FALLBACK LOCAL + VALIDATION DE LA REPONSE IA
# =========================================================
def contenu_fallback(nom, activite, zone) -> dict:
    """Contenu de secours 100 % local, sans aucun appel réseau."""
    villes = [c.strip() for c in str(zone or "").split(",") if c.strip()][:5]
    if not villes:
        villes = ["Lyon", "Villeurbanne", "Vénissieux", "Bron", "Métropole"]
    return {
        "meta_title": f"{activite} - {nom} a {villes[0]}",
        "meta_description": f"Prestations de {nom}, expert {activite} a {zone}. Devis gratuit sous 24h.",
        "hero_h1": f"{activite} de reference a {villes[0]} - {nom}",
        "hero_sous_titre": "Interventions rapides, travail soigne et devis transparent sans surprise.",
        "services": [
            {"icon": "wrench", "titre": "Intervention & Diagnostic",
             "desc": "Etude detaillee de votre projet et deplacement rapide."},
            {"icon": "shield-check", "titre": "Prestation Garantie",
             "desc": "Travaux realises selon les normes professionnelles."},
            {"icon": "sparkles", "titre": "Suivi Personnalise",
             "desc": "Accompagnement de bout en bout et service apres-vente dedie."},
        ],
        "communes": villes,
        "faq": [
            {"q": "Comment obtenir un devis ?", "r": "Remplissez le formulaire ou contactez-nous par telephone."},
            {"q": "Quels sont les delais ?", "r": "Nous repondons sous 24h ouvrees."},
            {"q": "Quelle est votre zone d'intervention ?", "r": "Sur tout le secteur mentionne sur la page."},
        ],
    }


def _texte_valide(valeur, defaut: str, max_len: int) -> str:
    if isinstance(valeur, str) and valeur.strip():
        return valeur.strip()[:max_len]
    return defaut


def valider_contenu_ia(data, fallback: dict) -> dict:
    """Valide la réponse IA champ par champ ; repli local par champ invalide."""
    if not isinstance(data, dict):
        return dict(fallback)
    sortie = {
        "meta_title": _texte_valide(data.get("meta_title"), fallback["meta_title"], 120),
        "meta_description": _texte_valide(data.get("meta_description"), fallback["meta_description"], 300),
        "hero_h1": _texte_valide(data.get("hero_h1"), fallback["hero_h1"], 200),
        "hero_sous_titre": _texte_valide(data.get("hero_sous_titre"), fallback["hero_sous_titre"], 400),
    }

    services = []
    if isinstance(data.get("services"), list):
        for item in data["services"][:6]:
            if not isinstance(item, dict):
                continue
            titre = _texte_valide(item.get("titre"), "", 120)
            desc = _texte_valide(item.get("desc"), "", 500)
            if titre and desc:
                services.append({
                    "icon": valider_icone(item.get("icon")),
                    "titre": titre,
                    "desc": desc,
                })
    for item in fallback["services"]:
        if len(services) >= 3:
            break
        services.append(dict(item))
    sortie["services"] = services

    communes = []
    if isinstance(data.get("communes"), list):
        for item in data["communes"][:10]:
            if isinstance(item, str) and item.strip():
                communes.append(item.strip()[:80])
    sortie["communes"] = communes or list(fallback["communes"])

    faq = []
    if isinstance(data.get("faq"), list):
        for item in data["faq"][:6]:
            if not isinstance(item, dict):
                continue
            q = _texte_valide(item.get("q"), "", 200)
            r = _texte_valide(item.get("r"), "", 800)
            if q and r:
                faq.append({"q": q, "r": r})
    for item in fallback["faq"]:
        if len(faq) >= 3:
            break
        faq.append(dict(item))
    sortie["faq"] = faq
    return sortie


def appeler_ia(nom, activite, zone, atouts):
    """Contenu IA si une clé est configurée, sinon fallback sans réseau."""
    fallback = contenu_fallback(nom, activite, zone)
    if not NVIDIA_API_KEY or client is None:
        print("  [IA] Pas de cle API -> fallback local (aucun appel reseau)")
        return fallback

    prompt = f"""Tu es le lead copywriter d'A.B SOLUTIONS.
Génère le contenu commercial et SEO pour :
- Entreprise : {nom}
- Métier : {activite}
- Zone : {zone}
- Atouts : {atouts}

RÈGLE ABSOLUE : N'utilise AUCUN guillemet double à l'intérieur de tes phrases. Réponds STRICTEMENT en JSON :
{{
  "meta_title": "Titre SEO < 60 car avec Métier, Nom et Ville",
  "meta_description": "Meta description incitative < 150 car",
  "hero_h1": "Titre H1 percutant avec mot-clé métier et commune",
  "hero_sous_titre": "Deux phrases rassurantes et directes sur les garanties et le devis gratuit",
  "services": [
    {{"icon": "wrench", "titre": "Prestation 1", "desc": "Description concise en 2 phrases."}},
    {{"icon": "shield-check", "titre": "Prestation 2", "desc": "Description concise en 2 phrases."}},
    {{"icon": "sparkles", "titre": "Prestation 3", "desc": "Description concise en 2 phrases."}}
  ],
  "communes": ["Lyon", "Villeurbanne", "Vénissieux", "Bron", "Métropole"],
  "faq": [
    {{"q": "Comment obtenir un devis gratuit ?", "r": "Contactez-nous via le formulaire en ligne ou par téléphone."}},
    {{"q": "Quelles sont les garanties offertes ?", "r": "Nos prestations sont conformes aux normes et garanties."}},
    {{"q": "Quelle est votre zone d'intervention ?", "r": "Nous couvrons l'ensemble des communes indiquées."}}
  ]
}}"""

    try:
        res = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Tu réponds uniquement en JSON valide."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        texte = res.choices[0].message.content or ""
        match = re.search(r"\{.*\}", texte, re.DOTALL)
        if match:
            texte = match.group(0)
        data = json.loads(texte, strict=False)
        print(f"  [IA] Contenu genere par {MODEL} (valide champ par champ)")
        return valider_contenu_ia(data, fallback)
    except Exception as e:
        print(f"  [IA] Echec ({type(e).__name__}) -> fallback local")
        return fallback


# =========================================================
# GENERATION DE BLOC LIBRE
# =========================================================
def _barre_deplacement() -> str:
    return """
        <div class="flex justify-between items-center mb-4">
          <span class="drag-handle-bar px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-bold border border-slate-700 flex items-center gap-1.5 shadow">
            <i data-lucide="grip-vertical" class="w-3.5 h-3.5 text-indigo-400"></i> Glisser pour deplacer
          </span>
          <div class="flex gap-1">
            <button type="button" onclick="deplacerBlocSec(this, -1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Monter">&#9650;</button>
            <button type="button" onclick="deplacerBlocSec(this, 1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Descendre">&#9660;</button>
          </div>
        </div>"""


def creer_bloc_libre(contenu, raw: bool = False, production: bool = False) -> str:
    """Bloc libre : échappé par défaut, HTML brut seulement si raw=True."""
    if not contenu or not str(contenu).strip():
        return ""
    if raw:
        corps = str(contenu)
    else:
        corps = (
            '<div class="p-8 text-slate-200 whitespace-pre-wrap">'
            + esc(contenu)
            + "</div>"
        )
    barre = "" if production else _barre_deplacement()
    return f"""
    <section class="section-draggable inspect-node relative z-10 py-16 border-t border-slate-800 group">
      <div class="max-w-5xl mx-auto px-4 flex flex-col items-center">
        {barre}
        <div class="resizable-box w-full rounded-3xl overflow-hidden border border-slate-800 shadow-2xl">
          {corps}
        </div>
      </div>
    </section>"""


# =========================================================
# EXPORT PRODUCTION NETTOYE
# =========================================================
def nettoyer_export_production(page_html: str) -> str:
    """Retire l'éditeur, l'inspecteur et les scripts d'édition.

    Les zones d'édition du template sont délimitées par des marqueurs
    EDITOR:START / EDITOR:END (commentaires HTML ou JS). Le script
    html2pdf n'est conservé que si le simulateur de devis est présent.
    """
    sortie = re.sub(
        r"<!--\s*EDITOR:START\s*-->.*?<!--\s*EDITOR:END\s*-->",
        "", page_html, flags=re.DOTALL,
    )
    sortie = re.sub(
        r"/\*\s*EDITOR:START\s*\*/.*?/\*\s*EDITOR:END\s*\*/",
        "", sortie, flags=re.DOTALL,
    )
    # Filet de sécurité : aucun reste d'outil d'édition.
    sortie = re.sub(r'<script[^>]+src="[^"]*sortable[^"]*"[^>]*></script>', "", sortie, flags=re.I)
    if 'id="simulateur"' not in sortie:
        sortie = re.sub(r'<script[^>]+src="[^"]*html2pdf[^"]*"[^>]*></script>', "", sortie, flags=re.I)
        sortie = re.sub(r"/\*\s*SIMULATEUR:START\s*\*/.*?/\*\s*SIMULATEUR:END\s*\*/",
                        "", sortie, flags=re.DOTALL)
    else:
        sortie = sortie.replace("/* SIMULATEUR:START */", "").replace("/* SIMULATEUR:END */", "")
    sortie = re.sub(r'<script[^>]*data-studio-token[^>]*>.*?</script>', "", sortie, flags=re.DOTALL)
    classes_editeur = {"section-draggable", "inspect-node", "inspect-card",
                       "resizable-box", "drag-handle-bar"}

    def _nettoyer_classes(match):
        gardees = [c for c in match.group(1).split() if c not in classes_editeur]
        return 'class="' + " ".join(gardees) + '"'

    sortie = re.sub(r'class="([^"]*)"', _nettoyer_classes, sortie)
    return sortie


def generer_mentions_legales(cfg) -> str:
    """Page mentions légales + confidentialité (modèle à compléter)."""
    nom = esc(cfg.get("nom", ""))
    adresse = esc(cfg.get("adresse", ""))
    email = esc(cfg.get("email", ""))
    tel = esc(cfg.get("tel", ""))
    activite = esc(cfg.get("activite", ""))
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, follow">
  <title>Mentions légales — {nom}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto;
           padding: 0 1rem; line-height: 1.6; color: #1e293b; }}
    h1, h2 {{ color: #0f172a; }}
    .a-completer {{ background: #fef9c3; padding: 0 .3em; border-radius: .25em; }}
  </style>
</head>
<body>
  <h1>Mentions légales</h1>
  <p><strong>Éditeur du site :</strong> {nom} — {activite}<br>
  Adresse : {adresse}<br>
  Téléphone : {tel}<br>
  Email : {email}<br>
  SIRET : <span class="a-completer">[à compléter]</span> —
  TVA : <span class="a-completer">[à compléter, ex. non applicable art. 293 B du CGI]</span></p>
  <p><strong>Directeur de la publication :</strong>
  <span class="a-completer">[à compléter]</span></p>
  <p><strong>Hébergement :</strong>
  <span class="a-completer">[nom, adresse et téléphone de l'hébergeur à compléter]</span></p>

  <h2>Politique de confidentialité</h2>
  <p>Les informations transmises via le formulaire de contact (nom,
  téléphone, commune, description du projet) servent uniquement à
  répondre à votre demande de devis. Elles ne sont ni cédées ni vendues.
  Conformément au RGPD, vous pouvez demander l'accès, la rectification
  ou la suppression de vos données en écrivant à {email}.</p>
  <p>Ce site ne dépose pas de cookie de suivi publicitaire.
  <span class="a-completer">[Adapter si des outils de mesure d'audience sont ajoutés.]</span></p>

  <p><a href="index.html">Retour à l'accueil</a></p>
</body>
</html>
"""


# =========================================================
# COMPILATION DE LA PAGE
# =========================================================
def compiler_site(cfg) -> dict:
    """Génère la page + les mentions légales. Retourne les noms de fichiers."""
    chemin_tpl = os.path.join(BASE_DIR, "template_pro.html")
    with open(chemin_tpl, "r", encoding="utf-8") as f:
        page = f.read()

    nom = str(cfg.get("nom", "")).strip()
    activite = str(cfg.get("activite", "")).strip()
    zone = str(cfg.get("zone", "")).strip()
    tel = str(cfg.get("tel", "")).strip()
    email = str(cfg.get("email", "")).strip()
    adresse = str(cfg.get("adresse", "")).strip()
    production = bool(cfg.get("export_production"))
    blocks_raw = bool(cfg.get("blocks_raw"))

    color_hex = valider_couleur(cfg.get("color_hex"))
    tpl_id = str(cfg.get("template_id", "1"))
    if tpl_id not in STYLES_THEMES:
        tpl_id = "1"
    css_theme_base, theme_class = STYLES_THEMES[tpl_id]

    # Contenu re-validé ici aussi : compiler_site ne fait confiance à personne.
    data = valider_contenu_ia(cfg.get("data"), contenu_fallback(nom, activite, zone))

    media_html = construire_media_html(cfg)
    hero_h1 = esc(data["hero_h1"])
    hero_st = esc(data["hero_sous_titre"])
    tel_affiche = esc(tel)
    tel_lien = esc(tel_href(tel))

    if tpl_id == "1":  # Dark Minimalist
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-20 pb-28 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div class="border-b border-slate-800 pb-16 mb-16">
            <span class="text-xs uppercase font-mono tracking-widest text-indigo-400 mb-6 block">&bull; ARCHITECTURE DIGITALE &bull;</span>
            <h1 class="text-5xl sm:text-7xl lg:text-8xl font-black text-white tracking-tighter leading-[0.95] mb-8">{hero_h1}</h1>
            <p class="text-xl sm:text-2xl text-slate-400 font-light max-w-3xl leading-relaxed mb-10">{hero_st}</p>
            <div class="flex flex-wrap items-center gap-4">
              <a href="#contact" class="px-8 py-4 rounded-xl bg-white text-black font-extrabold text-sm hover:bg-slate-200 transition">Consulter l'agence</a>
              <a href="tel:{tel_lien}" class="px-8 py-4 rounded-xl border border-slate-800 text-white font-mono text-sm hover:border-slate-600 transition">{tel_affiche}</a>
            </div>
          </div>
          <div class="w-full aspect-[21/9] rounded-3xl overflow-hidden border border-slate-800 shadow-2xl">{media_html}</div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    elif tpl_id == "3":  # Bento Grid
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-16 pb-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div class="grid lg:grid-cols-3 gap-6">
            <div class="lg:col-span-2 p-10 sm:p-14 rounded-3xl bg-slate-900 border border-slate-800 flex flex-col justify-between">
              <div>
                <span class="px-3.5 py-1.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 text-xs font-bold inline-block mb-6">Expertise Certifiee</span>
                <h1 class="text-4xl sm:text-6xl font-black text-white tracking-tight leading-tight mb-6">{hero_h1}</h1>
                <p class="text-base sm:text-lg text-slate-400 leading-relaxed mb-8">{hero_st}</p>
              </div>
              <div class="flex items-center gap-4">
                <a href="#contact" class="px-7 py-3.5 rounded-2xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-sm shadow-lg transition">Devis Immediat</a>
                <a href="tel:{tel_lien}" class="px-7 py-3.5 rounded-2xl bg-slate-800 text-white font-bold text-sm border border-slate-700">{tel_affiche}</a>
              </div>
            </div>
            <div class="p-6 rounded-3xl bg-slate-900 border border-slate-800 flex flex-col justify-center">
              <div class="aspect-square rounded-2xl overflow-hidden shadow-2xl">{media_html}</div>
            </div>
          </div>
        </section>"""
        services_container = "bento-grid"

    elif tpl_id == "5":  # Neo-Brutalisme
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-16 pb-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div class="p-10 sm:p-14 rounded-2xl border-[3px] border-black bg-white shadow-[8px_8px_0px_#000] mb-8">
            <span class="px-3 py-1 bg-yellow-300 border-2 border-black font-black text-xs uppercase mb-6 inline-block">Artisan Verifie &amp; Decennale</span>
            <h1 class="text-4xl sm:text-6xl font-black text-slate-950 tracking-tight leading-none mb-6">{hero_h1}</h1>
            <p class="text-base sm:text-lg text-slate-700 font-medium max-w-2xl mb-8">{hero_st}</p>
            <div class="flex flex-wrap items-center gap-4">
              <a href="#contact" class="px-7 py-3.5 bg-black text-white font-black text-sm border-2 border-black hover:bg-slate-800 transition shadow-[4px_4px_0px_#fde047]">Demander une etude</a>
              <a href="tel:{tel_lien}" class="px-7 py-3.5 bg-white text-black font-black text-sm border-2 border-black shadow-[4px_4px_0px_#000]">{tel_affiche}</a>
            </div>
          </div>
          <div class="rounded-2xl border-[3px] border-black overflow-hidden shadow-[8px_8px_0px_#000] aspect-video">{media_html}</div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    elif tpl_id == "6":  # Luxe
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-24 pb-28 px-4 max-w-5xl mx-auto text-center">
          <span class="text-xs uppercase tracking-[0.3em] text-amber-500/80 mb-6 block font-sans">Excellence &amp; Savoir-Faire</span>
          <h1 class="text-4xl sm:text-6xl lg:text-7xl font-normal text-stone-100 leading-tight mb-8">{hero_h1}</h1>
          <div class="w-16 h-px bg-amber-500/40 mx-auto mb-8"></div>
          <p class="text-base sm:text-lg text-stone-400 font-light max-w-2xl mx-auto mb-10 leading-relaxed font-sans">{hero_st}</p>
          <div class="flex justify-center gap-4 mb-16 font-sans">
            <a href="#contact" class="px-8 py-3.5 rounded-full border border-amber-500/50 text-amber-400 hover:bg-amber-500/10 transition text-xs uppercase tracking-widest font-semibold">Prendre Rendez-vous</a>
          </div>
          <div class="rounded-3xl overflow-hidden border border-stone-800 shadow-2xl aspect-video max-w-3xl mx-auto">{media_html}</div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    else:  # 2, 4, 7, 8 -> grille standard 2 colonnes
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-16 pb-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div class="grid lg:grid-cols-2 items-center gap-12">
            <div>
              <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-bold bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 mb-6 backdrop-blur-md">
                <i data-lucide="shield-check" class="w-4 h-4"></i> Devis gratuit 24h &bull; Garantie pro
              </div>
              <h1 class="text-4xl sm:text-5xl lg:text-7xl font-black text-white tracking-tight leading-[1.1] mb-6">{hero_h1}</h1>
              <p class="text-lg text-slate-300 mb-8 leading-relaxed max-w-2xl">{hero_st}</p>
              <div class="flex flex-col sm:flex-row items-center gap-4">
                <a href="#contact" class="w-full sm:w-auto px-8 py-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-extrabold shadow-xl text-center">Demander une etude gratuite</a>
                <a href="tel:{tel_lien}" class="w-full sm:w-auto px-8 py-4 rounded-xl bg-slate-800 border border-slate-700 text-white font-bold flex items-center justify-center gap-2">
                  <i data-lucide="phone" class="w-4 h-4 text-indigo-400"></i> {tel_affiche}
                </a>
              </div>
            </div>
            <div class="w-full flex justify-center">
              <div class="relative rounded-3xl overflow-hidden border border-slate-800 shadow-2xl w-full aspect-video bg-black">{media_html}</div>
            </div>
          </div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    # --- Simulateur de devis ---
    if cfg.get("has_simulateur"):
        nav_link_simul = '<a href="#simulateur" class="hover:text-indigo-400 transition">Simulateur &amp; PDF</a>'
        barre = "" if production else _barre_deplacement()
        section_simul = f"""
    <section id="simulateur" class="section-draggable relative z-10 py-20 bg-slate-900/60 border-t border-slate-800 group">
      <div class="max-w-4xl mx-auto px-4">
        {barre}
        <div class="text-center mb-16">
          <span class="text-xs uppercase font-extrabold tracking-widest text-indigo-400 mb-3 block">Chiffrage immediat</span>
          <h2 class="text-3xl sm:text-5xl font-black text-white mb-4">Simulateur de Devis Express</h2>
          <p class="text-slate-400">Configurez votre projet et telechargez une estimation detaillee en PDF.</p>
        </div>
        <div class="inspect-card brutal-card luxury-card bg-slate-900 border border-slate-800 rounded-3xl p-8 sm:p-10 shadow-2xl">
          <form id="devisForm" onchange="recalculerDevis()">
            <div class="mb-8">
              <label class="block font-bold text-sm text-white mb-3">1. Choisissez votre formule de base :</label>
              <div class="grid sm:grid-cols-3 gap-3">
                <label class="p-4 rounded-xl border border-slate-800 cursor-pointer flex items-center gap-3">
                  <input type="radio" name="prestation" value="250" checked class="accent-indigo-600">
                  <div><div class="font-bold text-sm text-white">Essentiel</div><div class="text-xs text-slate-400">250 &euro;</div></div>
                </label>
                <label class="p-4 rounded-xl border border-slate-800 cursor-pointer flex items-center gap-3">
                  <input type="radio" name="prestation" value="550" class="accent-indigo-600">
                  <div><div class="font-bold text-sm text-white">Complet</div><div class="text-xs text-slate-400">550 &euro;</div></div>
                </label>
                <label class="p-4 rounded-xl border border-slate-800 cursor-pointer flex items-center gap-3">
                  <input type="radio" name="prestation" value="950" class="accent-indigo-600">
                  <div><div class="font-bold text-sm text-white">Cle en main</div><div class="text-xs text-slate-400">950 &euro;</div></div>
                </label>
              </div>
            </div>
            <div class="mb-8">
              <label class="block font-bold text-sm text-white mb-3">2. Options complementaires :</label>
              <div class="grid sm:grid-cols-2 gap-3">
                <label class="p-4 rounded-xl border border-slate-800 cursor-pointer flex items-center gap-3">
                  <input type="checkbox" name="options" value="150" class="accent-indigo-600 rounded">
                  <span class="text-sm text-white">Intervention d'urgence 24h (+150 &euro;)</span>
                </label>
                <label class="p-4 rounded-xl border border-slate-800 cursor-pointer flex items-center gap-3">
                  <input type="checkbox" name="options" value="180" class="accent-indigo-600 rounded">
                  <span class="text-sm text-white">Garantie &amp; SAV prolonge (+180 &euro;)</span>
                </label>
              </div>
            </div>
            <div class="pt-6 border-t border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-6">
              <div>
                <span class="text-xs text-slate-400 block">Total estimatif :</span>
                <span id="totalEstime" class="text-3xl font-black text-indigo-400">250 &euro;</span>
              </div>
              <div class="flex items-center gap-3 w-full sm:w-auto">
                <input type="text" id="pdfNomClient" placeholder="Nom pour le devis" class="px-4 py-2.5 rounded-xl bg-slate-800 border border-slate-700 text-xs text-white focus:outline-none">
                <button type="button" onclick="telechargerPDF()" class="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs shadow-lg transition flex items-center gap-2 brutal-btn">
                  <i data-lucide="download" class="w-4 h-4"></i> Telecharger PDF
                </button>
              </div>
            </div>
          </form>
        </div>
      </div>
    </section>"""
    else:
        nav_link_simul = ""
        section_simul = ""

    # --- Cartes services (tout est échappé) ---
    cards_services = ""
    for s in data["services"]:
        cards_services += f"""
        <div class="inspect-card brutal-card luxury-card p-8 rounded-3xl bg-slate-900 border border-slate-800 hover:border-indigo-500/50 transition">
          <div class="w-14 h-14 rounded-2xl bg-indigo-500/10 text-indigo-400 flex items-center justify-center mb-6">
            <i data-lucide="{esc(valider_icone(s.get('icon')))}" class="w-7 h-7"></i>
          </div>
          <h3 class="text-xl font-bold text-white mb-3">{esc(s.get('titre', ''))}</h3>
          <p class="text-slate-400 text-sm leading-relaxed">{esc(s.get('desc', ''))}</p>
        </div>"""

    communes_badges = "".join(
        f'<span class="px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs font-bold text-white">{esc(c)}</span>'
        for c in data["communes"]
    )

    faq_html = ""
    for item in data["faq"]:
        faq_html += f"""
        <div class="inspect-card brutal-card luxury-card bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h3 class="font-bold text-white text-lg mb-2 flex items-center gap-2">
            <i data-lucide="help-circle" class="w-5 h-5 text-indigo-400"></i> {esc(item.get('q', ''))}
          </h3>
          <p class="text-slate-400 text-sm pl-7 leading-relaxed">{esc(item.get('r', ''))}</p>
        </div>"""

    ville_seule = zone.split(",")[0].strip()
    slug = slugify(nom)
    nom_fichier = f"site_{slug}.html"
    mentions_fichier = f"mentions-legales-{slug}.html"

    schema_data = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": nom,
        "telephone": tel,
        "email": email,
        "address": {"@type": "PostalAddress", "streetAddress": adresse},
        "description": data["meta_description"],
        "areaServed": data["communes"],
    }
    # Neutralise toute sortie de la balise <script> via le JSON-LD.
    schema_json = json.dumps(schema_data, ensure_ascii=False).replace("</", "<\\/")

    remplacements = {
        "{{META_TITLE}}":               esc(data["meta_title"]),
        "{{META_DESCRIPTION}}":         esc(data["meta_description"]),
        "{{SCHEMA_JSON}}":              schema_json,
        "{{NOM_ENTREPRISE}}":           esc(nom),
        "{{NOM_ENTREPRISE_JS}}":        json.dumps(nom, ensure_ascii=False).replace("</", "<\\/"),
        "{{INITIALES}}":                esc(get_initials(nom)),
        "{{ACTIVITE}}":                 esc(activite),
        "{{ZONE_GEO}}":                 esc(zone),
        "{{ZONE_VILLE}}":               esc(ville_seule),
        "{{TELEPHONE}}":                tel_affiche,
        "{{TELEPHONE_HREF}}":           tel_lien,
        "{{EMAIL}}":                    esc(email),
        "{{ADRESSE}}":                  esc(adresse),
        "{{COLOR_HEX}}":                color_hex,
        "{{CSS_THEME_BASE}}":           css_theme_base,
        "{{THEME_CLASS}}":              theme_class,
        "{{HERO_STRUCTURE_HTML}}":      hero_structure,
        "{{SERVICES_CONTAINER_CLASS}}": services_container,
        "{{SECTION_PRESTATIONS_TITLE}}": "Nos Prestations",
        "{{NAV_LINK_SIMULATEUR}}":      nav_link_simul,
        "{{SECTION_SIMULATEUR}}":       section_simul,
        "{{CUSTOM_BLOCK_1}}":           creer_bloc_libre(cfg.get("block1"), blocks_raw, production),
        "{{CUSTOM_BLOCK_2}}":           creer_bloc_libre(cfg.get("block2"), blocks_raw, production),
        "{{CUSTOM_BLOCK_3}}":           creer_bloc_libre(cfg.get("block3"), blocks_raw, production),
        "{{CUSTOM_BLOCK_4}}":           creer_bloc_libre(cfg.get("block4"), blocks_raw, production),
        "{{CUSTOM_BLOCK_5}}":           creer_bloc_libre(cfg.get("block5"), blocks_raw, production),
        "{{CARDS_SERVICES}}":           cards_services,
        "{{COMMUNES_BADGES}}":          communes_badges,
        "{{FAQ_ACCORDIONS}}":           faq_html,
        "{{MENTIONS_URL}}":             mentions_fichier,
    }
    for cle, valeur in remplacements.items():
        page = page.replace(cle, str(valeur))

    if production:
        page = nettoyer_export_production(page)

    dossier_sortie = cfg.get("output_dir") or BASE_DIR
    ecrire_atomique(os.path.join(dossier_sortie, mentions_fichier),
                    generer_mentions_legales(cfg))
    ecrire_atomique(os.path.join(dossier_sortie, nom_fichier), page)
    return {
        "filename": nom_fichier,
        "mentions_filename": mentions_fichier,
        "production": production,
    }


def compiler_page(cfg) -> str:
    """Compatibilité : retourne uniquement le nom du fichier généré."""
    return compiler_site(cfg)["filename"]


# =========================================================
# PROTECTION DES POST (jeton + Host/Origin)
# =========================================================
def _hotes_autorises(port: int) -> set:
    return {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}",
            "127.0.0.1", "localhost", "[::1]"}


def verifier_requete_post(headers, token: str = None, port: int = None):
    """Retourne (ok, code_http, message). headers : mapping ou Message."""
    if hasattr(headers, "items"):
        entetes = {str(k).lower(): str(v) for k, v in headers.items()}
    else:
        entetes = {}
    token = STUDIO_TOKEN if token is None else token
    port = PORT if port is None else port

    host = entetes.get("host", "").strip().lower()
    if host not in _hotes_autorises(port):
        return False, 403, "Hote non autorise (studio local uniquement)"

    origin = entetes.get("origin", "").strip()
    if origin and origin.lower() not in {f"http://{h}" for h in _hotes_autorises(port)}:
        return False, 403, "Origine non autorisee"

    fourni = entetes.get("x-studio-token", "")
    if not fourni or not hmac.compare_digest(
        hashlib.sha256(fourni.encode()).hexdigest(),
        hashlib.sha256(str(token).encode()).hexdigest(),
    ):
        return False, 401, "Jeton local manquant ou invalide"

    type_contenu = entetes.get("content-type", "").split(";")[0].strip().lower()
    if type_contenu != "application/json":
        return False, 415, "Content-Type application/json requis"

    return True, 200, ""


# =========================================================
# HANDLER HTTP
# =========================================================
class StudioHandler(http.server.SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    # -------- GET --------
    def do_GET(self):
        if self.path in ("", "/"):
            self.path = "/studio.html"

        clean_path = unquote(self.path.split("?")[0].split("#")[0])
        _, ext = os.path.splitext(clean_path)
        if ext and ext.lower() not in ALLOWED_EXT:
            self.send_error(403, "Acces refuse")
            return

        # Pages HTML : servies avec le jeton local injecté (jamais écrit
        # sur le disque, retiré avant sauvegarde et en export production).
        if ext.lower() in {".html", ".htm"}:
            chemin = os.path.normpath(os.path.join(BASE_DIR, clean_path.lstrip("/")))
            if os.path.commonpath([BASE_DIR, chemin]) != BASE_DIR or not os.path.isfile(chemin):
                self.send_error(404, "Page introuvable")
                return
            with open(chemin, "rb") as f:
                corps = f.read()
            injection = (
                f'<script data-studio-token>window.__STUDIO_TOKEN__ = '
                f'{json.dumps(STUDIO_TOKEN)};</script>'
            ).encode("utf-8")
            if b"</body>" in corps:
                corps = corps.replace(b"</body>", injection + b"</body>", 1)
            else:
                corps += injection
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corps)
            return

        return super().do_GET()

    # -------- POST --------
    def do_POST(self):
        chemin = self.path.split("?")[0]
        if chemin not in {"/api/generer", "/api/sauvegarder"}:
            self.send_error(404)
            return

        ok, code, message = verifier_requete_post(self.headers)
        if not ok:
            self._json_response(code, {"success": False, "error": message})
            return

        try:
            length = int(self.headers.get("content-length", ""))
        except (TypeError, ValueError):
            self._json_response(411, {"success": False, "error": "Content-Length requis"})
            return
        if length <= 0:
            self._json_response(400, {"success": False, "error": "Corps de requete vide"})
            return
        if length > MAX_BODY_BYTES:
            self._json_response(413, {"success": False, "error": "Requete trop volumineuse"})
            return

        try:
            req = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(req, dict):
                raise ValueError("Objet JSON attendu")
            if chemin == "/api/generer":
                self._handle_generer(req)
            else:
                self._handle_sauvegarder(req)
        except ValueError as e:
            self._json_response(400, {"success": False, "error": str(e)})
        except Exception as e:  # ne pas fuiter de détails internes au client
            print(f"  [ERREUR] {type(e).__name__}: {e}")
            self._json_response(500, {"success": False, "error": "Erreur interne du studio"})

    # -------- API GENERER --------
    def _handle_generer(self, req):
        for champ in ("nom", "activite", "zone", "tel"):
            if not str(req.get(champ, "")).strip():
                raise ValueError(f"Champ requis manquant : {champ}")

        data = appeler_ia(req["nom"], req["activite"], req["zone"], req.get("atouts", ""))
        cfg = {
            "nom": req["nom"],
            "activite": req["activite"],
            "zone": req["zone"],
            "atouts": req.get("atouts", ""),
            "tel": req["tel"],
            "email": req.get("email", ""),
            "adresse": req.get("adresse", ""),
            "template_id": req.get("template_id", "1"),
            "color_hex": req.get("color_hex", "#6366f1"),
            "has_video": bool(req.get("has_video")),
            "v_type": req.get("v_type", "1"),
            "v_media": req.get("v_media", ""),
            "has_simulateur": bool(req.get("has_simulateur", True)),
            "export_production": bool(req.get("export_production")),
            "blocks_raw": bool(req.get("blocks_raw")),
            "block1": req.get("block1", ""),
            "block2": req.get("block2", ""),
            "block3": req.get("block3", ""),
            "block4": req.get("block4", ""),
            "block5": req.get("block5", ""),
            "data": data,
        }
        resultat = compiler_site(cfg)
        self._json_response(200, {"success": True, **resultat})

    # -------- API SAUVEGARDER --------
    def _handle_sauvegarder(self, req):
        nom_fichier = sanitize_filename(req.get("filename", "site.html"))
        if nom_fichier.lower() in FICHIERS_RESERVES:
            raise ValueError("Ce fichier du studio ne peut pas etre ecrase")
        contenu = req.get("html")
        if not isinstance(contenu, str) or not contenu.strip():
            raise ValueError("Contenu HTML manquant")
        # Le jeton injecté à la volée ne doit jamais être persisté.
        contenu = re.sub(
            r'<script[^>]*data-studio-token[^>]*>.*?</script>',
            "", contenu, flags=re.DOTALL,
        )
        chemin_fichier = os.path.join(BASE_DIR, nom_fichier)
        if os.path.commonpath([os.path.abspath(BASE_DIR),
                               os.path.abspath(chemin_fichier)]) != os.path.abspath(BASE_DIR):
            raise ValueError("Chemin de fichier non autorise")
        ecrire_atomique(chemin_fichier, contenu)
        self._json_response(200, {"success": True, "filename": nom_fichier})

    # -------- Helper JSON --------
    def _json_response(self, code, payload):
        corps = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    # -------- Logging silencieux --------
    def log_message(self, fmt, *args):
        premier = str(args[0]) if args else ""
        if "/api/" in premier:
            print(f"  [HTTP] {premier}")


# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    print("=" * 65)
    print(f"  A.B SOLUTIONS STUDIO — http://127.0.0.1:{PORT}")
    print(f"  Dossier de travail : {BASE_DIR}")
    print(f"  Modele IA : {MODEL}")
    print(f"  Cle API : {'OK' if NVIDIA_API_KEY else 'MANQUANTE (fallback actif)'}")
    print("  POST proteges par jeton local + controle Host/Origin.")
    print("=" * 65)

    with ThreadingHTTPServer(("127.0.0.1", PORT), StudioHandler) as httpd:
        try:
            webbrowser.open(f"http://127.0.0.1:{PORT}")
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nFermeture du studio.")
