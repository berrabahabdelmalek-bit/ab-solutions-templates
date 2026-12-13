# AB Solutions Templates

[![CI](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates/actions/workflows/ci.yml)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](site-generator/)
[![React 18](https://img.shields.io/badge/react-18-61dafb.svg)](react-8-demos/)

Collection open source de **templates de sites vitrines sur mesure** pour artisans, commerces locaux, indépendants et TPE/PME — optimisés pour la conversion, le SEO local et l'accessibilité.

## Contenu du dépôt

| Dossier | Description | Stack |
|---|---|---|
| [`html-templates/menuiserie-artisan/`](html-templates/menuiserie-artisan/) | Template multi-pages SEO local pour artisan du bâtiment (JSON-LD `HomeAndConstructionBusiness`, Open Graph, FAQ, formulaire devis) | HTML5 / CSS3 pur (zéro dépendance) |
| [`react-8-demos/`](react-8-demos/) | Vitrine agence + **8 démos métiers interactives** (Restaurant, Coiffeur, Plombier, Avocat, Médecin, Immobilier, Fitness, Agence) avec routage partageable (`#/demo/plombier`, page 404) et animations | React 18, TypeScript, Vite, Tailwind CSS, Framer Motion |
| [`site-generator/`](site-generator/) | Studio local de génération de sites multi-thèmes (8 thèmes Tailwind + export HTML + fallback sans clé API ou génération IA via API OpenAI-compatible / NVIDIA NIM) | Python 3, HTML/Tailwind |

---

## 1. Template HTML pur (`html-templates/menuiserie-artisan/`)

Ouvrir directement `html-templates/menuiserie-artisan/index.html` dans un navigateur ou servir le dossier en statique :

```bash
python -m http.server 8000 --directory html-templates/menuiserie-artisan
```

Remplacez les balises `[NOM]`, `[DOMAINE]`, `[TÉLÉPHONE]`, `[EMAIL]`, `[VILLE]` et `[CODE_POSTAL]` par vos informations.

---

## 2. Vitrine + 8 démos métiers React (`react-8-demos/`)

```bash
cd react-8-demos
npm ci
npm run dev
```

Build de production :

```bash
npm run build
```

---

## 3. Générateur local multi-thèmes (`site-generator/`)

```bash
cd site-generator
pip install -r requirements.txt
cp studio.env.example studio.env   # optionnel : ajouter NVIDIA_API_KEY
python studio_server.py
```

Le studio fonctionne **même sans clé API** grâce au générateur de contenu local de secours (mode fallback, sans aucun appel réseau). La réponse IA, quand elle existe, est validée champ par champ avec repli local par champ invalide.

Sécurité locale : le serveur écoute `127.0.0.1` uniquement et les POST (`/api/generer`, `/api/sauvegarder`) exigent un jeton local injecté dans les pages servies + un contrôle `Host`/`Origin` — un site web visité pendant que le studio tourne ne peut ni générer ni écraser de fichier. Taille de requête bornée (5 Mio), écritures atomiques, fichiers du studio protégés contre l'écrasement.

Contenu généré : tout est échappé (`html.escape`) ; les blocs libres sont du texte échappé par défaut et ne deviennent du HTML brut que si la case explicite du studio est cochée. ID YouTube et URL vidéo validés (http/https uniquement).

**Export production nettoyé** (case dans le studio) : retire l'éditeur visuel, l'inspecteur et les scripts d'édition, CDN épinglés en versions fixes, formulaire Netlify réel (champs nommés + honeypot, sans `alert`), et page `mentions-legales-<entreprise>.html` générée à côté (modèle à compléter : SIRET, hébergeur). Pensez à héberger les deux fichiers ensemble.

---

## Écosystème AB Solutions

- [ab-motion-studio](https://github.com/berrabahabdelmalek-bit/ab-motion-studio) — studio de vidéos animées (37 styles, rendu local).
- [ab-prospect-radar](https://github.com/berrabahabdelmalek-bit/ab-prospect-radar) — prospection locale artisans/TPE (SIRENE, OpenStreetMap, audit web).
- [ab-solutions-templates](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates) — ce dépôt : templates de sites vitrines.
- Site : [absolutionsweb.fr](https://absolutionsweb.fr)

Historique des changements : [CHANGELOG.md](CHANGELOG.md).

---

## Licence

Distribué sous licence [MIT](LICENSE).
Les photos d'illustration utilisées dans les démos proviennent d'Unsplash à titre d'exemple ; remplacez-les par vos propres médias avant mise en production.
