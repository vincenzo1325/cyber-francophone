import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_SCENARIOS = RACINE / "scenarios"
NIVEAUX = {"1": "FAIBLE", "2": "MODÉRÉ", "3": "ÉLEVÉ"}

def charger_agent():
    chemin = RACINE / "outils" / "agent-defensif.py"
    spec = importlib.util.spec_from_file_location("agent_defensif", chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def evaluer_scenario(lignes):
    agent = charger_agent()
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

def main():
    fichiers = sorted(DOSSIER_SCENARIOS.glob("*.txt"))
    if not fichiers:
        print("Aucun scénario trouvé dans le dossier scenarios/.")
        return

    print("=== Mode entraînement (scénarios fictifs) ===")
    for idx, fichier in enumerate(fichiers, start=1):
        print(f"{idx}. {fichier.stem}")

    choix = input(f"\nChoisis un scénario (1 à {len(fichiers)}) : ").strip()
    if not choix.isdigit() or not (1 <= int(choix) <= len(fichiers)):
        print("Choix invalide.")
        return

    cible = fichiers[int(choix) - 1]
    lignes = [l for l in cible.read_text(encoding="utf-8").splitlines() if l.strip()]

    print("\n--- Scénario fictif ---")
    for ligne in lignes:
        print(ligne)

    print("\nQuelle gravité estimes-tu ?")
    print("1. FAIBLE   2. MODÉRÉ   3. ÉLEVÉ")
    devine = NIVEAUX.get(input("Ton choix (1 à 3) : ").strip(), "")
    if not devine:
        print("Réponse invalide.")
        return

    gravite, motif, graphe = evaluer_scenario(lignes)
    print(f"\nTon estimation : {devine}")
    print(f"Verdict agent  : {gravite} — {motif}")
    print("Bien vu !" if devine == gravite else "Pas tout à fait, regarde les indices ci-dessous :")

    if not graphe["indices"]:
        print("- [OK] Aucun indice suspect.")
    for indice in graphe["indices"]:
        print(f"- [ALERTE] {indice}")

if __name__ == "__main__":
    main()
