from time import time 

class LRUObject:
    '''
    Clase contenedora para objetos almacenados en caché con lógica de control de uso.

    Esta clase envuelve un objeto cualquiera (como una instancia de Cuenta o Personaje)
    y le agrega metadatos útiles para implementar políticas de eliminación como 
    Least Recently Used (LRU).

    Dada la naturaleza del proyecto no hace falta tener un estado de "bloqueo".
    Esto es porque cada proceso que ocurre no es realizado mientras existen otros procesos.
    '''
    def __init__(self, obj):
        self.obj = obj
        self.ultimo_acceso = time()
        self.contador_de_acceso = 0

    def touch(self):
        '''Actualiza el contador de acceso y actualiza el tiempo de último acceso.'''
        self.ultimo_acceso = time()
        self.contador_de_acceso += 1

    def get_obj(self):
        return self.obj

