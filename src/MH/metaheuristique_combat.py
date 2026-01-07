'''
Docstring pour MH.metaheuristique_combat

Ce fichier correspond au fichier main de l'ensemble de fichiers qui permettront de
réaliser un calcul approché d'une solution en aide d'une métaheuristique.

L'approche que nous prendrons est la création des fonctions suivantes: 

Une solution initiale en utilisant l'aléatoire

Un fonction qui calcul la valeur de la solution

Une fonction qui renvoie le meilleur voisin
    Pour cela on devra definir une approche au calcul des voisins

Ces trois fonctions seront utilisées pour le calcul de notre metaheuristique. 
Que ça soit la méthode Steepest Hill Climbing ou Liste Taboo
    
'''
import time
from TournoiCombats import TournoiCombats
from LecteurFichier import LecteurFichier


class Main:
    "Cette classe contient la logique des metaheuristiques implementées"

    def __init__(self, filename : str):
        lecteur = LecteurFichier()
        lecteur.lire_fichier(filename)
        self.instance = TournoiCombats(lecteur.c, lecteur.h, lecteur.C, lecteur.H, lecteur.B, lecteur.P)

    def steepest_hill_climbing(self, max_depl : int, s : list, cout_s : int  ):
        nb_depl = 0
        STOP = False
        while nb_depl != max_depl and not STOP:
            valeur = self.instance.meilleur_voisin(s, cout_s)
            if valeur == None: continue
            s_prime, cout_s_prime = valeur
            if self.instance.valeur_solution(s_prime) > self.instance.valeur_solution(s):
                s = s_prime
                cout_s = cout_s_prime
            else: STOP = True
            nb_depl+=1
        return s
    
    def steepest_hill_climbing_restart(self, MAX_depl : int, MAX_essais : int ):
        meilleur_solution, cout = self.instance.solution_initiale()
        s = meilleur_solution.copy()
        for _ in range(MAX_essais):
            s_prime = self.steepest_hill_climbing( MAX_depl, s, cout )
            if self.instance.valeur_solution(s_prime) > self.instance.valeur_solution(meilleur_solution):
                meilleur_solution = s_prime
            s, cout = self.instance.solution_initiale()

        return meilleur_solution

    def steepest_hill_climbing_with_taboo_list():
        pass
    def taboo_list():
        pass

filenames = ["tournament_6.txt", "tournament_20.txt", "tournament_100.txt"]

m = Main(filenames[1])
s, cout = m.instance.solution_initiale()
start = time.time()
new_s = m.steepest_hill_climbing_restart(1000, 10)
print(m.instance.valeur_solution(new_s))
print(new_s, f"\ncaptain: {m.instance.captain}, joker: {m.instance.joker}")
print(f"{time.time()-start}s")