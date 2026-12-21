import re
import getpass

mdp = getpass.getpass("Mot de passe fictif à tester (masqué) : ")
regles = {
    "12 caractères ou plus": len(mdp) >= 12,
    "Une minuscule": bool(re.search(r"[a-z]", mdp)),
    "Une majuscule": bool(re.search(r"[A-Z]", mdp)),
    "Un chiffre": bool(re.search(r"\d", mdp)),
    "Un caractère spécial": bool(re.search(r"[^a-zA-Z0-9]", mdp)),
}

for nom, ok in regles.items():
    print(f"[{'OK' if ok else '--'}] {nom}")
