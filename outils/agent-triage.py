import hashlib
import ipaddress
import re
from pathlib import Path
from urllib.parse import urlparse

MOTIFS_FAIBLES = ("1234", "azerty", "qwerty", "password", "admin")
RACCOURCISSEURS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly")
MOTS_PIEGES = ("login", "connexion", "verify", "securite", "urgent", "banque")

print("Agent de triage local (données FICTIVES uniquement).")
print("Colle une URL, un chemin de fichier, des en-têtes d'e-mail ou un mot de passe fictif (ligne vide pour valider) :")

lignes = []
while True:
    ligne = input()
    if not ligne.strip():
        break
    lignes.append(ligne)

texte = "\n".join(lignes).strip()
if not texte:
    print("Rien à analyser.")
    raise SystemExit(0)

minuscule = texte.lower()
chemin = Path(texte).expanduser()

print("\n=== Décision de l'agent ===")
if "from:" in minuscule or "authentication-results:" in minuscule:
    print("Type détecté : en-têtes d'e-mail fictifs")
    for proto in ("spf", "dkim", "dmarc"):
        if f"{proto}=pass" in minuscule:
            print(f"[OK] {proto.upper()} validé")
        elif f"{proto}=fail" in minuscule or f"{proto}=softfail" in minuscule:
            print(f"[ALERTE] {proto.upper()} en échec")
        else:
            print(f"[--] {proto.upper()} absent")
elif texte.startswith(("http://", "https://")) and "\n" not in texte:
    print("Type détecté : URL fictive (aucune requête envoyée)")
    info = urlparse(texte)
    hote = (info.hostname or "").lower()
    if info.scheme != "https":
        print("[ALERTE] Schéma non HTTPS")
    try:
        ipaddress.ip_address(hote)
        print("[ALERTE] Adresse IP brute")
    except ValueError:
        pass
    if hote in RACCOURCISSEURS:
        print("[ALERTE] Lien raccourci")
    if hote.count(".") >= 3:
        print("[ALERTE] Nombreux sous-domaines")
    if any(m in minuscule for m in MOTS_PIEGES):
        print("[ALERTE] Mot sensible dans l'URL")
elif "\n" not in texte and chemin.is_file():
    print(f"Type détecté : fichier local ({chemin})")
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    print(f"SHA-256 : {h.hexdigest()}")
else:
    print("Type détecté : mot de passe fictif")
    criteres = [
        len(texte) >= 12,
        bool(re.search(r"[a-z]", texte)),
        bool(re.search(r"[A-Z]", texte)),
        bool(re.search(r"\d", texte)),
        bool(re.search(r"[^a-zA-Z0-9]", texte)),
        not any(m in minuscule for m in MOTIFS_FAIBLES),
    ]
    print(f"Score : {sum(criteres)}/{len(criteres)}")
