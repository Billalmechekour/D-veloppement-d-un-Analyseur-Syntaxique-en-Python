from outils import FIN, TableParseur, ajouter_action, augmenter_grammaire, construire_etats_lr0, numero_regle


def construire_parseur_lr0(g):
    etats, transitions = construire_etats_lr0(g)
    g2 = augmenter_grammaire(g)
    action = {}
    goto_table = {}
    conflits = []
    terminaux = list(g['terminals']) + [FIN]

    for i, etat in enumerate(etats):
        for item in etat:
            s = item.symbole_suivant()
            if s is not None and s not in g2['nterm']:
                cible = transitions.get((i, s))
                if cible is not None:
                    ajouter_action(action, conflits, i, s, ('shift', cible), 'LR(0)')

            if item.complet():
                if item.gauche == g2['augmented_axiom']:
                    ajouter_action(action, conflits, i, FIN, ('accept', None), 'LR(0)')
                else:
                    num = numero_regle(g2, item.gauche, item.droite)
                    for t in terminaux:
                        ajouter_action(action, conflits, i, t, ('reduce', num), 'LR(0)')

        for nt in g['nterm']:
            cible = transitions.get((i, nt))
            if cible is not None:
                goto_table[(i, nt)] = cible

    return TableParseur('LR(0)', g, etats, transitions, action, goto_table, conflits)
