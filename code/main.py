import os

from clr import construire_parseur_clr
from grammar import ALL_LL_GRAMMARS, ALL_TEST_GRAMMARS, LR2_NOT_LR1_EXAMPLE
from lalr import construire_parseur_lalr
from ll1 import construire_parseur_ll1, parser_mot_ll1
from lr0 import construire_parseur_lr0
from lrk import construire_parseur_lrk, parser_mot_lrk
from mini_grammaire import FRENCH_GRAMMAR, SECOND_FRENCH_WORD
from option1 import CALCULATOR_GRAMMAR, YODA_GRAMMAR
from outils import arbre_vers_dot, chemin_outputs, copie_grammaire, description_conflits, ecrire_dot, evaluer, parser_mot, preparer_grammaire, texte_etat
from slr import construire_parseur_slr

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = chemin_outputs(BASE_DIR)


def afficher_resultat_parseur(nom, table, resultat):
    etat = 'OK' if table.est_valide() else 'CONFLITS'
    texte = 'mot accepté' if resultat.accepte else 'mot rejeté'
    print('- ' + nom.ljust(5) + ' : ' + etat.ljust(9) + ' | ' + texte)
    if len(table.conflits) != 0:
        print('  conflits : ' + description_conflits(table.conflits))


def tester_grammaire(g):
    simple = preparer_grammaire(g['axiom'], g['nterm'], g['empty'], g['rules'])
    simple['name'] = g.get('name', '')
    simple['word'] = g.get('word', [])
    g = simple
    mot = g['word']
    print('\n=== ' + g['name'] + ' ===')
    print('Mot de test : ' + ' '.join(mot))
    for nom, fonction in [('LR(0)', construire_parseur_lr0), ('SLR', construire_parseur_slr), ('CLR', construire_parseur_clr), ('LALR', construire_parseur_lalr)]:
        table = fonction(g)
        resultat = parser_mot(g, table, mot)
        afficher_resultat_parseur(nom, table, resultat)


def exporter_automate(g, construire, nom_parseur, base_nom):
    table = construire(g)
    lignes = ['digraph Automaton {', '  rankdir=LR;', '  node [shape=box];']
    i = 0
    for etat in table.etats:
        etiquette = texte_etat(etat).replace('"', '\\"')
        lignes.append('  s' + str(i) + ' [label="I' + str(i) + '\\n' + etiquette + '"];')
        i += 1
    for cle, dst in table.transitions.items():
        src, symbole = cle
        lignes.append('  s' + str(src) + ' -> s' + str(dst) + ' [label="' + str(symbole).replace('"', '\\"') + '"];')
    lignes.append('}')
    ecrire_dot('\n'.join(lignes), os.path.join(OUTPUT_DIR, base_nom + '_' + nom_parseur.lower()))


def demo_ll1():
    print('\n=== Partie complémentaire - Parseur LL(1) ===')
    for source in ALL_LL_GRAMMARS:
        g = preparer_grammaire(source['axiom'], source['nterm'], source['empty'], source['rules'])
        mot = source['word']
        table = construire_parseur_ll1(g)
        resultat = parser_mot_ll1(g, table, mot)
        print('\n=== ' + source['name'] + ' ===')
        print('Mot de test : ' + ' '.join(mot))
        etat = 'OK' if table.est_valide() else 'CONFLITS'
        texte = 'mot accepté' if resultat.accepte else 'mot rejeté'
        print('- LL(1) : ' + etat.ljust(9) + ' | ' + texte)
        if len(table.conflits) != 0:
            print('  conflits : ' + description_conflits(table.conflits))
        if resultat.accepte and resultat.arbre is not None:
            print('Reconstruction : ' + ' '.join(mot))
            ecrire_dot(arbre_vers_dot(resultat.arbre), os.path.join(OUTPUT_DIR, 'll1_' + source['axiom'].lower()))
        if source['name'] == 'LL mais pas LALR (exemple du prof)':
            table_lalr = construire_parseur_lalr(g)
            resultat_lalr = parser_mot(g, table_lalr, mot)
            etat_lalr = 'OK' if table_lalr.est_valide() else 'CONFLITS'
            texte_lalr = 'mot accepté' if resultat_lalr.accepte else 'mot rejeté'
            print('- LALR  : ' + etat_lalr.ljust(9) + ' | ' + texte_lalr)
            if len(table_lalr.conflits) != 0:
                print('  conflits : ' + description_conflits(table_lalr.conflits))


def demo_francais():
    g = preparer_grammaire(FRENCH_GRAMMAR['axiom'], FRENCH_GRAMMAR['nterm'], FRENCH_GRAMMAR['empty'], FRENCH_GRAMMAR['rules'])
    table = construire_parseur_clr(g)
    for nom, phrase in [('phrase_complexe', FRENCH_GRAMMAR['word']), ('phrase_simple', SECOND_FRENCH_WORD)]:
        print('\n=== Partie 2 - Français (' + nom + ') ===')
        print('Phrase : ' + ' '.join(phrase))
        resultat = parser_mot(g, table, phrase)
        print('Acceptée par CLR : ' + ('oui' if resultat.accepte else 'non'))
        if resultat.accepte and resultat.arbre is not None:
            print('Reconstruction : ' + str(evaluer(resultat.arbre, g)))
            ecrire_dot(arbre_vers_dot(resultat.arbre), os.path.join(OUTPUT_DIR, nom))


def demo_option1():
    gcalc = preparer_grammaire(CALCULATOR_GRAMMAR['axiom'], CALCULATOR_GRAMMAR['nterm'], CALCULATOR_GRAMMAR['empty'], CALCULATOR_GRAMMAR['rules'])
    table_calc = construire_parseur_clr(gcalc)
    resultat_calc = parser_mot(gcalc, table_calc, CALCULATOR_GRAMMAR['word'])
    print('\n=== Option 1 - Calculatrice ===')
    print('Expression : ' + ' '.join(CALCULATOR_GRAMMAR['word']))
    print('Valeur calculée : ' + str(evaluer(resultat_calc.arbre, gcalc)) if resultat_calc.accepte else 'Expression rejetée')
    gyoda = preparer_grammaire(YODA_GRAMMAR['axiom'], YODA_GRAMMAR['nterm'], YODA_GRAMMAR['empty'], YODA_GRAMMAR['rules'])
    table_yoda = construire_parseur_clr(gyoda)
    resultat_yoda = parser_mot(gyoda, table_yoda, YODA_GRAMMAR['word'])
    print('\n=== Option 1 - Traduction style Yoda ===')
    print('Phrase : ' + ' '.join(YODA_GRAMMAR['word']))
    print('Traduction : ' + str(evaluer(resultat_yoda.arbre, gyoda)) if resultat_yoda.accepte else 'Phrase rejetée')


def demo_option2():
    g = preparer_grammaire(LR2_NOT_LR1_EXAMPLE['axiom'], LR2_NOT_LR1_EXAMPLE['nterm'], LR2_NOT_LR1_EXAMPLE['empty'], LR2_NOT_LR1_EXAMPLE['rules'])
    mot1 = LR2_NOT_LR1_EXAMPLE['word']
    mot2 = LR2_NOT_LR1_EXAMPLE['alt_word']
    print('\n=== Option 2 - LR(k) ===')
    for k in [1, 2]:
        table = construire_parseur_lrk(g, k)
        resultat = parser_mot_lrk(g, table, mot1, k)
        etat = 'OK' if table.est_valide() else 'CONFLITS'
        texte = 'mot accepté' if resultat.accepte else 'mot rejeté'
        print('LR(' + str(k) + ') sur ' + ' '.join(mot1) + ' : ' + etat + ' | ' + texte)
        if len(table.conflits) != 0:
            print('  conflits : ' + description_conflits(table.conflits))
    table2 = construire_parseur_lrk(g, 2)
    resultat2 = parser_mot_lrk(g, table2, mot2, 2)
    print('LR(2) sur ' + ' '.join(mot2) + ' : ' + ('accepté' if resultat2.accepte else 'rejeté'))
    lignes = ['digraph Automaton {', '  rankdir=LR;', '  node [shape=box];']
    i = 0
    for etat in table2.etats:
        etiquette = texte_etat(etat).replace('"', '\\"')
        lignes.append('  s' + str(i) + ' [label="I' + str(i) + '\\n' + etiquette + '"];')
        i += 1
    for cle, dst in table2.transitions.items():
        src, symbole = cle
        lignes.append('  s' + str(src) + ' -> s' + str(dst) + ' [label="' + str(symbole).replace('"', '\\"') + '"];')
    lignes.append('}')
    ecrire_dot('\n'.join(lignes), os.path.join(OUTPUT_DIR, 'option2_lr2'))


def main():
    print('=== Partie 1 - Parseurs LR ===')
    for g in ALL_TEST_GRAMMARS:
        tester_grammaire(copie_grammaire(g))
    g1 = preparer_grammaire(ALL_TEST_GRAMMARS[0]['axiom'], ALL_TEST_GRAMMARS[0]['nterm'], ALL_TEST_GRAMMARS[0]['empty'], ALL_TEST_GRAMMARS[0]['rules'])
    exporter_automate(g1, construire_parseur_slr, 'SLR', 'arithmetique')
    gf = preparer_grammaire(FRENCH_GRAMMAR['axiom'], FRENCH_GRAMMAR['nterm'], FRENCH_GRAMMAR['empty'], FRENCH_GRAMMAR['rules'])
    exporter_automate(gf, construire_parseur_clr, 'CLR', 'francais')
    demo_ll1()
    demo_francais()
    demo_option1()
    demo_option2()
    print('\nFichiers générés dans : ' + OUTPUT_DIR)


if __name__ == '__main__':
    main()
