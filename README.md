# Portail des Services Administratifs — pilote DevOps Test Test

Application Flask minimale (page d'accueil avec bannière de version, endpoint `/health`),
support du capstone DevOps. Aucune donnée réelle.

- `portal/` : application, tests pytest, Dockerfile
- `Jenkinsfile` : pipeline CI (tests, image Docker, test rapide)
- `CHANGELOG.md` : historique des versions

Chaque push sur `main` déclenche le pipeline Jenkins par webhook GitHub.
Les versions publiées sont taguées `vX.Y.Z` et l'image est sur Docker Hub :
`docker.io/zalehamza/ministry-portal:X.Y.Z`.
