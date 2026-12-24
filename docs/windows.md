# Préparation Windows pour GPTpython

Ce guide explique comment préparer un environnement Windows pour utiliser ou développer GPTpython.

L'installation officielle d'une version publiée se fait depuis une GitHub Release :

[Installation](installation.md)

## Prérequis

- Windows 10 ou Windows 11
- Python 3.11 ou supérieur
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
git clone https://github.com/aallnneewwss22/GPTpython.git
cd GPTpython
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
python -m gptpython
```

ou :

```powershell
gptpython
```

## Tests

```powershell
pytest
```
