from datetime import datetime
import ipaddress
import json
from pathlib import Path
import re
from urllib.parse import urlparse

MOTS_PIEGES = ("login", "connexion", "verify", "securite", "urgent", "banque")
RACCOURCISSEURS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly")
DOSSIER_SKILLS = Path("skills")
FICHIER_MEMOIRE = Path("memoire-indices.json")
FICHIER_RAPPORT = Path("rapport-incident.md")


def planificateur(lignes):
    texte = "\n".join(lignes).lower()
    taches = []
    if "from:" in texte or "authentication-results:" in texte:
        taches.append("identite_email")
    if "http://" in texte or "https://" in texte:
        taches.append("url_hors_ligne")
    if "status=" in texte or "path=" in texte or "404" in texte or "401" in texte:
        taches.append("rafale_journaux")
    return taches


def agent_email(lignes, graphe):
    def domaine(ligne):
        m = re.search(r"@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", ligne)
        return m.group(1).lower() if m else ""

    d_from = domaine(next((l for l in lignes if l.lower().startswith("from:")), ""))
    d_reply = domaine(next((l for l in lignes if l.lower().startswith("reply-to:")), ""))
    auth = " ".join(l.lower() for l in lignes if l.lower().startswith("authentication-results:"))

    if d_reply:
        graphe["domaines"].add(d_reply)
    if d_from and d_reply and d_from != d_reply:
        graphe["indices"].append(f"Reply-To ({d_reply}) != From ({d_from})")
        graphe["actions"].append("Mettre le message en quarantaine et vérifier l'expéditeur.")
    for proto in ("spf", "dkim", "dmarc"):
        if f"{proto}=fail" in auth or f"{proto}=softfail" in auth:
            graphe["indices"].append(f"{proto.upper()} en échec")


def agent_url(lignes, graphe):
    urls = re.findall(r"https?://[^\s]+", "\n".join(lignes))
    for url in urls:
        info = urlparse(url)
        hote = (info.hostname or "").lower()
        if hote:
            graphe["domaines"].add(hote)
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
        graphe["actions"].append("Ne pas ouvrir le lien et bloquer le domaine fictif.")


def agent_journaux(lignes, graphe):
    chemins = set(re.findall(r"path=([^\s]+)", "\n".join(lignes)))
    erreurs = sum(1 for l in lignes if "status=401" in l or "status=403" in l or "status=404" in l)
    if len(chemins) >= 3 or erreurs >= 3:
        graphe["indices"].append(
            f"Rafale simulée : {len(chemins)} chemins testés, {erreurs} erreurs client"
        )
        graphe["actions"].append(
            "Activer une limite de débit (rate limiting) et la double authentification."
        )


def agent_skills(lignes, graphe):
    if not DOSSIER_SKILLS.is_dir():
        return
    texte = "\n".join(lignes).lower()
    for fiche in sorted(DOSSIER_SKILLS.glob("*.md")):
        mots = []
        action = ""
        for ligne in fiche.read_text(encoding="utf-8").splitlines():
            propre = ligne.strip()
            if propre.lower().startswith("mots_cles:"):
                brut = propre.split(":", 1)[1]
                mots = [m.strip().lower() for m in brut.split(",") if m.strip()]
            elif propre.lower().startswith("action:"):
                action = propre.split(":", 1)[1].strip()
        trouves = [m for m in mots if m in texte]
        if trouves:
            graphe["indices"].append(f"Skill {fiche.name} : {', '.join(trouves)}")
            if action:
                graphe["actions"].append(action)


def agent_memoire(graphe):
    memoire = {"domaines_vus": {}}
    if FICHIER_MEMOIRE.is_file():
        try:
            memoire = json.loads(FICHIER_MEMOIRE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            memoire = {"domaines_vus": {}}

    vus = memoire.setdefault("domaines_vus", {})
    for dom in sorted(graphe["domaines"]):
        vus[dom] = vus.get(dom, 0) + 1
        if vus[dom] >= 2:
            graphe["repetitions"].append(f"{dom} (vu {vus[dom]} fois)")

    FICHIER_MEMOIRE.write_text(json.dumps(memoire, indent=2, ensure_ascii=False), encoding="utf-8")


def agent_verificateur(taches, graphe):
    score = len(graphe["indices"]) + 2 * len(graphe["repetitions"])
    if len(taches) >= 2 or score >= 5:
        return "ÉLEVÉ", "Plusieurs signaux corrélés entre sous-agents ou domaine répété."
    if score >= 2:
        return "MODÉRÉ", "Signaux présents mais limités à un seul volet d'analyse."
    return "FAIBLE", "Aucun signal fort ou indice isolé à surveiller simplement."


def validation_humaine(actions):
    decisions = []
    uniques = list(dict.fromkeys(actions))
    if not uniques:
        return decisions

    print("\n=== Validation humaine (simulation locale) ===")
    for action in uniques:
        rep = input(f"Approuver cette action : « {action} » ? (o/n) : ").strip().lower()
        statut = "APPROUVÉE" if rep in ("o", "oui", "y", "yes") else "REFUSÉE"
        decisions.append((action, statut))
    return decisions


def exporter_rapport(taches, graphe, gravite, motif, decisions):
    horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lignes = [
        f"## Rapport d'incident fictif ({horodatage})",
        f"- **Gravité** : `{gravite}` ({motif})",
        f"- **Sous-agents activés** : {', '.join(taches) or 'aucun'}",
        "",
        "### Indices retenus",
    ]
    lignes.extend([f"- {i}" for i in graphe["indices"]] or ["- Aucun indice suspect."])
    if graphe["repetitions"]:
        lignes.append("")
        lignes.append("### Domaines déjà vus (mémoire JSON)")
        lignes.extend(f"- {r}" for r in graphe["repetitions"])
    lignes.append("")
    lignes.append("### Plan de défense et décisions humaines")
    if decisions:
        lignes.extend(f"- `[{statut}]` {action}" for action, statut in decisions)
    else:
        lignes.append("- Aucune action urgente.")
    FICHIER_RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def main():
    print("Agent défensif multi-rôles v4 (mode FICTIF hors ligne + skills).")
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

    graphe = {"indices": [], "actions": [], "domaines": set(), "repetitions": []}
    taches = planificateur(lignes)
    print(f"\n[Planificateur] Sous-agents activés : {', '.join(taches) or 'aucun'}")

    registre = {
        "identite_email": agent_email,
        "url_hors_ligne": agent_url,
        "rafale_journaux": agent_journaux,
    }
    for tache in taches:
        registre[tache](lignes, graphe)

    agent_skills(lignes, graphe)
    agent_memoire(graphe)
    gravite, motif = agent_verificateur(taches, graphe)
    print(f"\n[Vérificateur] Gravité : {gravite} — {motif}")
    for rep in graphe["repetitions"]:
        print(f"[MÉMOIRE] Domaine répété : {rep}")

    decisions = validation_humaine(graphe["actions"])
    exporter_rapport(taches, graphe, gravite, motif, decisions)
    print(f"\n[Rapport] Exporté dans {FICHIER_RAPPORT} (mémoire : {FICHIER_MEMOIRE})")


if __name__ == "__main__":
    main()
