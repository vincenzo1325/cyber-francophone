import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

RACINE = Path(__file__).resolve().parent.parent

def charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class TestAgentDefensif(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.agent = charger_module("agent_defensif", RACINE / "outils" / "agent-defensif.py")

    def test_planificateur_detecte_les_volets(self):
        texte = "From: a@exemple.fr\nhttp://exemple.xyz status=401"
        taches = self.agent.planificateur(texte, set())
        self.assertIn("identite_email", taches)
        self.assertIn("url_hors_ligne", taches)
        self.assertIn("rafale_journaux", taches)
        self.assertIn("skills", taches)

    def test_verificateur_classe_en_eleve(self):
        graphe = {
            "indices": ["i1", "i2", "i3"],
            "repetitions": ["domaine-inconnu.xyz (vu 2 fois)"],
        }
        gravite, _ = self.agent.agent_verificateur({"identite_email", "url_hors_ligne"}, graphe)
        self.assertEqual(gravite, "ÉLEVÉ")

    def test_agent_skills_charge_une_fiche_markdown(self):
        ancien_dossier = self.agent.DOSSIER_SKILLS
        try:
            with tempfile.TemporaryDirectory() as tmp:
                dossier = Path(tmp)
                (dossier / "test.md").write_text(
                    "# Compétence : test\n"
                    "mots_cles: colis, douane\n"
                    "action: Vérifier sur le site officiel.\n",
                    encoding="utf-8",
                )
                self.agent.DOSSIER_SKILLS = dossier
                graphe = {"indices": [], "actions": [], "pistes": []}
                trouve = self.agent.agent_skills(["Colis bloqué en douane"], graphe)
                self.assertTrue(trouve)
                self.assertIn("Skill test.md : colis, douane", graphe["indices"])
                self.assertIn("Vérifier sur le site officiel.", graphe["actions"])
        finally:
            self.agent.DOSSIER_SKILLS = ancien_dossier

    def test_agent_memoire_detecte_un_domaine_repete(self):
        ancien_fichier = self.agent.FICHIER_MEMOIRE
        try:
            with tempfile.TemporaryDirectory() as tmp:
                fichier = Path(tmp) / "memoire.json"
                self.agent.FICHIER_MEMOIRE = fichier

                g1 = {"domaines": {"domaine-fictif.xyz"}, "repetitions": []}
                self.agent.agent_memoire(g1)
                self.assertEqual(g1["repetitions"], [])

                g2 = {"domaines": {"domaine-fictif.xyz"}, "repetitions": []}
                self.agent.agent_memoire(g2)
                self.assertEqual(g2["repetitions"], ["domaine-fictif.xyz (vu 2 fois)"])

                contenu = json.loads(fichier.read_text(encoding="utf-8"))
                self.assertEqual(contenu["domaines_vus"]["domaine-fictif.xyz"], 2)
        finally:
            self.agent.FICHIER_MEMOIRE = ancien_fichier

    def test_check_texte_detecte_homographe_et_invisible(self):
        mod = charger_module("check_texte", RACINE / "outils" / "check-texte.py")
        alertes = mod.analyser_texte("b\u0430nque\u200b-exemple.fr")
        self.assertEqual(len(alertes), 2)

    def test_check_fichier_detecte_double_extension_et_rlo(self):
        mod = charger_module("check_fichier", RACINE / "outils" / "check-fichier.py")
        alertes = mod.analyser_nom_fichier("facture\u202efdp.exe")
        self.assertTrue(any("RLO/LRO" in a for a in alertes))
        self.assertTrue(any(".exe" in a for a in alertes))
        double = mod.analyser_nom_fichier("facture.pdf.exe")
        self.assertTrue(any("Double extension" in a for a in double))

if __name__ == "__main__":
    unittest.main()
