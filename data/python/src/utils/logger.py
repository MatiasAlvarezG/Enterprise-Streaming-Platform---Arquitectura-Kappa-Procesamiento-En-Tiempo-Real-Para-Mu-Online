from os.path import abspath, join, dirname, exists
from os import mkdir
from queue import Queue
from contextvars import ContextVar
import atexit
import logging
from logging.handlers import QueueHandler, QueueListener
from uuid import uuid4
from pythonjsonlogger import jsonlogger

# Se crea un trace id para poder audiar los logs en cada flujo de ejecución
# El mismo cambia cuando se ejecuta de nuevo el script.
trace_id_var = ContextVar('trace_id', default=None)

class Logger:
    '''
    Logger asíncrono que permite evitar bloquear el hilo principal de ejecución.  
    Puede utilizar varias instancias del mismo ya que permite que cada instancia mantenga su propia configuración de logging independiente, 
    incluyendo destinos de salida (json o txt), a través de consola (mientras se persisten los logs), niveles de prioridad, 
    y otros parámetros de interés. 

    El diseño fue pensado para dar la capacidad de seguir el flujo de ejecución a través de clases y métodos
    mediante el uso automático de trace_id, que se genera contextualmente cuando no existe uno presente.
    De esta forma, se puede trazar todo el flujo sucedido a través del trace_id compartido en contexto.

    El sistema incorpora configuración granular de niveles de prioridad para filtrar mensajes de forma eficiente, 
    operando de forma independiente al nivel base del logger.  

    Estos niveles son: 
    + 1 -> NIVEL DEBUG (Se almacenan todos los mensajes).    
    + 2 -> NIVEL INTERMEDIO (Permite trazar algunos pasos además del stdout del método).
    + 3 -> NIVEL ERROR/EXITO (Solo casos de error).
    + 4 -> NADA (No se almacenan logs).   

    Por defecto el nivel de prioridad es 1.

    Soporta la generación de logs en JSON estructurado mediante el uso de la librería python-json-logger,
    aunque se puede escribir en texto plano, la contra de esto es que se tener mayór peso y mas "descontrol" de escritura.   
    Configure esto según sus necesidades pasando el argumento tipo_retorno con el valor 'json' o 'txt'.   
    Por defecto es 'json'.

    La idea es tener múltiples instancias activas de loggers que pueden operar sin interferirse entre sí, 
    cada una gestionando su propia cola de mensajes y listener dedicado, formato de escritura y nivel de prioridad.  
    Contiene mecanismos de persistencia que garantizan la escritura de logs pendientes incluso en casos de finalización
    abrupta del programa, utilizando registros de salida a través de atexit.

    Se puede activar el modo verbose=True para ver los logs en la consola, a la vez que persiste los datos en el formato establecido.
    '''
    dir_log = abspath(join(dirname(__file__), '../../logs')) 

    def __init__(self, nombre: str, 
                 nivel=logging.DEBUG, 
                 nivel_prioridad:int=1, # 1 = todo(debug) , 2 = intermedio(algunos mensajes), 3 = stdout (El stdout del método)
                 nombre_log='logs.log', 
                 tipo_retorno='json', # ['json', 'txt']
                 verbose=False):
        self._log_file = join(Logger.dir_log, nombre_log)

        if not exists(Logger.dir_log):
            # En el proyecto la carpeta logs ya esta creada pero puede ser eliminada por error.
            mkdir(Logger.dir_log) 

        # Se definen el estado interno de Logger
        self._log_queue = Queue()
        self._handlers = []
        self._listener = None

        self._nombre = nombre
        self._nivel = nivel
        self._nivel_autorizacion = nivel_prioridad

        self._tipo_retorno = tipo_retorno \
            if tipo_retorno is not None \
                and \
               tipo_retorno in ['json', 'txt'] else 'json'

        # El modo verbose = True permite Terminal+Logs
        self._verbose = verbose

        # Se inicializa y establece las configuraciones
        self._establecer_logger()


    def _establecer_logger(self) -> None:
        '''Método que permite establecer y configurar el logger.'''
        # Se crea los logger de logging
        self.logger = logging.getLogger(self._nombre)
        self.logger.setLevel(self._nivel)
        self.logger.propagate = False  # Evita duplicación si root logger tiene handlers

        # Se configura los handlers propios
        self._crear_handlers()

        # Se instancia QueueHandler
        queue_handler = QueueHandler(self._log_queue)
        # Se agrega 
        self.logger.addHandler(queue_handler)

        # Se inicia el listener propio
        self._listener = QueueListener(self._log_queue, *self._handlers)
        self._listener.start()

        # Se asegura (registra en atexit) que se detenga cuando se termina el proceso
        atexit.register(self.detener_logger)

        # Se establece el trace_id si no existe aún
        if not self.obtener_trace_id():
            self.establecer_trace_id()


    def _crear_handlers(self):
        _orden = '%(asctime)s %(levelname)s %(name)s %(message)s [trace_id=%(trace_id)s]'
        # Si se pide que el formato sea JSON
        formato = jsonlogger.JsonFormatter(_orden) if self.to_json() else logging.Formatter(_orden)

        # Se crea el FileHandler 
        manejador_archivo = logging.FileHandler(self._log_file)
        # Se configura
        manejador_archivo.setLevel(self._nivel)
        manejador_archivo.setFormatter(formato)
        # Se almacena 
        self._handlers.append(manejador_archivo)

        if self._verbose: # Modo verboso
            manejador_stream = logging.StreamHandler()
            manejador_stream.setLevel(self._nivel)
            manejador_stream.setFormatter(formato)
            self._handlers.append(manejador_stream)


    def enviar_mensaje(self, nivel: str, mensaje: str, nivel_log: int = 1):
        '''
        Método encargado de recibir un mensaje y almacenarlo en el log.
        El parámetro nivel puede ser: 'debug', 'info', 'warning', 'error', 'critical'
        El parámetro nivel_log define que tipo de logger puede procesarlo (según su nivel de autorización).
            1: NIVEL DEBUG (Se almacenan todos los mensajes) 
            2: NIVEL INTERMEDIO (Permite trazar algunos pasos además del stdout del método)
            3: NIVEL ERROR/EXITO (Solo casos de error)
            4: NADA (No se almacenan logs)
        El parámetro trace_id permite identificar el flujo de la pila de llamadas a través de un mismo ID.
        '''
        trace_id = self.obtener_trace_id()
        mensaje = f'{mensaje}'

        # Se verifica si puede procesar el log basado en su prioridad
        if self._nivel_autorizacion > nivel_log:
            return None

        if hasattr(self.logger, nivel):
            log_func = getattr(self.logger, nivel)
            log_func(mensaje, extra={'trace_id': trace_id})
        else:
            self.logger.info(mensaje, extra={'trace_id': trace_id})


    @staticmethod
    def establecer_trace_id(trace_id: str | None = None) -> None:
        trace_id_var.set(trace_id or str(uuid4()))


    @staticmethod
    def obtener_trace_id() -> str:
        return trace_id_var.get() or ''


    def detener_logger(self):
        if self._listener:
            self._listener.stop()


    def to_json(self):
        '''Retrorna si el tipo de retorno es json.'''
        return self._tipo_retorno == 'json'
    

    def to_txt(self):
        '''Retrorna si el tipo de retorno es texto plano.'''
        return not self.to_json()
    

    def almacenar_logs(self):
        '''Retorna True si el nivel de autorización es menor a 4'''
        return self._nivel_autorizacion < 4


