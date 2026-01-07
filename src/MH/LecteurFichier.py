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

