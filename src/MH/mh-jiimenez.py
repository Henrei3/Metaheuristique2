from __future__ import annotations
import random
import itertools
import sys
import time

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

class LecteurFichier:
    "Cette classe permet la lecture des fichiers contenant les différents données pour chaque"
    "different type de tournament"

    c = []
    h = []
    C: int
    H: int
    B: int
    P: int

    def lire_fichier(self, filename):
        with open(f"../../{filename}" , 'r') as file:
            lignes = [ ligne.strip() for ligne in file if not ligne.startswith('#') and len(ligne.split()) > 0]

        #Nombre de combatants
        self.C = int(lignes[0])
        # Nombre d'hôtes
        self.H = int(lignes[1])
        # Budget energetique
        self.B = int(lignes[2])
        # Penalité déduite des gains pour chaque hôte pas combattu
        self.P = int(lignes[3])

        lignes = lignes[4:]
        for ligne in lignes:
            toks = ligne.split()
            if len(toks) == 2:
                self.c.append([int(toks[0]), int(toks[1])])
            elif len(toks) == 5: 
                self.h.append( [ int(toks[0]), int(toks[1]), int(toks[2]), int(toks[3]), int(toks[4]) ] )



class CombattantIterator:
    "Classe Permettant d'iterer une liste de combattants"

    def __init__(self, combattants:list):
        self.cbts = combattants
        self.height = len(combattants)
        self.width = len(combattants[0])

    def __iter__(self):
        return self
    def __next__(self):
        next_value = None
        counter = 0
        while next_value == None:
            if counter == 100: raise StopIteration
            x = random.randrange(0, self.height-1)
            y = random.randrange(0, self.width-1)
            next_value = self.cbts[x][y]
            counter+=1
        self.cbts[x][y] = None
        return next_value
        

class TournoiCombats:
    
    """
    Class Tournoi de Combats: Cette classe contient les 3 méthodes permettant de
    réaliser le calcul des métaheuristiques.
    
    Attributes:
        _c (liste): Liste de Combattants
        _h (liste): liste de hôtes
        _C (int): Nombre de Combattants
        _H (int): Nombre de Hôtes
        _B (int): Budget Energetique
        _P (int): Valeur de la Pénalité
    """
    _c = []
    # Constantes pour h
    ID, COMPETENCE, WIN_POINTS, LOSS_POINTS, ENERGY_COST = range(5)
    _h = []
    _C: int
    _H: int
    _B: int
    _P: int
    _A: list
    captain:int
    joker:int

    def _compute_battle_results(self) -> list:
        "Cette methode calcule la valeur de la matrice A qui stocke le resultat"
        "de tout combat dans le tournoi"
        for num_combat, num_hote in itertools.product(range(self._C), range(self._H)): 
            if self._c[num_combat][1] > self._h[num_hote][self.COMPETENCE]: 
                self._A[num_combat][num_hote] = self._h[num_hote][self.WIN_POINTS]
            elif self._c[num_combat][1] == self._h[num_hote][self.COMPETENCE]: self._A[num_combat][num_hote] = 0
            else: self._A[num_combat][num_hote] = -self._h[num_hote][self.LOSS_POINTS]

    def _add_captain( self, prob_captain : int):
        "Cette méthode à une proba prob_captain de selectioner un capitaine pour le tournoi"
        "sinon elle ne fait rien"
        " :param prob_captain: Probabilité d'avoir un capitaine, float entre 0 et 1"
        self.captain = -1
        if(random.random() > prob_captain): return None
        random_captain = random.randrange(0, self._C-1)
        self.captain = random_captain
        for num_hote in range(self._H):
            if self._c[random_captain][1]+5 > self._h[num_hote][self.COMPETENCE]: 
                self._A[random_captain][num_hote] = self._h[num_hote][self.WIN_POINTS]
            elif self._c[random_captain][1]+5 == self._h[num_hote][self.COMPETENCE]: self._A[random_captain][num_hote] = 0
            else: self._A[random_captain][num_hote] = -self._h[num_hote][self.LOSS_POINTS]
        return None

    def _add_joker( self, prob_joker : float ):
        "Cette méthode à une proba prob_joker d'ajouter un joker au tournoi"
        "sinon elle ne fait rien"
        " :param prob_joker: Probabilité d'avoir un joker, float entre 0 et 1"
        self.joker = -1
        if(random.random() > prob_joker): return None
        random_joker = random.randrange(0, self._C-1)
        self.joker = random_joker
        for num_hote in range(self._H):
            self._A[random_joker][num_hote] *= 2
        return None
    
    def __init__(self, c, h, C, H, B, P, prob_captain = 0.5, prob_joker = 0.5):
        assert 0.0 <= prob_captain <= 1.0 and 0.0 <= prob_joker <= 1.0
        self._c = c
        self._h = h
        self._C = C
        self._H = H
        self._B = B
        self._P = P
        self._A = A = [[0 for _ in range(H)] for _ in range(C)]
        self._compute_battle_results()
        self._add_captain(prob_captain)
        self._add_joker(prob_joker)
    
    def _get_all_couples(self) -> list:
        "Cette méthode permet de lister toutes les different combats possibles"
        "dans un tournoi"
        all_couples = [[0 for _ in range(self._H)] for _ in range(self._C)]
        for i in range(self._C):
            for j in range(self._H):
                all_couples[i][j] = (i+1,j+1)
        return all_couples

    def solution_initiale(self) -> tuple:
        "algorithme greedy qui énumère les paires (i,j) possibles et ajoute les combats"
        "correspondants lorsque ça ne fait pas dépasser le budget énergétique ni les contraintes "
        "sur les nombres de combats maximaux."
        all_couples = sum(self._get_all_couples(),[])
        random.shuffle(all_couples)
        solution = []
        cmbt_aparition_counter = [0 for i in range(self._C)]
        hote_apparition_counter = [0 for j in range(self._H)]
        cost, counter = 0, 0
        while cost <= self._B and counter < len(all_couples):
            combattant, hote = all_couples[counter]
            if(self._h[hote-1][self.ENERGY_COST] + cost > self._B): break
            if( cmbt_aparition_counter[combattant-1] <= 1 and hote_apparition_counter[hote-1] == 0):
                solution.append(all_couples[counter])
                cmbt_aparition_counter[combattant-1] += 1
                hote_apparition_counter[hote-1] +=1
                cost += self._h[hote-1][self.ENERGY_COST]
            counter+=1
        return (solution, cost)

    def valeur_solution( self, solution : list ) -> int :
        valeur_solution = 0
        for combattant, hote in solution:
            valeur_solution += self._A[combattant-1][hote-1]
        return valeur_solution

    def _get_voisins_approche_echange( self, solution:list , cost:int) -> list:
        "Pour le voisinage d'une solution S on pourra"
        "échanger des combats de la solution courante de manière aléatoire"
        combats_not_in_sol = self._get_all_couples()

        cmbtn_apparition_counter = [0 for i in range(self._C)]
        hote_apparition_counter = [0 for j in range(self._H)]
        for combattant, hote in solution:
            cmbtn_apparition_counter[combattant-1] += 1
            hote_apparition_counter[hote-1] += 1
            combats_not_in_sol[combattant-1][hote-1] = None

        voisins = []
        for index, valeur in enumerate(solution):
            combattant, hote = valeur
            tmp_cost = cost - self._h[hote-1][self.ENERGY_COST]
            voisin = solution.copy()
            cmbtn_apparition_counter[combattant-1]-=1
            hote_apparition_counter[hote-1]-=1
            del voisin[index]
            for combtn_a_echanger, hote_a_echanger in CombattantIterator(combats_not_in_sol):
                if tmp_cost + self._h[combtn_a_echanger][self.ENERGY_COST] <= self._B and cmbtn_apparition_counter[combtn_a_echanger-1] <= 1 and hote_apparition_counter[hote_a_echanger-1] == 0: 
                    voisin.append( (combtn_a_echanger,hote_a_echanger) )
                    voisins.append((voisin, tmp_cost + self._h[combtn_a_echanger][self.ENERGY_COST]))
                    break
        return voisins

    def _get_voisins_approche_supprime_ajoute(self, solution:list, cost:int) -> list:
        "Pour le voisinage d'une solution S on pourra"
        "tester des plusieurs opérateurs, par exemple qui ajoutent,"
        "suppriment des combats en fonction de leur ratio budget/gain"
        pass
    

    def meilleur_voisin( self, solution : list, cost : int ) -> tuple :
        voisins = self._get_voisins_approche_echange(solution, cost)
        voisins_apres = []
        meilleur_voisin = None
        valeur_meilleur_voisin = -(sys.maxsize*2) - 1
        cout_meilleur_voisin = 0
        compteur_solutions = {}
        for voisin, cout in voisins:
            valeur_voisin = self.valeur_solution(voisin)
            voisins_apres.append( (voisin, (valeur_voisin, cout)) )
            if valeur_voisin in compteur_solutions: compteur_solutions[valeur_voisin] += 1
            else: compteur_solutions[valeur_voisin] = 1

            if valeur_voisin > valeur_meilleur_voisin:
                meilleur_voisin = voisin
                valeur_meilleur_voisin = valeur_voisin
                cout_meilleur_voisin = cout
        if not compteur_solutions: return None
        if(compteur_solutions[valeur_meilleur_voisin] == 1):
            return (meilleur_voisin, cout_meilleur_voisin)
        
        meilleurs_voisins = []
        for voisin, valeur in voisins_apres:
            valeur_voisin, cout_voisin = valeur
            if valeur_voisin == valeur_meilleur_voisin:
                meilleurs_voisins.append((voisin, cout_voisin))
        meilleur_voisin, cout = random.choice(meilleurs_voisins)
        return (meilleur_voisin, cout)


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