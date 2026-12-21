import importlib.util
from pathlib import Path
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

if __name__ == "__main__":
    unittest.main()
