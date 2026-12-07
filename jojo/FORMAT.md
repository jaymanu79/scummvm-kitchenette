# Format Markdown des séries de questions de Jojo

Un fichier `.md` = une série de questions de Jojo (l'équivalent d'un fichier créé avec « Faites vos questions »).
Le nom de la série apparaît dans la liste qu'on fait défiler quand on tombe sur le thème Jojo.

## Règles générales

- La première ligne `# ` donne le **nom de la série**.
- Chaque appareil a sa section `## ` (nom de l'appareil, accents compris, ou sa lettre).
  L'ordre des sections n'a pas d'importance, une section peut manquer.
- Chaque question commence par `### ` suivi du texte de la question, sur une seule ligne.
- Les réponses suivent, une par ligne : `- [ ] mauvaise réponse`, `- [x] bonne réponse`.
  **Une seule** réponse cochée `[x]` par question (sauf pour le frigo, voir plus bas).
- Une ligne qui ne contient que des espaces et des tirets est une **règle** : elle est ignorée.
  Les modèles en contiennent pour montrer la longueur maximale à ne pas dépasser.
- Les lignes vides et le texte libre hors des questions sont ignorés (on peut mettre des notes).
- Un appareil n'est tiré au sort que s'il a **au moins 5 questions** dans la série.
  Une dizaine par appareil évite de revoir les mêmes questions dans une partie.
- Pas de magnéto : ses réponses sont uniquement sonores, « Faites vos questions » ne le propose pas.

### Longueurs

Les questions s'affichent dans un cadre de 4 à 5 lignes. La moitié des questions du CD font moins de 55 caractères,
95 % moins de 120. Le maximum rencontré est 182 : au-delà, le texte risque de déborder.
Les réponses sont dessinées avec l'alphabet de chaque appareil : les longueurs maximales indiquées sont
les plus longues du CD, à respecter (une réponse trop longue sort de son emplacement).
Seuls les caractères dessinés dans les alphabets du jeu s'affichent : lettres, chiffres, accents français,
ponctuation courante. Éviter les symboles rares et les emojis.

### Encodage

- Le fichier `.md` s'écrit en **UTF-8** (le défaut de vi et de tous les éditeurs actuels).
- L'outil de conversion le traduira dans le jeu de caractères du jeu (Windows-1252, comme
  « Faites vos questions » sous Windows ; le jeu les convertit ensuite en codes Mac pour ses alphabets).
- Caractères dessinés dans les alphabets et donc sûrs : toutes les lettres accentuées françaises, minuscules et
  majuscules (à â ä ç é è ê ë î ï ô ö ù û ü ÿ, À É È Ç Ô…), œ Œ æ Æ, « », guillemets “ ” ‘ ’, apostrophe ' ou ’,
  points de suspension …, tirets – —, ° et §.
- À éviter : emojis, alphabets non latins, lettres d'Europe de l'Est (ł, ő, č…), symboles mathématiques.
  Le symbole € n'existait pas en 1997 : l'emplacement correspondant des alphabets n'est pas un €.
  L'outil signalera tout caractère impossible au lieu de l'afficher de travers.

Limites relevées sur les 788 questions du CD (`cd2md.py`) :

| Appareil | Réponses | Longueur max d'une réponse |
|---|---|---|
| Grille-pain (G) | 3 à 5 | 17 |
| Machine à laver (L) | 3 à 5 | 9 |
| Platine disque (D) | 3 à 6 | 10 |
| Horloge (H) | 3 à 6 | 4 |
| Radio (R) | 3 à 4 | 92 |
| Théière (T) | 3 à 5 | 14 |
| Frigo (F) | 4 à 6 paires (5 le plus souvent) | 19 de chaque côté (titre : 44 conseillé, 77 max) |

Particularités :

- **Horloge** : surtout des nombres (années, quantités), parfois des mesures courtes comme « 1m85 », « 4H55 » ou « 99e » ; 5 réponses de préférence. Les réponses sont toujours mélangées.
- **Platine disque** : les réponses sont mélangées.
- **Radio** : les réponses peuvent être de vraies phrases, affichées sur plusieurs lignes. Idéal pour l'humour.
- **Théière** : le plus souvent « trouver l'intrus ».
- **Frigo** : pas de bonne réponse. Un titre court, puis 5 paires à associer, écrites `- gauche = droite`.
  Le jeu mélange les deux colonnes. Le frigo ne sort qu'à la dernière séquence de la partie.

## Exemples

```markdown
# Questions de mamie

## Grille-pain

### Le premier grille-pain électrique a été vendu en
- [x] 1893
- [ ] 1925
- [ ] 1950
- [ ] 1968

## Machine à laver

### La capitale de l'Australie est
- [ ] Sydney
- [x] Canberra
- [ ] Melbourne

## Platine disque

### Le plus long fleuve de France est
- [ ] Seine
- [x] Loire
- [ ] Rhône

## Horloge

### Combien de marches compte la tour Eiffel jusqu'au sommet ?
- [ ] 674
- [ ] 1083
- [x] 1665
- [ ] 2010
- [ ] 3200

## Radio

### « Carpe diem », ça veut dire quoi ?
- [ ] Un poisson par jour
- [x] Profite du jour présent
- [ ] La carpe est servie
- [ ] Le diable porte des carpes

## Théière

### L'intrus : lequel n'est pas un fromage ?
- [ ] Comté
- [ ] Morbier
- [ ] Reblochon
- [x] Tartiflette
- [ ] Cantal

## Frigo

### Qui a peint quoi ?
- Monet = Les Nymphéas
- Picasso = Guernica
- Van Gogh = Les Tournesols
- Vinci = La Joconde
- Munch = Le Cri
```

## Modèles à copier

Copier le bloc de l'appareil voulu autant de fois que nécessaire et supprimer les lignes de réponse en trop. Les lignes de tirets montrent la longueur
maximale : le texte ne doit pas dépasser leur dernier tiret. Elles peuvent rester dans le fichier.

### Grille-pain (3 à 5 réponses, 17 caractères max)

```markdown
## Grille-pain

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      -----------------
- [ ] 
- [ ] 
- [ ] 
- [ ] 
```

### Machine à laver (3 à 5 réponses, 9 caractères max)

```markdown
## Machine à laver

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      ---------
- [ ] 
- [ ] 
- [ ] 
- [ ] 
```

### Platine disque (3 à 6 réponses, 10 caractères max)

```markdown
## Platine disque

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      ----------
- [ ] 
- [ ] 
- [ ] 
- [ ] 
```

### Horloge (3 à 6 réponses, 4 caractères max)

```markdown
## Horloge

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      ----
- [ ] 
- [ ] 
- [ ] 
- [ ] 
```

### Radio (3 à 4 réponses, 92 caractères max)

```markdown
## Radio

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      ------------------------------------------------------------------------------------------
- [ ] 
- [ ] 
- [ ] 
```

### Théière (3 à 5 réponses, 14 caractères max)

```markdown
## Théière

### 
    ------------------------------------------------------------------------------------------------------------------------
- [ ] 
      --------------
- [ ] 
- [ ] 
- [ ] 
- [ ] 
```

### Frigo (4 à 6 paires, 19 caractères max de chaque côté)

```markdown
## Frigo

### 
    --------------------------------------------
- 
  -------------------   -------------------
- 
- 
- 
- 
```

Pour le frigo, écrire chaque paire `- gauche = droite`, la partie droite commençant sous le second trait.

## Questions du CD

`cd2md.py` écrit les 788 questions du CD dans ce format, un fichier par thème, avec la référence de chaque
question et les suites de questions liées :

```sh
python3 jojo/cd2md.py /chemin/du/jeu/DATA/listQ.cxt sortie/
```

Les fichiers obtenus se reconvertissent avec `md2jojo.py`, sauf la section magnéto (réponses sonores). Ces
questions appartiennent aux auteurs du jeu : elles ne sont pas publiées dans ce dépôt.

## Convertir en série jouable

`md2jojo.py` transforme les fichiers `.md` en séries `.cst` que le jeu lit. Il prend comme modèle la série
vide du CD (`Jojo/ph.cst`) :

```sh
python3 jojo/md2jojo.py --template /chemin/du/jeu/Jojo/ph.cst ma-serie.md autre-serie.md sortie/
```

Copier ensuite les `.cst` de `sortie/` dans le dossier `Jojo` du jeu, à côté de `ph.cst`. Quand la mosaïque
tombe sur Jojo, le jeu liste toutes les séries du dossier, dans l'ordre alphabétique des noms de fichiers.

L'outil écarte, en le signalant, les questions qui ne respectent pas les règles ci-dessus (nombre et longueur
des réponses, une seule bonne réponse, caractères impossibles) et prévient quand un appareil a moins de
5 questions. Le texte est enregistré en Mac Roman, comme dans les casts du jeu.

Chaque question est stockée comme celles du CD : `[question, [réponses], bonne réponse, 0, 0, 1, 200, 1, 0, 0, 0]`
(pas de son ; pour le frigo, des paires et 0 comme bonne réponse).

## Ce qui n'est pas encore décidé

- La longueur maximale du nom de la série (la liste de Jojo n'a pas été mesurée).
- Les points d'une question et l'ordre imposé des réponses : « Faites vos questions » ne les règle pas,
  le format les laisse de côté pour l'instant.
