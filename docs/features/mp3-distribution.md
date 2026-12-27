# Distribution des fichiers MP3

## Déclenchement

Le bouton \`pushButton_GO\` lance la distribution à partir des répertoires
sources et de destination actuellement affichés dans la fenêtre.

Les champs laissés vides sont ignorés. Tout chemin renseigné doit désigner un
répertoire existant. Les répertoires sources et destinations doivent être
distincts et ne pas être imbriqués.

## Préconditions de sécurité

Avant toute copie, le service vérifie l'ensemble des répertoires de destination.
**Si un seul d'entre eux n'est pas vide, la distribution entière est refusée** :
aucun fichier n'est copié. Les éléments cachés comptent comme contenu.

Les sources ne sont jamais modifiées. Les fichiers sont copiés, jamais déplacés.
Une copie refuse l'écrasement d'un fichier existant. La création exclusive
protège également contre un fichier créé simultanément par un autre processus.

## Règles de distribution

- Les fichiers \`.mp3\` sont recherchés récursivement dans chaque source.
- L'extension est reconnue sans distinction de casse.
- Dans chaque source, les fichiers sont triés alphabétiquement par nom, puis
  par chemin relatif pour départager les noms identiques.
- Les sources sont parcourues en rotation, dans leur ordre d'affichage.
- Une source qui n'a plus de fichiers est sautée ; cette situation est
  conservée pour le bilan.
- Chaque destination reçoit au maximum la capacité configurée dans
  \`spinBox_FPR\`.
- Lorsque cette capacité est atteinte, la distribution continue dans la
  destination suivante sans réinitialiser la progression des sources.
- Chaque destination possède sa propre numérotation, commençant à \`001\`.
  Le nom copié est \`NNN - nom_original.mp3\`.

## Bilan

Le bilan affiche le nombre total de fichiers copiés, le nombre de fichiers
restés sans distribution faute de capacité, le nombre de destinations utilisées
et, pour chaque source, le nombre de fichiers copiés par rapport au nombre
disponible. Pour chaque source, le bilan indique également la durée totale des
fichiers effectivement copiés depuis ce répertoire. Ce sous-total est actualisé
après chaque copie réussie. Le détail par destination indique le chemin de
chaque répertoire, le nombre de fichiers copiés et leur durée totale. Les
durées sont lues dans les fichiers copiés et affichées au format `HH:MM:SS`.
Un fichier dont la durée est illisible reste compté parmi les copies ; son
nombre est indiqué dans le bilan concerné et la durée affichée est signalée
comme partielle.

Il signale également les sources épuisées avant les autres ainsi que les
erreurs de copie. Les échecs de copie sont distingués des excédents dus à une
capacité totale insuffisante.

## Présentation du bilan

Après une distribution, une boîte de dialogue dédiée présente les résultats
dans une vue structurée : indicateur de statut, cartes récapitulatives, tableau
des quantités disponibles et copiées ainsi que de la durée totale copiée par
source, tableau du nombre de fichiers et de la durée totale copiés dans chaque
destination, puis sections séparées
pour les sources épuisées et les erreurs de copie. Le contenu défilant permet de
conserver une lecture confortable lorsque les chemins ou les listes d'erreurs
sont longs.

L'indicateur supérieur précise entre parenthèses toutes les causes de vigilance
effectivement rencontrées : fichiers excédentaires, sources épuisées
prématurément, erreurs de copie, durées illisibles dans les sources et/ou dans
les destinations. Plusieurs causes sont séparées par des virgules. Les causes
absentes ne sont pas mentionnées.

Les erreurs qui empêchent de démarrer la distribution restent présentées dans
une boîte d'avertissement distincte.

## Lignes de répertoires sources

Chaque ligne de répertoire source reprend désormais la structure complète du
layout `verticalLayout_2` défini dans Qt Designer. Elle comprend la ligne de
sélection du répertoire ainsi que la ligne des indicateurs `Qty` et `Dur`.
Le compteur `spinBox_in` pilote la création et la suppression de ces blocs
complets. L'espaceur vertical qui suit ce layout dans son parent reste commun
aux lignes et n'est pas dupliqué.

Les noms des objets dynamiques conservent la convention existante :
`verticalLayout_in_{n}` pour le bloc, `horizontalLayout_in_{n}` pour la
sélection du répertoire, puis `label_in_{n}`, `lineEdit_in_{n}` et
`pushButton_select_in_{n}`. Les champs complémentaires sont nommés
`lineEdit_qty_in_{n}` et `lineEdit_dur_in_{n}`. Les champs Qty et Dur sont des valeurs calculées, et non des paramètres
utilisateur. Ils sont donc volontairement exclus de QSettings : ils ne sont ni
sauvegardés ni restaurés. À chaque modification d'un chemin source et après la
restauration des chemins au démarrage, l'application recalcule ces indicateurs
à partir du contenu réel du répertoire. Le parcours est récursif et reconnaît
l'extension `.mp3` sans distinction de casse.

Qty indique le nombre de fichiers MP3 trouvés. Dur affiche la somme de leurs
durées au format `HH:MM:SS`. La bibliothèque Mutagen lit les informations de
durée directement dans les fichiers, sans dépendance à un exécutable externe.
Un fichier MP3 dont la durée ne peut pas être lue reste compté dans Qty, mais
n'est pas inclus dans le total Dur. Le champ Dur indique alors le nombre de
durées illisibles et précise dans son infobulle que le total est partiel.
Lorsque le chemin est vide ou ne désigne plus un répertoire existant, les deux
indicateurs reprennent leur valeur inconnue `?`.

## Fidélité des lignes dynamiques

Les lignes de répertoires sources et de destination créées dynamiquement
reprennent les propriétés explicitement définies dans Qt Designer pour leurs
éléments de référence. Cela comprend notamment la police en gras des boutons
de sélection, les propriétés de présentation du libellé de destination,
les dimensions maximales des champs Qty et Dur, ainsi que les marges,
espacements, contraintes et facteurs d'étirement des layouts concernés.
Les espacements internes de la ligne source sont également reproduits.
Les polices italiques des libellés et champs Qty et Dur sont reprises, de
même que le texte initial ? des deux champs. Les textes et les noms d'objets
restent adaptés à la position de chaque ligne, sauf ces valeurs initiales
explicitement définies dans Designer.

## Architecture

L'algorithme et ses structures de résultat résident dans
\`mp3trackbuilder.distribution\`, indépendamment de la fenêtre Qt. La fenêtre
principale assure la collecte des chemins, le déclenchement et la présentation
du bilan.

Les tests du service sont dans \`tests/test_distribution.py\`. Les tests
d'intégration du bouton et de l'interface sont dans
\`tests/ui/test_main_window.py\`.
