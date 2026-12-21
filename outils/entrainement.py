import importlib.util
from pathlib import Path
import random

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_SCENARIOS = RACINE / "scenarios"
NIVEAUX = {"1": "FAIBLE", "2": "MODÉRÉ", "3": "ÉLEVÉ"}

def charger_agent():
    chemin = RACINE / "outils" / "agent-defensif.py"
    spec = importlib.util.spec_from_file_location("agent_defensif", chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def evaluer_scenario(agent, lignes):
    graphe = {"indices": [], "actions": [], "domaines": set(), "pistes": [], "repetitions": []}
    registre = {
        "identite_email": agent.agent_email,
        "url_hors_ligne": agent.agent_url,
        "rafale_journaux": agent.agent_journaux,
        "skills": agent.agent_skills,
    }
    executees = set()
    for tour in range(1, agent.MAX_TOURS + 1):
        contexte = "\n".join(lignes + graphe["pistes"])
        taches = agent.planificateur(contexte, executees)
        if not taches:
            break
        for tache in taches:
            executees.add(tache)
            registre[tache](lignes, graphe)
        if "skills" in executees and graphe["pistes"] and tour == 1:
            executees.discard("skills")
    gravite, motif = agent.agent_verificateur(executees, graphe)
    return gravite, motif, graphe

def jouer_un_scenario(agent, cible):
    lignes = [l for l in cible.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"\n=== Scénario : {cible.stem} ===")
    for ligne in lignes:
        print(ligne)

    print("\nQuelle gravité estimes-tu ?")
    print("1. FAIBLE   2. MODÉRÉ   3. ÉLEVÉ")
    devine = NIVEAUX.get(input("Ton choix (1 à 3) : ").strip(), "")
    if not devine:
        print("Réponse invalide (comptée comme erreur).")
        return False, cible.stem, "aucune", "non évalué"

    gravite, motif, graphe = evaluer_scenario(agent, lignes)
    print(f"\nTon estimation : {devine}")
    print(f"Verdict agent  : {gravite} — {motif}")
    reussi = devine == gravite
    print("Bien vu !" if reussi else "Pas tout à fait, regarde les indices ci-dessous :")

    if not graphe["indices"]:
        print("- [OK] Aucun indice suspect.")
    for indice in graphe["indices"]:
        print(f"- [ALERTE] {indice}")
    return reussi, cible.stem, devine, gravite

def main():
    fichiers = sorted(DOSSIER_SCENARIOS.glob("*.txt"))
    if not fichiers:
        print("Aucun scénario trouvé dans le dossier scenarios/.")
        return

    print("=== Mode entraînement v2 (scénarios fictifs) ===")
    for idx, fichier in enumerate(fichiers, start=1):
        print(f"{idx}. {fichier.stem}")
    print(f"s. Session complète mélangée ({len(fichiers)} scénarios avec score)")

    choix = input(f"\nChoisis 1 à {len(fichiers)} ou 's' : ").strip().lower()
    agent = charger_agent()

    if choix == "s":
        ordre = list(fichiers)
        random.shuffle(ordre)
        score = 0
        erreurs = []
        for cible in ordre:
            ok, nom, devine, verdict = jouer_un_scenario(agent, cible)
            if ok:
                score += 1
            else:
                erreurs.append((nom, devine, verdict))
        print(f"\n=== Score final : {score} / {len(ordre)} ===")
        if erreurs:
            print("À revoir :")
            for nom, devine, verdict in erreurs:
                print(f"- {nom} : répondu {devine}, attendu {verdict}")
        return

    if not choix.isdigit() or not (1 <= int(choix) <= len(fichiers)):
        print("Choix invalide.")
        return

    jouer_un_scenario(agent, fichiers[int(choix) - 1])

if __name__ == "__main__":
    main()
