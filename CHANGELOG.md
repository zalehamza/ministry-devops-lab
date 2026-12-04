# Historique des versions — portail pilote

| Version | Changement | Contenu |
|---|---|---|
| 1.0.0 | CR-001 | Bannière du portail en français ; image durcie (Alpine à jour, pip retiré) ; 0 vulnérabilité HIGH/CRITICAL (Trivy). |

Chaque version est taguée `vX.Y.Z` dans Git et publiée sur Docker Hub
(`docker.io/zalehamza/ministry-portal:X.Y.Z`). Chaque commit poussé sur `main`
déclenche automatiquement le pipeline Jenkins (tests, image, test rapide).
