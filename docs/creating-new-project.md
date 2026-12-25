<!-- Document hérité du modèle GPTpython. Il décrit la création d'autres dépôts à partir du modèle source ; il ne constitue pas une procédure à appliquer au dépôt Mp3TrackBuilder, qui est déjà un projet dérivé autonome. -->

# Créer une application à partir du modèle GPTpython

Ce dépôt est conçu pour servir de point de départ à plusieurs applications Python/Qt. Chaque application dérivée doit ensuite avoir son propre dépôt, son historique, ses tests, ses versions et ses releases.

## 1. Créer le dépôt

Depuis la page GitHub du dépôt GPTpython :

1. Sélectionner **Use this template**, puis **Create a new repository**.
2. Choisir le propriétaire et le nom du nouveau dépôt.
3. Choisir sa visibilité.
4. Créer le dépôt.

Le dépôt source GPTpython reste indépendant : la nouvelle application possède son propre historique de commits à partir du modèle.

## 2. Définir l'identité de l'application

Commencer par personnaliser les éléments suivants :

| Fichier | Éléments à adapter |
|---|---|
| `pyproject.toml` | nom du package, version initiale, description, auteur, URLs, mots-clés |
| `src/gptpython/config.py` | identité, identifiant reverse-domain, titre, éditeur et noms de distribution |
| `src/gptpython/__init__.py` | nom du package dans la docstring et version |
| `README.md` | nom, description, instructions et liens du nouveau projet |
| `LICENSE` | titulaire du copyright, si nécessaire |
| `installer/GPTpython.iss` | identité Inno Setup et paramètres Windows |
| `packaging/gptpython.spec` | chemins et noms spécifiques à l'application |

Le nom du package Python est également utilisé dans les imports, le point d'entrée, les tests et les workflows. Si tu le changes, effectue le renommage de façon cohérente dans tout le dépôt, y compris les répertoires sous `src/`, les imports, les commandes d'exécution, les tests et les configurations de packaging.

L'identifiant `application_id` de la configuration et le GUID `AppId` d'Inno Setup sont deux identifiants distincts : ne pas les confondre.

## 3. Personnaliser l'interface

- Remplacer `src/gptpython/ui/main_window.ui` par l'interface principale de la nouvelle application.
- Adapter `src/gptpython/ui/main_window.py` si la fenêtre ou le chargement de l'interface nécessite des comportements propres.
- Conserver le mécanisme de cycle de vie générique dans `core`.
- Ajouter les écrans, dialogues et ressources propres à l'application dans `ui`.

## 4. Ajouter les fonctionnalités métier

Les traitements métier ne doivent pas être placés dans `core`. Ils appartiennent à l'application dérivée.

Créer les modules nécessaires selon les besoins réels (par exemple `features/`, `domain/` ou `services/`) plutôt que d'introduire d'emblée une architecture vide ou un système de plugins.

Le principe à préserver est : le socle fournit les mécanismes ; l'application définit son comportement.

## 5. Adapter les tests et la CI

- Renommer les imports et chemins de tests après le renommage du package.
- Ajouter les tests des fonctionnalités métier dans des répertoires dédiés.
- Adapter les workflows GitHub Actions aux noms de package, de l'exécutable et de l'installateur.
- Vérifier les commandes de construction Python, PyInstaller et Inno Setup.
- Vérifier que les workflows ne publient pas accidentellement sur PyPI ou dans une release.

Lancer au minimum :

```bash
python -m pip install -e ".[dev]"
ruff check .
black --check .
pytest
python -m build
twine check dist/*
```

La construction de l'exécutable et de l'installateur Windows doit ensuite être vérifiée sur Windows.

## 6. Configurer le dépôt dérivé

Dans les paramètres GitHub du nouveau dépôt :

- activer **Template repository** uniquement si ce nouveau dépôt doit lui-même servir de modèle ;
- vérifier les permissions Actions et les secrets éventuels ;
- vérifier les règles de protection de `main` ;
- configurer les paramètres de publication et de release selon le projet.

## 7. Première livraison

Avant la première release :

1. vérifier qu'il ne reste aucune référence accidentelle à GPTpython ou au dépôt source ;
2. vérifier l'identité affichée dans l'application et l'installateur ;
3. exécuter les tests et workflows ;
4. définir la version initiale propre à la nouvelle application ;
5. créer une release uniquement lorsque le projet est prêt.

## Ce qui reste commun

La structure de démarrage, le cycle de vie Qt, le modèle de configuration, le chargement de l'interface, les tests techniques et les workflows de qualité constituent le point de départ technique. Ils peuvent évoluer dans chaque dépôt dérivé ; le dépôt modèle n'impose pas de synchronisation automatique entre les projets.
