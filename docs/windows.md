# Préparation Windows pour Mp3TrackBuilder

Ce guide explique comment préparer un environnement Windows pour utiliser ou développer Mp3TrackBuilder.

L'installation officielle d'une version publiée se fait depuis une GitHub Release :

[Installation](installation.md)

## Prérequis

- Windows 10 ou Windows 11
- Python 3.12 ou supérieur
- Git (recommandé)

Vérifier les installations :

```powershell
python --version
git --version
```

## Préparer un environnement virtuel

Créer un environnement :

```powershell
python -m venv .venv
```

Activation PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Si PowerShell bloque l'exécution des scripts :

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Installation pour le développement

Après avoir cloné le dépôt :

```powershell
git clone https://github.com/aallnneewwss22/Mp3TrackBuilder.git
cd Mp3TrackBuilder
```

Installer en mode développement :

```powershell
python -m pip install --upgrade pip
pip install -e .
```

Pour les dépendances de développement :

```powershell
pip install -e ".[dev]"
```

## Premier lancement

```powershell
python -m mp3trackbuilder
```

ou :

```powershell
mp3trackbuilder
```

## Tests

```powershell
pytest
```
