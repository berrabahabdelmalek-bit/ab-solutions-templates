# AB Solutions Templates

Collection open source de **templates de sites vitrines sur mesure** pour artisans, commerces locaux, indépendants et TPE/PME — optimisés pour la conversion, le SEO local et l'accessibilité.

## Contenu du dépôt

| Dossier | Description | Stack |
|---|---|---|
| [`html-templates/menuiserie-artisan/`](html-templates/menuiserie-artisan/) | Template multi-pages SEO local pour artisan du bâtiment (JSON-LD `HomeAndConstructionBusiness`, Open Graph, FAQ, formulaire devis) | HTML5 / CSS3 pur (zéro dépendance) |
| [`react-8-demos/`](react-8-demos/) | Vitrine agence + **8 démos métiers interactives** (Restaurant, Coiffeur, Plombier, Avocat, Médecin, Immobilier, Fitness, Agence) avec routage et animations | React 18, TypeScript, Vite, Tailwind CSS, Framer Motion |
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
npm install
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

Le studio fonctionne **même sans clé API** grâce au générateur de contenu local de secours (mode fallback).

---

## Licence

Distribué sous licence [MIT](LICENSE).
Les photos d'illustration utilisées dans les démos proviennent d'Unsplash à titre d'exemple ; remplacez-les par vos propres médias avant mise en production.
