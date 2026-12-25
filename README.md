# Mp3TrackBuilder

Application Python/Qt destinée à construire des playlists MP3 variées à partir de plusieurs répertoires musicaux.

## Version

0.2.0

## Utiliser ce dépôt comme modèle

Ce dépôt peut servir de point de départ à un nouveau projet GitHub. Après création du dépôt dérivé, suivre le [guide de création d'une nouvelle application](docs/creating-new-project.md) pour personnaliser son identité, son interface, son packaging et ses workflows.

Le socle fournit les mécanismes techniques ; chaque application définit ses fonctionnalités et son comportement métier.

## Démarrage rapide

### Installation

Mp3TrackBuilder sera distribué via les GitHub Releases.

Pour installer une version publiée :

[Installation](docs/installation.md)

Pour les utilisateurs Windows :

[Guide Windows](docs/windows.md)

Un installeur Windows autonome basé sur PyInstaller et Inno Setup est généré
par le pipeline GitHub Actions. La documentation technique est disponible dans
[Installation Windows](docs/windows-installation.md).

### Premier lancement

```powershell
python -m mp3trackbuilder
```

ou :

```powershell
mp3trackbuilder
```

## Documentation

- [Créer une application à partir du modèle](docs/creating-new-project.md)
- [Architecture du socle commun](docs/architecture/shared-foundation.md)
- [Installation](docs/installation.md)
- [Guide Windows](docs/windows.md)
- [Installation Windows](docs/windows-installation.md)
- [Guide de développement](docs/development.md)

## Développement

Le projet suit :
- SemVer
- Conventional Commits
- CI/CD GitHub Actions
- Tests unitaires
- Pull Requests par fonctionnalité

## Tests

```bash
pytest
```
