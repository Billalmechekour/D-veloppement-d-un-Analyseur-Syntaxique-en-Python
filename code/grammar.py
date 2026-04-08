EMPTY = '\u03b5'

# Grammaires du sujet

ARITHMETIC_GRAMMAR = {
    'name': 'Grammaire arithmétique (SLR mais pas LR(0))',
    'axiom': 'E',
    'nterm': ['E', 'T', 'F'],
    'empty': EMPTY,
    'rules': [
        {'left': 'E', 'right': ['E', '+', 'T']},
        {'left': 'E', 'right': ['T']},
        {'left': 'T', 'right': ['T', '*', 'F']},
        {'left': 'T', 'right': ['F']},
        {'left': 'F', 'right': ['(', 'E', ')']},
        {'left': 'F', 'right': ['0']},
        {'left': 'F', 'right': ['1']},
        {'left': 'F', 'right': ['2']},
        {'left': 'F', 'right': ['3']},
        {'left': 'F', 'right': ['4']},
        {'left': 'F', 'right': ['5']},
        {'left': 'F', 'right': ['6']},
        {'left': 'F', 'right': ['7']},
        {'left': 'F', 'right': ['8']},
        {'left': 'F', 'right': ['9']},
    ],
    'word': ['2', '+', '(', '3', '+', '1', ')'],
}

LR0_EXAMPLE = {
    'name': 'Exemple LR(0)',
    'axiom': 'S',
    'nterm': ['S', 'A'],
    'empty': EMPTY,
    'rules': [
        {'left': 'S', 'right': ['A', 'A']},
        {'left': 'A', 'right': ['a', 'A']},
        {'left': 'A', 'right': ['b']},
    ],
    'word': ['a', 'a', 'b', 'b'],
}

LALR_NOT_SLR_EXAMPLE = {
    'name': 'Exemple du sujet : a e c',
    'axiom': 'S',
    'nterm': ['S', 'E', 'F'],
    'empty': EMPTY,
    'rules': [
        {'left': 'S', 'right': ['a', 'E', 'c']},
        {'left': 'S', 'right': ['a', 'F', 'd']},
        {'left': 'S', 'right': ['b', 'F', 'c']},
        {'left': 'S', 'right': ['b', 'E', 'd']},
        {'left': 'E', 'right': ['e']},
        {'left': 'F', 'right': ['e']},
    ],
    'word': ['a', 'e', 'c'],
}

CLR_NOT_LALR_EXAMPLE = {
    'name': 'Exemple CLR mais pas LALR',
    'axiom': 'S',
    'nterm': ['S', 'A', 'B', 'C', 'D', 'E'],
    'empty': EMPTY,
    'rules': [
        {'left': 'S', 'right': ['a', 'A']},
        {'left': 'S', 'right': ['b', 'B']},
        {'left': 'A', 'right': ['C', 'a']},
        {'left': 'A', 'right': ['D', 'b']},
        {'left': 'B', 'right': ['C', 'b']},
        {'left': 'B', 'right': ['D', 'a']},
        {'left': 'C', 'right': ['E']},
        {'left': 'D', 'right': ['E']},
        {'left': 'E', 'right': [EMPTY]},
    ],
    'word': ['a', 'b'],
}

LR2_NOT_LR1_EXAMPLE = {
    'name': 'Option 2 - Exemple LR(2) mais pas LR(1)',
    'axiom': 'S',
    'nterm': ['S', 'A', 'B'],
    'empty': EMPTY,
    'rules': [
        {'left': 'S', 'right': ['a', 'A', 'a', 'a']},
        {'left': 'S', 'right': ['a', 'B', 'a', 'b']},
        {'left': 'A', 'right': ['c']},
        {'left': 'B', 'right': ['c']},
    ],
    'word': ['a', 'c', 'a', 'a'],
    'alt_word': ['a', 'c', 'a', 'b'],
}

ALL_TEST_GRAMMARS = [ARITHMETIC_GRAMMAR, LR0_EXAMPLE, LALR_NOT_SLR_EXAMPLE, CLR_NOT_LALR_EXAMPLE]

LL1_BLOCK_GRAMMAR = {
    'name': 'Exemple LL(1) - bloc avec if/while',
    'axiom': 'BLOC',
    'nterm': ['BLOC', 'STMTS', 'STMT'],
    'empty': EMPTY,
    'rules': [
        {'left': 'BLOC', 'right': ['{', 'STMTS', '}']},
        {'left': 'STMTS', 'right': [EMPTY]},
        {'left': 'STMTS', 'right': ['STMT', 'STMTS']},
        {'left': 'STMT', 'right': ['id', '=', 'exp', ';']},
        {'left': 'STMT', 'right': ['if', '(', 'exp', ')', 'BLOC']},
        {'left': 'STMT', 'right': ['while', '(', 'exp', ')', 'BLOC']},
    ],
    'word': ['{', 'if', '(', 'exp', ')', '{', 'id', '=', 'exp', ';', '}', '}'],
}

NOT_LL1_GRAMMAR = {
    'name': 'Exemple non LL(1) - récursivité gauche',
    'axiom': 'X',
    'nterm': ['X'],
    'empty': EMPTY,
    'rules': [
        {'left': 'X', 'right': ['X', 'a']},
        {'left': 'X', 'right': ['b']},
    ],
    'word': ['b', 'a', 'a'],
}

LL_NOT_LALR_EXAMPLE = {
    'name': 'LL mais pas LALR (exemple du prof)',
    'axiom': 'S',
    'nterm': ['S', 'A', 'B', 'C', 'D', 'E'],
    'empty': EMPTY,
    'rules': [
        {'left': 'S', 'right': ['a', 'A']},
        {'left': 'S', 'right': ['b', 'B']},
        {'left': 'A', 'right': ['C', 'a']},
        {'left': 'A', 'right': ['D', 'b']},
        {'left': 'B', 'right': ['C', 'b']},
        {'left': 'B', 'right': ['D', 'a']},
        {'left': 'C', 'right': ['E']},
        {'left': 'D', 'right': ['E']},
        {'left': 'E', 'right': [EMPTY]},
    ],
    'word': ['a', 'a'],
}

ALL_LL_GRAMMARS = [LL1_BLOCK_GRAMMAR, NOT_LL1_GRAMMAR, LL_NOT_LALR_EXAMPLE]
