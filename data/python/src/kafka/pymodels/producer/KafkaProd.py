from kafka import KafkaProducer
from json import dumps

class Kafka:
    # Tenga en cuenta si esta utilizando este script en un contenedor.
    # Es muy probable que si no pasa un valor de bootstrap basado en nombre de host estos fallen.
    def __init__(self, bootstrap='localhost:29092,localhost:39092,localhost:49092', topic:str='game_events'):
        self.bootstrap = bootstrap if bootstrap is not None else 'localhost:29092,localhost:39092,localhost:49092'
        self.topic = topic if topic is not None else 'game_events'
        

    def enviar_mensaje(self, mensaje, retry=3):
        '''Método encargado de enviar un mensaje.'''
        if retry <= 0:
            print(f'ERROR ::: Se acabaron los intentos. El mensaje no pudo ser enviado. El mensaje es: {mensaje}')
        else: 
            print('[INFO] ::: Enviando Mensaje...')
            try:
                producer = KafkaProducer(bootstrap_servers=self.bootstrap,
                                        value_serializer=lambda x: dumps(x).encode('utf-8'))
                producer.send(self.topic, value=mensaje)
                producer.flush()
            except Exception as e:
                print(f'ERROR ::: Falló el intento de envío del mensaje: {str(e)}\nreintentando...')
                self.enviar_mensaje(mensaje=mensaje, retry=retry-1)
