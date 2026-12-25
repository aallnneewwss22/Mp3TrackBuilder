<!-- Document d'architecture hérité du dépôt modèle GPTpython. Les références à GPTpython décrivent le projet source et son socle au moment de la création de Mp3TrackBuilder ; elles ne désignent pas le package actuel de cette application. -->

# GPTpython — Définition du socle commun et stratégie de réutilisation

**Document de référence — 23 décembre 2026**

## 1. Contexte et origine de la réflexion

Le projet GPTpython dispose désormais d'un premier socle technique fonctionnel, publié sous la version **v0.2.0**.

L'idée est de ne pas limiter ce travail à une seule application. Plusieurs projets différents pourraient être développés à partir de cette base, en réutilisant les mécanismes techniques déjà mis en place.

Cette perspective conduit à une question fondamentale :

**Comment faire de GPTpython une base réutilisable pour plusieurs applications Python/Qt, sans transformer le projet en un framework inutilement complexe ?**

L'objectif est de distinguer clairement :
- les éléments techniques communs à toutes les applications ;
- les éléments personnalisables propres à chaque application ;
- les fonctionnalités métier qui ne doivent pas être intégrées au socle commun.

La démarche retenue consiste à construire progressivement un modèle de projet réutilisable, simple, structuré et évolutif.

## 2. Philosophie générale

Le socle commun doit fournir les fondations techniques nécessaires à la création d'une application de bureau Python utilisant Qt.

Il doit permettre de ne pas réinventer systématiquement :
- le démarrage d'une application ;
- la création et la gestion de sa fenêtre principale ;
- le chargement des interfaces Qt Designer ;
- la gestion de la configuration ;
- la journalisation ;
- la gestion des erreurs ;
- l'accès aux fichiers et aux ressources ;
- les tests automatiques ;
- la construction des exécutables ;
- la création des installateurs.

En revanche, le socle ne doit pas décider de ce que chaque application doit faire.

Il doit être possible de créer deux applications très différentes à partir de la même base, sans devoir modifier les mécanismes techniques communs.

### Principe directeur

Le socle fournit les mécanismes ; chaque application définit son comportement.

## 3. Définition précise du périmètre du socle commun

### 3.1. Démarrage de l'application

Le socle doit fournir :
- un point d'entrée standard ;
- l'initialisation de l'environnement Qt ;
- la création de l'application ;
- le lancement de la fenêtre principale ;
- la gestion du cycle de vie de l'application ;
- une gestion cohérente des erreurs survenant au démarrage.

Chaque application doit pouvoir utiliser ce mécanisme sans réécrire toute la séquence d'initialisation.

### 3.2. Gestion de la fenêtre principale

Le socle doit proposer un mécanisme commun pour :
- créer la fenêtre principale ;
- définir son titre ;
- charger son interface ;
- afficher et fermer la fenêtre ;
- gérer les éléments génériques de son cycle de vie.

Les applications doivent pouvoir personnaliser leur fenêtre et leur contenu. Il ne faut pas imposer une interface graphique identique à tous les projets.

### 3.3. Interfaces Qt Designer

Le socle doit assurer :
- le chargement standard des fichiers `.ui` ;
- la gestion des ressources nécessaires aux interfaces ;
- l'accès aux widgets ;
- une organisation cohérente des interfaces et des dialogues ;
- la prise en charge du packaging des fichiers Qt Designer.

Les interfaces propres à chaque application resteront dans son propre projet.

Le fichier d'interface principal est nommé `main_window.ui`, afin que son nom reflète explicitement son rôle dans l'application.

### 3.4. Configuration

Chaque application doit disposer d'une configuration centralisée. Cette configuration doit notamment pouvoir contenir :
- le nom de l'application ;
- son identifiant technique ;
- sa version ;
- le titre de sa fenêtre ;
- son icône ;
- ses paramètres par défaut ;
- ses informations de distribution ;
- ses éventuels chemins ou ressources spécifiques.

L'objectif est de ne pas disperser ces informations dans plusieurs fichiers Python, les scripts de packaging et les fichiers de documentation.

### 3.5. Journalisation

Le socle doit fournir un système commun de journalisation. Il devra permettre :
- de configurer les niveaux de logs ;
- de définir un format homogène ;
- de choisir les destinations des journaux ;
- de retrouver facilement les informations utiles au diagnostic ;
- de disposer d'un logger accessible depuis les différents modules.

Chaque application pourra adapter certains paramètres, sans réimplémenter le mécanisme.

### 3.6. Gestion des erreurs

Le socle doit proposer une gestion cohérente des erreurs :
- erreurs au démarrage ;
- exceptions non traitées ;
- erreurs liées à l'interface ;
- erreurs techniques devant être consignées dans les logs ;
- messages destinés à informer l'utilisateur.

Il faudra distinguer les erreurs techniques des erreurs métier, ces dernières relevant de chaque application.

### 3.7. Gestion des chemins et des fichiers

Le socle doit fournir des mécanismes communs pour retrouver :
- les ressources de l'application ;
- les fichiers de configuration ;
- les répertoires de données ;
- les répertoires de journaux ;
- les ressources nécessaires au fonctionnement de l'application.

Il faudra notamment tenir compte des différences entre l'exécution depuis un environnement Python et l'exécution depuis un programme compilé avec PyInstaller.

### 3.8. Packaging et distribution

Le socle doit conserver les mécanismes techniques nécessaires à la distribution :
- construction de l'exécutable Windows ;
- prise en compte des ressources Qt ;
- inclusion des fichiers `.ui` ;
- configuration PyInstaller ;
- création de l'installateur Windows ;
- gestion des informations de version ;
- vérifications automatiques du packaging.

Chaque application devra néanmoins disposer de ses propres paramètres de distribution :
- nom de l'exécutable ;
- nom de l'installateur ;
- version ;
- icône ;
- identité de l'éditeur ;
- éventuelles options d'installation.

### 3.9. Tests automatiques

Le socle doit disposer de tests couvrant ses mécanismes propres. Les tests devront notamment vérifier :
- la configuration ;
- les chemins ;
- la journalisation ;
- le chargement des interfaces ;
- la création de la fenêtre principale ;
- le démarrage de l'application ;
- les opérations essentielles de packaging.

Les tests métier resteront propres à chaque application.

### 3.10. Intégration continue

Le socle doit conserver une chaîne CI permettant de vérifier automatiquement :
- la qualité du code ;
- l'exécution des tests ;
- le fonctionnement des interfaces ;
- la construction de l'exécutable ;
- la création de l'installateur.

Chaque application pourra disposer de sa propre chaîne CI, de ses propres conditions de publication et de son propre calendrier de versions.

## 4. Ce qui doit rester personnalisable

Chaque application créée à partir du socle doit pouvoir définir librement son identité et ses caractéristiques.

| Élément | Personnalisation |
|---|---|
| Nom | Nom commercial de l'application |
| Identifiant | Identifiant technique |
| Version | Version indépendante |
| Fenêtre | Titre et caractéristiques |
| Icône | Icône propre à l'application |
| Interface | Fichiers Qt Designer spécifiques |
| Menus | Menus et actions propres au projet |
| Paramètres | Configuration et valeurs par défaut |
| Logs | Nom et emplacement des fichiers |
| Distribution | Exécutable et installateur |
| Ressources | Images, icônes et autres fichiers |

Deux applications doivent pouvoir partager les mêmes mécanismes techniques tout en présentant des interfaces et des comportements complètement différents.

## 5. Ce qui ne doit pas entrer dans le socle commun

Il est essentiel de ne pas transformer le socle en bibliothèque fourre-tout.

Les éléments suivants doivent rester propres à chaque application :
- les traitements métier ;
- les règles de calcul ;
- les algorithmes de comparaison ;
- les formats de fichiers propres à un projet ;
- les connexions à des services externes spécifiques ;
- les bases de données propres à une application ;
- les modèles de données métier ;
- les écrans et dialogues répondant à un besoin particulier ;
- les workflows propres à une application.

### Exemple : application de comparaison de répertoires

Une application pourrait avoir pour objectif de comparer deux répertoires.

Dans ce cas :
- le socle pourrait fournir un mécanisme générique de sélection de répertoires ;
- le socle pourrait assurer la journalisation et la gestion des erreurs ;
- le socle pourrait fournir les mécanismes de création et d'affichage de la fenêtre ;
- l'algorithme de comparaison resterait dans l'application ;
- les règles définissant les différences à détecter resteraient dans l'application ;
- les résultats et leur présentation métier resteraient dans l'application.

Cette séparation doit être respectée même lorsque plusieurs applications utilisent des fonctionnalités qui semblent proches.

## 6. Architecture logicielle proposée

Une première organisation cible pourrait être la suivante :

```text
src/
└── mon_application/
    ├── __init__.py
    ├── __main__.py
    ├── core/
    │   ├── application.py
    │   ├── configuration.py
    │   ├── logging.py
    │   ├── paths.py
    │   └── errors.py
    ├── ui/
    │   ├── main_window.py
    │   ├── main_window.ui
    │   ├── dialogs/
    │   └── resources/
    └── features/
        └── ...
```

### Responsabilités des répertoires

**`core/`**

Contient les mécanismes techniques communs :
- initialisation ;
- configuration ;
- journalisation ;
- chemins ;
- gestion des erreurs.

**`ui/`**

Contient les éléments liés à l'interface graphique :
- fenêtre principale ;
- fichiers Qt Designer ;
- dialogues ;
- ressources graphiques.

Les mécanismes génériques de chargement des interfaces relèvent du socle ; les interfaces concrètes appartiennent à chaque application.

**`features/`**

Contient les fonctionnalités propres à l'application.

Ce répertoire pourra évoluer en fonction de la complexité des projets. Des répertoires `domain/` ou `services/` pourront être ajoutés si cela devient nécessaire.

### Règle fondamentale de dépendance

Le socle ne doit jamais importer un module métier.

Les fonctionnalités métier doivent pouvoir utiliser les services du socle, mais le socle doit rester indépendant de ces fonctionnalités.

Cette règle évitera de créer des dépendances circulaires et facilitera la réutilisation.

## 7. Les contrats communs à définir

Pour assurer la cohérence des différentes applications, quelques interfaces communes devront être établies.

| Élément | Contrat attendu |
|---|---|
| Configuration | Une structure unique contenant les informations de l'application |
| Démarrage | Un point d'entrée standard |
| Fenêtre principale | Un mécanisme commun de création |
| Interfaces Qt | Un mécanisme standard de chargement des fichiers `.ui` |
| Journalisation | Un logger accessible depuis tous les modules |
| Chemins | Des fonctions communes pour retrouver les répertoires |
| Erreurs | Une gestion cohérente des erreurs non traitées |

Il faudra privilégier des interfaces simples et stables. Il n'est pas nécessaire de construire immédiatement un système complexe de plugins ou d'extensions.

## 8. Organisation des tests

Une organisation séparant les tests techniques des tests métier est recommandée.

```text
tests/
├── core/
│   ├── test_configuration.py
│   ├── test_logging.py
│   └── test_paths.py
├── ui/
│   └── test_main_window.py
├── features/
│   └── ...
└── integration/
    └── test_application_startup.py
```

Cette organisation permettra :
- de vérifier indépendamment le socle ;
- de tester les interfaces ;
- de tester les fonctionnalités métier ;
- de vérifier le fonctionnement global de chaque application.

Les tests du socle devront rester indépendants des fonctionnalités métier.

## 9. Stratégie de réutilisation entre plusieurs projets

Deux approches sont envisageables.

### Option A — Utiliser un dépôt GitHub comme modèle

Cette approche est recommandée dans un premier temps.

Le dépôt GPTpython deviendrait un modèle de projet. Chaque nouvelle application serait créée à partir de ce modèle et disposerait ensuite :
- de son propre dépôt GitHub ;
- de son propre historique ;
- de ses propres fonctionnalités ;
- de ses propres tests ;
- de ses propres versions ;
- de ses propres releases.

Les évolutions du socle seraient reportées dans les autres projets lorsque cela serait nécessaire.

**Avantages :**
- simplicité ;
- indépendance des projets ;
- faible complexité technique ;
- aucune dépendance supplémentaire à gérer.

**Inconvénient :** les corrections et améliorations du socle devront être reportées dans les différents projets.

### Option B — Créer une bibliothèque Python commune

Lorsque plusieurs applications utiliseront réellement les mêmes composants, il sera possible d'extraire les éléments communs dans un package indépendant.

Un nom possible serait `gptpython-core`.

Chaque application déclarerait alors cette bibliothèque comme dépendance.

**Avantages :**
- mutualisation réelle du code ;
- corrections centralisées ;
- évolutions distribuées par version ;
- réduction de la duplication.

**Inconvénients :**
- gestion des versions ;
- compatibilité entre applications ;
- dépendances supplémentaires ;
- nécessité de maintenir un package indépendant.

### Décision proposée

Ne pas créer immédiatement `gptpython-core`.

Il est préférable de commencer par le modèle GitHub, puis d'observer les composants réellement partagés par plusieurs applications.

La bibliothèque commune ne devra être créée que lorsqu'un besoin concret sera identifié.

## 10. Stratégie de versionnement

Il faudra distinguer deux notions :
- la version du modèle ou du socle ;
- la version de chaque application créée à partir de ce modèle.

Les applications pourront évoluer indépendamment.

Par exemple :

```text
GPTpython :          v0.3.0
Application A :     v1.2.0
Application B :     v0.5.0
Application C :     v1.0.0
```

La version d'une application ne devra pas nécessairement correspondre à celle du socle dont elle est issue.

Si le socle devient ultérieurement une bibliothèque Python indépendante, il disposera de son propre cycle de versionnement.

## 11. Feuille de route proposée

La transformation du dépôt actuel en modèle réutilisable pourrait être menée progressivement. La présente PR documentaire étant la **PR41**, la numérotation ci-dessous est décalée d'un rang par rapport à la proposition initiale.

### PR42 — Séparer le socle technique et les fonctionnalités métier

Objectif :
- identifier les composants techniques ;
- clarifier les responsabilités des modules ;
- préparer l'organisation des répertoires ;
- établir les premières frontières entre socle et métier.

Résultat attendu : une architecture propre et lisible.

### PR43 — Centraliser les informations propres à l'application

Objectif :
- définir une configuration centralisée ;
- supprimer les informations d'identité dispersées ;
- faciliter la personnalisation du nom, de la version, du titre et de l'icône.

Résultat attendu : une application dont l'identité peut être modifiée sans toucher aux mécanismes du socle.

### PR44 — Stabiliser les ressources Qt Designer (réalisée)

Objectif :
- utiliser le nom explicite `main_window.ui` pour l'interface principale ;
- organiser les ressources graphiques ;
- stabiliser le chargement des interfaces ;
- vérifier le packaging des fichiers `.ui`.

Résultat obtenu : le chargement runtime et la spécification PyInstaller utilisent désormais le même nom de ressource `main_window.ui`, dont la couverture est assurée par les tests de fenêtre et les workflows de packaging.

### PR45 — Organiser les tests

Objectif :
- séparer les tests du socle ;
- préparer les tests métier ;
- structurer les tests d'intégration ;
- conserver la couverture des mécanismes existants.

Résultat attendu : des tests indépendants et faciles à étendre.

### PR46 — Préparer le dépôt comme modèle GitHub

Objectif :
- vérifier que le projet est suffisamment générique ;
- retirer les éventuelles références trop spécifiques ;
- documenter la création d'une nouvelle application ;
- définir les premières étapes de personnalisation.

Résultat attendu : un modèle permettant de démarrer rapidement de nouveaux projets.

Chaque étape devra faire l'objet d'une PR distincte. Les PR seront examinées et fusionnées par le propriétaire du dépôt, après vérification.

## 12. Principes structurants à respecter

Les principes suivants constituent les règles de référence de cette architecture.

1. Le socle est indépendant des fonctionnalités métier.
2. Une application doit pouvoir personnaliser son identité sans modifier le socle.
3. Le socle ne doit pas imposer une organisation métier particulière.
4. Chaque application doit pouvoir évoluer et être distribuée indépendamment.
5. Les dépendances doivent rester limitées au strict nécessaire.
6. Toute fonctionnalité générique ajoutée au socle doit présenter un intérêt pour plusieurs applications.
7. Le socle doit rester simple.
8. Aucun système complexe de plugins ou d'extensions ne doit être introduit sans besoin réel.
9. Les tests techniques et les tests métier doivent être séparés.
10. Les améliorations du socle doivent préserver autant que possible la compatibilité des applications qui l'utilisent.

## 13. Décision d'orientation proposée

L'orientation générale retenue pour la suite du projet est la suivante :

**Faire de GPTpython un modèle de projet Python/Qt réutilisable, doté d'un noyau technique clairement identifié, plutôt que de chercher immédiatement à construire un framework universel.**

Cette orientation présente plusieurs intérêts :
- elle valorise le travail déjà réalisé ;
- elle facilite la création de nouvelles applications ;
- elle évite de dupliquer inutilement le code ;
- elle permet de conserver l'indépendance des projets ;
- elle limite la complexité technique ;
- elle laisse ouverte la possibilité de créer ultérieurement une bibliothèque commune.

## 14. État de validation

Ce document formalise les propositions et orientations issues des échanges du 23 décembre 2026.

Il constitue une base de référence pour les prochaines discussions et évolutions de GPTpython.

Les points suivants restent à valider avant toute modification du dépôt :
- validation définitive du périmètre du socle ;
- validation de l'architecture cible ;
- choix précis des contrats communs ;
- validation du contenu de la PR42 ;
- décision ultérieure concernant la transformation du dépôt en modèle GitHub.

**Aucune modification du code applicatif n'est impliquée par ce document.**

---

*Fin du document — GPTpython, définition du socle commun et stratégie de réutilisation.*
