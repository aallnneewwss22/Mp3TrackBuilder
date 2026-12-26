# Persistance des paramètres applicatifs

## Décision

Le socle technique fournit un mécanisme générique de persistance locale fondé sur
Qt QSettings. Ce mécanisme est placé dans
mp3trackbuilder.core.settings.SettingsStore.

Le composant ne connaît aucun paramètre métier. Il ne contient donc aucune
référence aux répertoires sources ou de sortie, à la répartition des fichiers
MP3 ou à un widget particulier.

Cette séparation suit le principe directeur du socle : **le socle fournit les
mécanismes ; chaque application définit son comportement**.

## Identité et emplacement du stockage

Par défaut, SettingsStore construit son instance QSettings à partir de
l'identité fournie par ApplicationConfig :

- publisher est utilisé comme nom d'organisation Qt ;
- name est utilisé comme nom d'application Qt.

Les paramètres sont ainsi isolés par application. Le format et l'emplacement
de stockage sont ceux que Qt choisit pour la plateforme, dans le périmètre de
l'utilisateur courant.

Le composant accepte également une instance QSettings injectée. Cette
possibilité facilite les tests avec un fichier INI temporaire et permet à un
appelant de contrôler explicitement le backend si nécessaire.

## Valeurs par défaut

Chaque application peut fournir ses propres valeurs par défaut dans
ApplicationConfig.default_settings, sous forme d'une correspondance entre
clés et valeurs.

La lecture d'une clé suit cet ordre :

1. valeur persistée, si elle existe ;
2. valeur par défaut explicitement passée à value, si elle est fournie ;
3. valeur correspondante de default_settings ;
4. None si aucune valeur n'est disponible.

Les valeurs par défaut ne sont pas écrites automatiquement dans le stockage.
Elles servent uniquement de repli lors de la lecture.

## API fournie

- value(key, default) : lit une valeur avec les règles de repli ci-dessus ;
- set_value(key, value) : enregistre une valeur ;
- contains(key) : indique si la clé est explicitement persistée ;
- remove(key) : supprime la valeur persistée, sans supprimer la valeur par défaut ;
- sync() : demande à Qt de synchroniser les modifications avec le stockage.

Les clés sont définies par chaque application. Une convention de groupes
séparés par des barres obliques (par exemple directories/input_count) est
recommandée pour conserver une organisation lisible.

## Responsabilités de l'application

L'application reste responsable :

- du choix des clés ;
- du type et de la validation des valeurs ;
- de la décision sur les paramètres à mémoriser ;
- du moment où lire et écrire ces paramètres ;
- de la restauration de l'interface et du traitement des valeurs devenues
  invalides.

Le service générique ne connaît ni les widgets Qt ni le cycle de vie de la
fenêtre principale.

## Clés propres à Mp3TrackBuilder

Les clés applicatives sont centralisées dans `mp3trackbuilder.settings_keys`. Elles suivent une hiérarchie lisible :

- `directories/input_count` et `directories/output_count` : nombres de lignes ;
- `directories/input/{n}` et `directories/output/{n}` : chemins des lignes ;
- `distribution/files_per_output_directory` : capacité configurée par sortie.

Les chemins sont conservés comme chaînes. À la restauration, les nombres sont convertis en entiers puis appliqués aux widgets, qui imposent leurs limites minimale et maximale. Une valeur numérique illisible est ignorée et la valeur initiale du widget est conservée. Les chemins non vides sont réaffichés même si le répertoire n'existe plus : l'utilisateur peut ainsi identifier et corriger un ancien emplacement.

## Intégration progressive

- **PR10** introduit le service générique `SettingsStore` et sa couverture de tests.
- **PR11** définit les clés Mp3TrackBuilder et restaure les paramètres au démarrage. La lecture est faite avant la création des lignes dynamiques afin que l'interface soit construite avec le nombre de lignes mémorisé.
- **PR12** enregistre automatiquement les changements des widgets, supprime les anciennes clés des lignes retirées et synchronise le stockage à la fermeture de la fenêtre.

La fenêtre principale accepte un `SettingsStore` injecté, ce qui permet de tester la restauration avec un fichier INI temporaire sans dépendre des paramètres de l'utilisateur courant.
