"""Schemas Pydantic pour les données échangées via l'API.

Pydantic est utilisé par FastAPI pour valider les données d'entrée/sortie.
Chaque classe représente la structure d'un objet JSON attendu.
"""
from pydantic import BaseModel, Field
from typing import Optional


class PatientCreer(BaseModel):
    """Données reçues lorsqu'on ajoute un patient.

    Champs (en français) :
    - nom: nom du patient (optionnel)
    - adresse: adresse en texte libre
    - duree_min: durée du soin en minutes (entier)
    """
    nom: Optional[str] = Field(None, description="Nom du patient")
    adresse: str = Field(..., description="Adresse complète du patient")
    duree_min: int = Field(30, description="Durée estimée du soin en minutes")


class Patient(PatientCreer):
    """Représentation d'un patient stocké: inclut coordonnées géographiques."""
    id: int
    lat: float
    lon: float


class RequeteOptimisation(BaseModel):
    """Requête pour lancer l'optimisation.

    - adresse_depart: adresse de départ (infirmière)
    """
    adresse_depart: str


class EtapeRoute(BaseModel):
    """Étape de la tournée renvoyée au frontend (champs en français)."""
    id_patient: Optional[int]
    nom: Optional[str]
    adresse: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    ordre_arrivee: int
    minutes_trajet_depuis_precedent: float
    minutes_service: int


class ReponseOptimisation(BaseModel):
    """Réponse contenant l'ordre optimisé et le temps total estimé (en minutes)."""
    steps: list[EtapeRoute]
    total_minutes_trajet: float
