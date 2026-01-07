import random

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
        

