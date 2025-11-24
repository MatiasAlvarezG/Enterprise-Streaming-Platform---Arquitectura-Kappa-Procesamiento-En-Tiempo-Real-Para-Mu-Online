from abc import ABC, abstractmethod

class AbstractDB(ABC):
    '''Clase abstracta que define la interfaz para una base de datos.'''
    
    def __init__(self, tipo_db: str, cnf: dict):
        '''
        Inicializa la conexión a la base de datos.
        
        Args:
            tipo_db (str): Tipo de base de datos.
            cnf (dict): Configuración de conexión.
        '''
        self.tipo_db = tipo_db
        self.db_name = cnf.get('db_name')
        self.host = cnf.get('host')
        self.port = cnf.get('port')
        self.username = cnf.get('username')
        self.password = cnf.get('password')
        self.conectado = False

    @abstractmethod
    def connect(self):
        '''Establece la conexión con la base de datos.'''
        pass

    @abstractmethod
    def almacenar(self, data):
        '''Guarda los datos en la base de datos.'''
        pass

    @abstractmethod
    def desconectar(self):
        '''Cierra la conexión con la base de datos.'''
        pass