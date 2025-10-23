// Script frontend minimal pour communiquer avec l'API FastAPI
// - Ajout de patients
// - Récupération de la tournée optimisée

const API_BASE = "/"; // l'API est servie à la racine, les fichiers statiques sont sous /static

// Fonction pour afficher les notifications
function showNotification(message, type = "error") {
  const notification = document.getElementById("notification");
  const messageEl = document.getElementById("notification-message");

  notification.className = "notification " + type;
  messageEl.textContent = message;
  notification.style.display = "flex";

  // Auto-hide après 5 secondes
  setTimeout(() => {
    if (notification.style.display !== "none") {
      notification.style.display = "none";
    }
  }, 5000);
}

// initialisation de la carte Leaflet
// On centre la carte sur Peyrehorade (Landes) -> coordonnées approximatives
// Peyrehorade: 43.567, -1.03
const map = L.map("map").setView([43.567, -1.03], 11);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
}).addTo(map);

const markers = [];

// Fonction qui envoie une requête POST vers /patients pour créer un patient.
// Paramètres:
// - name: texte (nom du patient)
// - address: texte (adresse complète qui sera géocodée côté serveur)
// - duration: entier (durée du soin en minutes)
// Retour: objet JSON du patient ajouté ou null en cas d'erreur.
async function addPatient(name, address, duration) {
  // payload en français pour correspondre au backend
  const payload = { nom: name, adresse: address, duree_min: duration };
  const res = await fetch(API_BASE + "patients", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    showNotification(err.detail);
    return null;
  }
  return res.json();
}

// Récupère la liste des patients enregistrés côté serveur.
async function listPatients() {
  const res = await fetch(API_BASE + "patients");
  return res.json();
}

function clearMarkers() {
  markers.forEach((m) => map.removeLayer(m));
  markers.length = 0;
}

// Affiche les étapes renvoyées par l'optimiseur sur la carte.
// - place des marqueurs pour chaque étape
// - trace une polyline suivant l'ordre des coordonnées fournies
function drawSteps(steps) {
  clearMarkers();
  const latlngs = [];
  for (const s of steps) {
    if (s.lat && s.lon) {
      // Affiche la popup avec l'ordre d'arrivée et le nom (si disponible)
      const m = L.marker([s.lat, s.lon])
        .addTo(map)
        .bindPopup(`${s.ordre_arrivee} - ${s.nom || ""}`);
      markers.push(m);
      latlngs.push([s.lat, s.lon]);
    }
  }
  if (latlngs.length) {
    L.polyline(latlngs, { color: "blue" }).addTo(map);
    map.fitBounds(latlngs);
  }
}

// Gestion du submit du formulaire d'ajout de patient
document
  .getElementById("addPatientForm")
  .addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("name").value;
    const address = document.getElementById("address").value;
    const duration = parseInt(document.getElementById("duration").value) || 30;
    const p = await addPatient(name, address, duration);
    if (p) {
      // message de succès
      showNotification("Patient ajouté: " + (p.nom || p.adresse), "success");
    }
  });

document.getElementById("optimizeBtn").addEventListener("click", async () => {
  const start = document.getElementById("startAddress").value;
  if (!start) {
    showNotification("Veuillez entrer l'adresse de départ");
    return;
  }
  const res = await fetch(API_BASE + "optimize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ adresse_depart: start }),
  });
  if (!res.ok) {
    const e = await res.json();
    showNotification(e.detail);
    return;
  }
  const data = await res.json();
  drawSteps(data.steps);
  showNotification(
    "Tournée optimisée ! Temps total estimé: " +
      data.total_minutes_trajet.toFixed(1) +
      " minutes",
    "success"
  );
});
