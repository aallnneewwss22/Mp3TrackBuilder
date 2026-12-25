# Installation Windows

## Objectif

Mp3TrackBuilder est distribué sous Windows sous la forme d'un installeur graphique
Inno Setup. L'application est préalablement empaquetée par PyInstaller avec son
interpréteur Python et ses dépendances : l'utilisateur final n'a donc pas besoin
d'installer Python.

La distribution cible Windows 10 et Windows 11 en 64 bits.

## Fonctionnalités de l'installeur

L'installeur fournit :

- une installation par défaut dans `%ProgramFiles%\\Mp3TrackBuilder` ;
- l'installation de l'exécutable autonome `Mp3TrackBuilder.exe` ;
- un raccourci dans le menu Démarrer ;
- la création facultative d'un raccourci sur le Bureau ;
- une proposition de lancement de Mp3TrackBuilder à la fin de l'installation ;
- une désinstallation gérée par Inno Setup.

Les fichiers installés par l'application sont supprimés lors de la désinstallation.
Les données personnelles créées ultérieurement par l'application ne doivent pas
être stockées dans le répertoire d'installation.

## Génération locale

Prérequis pour construire l'installeur :

- Windows 10 ou Windows 11 64 bits ;
- Python 3.12 ;
- Inno Setup 6.

Depuis la racine du dépôt, installer les dépendances de développement :

```powershell
python -m pip install -e ".[dev]"
```

Construire l'exécutable autonome à partir de la spécification versionnée :

```powershell
python -m PyInstaller --noconfirm --clean packaging/mp3trackbuilder.spec
```

Le résultat attendu est `dist/Mp3TrackBuilder.exe`. Compiler ensuite l'installeur :

```powershell
iscc /DAppVersion=0.1.0 installer/Mp3TrackBuilder.iss
```

Le résultat est généré dans `Output/Mp3TrackBuilder-installer.exe`.
La version passée à Inno Setup doit correspondre à celle déclarée dans
`pyproject.toml`.

## Génération automatique CI/CD

Le workflow unique de construction et de publication
`.github/workflows/windows-installer.yml` s'exécute :

- à la demande (`workflow_dispatch`) ;
- sur les pull requests qui modifient les sources, la configuration de packaging,
  l'installeur ou la documentation de release ;
- après chaque push sur `main` ;
- lors de la publication d'un tag `v*`.

Le pipeline construit les distributions Python, les valide avec `twine check`,
construit l'exécutable autonome avec PyInstaller, puis compile l'installeur
avec Inno Setup. Il vérifie la présence des fichiers attendus et téléverse
l'ensemble comme artefact GitHub Actions.

Sur un tag de release, il vérifie d'abord que la version du tag correspond à
celle de `pyproject.toml`. Après la réussite de la construction, un job séparé
crée ou met à jour l'unique GitHub Release et y attache l'installeur ainsi que
les distributions Python.

Les exécutions sur `main`, les pull requests et les lancements manuels ne
créent ni ne modifient de GitHub Release. La création des tags reste manuelle.

## Architecture

- `packaging/mp3trackbuilder.spec` : définition du bundle PyInstaller ;
- `installer/Mp3TrackBuilder.iss` : installation, raccourcis et désinstallation Inno Setup ;
- `.github/workflows/windows-installer.yml` : construction, validation et publication centralisées ;
- `.github/workflows/package.yml` : contrôle complémentaire du paquet Python sur les pull requests et en lancement manuel.

Le runtime Python et les dépendances Qt sont fournis par le bundle PyInstaller.
L'ajout futur d'un runtime Python distinct ne sera nécessaire que si l'architecture
de packaging évolue.
