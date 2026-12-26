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

## Intégration continue (`ci-main`)

À chaque fusion sur `main` : build unique, publication dans ECR avec le SHA du
commit comme tag, digest, Trivy, SBOM CycloneDX, provenance, puis écriture du tag
dans `deploy/staging`.

- On publie avant de scanner : le digest n'existe qu'après publication, et tout
  le reste porte sur ce digest.
- `ignore-unfixed` : une faille sans correctif ne peut pas être corrigée par nous.
- `paths-ignore: deploy/**` : le commit du tag ne relance pas un build, sinon le
  workflow bouclerait.
- Tags immuables : relancer le même commit est refusé par ECR, une image publiée
  n'est jamais écrasée.
- Le commit du tag est poussé avec un jeton de ma GitHub App, seule autorisée à
  contourner le ruleset de `main`.

## Déploiement continu (Argo CD)

Git décrit l'état voulu : `deploy/staging` et `deploy/prod`, sans Helm. Kustomize
remplace l'image `flask-demo` par l'image ECR et son tag. Les deux Applications
synchronisent seules, suppriment ce qui quitte Git et réparent les écarts.

`promote-prod`, lancé à la main, copie le tag de staging dans `deploy/prod` et
ouvre une Pull Request. L'image n'est pas reconstruite et le workflow ne fusionne
jamais.

`ci-main` signe chaque image par son digest (cosign 2) après tous les contrôles.
Kyverno refuse dans `flask-staging` et `flask-prod` un pod dont l'image
`flask-demo` n'est pas signée.

## Résultats sur EKS (26/12/2026)

Cluster EKS 1.33, 2 nœuds `t3.small`, créé avec Terraform, Argo CD 3.6.7 et Kyverno 1.20.

| Essai | Action | Résultat |
|---|---|---|
| 1 | Supprimer le pod de staging | Le pod revient avec le tag **et** le digest `sha256:cf54ea6e…`, celui que `cosign verify` valide |
| 2 | Créer un pod avec l'image `non-signee` (poussée dans ECR sans signature) | Refusé : `Image flask-demo non signée avec la clé du projet … no signatures found` |
| 3 | PR mettant `non-signee` dans `deploy/staging` | Argo CD applique, le nouveau ReplicaSet ne crée aucun pod (`FailedCreate`, refus de Kyverno), l'ancien pod signé reste en service ; une PR de retour rétablit le tag signé |
| Auto-réparation | `kubectl scale` à 3 réplicas en staging | Argo CD ramène à 1 réplica en moins d'une minute |

Chaîne vérifiée de bout en bout : fusion de la PR, `ci-main` (image au SHA, SBOM de
2133 composants sur la première image, provenance SLSA, signature), commit
`chore(staging)` poussé par la GitHub App, déploiement en staging, puis `promote-prod`
par PR : staging et prod utilisent la même image et le même digest.

![Applications Argo CD](docs/captures/5-argocd-applications.png)
![Arbre de flask-demo-staging : l'ancien ReplicaSet reste actif, celui de l'essai 3 est à zéro](docs/captures/6-argocd-staging.png)

## Écarts avec les fiches

- Flask 3.1.3 au lieu de 3.0.3 : `pip-audit` signale PYSEC-2026-2151.
- `gitleaks-action` v3 au lieu de v2 : la v2 repose sur Node 20, abandonné.
- Les actions sont épinglées par SHA de commit : un tag peut être déplacé.
- `.coveragerc` exclut les tests de la mesure de couverture.
- `ci-main` pousse avec le jeton de la GitHub App ; le jeton par défaut reste en
  lecture seule, alors que la fiche 3 lui donne l'écriture.
- PR de promotion ouverte avec le jeton de la GitHub App : avec le jeton par
  défaut, `pr-checks` ne se lance pas et le ruleset bloquerait la fusion.
- Politique Kyverno : `autogen` désactivé. Sinon Kyverno contrôle aussi les
  Deployments et y remplace le tag par le digest, ce qui laisse Argo CD
  `OutOfSync`.
- Kubernetes 1.33 (imposé) est hors des versions testées par Kyverno 1.20 et
  Argo CD 3.6 ; la combinaison a été essayée sur un cluster local 1.33, puis sur EKS 1.33 (résultats ci-dessus).
