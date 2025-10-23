"""Application FastAPI principale.

Endpoints exposés :
- POST /patients : ajouter un patient (adresse, durée)
- GET /patients : lister patients
- POST /optimize : lancer l'optimisation depuis une adresse de départ

Commentaires pédagogiques inclus pour expliquer le code.
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List
from app import schemas, utils

# Crée l'application FastAPI
app = FastAPI(title="Planning Infirmières - Prototype")

# Monte le dossier `static` pour servir le frontend (HTML/CSS/JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Route pour la page d'accueil
@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

# Stockage simple en mémoire pour le prototype.
# Dans un vrai projet, on utiliserait une base de données (SQLite/Postgres).
_patients: List[schemas.Patient] = []
_next_id = 1


@app.post("/patients", response_model=schemas.Patient)
def ajouter_patient(payload: schemas.PatientCreer):
    """Ajouter un patient.

    - On géocode l'adresse (lat/lon) et on stocke le patient en mémoire.
    - Si géocoding échoue, on renvoie une erreur 400 avec détails.
    """
    global _next_id
    
    # Validation basique de l'adresse
    if len(payload.adresse.strip()) < 5:
        raise HTTPException(
            status_code=400,
            detail="L'adresse est trop courte. Veuillez entrer une adresse complète (rue, ville)"
        )
        
    # géocode l'adresse fr
    lat, lon = utils.geocoder_adresse(payload.adresse)
    if lat is None:
        raise HTTPException(
            status_code=400,
            detail="Impossible de localiser cette adresse. Essayez d'ajouter plus de détails (numéro, rue, ville) ou vérifiez qu'elle est bien dans les Landes."
        )
    # création de l'objet patient en utilisant les champs en français
    patient = schemas.Patient(id=_next_id, nom=payload.nom, adresse=payload.adresse,
                               duree_min=payload.duree_min, lat=lat, lon=lon)
    _patients.append(patient)
    _next_id += 1
    return patient


@app.get("/patients", response_model=List[schemas.Patient])
def list_patients():
    """Retourne la liste des patients stockés."""
    return _patients


def build_distance_matrix(points):
    """Construit une matrice NxN des temps de déplacement estimés (minutes).

    points : liste de tuples (lat, lon)
    Méthode : distance haversine -> convertie en minutes en supposant
    vitesse moyenne (ex: 40 km/h). C'est une approximation pour le prototype.
    """
    n = len(points)
    matrix = [[0.0]*n for _ in range(n)]
    avg_speed_kmh = 40.0
    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = 0.0
            else:
                d_km = utils.haversine_km(points[i][0], points[i][1], points[j][0], points[j][1])
                hours = d_km / avg_speed_kmh
                matrix[i][j] = hours * 60.0  # minutes
    return matrix


def nearest_neighbor_order(start_index, matrix):
    """Algorithme heuristique 'nearest neighbor' pour ordre des visites.

    - Commence au start_index, puis à chaque étape choisit le point le plus proche non visité.
    - Retourne la liste d'indices dans l'ordre visité.
    Remarque : c'est une heuristique simple et pas optimale pour TSP.
    """
    n = len(matrix)
    unvisited = set(range(n))
    order = [start_index]
    unvisited.remove(start_index)
    current = start_index
    while unvisited:
        # chercher le plus proche non visité
        next_node = min(unvisited, key=lambda x: matrix[current][x])
        order.append(next_node)
        unvisited.remove(next_node)
        current = next_node
    return order


@app.post("/optimize", response_model=schemas.ReponseOptimisation)
def optimiser(req: schemas.RequeteOptimisation):
    """Optimise la tournée depuis l'adresse de départ fournie.

    Étapes :
    1. Géocoder l'adresse de départ
    2. Construire une liste de points [start, patient1, patient2,...]
    3. Construire la matrice de distances (minutes)
    4. Appliquer nearest-neighbor depuis l'indice 0
    5. Construire la réponse détaillée
    """
    if not _patients:
        raise HTTPException(status_code=400, detail="Aucun patient enregistré")
    start_lat, start_lon = utils.geocoder_adresse(req.adresse_depart)
    if start_lat is None:
        raise HTTPException(status_code=400, detail="Adresse de départ introuvable")

    # construire la liste de points : départ puis patients
    points = [(start_lat, start_lon)] + [(p.lat, p.lon) for p in _patients]
    matrix = build_distance_matrix(points)

    # obtenir ordre via heuristique
    order = nearest_neighbor_order(0, matrix)

    # construire steps pour la réponse
    steps = []
    total_travel = 0.0
    for idx, node in enumerate(order):
        if node == 0:
            # étape de départ (infirmière)
            step = schemas.EtapeRoute(id_patient=None, nom="Départ", adresse=req.adresse_depart,
                                      lat=points[0][0], lon=points[0][1], ordre_arrivee=idx,
                                      minutes_trajet_depuis_precedent=0.0, minutes_service=0)
        else:
            p = _patients[node-1]
            travel = matrix[order[idx-1]][node] if idx > 0 else 0.0
            total_travel += travel
            step = schemas.EtapeRoute(id_patient=p.id, nom=p.nom, adresse=p.adresse,
                                      lat=p.lat, lon=p.lon, ordre_arrivee=idx,
                                      minutes_trajet_depuis_precedent=travel, minutes_service=p.duree_min)
        steps.append(step)

    return schemas.ReponseOptimisation(steps=steps, total_minutes_trajet=total_travel)



