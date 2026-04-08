# Projet de compilation - MECHEKOUR Billal CHAIBI Meriam

Ce projet contient :
- Partie 1 : LR(0), SLR, CLR, LALR
- Partie complémentaire : parseur LL(1)
- Partie 2 : mini-grammaire du français
- Option 1 : calculatrice + traduction style Yoda
- Option 2 : LR(k), avec démonstration en LR(1) et LR(2)

## Fichiers
- `main.py` : lance tous les tests
- `outils.py` : fonctions communes simples
- `grammar.py` : grammaires du sujet
- `lr0.py`, `slr.py`, `clr.py`, `lalr.py` : parseurs demandés
- `ll1.py` : parseur LL(1)
- `lrk.py` : option 2
- `mini_grammaire.py` : partie français
- `option1.py` : calculatrice et Yoda

## Lancement
```bash
python3 main.py
```

## Remarque
Le dossier `outputs/` est créé automatiquement pendant l'exécution.
Les fichiers `.dot` sont toujours générés.
Les fichiers `.png` sont générés seulement si Graphviz (`dot`) est installé.
