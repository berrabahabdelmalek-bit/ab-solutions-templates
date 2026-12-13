# Changelog

Tous les changements notables de ce projet sont documentés ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) ;
versions selon [SemVer](https://semver.org/lang/fr/).

## [Non publié]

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
