import ipaddress
from urllib.parse import urlparse

RACCOURCISSEURS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly")
MOTS_PIEGES = ("login", "connexion", "verify", "securite", "urgent", "banque")

url = input("URL FICTIVE à inspecter (sans l'ouvrir) : ").strip()
info = urlparse(url if "://" in url else f"http://{url}")
hote = (info.hostname or "").lower()

alertes = []
if info.scheme != "https":
    alertes.append("Schéma non HTTPS")
if "@" in info.netloc:
    alertes.append("Présence de '@' dans l'adresse (peut masquer le vrai domaine)")
try:
    ipaddress.ip_address(hote)
    alertes.append("Adresse IP directe au lieu d'un nom de domaine")
except ValueError:
    pass
if hote in RACCOURCISSEURS:
    alertes.append("Lien raccourci (destination masquée)")
if hote.count(".") >= 3:
    alertes.append("Nombreux sous-domaines (possible imitation de marque)")
if any(mot in url.lower() for mot in MOTS_PIEGES):
    alertes.append("Mot sensible présent dans l'URL")

print("\n--- Résultat ---")
if not alertes:
    print("[OK] Aucun signal simple détecté (reste prudent)")
for a in alertes:
    print(f"[ALERTE] {a}")
