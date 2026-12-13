# AB Solutions Templates

[![CI](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates/actions/workflows/ci.yml)
[![MIT Licence](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](site-generator/)
[![React 18](https://img.shields.io/badge/react-18-61dafb.svg)](react-8-demos/)

🇫🇷 [Version française](README.md)

Open-source collection of **tailor-made showcase website templates** for
tradespeople, local shops, freelancers and SMBs — optimised for
conversion, local SEO and accessibility.

## What's in this repository

| Folder | Description | Stack |
|---|---|---|
| [`html-templates/menuiserie-artisan/`](html-templates/menuiserie-artisan/) | Multi-page local-SEO template for a building tradesperson (JSON-LD `HomeAndConstructionBusiness`, Open Graph, FAQ, quote form, legal pages) | Pure HTML5/CSS3 (zero dependency) |
| [`html-templates/plombier/`](html-templates/plombier/) | One-page plumber template (JSON-LD `Plumber`, pricing, FAQ, OSM map, Netlify form, legal notice) | Pure HTML5/CSS3 |
| [`html-templates/coiffeur/`](html-templates/coiffeur/) | One-page hair salon template (JSON-LD `HairSalon`, pricing, FAQ, OSM map, Netlify form, legal notice) | Pure HTML5/CSS3 |
| [`html-templates/personnaliser.py`](html-templates/personnaliser.py) | Personalisation script: copies a template and fills every placeholder (including the OSM map via `--lat`/`--lon`) | Python 3 (stdlib) |
| [`react-8-demos/`](react-8-demos/) | Agency showcase + **8 interactive trade demos** (Restaurant, Hairdresser, Plumber, Lawyer, Doctor, Real Estate, Fitness, Agency) with shareable routing (`#/demo/plumber`) and a 404 page | React 18, TypeScript, Vite, Tailwind CSS, Framer Motion |
| [`site-generator/`](site-generator/) | Local multi-theme site generator studio (8 Tailwind themes + HTML export + no-API-key fallback or AI generation via an OpenAI-compatible API / NVIDIA NIM) | Python 3, HTML/Tailwind |

---

## 1. Pure HTML templates (`html-templates/`)

Personalise a template without touching the original:

```bash
python html-templates/personnaliser.py --template plombier --sortie ../my-site \
    --nom "Dupont Plumbing" --domaine dupont-plumbing.fr \
    --telephone "06 12 34 56 78" --email contact@dupont-plumbing.fr \
    --ville Lyon --code-postal 69001 --adresse "1 rue des Tests" \
    --siret "123 456 789 00010" \
    --commune-2 Villeurbanne --commune-3 Bron --commune-4 Vaulx-en-Velin \
    --commune-5 Décines --commune-6 Meyzieu \
    --lat 45.7640 --lon 4.8357
```

A JSON config file works too (`--config my-business.json`, same keys).
The script fails if any placeholder is left, unless `--autoriser-restants`.

Preview locally:

```bash
python -m http.server 8000 --directory html-templates/plombier
```

---

## 2. Showcase + 8 React trade demos (`react-8-demos/`)

```bash
cd react-8-demos
npm ci
npm run dev
```

Production build: `npm run build`. Every demo has a shareable URL
(`#/demo/plombier`, `#/demo/coiffeur`, …) plus a 404 page. A ready-to-use
GitHub Pages workflow is included
([`.github/workflows/pages.yml`](.github/workflows/pages.yml)) but **not
enabled**: manual trigger only, after enabling Pages in the repository
settings (see the comments in the file).

---

## 3. Local multi-theme generator (`site-generator/`)

```bash
cd site-generator
pip install -r requirements.txt
cp studio.env.example studio.env   # optional: add NVIDIA_API_KEY
python studio_server.py
```

The studio works **even without an API key** thanks to the local fallback
content generator (no network call). AI responses are validated field by
field with a local fallback per invalid field.

Local security: the server listens on `127.0.0.1` only, and POSTs
(`/api/generer`, `/api/sauvegarder`) require a local token injected into
the served pages plus `Host`/`Origin` checks — a website visited while
the studio runs can neither generate nor overwrite files. Bounded request
size (5 MiB), atomic writes, studio files protected from overwriting.

Generated content is fully escaped (`html.escape`); free blocks are
escaped text by default and only become raw HTML when the explicit studio
checkbox is ticked. YouTube IDs and video URLs are validated (http/https
only).

**Clean production export** (studio checkbox): removes the visual editor,
inspector and editing scripts, pinned CDN versions, a real Netlify form
(named fields + honeypot, no `alert`), and a generated
`mentions-legales-<business>.html` legal-notice page (template to
complete: SIRET, host). Host both files together.

---

## AB Solutions ecosystem

- [ab-motion-studio](https://github.com/berrabahabdelmalek-bit/ab-motion-studio) — animated video studio (37 styles, local rendering).
- [ab-prospect-radar](https://github.com/berrabahabdelmalek-bit/ab-prospect-radar) — local prospecting for trades/SMBs (SIRENE, OpenStreetMap, web audit).
- [ab-solutions-templates](https://github.com/berrabahabdelmalek-bit/ab-solutions-templates) — this repository: showcase website templates.
- Website: [absolutionsweb.fr](https://absolutionsweb.fr)

Change history: [CHANGELOG.md](CHANGELOG.md).

---

## Licence

Released under the [MIT](LICENSE) licence.
Demo illustration photos come from Unsplash as examples; replace them
with your own media before going live.
