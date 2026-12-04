# Séries Jojo tirées d'OpenQuizzDB

289 séries au format de `../FORMAT.md`, une par quizz d'[OpenQuizzDB](https://www.openquizzdb.org)
(8 629 questions en français). `index.csv` liste les séries, leur nombre de questions et les appareils
jouables (5 questions ou plus).

Générées par `../oqdb2jojo.py` depuis la copie https://github.com/Zeuh/OpenQuizzDB :

```sh
python3 jojo/oqdb2jojo.py OpenQuizzDB/data jojo/openquizzdb
```

Chaque question d'OpenQuizzDB a 4 réponses : elle va dans un appareil dont la longueur maximale accepte
les 4 (horloge pour les nombres), en équilibrant les appareils. Le frigo n'est jamais utilisé
(OpenQuizzDB n'a pas de paires à associer).

Pour les jouer : `python3 jojo/md2jojo.py --template CHEMIN/Jojo/ph.cst jojo/openquizzdb/[0-9]*.md sortie/`,
puis copier les `.cst` choisis dans le dossier `Jojo` du jeu.

**Licence** : les quizz d'OpenQuizzDB sont publiés sous
[Creative Commons BY-SA](https://www.openquizzdb.org/licence.php). Ces séries en sont une adaptation et
restent sous la même licence ; chaque fichier cite son quizz d'origine et son rédacteur.
