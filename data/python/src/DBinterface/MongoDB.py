from .AbstractDB import AbstractDB
from pymongo import MongoClient

class MongoDB(AbstractDB):
    '''Implementación concreta para MongoDB'''
    def __init__(self, topic: str, nombre_coleccion: str, cnf: dict, logger):
        '''
        Inicializa la conexión a MongoDB
        
        Args:
            topic (str): Nombre del topic de Kafka.
            nombre_coleccion (str): Nombre de la colección en MongoDB.
            cnf (dict): Configuración de conexión.
        '''
        super().__init__(tipo_db='mongo', cnf=cnf)
        self.topic = topic
        self.nombre_coleccion = nombre_coleccion
        self.auth_source = cnf.get('auth_source', 'admin')
        self.client = None
        self.collection = None
        self.logger = logger

    def connect(self):
        '''Establece conexión con MongoDB.'''
        try:
            self.client = MongoClient(
                host=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                authSource=self.auth_source
            )
            self.collection = self.client[self.db_name][self.nombre_coleccion]
            self.conectado = True
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje=f'Conexión exitosa a MongoDB | DB: {self.db_name} | Colección: {self.nombre_coleccion}')
        except Exception as e:
            self.logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error conectando a MongoDB: {type(e)} | {str(e)}')
            raise

    def almacenar(self, data: dict):
        '''Guarda un documento en MongoDB.'''
        if not self.conectado:
            self.connect()
            
        try:
            result = self.collection.insert_one(data)
            return result.inserted_id
        except Exception as e:
            self.logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error insertando en MongoDB: {type(e)} | {str(e)}')
            raise

    def desconectar(self):
        '''Cierra la conexión con MongoDB.'''
        if self.client:
            self.client.close()
            self.conectado = False
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje='Conexión a MongoDB cerrada')