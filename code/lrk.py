from itertools import product

from outils import FIN, ItemLRK, Noeud, ResultatParse, TableParseur, ajouter_action, augmenter_grammaire, numero_regle, regles_par_gauche


def calcul_first_k(g, k):
    g2 = augmenter_grammaire(g)
    par_gauche = regles_par_gauche(g2['rules'])
    terminaux = set(g2['terminals']) | set([FIN])
    non_terminaux = set(g2['nterm'])
    memo = {}

    def prefixes(sequence, restant):
        cle = (tuple(sequence), restant)
        if cle in memo:
            return memo[cle]
        if restant == 0:
            memo[cle] = set([()])
            return memo[cle]
        if len(sequence) == 0:
            memo[cle] = set([()])
            return memo[cle]

        symbole = sequence[0]
        suite = list(sequence[1:])
        res = set()

        if symbole in terminaux:
            for suf in prefixes(suite, restant - 1):
                res.add((symbole,) + suf)
            memo[cle] = res
            return res

        if symbole in non_terminaux:
            for r in par_gauche[symbole]:
                developpe = list(r['right']) + suite
                res |= prefixes(developpe, restant)
            memo[cle] = res
            return res

        raise ValueError('Symbole inconnu dans FIRST_k : ' + str(symbole))

    def first_sequence_k(sequence):
        res = set()
        for pref in prefixes(list(sequence), k):
            pref = tuple(pref)
            if len(pref) < k:
                pref = pref + (FIN,) * (k - len(pref))
            res.add(pref)
        return res

    return first_sequence_k


def fermeture_lrk(items, g, k, first_k):
    g2 = augmenter_grammaire(g)
    par_gauche = regles_par_gauche(g2['rules'])
    non_terminaux = set(g2['nterm'])
    ferme = set(items)
    change = True

    while change:
        change = False
        ajout = set()
        for item in ferme:
            s = item.symbole_suivant()
            if s not in non_terminaux:
                continue
            beta = list(item.droite[item.point+1:]) + list(item.lookahead)
            looks = first_k(beta)
            for r in par_gauche[s]:
                for la in looks:
                    cand = ItemLRK(r['left'], r['right'], 0, la)
                    if cand not in ferme:
                        ajout.add(cand)
        if ajout:
            ferme |= ajout
            change = True

    return frozenset(ferme)


def aller_a_lrk(etat, symbole, g, k, first_k):
    deplaces = []
    for item in etat:
        if item.symbole_suivant() == symbole:
            deplaces.append(item.avance())
    if not deplaces:
        return frozenset()
    return fermeture_lrk(deplaces, g, k, first_k)


def construire_etats_lrk(g, k):
    g2 = augmenter_grammaire(g)
    first_k = calcul_first_k(g, k)
    depart = ItemLRK(g2['augmented_axiom'], [g['axiom']], 0, (FIN,) * k)
    etats = [fermeture_lrk([depart], g, k, first_k)]
    transitions = {}
    symboles = list(g['terminals']) + list(g['nterm'])
    i = 0
    while i < len(etats):
        etat = etats[i]
        for s in symboles:
            cible = aller_a_lrk(etat, s, g, k, first_k)
            if not cible:
                continue
            if cible not in etats:
                etats.append(cible)
            transitions[(i, s)] = etats.index(cible)
        i += 1
    return etats, transitions


def construire_parseur_lrk(g, k):
    etats, transitions = construire_etats_lrk(g, k)
    g2 = augmenter_grammaire(g)
    action = {}
    goto_table = {}
    conflits = []
    alphabet = list(g['terminals']) + [FIN]
    tous_les_looks = list(product(alphabet, repeat=k))

    for i, etat in enumerate(etats):
        for item in etat:
            s = item.symbole_suivant()
            if s is not None and s not in g2['nterm']:
                cible = transitions.get((i, s))
                if cible is not None:
                    for look in tous_les_looks:
                        if look[0] == s:
                            ajouter_action(action, conflits, i, look, ('shift', cible), 'LR(' + str(k) + ')')

            if item.complet():
                if item.gauche == g2['augmented_axiom'] and item.lookahead == (FIN,) * k:
                    ajouter_action(action, conflits, i, (FIN,) * k, ('accept', None), 'LR(' + str(k) + ')')
                elif item.gauche != g2['augmented_axiom']:
                    num = numero_regle(g2, item.gauche, item.droite)
                    ajouter_action(action, conflits, i, item.lookahead, ('reduce', num), 'LR(' + str(k) + ')')

        for nt in g['nterm']:
            cible = transitions.get((i, nt))
            if cible is not None:
                goto_table[(i, nt)] = cible

    return TableParseur('LR(' + str(k) + ')', g, etats, transitions, action, goto_table, conflits)


def parser_mot_lrk(g, table, mot, k):
    if len(table.conflits) != 0:
        return ResultatParse(False, table.nom, erreur='La grammaire contient des conflits pour ce parseur.')

    g2 = augmenter_grammaire(g)
    pile_etats = [0]
    pile_noeuds = []
    tokens = list(mot) + [FIN] * k
    i = 0
    etapes = []
    reductions = []

    while True:
        etat = pile_etats[-1]
        look = tuple(tokens[i:i+k])
        act = table.action.get((etat, look))
        etapes.append('etat=' + str(etat) + ', lookahead=' + str(look) + ', action=' + str(act))
        if act is None:
            return ResultatParse(False, table.nom, erreur='Erreur syntaxique etat ' + str(etat) + ' lookahead ' + str(look), reductions=reductions, etapes=etapes)

        genre = act[0]
        valeur = act[1]
        if genre == 'shift':
            token = tokens[i]
            pile_noeuds.append(Noeud(token, [], token=token))
            pile_etats.append(valeur)
            i += 1
        elif genre == 'reduce':
            regle = g2['rules'][valeur]
            nb = len(regle['right'])
            enfants = []
            if nb > 0:
                enfants = pile_noeuds[-nb:]
                del pile_noeuds[-nb:]
                del pile_etats[-nb:]
            else:
                enfants = [Noeud(g['empty'], [], token=g['empty'])]
            parent = Noeud(regle['left'], enfants, regle['index'])
            pile_noeuds.append(parent)
            cible = table.goto.get((pile_etats[-1], regle['left']))
            if cible is None:
                return ResultatParse(False, table.nom, erreur='Goto manquant', reductions=reductions, etapes=etapes)
            pile_etats.append(cible)
            reductions.append(regle['index'])
        elif genre == 'accept':
            arbre = pile_noeuds[-1] if pile_noeuds else None
            return ResultatParse(True, table.nom, arbre=arbre, reductions=reductions, etapes=etapes)
        else:
            return ResultatParse(False, table.nom, erreur='Action inconnue', reductions=reductions, etapes=etapes)
