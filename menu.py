import subprocess
import sys
import webbrowser
from pathlib import Path

racine = Path(__file__).parent
dossier = racine / "outils"
outils = {
    "1": ("Tester un mot de passe fictif", "check-mdp.py"),
    "2": ("Analyser un e-mail fictif", "check-email.py"),
    "3": ("Vérifier une URL fictive", "check-url.py"),
    "4": ("Calculer / vérifier un hash SHA-256", "check-hash.py"),
    "5": ("Lancer l'agent de triage automatique", "agent-triage.py"),
    "6": ("Lancer l'agent défensif autonome v5 (fictif)", "agent-defensif.py"),
    "7": ("Inspecter un texte fictif (caractères invisibles / homographes)", "check-texte.py"),
    "8": ("Inspecter un nom de fichier fictif (double extension / RLO)", "check-fichier.py"),
}

for numero, (label, _) in outils.items():
    print(f"{numero}. {label}")
print("9. Ouvrir le tableau de bord local (dashboard.html)")

choix = input("\nChoisis 1 à 9 : ").strip()
if choix in outils:
    subprocess.run([sys.executable, str(dossier / outils[choix][1])])
elif choix == "9":
    webbrowser.open((racine / "dashboard.html").resolve().as_uri())
else:
    print("Choix invalide.")
