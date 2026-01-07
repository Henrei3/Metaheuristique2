from pyscipopt import Model, quicksum
import sys
import itertools


'''

Ce fichier correspond au calcul en mode PNLE du problème de combattants

On va définir donc les variables suivantes:
Une matrice X qui définit si le combatant i sera en combat avec le hôte j
Une matrice A qui définit les gains ou pertes que le combattant i aura s'il combat l'hôte j
( cas gain, perte, égalité )
Il n'est pas nécessaire de désigner une matrice pour chaque host combattu puisqu'on peut
calculer cela à partir du nombre de combats total - le nombre de hosts. 
En vue de notre contrainte qui dit qu'un hôte peut être combattu une seule fois.

Pour l'ajout d'un capitaine on devra faire les changements suivants:

Ajout d'une matrice X_cap qui calculera le résutat des combats dans le cas ou les combattants
sont capitain.
Ajout d'une liste Y qui permettre de definir le capitaine choisi
Ajout d'une matrice Z qui devra definir si le combattant i est capitaine et
combat l'hote j.

Pour l'ajout de Joker tenant compte de capitaine on devra ajouter deux fois
le calcul du score puis ajouter la différence dans le cas ou le capitaine soit Joker
Pour ceci on ajoute:
U la matrice qui definit si le combattant i est Joker
K la matrice utilisée pour la fonction objective, definit si le joker du combattant i est utilisé 
dans le combat avec j.
W matrice critique pour la prise en compte de capitaine; elle sera utile pour
le calcul de la différence dans le cas ou un joker est capitaine aussi.

'''


if( len(sys.argv) != 2 ): 
    print( "Usage: filename" )
    sys.exit(1)


filename = sys.argv[1]


# Constantes pour h
ID, COMPETENCE, WIN_POINTS, LOSS_POINTS, ENERGY_COST = range(5)

c = []
h = []

    # 1.  Retrait données fichier

with open(f"../{filename}" , 'r') as file:
    lignes = [ ligne.strip() for ligne in file if not ligne.startswith('#') and len(ligne.split()) > 0]

#Nombre de combatants
C = int(lignes[0])
# Nombre d'hôtes
H = int(lignes[1])
# Budget energetique
B = int(lignes[2])
# Penalité déduite des gains pour chaque hôte pas combattu
P = int(lignes[3])

lignes = lignes[4:]

for ligne in lignes:
    toks = ligne.split()
    if len(toks) == 2:
        c.append([int(toks[0]), int(toks[1])])
    elif len(toks) == 5: 
        h.append( [ int(toks[0]), int(toks[1]), int(toks[2]), int(toks[3]), int(toks[4]) ] )

# I represente les combattants
I = range(C)
# J represente les hôtes
J = range(H)

M = Model()

    # 2. Ajout des variables

X = {} # Combattant i combat hôte j
Y = {} # Combattant i est capitaine
Z = {} # Combattant i est capitaine et combat le hôte j
U = {} # Combattant i est Joker
K = {} # Combattant i est Joker et combat le hôte j
W = {} # Combattant i est Joker et Capitaine et combat le hôte j
A = [[0 for _ in range(H)] for _ in range(C)] # Résultat du combats
A_cap = [[0 for _ in range(H)] for _ in range(C)] # Résultats du combat si capitaine

# Y (capitaine) 
# J : Joker
for i in I: 
    Y[i] = M.addVar(f"y{i}", vtype='B')
    U[i] = M.addVar(f"j{i}", vtype='B')

# K : joker combat j
# W : joker et capitaine combat j
# matrice X
# matrice Z
for i,j in itertools.product(I,J): 
    K[i,j] = M.addVar(f"k{i}{j}", vtype='B')
    W[i,j] = M.addVar(f"w{i}{j}", vtype='B')
    X[i,j] = M.addVar( f"x{i}{j}" ,vtype='B' )
    Z[i,j] = M.addVar(f"z{i}{j}", vtype='B')

# matrice A
for num_combat, num_hote in itertools.product(I,J): 
    if c[num_combat][1] > h[num_hote][COMPETENCE]: A[num_combat][num_hote] = h[num_hote][WIN_POINTS]
    elif c[num_combat][1] == h[num_hote][COMPETENCE]: A[num_combat][num_hote] = 0
    else: A[num_combat][num_hote] = -h[num_hote][LOSS_POINTS]
# matrice A_cap
for num_combat, num_hote in itertools.product(I,J):
    if c[num_combat][1]+5 > h[num_hote][COMPETENCE]: A_cap[num_combat][num_hote] = h[num_hote][WIN_POINTS]
    elif c[num_combat][1]+5 == h[num_hote][COMPETENCE]: A_cap[num_combat][num_hote] = 0
    else: A_cap[num_combat][num_hote] = -h[num_hote][LOSS_POINTS]

    # 3. Ajout des contraintes

# Chaque combattant peut engager deux ou moins combats et uniquement un combat si capitaine
for i in I: M.addCons( sum( X[i,j] for j in J ) <= 2 - Y[i] )

# Un hôte peut être combattu une seule fois
for j in J: M.addCons( sum( X[i,j] for i in I ) <= 1 )

# La somme du cout d'energie des combats ne peut pas exceder B
M.addCons( sum( sum(X[i,j] for i in I) * h[j][ENERGY_COST] for j in J ) <= B )

    # Contraintes capitaine

# On peut avoir maximum un capitaine par équipe
M.addCons( sum(Y[i] for i in I) <= 1 )

# Matrice intermediaire permettant de réaliser la fonction objectif
for i,j in itertools.product(I,J):
    M.addCons(Z[i,j] <= X[i,j])
    M.addCons(Z[i,j] <= Y[i])

    # Contraintes Joker

# Une carte Joker peut être attribuée à l'un des combattants
M.addCons( sum( U[i] for i in I ) <= 1 )

# il peut l'utiliser pour un ou plusieurs de ces combats
for i in I: M.addCons( sum( K[i,j] for j in J ) <= 2 - Y[i] )
for i in I: M.addCons(sum(W[i,j] for j in J ) <= 2 - Y[i])

    # contraintes pour K et W
for i,j in itertools.product(I,J): 
    M.addCons( K[i,j] <= X[i,j] )
    M.addCons( K[i,j] <= U[i] )
    
    M.addCons( W[i,j] <= Z[i,j])
    M.addCons( W[i,j] <= U[i])


# Fonction objective

score_brut = sum(
    X[i,j] * A[i][j] for i,j in itertools.product(I,J)) + sum ( 
    Z[i,j] * (A_cap[i][j] - A[i][j]) for i,j in itertools.product(I,J)) + sum( 
    K[i,j] * A[i][j] for i,j in itertools.product(I,J) ) + sum( 
    W[i,j] * (A_cap[i][j] - A[i][j]) for i,j in itertools.product(I,J))

nb_combats = sum( X[i,j] for i,j in itertools.product(I,J))
penalites = (H - nb_combats )*P

M.setObjective( score_brut - penalites , "maximize" )

# Lancement du solveur
print("-----------Exécution du solveur--------")
M.optimize()
print("-----------Exécution terminée--------")

# Si pas de solution optimale trouvée : on quitte l'interpréteur Python avec quit()
if M.getStatus() != 'optimal': print('Pas de solution ?!',quit())
# Lorsqu'il y a une solution optimale : on affiche les valeurs des x[i,j], A[i,j] et la valeur de l'objectif
print("\nSolution optimale trouvée :")

print("\nValeur Solution Optimale =", M.getObjVal())

for i,j in itertools.product(I,J) : 
    if M.getVal(X[i,j]) > 0: print((i+1,j+1),sep="",end=" ")
print()
for i in I: 
    if(M.getVal(Y[i]) == 1): print(Y[i], sep="", end=" ")
for i in I: 
    if(M.getVal(U[i]) == 1): print(U[i], sep="", end=" ")

