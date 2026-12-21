# cyber-francophone

Boîte à outils défensive et pédagogique en français, exécutée **100 % en local et hors ligne** sur des données fictives uniquement.

## Structure du dépôt

- `menu.py` : lanceur unique (choix `1` à `10`)
- `dashboard.html` : tableau de bord local hors ligne pour ouvrir `memoire-indices.json` et `rapport-incident.md`
- `outils/` :
  - `check-mdp.py` : vérification de structure et score d'un mot de passe fictif
  - `check-email.py` : contrôle d'en-têtes d'e-mail fictifs (`From` / `Reply-To`, SPF, DKIM, DMARC)
  - `check-url.py` : inspection hors ligne d'une URL fictive
  - `check-hash.py` : calcul et comparaison d'empreinte SHA-256
  - `agent-triage.py` : routage automatique selon le type d'entrée fictive
  - `agent-defensif.py` : agent défensif multi-rôles v6 (boucle bornée, `texte_unicode`, `nom_fichier`, fiches `skills/`, mémoire JSON, vérificateur et validation humaine `o/n`)
  - `check-texte.py` : détection hors ligne des caractères invisibles (`ZWSP`, `ZWNJ`, `ZWJ`, `BOM`) et des mélanges d'alphabets (`LATIN`, `CYRILLIC`, `GREEK`)
  - `check-fichier.py` : détection hors ligne des doubles extensions trompeuses (ex. `.pdf.exe`), des extensions à risque et des caractères `RLO`/`LRO`
  - `entrainement.py` : mode entraînement v2 (scénario au choix ou session complète mélangée `s` avec score final)
- `skills/` : fiches Markdown de règles chargées automatiquement (`email.md`, `colis.md`, `impots.md`, `support.md`, ainsi que `MODELE.md` pour contribuer)
- `scenarios/` : cas fictifs prêts à charger (`colis.txt`, `faux-positif.txt`, `rafale.txt`, `virement.txt`)
- `tests/test_outils.py` : suite de 6 tests unitaires exécutée automatiquement par GitHub Actions

## Lancer la suite en local (macOS / Linux)

```bash
mkdir -p outils skills scenarios tests && curl -fL -sS -o menu.py https://githubusercontent.com && curl -fL -sS -o dashboard.html https://githubusercontent.com && for s in email.md colis.md impots.md support.md MODELE.md; do curl -fL -sS -o "skills/s" "https://githubusercontent.com"; done && for f in check-mdp.py check-email.py check-url.py check-hash.py agent-triage.py agent-defensif.py check-texte.py check-fichier.py entrainement.py; do curl -fL -sS -o "outils/f" "https://githubusercontent.com"; done && python3 menu.py
```

## Lancer les tests unitaires

```bash
curl -fL -sS -o tests/test_outils.py https://githubusercontent.com && python3 -m unittest discover -s tests -v
```

## Règle d'usage

Utilise uniquement des données fictives (aucun vrai mot de passe, e-mail personnel ou lien réel).
