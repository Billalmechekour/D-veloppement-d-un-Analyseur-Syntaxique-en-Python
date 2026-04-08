from copy import deepcopy
from grammar import EMPTY
from mini_grammaire import FRENCH_GRAMMAR, SECOND_FRENCH_WORD

CALCULATOR_GRAMMAR = {
    'name': 'Option 1 - Calculatrice',
    'axiom': 'E',
    'nterm': ['E', 'T', 'F'],
    'empty': EMPTY,
    'rules': [
        {'left': 'E', 'right': ['E', '+', 'T'], 'action': lambda t: t[0] + t[2]},
        {'left': 'E', 'right': ['T'], 'action': lambda t: t[0]},
        {'left': 'T', 'right': ['T', '*', 'F'], 'action': lambda t: t[0] * t[2]},
        {'left': 'T', 'right': ['F'], 'action': lambda t: t[0]},
        {'left': 'F', 'right': ['(', 'E', ')'], 'action': lambda t: t[1]},
        {'left': 'F', 'right': ['0'], 'action': lambda t: 0},
        {'left': 'F', 'right': ['1'], 'action': lambda t: 1},
        {'left': 'F', 'right': ['2'], 'action': lambda t: 2},
        {'left': 'F', 'right': ['3'], 'action': lambda t: 3},
        {'left': 'F', 'right': ['4'], 'action': lambda t: 4},
        {'left': 'F', 'right': ['5'], 'action': lambda t: 5},
        {'left': 'F', 'right': ['6'], 'action': lambda t: 6},
        {'left': 'F', 'right': ['7'], 'action': lambda t: 7},
        {'left': 'F', 'right': ['8'], 'action': lambda t: 8},
        {'left': 'F', 'right': ['9'], 'action': lambda t: 9},
    ],
    'word': ['2', '+', '3', '*', '4'],
}


def construire_grammaire_yoda():
    g = deepcopy(FRENCH_GRAMMAR)
    g['name'] = 'Option 1 - Traduction style Yoda'
    g['rules'] = [
        {'left': 'TOUT', 'right': ['PHRASE'], 'action': lambda t: t[0]},
        {'left': 'PHRASE', 'right': ['SUJET', 'VERBE', 'COMPLEMENT'], 'action': lambda t: t[2] + ' ' + t[0] + ' ' + t[1]},
        {'left': 'PHRASE', 'right': ['SUJET', 'VERBE', 'SUB', 'PHRASE'], 'action': lambda t: t[2] + ' ' + t[3] + ' ' + t[0] + ' ' + t[1]},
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
    ]
    g['word'] = ['Billal', 'pense', 'que', 'Meriam', 'analyse', 'la', 'grammaire']
    g['simple_word'] = SECOND_FRENCH_WORD
    return g


YODA_GRAMMAR = construire_grammaire_yoda()
