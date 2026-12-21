from pathlib import Path

EXTENSIONS_RISQUEES = {
    ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".jse",
    ".scr", ".msi", ".jar", ".sh", ".command", ".hta", ".lnk",
}
EXTENSIONS_DOC = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".jpg", ".jpeg", ".png", ".txt", ".zip",
}

def analyser_nom_fichier(nom: str) -> list[str]:
    alertes = []
    propre = nom.strip()
    if not propre:
        return alertes

    if "\u202e" in propre or "\u202d" in propre:
        alertes.append("Caractère de renversement Unicode (RLO/LRO) détecté dans le nom")

    suffixes = [s.lower() for s in Path(propre).suffixes]
    if not suffixes:
        return alertes

    finale = suffixes[-1]
    if finale in EXTENSIONS_RISQUEES:
        alertes.append(f"Extension exécutable ou de script à risque : {finale}")

    if len(suffixes) >= 2 and suffixes[-2] in EXTENSIONS_DOC and finale in EXTENSIONS_RISQUEES:
        alertes.append(f"Double extension trompeuse : {suffixes[-2]}{finale}")

    return alertes

def main() -> None:
    nom = input("Nom de fichier FICTIF à inspecter (ex. facture.pdf.exe) : ")
    alertes = analyser_nom_fichier(nom)
    print("\n--- Résultat ---")
    if not alertes:
        print("[OK] Aucune double extension ni inversion Unicode détectée.")
    for alerte in alertes:
        print(f"[ALERTE] {alerte}")

if __name__ == "__main__":
    main()
