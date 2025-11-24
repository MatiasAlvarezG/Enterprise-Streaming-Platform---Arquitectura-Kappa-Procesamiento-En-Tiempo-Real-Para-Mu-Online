from sys import path
from os.path import abspath, join, dirname
from os import getenv

path.insert(0, abspath(join(dirname(__file__), '../..'))) 
from src.DBinterface.MongoDB import MongoDB
from src.utils.logger import Logger
from src.kafka.pymodels.consumer.EventStreamConsumer import EventStreamConsumer

class MuOnlineGameEventConsumer:
    '''Clase para coordinar el consumo y almacenamiento de eventos del proyecto.'''
    def __init__(self):
        self.kafka_config = {
            'bootstrap_servers': KAFKA_BOOTSTRAP_SERVER,
            'group_id': KAFKA_GROUP_ID,
            'auto_offset_reset': KAFKA_AUTO_OFFSET_RESET,
            'topic': KAFKA_TOPIC
        }

        mongo_config = {
            'host': 'mongodb-1',
            'port': 27017,
            'username': 'root',
            'password': 'proyecto_matias_alvarez',
            'auth_source': 'admin',
            'db_name': 'mu_online'
        }
        
        # Se inicializa los componentes necesarios
        self.mongo_target = MongoDB(
            topic=self.kafka_config['topic'],
            nombre_coleccion='game_events',
            cnf=mongo_config,
            logger=logger
        )
        
        self.consumidor_de_eventos = EventStreamConsumer(
            cnf=self.kafka_config,
            target_db=self.mongo_target,
            logger=logger
        )

    def iniciar_consumo_de_eventos(self):
        '''Inicia el proceso de consumo de eventos'''
        try:
            self.consumidor_de_eventos.consumir_eventos()
        except Exception as e:
            logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error en MuOnlineGameEventConsumer: {type(e)} | {str(e)}')
        finally:
            self.mongo_target.desconectar()

if __name__ == '__main__':
    # Obtengo las variables de entornos necesarias
    try: 
        NIVEL_PRIORIDAD = int(getenv('MU_ONLINE_LOGS_LEVEL', 3)) # 1 : DEBUG[TODO] | 2 : INTERMEDIO | 3 : SOLO STDOUT | 4 : NADA
    except Exception:
        NIVEL_PRIORIDAD = 3
    KAFKA_BOOTSTRAP_SERVER = getenv('KAFKA_BOOTSTRAP_SERVER','kafka-1:19092,kafka-2:19092,kafka-3:19092') # Broker de Kafka a conectarse
    KAFKA_TOPIC = getenv('KAFKA_TOPIC','game_events') # Nombre del topic a utilizar
    KAFKA_GROUP_ID = getenv('KAFKA_GROUP_ID','mu_online_game_events_group') # Grupo de Kafka para la distribución de particiones
    KAFKA_AUTO_OFFSET_RESET = getenv('KAFKA_AUTO_OFFSET_RESET','latest') # Donde empezar a leer, se recomienda dejarlo en latest

    logger = Logger(nombre=__name__,
                    nivel_prioridad=NIVEL_PRIORIDAD,
                    tipo_retorno='json',
                    nombre_log='consumer.log',
                    verbose=False) 

    consumer = MuOnlineGameEventConsumer()
    consumer.iniciar_consumo_de_eventos()
