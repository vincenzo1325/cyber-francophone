<img width="1344" height="756" alt="image_ab152d6" src="https://github.com/user-attachments/assets/24f8fd77-258a-4920-926a-ba7b49714971" />
# cyber-francophone

Boîte à outils défensive et pédagogique en français, exécutée **100 % en local et hors ligne** sur des données fictives uniquement.

## Structure du dépôt

- `menu.py` : lanceur unique (choix `1` à `6`)
- `dashboard.html` : tableau de bord local hors ligne pour ouvrir `memoire-indices.json` et `rapport-incident.md`
- `outils/` :
  - `check-mdp.py` : vérification de structure et score d'un mot de passe fictif
  - `check-email.py` : contrôle d'en-têtes d'e-mail fictifs (`From` / `Reply-To`, SPF, DKIM, DMARC)
  - `check-url.py` : inspection hors ligne d'une URL fictive
  - `check-hash.py` : calcul et comparaison d'empreinte SHA-256
  - `agent-triage.py` : routage automatique selon le type d'entrée fictive
  - `agent-defensif.py` : agent défensif multi-rôles v5 (boucle bornée, fiches `skills/`, mémoire JSON, vérificateur et validation humaine `o/n`)
- `skills/` : fiches Markdown de règles chargées automatiquement (`email.md`)

## Lancer la suite en local (macOS / Linux)

```bash
mkdir -p outils skills && curl -fL -sS -o menu.py https://raw.githubusercontent.com/vincenzo1325/cyber-francophone/main/menu.py && curl -fL -sS -o skills/email.md https://raw.githubusercontent.com/vincenzo1325/cyber-francophone/main/skills/email.md && for f in check-mdp.py check-email.py check-url.py check-hash.py agent-triage.py agent-defensif.py; do curl -fL -sS -o "outils/$f" "https://raw.githubusercontent.com/vincenzo1325/cyber-francophone/main/outils/$f"; done && python3 menu.py

```

## Règle d'usage

Utilise uniquement des données fictives (aucun vrai mot de passe, e-mail personnel ou lien réel).
