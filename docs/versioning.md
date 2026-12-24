# Versioning

## Semantic Versioning (SemVer)

Le projet suit la convention Semantic Versioning (SemVer) :

```
MAJOR.MINOR.PATCH
```

- **MAJOR** : version majeure introduisant des changements incompatibles.
- **MINOR** : ajout de fonctionnalités compatibles.
- **PATCH** : corrections et améliorations compatibles.

## Convention des tags

Les tags Git de version suivent le format :

```
vMAJOR.MINOR.PATCH
```

Exemple :

```
v0.1.0
```

## Création des tags

Les tags de version sont créés uniquement après fusion de la branche de développement dans `main`.

Une version publiée doit donc toujours correspondre à un état validé de la branche `main`.

## Workflow de développement

Les développements suivent un flux basé sur les Pull Requests :

1. créer une branche dédiée depuis `main` ;
2. réaliser les modifications sur cette branche ;
3. ouvrir une Pull Request vers `main` ;
4. fusionner après validation.

Les conventions détaillées sont décrites dans `docs/development-workflow.md`.
