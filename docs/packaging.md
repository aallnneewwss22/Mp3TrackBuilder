# Empaquetage de GPTpython

Ce document décrit l'état actuel de l'empaquetage de GPTpython ainsi que les étapes utilisées pour valider un paquet Python distribuable.

## Construction du paquet

Installer les dépendances de développement :

```powershell
pip install .[dev]
```

Générer les artefacts du paquet :

```powershell
python -m build
```

Les fichiers générés sont placés dans le répertoire `dist/`.

## Installation locale

Une installation locale peut être testée avec :

```powershell
pip install .
```

L'application peut ensuite être lancée avec :

```powershell
python -m gptpython
```

## État actuel

Le projet est préparé pour une distribution sous forme de paquet Python. La publication sur PyPI sera traitée séparément après finalisation des métadonnées de publication et du workflow de release.
