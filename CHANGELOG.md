# Changelog

Tous les changements notables de ce projet sont documentés ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) ;
versions selon [SemVer](https://semver.org/lang/fr/).

## [Non publié]

### Ajouté
- README en anglais (`README.en.md`), lié depuis le README FR.
- Nouveaux templates HTML métiers `plombier/` et `coiffeur/` (JSON-LD
  `Plumber`/`HairSalon`, tarifs, FAQ, formulaire Netlify, mentions
  légales), sur le modèle du template menuiserie.
- `html-templates/personnaliser.py` : copie un template et remplace tous
  les placeholders (CLI ou fichier JSON), carte OpenStreetMap
  paramétrable par `--lat`/`--lon`, échec si un placeholder subsiste.
- Pages mentions légales / confidentialité / CGV pour le template
  menuiserie (liens de pied de page désormais fonctionnels).
- Images responsives (`srcset` + `sizes` + dimensions) dans les
  templates HTML et la vitrine React (moins de CLS).
- Workflow GitHub Pages prêt mais **non activé** (déclenchement manuel
  uniquement) pour la démo en ligne des 8 métiers ; base Vite relative.

### Sécurité
- Générateur : échappement HTML systématique du contenu utilisateur/IA,
  blocs libres échappés par défaut (HTML brut sur demande explicite),
  validation stricte de l'ID YouTube et des URL vidéo http(s) (T2).
- Serveur local : jeton anti-CSRF injecté dans les pages servies,
  contrôle `Host`/`Origin` sur les POST, `Content-Length` borné
  (5 Mio), écritures atomiques, fichiers du studio non écrasables (T3).

### Corrigé
- Réponse IA validée champ par champ avec repli local ; sans clé API,
  fallback immédiat sans appel réseau (le test CI ne dépend plus du
  réseau) (T4).
- Export production nettoyé : éditeur/inspecteur/scripts d'édition
  retirés, CDN épinglés (Tailwind 3.4.17, Lucide 0.468.0, plus de
  `@latest`), formulaire Netlify réel sans `alert`, mentions légales
  générées (T5).
- React : `HashRouter` (URLs partageables `#/demo/<métier>`), page 404,
  ancres internes compatibles, téléphone fictif remplacé (T6).
- CI : `npm ci`, caches npm/pip, `permissions: contents: read`,
  annulation des runs obsolètes (T7).

### Corrigé
- Coquille de domaine dans le lien de crédit des sites générés :
  domaine sans le « s » corrigé en `absolutionsweb.fr` (partout).

### Ajouté
- Badges CI / licence / Python / React dans le README.
- Liens croisés vers `ab-motion-studio`, `ab-prospect-radar` et
  [absolutionsweb.fr](https://absolutionsweb.fr).
- Tests anti-coquille (domaine) et anti-placeholder inconnu dans les
  templates HTML.
- Ce fichier `CHANGELOG.md`.
