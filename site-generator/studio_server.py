# -*- coding: utf-8 -*-
"""
A.B SOLUTIONS STUDIO — Serveur local de generation de sites
Architecture multi-templates avec IA NVIDIA Nemotron.
"""

import http.server
import json
import os
import re
import unicodedata
import webbrowser
from http.server import ThreadingHTTPServer

from dotenv import load_dotenv
from openai import OpenAI

# =========================================================
# CHARGEMENT DE LA CONFIGURATION (.env)
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "studio.env"))

PORT = int(os.getenv("PORT", "8080"))
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3-super-120b-a12b")

if not NVIDIA_API_KEY:
    print("[ATTENTION] Cle NVIDIA_API_KEY absente du fichier studio.env")
    print("Le generateur basculera automatiquement sur le mode fallback.\n")

client = OpenAI(base_url=NVIDIA_BASE_URL, api_key=NVIDIA_API_KEY or "sk-none")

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


# =========================================================
# APPEL IA
# =========================================================
def appeler_ia(nom, activite, zone, atouts):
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
        print(f"  [IA] Contenu genere par {MODEL}")
        return data
    except Exception as e:
        print(f"  [IA] Echec ({type(e).__name__}) -> fallback local")
        villes = [c.strip() for c in zone.split(",") if c.strip()][:5]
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


# =========================================================
# GENERATION DE BLOC LIBRE
# =========================================================
def creer_bloc_libre(html_content):
    if not html_content or not html_content.strip():
        return ""
    return f"""
    <section class="section-draggable inspect-node relative z-10 py-16 border-t border-slate-800 group">
      <div class="max-w-5xl mx-auto px-4 flex flex-col items-center">
        <div class="w-full flex justify-between items-center mb-4">
          <span class="drag-handle-bar px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-bold border border-slate-700 flex items-center gap-1.5 shadow">
            <i data-lucide="grip-vertical" class="w-3.5 h-3.5 text-indigo-400"></i> Glisser pour deplacer
          </span>
          <div class="flex gap-1">
            <button onclick="deplacerBlocSec(this, -1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Monter">&#9650;</button>
            <button onclick="deplacerBlocSec(this, 1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Descendre">&#9660;</button>
          </div>
        </div>
        <div class="resizable-box w-full rounded-3xl overflow-hidden border border-slate-800 shadow-2xl">
          {html_content}
        </div>
      </div>
    </section>"""


# =========================================================
# COMPILATION DE LA PAGE
# =========================================================
def compiler_page(cfg):
    chemin_tpl = os.path.join(BASE_DIR, "template_pro.html")
    with open(chemin_tpl, "r", encoding="utf-8") as f:
        html = f.read()

    color_hex = cfg.get("color_hex", "#6366f1")
    tpl_id = cfg.get("template_id", "1")
    theme_info = STYLES_THEMES.get(tpl_id, STYLES_THEMES["1"])
    css_theme_base = theme_info[0]
    theme_class = theme_info[1]

    # --- Media Hero ---
    if cfg.get("has_video"):
        media_html = cfg.get("video_html") or ""
    else:
        media_html = '<img src="https://images.unsplash.com/photo-1581092160607-ee22621dd758?auto=format&fit=crop&w=1200&q=80" alt="Illustration" class="w-full h-full object-cover">'

    # --- Structures hero selon template ---
    hero_h1 = cfg["data"].get("hero_h1", "")
    hero_st = cfg["data"].get("hero_sous_titre", "")
    tel = cfg["tel"]

    if tpl_id == "1":  # Dark Minimalist
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-20 pb-28 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          <div class="border-b border-slate-800 pb-16 mb-16">
            <span class="text-xs uppercase font-mono tracking-widest text-indigo-400 mb-6 block">&bull; ARCHITECTURE DIGITALE &bull;</span>
            <h1 class="text-5xl sm:text-7xl lg:text-8xl font-black text-white tracking-tighter leading-[0.95] mb-8">{hero_h1}</h1>
            <p class="text-xl sm:text-2xl text-slate-400 font-light max-w-3xl leading-relaxed mb-10">{hero_st}</p>
            <div class="flex flex-wrap items-center gap-4">
              <a href="#contact" class="px-8 py-4 rounded-xl bg-white text-black font-extrabold text-sm hover:bg-slate-200 transition">Consulter l'agence</a>
              <a href="tel:{tel}" class="px-8 py-4 rounded-xl border border-slate-800 text-white font-mono text-sm hover:border-slate-600 transition">{tel}</a>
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
                <a href="tel:{tel}" class="px-7 py-3.5 rounded-2xl bg-slate-800 text-white font-bold text-sm border border-slate-700">{tel}</a>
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
            <span class="px-3 py-1 bg-yellow-300 border-2 border-black font-black text-xs uppercase mb-6 inline-block">Artisan Verifie & Decennale</span>
            <h1 class="text-4xl sm:text-6xl font-black text-slate-950 tracking-tight leading-none mb-6">{hero_h1}</h1>
            <p class="text-base sm:text-lg text-slate-700 font-medium max-w-2xl mb-8">{hero_st}</p>
            <div class="flex flex-wrap items-center gap-4">
              <a href="#contact" class="px-7 py-3.5 bg-black text-white font-black text-sm border-2 border-black hover:bg-slate-800 transition shadow-[4px_4px_0px_#fde047]">Demander une etude</a>
              <a href="tel:{tel}" class="px-7 py-3.5 bg-white text-black font-black text-sm border-2 border-black shadow-[4px_4px_0px_#000]">{tel}</a>
            </div>
          </div>
          <div class="rounded-2xl border-[3px] border-black overflow-hidden shadow-[8px_8px_0px_#000] aspect-video">{media_html}</div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    elif tpl_id == "6":  # Luxe
        hero_structure = f"""
        <section id="heroSection" class="relative z-10 pt-24 pb-28 px-4 max-w-5xl mx-auto text-center">
          <span class="text-xs uppercase tracking-[0.3em] text-amber-500/80 mb-6 block font-sans">Excellence & Savoir-Faire</span>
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
                <a href="tel:{tel}" class="w-full sm:w-auto px-8 py-4 rounded-xl bg-slate-800 border border-slate-700 text-white font-bold flex items-center justify-center gap-2">
                  <i data-lucide="phone" class="w-4 h-4 text-indigo-400"></i> {tel}
                </a>
              </div>
            </div>
            <div class="w-full flex justify-center">
              <div class="relative rounded-3xl overflow-hidden border border-slate-800 shadow-2xl w-full aspect-video bg-black">{media_html}</div>
            </div>
          </div>
        </section>"""
        services_container = "grid md:grid-cols-3 gap-8"

    # --- Simulateur (draggable + fleches fonctionnelles) ---
    if cfg.get("has_simulateur"):
        nav_link_simul = '<a href="#simulateur" class="hover:text-indigo-400 transition">Simulateur & PDF</a>'
        section_simul = """
    <section id="simulateur" class="section-draggable relative z-10 py-20 bg-slate-900/60 border-t border-slate-800 group">
      <div class="max-w-4xl mx-auto px-4">
        <div class="flex justify-between items-center mb-6">
          <span class="drag-handle-bar px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-bold border border-slate-700 flex items-center gap-1.5 shadow">
            <i data-lucide="grip-vertical" class="w-3.5 h-3.5 text-indigo-400"></i> Glisser pour deplacer
          </span>
          <div class="flex gap-1">
            <button onclick="deplacerBlocSec(this, -1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Monter">&#9650;</button>
            <button onclick="deplacerBlocSec(this, 1)" class="px-2.5 py-1 bg-slate-800 hover:bg-indigo-600 text-white rounded text-xs font-bold border border-slate-700 shadow" title="Descendre">&#9660;</button>
          </div>
        </div>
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
                  <span class="text-sm text-white">Garantie & SAV prolonge (+180 &euro;)</span>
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

    # --- Cartes services ---
    cards_services = ""
    for s in cfg["data"].get("services", []):
        cards_services += f"""
        <div class="inspect-card brutal-card luxury-card p-8 rounded-3xl bg-slate-900 border border-slate-800 hover:border-indigo-500/50 transition">
          <div class="w-14 h-14 rounded-2xl bg-indigo-500/10 text-indigo-400 flex items-center justify-center mb-6">
            <i data-lucide="{s.get('icon', 'sparkles')}" class="w-7 h-7"></i>
          </div>
          <h3 class="text-xl font-bold text-white mb-3">{s.get('titre', '')}</h3>
          <p class="text-slate-400 text-sm leading-relaxed">{s.get('desc', '')}</p>
        </div>"""

    communes_badges = "".join([
        f'<span class="px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs font-bold text-white">{c}</span>'
        for c in cfg["data"].get("communes", [])
    ])

    faq_html = ""
    for item in cfg["data"].get("faq", []):
        faq_html += f"""
        <div class="inspect-card brutal-card luxury-card bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h3 class="font-bold text-white text-lg mb-2 flex items-center gap-2">
            <i data-lucide="help-circle" class="w-5 h-5 text-indigo-400"></i> {item.get('q', '')}
          </h3>
          <p class="text-slate-400 text-sm pl-7 leading-relaxed">{item.get('r', '')}</p>
        </div>"""

    ville_seule = cfg["zone"].split(",")[0].strip()

    schema_data = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": cfg["nom"],
        "telephone": cfg["tel"],
        "email": cfg["email"],
        "address": {"@type": "PostalAddress", "streetAddress": cfg["adresse"]},
        "description": cfg["data"].get("meta_description", ""),
        "areaServed": cfg["data"].get("communes", []),
    }

    remplacements = {
        "{{META_TITLE}}":               cfg["data"].get("meta_title", cfg["nom"]),
        "{{META_DESCRIPTION}}":         cfg["data"].get("meta_description", ""),
        "{{SCHEMA_JSON}}":              json.dumps(schema_data, ensure_ascii=False),
        "{{NOM_ENTREPRISE}}":           cfg["nom"],
        "{{INITIALES}}":                get_initials(cfg["nom"]),
        "{{ACTIVITE}}":                 cfg["activite"],
        "{{ZONE_GEO}}":                 cfg["zone"],
        "{{ZONE_VILLE}}":               ville_seule,
        "{{TELEPHONE}}":                cfg["tel"],
        "{{EMAIL}}":                    cfg["email"],
        "{{ADRESSE}}":                  cfg["adresse"],
        "{{COLOR_HEX}}":                color_hex,
        "{{CSS_THEME_BASE}}":           css_theme_base,
        "{{THEME_CLASS}}":              theme_class,
        "{{HERO_STRUCTURE_HTML}}":      hero_structure,
        "{{SERVICES_CONTAINER_CLASS}}": services_container,
        "{{SECTION_PRESTATIONS_TITLE}}":"Nos Prestations",
        "{{NAV_LINK_SIMULATEUR}}":      nav_link_simul,
        "{{SECTION_SIMULATEUR}}":       section_simul,
        "{{CUSTOM_BLOCK_1}}":           creer_bloc_libre(cfg.get("block1")),
        "{{CUSTOM_BLOCK_2}}":           creer_bloc_libre(cfg.get("block2")),
        "{{CUSTOM_BLOCK_3}}":           creer_bloc_libre(cfg.get("block3")),
        "{{CUSTOM_BLOCK_4}}":           creer_bloc_libre(cfg.get("block4")),
        "{{CUSTOM_BLOCK_5}}":           creer_bloc_libre(cfg.get("block5")),
        "{{CARDS_SERVICES}}":           cards_services,
        "{{COMMUNES_BADGES}}":          communes_badges,
        "{{FAQ_ACCORDIONS}}":           faq_html,
    }

    for k, v in remplacements.items():
        html = html.replace(k, str(v))

    nom_fichier = f"site_{slugify(cfg['nom'])}.html"
    sortie = os.path.join(BASE_DIR, nom_fichier)

    with open(sortie, "w", encoding="utf-8") as f:
        f.write(html)

    return nom_fichier


# =========================================================
# HANDLER HTTP
# =========================================================
class StudioHandler(http.server.SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    # -------- GET --------
    def do_GET(self):
        # Redirection racine
        if self.path in ("", "/"):
            self.path = "/studio.html"

        # Whitelist d'extensions (securite locale)
        clean_path = self.path.split("?")[0].split("#")[0]
        _, ext = os.path.splitext(clean_path)
        if ext and ext.lower() not in ALLOWED_EXT:
            self.send_error(403, "Acces refuse")
            return

        return super().do_GET()

    # -------- POST --------
    def do_POST(self):
        try:
            length = int(self.headers.get("content-length", 0))
            body = self.rfile.read(length)
            req = json.loads(body.decode("utf-8"))

            if self.path == "/api/generer":
                self._handle_generer(req)
            elif self.path == "/api/sauvegarder":
                self._handle_sauvegarder(req)
            else:
                self.send_error(404)
        except Exception as e:
            self._json_response(500, {"success": False, "error": str(e)})

    # -------- API GENERER --------
    def _handle_generer(self, req):
        video_html = ""
        if req.get("has_video"):
            if req.get("v_type") == "1":
                video_html = f'<iframe class="w-full h-full" src="https://www.youtube.com/embed/{req.get("v_media", "")}" frameborder="0" allowfullscreen></iframe>'
            else:
                video_html = f'<video controls class="w-full h-full object-cover"><source src="{req.get("v_media", "")}" type="video/mp4"></video>'

        data = appeler_ia(req["nom"], req["activite"], req["zone"], req.get("atouts", ""))

        cfg = {
            "nom": req["nom"],
            "activite": req["activite"],
            "zone": req["zone"],
            "atouts": req.get("atouts", ""),
            "tel": req["tel"],
            "email": req["email"],
            "adresse": req["adresse"],
            "template_id": req["template_id"],
            "color_hex": req["color_hex"],
            "has_video": req.get("has_video", False),
            "video_html": video_html,
            "has_simulateur": req.get("has_simulateur", True),
            "block1": req.get("block1", ""),
            "block2": req.get("block2", ""),
            "block3": req.get("block3", ""),
            "block4": req.get("block4", ""),
            "block5": req.get("block5", ""),
            "data": data,
        }

        nom_fic = compiler_page(cfg)
        self._json_response(200, {"success": True, "filename": nom_fic})

    # -------- API SAUVEGARDER --------
    def _handle_sauvegarder(self, req):
        nom_fichier = sanitize_filename(req.get("filename", "site.html"))
        chemin_fichier = os.path.join(BASE_DIR, nom_fichier)

        # Verifie qu'on reste bien dans BASE_DIR
        if not os.path.commonpath([os.path.abspath(BASE_DIR), os.path.abspath(chemin_fichier)]) == os.path.abspath(BASE_DIR):
            raise ValueError("Chemin de fichier non autorise")

        with open(chemin_fichier, "w", encoding="utf-8") as f:
            f.write(req["html"])

        self._json_response(200, {"success": True, "filename": nom_fichier})

    # -------- Helper JSON --------
    def _json_response(self, code, payload):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    # -------- Logging silencieux --------
    def log_message(self, fmt, *args):
        # Commente la ligne du dessous pour avoir les logs complets
        if "/api/" in (args[0] if args else ""):
            print(f"  [HTTP] {args[0]}")


# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    print("=" * 65)
    print(f"  A.B SOLUTIONS STUDIO — http://localhost:{PORT}")
    print(f"  Dossier de travail : {BASE_DIR}")
    print(f"  Modele IA : {MODEL}")
    print(f"  Cle API : {'OK' if NVIDIA_API_KEY else 'MANQUANTE (fallback actif)'}")
    print("=" * 65)

    with ThreadingHTTPServer(("127.0.0.1", PORT), StudioHandler) as httpd:
        try:
            webbrowser.open(f"http://localhost:{PORT}")
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nFermeture du studio.")