import re
import getpass

MOTIFS_FAIBLES = ("1234", "azerty", "qwerty", "password", "admin")

mdp = getpass.getpass("Mot de passe fictif à tester (masqué) : ")
mdp_min = mdp.lower()

regles = {
    "12 caractères ou plus": len(mdp) >= 12,
    "Une minuscule": bool(re.search(r"[a-z]", mdp)),
    "Une majuscule": bool(re.search(r"[A-Z]", mdp)),
    "Un chiffre": bool(re.search(r"\d", mdp)),
    "Un caractère spécial": bool(re.search(r"[^a-zA-Z0-9]", mdp)),
    "Sans suite ou mot courant": not any(m in mdp_min for m in MOTIFS_FAIBLES),
}

score = sum(regles.values())
for nom, ok in regles.items():
    print(f"[{'OK' if ok else '--'}] {nom}")
print(f"Score : {score}/{len(regles)}")
