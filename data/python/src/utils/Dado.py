from random import randint, uniform

class Dado:

    def tirar(desde, hasta) -> int:
        '''Retorna un entero en el rango [desde;hasta].'''
        return randint(abs(desde), abs(hasta))
    

    def tirar_float(desde: float, hasta: float) -> float:
        '''Retorna un float en el rango [desde;hasta].'''
        return uniform(desde, hasta)
        