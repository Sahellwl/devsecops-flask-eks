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

## Contrôles des Pull Requests

`pr-checks` lance quatre jobs indépendants. `main` est protégée par un ruleset :
PR obligatoire, une approbation, les quatre jobs verts. J'approuve moi-même les
PR : elles sont ouvertes par ma GitHub App, faute de coéquipier.

Quatre PR volontairement défectueuses, fermées sans fusion :

| PR | Défaut | Job qui bloque | Message du journal |
|---|---|---|---|
| #2 | un test faux | `tests` | `1 failed, 3 passed` |
| #3 | une fonction sans test | `tests` | couverture 65 % < 80 % |
| #4 | `subprocess.run("ls", shell=True)` | `bandit` | B602 |
| #5 | faux jeton `ghp_` tiré au hasard | `gitleaks` | règle `github-pat` |

![Test en échec](docs/captures/1-test-en-echec.png)
![Couverture insuffisante](docs/captures/2-couverture.png)
![Code à risque](docs/captures/3-code-a-risque.png)
![Faux secret](docs/captures/4-faux-secret.png)

Sur une PR, `gitleaks-action` n'analyse que les commits de la PR. Une seconde
étape lance donc `gitleaks git` sur tout l'historique.

## Écarts avec les fiches

- Flask 3.1.3 au lieu de 3.0.3 : `pip-audit` signale PYSEC-2026-2151.
- `gitleaks-action` v3 au lieu de v2 : la v2 repose sur Node 20, abandonné.
- Les actions sont épinglées par SHA de commit : un tag peut être déplacé.
- `.coveragerc` exclut les tests de la mesure de couverture.
