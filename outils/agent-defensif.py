import ipaddress
import re
from urllib.parse import urlparse

MOTS_PIEGES = ("login", "connexion", "verify", "securite", "urgent", "banque")
RACCOURCISSEURS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly")


def planificateur(lignes: list[str]) -> list[str]:
    texte = "\n".join(lignes).lower()
    taches = []
    if "from:" in texte or "authentication-results:" in texte:
        taches.append("identite_email")
    if "http://" in texte or "https://" in texte:
        taches.append("url_hors_ligne")
    if "status=" in texte or "path=" in texte or "404" in texte or "401" in texte:
        taches.append("rafale_journaux")
    return taches


def agent_email(lignes: list[str], graphe: dict) -> None:
    def domaine(ligne: str) -> str:
        m = re.search(r"@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", ligne)
        return m.group(1).lower() if m else ""

    d_from = domaine(next((l for l in lignes if l.lower().startswith("from:")), ""))
    d_reply = domaine(next((l for l in lignes if l.lower().startswith("reply-to:")), ""))
    auth = " ".join(l.lower() for l in lignes if l.lower().startswith("authentication-results:"))

    if d_from and d_reply and d_from != d_reply:
        graphe["indices"].append(f"Reply-To ({d_reply}) != From ({d_from})")
        graphe["actions"].append("Mettre le message en quarantaine et vérifier l'expéditeur.")
    for proto in ("spf", "dkim", "dmarc"):
        if f"{proto}=fail" in auth or f"{proto}=softfail" in auth:
            graphe["indices"].append(f"{proto.upper()} en échec")


def agent_url(lignes: list[str], graphe: dict) -> None:
    urls = re.findall(r"https?://[^\s]+", "\n".join(lignes))
    for url in urls:
        info = urlparse(url)
        hote = (info.hostname or "").lower()
        if info.scheme != "https":
            graphe["indices"].append(f"URL non chiffrée : {hote}")
        try:
            ipaddress.ip_address(hote)
            graphe["indices"].append(f"Adresse IP brute dans l'URL : {hote}")
        except ValueError:
            pass
        if hote in RACCOURCISSEURS:
            graphe["indices"].append(f"Lien raccourci : {hote}")
        if hote.count(".") >= 3 or any(m in url.lower() for m in MOTS_PIEGES):
            graphe["indices"].append(f"URL suspecte : {url}")
    if urls:
        graphe["actions"].append("Ne pas ouvrir le lien et bloquer le domaine fictif dans la règle de filtrage.")


def agent_journaux(lignes: list[str], graphe: dict) -> None:
    chemins = set(re.findall(r"path=([^\s]+)", "\n".join(lignes)))
    erreurs = sum(1 for l in lignes if "status=401" in l or "status=403" in l or "status=404" in l)
    if len(chemins) >= 3 or erreurs >= 3:
        graphe["indices"].append(
            f"Rafale simulée : {len(chemins)} chemins testés, {erreurs} erreurs client"
        )
        graphe["actions"].append(
            "Activer une limite de débit (rate limiting) et la double authentification résistante au phishing."
        )


def main() -> None:
    print("Agent défensif multi-rôles (mode FICTIF hors ligne).")
    print("Colle un scénario fictif (ligne vide pour lancer le planificateur) :")
    lignes = []
    while True:
        ligne = input()
        if not ligne.strip():
            break
        lignes.append(ligne)

    if not lignes:
        print("Aucune donnée fictive saisie.")
        return

    graphe = {"indices": [], "actions": []}
    taches = planificateur(lignes)
    print(f"\n[Planificateur] Sous-agents activés : {', '.join(taches) or 'aucun'}")

    registre = {
        "identite_email": agent_email,
        "url_hors_ligne": agent_url,
        "rafale_journaux": agent_journaux,
    }
    for tache in taches:
        registre[tache](lignes, graphe)

    print("\n=== Graphe d'indices ===")
    if not graphe["indices"]:
        print("[OK] Aucun signal suspect détecté dans ce scénario.")
    for indice in graphe["indices"]:
        print(f"[ALERTE] {indice}")

    if graphe["actions"]:
        print("\n=== Plan de défense recommandé ===")
        for action in dict.fromkeys(graphe["actions"]):
            print(f"-> {action}")


if __name__ == "__main__":
    main()
