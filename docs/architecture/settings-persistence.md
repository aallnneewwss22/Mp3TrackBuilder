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

## Périmètre de cette évolution

Cette première étape introduit le service générique et ses tests unitaires.
Elle ne branche pas encore le service sur la fenêtre principale et ne restaure
ni ne sauvegarde les choix de Mp3TrackBuilder. Cette intégration fera l'objet
d'une évolution distincte.
