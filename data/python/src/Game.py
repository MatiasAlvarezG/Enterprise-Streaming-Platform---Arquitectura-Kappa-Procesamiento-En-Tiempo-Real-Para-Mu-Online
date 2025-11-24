from sys import path, exit
import subprocess
from os.path import abspath, join, dirname, exists
from os import getenv
from time import sleep

path.insert(0, abspath(join(dirname(__file__), '..'))) 
from src.ServerManager.ServerManager import ServerManager
from src.GameEvents import GameEvents
from src.GameObjects.Driver import Driver
from src.utils.Dado import Dado
from src.utils.ErrorTypes import TableNotCreatedError
from src.utils.logger import Logger
from src.kafka.pymodels.producer.KafkaProd import Kafka


class Game:
    '''Clase que se encarga de simular el juego Mu Online.'''

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    

    def __init__(self, server:ServerManager, conexion:Driver) -> None:
        self.server = server
        self.conexion = conexion

        # Se instancia el gestor de eventos del juego
        self.eventos = GameEvents(conexion=conexion)


    def generar_eventos(self):
        '''
        Método encargado de generar eventos aleatorios.
        Retorna una tupla que contiene el número de evento y un diccionario como respuesta basado en los ResponseTypes definidos.
        '''
        numero_evento = Dado.tirar(self.eventos.VAL_MIN, self.eventos.VAL_MAX)
        return (numero_evento, self.eventos.generar_evento(numero_evento))

    
    def desconectar(self) -> None:
        '''Finaliza la conexión con la base de datos.'''
        self.conexion.desconectar()


def crear_cuentas_si_es_necesario(fallo_una_vez=False) -> None:
    '''
    En caso que no existan Cuentas (y por ende Personajes) en la base de datos las misma se crean.
    Si por alguna razón no existe la base de datos, se crea previamente junto a las tablas necesarias.
    '''
    dir_actual = abspath(join(dirname(__file__)))
    script_crear_cuentas = join(dir_actual, '../creador_cuentas.py')

    try:
        # Si falla lanzará una excepción TableNotCreatedError
        conexion.verificar_existencia_todas_las_tablas()

        if conexion.get_cantidad_de(tabla='cuenta') < 50:
            if not exists(script_crear_cuentas):
                raise FileNotFoundError(f'No existe el script creador_cuentas.py. Se esperaba en: {script_crear_cuentas}')
            
            # Se crean 5000 Cuentas con un rango de [0;5] Personajes aleatorios por cada una.
            print('INFO ::: Hay pocas cuentas y personajes para que el proyecto sea funcional. \nEsto puede llevar varios minutos. Creando... ')
            sub = subprocess.run(['python', script_crear_cuentas, '--create', '5000'], check=True) 

    except subprocess.CalledProcessError as e:
        print('ERROR ::: No se pudo ejecutar el script creador_cuentas.py')
        exit(1)

    except FileNotFoundError as e:
        print(f'ERROR ::: {e}')
        exit(1)

    except Exception as e:
        if fallo_una_vez: 
            print(f'ERROR ::: {str(e)}')
            exit(1)
        print(f'ERROR ::: {str(e)}\nReitentando...')
        if isinstance(e, TableNotCreatedError):
            conexion.set_crear_tablas_iniciales(mostrar_msg=False)

        crear_cuentas_si_es_necesario(fallo_una_vez=True)


def iniciar_sesion(cantidad_personajes=300):
    print(f'INFO ::: Iniciando sesión de {cantidad_personajes} personajes')
    sleep(1)
    for pj in conexion.get_personaje_aleatorio(id_cuenta=None, 
                                               online=False, 
                                               limit=cantidad_personajes,
                                               uno_por_cuenta=True):

        if not conexion.set_iniciar_sesion(obj=pj):
            print(f'ERROR ::: El Personaje: {pj.get_id_personaje()} no se pudo iniciar sesión')
    

def cerrar_sesion_objetos():
    '''Se desconectan todos los objetos.'''
    # Se cierran solo las Cuentas ya que por coherencia al cerrarla los Personajes
    # asociados estos deben desconectarse antes que la cuenta
    for cta in conexion.get_todas_las_cuentas_online():
        conexion.set_cerrar_sesion(cta)
    print('Todos los objetos fueron desconectados!')


if __name__ == '__main__':
    # Variables de entornos necesarias
    try: 
        SERVER_MANAGER_CACHE_MAX_OBJECTS = int(getenv('SERVER_MANAGER_CACHE_MAX_OBJECTS', 100000)) # Cantidad de objetos a almacenar en caché
    except Exception:
        SERVER_MANAGER_CACHE_MAX_OBJECTS = 100000
        
    try: 
        NIVEL_PRIORIDAD = int(getenv('MU_ONLINE_LOGS_LEVEL', 3)) # 1 : DEBUG[TODO] | 2 : INTERMEDIO | 3 : SOLO STDOUT | 4 : NADA
    except Exception:
        NIVEL_PRIORIDAD = 3

    KAFKA_BOOTSTRAP_SERVER = getenv('KAFKA_BOOTSTRAP_SERVER','kafka-1:19092,kafka-2:19092,kafka-3:19092') # Broker de Kafka a conectarse
    KAFKA_TOPIC = getenv('KAFKA_TOPIC','game_events') # Nombre del topic a utilizar

    logger = Logger(nombre='Game',
                nivel_prioridad=NIVEL_PRIORIDAD, 
                tipo_retorno='json', # =>  ['json', 'txt']
                nombre_log='logs_game.log',
                verbose=False) 

    # Se instancia el gestor del servidor
    server = ServerManager(objeto_a_almacenar=SERVER_MANAGER_CACHE_MAX_OBJECTS)
    kafka = Kafka(bootstrap=KAFKA_BOOTSTRAP_SERVER, topic=KAFKA_TOPIC)

    # Se instancia la conexión con la base de datos (La ruta se desprende de ServerManager)
    conexion = Driver(ruta=None, gestor_servidor=server)

    if conexion._hay_conexion():
        # Se crean Cuentas y Personaje de ser necesario
        crear_cuentas_si_es_necesario()

        # Iniciar Cuentas y algunos Personajes
        if conexion.get_cantidad_de_conectados(tabla='personaje') < 300:
            iniciar_sesion(cantidad_personajes=500)

        # Se crea una instancia del juego.
        game = Game(server=server, conexion=conexion)

        # Se verificará cada N ciclos si hay una cantidad mínima de Personajes
        cantidad_de_ciclos = 0
        # Se generan eventos 
        while True:
            try:
                numero_evento, response = game.generar_eventos()

                if not isinstance(response, dict):
                    if response is None:
                        logger.enviar_mensaje(mensaje=f'Se detecto que el evento {numero_evento} no retorno un Reponse. type: {type(response)}', nivel='error', nivel_log=3)
                        continue
                    try:
                        response.to_dict()
                    except Exception as e:
                        logger.enviar_mensaje(mensaje=f'Se detecto que el evento {numero_evento} no retorno un Reponse. type: {type(response)} | valor: {response}', nivel='error', nivel_log=3)
                        continue

                estado, motivo, stdout = response.get('estado'), response.get('motivo'), response.get('stdout')

                if cantidad_de_ciclos >= 300:
                    if conexion.get_cantidad_de_conectados(tabla='personaje') <= 100:
                        iniciar_sesion(cantidad_personajes=100)
                    cantidad_de_ciclos = 0
                else: cantidad_de_ciclos += 1

                print(f'     estado: {estado} | salida: {stdout}')
                if estado in ('error', 'fail'):
                    print(f'    motivo: {motivo}')
                kafka.enviar_mensaje(response, retry=3)

            except KeyboardInterrupt:
                print(f'\nINFO ::: Cerrando proyecto... Desconectando todas las cuentas y jugadores')
                logger.enviar_mensaje(mensaje=f'El usuario interrumpio el proceso (KeyboardInterrupt)', nivel='info', nivel_log=3)

                ### Para evitar que se tenga que estar iniciando (al inicio) y cerrando (al final) Cuentas/Personajes se dejó comentado
                ### Si desea que se inicie los objetos cada vez que se ejecuta el script y se cierre al final descomente las dos líneas
                
                # logger.enviar_mensaje(mensaje=f'Iniciando cierre de sesión de los objetos', nivel='error', nivel_log=3)
                # cerrar_sesion_objetos()

                print(f'\nINFO ::: Gracias por probar el proyecto! Autor: Matías Alvarez. Github: matiasalvarezg')
                break
    
            except Exception as e:
                print(f'ERROR ::: {str(e)}')
                logger.enviar_mensaje(mensaje=f'Fallo el evento {numero_evento}. Tipo error: {type(e)} Error: {e}', nivel='error', nivel_log=3)
                continue

    else:
         logger.enviar_mensaje(mensaje=f'No se pudo conectar a la base de datos!', nivel='error', nivel_log=3)
         raise ConnectionError('ERROR ::: No se pudo conectar a la base de datos!')
    
    sleep(10) # Se deja unos segundos para que termine de escribir los logs en la cola.
    game.desconectar()

# Matías Alvarez | Data Engineer | GitHub: matiasalvarezg






