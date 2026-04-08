import os
import shutil

FIN = '$'
POINT = '•'


class ItemLR0:
    def __init__(self, gauche, droite, point):
        self.gauche = gauche
        self.droite = tuple(droite)
        self.point = point

    def symbole_suivant(self):
        if self.point < len(self.droite):
            return self.droite[self.point]
        return None

    def avance(self):
        return ItemLR0(self.gauche, self.droite, self.point + 1)

    def complet(self):
        return self.point >= len(self.droite)

    def noyau(self):
        return (self.gauche, self.droite, self.point)

    def __hash__(self):
        return hash((self.gauche, self.droite, self.point))

    def __eq__(self, other):
        return (self.gauche, self.droite, self.point) == (other.gauche, other.droite, other.point)

    def __repr__(self):
        a = list(self.droite)
        a.insert(self.point, POINT)
        return self.gauche + ' -> ' + ' '.join(a)


class ItemLR1:
    def __init__(self, gauche, droite, point, lookahead):
        self.gauche = gauche
        self.droite = tuple(droite)
        self.point = point
        self.lookahead = lookahead

    def symbole_suivant(self):
        if self.point < len(self.droite):
            return self.droite[self.point]
        return None

    def avance(self):
        return ItemLR1(self.gauche, self.droite, self.point + 1, self.lookahead)

    def complet(self):
        return self.point >= len(self.droite)

    def noyau(self):
        return (self.gauche, self.droite, self.point)

    def __hash__(self):
        return hash((self.gauche, self.droite, self.point, self.lookahead))

    def __eq__(self, other):
        return (self.gauche, self.droite, self.point, self.lookahead) == (other.gauche, other.droite, other.point, other.lookahead)

    def __repr__(self):
        a = list(self.droite)
        a.insert(self.point, POINT)
        return self.gauche + ' -> ' + ' '.join(a) + ' , ' + str(self.lookahead)


class ItemLRK:
    def __init__(self, gauche, droite, point, lookahead):
        self.gauche = gauche
        self.droite = tuple(droite)
        self.point = point
        self.lookahead = tuple(lookahead)

    def symbole_suivant(self):
        if self.point < len(self.droite):
            return self.droite[self.point]
        return None

    def avance(self):
        return ItemLRK(self.gauche, self.droite, self.point + 1, self.lookahead)

    def complet(self):
        return self.point >= len(self.droite)

    def noyau(self):
        return (self.gauche, self.droite, self.point)

    def __hash__(self):
        return hash((self.gauche, self.droite, self.point, self.lookahead))

    def __eq__(self, other):
        return (self.gauche, self.droite, self.point, self.lookahead) == (other.gauche, other.droite, other.point, other.lookahead)

    def __repr__(self):
        a = list(self.droite)
        a.insert(self.point, POINT)
        return self.gauche + ' -> ' + ' '.join(a) + ' , ' + str(self.lookahead)


class Noeud:
    def __init__(self, symbole, enfants=None, num_regle=None, token=None):
        self.symbole = symbole
        self.enfants = enfants if enfants is not None else []
        self.num_regle = num_regle
        self.token = token


class TableParseur:
    def __init__(self, nom, grammaire, etats, transitions, action, goto_table, conflits):
        self.nom = nom
        self.grammaire = grammaire
        self.etats = etats
        self.transitions = transitions
        self.action = action
        self.goto = goto_table
        self.conflits = conflits

    def est_valide(self):
        return len(self.conflits) == 0


class ResultatParse:
    def __init__(self, accepte, nom_parseur, arbre=None, erreur=None, reductions=None, etapes=None):
        self.accepte = accepte
        self.nom_parseur = nom_parseur
        self.arbre = arbre
        self.erreur = erreur
        self.reductions = reductions if reductions is not None else []
        self.etapes = etapes if etapes is not None else []


def copie_grammaire(g):
    return {
        'name': g.get('name', ''),
        'axiom': g['axiom'],
        'nterm': list(g['nterm']),
        'empty': g['empty'],
        'rules': [dict(r) for r in g['rules']],
        'word': list(g.get('word', [])),
        'alt_word': list(g['alt_word']) if 'alt_word' in g else None,
    }


def regle_vide(droite, vide):
    return len(droite) == 0 or (len(droite) == 1 and droite[0] == vide)


def normaliser_regles(regles, vide):
    nouvelles = []
    i = 0
    for r in regles:
        droite = list(r['right'])
        if regle_vide(droite, vide):
            droite_normale = []
        else:
            droite_normale = droite
        nouvelles.append({
            'index': i,
            'left': r['left'],
            'right': droite_normale,
            'display_right': droite,
            'action': r.get('action'),
            'name': r.get('name', 'r' + str(i)),
        })
        i += 1
    return nouvelles


def trouver_terminaux(regles, non_terminaux, vide):
    vus = set()
    terminaux = []
    ens_nt = set(non_terminaux)
    for r in regles:
        for s in r['right']:
            if s == vide:
                continue
            if s in ens_nt:
                continue
            if s not in vus:
                vus.add(s)
                terminaux.append(s)
    return terminaux


def preparer_grammaire(axiome, non_terminaux, vide, regles):
    regles_ok = normaliser_regles(regles, vide)
    terminaux = trouver_terminaux(regles_ok, non_terminaux, vide)
    return {
        'axiom': axiome,
        'nterm': list(non_terminaux),
        'empty': vide,
        'rules': regles_ok,
        'terminals': terminaux,
    }


def augmenter_grammaire(g):
    axiome2 = g['axiom'] + "'"
    while axiome2 in g['nterm']:
        axiome2 += "'"
    debut = {
        'index': -1,
        'left': axiome2,
        'right': [g['axiom']],
        'display_right': [g['axiom']],
        'action': None,
        'name': 'START',
    }
    return {
        'axiom': g['axiom'],
        'augmented_axiom': axiome2,
        'nterm': list(g['nterm']) + [axiome2],
        'empty': g['empty'],
        'rules': [debut] + list(g['rules']),
        'terminals': list(g['terminals']),
    }


def regles_par_gauche(regles):
    d = {}
    for r in regles:
        if r['left'] not in d:
            d[r['left']] = []
        d[r['left']].append(r)
    return d


def fermeture_lr0(items, regles, non_terminaux):
    par_gauche = regles_par_gauche(regles)
    ens_nt = set(non_terminaux)
    ferme = set(items)
    change = True
    while change:
        change = False
        ajout = set()
        for item in ferme:
            s = item.symbole_suivant()
            if s in ens_nt:
                for r in par_gauche[s]:
                    cand = ItemLR0(r['left'], r['right'], 0)
                    if cand not in ferme:
                        ajout.add(cand)
        if ajout:
            ferme |= ajout
            change = True
    return frozenset(ferme)


def aller_a_lr0(etat, symbole, regles, non_terminaux):
    deplaces = []
    for item in etat:
        if item.symbole_suivant() == symbole:
            deplaces.append(item.avance())
    if not deplaces:
        return frozenset()
    return fermeture_lr0(deplaces, regles, non_terminaux)


def construire_etats_lr0(g):
    g2 = augmenter_grammaire(g)
    depart = ItemLR0(g2['augmented_axiom'], [g['axiom']], 0)
    etats = [fermeture_lr0([depart], g2['rules'], g2['nterm'])]
    transitions = {}
    symboles = list(g2['terminals']) + list(g2['nterm'])
    i = 0
    while i < len(etats):
        etat = etats[i]
        for s in symboles:
            cible = aller_a_lr0(etat, s, g2['rules'], g2['nterm'])
            if not cible:
                continue
            if cible not in etats:
                etats.append(cible)
            transitions[(i, s)] = etats.index(cible)
        i += 1
    return etats, transitions


def calcul_first(g):
    vide = g['empty']
    first = {}
    for nt in g['nterm']:
        first[nt] = set()
    for t in list(g['terminals']) + [FIN]:
        first[t] = set([t])

    change = True
    while change:
        change = False
        for r in g['rules']:
            gauche = r['left']
            droite = r['right']
            if len(droite) == 0:
                if vide not in first[gauche]:
                    first[gauche].add(vide)
                    change = True
                continue
            tout_vide = True
            for s in droite:
                avant = len(first[gauche])
                first[gauche] |= (first.get(s, set([s])) - set([vide]))
                if len(first[gauche]) != avant:
                    change = True
                if vide not in first.get(s, set()):
                    tout_vide = False
                    break
            if tout_vide and vide not in first[gauche]:
                first[gauche].add(vide)
                change = True
    return first


def first_sequence(seq, first, vide):
    if len(seq) == 0:
        return set([vide])
    res = set()
    tout_vide = True
    for s in seq:
        res |= (first.get(s, set([s])) - set([vide]))
        if vide not in first.get(s, set()):
            tout_vide = False
            break
    if tout_vide:
        res.add(vide)
    return res


def calcul_follow(g, first=None):
    if first is None:
        first = calcul_first(g)
    vide = g['empty']
    follow = {}
    for nt in g['nterm']:
        follow[nt] = set()
    follow[g['axiom']].add(FIN)
    change = True
    while change:
        change = False
        for r in g['rules']:
            gauche = r['left']
            droite = r['right']
            for i, s in enumerate(droite):
                if s not in follow:
                    continue
                beta = droite[i+1:]
                first_beta = first_sequence(beta, first, vide)
                avant = len(follow[s])
                follow[s] |= (first_beta - set([vide]))
                if vide in first_beta or len(beta) == 0:
                    follow[s] |= follow[gauche]
                if len(follow[s]) != avant:
                    change = True
    return follow


def fermeture_lr1(items, g_aug, first):
    vide = g_aug['empty']
    par_gauche = regles_par_gauche(g_aug['rules'])
    ens_nt = set(g_aug['nterm'])
    ferme = set(items)
    change = True
    while change:
        change = False
        ajout = set()
        for item in ferme:
            s = item.symbole_suivant()
            if s not in ens_nt:
                continue
            beta = list(item.droite[item.point+1:]) + [item.lookahead]
            looks = first_sequence(beta, first, vide) - set([vide])
            for r in par_gauche[s]:
                for la in looks:
                    cand = ItemLR1(r['left'], r['right'], 0, la)
                    if cand not in ferme:
                        ajout.add(cand)
        if ajout:
            ferme |= ajout
            change = True
    return frozenset(ferme)


def aller_a_lr1(etat, symbole, g_aug, first):
    deplaces = []
    for item in etat:
        if item.symbole_suivant() == symbole:
            deplaces.append(item.avance())
    if not deplaces:
        return frozenset()
    return fermeture_lr1(deplaces, g_aug, first)


def construire_etats_lr1(g):
    g2 = augmenter_grammaire(g)
    first = calcul_first({
        'axiom': g2['axiom'],
        'nterm': g2['nterm'],
        'empty': g2['empty'],
        'rules': g2['rules'],
        'terminals': g2['terminals'],
    })
    depart = ItemLR1(g2['augmented_axiom'], [g['axiom']], 0, FIN)
    etats = [fermeture_lr1([depart], g2, first)]
    transitions = {}
    symboles = list(g2['terminals']) + list(g2['nterm'])
    i = 0
    while i < len(etats):
        etat = etats[i]
        for s in symboles:
            cible = aller_a_lr1(etat, s, g2, first)
            if not cible:
                continue
            if cible not in etats:
                etats.append(cible)
            transitions[(i, s)] = etats.index(cible)
        i += 1
    return etats, transitions, first


def ajouter_action(action, conflits, etat, symbole, nouvelle, nom_parseur):
    cle = (etat, symbole)
    ancienne = action.get(cle)
    if ancienne is None:
        action[cle] = nouvelle
        return
    if ancienne == nouvelle:
        return
    conflits.append({
        'parser': nom_parseur,
        'state': etat,
        'symbol': symbole,
        'existing': ancienne,
        'new': nouvelle,
    })


def numero_regle(g_aug, gauche, droite):
    i = 0
    for r in g_aug['rules']:
        if r['left'] == gauche and tuple(r['right']) == tuple(droite):
            return i
        i += 1
    return None


def parser_mot(g, table, mot):
    if len(table.conflits) != 0:
        return ResultatParse(False, table.nom, erreur='La grammaire contient des conflits pour ce parseur.')

    g2 = augmenter_grammaire(g)
    pile_etats = [0]
    pile_noeuds = []
    tokens = list(mot) + [FIN]
    i = 0
    etapes = []
    reductions = []

    while True:
        etat = pile_etats[-1]
        lookahead = tokens[i]
        act = table.action.get((etat, lookahead))
        etapes.append('etat=' + str(etat) + ', lookahead=' + str(lookahead) + ', action=' + str(act))
        if act is None:
            return ResultatParse(False, table.nom, erreur='Erreur syntaxique etat ' + str(etat) + ' symbole ' + str(lookahead), reductions=reductions, etapes=etapes)

        genre = act[0]
        valeur = act[1]

        if genre == 'shift':
            pile_noeuds.append(Noeud(lookahead, [], token=lookahead))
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


def evaluer(noeud, g):
    if noeud.token is not None:
        if noeud.token == g['empty']:
            return ''
        return noeud.token

    regles = {}
    for r in g['rules']:
        regles[r['index']] = r
    valeurs = []
    for e in noeud.enfants:
        valeurs.append(evaluer(e, g))
    regle = regles.get(noeud.num_regle)
    if regle is None:
        if len(valeurs) == 1:
            return valeurs[0]
        return valeurs
    action = regle.get('action')
    if callable(action):
        return action(valeurs)
    if len(valeurs) == 1:
        return valeurs[0]
    return valeurs


def texte_etat(etat):
    lignes = []
    for item in sorted(list(etat), key=lambda x: repr(x)):
        lignes.append(repr(item))
    return '\n'.join(lignes)


def description_conflits(conflits):
    if len(conflits) == 0:
        return 'aucun conflit'
    morceaux = []
    for c in conflits:
        morceaux.append('état ' + str(c['state']) + ', symbole ' + str(c['symbol']) + ' : ' + str(c['existing']) + ' / ' + str(c['new']))
    return ' | '.join(morceaux)


def ecrire_dot(source_dot, nom_sans_ext):
    chemin_dot = nom_sans_ext + '.dot'
    with open(chemin_dot, 'w', encoding='utf-8') as f:
        f.write(source_dot)

    if shutil.which('dot') is None:
        return None

    if shutil.which('dot') is not None:
        import subprocess
        chemin_png = nom_sans_ext + '.png'
        try:
            subprocess.run(['dot', '-Tpng', chemin_dot, '-o', chemin_png], check=True, capture_output=True)
            return chemin_png
        except Exception:
            return None


def arbre_vers_dot(arbre):
    lignes = ['digraph ParseTree {', '  rankdir=TB;', '  node [shape=box];']
    compteur = {'v': 0}

    def visite(noeud):
        compteur['v'] += 1
        nom = 'n' + str(compteur['v'])
        if noeud.token is not None:
            etiquette = noeud.token
        else:
            etiquette = noeud.symbole
        etiquette = etiquette.replace('"', '\\"')
        lignes.append('  ' + nom + ' [label="' + etiquette + '"];')
        for enfant in noeud.enfants:
            nom_enfant = visite(enfant)
            lignes.append('  ' + nom + ' -> ' + nom_enfant + ';')
        return nom

    visite(arbre)
    lignes.append('}')
    return '\n'.join(lignes)


def chemin_outputs(base):
    dossier = os.path.join(base, 'outputs')
    os.makedirs(dossier, exist_ok=True)
    return dossier
