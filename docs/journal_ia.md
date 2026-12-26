# Journal d'usage de l'IA

Le projet est réalisé avec Claude Code (Anthropic), avec l'accord de l'enseignant.
L'IA écrit le code et les documents et lance les commandes locales. Je garde la
main sur les identifiants, les secrets et la fusion des Pull Requests.

| Date et étape | Outil IA et objectif du prompt | Ce que j'ai retenu | Ce que j'ai vérifié, modifié ou rejeté |
|---|---|---|---|
| 22/12/2026, fiche 2 | Claude Code : endpoint, tests, Dockerfile, `pr-checks` | Flask 3.0.3 est vulnérable (PYSEC-2026-2151) : passage en 3.1.3 | pytest, ruff, bandit, pip-audit et `docker run` en local |
| 22/12/2026, fiche 3 | Claude Code : protection de `main`, quatre PR défectueuses | Sur une PR, l'action Gitleaks ne lit que les commits de la PR | Lecture du journal (6 commits analysés), ajout d'une analyse de tout l'historique |
| 22/12/2026, fiche 4 | Claude Code : manifestes, Argo CD, signature, politique Kyverno ; répétition sur un cluster local 1.33 | Par défaut la politique s'applique aussi aux Deployments | `autogen` désactivé après essai avec une image signée et une non signée |
