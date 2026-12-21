import unicodedata

CARACTERES_INVISIBLES = {
    "\u200b": "espace de largeur nulle (ZWSP)",
    "\u200c": "antiliant de largeur nulle (ZWNJ)",
    "\u200d": "liant de largeur nulle (ZWJ)",
    "\ufeff": "marque d'ordre d'octets (BOM)",
}

def analyser_texte(texte: str) -> list[str]:
    alertes = []
    for code, label in CARACTERES_INVISIBLES.items():
        nb = texte.count(code)
        if nb:
            alertes.append(f"Caractère invisible détecté : {label} (x{nb})")

    alphabets = set()
    for ch in texte:
        if ch.isalpha():
            nom = unicodedata.name(ch, "")
            for script in ("LATIN", "CYRILLIC", "GREEK"):
                if script in nom:
                    alphabets.add(script)
    if "LATIN" in alphabets and len(alphabets) > 1:
        alertes.append(
            f"Mélange d'alphabets détecté : {', '.join(sorted(alphabets))} (possible homographe)"
        )
    return alertes

def main() -> None:
    texte = input("Texte ou domaine FICTIF à inspecter : ")
    alertes = analyser_texte(texte)
    print("\n--- Résultat ---")
    if not alertes:
        print("[OK] Aucun caractère invisible ni mélange d'alphabets détecté.")
    for alerte in alertes:
        print(f"[ALERTE] {alerte}")

if __name__ == "__main__":
    main()
