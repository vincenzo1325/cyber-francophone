<img width="1344" height="756" alt="image_ab152d6" src="https://github.com/user-attachments/assets/0aa849bd-ca64-4084-a616-9ec9107a4ad7" />
# Cyber francophone

Bienvenue dans une communauté francophone dédiée à l’apprentissage de la cybersécurité **éducative, légale et défensive**. On y partage des ressources, des questions, des ateliers et des retours d’expérience dans un cadre bienveillant.

> **Règle essentielle :** toute expérimentation doit se faire sur vos propres systèmes, dans un laboratoire isolé ou sur une plateforme qui l’autorise explicitement. Pas de malware actif, de données personnelles ni de cible non autorisée.

## Rejoindre la communauté

- [Ouvrir les Discussions](https://github.com/vincenzo1325/cyber-francophone/discussions) — entraide, veille et échanges.
- [Lire le code de conduite](CODE_OF_CONDUCT.md) et le [guide de contribution](CONTRIBUTING.md).
- [Commencer avec les ressources pour débutants](docs/ressources-debutant.md).
- [Visiter le site vitrine](https://vincenzo1325.github.io/cyber-francophone/).

GitHub Discussions doit être activé dans **Settings → General → Features → Discussions**. Les catégories proposées ci-dessous sont à créer dans **Discussions → Edit categories**.

## Catégories de Discussions recommandées

| Catégorie | Type GitHub | Usage |
| --- | --- | --- |
| Annonces | Announcement | Nouvelles et informations de l’équipe, publications réservées aux mainteneurs. |
| Questions & entraide | Q&A | Questions techniques légales ; marquer la meilleure réponse quand le problème est résolu. |
| Veille & actualités | Discussion | Actualités commentées avec sources fiables et contexte. |
| Ressources & tutoriels | Discussion | Guides, livres, cours et ressources pédagogiques. |
| Ateliers & CTF | Discussion | Exercices sur plateformes autorisées, événements et retours de CTF. |
| Idées | Ideas | Propositions d’amélioration de la communauté et du dépôt. |
| Sondages | Poll | Choix collectifs et retours ponctuels. |

## Arborescence

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── config.yml
│   │   ├── outil-open-source.yml
│   │   └── write-up-ctf.yml
│   └── workflows/
│       └── secret-scan.yml
├── docs/
│   └── ressources-debutant.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── README.md
└── index.html
```

Les issues servent à proposer des outils ou des write-ups ; les questions et échanges ouverts ont leur place dans les Discussions. Le site `index.html` peut être publié avec GitHub Pages en choisissant **Deploy from a branch → main → /(root)** dans **Settings → Pages**.

## Sécurité

Le workflow de pull request recherche les secrets connus avec Gitleaks. Ne publiez jamais de vrais identifiants, même révoqués : remplacez-les par des valeurs fictives. Pour signaler une vulnérabilité concernant le dépôt, ne la publiez pas dans une issue ou une discussion publique ; utilisez le signalement privé de vulnérabilité de GitHub s’il est activé.
