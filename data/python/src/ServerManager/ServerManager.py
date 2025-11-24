from sys import path
from time import time
from os.path import abspath, join, dirname

path.insert(0, abspath(join(dirname(__file__), '../..'))) 

import project_root
from src.GameObjects.Cuenta import Cuenta 
from src.GameObjects.Personaje import Personaje 
from src.ServerManager.LRUObject import LRUObject


class ServerManager():
    '''
    Clase que gestiona la carga de los objetos de forma eficiente y coherente.
    De forma predefinida se puede almacenar hasta 1000 objetos para Cuenta y para Personaje.
    Una vez llegado a ese límite se eliminará aquel Personaje o Cuenta que no se haya utilizado
    en un tiempo.
    '''

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, objeto_a_almacenar=10000):
        self._nombre_DB = 'proyecto_matias_alvarez.db'
        self.ruta = abspath(join(dirname(__file__), f'../../db/{self._nombre_DB}'))# , f'../db/{self._nombre_DB}'))
        self._cuentas: dict[str, LRUObject] = dict()
        self._personajes: dict[str, LRUObject] = dict()
        self._cant_max_objetos = objeto_a_almacenar


    def __obtener_tipo_y_id_objeto__(self, obj:Cuenta|Personaje) -> tuple:
        '''
        Retorna una tupla con el orden tipo objeto y id objeto de un objeto.
        El tipo objeto puede tener el valor "cuenta" o "personaje".
        El id objeto será su id principal (id_cuenta para Cuenta y id_personaje para Personaje).
        '''
        tipo_obj = 'cuenta' if isinstance(obj, Cuenta) else 'personaje'
        id_obj = obj.get_id_cuenta() if tipo_obj == 'cuenta' else obj.get_id_personaje() #if isinstance(obj, Cuenta) else (obj if isinstance(obj, str) else obj.get_id_personaje())

        return (tipo_obj, id_obj)
    

    def objeto_cargado_previamente(self, id:str, buscar_en:str):
        '''
        Verifica si un objeto ya fue agregado según su ID.
        El parámetro buscar_en debe tener como valor la cadena "cuenta" o "personaje".
        '''
        if not isinstance(id, str):
            raise TypeError(f'ERROR ::: Se esperaba que el objeto fuera un id principal. Obj es: {type(id)}')
        
        if not isinstance(buscar_en, str) or not buscar_en.lower() in ['cuenta', 'personaje']:
            raise TypeError(f'ERROR ::: Los valores de búsqueda son: "cuenta" ó "personaje"')
        
        obj = self._cuentas if buscar_en.lower() == 'cuenta' else self._personajes

        return id in obj


    def agregar_objeto_a_cache(self, obj:Cuenta|Personaje) -> bool:
        '''
        Agrega un objeto a su correspondiente estructura si esta no fue cargada anteriormente.
        En caso de éxito retorna True, en caso que ya exista o falle el agregado retorna False.
        '''
        if not isinstance(obj, (Cuenta, Personaje)):
            raise TypeError(f'ERROR ::: Se esperaba que el objeto fuera una Cuenta, un Personaje. Obj es: {type(obj)}')
        
        tipo_obj, id_obj = self.__obtener_tipo_y_id_objeto__(obj)

        # Si el objeto no se cargó previamente
        if not self.objeto_cargado_previamente(id=id_obj, buscar_en=tipo_obj):
            destino = self._cuentas if tipo_obj == 'cuenta' else self._personajes
            destino[id_obj] = LRUObject(obj)
            return True
                 
        return False
    

    def eliminar_objeto_en_cache(self, obj:Cuenta|Personaje) -> bool:
        '''
        Elimina un objeto a su correspondiente estructura si este existe en la misma.
        En caso de éxito retorna True, en caso que no exista o falle el eliminado retorna False.
        '''
        if not isinstance(obj, (Cuenta, Personaje)):
            raise TypeError(f'ERROR ::: Se esperaba que el objeto fuera una Cuenta, un Personaje. Obj es: {type(obj)}')
        
        tipo_obj, id_obj = self.__obtener_tipo_y_id_objeto__(obj)
        destino = self._cuentas if tipo_obj == 'cuenta' else self._personajes

        if self.objeto_cargado_previamente(id=id_obj, buscar_en=tipo_obj):
            del destino[id_obj]
            return id_obj not in destino

        return False


    def get_objeto_en_cache(self, id:str) -> Personaje | Cuenta | None:
        '''Retorna un objeto según su ID. En caso que no exista retorna None.'''

        if not isinstance(id, str):
            raise TypeError(f'ERROR ::: Se esperaba que el objeto fuera un ID de Cuenta o un Personaje. Obj es: {type(obj)}')
        
        objeto = self._cuentas.get(id) or self._personajes.get(id)

        if objeto is not None:
            # Se actualiza la información de uso, permitiendo saber cuando fue la última vez utilizado
            objeto.touch() 
            return objeto.get_obj()

        return None


    def limpiar_objetos_inactivos(self, segundos_inactivos: int = 600):
        '''
        Elimina objetos del caché que no hayan sido accedidos en un tiempo dado.
        '''
        ahora = time()

        for cache in [self._cuentas, self._personajes]:
            claves_a_eliminar = [
                k for k, v in cache.items()
                if (ahora - v.ultimo_acceso) > segundos_inactivos
            ]
            for clave in claves_a_eliminar:
                del cache[clave]


    def cant_cuentas_cargadas(self):
        '''Retorna la cantidad de cuentas cargadas.'''
        return len(self._cuentas)
    

    def cant_personajes_cargados(self):
        '''Retorna la cantidad de personajes cargados.'''
        return len(self._personajes)
    

    def get_nombre_db(self):
        return self._nombre_DB
    

    def set_cantidad_objeto_en_cache(self, cant:int) -> bool:
        '''Actualiza cuando objetos se puede tener en cache para empezar su eliminación.'''
        if not isinstance(cant, int):
            raise TypeError('ERROR ::: El parámetro cant debe ser un valor entero positivo.')
        
        self._cant_max_objetos = abs(cant)

        return self._cant_max_objetos == cant

    

