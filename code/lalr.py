from outils import FIN, ItemLR1, TableParseur, ajouter_action, augmenter_grammaire, construire_etats_lr1, numero_regle


def fusionner_etats_lalr(etats, transitions):
    noyau_vers_index = {}
    groupes = []
    correspondance = {}

    for i, etat in enumerate(etats):
        noyau = []
        for item in etat:
            if item.point > 0 or item.gauche.endswith("'"):
                noyau.append(item.noyau())
        noyau = frozenset(noyau)

        if noyau not in noyau_vers_index:
            noyau_vers_index[noyau] = len(groupes)
            groupes.append({})

        j = noyau_vers_index[noyau]
        correspondance[i] = j
        sac = groupes[j]
        for item in etat:
            cle = item.noyau()
            if cle not in sac:
                sac[cle] = set()
            sac[cle].add(item.lookahead)

    nouveaux_etats = []
    for sac in groupes:
        ensemble = set()
        for cle, looks in sac.items():
            gauche, droite, point = cle
            for la in sorted(list(looks)):
                ensemble.add(ItemLR1(gauche, droite, point, la))
        nouveaux_etats.append(frozenset(ensemble))

    nouvelles_transitions = {}
    for cle, dst in transitions.items():
        src, symbole = cle
        nouvelles_transitions[(correspondance[src], symbole)] = correspondance[dst]

    return nouveaux_etats, nouvelles_transitions


def construire_parseur_lalr(g):
    etats_clr, transitions_clr, first = construire_etats_lr1(g)
    etats, transitions = fusionner_etats_lalr(etats_clr, transitions_clr)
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
                    ajouter_action(action, conflits, i, s, ('shift', cible), 'LALR')

            if item.complet():
                if item.gauche == g2['augmented_axiom'] and item.lookahead == FIN:
                    ajouter_action(action, conflits, i, FIN, ('accept', None), 'LALR')
                elif item.gauche != g2['augmented_axiom']:
                    num = numero_regle(g2, item.gauche, item.droite)
                    ajouter_action(action, conflits, i, item.lookahead, ('reduce', num), 'LALR')

        for nt in g['nterm']:
            cible = transitions.get((i, nt))
            if cible is not None:
                goto_table[(i, nt)] = cible

    return TableParseur('LALR', g, etats, transitions, action, goto_table, conflits)
