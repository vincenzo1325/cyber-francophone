import subprocess
import sys
from pathlib import Path

dossier = Path(__file__).parent
outils = {
    "1": ("Tester un mot de passe fictif", "check-mdp.py"),
    "2": ("Analyser un e-mail fictif", "check-email.py"),
    "3": ("Vérifier une URL fictive", "check-url.py"),
}

for numero, (label, _) in outils.items():
    print(f"{numero}. {label}")

choix = input("\nChoisis 1, 2 ou 3 : ").strip()
if choix in outils:
    subprocess.run([sys.executable, str(dossier / outils[choix][1])])
else:
    print("Choix invalide.")
