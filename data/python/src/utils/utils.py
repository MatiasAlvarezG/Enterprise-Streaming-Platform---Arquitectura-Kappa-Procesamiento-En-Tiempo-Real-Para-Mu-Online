import string
from re import match
from random import choice
from .ErrorTypes import * 

def generar_caracteres_aleatorios(longitud=6):
    '''
    Retorna una cantidad de caracteres aleatorios establecidas por la longitud pasada por parámetro. 
    Contendrá dígitos y caracteres ASCII.
    '''
    if not isinstance(longitud, int) or longitud < 6:
        longitud = 6
    caracteres = string.ascii_letters + string.digits
    return ''.join(choice(caracteres) for _ in range(longitud))


def verificar_uuid(uuid_str:str, throw_exc=True) -> bool:
    '''
    Método para validar el formato de un UUID.
    El parámetro throw_exc (True) permite establecer que se lance una excepción InvalidIdError en caso de ID inválida.
    '''
    if not isinstance(uuid_str, str):
        try:
            uuid_str = str(uuid_str)
        except:
            if throw_exc is False: return False
            else: raise InvalidIdError(f'El id es inválido: {type(uuid_str)} | valor: {uuid_str}')
            
    patron_uuid = r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$'

    resultado = bool(match(patron_uuid, uuid_str))

    if resultado is True or throw_exc is False:
        return resultado
    
    raise InvalidIdError(f'El id es inválido: {type(uuid_str)} | valor: {uuid_str}')


def __validar_campo__(campo) -> bool:
    '''Método para validar un campo. Necesario para controlar posibles inyecciones SQL.'''
    return match('^[a-zA-Z0-9_]+$', campo) is not None
    

def verificar_campos(*campos) -> bool:
    '''
    Se verifica que los campos sean correctos y validos.
    En caso que no haya ningún campo valido se retorna None
    '''
    campos_validos = [campo for campo in campos if __validar_campo__(campo) or verificar_uuid(campo)]

    # Se retorna la consulta con los datos validados
    return ', '.join(campos_validos) if campos and len(campos_validos)>0 else None


# Posibles movimientos
def obtener_nivel_de_mapas_disponibles(nivel : int):
    '''
    Retorna el nivel de mapas que se pueden acceder según el nivel que tenga un Personaje.
    Estos niveles son:

    0 : Establece que el nivel 1 a 49 solo accede a mapas iniciales ('Lorencia' y 'Noria').

    1 : Establece que el nivel 50 hasta 59 solo accede a:  
         'Devias_1', 'Devias_2', 'Dungeon_1', 'Lorencia', 'Noria'

    2 : Establece que el nivel 60 hasta 99 solo accede a:  
        'Atlans_1', 'Atlans_2', 'Devias_3', 'Dungeon_2', 'Dungeon_3', 'Lost_Tower_1', 'Lost_Tower_2'

    3 : Establece que el nivel 100 hasta 199 solo accede a:  
        'Atlans_3', 'Crywolf', 'Icarus', 'Lost_Tower_3', 'Lost_Tower_4', 'Lost_Tower_5', 'Lost_Tower_6',
        'Tarkan_1', 'Tarkan_2', 'Valley_of_Loren'

    4 : Establece que el nivel 200 hasta 400 puede acceder a todos los mapas.

    Es una decisión de diseño que según cada nivel se pueda ir a otros mapas en vez de poder viajar cada vez a más mapas.
    '''
    if not isinstance(nivel, int):
        raise TypeError('ERROR ::: Debe pasarse un nivel entero para obtener los mapas disponibles para ese nivel')
    
    return 0 if abs(nivel) < 50 else \
           (1 if abs(nivel) < 60 else \
            (2 if abs(nivel) < 100 else \
             (3 if abs(nivel) < 200 else \
               4)))

                

