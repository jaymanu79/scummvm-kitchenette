# ScummVM — fork Kitchenette

Fork perso de ScummVM pour faire tourner **Kitchenette** (quiz télé, Macromedia Director 6.0, PC Windows).
Branche principale : `master`. Ces changements ne sont
pas destinés à être proposés tels quels au projet officiel (voir `AI-GUIDELINES.md`).

Pour la documentation générale de ScummVM, voir le [README officiel](https://github.com/scummvm/scummvm/blob/master/README.md).

## Télécharger et installer

Pas besoin de compiler : la dernière version est sur la page
**[Releases → latest](https://github.com/jaymanu79/scummvm-kitchenette/releases/latest)**,
tout en bas dans « Assets ». Prendre le fichier qui correspond à son appareil :

| Fichier | Pour |
|---|---|
| `scummvm-kitchenette_…_amd64.deb` | PC sous Ubuntu ou Debian |
| `Kitchenette-…-arm64-v8a.apk` | téléphone ou tablette Android récent |
| `Kitchenette-…-armeabi-v7a.apk` | boîtier Android TV 32 bits (Mi Box 4…) ou vieux téléphone |

Le jeu n'est pas fourni : il faut le CD de Kitchenette (version française), ou son image ISO.

### Sur Ubuntu

1. Installer le paquet téléchargé :
   ```sh
   sudo apt install ./Téléchargements/scummvm-kitchenette_*_amd64.deb
   ```
   Il s'installe à côté de la ScummVM officielle, sans la remplacer.
2. Insérer le CD, ou double-cliquer sur l'ISO pour l'ouvrir. Il apparaît dans `/media/<votre nom>/`.
3. Préparer le dossier du jeu (une seule fois) : certains fichiers sont cachés dans l'installeur Windows du CD,
   la commande les en sort et copie le reste.
   ```sh
   kitchenette-install /media/$USER/<nom du CD> ~/Jeux/Kitchenette
   ```
4. Lancer `scummvm-kitchenette`, cliquer sur « Ajouter un jeu… » et choisir `~/Jeux/Kitchenette`.
   À l'avertissement « jeu pas entièrement supporté », choisir « Démarrer quand même ».

### Sur Android (téléphone, tablette, Mi Box)

1. Préparer le dossier du jeu sur un PC, comme aux étapes 2 et 3 ci-dessus. Sans Ubuntu, le script
   [`kitchenette-install.py`](dists/kitchenette/kitchenette-install.py) marche sur tout PC avec Python 3,
   Windows et Mac compris : `python3 kitchenette-install.py <dossier du CD> <dossier à créer>`.
2. Copier ce dossier sur l'appareil : câble USB pour un téléphone, clé USB pour une Mi Box.
3. Copier l'APK sur l'appareil et l'ouvrir. Android demande d'autoriser l'installation depuis cette source :
   accepter. L'application s'appelle « Kitchenette » et ne remplace pas la ScummVM officielle.
4. Dans l'application : « Ajouter un jeu… », choisir le dossier copié, puis « Démarrer quand même ».

Si l'installation d'une nouvelle version est refusée, désinstaller l'ancienne d'abord.

## Ce que le fork ajoute

| Fichier | Quoi |
|---|---|
| `engines/director/lingo/xtras/m/miles.*` | Xtra **Miles Sound System** (`mssx32.x32`) : ouverture de WAV sur disque ou de sons de cast, lecture via le mixeur ScummVM, volume, boucles, pause. `MilesGetStatus` renvoie 4 pendant la lecture, 2 sinon. |
| `engines/director/lingo/xtras/c/cpuxtra.*` | Xtra **Cpuxtra** (Le Lab) : `CpuId` renvoie `[#CPU:5, #FPU:1, #SPEED:233, #MMX:1]`. |
| `engines/director/detection_tables.h` | Kitchenette reconnu sous son nom (Windows, français), cible `kitchenette-win-fr`. |
| `engines/director/metaengine.cpp` | Commandes « Buzzer joueur 1/2/3 » réaffectables (touche, souris, manette). |
| `engines/director/frame.cpp` | Score D6 : une piste palette vide (« membre -1 du castLib 0 ») n'est plus prise pour la palette système Mac. Corrige les couleurs (écran 1/2/3, fondu noir de 8 s avant le logo). |
| `engines/director/score.cpp` (tempo) | En D6, `puppetTempo(n)` est une cadence en images/s (le score code les cadences en 246 + valeur) : avant, ScummVM l'interprétait comme « attendre la vidéo du canal n » et les animations des thèmes tournaient sans limite. |
| `engines/director/frame.cpp` (palette, suite) | Le marqueur « canal palette vide » (castLib 0) est aussi vérifié quand castLib et member arrivent dans des deltas séparés : sinon un fondu de palette fantôme de 8 s bloquait le jeu avant chaque première question. |
| `engines/director/frame.cpp` (sprites) | Un castLib -1 dans les sprites D6 désigne le cast interne du film : le hublot du lavomatic tourne de nouveau après la sélection des joueurs. |
| `engines/director/castmember/richtext.cpp` | Textes « rich text » en 256 couleurs avec encre transparente : la transparence (canal alpha) est conservée au lieu de donner un bloc opaque (message du thème Jojo vide). |
| `engines/director/lingo/lingo-builtins.cpp` (puppetPalette) | `puppetPalette(-3)` (palette intégrée donnée par son numéro négatif) est appliqué : l'écran pause redevient en niveaux de gris. |
| `engines/director/channel.cpp` | En D6, le pourcentage de blend d'un sprite du score ne s'applique qu'avec l'encre Blend : le générique était dessiné totalement transparent, et quatre des cinq écrans d'indices de la Big Kitch presque noirs, ce qui cachait les indices. |
| `engines/director/sprite.cpp` | Changer le membre d'un sprite « rich text » lui donne la taille du nouveau texte, même si le sprite était étiré dans le score : le nom du lot gagné aux enchères n'est plus coupé pour les joueurs du milieu et de droite. |
| `engines/director/score.cpp` (cadence) | Les images sont programmées à partir de l'échéance précédente et non de « maintenant » : le temps d'affichage ne s'ajoute plus, une animation à 20 images/s tourne à 50 ms par image au lieu de 66. |
| `engines/director/lingo/lingo-builtins.cpp`, `metaengine.cpp`, `director.cpp` (option) | Option « Play at the speed of a 1990s PC » (cochée par défaut, onglet Moteur des options du jeu) : les animations sont limitées à 30 images/s (les appareils qui rapetissent après l'intro sont demandés à 120 images/s, que les PC de l'époque n'atteignaient pas) et les `updateStage` d'une même image sont étalés sur le temps libre de l'image, pour voir les étapes intermédiaires (lettres de « QUESTION N » en cascade). Le temps passé est repris sur l'image suivante. |
| `engines/director/frame.cpp` (palette nº 0) | Une palette intégrée de numéro 0 dans le score est System - Mac, comme pour les images : la machine à laver passe sur cette palette avant d'afficher les carreaux du carton « 1ère manche », qui ne sont plus roses. |
| `engines/director/lingo/lingo-builtins.cpp` (palette au démarrage) | Un `updateStage` dans `startMovie` montre la première image du nouveau film avec sa palette, et non celle du film précédent : la vente aux enchères après la Big Kitch s'affichait plusieurs secondes en couleurs criardes pendant l'annonce. |
| `engines/director/movie.cpp`, `window.cpp` (casts externes) | Quand on change de film, le texte des champs d'un cast externe modifié par le Lingo est gardé si le nouveau film utilise aussi ce cast, comme dans Director : le certificat du gagnant affichait « Joueur2 » au lieu de son nom. |
| `engines/director/lingo/lingo-code.cpp` | `new(#field, member …)` crée un champ (copie d'un champ existant du même cast) : la liste des séries Jojo n'a que 16 champs, le jeu en crée d'autres au-delà de 16 séries, ce qui donnait « Builtin 'new' returned extra 2 values ». |
| `engines/director/castmember/text.cpp`, `channel.cpp` | Quand plusieurs sprites affichent le même champ, son nouveau texte n'allait qu'au premier, et l'encre « fond transparent » prenait le masque de forme de ce premier sprite : aux enchères, le total restant gardait le contour noir de l'ancien chiffre. |
| `engines/director/lingo/lingo-builtins.cpp` | Dès Director 5, `clearGlobals` efface aussi les objets créés par `birth` : au « Rejouer », le jeu repart de zéro mais gardait les joueurs de la partie précédente, d'où une erreur `getAt` à la saisie du nom. |
| `gui/about.cpp` | La fenêtre « À propos » explique, en français et en anglais, que cette version est faite uniquement pour Kitchenette et que les problèmes se signalent sur le fork, pas à l'équipe ScummVM. |
| `engines/director/detection_tables.h` | Kitchenette n'est plus marqué « pas entièrement supporté » : plus d'avertissement au lancement. |
| `base/main.cpp` | Si Kitchenette a été ajouté, il démarre directement au lancement de l'application, sans passer par la liste des jeux (« Retour au lanceur » l'affiche toujours). |
| `engines/director/score.cpp` | Sur Android (téléphone, Mi Box), le pointeur de la souris est caché pendant le jeu, qui se joue uniquement au clavier ou à la télécommande. |
| `dists/android/res/drawable-*/leanback_icon.png` | Bannière Android TV plus lumineuse : logo éclairci sur un fond violet au lieu du noir. |
| `engines/director/graphics.cpp` (cycle de couleurs) | Le cycle de couleurs ne touche jamais les entrées 0 et 255 de la palette (blanc et noir, réservés au système) : la neige de télé avant les questions fait tourner les couleurs 237 à 255, et le noir autour des coins arrondis de l'écran clignotait en blanc. |
| `engines/director/castmember/text.cpp` | La hauteur d'un champ texte « ajusté au contenu » suit son texte : le jeu centre les questions avec, elles s'affichaient trop bas. |
| `engines/director/director.cpp`, `metaengine.cpp`, `detection.cpp` (option) | Option « Ask every question of the theme (test mode) », décochée par défaut : active le mode exhaustif laissé par les développeurs. Chaque séquence pose toutes les questions du thème et de l'appareil tirés, et le jeu ne passe jamais à la vente aux enchères. Pratique pour relire toutes les questions. |
| `engines/director/util.cpp`, `movie.cpp` (casts externes) | Un cast externe est cherché d'abord avec les extensions de cast (.cst, .cxt), puis de film : la cuisine (écran du gagnant) chargeait le film `generic.dxr` à la place du cast `generic.cxt`, d'où l'erreur `getAt` à la fin de la partie. |
| `engines/director/lingo/lingo-bytecode.cpp` | `set the textStyle of word i of member "nom"` : le champ peut être donné par son nom (message de fin du générique). |
| `graphics/macgui/mactext-canvas.cpp`, `engines/director/castmember/text.cpp` | Changer le style d'un mot d'un champ ne fait plus perdre les espaces aux endroits où le texte passe à la ligne, ni les retours à la ligne. |
| `engines/director/castmember/digitalvideo.cpp` | Vidéos synchronisées : saute les images en retard au lieu de les jouer en accéléré (logo Le Lab). En 256 couleurs, les images sont recalées sur la palette de la scène quand elle change au démarrage de la vidéo (logo Kitchenette inversé sinon). |
| `engines/director/lingo/lingo-builtins.cpp`, `director.h` | `updateStage` n'affiche l'écran qu'une fois par rafraîchissement (60 Hz) : le jeu l'appelle pour chaque lettre des titres « QUESTION N », ce qui attendait la synchro écran à chaque fois et rendait l'animation saccadée. |
| `engines/director/score.cpp` | Director 6 : un sprite modifié par le Lingo sans `puppetSprite` (« auto-puppet ») rend la main au score à la fin de sa plage. Corrige les lettres en pavés. |

## Paquets compilés

GitHub Actions (`.github/workflows/kitchenette-builds.yml`) compile à chaque push sur `master`, puis remplace la
version « latest » des [Releases](https://github.com/jaymanu79/scummvm-kitchenette/releases/latest)
par les nouveaux fichiers. Ils restent aussi dans l'onglet Actions → l'exécution → Artifacts (compte GitHub
nécessaire, effacés au bout de 90 jours).

## Compiler (Ubuntu)

```sh
sudo apt install build-essential libsdl2-dev zlib1g-dev libpng-dev libfreetype-dev
./configure --disable-all-engines --enable-engine=director
make -j$(nproc)
```

## Préparer le jeu

Le lanceur (`Kitchenette.exe`), les Xtras, `Lingo.ini` et trois casts ne sont pas en clair sur le CD : ils sont
compressés dans l'installeur Wise `Installation.EXE`. Pas besoin de Windows pour les sortir :

```sh
7z x Kitchenette.iso -o/tmp/kitchenette-cd        # ou monter l'ISO
python3 dists/kitchenette/kitchenette-install.py /tmp/kitchenette-cd ~/Jeux/Kitchenette
```

Le script copie le CD dans le dossier de destination et y ajoute les fichiers extraits de l'installeur
(reconnus par leur MD5 : il ne marche qu'avec cette version du CD).

Puis :

```sh
./scummvm --add -p /chemin/vers/kitchenette
./scummvm kitchenette-win-fr
```

Au lancement, ScummVM prévient que le jeu n'est pas entièrement supporté : choisir « Démarrer quand même ».

Il faut les fichiers de données de ScummVM (`classicmacfonts.dat`, `fonts.dat`…) : ceux d'une ScummVM
installée suffisent, sinon `--extrapath=/usr/share/scummvm`.

## Séries de questions Jojo

Le thème Jojo joue les séries de questions du dossier `Jojo` du jeu (fichiers `.cst`). On peut en écrire en
Markdown (`jojo/FORMAT.md`) puis les convertir avec `jojo/md2jojo.py`. `jojo/openquizzdb/` contient
289 séries toutes prêtes tirées d'OpenQuizzDB (licence CC BY-SA).

## Commandes

- **1 / 2 / 3** : nombre de joueurs, puis saisie des noms au clavier + Entrée.
- **A / N / P** : buzzers des joueurs 1, 2, 3 (arrêter la mosaïque, répondre).
  Réaffectables dans Options du jeu → Raccourcis → « Kitchenette buzzers » : n'importe quelle touche, bouton de
  souris ou bouton de manette. ScummVM ne gère qu'une manette à la fois.
  Attention : la touche choisie tape la lettre du buzzer (a, n ou p) aussi pendant la saisie des noms.
- **Échap** : pause. Dans la pause : **↑ / ↓** volume, **C** continuer, **R** rejouer, **Q** quitter (générique).
- **Pause** (touche F15 / Pause du clavier) : pause simple.
- **Ctrl+Q** : quitter.
- Écran du gagnant à la fin : **Espace** pour le générique, **R** pour rejouer.
- Questions de Jojo : **↑ / ↓** pour faire défiler, **Entrée** pour valider.

### Raccourcis des développeurs

Laissés dans le jeu d'origine, sur l'écran de la mosaïque des thèmes :

- **Maj+E** : aller directement à la vente aux enchères.
- **Maj+K** : aller à la Big Kitch (finale).
- **Maj+C** : aller à la cuisine (écran du gagnant), puis au générique.
- **Lettre d'appareil puis clic sur la mosaïque** : impose l'appareil de la séquence.
  G grille-pain, L machine à laver, D platine disque, M magnéto, H horloge, R radio, T théière, F frigo.

Ces sauts ne préparent pas la partie (scores, appareils gagnés) : certains écrans peuvent mal se comporter.

### Réglages cachés (Lingo.ini)

Le projecteur exécute `Lingo.ini` (à la racine du jeu) au démarrage, et ScummVM aussi. Ajouter des lignes `set …`
avant le `end` final. Le fichier a des fins de ligne Mac (CR) : dans vi, l'ouvrir avec `:e ++ff=mac`.

| Variable | Défaut | Effet |
|---|---|---|
| `gNbQuestParSeq` | 4 | questions par séquence |
| `gNbSeqParManche` | 2 | séquences par manche |
| `gRapportPerte` | 5 | une mauvaise réponse fait perdre le gain divisé par ce nombre |
| `gTempsElimination` | 100 | blocage d'un joueur qui s'est trompé, en 60e de seconde |
| `gMode` | `#normal` | `#exhaustif` (comme l'option), `#record` (écrit OUT.TXT), `#predefini` (rejoue IN.TXT) |
| `gForcerAcces` | — | `"Mosaic"`, `"Encheres"`, `"Big Kitch"` ou `"Cuisines"` : démarre directement là |
| `gForcerNombreJoueurs` | — | nombre de joueurs (noms automatiques) |
| `gForcerManche`, `gForcerSeq`, `gForcerQuest` | — | manche, séquence et question de départ |
| `gForcerScoresJoueurs` | — | scores de départ, par exemple `[1500, 900, 400]` |
| `gForcerObjetsJoueurs` | — | appareils déjà gagnés par joueur (format non vérifié) |

Exemple, les enchères à 3 joueurs :

```
set gForcerAcces = "Encheres"
set gForcerNombreJoueurs = 3
set gForcerManche = 1
set gForcerScoresJoueurs = [1500, 900, 400]
```

## Ce qui marche

Intro, choix des joueurs, mosaïque des thèmes, animations de thème, « QUESTION n », questions avec accents,
mini-jeux (grille-pain, lave-linge, tourne-disque) avec leurs lettres, score, enchères. Jamais joué une partie complète.

## Reste à faire

1. **Erreur Lingo dans le jeu du tourne-disque** : `getAt` sur `gMilesReps` qui vaut 0
   (`PlayRepSound` ← `ChangeDisqueRep` ← `DisqueAnim`). Les sons des réponses sont déchargés par
   `IncrSequence` alors que l'animation du disque tourne encore. Vu une fois, après des appuis au hasard.
2. Vérifier à l'oreille le son Miles (testé seulement par le timing des animations).
