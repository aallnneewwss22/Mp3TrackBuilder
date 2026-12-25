<!-- Document de décisions hérité du dépôt modèle GPTpython. Les références à GPTpython décrivent le contexte historique de conception ; dans Mp3TrackBuilder, l'identité concrète et le package portent désormais le nom Mp3TrackBuilder / mp3trackbuilder. -->

# GPTpython — Décisions et points de vigilance sur la configuration applicative

**Document complémentaire à** [la définition du socle commun](shared-foundation.md)  
**Date : 23 décembre 2026**  
**Contexte : PR43 — Centraliser les informations propres à l'application**

Ce document consigne les décisions de conception et les réserves identifiées lors de l'introduction de `ApplicationConfig`. Il complète la définition du socle commun sans élargir le périmètre de PR43.

## 1. Séparation entre modèle générique et configuration concrète

La configuration est volontairement répartie en deux niveaux :

- `gptpython.core.configuration.ApplicationConfig` définit la structure générique utilisable par le socle ;
- `gptpython.config.APP_CONFIG` fournit les valeurs propres à GPTpython.

Le package `core` ne doit pas dépendre de l'identité de GPTpython. Les valeurs concrètes d'une application restent donc hors de `core` et sont injectées depuis le point de composition de l'application.

Cette séparation constitue le principe à conserver pour les futurs projets dérivés du modèle.

## 2. Immutabilité de `ApplicationConfig` et de ses paramètres

La classe est déclarée avec `@dataclass(frozen=True, slots=True)`. Le paramètre `frozen=True` empêche de réaffecter les attributs après construction, mais ne rend pas automatiquement immuables les objets référencés par ces attributs.

En particulier :

- `default_settings` est typé comme un `Mapping[str, object]` ;
- `field(default_factory=dict)` crée un dictionnaire distinct pour chaque instance ;
- ce dictionnaire reste néanmoins modifiable si l'appelant en conserve une référence ou accède à l'objet contenu dans la configuration.

Il faut donc distinguer **attributs non réaffectables** et **contenu profondément immuable**. La classe garantit actuellement le premier point, pas le second.

**Décision à prendre si le besoin se présente :** si les paramètres par défaut doivent être protégés contre toute modification après construction, il faudra copier les données reçues et exposer une vue en lecture seule (par exemple avec `MappingProxyType`). Une attention particulière sera nécessaire pour les valeurs imbriquées : une vue en lecture seule du dictionnaire extérieur ne rend pas immuables les objets qu'il contient.

À ce stade, cette protection supplémentaire n'est pas ajoutée prématurément. Le contrat devra être renforcé si les paramètres deviennent partagés ou si leur immutabilité est une exigence effective.

## 3. Champs déclarés mais pas encore exploités

La configuration introduit plusieurs champs afin de préparer la personnalisation des applications :

- `icon_path` ;
- `publisher` ;
- `executable_name` ;
- `installer_filename`.

Dans le périmètre actuel de PR43, le titre de la fenêtre est effectivement consommé par `MainWindow`. Les autres champs sont déclaratifs : leur présence dans `APP_CONFIG` ne signifie pas que le runtime ou les outils de packaging les utilisent déjà.

Il ne faut donc pas présenter la centralisation comme achevée pour l'ensemble de la chaîne de distribution. Les scripts PyInstaller et Inno Setup conservent leurs paramètres propres. Leur raccordement à la configuration commune devra faire l'objet d'une évolution dédiée, avec une solution explicite et testable, sans introduire de lecture ou de parsing fragile de fichiers entre outils.

## 4. Identifiant applicatif et identifiant Inno Setup

Le champ `application_id` de `ApplicationConfig` utilise un identifiant de type reverse-domain :

```text
com.aallnneewwss22.gptpython
```

Cet identifiant technique ne doit pas être confondu avec le `AppId` d'Inno Setup, qui est un identifiant distinct au format GUID utilisé par le mécanisme d'installation Windows.

Les deux valeurs répondent à des besoins différents. Elles ne doivent pas être considérées comme interchangeables ni remplacées l'une par l'autre sans décision explicite sur leur rôle.

## 5. Source de la version et cohérence des métadonnées

La valeur `APP_CONFIG.version` est alimentée depuis `gptpython.__version__`, ce qui évite de dupliquer la version dans le code Python de configuration.

Cela ne signifie pas que toutes les métadonnées de versionnement et de distribution sont déjà dérivées de cette source unique : `pyproject.toml`, les scripts de packaging, l'installateur, le README et les documents de distribution conservent leurs propres valeurs ou mécanismes.

Une centralisation complète devra être envisagée séparément, en tenant compte des contraintes de chaque outil et en évitant les dépendances circulaires ou les traitements textuels fragiles.

## 6. État de ces points

| Sujet | État dans PR43 |
|---|---|
| Modèle générique séparé de l'identité de GPTpython | Mis en place |
| Configuration concrète `APP_CONFIG` | Mise en place |
| Injection de la configuration dans la fenêtre | Mise en place |
| Titre de fenêtre configurable | Mis en place |
| Immutabilité profonde de `default_settings` | Non garantie ; à renforcer si nécessaire |
| Exploitation de l'icône et des paramètres de distribution dans les outils | Non réalisée |
| Distinction entre `application_id` et `AppId` Inno Setup | Clarifiée |
| Source unique pour toutes les métadonnées de version | Non réalisée |

Ces réserves ne remettent pas en cause la séparation architecturale introduite par PR43. Elles délimitent précisément ce qui est livré et ce qui devra être traité ultérieurement, au moment où un besoin concret le justifiera.
