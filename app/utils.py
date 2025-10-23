"""Utilitaires : géocodage et calculs de distances.

Ce module contient des fonctions simples :
- geocode_address : convertir une adresse texte en (lat, lon) via geopy/Nominatim
- haversine_km : calculer la distance à vol d'oiseau entre deux points
"""
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
import math

# Crée un géocodeur Nominatim avec configuration spécifique pour la France/Landes
_geolocator = Nominatim(
    user_agent="planning_infirmiere_app",
    domain="nominatim.openstreetmap.org",  # serveur principal
    timeout=10  # augmente le timeout pour éviter les erreurs réseau
)
# RateLimiter plus conservateur (2 secondes entre requêtes)
_geocode = RateLimiter(_geolocator.geocode, min_delay_seconds=2)


def geocoder_adresse(adresse: str):
    """Retourne (lat, lon) pour une adresse string.

    - adresse : texte (ex: "10 rue des Écoles, Peyrehorade")
    - renvoie tuple (lat, lon) ou (None, None) si non trouvée

    Ajoute automatiquement le département et le pays si non fournis.
    """
    if not adresse:
        return None, None
        
    # Si l'adresse ne mentionne pas les Landes ou la France, on les ajoute
    adresse_complete = adresse
    if "landes" not in adresse.lower() and "40" not in adresse:
        adresse_complete += ", Landes"
    if "france" not in adresse.lower():
        adresse_complete += ", France"
    
    try:
        # Recherche avec paramètres de géocodage spécifiques
        location = _geocode(
            adresse_complete,
            exactly_one=True,
            language="fr",
            # Limite la recherche à la France
            country_codes=["fr"],
            # Donne plus de poids aux résultats dans les Landes
            viewbox=[(-1.5, 43.4), (-0.5, 43.9)],
            bounded=False
        )
        
        if location is None:
            return None, None
            
        return float(location.latitude), float(location.longitude)
        
    except Exception as e:
        print(f"Erreur de géocodage pour {adresse}: {str(e)}")
        return None, None


def haversine_km(lat1, lon1, lat2, lon2):
    """Calcule la distance en kilomètres entre deux points (lat, lon).

    Formule du haversine : retourne la distance sur la sphère terrestre.
    Utile pour prototype; pour distances routières, utiliser OSRM/ORS.
    """
    R = 6371.0  # rayon de la Terre en km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c
