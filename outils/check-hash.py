import hashlib
from pathlib import Path

cible = input("Chemin d'un fichier local (ou texte fictif) : ").strip()
chemin = Path(cible).expanduser()

if chemin.is_file():
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    empreinte = h.hexdigest()
    print(f"\nSHA-256 du fichier : {empreinte}")
else:
    empreinte = hashlib.sha256(cible.encode("utf-8")).hexdigest()
    print(f"\nSHA-256 du texte : {empreinte}")

attendu = input("Empreinte attendue à comparer (Entrée pour passer) : ").strip().lower()
if attendu:
    if empreinte == attendu:
        print("[OK] L'empreinte correspond exactement.")
    else:
        print("[ALERTE] L'empreinte ne correspond pas.")
