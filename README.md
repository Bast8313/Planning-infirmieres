# Planning Infirmières

Application web pour optimiser les tournées d'infirmières libérales à domicile, spécialement conçue pour la région des Landes.

## Fonctionnalités

- 🏡 Ajout de patients avec leurs adresses (géocodage automatique)
- ⏱️ Gestion des durées de soins par patient
- 🗺️ Visualisation sur carte (centrée sur les Landes)
- 🔄 Optimisation automatique des tournées
- 📱 Interface responsive (mobile-friendly)

## Technologies utilisées

- Backend :
  - Python 3.10+
  - FastAPI (API REST)
  - Geopy (géocodage via Nominatim)
  - Algorithme d'optimisation (nearest neighbor)

- Frontend :
  - HTML5 / CSS3 / JavaScript
  - Leaflet (cartographie)
  - OpenStreetMap (fond de carte)

## Installation

1. Créer un environnement virtuel Python :
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
```

2. Installer les dépendances :
```bash
pip install -r requirements.txt
```

3. Lancer le serveur :
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

4. Ouvrir http://127.0.0.1:8001 dans un navigateur

## Structure du projet

```
planning_infirmieres/
├── app/                    # Backend FastAPI
│   ├── __init__.py
│   ├── main.py            # Point d'entrée API
│   ├── schemas.py         # Modèles de données
│   └── utils.py           # Utilitaires (géocodage, etc.)
├── static/                 # Frontend
│   ├── index.html         # Page principale
│   ├── app.js             # Logique JavaScript
│   └── style.css          # Styles CSS
└── requirements.txt        # Dépendances Python
```

## Documentation API

L'API REST expose les endpoints suivants :
- `POST /patients` : Ajouter un nouveau patient
- `GET /patients` : Lister tous les patients
- `POST /optimize` : Calculer la tournée optimale

Documentation interactive disponible sur http://127.0.0.1:8001/docs

## Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Signaler des bugs
- Proposer des améliorations
- Soumettre des pull requests

## Licence

MIT License - Voir le fichier LICENSE pour plus de détails.
