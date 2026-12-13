# Contribuer à AB Solutions Templates

Les contributions (nouveaux templates HTML/React, améliorations d'accessibilité, optimisations SEO/performance) sont les bienvenues.

## Règles de contribution

1. Forkez le dépôt et créez une branche dédiée.
2. Vérifiez que le build React passe sans erreur :
   ```bash
   cd react-8-demos && npm install && npm run build
   ```
3. Vérifiez que le générateur Python compile :
   ```bash
   python -m py_compile site-generator/studio_server.py
   ```
4. N'incluez aucune donnée client réelle, aucune clé API et aucun fichier `.env` / `studio.env`.
