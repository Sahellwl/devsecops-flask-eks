# devsecops-flask-eks

Application Flask livrée en continu sur Amazon EKS avec GitHub Actions et Argo CD.

## Lancer en local

    pip install -r app/requirements-dev.txt
    pytest app --cov=app
    flask --app app/app run

    docker build -t flask-demo --build-arg APP_VERSION=local .
    docker run --rm -p 8080:8080 flask-demo

Routes : `/`, `/healthz`, `/square/<n>`.

## Image

| Image | Taille (`docker images`) |
|---|---|
| flask-demo (distroless) | 90,5 Mo |
| python:3.11-slim | 187 Mo |

Deux étapes : `python:3.11-slim-bookworm` installe les dépendances avec
`pip install --target`, puis `distroless/python3-debian12:nonroot` ne reçoit que
ces dépendances et `app.py`. Pas de shell, pas de pip, utilisateur 65532.

## Écarts avec les fiches

- Flask 3.1.3 au lieu de 3.0.3 : `pip-audit` signale PYSEC-2026-2151.
- `gitleaks-action` v3 au lieu de v2 : la v2 repose sur Node 20, abandonné.
- Les actions sont épinglées par SHA de commit : un tag peut être déplacé.
- `.coveragerc` exclut les tests de la mesure de couverture.
