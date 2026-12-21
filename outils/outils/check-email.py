import re


def extraire_domaine(ligne: str) -> str:
    match = re.search(r"@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", ligne)
    return match.group(1).lower() if match else ""


print("Colle des en-têtes d'e-mail FICTIFS (ligne vide pour terminer) :")
lignes = []
while True:
    ligne = input()
    if not ligne.strip():
        break
    lignes.append(ligne)

texte = "\n".join(lignes)
domaine_from = extraire_domaine(next((l for l in lignes if l.lower().startswith("from:")), ""))
domaine_reply = extraire_domaine(next((l for l in lignes if l.lower().startswith("reply-to:")), ""))
auth = " ".join(l.lower() for l in lignes if l.lower().startswith("authentication-results:"))

print("\n--- Résultat ---")
if domaine_from and domaine_reply and domaine_from != domaine_reply:
    print(f"[ALERTE] Reply-To différent de From ({domaine_reply} != {domaine_from})")
else:
    print("[OK] Pas d'écart détecté entre From et Reply-To")

for proto in ("spf", "dkim", "dmarc"):
    if f"{proto}=pass" in auth:
        print(f"[OK] {proto.upper()} validé")
    elif f"{proto}=fail" in auth or f"{proto}=softfail" in auth:
        print(f"[ALERTE] {proto.upper()} en échec")
    else:
        print(f"[--] {proto.upper()} absent de l'extrait")
