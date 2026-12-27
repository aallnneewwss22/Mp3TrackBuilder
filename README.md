# Mp3TrackBuilder

Application Python/Qt destinée à construire des playlists MP3 variées à partir de plusieurs répertoires musicaux.

## Identité du projet

Mp3TrackBuilder est un dépôt autonome, créé à partir du modèle technique GPTpython. Il possède désormais son propre package Python (mp3trackbuilder), sa configuration, ses tests, son cycle de versionnement et sa distribution. Il n'existe aucune synchronisation automatique avec le dépôt modèle.

## Version

0.1.0

## Démarrage rapide

### Installation pour le développement

```powershell
python -m pip install -e ".[dev]"
```

### Premier lancement

```powershell
python -m mp3trackbuilder
```

ou, après installation :

```powershell
mp3trackbuilder
```

## Distribution

Les versions publiées seront disponibles dans les GitHub Releases. La construction de l'exécutable Windows et de l'installeur est automatisée par GitHub Actions.

- [Installation](docs/installation.md)
- [Guide Windows](docs/windows.md)
- [Installation Windows](docs/windows-installation.md)
- [Publication d'une version](docs/release.md)

## Développement

Le projet utilise SemVer, Conventional Commits, GitHub Actions et des tests automatisés.

```bash
ruff check .
black --check .
pytest
python -m build
twine check dist/*
```

Black peut être exécuté localement à la demande. Son contrôle automatisé est isolé dans le workflow
**Formatting** : il est déclenché manuellement ou lors de la création d'un tag de version
(`v*`), et ne fait pas partie des vérifications systématiques des push et pull requests.
