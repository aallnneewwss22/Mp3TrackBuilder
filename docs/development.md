# Développement

## Cloner le dépôt

```powershell
git clone https://github.com/aallnneewwss22/Mp3TrackBuilder.git
cd Mp3TrackBuilder
```

## Créer un environnement virtuel

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

## Installer les dépendances

Installation de développement :

```powershell
pip install -e ".[dev]"
```

## Lancer les tests

```powershell
pytest
```

## Vérifier le package

```powershell
python -m build
twine check dist/*
```

## Créer une Release

1. Mettre à jour la version du projet.
2. Créer un commit suivant Conventional Commits.
3. Créer une Pull Request.
4. Fusionner après validation CI.
5. Publier la release.
