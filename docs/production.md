# Processus de production

## Objectif

Ce document décrit le processus de passage d'une évolution validée vers une version livrable de GPTpython.

## Concepts de versionnement

Le projet distingue trois notions :

- **Commit Git** : représente tout changement dans l'historique du dépôt (code, documentation, configuration).
- **Tag Git SemVer** : identifie un état précis du dépôt correspondant à une version applicative.
- **GitHub Release** : représente une publication destinée aux utilisateurs, associée à un tag.

Une modification documentaire ou interne reste donc parfaitement traçable dans Git sans provoquer automatiquement une nouvelle version.

## Cycle de livraison

Le cycle de production suit :

```
feature/*
    ↓
Pull Request
    ↓
main
    ↓
augmentation de version
    ↓
tag SemVer
    ↓
GitHub Release
    ↓
artefact livrable
```

## Règles de publication

Une GitHub Release est créée uniquement lorsqu'un tag SemVer est créé.

Exemples :

- nouvelle fonctionnalité : `v0.2.0`
- correction de bug : `v0.1.1`
- documentation seule : pas de nouvelle version

## Version de production

Une version de production correspond à :

- un état validé de la branche `main` ;
- un tag Git conforme à SemVer (`vMAJEUR.MINEUR.CORRECTIF`) ;
- une GitHub Release associée ;
- un artefact identifiable.

## Installation

L'installation doit être reproductible depuis un environnement propre :

```bash
python -m venv .venv
pip install -e .
```

## Validation avant livraison

Avant toute publication :

- les tests doivent passer ;
- la CI doit être verte ;
- la documentation doit être à jour.

## Maintenance

Les corrections suivent le même processus :

```
bug
 ↓
branche corrective
 ↓
Pull Request
 ↓
augmentation de version
 ↓
tag
 ↓
publication corrective
```
