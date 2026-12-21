from datetime import datetime
import importlib.util
import ipaddress
import json
from pathlib import Path
import re
from urllib.parse import urlparse

MAX_TOURS = 4
DOSSIER_OUTILS = Path(__file__).resolve().parent
MOTS_PIEGES = ("login", "connexion", "verify", "securite", "urgent", "banque")
RACCOURCISSEURS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly")
DOSSIER_SKILLS = Path("skills")
FICHIER_MEMOIRE = Path("memoire-indices.json")
FICHIER_RAPPORT = Path("rapport-incident.md")
MOTIF_FICHIER = re.compile(r"\b[\w\u202d\u202e.-]+\.[a-zA-Z0-9]{2,7}\b")

def charger_outil(nom_module, nom_fichier):
    chemin = DOSSIER_OUTILS / nom_fichier
    if not chemin.is_file():
        return None
    spec = importlib.util.spec_from_file_location(nom_module, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def ajouter_unique(liste, element):
    if element not in liste:
        liste.append(element)
        return True
    return False

def planificateur(texte, faits_faits):
    bas = texte.lower()
    taches = []
    if ("from:" in bas or "authentication-results:" in bas) and "identite_email" not in faits_faits:
        taches.append("identite_email")
    if ("http://" in bas or "https://" in bas) and "url_hors_ligne" not in faits_faits:
        taches.append("url_hors_ligne")
    if any(k in bas for k in ("status=", "path=", "404", "401", "403")) and "rafale_journaux" not in faits_faits:
        taches.append("rafale_journaux")
    if "texte_unicode" not in faits_faits:
        taches.append("texte_unicode")
    if MOTIF_FICHIER.search(texte) and "nom_fichier" not in faits_faits:
        taches.append("nom_fichier")
    if "skills" not in faits_faits:
        taches.append("skills")
    return taches

def agent_email(lignes, graphe):
    def domaine(ligne):
        m = re.search(r"@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", ligne)
        return m.group(1).lower() if m else ""

    d_from = domaine(next((l for l in lignes if l.lower().startswith("from:")), ""))
    d_reply = domaine(next((l for l in lignes if l.lower().startswith("reply-to:")), ""))
    auth = " ".join(l.lower() for l in lignes if l.lower().startswith("authentication-results:"))

    nouveau = False
    if d_reply:
        graphe["domaines"].add(d_reply)
        graphe["pistes"].append(d_reply)
    if d_from and d_reply and d_from != d_reply:
        nouveau |= ajouter_unique(graphe["indices"], f"Reply-To ({d_reply}) != From ({d_from})")
        ajouter_unique(graphe["actions"], "Mettre le message en quarantaine et vérifier l'expéditeur.")
    for proto in ("spf", "dkim", "dmarc"):
        if f"{proto}=fail" in auth or f"{proto}=softfail" in auth:
            nouveau |= ajouter_unique(graphe["indices"], f"{proto.upper()} en échec")
    return nouveau

def agent_url(lignes, graphe):
    urls = re.findall(r"https?://[^\s]+", "\n".join(lignes))
    nouveau = False
    for url in urls:
        info = urlparse(url)
        hote = (info.hostname or "").lower()
        if hote:
            graphe["domaines"].add(hote)
            graphe["pistes"].append(hote)
        if info.scheme != "https":
            nouveau |= ajouter_unique(graphe["indices"], f"URL non chiffrée : {hote}")
        try:
            ipaddress.ip_address(hote)
            nouveau |= ajouter_unique(graphe["indices"], f"Adresse IP brute dans l'URL : {hote}")
        except ValueError:
            pass
        if hote in RACCOURCISSEURS:
            nouveau |= ajouter_unique(graphe["indices"], f"Lien raccourci : {hote}")
        if hote.count(".") >= 3 or any(m in url.lower() for m in MOTS_PIEGES):
            nouveau |= ajouter_unique(graphe["indices"], f"URL suspecte : {url}")
    if urls:
        ajouter_unique(graphe["actions"], "Ne pas ouvrir le lien et bloquer le domaine fictif.")
    return nouveau

def agent_journaux(lignes, graphe):
    chemins = set(re.findall(r"path=([^\s]+)", "\n".join(lignes)))
    erreurs = sum(1 for l in lignes if any(code in l for code in ("status=401", "status=403", "status=404")))
    if len(chemins) >= 3 or erreurs >= 3:
        ajouter_unique(graphe["actions"], "Activer une limite de débit (rate limiting) et la double authentification.")
        return ajouter_unique(
            graphe["indices"],
            f"Rafale simulée : {len(chemins)} chemins testés, {erreurs} erreurs client",
        )
    return False

def agent_texte(lignes, graphe):
    mod = charger_outil("check_texte", "check-texte.py")
    if mod is None:
        return False
    alertes = mod.analyser_texte("\n".join(lignes))
    nouveau = False
    for alerte in alertes:
        nouveau |= ajouter_unique(graphe["indices"], alerte)
    if alertes:
        ajouter_unique(graphe["actions"], "Ressaisir l'adresse ou le texte à la main sans copier-coller.")
    return nouveau

def agent_fichier(lignes, graphe):
    mod = charger_outil("check_fichier", "check-fichier.py")
    if mod is None:
        return False
    nouveau = False
    trouve = False
    for candidat in MOTIF_FICHIER.findall("\n".join(lignes)):
        for alerte in mod.analyser_nom_fichier(candidat):
            trouve = True
            nouveau |= ajouter_unique(graphe["indices"], f"{candidat} : {alerte}")
    if trouve:
        ajouter_unique(graphe["actions"], "Ne pas ouvrir la pièce jointe fictive et l'isoler.")
    return nouveau

def agent_skills(lignes, graphe):
    if not DOSSIER_SKILLS.is_dir():
        return False
    texte = ("\n".join(lignes) + "\n" + "\n".join(graphe["pistes"])).lower()
    nouveau = False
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
            nouveau |= ajouter_unique(graphe["indices"], f"Skill {fiche.name} : {', '.join(trouves)}")
            if action:
                ajouter_unique(graphe["actions"], action)
    return nouveau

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
            ajouter_unique(graphe["repetitions"], f"{dom} (vu {vus[dom]} fois)")

    FICHIER_MEMOIRE.write_text(json.dumps(memoire, indent=2, ensure_ascii=False), encoding="utf-8")

def agent_verificateur(executees, graphe):
    score = len(graphe["indices"]) + 2 * len(graphe["repetitions"])
    if len(executees) >= 3 or score >= 5:
        return "ÉLEVÉ", "Plusieurs signaux corrélés sur la boucle ou domaine répété."
    if score >= 2:
        return "MODÉRÉ", "Signaux présents mais limités."
    return "FAIBLE", "Aucun signal fort ou indice isolé à surveiller simplement."

def validation_humaine(actions):
    decisions = []
    if not actions:
        return decisions
    print("\n=== Validation humaine (simulation locale) ===")
    for action in actions:
        rep = input(f"Approuver cette action : « {action} » ? (o/n) : ").strip().lower()
        statut = "APPROUVÉE" if rep in ("o", "oui", "y", "yes") else "REFUSÉE"
        decisions.append((action, statut))
    return decisions

def exporter_rapport(journal, graphe, gravite, motif, decisions):
    horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lignes = [
        f"## Rapport d'incident fictif ({horodatage})",
        f"- **Gravité** : `{gravite}` ({motif})",
        "",
        "### Journal de boucle autonome",
    ]
    lignes.extend(f"- {etape}" for etape in journal)
    lignes.append("")
    lignes.append("### Indices retenus")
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
    print("Agent défensif autonome v6 (boucle bornée + Unicode + fichiers, mode FICTIF).")
    print("Colle un scénario fictif (ligne vide pour lancer la boucle) :")
    lignes = []
    while True:
        ligne = input()
        if not ligne.strip():
            break
        lignes.append(ligne)

    if not lignes:
        print("Aucune donnée fictive saisie.")
        return

    graphe = {"indices": [], "actions": [], "domaines": set(), "pistes": [], "repetitions": []}
    registre = {
        "identite_email": agent_email,
        "url_hors_ligne": agent_url,
        "rafale_journaux": agent_journaux,
        "texte_unicode": agent_texte,
        "nom_fichier": agent_fichier,
        "skills": agent_skills,
    }
    executees = set()
    journal = []

    for tour in range(1, MAX_TOURS + 1):
        contexte = "\n".join(lignes + graphe["pistes"])
        taches = planificateur(contexte, executees)
        if not taches:
            journal.append(f"Tour {tour} : convergence atteinte (plus de nouvelle piste).")
            print(f"[Tour {tour}] Convergence atteinte.")
            break
        nouveaux_indices = False
        for tache in taches:
            executees.add(tache)
            nouveaux_indices |= registre[tache](lignes, graphe)
        msg = f"Tour {tour} : {', '.join(taches)} -> {'nouveaux indices' if nouveaux_indices else 'aucun nouvel indice'}"
        journal.append(msg)
        print(f"[{msg}]")
        if "skills" in executees and graphe["pistes"] and tour == 1:
            executees.discard("skills")

    agent_memoire(graphe)
    gravite, motif = agent_verificateur(executees, graphe)
    print(f"\n[Vérificateur] Gravité : {gravite} — {motif}")
    for rep in graphe["repetitions"]:
        print(f"[MÉMOIRE] Domaine répété : {rep}")

    decisions = validation_humaine(graphe["actions"])
    exporter_rapport(journal, graphe, gravite, motif, decisions)
    print(f"\n[Rapport] Exporté dans {FICHIER_RAPPORT} (mémoire : {FICHIER_MEMOIRE})")

if __name__ == "__main__":
    main()
