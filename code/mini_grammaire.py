from grammar import EMPTY
from outils import arbre_vers_dot

FRENCH_GRAMMAR = {
    'name': 'Mini-grammaire du français',
    'axiom': 'TOUT',
    'nterm': ['TOUT', 'PHRASE', 'SUJET', 'COMPLEMENT', 'NOM_PROPRE', 'GROUPE_NOMINAL', 'ARTICLE', 'NOM_COMMUN', 'VERBE', 'SUB', 'PREP', 'PRONOM'],
    'empty': EMPTY,
    'rules': [
        {'left': 'TOUT', 'right': ['PHRASE'], 'action': lambda t: t[0]},
        {'left': 'PHRASE', 'right': ['SUJET', 'VERBE', 'COMPLEMENT'], 'action': lambda t: t[0] + ' ' + t[1] + ' ' + t[2]},
        {'left': 'PHRASE', 'right': ['SUJET', 'VERBE', 'SUB', 'PHRASE'], 'action': lambda t: t[0] + ' ' + t[1] + ' ' + t[2] + ' ' + t[3]},
        {'left': 'SUJET', 'right': ['NOM_PROPRE'], 'action': lambda t: t[0]},
        {'left': 'SUJET', 'right': ['GROUPE_NOMINAL'], 'action': lambda t: t[0]},
        {'left': 'SUJET', 'right': ['PRONOM'], 'action': lambda t: t[0]},
        {'left': 'COMPLEMENT', 'right': ['SUJET'], 'action': lambda t: t[0]},
        {'left': 'COMPLEMENT', 'right': ['PREP', 'SUJET'], 'action': lambda t: t[0] + ' ' + t[1]},
        {'left': 'NOM_PROPRE', 'right': ['Billal'], 'action': lambda t: 'Billal'},
        {'left': 'NOM_PROPRE', 'right': ['Meriam'], 'action': lambda t: 'Meriam'},
        {'left': 'GROUPE_NOMINAL', 'right': ['ARTICLE', 'NOM_COMMUN'], 'action': lambda t: t[0] + ' ' + t[1]},
        {'left': 'ARTICLE', 'right': ['le'], 'action': lambda t: 'le'},
        {'left': 'ARTICLE', 'right': ['la'], 'action': lambda t: 'la'},
        {'left': 'NOM_COMMUN', 'right': ['parseur'], 'action': lambda t: 'parseur'},
        {'left': 'NOM_COMMUN', 'right': ['grammaire'], 'action': lambda t: 'grammaire'},
        {'left': 'VERBE', 'right': ['code'], 'action': lambda t: 'code'},
        {'left': 'VERBE', 'right': ['pense'], 'action': lambda t: 'pense'},
        {'left': 'VERBE', 'right': ['analyse'], 'action': lambda t: 'analyse'},
        {'left': 'SUB', 'right': ['que'], 'action': lambda t: 'que'},
        {'left': 'PREP', 'right': ['avec'], 'action': lambda t: 'avec'},
        {'left': 'PREP', 'right': ['a'], 'action': lambda t: 'a'},
        {'left': 'PRONOM', 'right': ['toi'], 'action': lambda t: 'toi'},
        {'left': 'PRONOM', 'right': ['moi'], 'action': lambda t: 'moi'},
    ],
    'word': ['Billal', 'pense', 'que', 'Meriam', 'analyse', 'la', 'grammaire'],
}

SECOND_FRENCH_WORD = ['Billal', 'code', 'avec', 'Meriam']
