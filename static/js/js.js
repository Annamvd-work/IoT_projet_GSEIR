// 1. Correction de l'URL vers le préfixe /dht/
const API_URL = "/dht/latest/";

const tempEl   = document.getElementById('temp');
const humEl    = document.getElementById('hum');
const timeEl   = document.getElementById('time');
const statusEl = document.getElementById('status');

async function getData() {
  if (statusEl) statusEl.textContent = "Chargement...";
  try {
    const res = await fetch(API_URL);
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const data = await res.json();

    // Verification de la présence des champs dans le JSON
    if (data.temperature !== undefined && tempEl) {
      tempEl.textContent = data.temperature + " °C";
    }
    if (data.humidity !== undefined && humEl) {
      humEl.textContent = data.humidity + " %";
    }
    if (data.timestamp && timeEl) {
      // Formate la date proprement si elle n'est pas "N/A"
      timeEl.textContent = data.timestamp !== "N/A"
        ? new Date(data.timestamp).toLocaleString()
        : "N/A";
    }

    if (statusEl) statusEl.textContent = "OK";
  } catch (e) {
    if (statusEl) statusEl.textContent = "Erreur: " + e.message;
    console.error("Erreur de récupération :", e);
  }
}

// Événement sur le bouton
const refreshBtn = document.getElementById('refresh');
if (refreshBtn) {
  refreshBtn.addEventListener('click', getData);
}

// Premier chargement au lancement
getData();

// Actualisation automatique toutes les 5 secondes (recommandé)
setInterval(getData, 5000);