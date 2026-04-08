from outils import FIN, TableParseur, ajouter_action, augmenter_grammaire, calcul_first, calcul_follow, construire_etats_lr0, numero_regle


def construire_parseur_slr(g):
    etats, transitions = construire_etats_lr0(g)
    g2 = augmenter_grammaire(g)
    first = calcul_first(g)
    follow = calcul_follow(g, first)
    action = {}
    goto_table = {}
    conflits = []

    for i, etat in enumerate(etats):
        for item in etat:
            s = item.symbole_suivant()
            if s is not None and s not in g2['nterm']:
                cible = transitions.get((i, s))
                if cible is not None:
                    ajouter_action(action, conflits, i, s, ('shift', cible), 'SLR')

            if item.complet():
                if item.gauche == g2['augmented_axiom']:
                    ajouter_action(action, conflits, i, FIN, ('accept', None), 'SLR')
                else:
                    num = numero_regle(g2, item.gauche, item.droite)
                    for t in sorted(list(follow[item.gauche])):
                        ajouter_action(action, conflits, i, t, ('reduce', num), 'SLR')

        for nt in g['nterm']:
            cible = transitions.get((i, nt))
            if cible is not None:
                goto_table[(i, nt)] = cible

    return TableParseur('SLR', g, etats, transitions, action, goto_table, conflits)
