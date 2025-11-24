from kafka import KafkaConsumer
import json
from datetime import datetime, timezone

class EventStreamConsumer:
    '''Clase que consume eventos de Kafka y los envía a un target objetivo'''
    def __init__(self, cnf: dict, target_db, logger):
        '''
        Inicializa el consumer de eventos.
        
        Args:
            cnf (dict): Configuración de Kafka.
            target_db (AbstractDB): Objetivo donde se enviarán los datos.
        '''
        self.kafka_config = cnf
        self.target_db = target_db
        self.consumer = None
        self.logger = logger
        
    def conectar_a_kafka(self):
        '''Establece conexión con Kafka'''
        try:
            self.consumer = KafkaConsumer(
                self.kafka_config['topic'],
                bootstrap_servers=self.kafka_config['bootstrap_servers'],
                group_id=self.kafka_config['group_id'],
                auto_offset_reset=self.kafka_config['auto_offset_reset'],
                value_deserializer=lambda x: json.loads(x.decode('utf-8'))
            )
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje=f'Conexión exitosa a Kafka. Topic: {self.kafka_config["topic"]}')
        except Exception as e:
            self.logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error conectando a Kafka: {type(e)} | {str(e)}')
            raise

    def procesar_mensaje(self, mensaje):
        '''Procesa un mensaje y lo envía al target'''
        try:
            datos_del_mensaje = mensaje.value
            # Le agregamos/actualizamos los metadatos de procesamiento
            # Estos datos nos pueden ser de utilidad al momento de procesar en spark o cualquier otro framework
            datos_del_mensaje.update({
                'procesado': datetime.now(timezone.utc).isoformat(),
                'kafka_offset': mensaje.offset,
                'kafka_partition': mensaje.partition,
                'kafka_topic': mensaje.topic
            })
            
            # almacenamos la información en la base de datos
            self.target_db.almacenar(datos_del_mensaje)
            
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje=f'Evento procesado - Partición: {mensaje.partition}, Offset: {mensaje.offset}')
            return True
        except Exception as e:
            self.logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error procesando mensaje: {type(e)} | {str(e)}')
            return False

    def consumir_eventos(self):
        '''Inicia el consumo de eventos'''
        try:
            self.conectar_a_kafka()
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje='Iniciando consumo de eventos...')
            
            for mensaje in self.consumer:
                self.procesar_mensaje(mensaje)
                
        except KeyboardInterrupt:
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje='Deteniendo el consumer...')
        except Exception as e:
            self.logger.enviar_mensaje(nivel='error', nivel_log=3, 
                                mensaje=f'Error en el consumer: {type(e)} | {str(e)}')
        finally:
            if self.consumer:
                self.consumer.close()
            self.logger.enviar_mensaje(nivel='info', nivel_log=3, 
                                mensaje='Consumer detenido correctamente')