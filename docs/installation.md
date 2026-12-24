# Installation de GPTpython

## Objectif

GPTpython est distribué sous forme d'artefacts attachés aux GitHub Releases.

Cette méthode permet d'installer une version précise sans passer par PyPI.

## Pré-requis

- Python 3 installé
- un environnement virtuel recommandé

## Créer un environnement virtuel

Sous Windows :

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Sous Linux/macOS :

```bash
python -m venv .venv
source .venv/bin/activate
```

## Télécharger une release

Depuis la page Releases du dépôt GitHub, télécharger le fichier wheel :

```
gptpython-X.Y.Z-py3-none-any.whl
```

## Installer GPTpython

```bash
pip install gptpython-X.Y.Z-py3-none-any.whl
```

## Vérifier l'installation

```bash
python -c "import gptpython; print(gptpython.__version__)"
```

## Désinstallation

```bash
pip uninstall gptpython
```

## Cycle de distribution

Le flux de livraison est :

```
tag vX.Y.Z
    ↓
GitHub Actions
    ↓
construction wheel + sdist
    ↓
validation du package
    ↓
GitHub Release avec artefacts
```
