from outils import FIN, Noeud, ResultatParse, calcul_first, calcul_follow, first_sequence


class TableLL1:
    def __init__(self, nom, grammaire, table, first, follow, conflits):
        self.nom = nom
        self.grammaire = grammaire
        self.table = table
        self.first = first
        self.follow = follow
        self.conflits = conflits

    def est_valide(self):
        return len(self.conflits) == 0


def ajouter_entree(table, conflits, non_terminal, symbole, regle_index):
    cle = (non_terminal, symbole)
    ancienne = table.get(cle)
    if ancienne is None:
        table[cle] = regle_index
        return
    if ancienne == regle_index:
        return
    conflits.append({
        'parser': 'LL(1)',
        'state': non_terminal,
        'symbol': symbole,
        'existing': ancienne,
        'new': regle_index,
    })


def construire_parseur_ll1(g):
    first = calcul_first(g)
    follow = calcul_follow(g, first)
    table = {}
    conflits = []

    for r in g['rules']:
        gauche = r['left']
        droite = r['right']
        debut = first_sequence(droite, first, g['empty'])
        for symbole in sorted(list(debut - set([g['empty']]))):
            ajouter_entree(table, conflits, gauche, symbole, r['index'])
        if g['empty'] in debut:
            for symbole in sorted(list(follow[gauche])):
                ajouter_entree(table, conflits, gauche, symbole, r['index'])

    return TableLL1('LL(1)', g, table, first, follow, conflits)


def parser_mot_ll1(g, table_ll1, mot):
    if len(table_ll1.conflits) != 0:
        return ResultatParse(False, table_ll1.nom, erreur='La grammaire contient des conflits LL(1).')

    tokens = list(mot) + [FIN]
    pile = [(FIN, None)]
    racine = Noeud(g['axiom'], [])
    pile.append((g['axiom'], racine))
    i = 0
    etapes = []

    terminaux = set(g['terminals']) | set([FIN])
    non_terminaux = set(g['nterm'])

    while len(pile) != 0:
        symbole, noeud = pile.pop()
        courant = tokens[i]
        etapes.append('pile=' + str([x[0] for x in pile] + [symbole]) + ' | courant=' + str(courant))

        if symbole == FIN:
            if courant == FIN:
                return ResultatParse(True, table_ll1.nom, arbre=racine, etapes=etapes)
            return ResultatParse(False, table_ll1.nom, erreur='Fin de pile atteinte trop tôt', etapes=etapes)

        if symbole in terminaux:
            if symbole == courant:
                if noeud is not None:
                    noeud.token = courant
                i += 1
                continue
            return ResultatParse(False, table_ll1.nom, erreur='Terminal attendu ' + str(symbole) + ' mais trouvé ' + str(courant), etapes=etapes)

        if symbole in non_terminaux:
            index_regle = table_ll1.table.get((symbole, courant))
            if index_regle is None:
                return ResultatParse(False, table_ll1.nom, erreur='Aucune règle LL(1) pour (' + str(symbole) + ', ' + str(courant) + ')', etapes=etapes)

            regle = g['rules'][index_regle]
            noeud.num_regle = regle['index']
            enfants = []
            if len(regle['right']) == 0:
                epsilon = Noeud(g['empty'], [], token=g['empty'])
                enfants.append(epsilon)
            else:
                for s in regle['right']:
                    enfant = Noeud(s, [])
                    if s in terminaux:
                        enfant.token = s
                    enfants.append(enfant)
            noeud.enfants = enfants

            for enfant in reversed(enfants):
                if enfant.token == g['empty']:
                    continue
                pile.append((enfant.symbole, enfant))
            continue

        return ResultatParse(False, table_ll1.nom, erreur='Symbole inconnu dans la pile : ' + str(symbole), etapes=etapes)

    return ResultatParse(False, table_ll1.nom, erreur='Pile vide sans acceptation')
