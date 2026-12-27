# Publication de Mp3TrackBuilder

## Principe

La publication officielle est centralisée dans le workflow
`.github/workflows/windows-installer.yml`. C'est le seul workflow qui crée ou
met à jour une GitHub Release et qui y attache les distributions Python et
l'installeur Windows.

Le workflow `.github/workflows/package.yml` reste un contrôle de construction
du paquet sur les pull requests et peut être lancé manuellement. Il ne se
déclenche pas sur les tags et ne publie aucune Release.

Le workflow `.github/workflows/formatting.yml` contrôle le formatage avec Black.
Il peut être lancé manuellement ou se déclenche automatiquement lorsqu'une
GitHub Release est publiée. Ce contrôle est indépendant du workflow de
publication : il ne conditionne pas la création de la Release.

## Préparer une version

1. Mettre à jour la version dans `pyproject.toml` dans une branche dédiée.
2. Mettre à jour les références de version explicites de la documentation si
   nécessaire.
3. Ouvrir une pull request vers `main`, puis la fusionner après validation.
4. Depuis le commit validé de `main`, créer et pousser un tag au format
   `vMAJOR.MINOR.PATCH`, par exemple `v0.2.0`.

La création du tag reste une action manuelle. Aucun workflow ne modifie
automatiquement le numéro de version, ne crée de tag ou ne pousse de commit.

## Publication automatisée

Le tag déclenche le workflow Windows Installer, qui :

1. compare la version du tag à celle de `pyproject.toml` et échoue en cas
   de différence ;
2. construit les distributions Python (wheel et sdist) ;
3. vérifie les distributions avec `twine check` ;
4. construit l'exécutable autonome avec PyInstaller ;
5. compile l'installeur Windows avec Inno Setup ;
6. vérifie la présence des fichiers attendus et téléverse les artefacts ;
7. crée ou met à jour une seule GitHub Release et y attache l'installeur ainsi
   que les distributions Python.

La publication est réalisée dans un job distinct, avec la permission
`contents: write` limitée à ce job. Une exécution sur `main`, une pull request
ou un lancement manuel construit les artefacts sans publier de GitHub Release.

Le workflow Formatting est déclenché par l'événement `release: published`,
c'est-à-dire après la publication de la Release. Un éventuel écart de formatage
est donc signalé sans empêcher la publication déjà effectuée.

## PyPI

La publication sur PyPI reste désactivée. Mp3TrackBuilder est distribué via les
assets des GitHub Releases.
