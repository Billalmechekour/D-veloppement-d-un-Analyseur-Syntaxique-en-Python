from outils import FIN, TableParseur, ajouter_action, augmenter_grammaire, construire_etats_lr1, numero_regle


def construire_parseur_clr(g):
    etats, transitions, first = construire_etats_lr1(g)
    g2 = augmenter_grammaire(g)
    action = {}
    goto_table = {}
    conflits = []

    for i, etat in enumerate(etats):
        for item in etat:
            s = item.symbole_suivant()
            if s is not None and s not in g2['nterm']:
                cible = transitions.get((i, s))
                if cible is not None:
                    ajouter_action(action, conflits, i, s, ('shift', cible), 'CLR')

            if item.complet():
                if item.gauche == g2['augmented_axiom'] and item.lookahead == FIN:
                    ajouter_action(action, conflits, i, FIN, ('accept', None), 'CLR')
                elif item.gauche != g2['augmented_axiom']:
                    num = numero_regle(g2, item.gauche, item.droite)
                    ajouter_action(action, conflits, i, item.lookahead, ('reduce', num), 'CLR')

        for nt in g['nterm']:
            cible = transitions.get((i, nt))
            if cible is not None:
                goto_table[(i, nt)] = cible

    return TableParseur('CLR', g, etats, transitions, action, goto_table, conflits)
