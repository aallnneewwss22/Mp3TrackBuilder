# Génération de l'installeur Windows

## Prérequis

- Windows
- Inno Setup installé

## Génération

1. Ouvrir `installer/GPTpython.iss` avec Inno Setup.
2. Adapter les constantes de version si nécessaire.
3. Compiler le script.

Le résultat produit un installeur Windows autonome.

## Architecture

Le script est volontairement préparé pour une évolution future avec un environnement Python embarqué (voir PR29).
