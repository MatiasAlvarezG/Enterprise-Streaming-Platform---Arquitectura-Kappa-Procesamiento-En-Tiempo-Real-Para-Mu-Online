from sys import path
from os.path import abspath, join, dirname
from os import getenv

import sqlite3
from faker import Faker
from datetime import datetime
path.insert(0, abspath(join(dirname(__file__), '../..'))) 

import project_root
import src.GameObjects.Cuenta as c
import src.GameObjects.Personaje as p
from src.GameObjects.Enums import SessionState as st, Maps, Character as ch, TABLES as tbl
from src.ServerManager.ServerManager import ServerManager
from src.utils.constants import SET_STR_MAPA
from src.utils.utils import __validar_campo__, verificar_uuid  
from src.utils.decoradores import log_separador
from src.utils.logger import Logger 
from src.utils.Schema import Schema
from src.utils.ErrorTypes import *

## Variables de Entornos necesarias para la clase Driver
try: 
    NIVEL_PRIORIDAD = int(getenv('MU_ONLINE_LOGS_LEVEL', 1)) # 1 : DEBUG[TODO] | 2 : INTERMEDIO | 3 : SOLO STDOUT | 4 : NADA
except Exception:
    NIVEL_PRIORIDAD = 1

# # Se crea una insancia de Logger para persistir los logs que se generen
# Logger esta definido en src/utils/logger.py
logger = Logger(nombre=__name__,
                nivel_prioridad=NIVEL_PRIORIDAD, 
                tipo_retorno='json', # =>  ['json', 'txt'] | JSON consume menos espacio
                verbose=False) # Evita que se muestre los logs en la terminal

class Driver():
    '''
    Clase encargada de gestionar el CRUD con la base de datos y proveer los objetos
     Cuenta y Personaje con la información de los mismos.

    Debe proveer ServerManager (gestor_servidor) para que el proyecto sea funcional, 
     el mismo permite gestionar de manera eficiente y coherente los objetos del proyecto.
    Caso contrario podrá tener varias versiones de un mismo objeto y generar incoherencias.  

    El parámetro ruta debe ser provista si desea cambiar la ruta de la base de datos, 
     caso contrario pase el valor None.

    Los métodos encargados de retornar objetos defienen al inicio del nombre el tipo a retornar.

    Por ejemplo:
    - get_personaje_aleatorio(): Retorna un Personaje aleatorio.
    - get_cuenta_por_id(): Retorna una Cuenta basado en su Id.
    - get_list_personajes_online(): Retrona una lista que contiene Personajes con estado Online.

    Importante:

    En el caso de retorno de lista y que acepte la definición de cantidad de retorno (parámetro limit):
    - Si pide que se traiga un único elemento en vez de retornar una lista retorna el objeto.
    - Si el método acepta el valor limit=None entonces se traen todos los candidatos posibles de la db (sin repetir).
    '''

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self, ruta, gestor_servidor:ServerManager=None):
        self.fake = Faker()

        if ruta is None and gestor_servidor is None:
            raise ValueError('ERROR ::: Debe proveer una ruta o un ServerManager!')
        
        if gestor_servidor is not None and not isinstance(gestor_servidor, ServerManager):
            raise TypeError('ERROR ::: Debe proveer una instancia ServerManager para el parámetro gestor_servidor!')
        
        self._servidor = gestor_servidor

        # Se define que ruta utilizar
        if ruta is None: # no se pasó una ruta
            ruta = gestor_servidor.ruta  # se utiliza la ruta definida en el ServerManager
        # Se pasó una ruta
        elif gestor_servidor is not None: 
            gestor_servidor.ruta = ruta # Se actualiza la ruta en el ServerManager

        self.ruta = ruta

        logger.enviar_mensaje(mensaje=f'Estado interno: ruta: {ruta} | ServerManager: {self.se_habilito_servidor()}', nivel='info', nivel_log=3)
        try:
            self.conexion = sqlite3.connect(self.ruta)
            self.cursor = self.conexion.cursor()
            self.hay_conexion = self._hay_conexion() 
            logger.enviar_mensaje(mensaje=f'Se logró conexión? {self.hay_conexion}', nivel='info', nivel_log=3)

        except sqlite3.Error as e:
            self.no_se_proceso_solicitud(nombre_metodo='__init__', retornar=None)


############## Métodos comunes de la DB
    def commit(self) -> None:
        '''Persistir la información en la base de datos.'''
        self.conexion.commit()


    def conectar(self) -> None:
        '''Conectarse a la base de datos.'''
        self.conexion = sqlite3.connect(self.ruta)


    def desconectar(self) -> None:
        '''Desconectarse de la base de datos.'''
        self.conexion.close()


    def _hay_conexion(self) -> bool:
        '''Retorna si hay conexión con la base de datos'''
        try:
            if self.cursor.execute('SELECT 1') is not None:
                self.hay_conexion = True
                return True     
        except: pass
        
        self.hay_conexion = False
        return False
        

    def execute(self, query, es_consulta, fetch_one:bool, **kwargs):
        '''
        Método para ejecutar querys y almacenar los logs.
        Puede retornar un resultado si es_consulta es True, caso contrario no retorna nada.
        El método solo retorna el valor literal devuelto de la base de datos.
        Las excepciones no se manejan en el método.
        El parámetro fetch_one (True) define si se llama al método fetchone() caso contrario fetchall().

        Si desea utilizar parametros puede pasar el argumento con el mismo nombre en formato de tupla.
        Por ejemplo: parametros=(val1, ... ,valN).
        Tener en cuenta que no puede pasar parámetros que no se esperan en la query.
        '''
        if not isinstance(es_consulta, bool):
            raise TypeError('No se pasó si la query a realizar es una consulta')
        
        if not isinstance(fetch_one, bool):
            raise TypeError('No especifico cantidad a devolver: 1 (fetch_one=True), N (fetch_one=False)')
        
        parametros = kwargs.get('parametros', tuple())
        
        if query is None:
            ValueError('No se especificó una query.')

        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Query es: {query} | es consulta {es_consulta}')

        # Es una query de consulta
        if es_consulta:
            resultado : tuple | list | None = self.cursor.execute(query, parametros).fetchone() if fetch_one else self.cursor.execute(query, parametros).fetchall()
            logger.enviar_mensaje(mensaje=f'Se ejecutó correctamente la query.', nivel='info', nivel_log=3)
            return resultado 
                            
        self.cursor.execute(query) if parametros is None else self.cursor.execute(query, parametros)
        logger.enviar_mensaje(mensaje=f'Se ejecutó correctamente la query.', nivel='info', nivel_log=3)
        self.commit()


    def rollback(self, nombre_metodo, msg_error, obj_restaurar:list|None=None) -> None:
        '''
        Genera rollback en la base de datos y en los objetos (si es necesario).
        El parámetro nombre_metodo hace referencia al nombre del método que genera el llamado.
        La lista obj_restaurar debe contener como elemento otra lista con el formato: [objeto_modificado, objeto_original]
        '''
        logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[{nombre_metodo}] {str(msg_error)}')

        ## Se inicia el proceso de rollback al objeto y la base de datos
        # Rollback a la base de datos
        self.conexion.rollback()

        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}] Se restauró la base de datos a su estado original')

        # Rollback a los objetos utilizados
        if isinstance(obj_restaurar, list):
            self.restaurar_objetos(backups=obj_restaurar)


    def no_se_proceso_solicitud(self, nombre_metodo, mensaje, retornar):
        '''
        Método encargado de almacenar en el log el caso de falla de una solicitud.
        El argumento retornar establece el valor que debe retornar en cada falla.
        '''
        print(f'ERROR ::: No se pudo procesar la solicitud: {mensaje}')
        logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[{nombre_metodo}] Error: {type(mensaje)} No se pudo procesar la solicitud: {str(mensaje)}')
        return retornar
    
############## Métodos Privados

    def __forzar_objeto_cuenta__(self, cuenta:c.Cuenta|str, con_personaje:bool=False) -> c.Cuenta | bool:
        '''
        Método que retorna una Cuenta basa
        '''
        logger.enviar_mensaje(mensaje=f'[__forzar_objeto_cuenta__] Cuenta parámetro es: {cuenta}', nivel='info', nivel_log=1)
        
        if not isinstance(cuenta, (str, c.Cuenta)):
            return False
        
        cta = self.get_cuenta_por_id(id_cuenta=cuenta, con_personaje=con_personaje) if isinstance(cuenta, str) else cuenta
        logger.enviar_mensaje(mensaje=f'[__forzar_objeto_cuenta__] Se retorna: {cta}', nivel='info', nivel_log=1)

        return cta
    

    def __forzar_objeto_personaje__(self, personaje:p.Personaje|str) -> p.Personaje | bool:
        '''
        Devuelve un Personaje si es una instancia del mismo o si era un ID de un Personaje.
        También se almacena el Personaje en la instancia ServerManager si este fue instanciado.
        En caso contrario se retorna False.
        '''
        logger.enviar_mensaje(mensaje=f'[__forzar_objeto_personaje__] Personaje parámetro es es: {personaje}', nivel='info', nivel_log=1)

        if not isinstance(personaje, (str, p.Personaje)): 
            return False  

        pj = self.get_personaje_por_id(id_personaje=personaje, permitir_pj_eliminado=False) if isinstance(personaje, str) else personaje
        logger.enviar_mensaje(mensaje=f'[__forzar_objeto_personaje__] Personaje retornado es: {pj}', nivel='info', nivel_log=1)

        # Se retorna el objeto Personaje o False en caso que no exista
        return pj if isinstance(pj, p.Personaje) else False 
        

    @log_separador(logger=logger)
    def __set_estado_sesion__(self, obj:c.Cuenta|p.Personaje, estado_nuevo:str) -> bool: 
        '''
        Establece el estado de sesion de una Cuenta o un Personaje.
        - Si se desconecta una Cuenta se desconectará el jugador que este Online.
        - Si el estado no se establece entonces se utiliza el valor contrario del objeto en cuestión al actual.
        - En caso de error en algún momento se realiza un rollback a los objetos y a la base de datos, volviendo al punto inicial.
        '''
        nombre_metodo = '__set_estado_sesion__'

        if not isinstance(obj, (c.Cuenta, p.Personaje)):
            raise TypeError('ERROR ::: Debe pasarse una Cuenta o un Personaje.')
        
        # No se provee estado nuevo. Se utiliza el estado contrario
        if not isinstance(estado_nuevo, str) or estado_nuevo not in [st.ONLINE, st.OFFLINE]:
            estado_actual = obj.get_estado(valor_directo=False) #obj.estado if isinstance(obj, c.Cuenta) else obj.estado
            estado_nuevo = st.ONLINE if estado_actual == st.OFFLINE else st.OFFLINE

        # En caso de falla se restaura el objeto principal ya que hay varias modificaciones en tablas distintas
        # El formato es una lista: [obj_a_modificar, replica_obj]
        LISTA_OBJ_ORIGINAL = [[obj, obj.clonar()]]

        try: 
            # CASO ::: Personaje
            if isinstance(obj, p.Personaje):
                # Se obtiene la Cuenta del Personaje
                query = self.cursor.execute(f'SELECT * FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = "{obj.id_cuenta}"').fetchall()
                resultado = self.get_list_cuentas_por_consulta_especifica(query)
                if resultado is None or (isinstance(resultado, list) and len(resultado) == 0) or not isinstance(resultado[0], c.Cuenta):
                    return False          
                
                # Si se obtuvo la cuenta
                cuenta : c.Cuenta = resultado if isinstance(resultado, c.Cuenta) else resultado[0]

                # Se almacena la cuenta y su clon en caso de rollback
                LISTA_OBJ_ORIGINAL.append([cuenta, cuenta.clonar()])

                # PJ CASO (A) ::: Inicia sesión un Personaje
                if estado_nuevo == st.ONLINE:      

                    # Se verifica si la cuenta esta Offline
                    if not cuenta.esta_online(): 
                        # Se cambia el estado a Online y luego a la del Personaje. iniciar_sesion() actualiza el objeto
                        if cuenta.iniciar_sesion():
                            if not self.upt_tabla(obj=cuenta, 
                                        campo={'estado' : st.ONLINE.value, 
                                                'fecha_inicio_sesion' : cuenta.get_inicio_sesion().strftime("%Y-%m-%d %H:%M:%S")}, 
                                        upt_object=False):
                                # No se pudo cambiar el estado de la cuenta. Se lanza una excepción para volver al estado original.
                                raise BrokenPipeError(f'ERROR ::: No se pudo iniciar sesión a la Cuenta en la base de datos {obj.get_id_cuenta()}')
                            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'[{nombre_metodo}] La cuenta estaba Offline y se cambio su estado a Online')
                    # Ahora se cambia el estado al Personaje
                    if obj.iniciar_sesion():
                        if not self.upt_tabla(obj=obj, 
                                            campo={'estado' : st.ONLINE.value, 
                                                    'fecha_inicio_sesion' : obj.get_inicio_sesion().strftime("%Y-%m-%d %H:%M:%S")},  
                                            upt_object=False):
                            # Se vuelve al estado original del objeto y de la base de datos
                            raise BrokenPipeError(f'ERROR ::: No se pudo iniciar sesión al Personaje {obj.get_id_personaje()}')

                        # Se actualiza usando_personaje
                        if not self.upt_tabla(obj=cuenta, 
                                    campo={'usando_personaje' : True},
                                    upt_object=False):  # No se actualiza el objeto porque iniciar_sesion() ya lo realiza
                            raise BrokenPipeError(f'ERROR ::: No se pudo actualizar el campo usando_personaje de {cuenta.get_id_cuenta()}')
                                
                        # Se inicio correctamente sesión al Personaje y a la Cuenta si estaba Offline
                        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] El personaje {obj.get_id_personaje()} cambio su estado a Online.')       
                        return True
                    else: # Ya se encontraba Online
                        logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[{nombre_metodo}] El personaje {obj.get_id_personaje()} ya se encuentra en el estado deseado (Online).')
                        return False
                    
                # PJ Caso (B) ::: Se desconecta un Personaje
                elif estado_nuevo == st.OFFLINE:     
                    if obj.cerrar_sesion(): 
                        # Se persiste la información en la tabla                
                        if not self.upt_tabla(obj=obj, 
                                            campo={'estado' : st.OFFLINE.value, 
                                                    'fecha_ultima_desconexion' : obj.get_ultimo_ingreso().strftime("%Y-%m-%d %H:%M:%S")},
                                            upt_object=False
                                            ):
                            raise BrokenPipeError(f'ERROR ::: No se pudo actualizar el campo estado de {obj.get_id_personaje()}')
                        
                        # Se actualiza usando_personaje
                        if not self.upt_tabla(obj=cuenta, 
                                    campo={'usando_personaje' : True},
                                    upt_object=False):  # No se actualiza el objeto porque iniciar_sesion() ya lo realiza
                            raise BrokenPipeError(f'ERROR ::: No se pudo actualizar el campo usando_personaje de {cuenta.get_id_cuenta()}')
                        logger.enviar_mensaje(nivel='info', nivel_log=3,  mensaje=f'[{nombre_metodo}] El personaje {obj.get_id_personaje()} cambió su estado a Offline.')           
                        return True
                    else:
                        logger.enviar_mensaje(nivel='error', nivel_log=3,  mensaje=f'[{nombre_metodo}] El personaje {obj.get_id_personaje()} ya se encuentra en el estado deseado (Offline).')
                        return False
                    
            # CASO ::: Cuenta        
            elif isinstance(obj, c.Cuenta):
                # CASO (A) ::: Se desconecta la Cuenta
                if estado_nuevo == st.OFFLINE:
                    # Se deben desconectar todos los personajes de la Cuenta
                    # Si bien en un caso real solo existiria un jugador Online, se seteara igualmente el valor st.OFFLINE en todos los PJS
                    PJS : list[p.Personaje] = self.get_list_personajes_de_una_cuenta(id_cuenta=obj, recuperar_eliminados=False)

                    if len(PJS)>0:
                        logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'[{nombre_metodo}] Se desconecta el PJ de la cuenta {obj.get_id_cuenta()} (si esta Online). Por diseño se prueba con todos los Personajes.')
                    
                    for pj in PJS:
                        # Se almaecna una copia del objeto
                        LISTA_OBJ_ORIGINAL.append([pj, pj.clonar()])

                        # Se inicia el proceso de desconexión
                        if pj.esta_online():
                            if pj.cerrar_sesion(): # Se cierra sesión en el objeto
                                # Se crean los campos para la actualización en la base de datos
                                campos = {'estado' : st.OFFLINE.value,  
                                        'fecha_ultima_desconexion' : pj.get_ultimo_ingreso().strftime("%Y-%m-%d %H:%M:%S")} 
                                if not self.upt_tabla(obj=pj, campo=campos, upt_object=False): # La actualización falló
                                    raise BrokenPipeError(f'ERROR ::: No se pudo desconectar el PJ en la base de datos {pj.get_id_personaje()}')
                                else:
                                    logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'[{nombre_metodo}] El personaje {pj.get_id_personaje()} cambio su estado a Offline.')
                            else:
                                raise BrokenPipeError(f'ERROR ::: No se pudo desconectar el PJ en el objeto con id {pj.get_id_personaje()}')
                            
                    # Se desconecta la cuenta  
                    if obj.cerrar_sesion():
                        if not self.upt_tabla(obj=obj,  
                                        campo={'estado' : st.OFFLINE.value,
                                            'usando_personaje' : False,
                                            'fecha_ultima_desconexion' : obj.get_ultimo_ingreso().strftime("%Y-%m-%d %H:%M:%S")},
                                        upt_object=False): 
                            raise BrokenPipeError(f'ERROR ::: No se pudo desconectar la cuenta en la base de datos {obj.get_id_cuenta()}')
                        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] La cuenta {obj.get_id_cuenta()} cambio su estado a Offline.')
                        return True
                    else:
                        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] La cuenta {obj.get_id_cuenta()} ya se encuentra en el estado deseado (Offline).')
                        return False
                                        
                # CASO (B) ::: Inicia sesión una Cuenta
                elif estado_nuevo == st.ONLINE:
                    if obj.iniciar_sesion():
                        if not self.upt_tabla(obj=obj, 
                                            campo={'estado' : st.ONLINE.value, 
                                                    'fecha_inicio_sesion' : obj.get_inicio_sesion().strftime("%Y-%m-%d %H:%M:%S")},
                                            upt_object=False):
                            raise BrokenPipeError(f'ERROR ::: No se pudo iniciar sesión de la cuenta en la base de datos {obj.get_id_cuenta()}')
                        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] La cuenta {obj.get_id_cuenta()} cambio su estado a Online.')
                        return True
                    else:
                        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] La cuenta {obj.get_id_cuenta()} ya se encuentra en el estado deseado (Online).')
                        return False
            # El objeto no era una Cuenta o un Personaje
            else:
                raise TypeError(f'ERROR ::: El parámetro obj no es ni un Personaje ni una Cuenta: {type(obj)}')
        
        except Exception as e:
            # Se vuelve al estado original a la base de datos y a los objetos. También se escriben los logs.
            self.rollback(nombre_metodo=nombre_metodo, msg_error=f'[{type(e)}] | {e}', obj_restaurar=LISTA_OBJ_ORIGINAL)
            return False
        
    
    # @requiere_personaje_valido(logger=logger)
    @log_separador(logger=logger)
    def __set_personaje_a_cuenta__(self, personaje:p.Personaje|str, cuenta:c.Cuenta, **kwargs) -> bool:
        '''
        Agrega la información de un Personaje a un slot válido de su Cuenta asociada en la tabla tbl_cuenta.
        Si personaje y cuenta ya fueron verificados anteriormente pase el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        nombre_metodo = '__set_personaje_a_cuenta__'

        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)
            cuenta = self.forzar_objeto(obj=personaje.get_id_cuenta(), tipo='cuenta', throw_exc=True) if cuenta is None else cuenta

        id = personaje.get_id_personaje()
        slot = cuenta.get_slot_personaje_por_id(id)

        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}] id: {id}')

        # Se agrega el Personaje a la cuenta
        if slot is None and not cuenta.add_pj(personaje):
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] No se pudo agregar el objeto a la Cuenta')
            return False

        # Dado que pudo haberse agregado con el condicional anterior se obtiene el slot
        slot = cuenta.slot_ultimo_pj_creado if slot is None else slot
        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}] CUENTA: slot definido: {slot} | usando_personaje: {cuenta.esta_jugando()} | cant_personaje: {cuenta.personajes_creados()}')

        # Se actualiza la información en la tabla Cuenta
        se_actualizo_db = self.upt_tabla(obj=cuenta,
                              campo={f'personaje_{slot}' : personaje.id_personaje, 
                                     'usando_personaje' : cuenta.esta_jugando(),
                                     'cant_personajes' : cuenta.personajes_creados()},
                              upt_object=False)
        if se_actualizo_db:
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] Se actualizo la Cuenta {cuenta.get_id_cuenta()} en la base de datos!')
        else:
            logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[{nombre_metodo}] No pudo actualizar la Cuenta {cuenta.get_id_cuenta()} en la base de datos!')
        
        return se_actualizo_db

    
    @log_separador(logger=logger)
    def __get_tabla__(self, obj : c.Cuenta | p.Personaje) -> str:
        '''Retorna la tabla correspondiente segun la clase del objeto recibido por parametro'''
        if isinstance(obj, c.Cuenta) or isinstance(obj, p.Personaje):
            return tbl.TBL_PERSONAJE.value if isinstance(obj, p.Personaje) else tbl.TBL_CUENTA.value
        else:
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'["__get_tabla__"] El objeto no es una Cuenta o un Personaje. Tipo: ({str(type(obj))})')
            self.desconectar()
            raise TypeError(f'ERROR ::: No se pudo detectar la tabla a insertar. {type(obj)}')
        

    @log_separador(logger=logger)
    def __upt_objeto__(self, obj:p.Personaje|c.Cuenta, campo:dict,
                        original_object:p.Personaje=None) -> bool:
        '''
        Actualiza el objeto con los campos proporcionados.
        En caso de falla se vuelve a su estado original y se retorna False.
        El parámetro original_object es la copia del objeto a modificarse.
        '''
        nombre_metodo = '__upt_objeto__'
        if not isinstance(campo, dict) or not isinstance(obj, (c.Cuenta, p.Personaje)):
            raise TypeError('ERROR ::: El objeto debe ser una Cuenta o un Personaje y el campo debe ser un diccionario')
        
        # Si no se pasó un objeto se crea
        if not original_object:
            original_object = obj.clonar()

        try:
            # Se actualiza el objeto
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}] El objeto debe actualizarse. El objeto ahora es: {obj}')
            for act_campo, nuevo_valor in campo.items():

                # Se almacena el Enum correspondiente para ciertos campos
                if act_campo in ['ubicacion', 'estado', 'raza']:
                    TIPO_ENUM = Maps if act_campo == 'ubicacion' \
                                     else (st if act_campo == 'estado' else ch)
                    nuevo_valor = TIPO_ENUM.obtener_enum_por_valor(nuevo_valor) 
                        
                # Se almacena el nuevo valor
                obj.__dict__[act_campo] = nuevo_valor

            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[{nombre_metodo}] El objeto fue actualizado. El objeto ahora es: {obj}')
            return True
        
        except Exception as e:
            # Se vuelve al estado original a la base de datos y a los objetos. También se escriben los logs.
            self.rollback(nombre_metodo=nombre_metodo, msg_error=f'[{type(e)}] | {e}', obj_restaurar=[obj, original_object])
            return False
        

    def __instancia_personaje_completo__(self, consulta) -> list[p.Personaje] | list:
        '''Dada una consulta que contiene información de personajes se retorna su versión en Objeto.'''
        nombre_metodo = '__instancia_personaje_completo__'

        def ya_se_encuentra_en_cache(id_personaje):
            return self._servidor.objeto_cargado_previamente(id=id_personaje,
                                                             buscar_en='personaje') if self.se_habilito_servidor() else False
        
        MSG_ERROR_CONSULTA = 'Debe pasarse una consulta que contiene Personajes. Debe estar en una lista.'
        CANT_COL_PERSONAJE = Schema.get_cant_col_personaje()

        if not isinstance(consulta, list):
            raise TypeError(MSG_ERROR_CONSULTA)
        
        HAY_PERSONAJE = len(consulta) > 0

        lista = []

        try:
            # Se asume que si hay mas consultas contienen las misma cantidad de columnas.
            TODAS_LAS_COL = len(consulta[0]) == CANT_COL_PERSONAJE
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}]: VALIDO: {HAY_PERSONAJE and TODAS_LAS_COL} | cant_PJS: {len(consulta)} | TODAS_LAS_COL: {len(consulta[0])}')

            # Se verifica si se paso un ServerManager
            HAY_SERVIDOR = self.se_habilito_servidor()
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'ServerManager:{HAY_SERVIDOR} | Tiene todas las columnas: {TODAS_LAS_COL} | Cantidad de PJS: {len(consulta)}')

            # Se recorre todos los registros de la consulta
            for x in consulta:
                if len(x) != CANT_COL_PERSONAJE:
                    raise InvalidCreateObject(f'La consulta no tiene la cantidad necesaria de columnas para generar un Personaje. El registro es {str(x)}')

                # Se obtiene el id_personaje
                id_personaje = x[0]

                # Se verifica si ya existe el objeto 
                if HAY_SERVIDOR and ya_se_encuentra_en_cache(id_personaje):
                    # En ese caso se recupera y se retorna
                    lista.append(self._servidor.get_objeto_en_cache(id_personaje))
                    logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'El Personaje {id_personaje} esta cargado en CACHE.')
                    continue

                # Caso contrario se crea el Personaje
                personaje =  p.Personaje(fake_data=False, cuenta=None, agregar_objeto=None,
                            id_personaje = x[0], 
                            id_cuenta = x[1],
                            estado = st.obtener_enum_por_valor(x[2]),
                            nombre = x[3],
                            raza = ch.obtener_enum_por_valor(x[4]),
                            nivel = x[5],
                            reset = x[6],
                            ubicacion = Maps.obtener_enum_por_valor(x[7]),
                            ban = x[8],
                            fecha_fin_penalizacion = datetime.strptime(x[9].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[9], str) else None,
                            fecha_creacion = datetime.strptime(x[10].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[10], str) else None,
                            fecha_inicio_sesion = datetime.strptime(x[11].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[11], str) else None,
                            fecha_ultima_desconexion = datetime.strptime(x[12].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[12], str) else None)
                
                # Se agrega al cache si hay una instancia ServerManager, en caso de error se lanza una excepción
                if HAY_SERVIDOR and not self._servidor.agregar_objeto_a_cache(personaje):
                    raise AddCacheServerManagerError(f'No se pudo agregar el objeto en ServerManager. id:{personaje.get_id_personaje()}') 
                
                lista.append(personaje)

        except Exception as e: 
            self.no_se_proceso_solicitud(nombre_metodo='__instancia_personaje_completo__', mensaje=e, retornar=None)

        return lista


    def __instancia_personaje_especifico__(self, consulta, campos):
        '''
        Retorna una lista de Personajes basada en una consulta inicializado con los valores de los campos especificados.
        El argumento campo debe ser un diccionario  que contiene como clave los nombre de las columnas y por valor la posicion de la columna en la consulta.
        '''
        raise DeprecationWarning('ERROR ::: El método __instancia_personaje_especifico__() quedó despreciado!')


    def __instancia_cuenta_especifica__(self, consulta, campos:dict):
        '''
        [DESPRECIADO]
        Retorna una lista de Cuentas basada en una consulta inicializado con los valores de los campos especificados.
        El argumento campo debe ser un diccionario  que contiene como clave los nombre de las columnas y por valor la posicion de la columna en la consulta.
        '''
        raise DeprecationWarning('ERROR ::: El método __instancia_cuenta_especifica__() quedó despreciado!')

    
    def __instancia_cuenta_completa__(self, consulta:list)-> list :
        ''' 
        Retorna una lista de Cuentas basados en una Consulta.
        Permite retornar todas las Cuentas que cumplen algún filtro pero que contienen TODAS las columnas.
        La lista retornada puede estar vacia.
        Si la instancia Driver se le proporcionó un ServerManager entonces se intenta recuperar previamente el objeto de la cache
         si este existe, caso contrario se crea la Cuenta y se carga a la cache del "servidor".
        '''
        def ya_se_encuentra_en_cache(id_cuenta):
            '''Se verifica si el objeto ya existe en la instancia ServerManager.'''
            return self._servidor.objeto_cargado_previamente(id=id_cuenta,
                                                             buscar_en='cuenta') if self.se_habilito_servidor() else False
        
        nombre_metodo = '__instancia_cuenta_completa__'
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=nombre_metodo)
        CANT_COL_CUENTA = Schema.get_cant_col_cuenta()

        if not isinstance(consulta, list) or (len(consulta)>0 and len(consulta[0]) < CANT_COL_CUENTA):
            raise ValueError(f'Debe pasar las {CANT_COL_CUENTA} propiedades necesarias para una Cuenta.')
        
        lista = []
        try:
            # Se verifica si se paso un ServerManager
            HAY_SERVIDOR = self.se_habilito_servidor()

            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[{nombre_metodo}] ServerManager:{HAY_SERVIDOR} | Cantidad de Cuentas: {len(consulta)}')

            # Se recorre todos los registros de la consulta
            for x in consulta:
                if len(x) < CANT_COL_CUENTA:
                    raise InvalidCreateObject(f'Se necesita pasar {CANT_COL_CUENTA} y se obtuvo: {len(x)}. El registro es: {x}')
                
                # Se obtiene su id_cuenta
                id_cuenta = x[0]
                # Se verifica si ya existe el objeto 
                if HAY_SERVIDOR and ya_se_encuentra_en_cache(id_cuenta):
                    # En ese caso se recupera y se retorna
                    lista.append(self._servidor.get_objeto_en_cache(id_cuenta))
                    logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje='Se recuperó la Cuenta de CACHE')
                    continue

                # Caso contrario se crea la cuenta
                cta =  c.Cuenta(fake_data=False,
                            id_cuenta = id_cuenta, 
                            usuario = x[1],
                            contraseña = x[2],
                            estado = st.obtener_enum_por_valor(x[3]),
                            ban = x[4],
                            personajes = {'personaje_1' : x[5],
                                        'personaje_2' : x[6],
                                        'personaje_3' : x[7],
                                        'personaje_4' : x[8],
                                        'personaje_5' : x[9]
                            },
                            cant_personajes = int(x[10]) if x[10] is not None else 0,
                            usando_personaje = bool(x[11]) if x[11] is not None else False,
                            fecha_creacion = datetime.strptime(x[12].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[12], str) else None,
                            fecha_inicio_sesion = datetime.strptime(x[13].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[13], str) else None,
                            fecha_ultima_desconexion = datetime.strptime(x[14].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[14], str) else None,
                            fecha_fin_penalizacion = datetime.strptime(x[15].split('.')[0], "%Y-%m-%d %H:%M:%S")  if isinstance(x[15], str) else None
                        )
                cta.slot_ultimo_pj_creado = cta.__get_ultimo_personaje_creado__()
                
                # Se agrega al cache si hay una instancia ServerManager
                if HAY_SERVIDOR and not self._servidor.agregar_objeto_a_cache(cta):
                    raise AddCacheServerManagerError(f'No se pudo agregar el objeto en ServerManager. id:{cta.get_id_cuenta()}')
                
                lista.append(cta)
                logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje='Se agrego Cuenta')
        except AddCacheServerManagerError | InvalidCreateObject | ValueError as e:   
            logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[{nombre_metodo}] {e}')

        except Exception as e: 
            logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pudo procesar la solicitud {str(type(e))} | Error: {str(e)}')

        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se procesó el método. Cantidad de elementos: {len(lista)}')
        return lista 
    


################ Métodos de validación, de transformación de ID a objetos asociados al mismo y restauración
    def validar(self, obj, tipo_esperado, throw_exc:bool=True) -> bool:
        '''
        Método para validar un objeto.
        El parámetro tipo_esperado pueder ser "cuenta", "id" o "personaje".
        En caso que sea un id se valida que cumpla con uuid4.
        '''

        if tipo_esperado not in ('cuenta', 'id', 'personaje'):
            raise ValueError('El tipo esperado debe ser "cuenta", "personaje" ó "id".')
        
        if tipo_esperado == 'id':
            return self.validar_id(id=obj, throw_exc=throw_exc)
        
        else:
            return self.se_paso_una_cuenta(cuenta=obj, verificar_id=True, 
                                           throw_exc=throw_exc) if tipo_esperado == 'cuenta' else \
                   self.se_paso_un_personaje(personaje=obj, verificar_id=True, 
                                             throw_exc=throw_exc) 


    def validar_id(self, id, throw_exc:bool=True) -> bool:
        '''
        Método encargado de válidar un ID.
        El parámetro throw_exc (True) establece si se lanza una excepción en caso de fallo o False.
        '''
        logger.enviar_mensaje(mensaje=f'[validar_id] id parámetro es: {id}', nivel='info', nivel_log=1)
        if not isinstance(id, str) or not verificar_uuid(uuid_str=id, throw_exc=throw_exc):
            logger.enviar_mensaje(mensaje=f'[validar_id] ID NO VALIDO!. [{type(id)} | valor: {id}]', nivel='error', nivel_log=1)
            return False
        logger.enviar_mensaje(mensaje=f'[validar_id] ID VALIDADO!', nivel='info', nivel_log=1)
        return True


    def forzar_objeto(self, obj, tipo:str, throw_exc:bool=True, **kwargs):
        '''
        Método para obtener un objeto si el mismo se trata de un Id.
        En caso que sea un objeto y del tipo deseado se retorna.
        El parámetro throw_exc establece que se lance una excepción en caso de no encontrar un objeto, caso contrario retorna False.
        Si quiere forzar una Cuenta y que en sus slots asociados sean de tipo Personaje pase el parámetro con_personaje=True.
        '''
        if tipo not in ('cuenta', 'personaje'):
            raise ValueError('[forzar_objeto] No se puede obtener un objeto si no se menciona el tipo deseado')
        
        objeto = self.__forzar_objeto_personaje__(personaje=obj) \
            if tipo == 'personaje' else self.__forzar_objeto_cuenta__(cuenta=obj, 
                                                                      con_personaje=kwargs.get('con_personaje', False))
        # No se encontro el objeto
        if throw_exc and objeto is False:
            raise ObjectNotFoundError('[forzar_objeto] No se pudo obtener el objeto!')

        # Se verifica que contenga un id de cuenta válido 
        if tipo == 'personaje': 
            self.validar(obj=objeto.get_id_cuenta(), tipo_esperado='id', throw_exc=True)        

        return objeto
    
    
    def verificar_existencia_tabla(self, tabla) -> bool | None:
        '''Comprueba si la tabla existe en la base de datos. En caso de error retorna None'''
        if tabla in (tbl.TBL_CUENTA, tbl.TBL_PERSONAJE, tbl.TBL_GUILD_INFO, tbl.TBL_GUILD_MEMBERS):
            tabla = tabla.value
        elif tabla not in (tbl.TBL_CUENTA.value, tbl.TBL_PERSONAJE.value, tbl.TBL_GUILD_INFO.value, tbl.TBL_GUILD_MEMBERS.value):
            return None
        
        try:
            self.cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{tabla}';")
            return self.cursor.fetchone() is not None  
        except Exception as e:
            logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[verificar_existencia_tabla] - No se pudo procesar la solicitud {str(type(e))} | Error: {str(e)}')
            print(f'ERROR ::: No se pudo procesar la solicitud: {str(e)}')
            return None


    def restaurar_objetos(self, backups:list) -> None:
        '''
        Se restaura los objeto modificados. 
        Los elemento de la lista deben tener el formato: [objeto_modificado, objeto_original].
        Se generan los logs pertinentes.
        '''
        # for objeto_modificado, objeto_original in backups:
        for objetos_restaurar in backups:
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'objeto_restaurar: [tam] {len(objetos_restaurar)} valor: {objetos_restaurar}')
            # # Se obtiene los objetos 
            objeto_modificado = objetos_restaurar[0] 
            objeto_original = objetos_restaurar[1]  

            # Se deja constancia en log
            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'El objeto a restaurar es: {objeto_modificado}')
            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'El objeto original es: {objeto_original}')

            # Se restaura
            objeto_modificado.copiar_estado_interno_de(objeto_original)
            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'El objeto restaurado es: {objeto_modificado}')


    def se_habilito_servidor(self) -> bool:
        '''Retorna si se instancio un ServerManger.'''
        return isinstance(self._servidor, ServerManager)
    

    def se_paso_una_cuenta(self, cuenta:c.Cuenta, verificar_id:bool=True, throw_exc=True) -> bool:
        '''
        Método encargado de retornar una instancia de válida. 
        El parámetro verificar_id asegura que ademas de la instancia también debe tener un id válido.
        '''
        if throw_exc:
            if not isinstance(cuenta, c.Cuenta):
                raise TypeError('ERROR ::: La cuenta no es de tipo Cuenta!')
            
            if verificar_id:
                return verificar_uuid(cuenta.get_id_cuenta(), throw_exc=True)
            
            return True
        else:
            return isinstance(cuenta, c.Cuenta) and verificar_uuid(cuenta.get_id_cuenta(), throw_exc=False) \
                        if verificar_id else isinstance(cuenta, c.Cuenta)
    

    def se_paso_un_personaje(self, personaje:p.Personaje, verificar_id:bool=True, throw_exc=True) -> bool:
        '''
        Método encargado de retornar una instancia de  válida. 
        El parámetro verificar_id asegura que ademas de la instancia también debe tener un id válido.
        '''
        if throw_exc:
            if not isinstance(personaje, p.Personaje):
                raise TypeError('ERROR ::: La personaje no es de tipo Personaje!')
            
            if verificar_id:
                verificar_uuid(personaje.get_id_cuenta(), throw_exc=True)
            
            return True
             
        return isinstance(personaje, p.Personaje) and verificar_uuid(personaje.get_id_personaje(), 
                                                                          throw_exc=False) \
                    if verificar_id else isinstance(personaje, p.Personaje)
    
############## Métodos setters
    @log_separador(logger)
    def set_borrar_personaje(self, personaje:p.Personaje, cuenta:c.Cuenta=None, **kwargs) -> bool:
        '''
        Cambia el estado del personaje a DELETE.
        Si los objetos fueron validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)
            cuenta = self.get_cuenta_por_id(personaje.get_id_cuenta()) if cuenta is None else cuenta

        if isinstance(cuenta, c.Cuenta):
            try:
                LIST_BACKUPS = [[cuenta, cuenta.clonar()], [personaje, personaje.clonar()]]
                ID_PJ = personaje.get_id_personaje()
                
                # Se obtiene el slot
                slot_pj = cuenta.get_slot_personaje_por_id(ID_PJ)
                
                if slot_pj is None:
                    logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[set_borrar_personaje] No se pudo obtener el slot del Personaje. ID: {ID_PJ}')
                    return False
                
                # Se elimina el personaje de la Cuenta
                ONLINE = personaje.esta_online()
                if cuenta.delete_pj(id_pj=ID_PJ, slot=slot_pj, esta_online=ONLINE):
                    # Se persiste la información en la tabla cuenta
                    if self.upt_tabla(obj=cuenta, campo={f'personaje_{slot_pj}' : None, 
                                                         'cant_personajes' : cuenta.personajes_creados(), # Se actualiza la nueva cantidad de PJ asociados
                                                         'usando_personaje' : False if ONLINE else cuenta.usando_personaje},
                                                         upt_object=False):
                        campos = {'estado' : 'DELETE'}

                        # Si esta Online entonces se debe actualizar la fecha de desconexión
                        if ONLINE:
                            campos['fecha_ultima_desconexion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        # Se elimina el personaje en la tabla de personaje
                        if self.upt_tabla(obj=personaje, campo=campos, upt_object=False):
                            # Para ser coherente en el objeto se actualiza la información
                            if ONLINE:
                                personaje.fecha_ultima_desconexion = campos['fecha_ultima_desconexion']
                            personaje.estado = st.DELETE 
                            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'El Personaje {ID_PJ} fue eliminado de la Cuenta y de la base datos.')

                            # Si el Personaje esta en una guild o es su master se elimina
                            self.set_eliminar_personaje_de_guild(personaje=personaje, verificar_objetos=False)

                            return True
                        else:
                            raise BrokenPipeError(f'ERROR ::: No se pudo eliminar el personaje con id: {personaje.get_id_personaje()}')
                    else:
                        raise BrokenPipeError(f'ERROR ::: No se pudo actualizar la eliminación del personaje en la cuenta con id: {cuenta.get_id_cuenta()}')
                    
            except Exception as e:
                # Se vuelve al estado original a la base de datos y a los objetos. También se escriben los logs.
                self.rollback(nombre_metodo='set_borrar_personaje', msg_error=f'[{type(e)}] | {e}', obj_restaurar=LIST_BACKUPS)
                return False

        logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pudo obtener la cuenta del personaje {personaje.get_id_personaje()}')
        return False
            

    def set_crear_tablas_iniciales(self, mostrar_msg=True) -> None:
        '''
        Método que crea las tablas iniciales 'tbl_personaje', 'tbl_cuenta', 'tbl_guild_members' y tbl_guild_info.
        El parámetro mostrar_msg permite que se imprima la información en la terminal.
        '''
        logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'[set_crear_tablas_iniciales] Iniciando proceso de la creación de las tablas iniciales...')
        
        # Schema.get_schema_<tabla>() retorna el DDL para crear el esquema da la tabla
        # La clase Schema esta definida en /utils/Schema.py
        sql_create_tbl_personaje = Schema.get_schema_personaje()
        sql_create_tbl_cuenta = Schema.get_schema_cuenta() 
        sql_create_tbl_guild_info = Schema.get_schema_guild_info() 
        sql_create_tbl_guild_member = Schema.get_schema_guild_members() 

        try:
            # Lista que contiene tuplas con el formato (nombre_tabla, DDL_SQL)
            TABLAS = [(tbl.TBL_CUENTA.value, sql_create_tbl_cuenta, tbl.TBL_CUENTA), 
                      (tbl.TBL_PERSONAJE.value, sql_create_tbl_personaje, tbl.TBL_PERSONAJE),
                      (tbl.TBL_GUILD_MEMBERS.value, sql_create_tbl_guild_member, tbl.TBL_GUILD_MEMBERS), 
                      (tbl.TBL_GUILD_INFO.value, sql_create_tbl_guild_info, tbl.TBL_GUILD_INFO)
                      ]

            for nombre, SQL, tabla in TABLAS:
                if not self.verificar_existencia_tabla(tabla):
                    self.cursor.execute(SQL)
                    if mostrar_msg:
                        print(f'INFO ::: Tabla {nombre} creada!')
                    logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'Tabla {nombre} creada!')
                else:
                    if mostrar_msg:
                        print(f'INFO ::: La tabla {nombre} ya fue creada!')
                    logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'La tabla {nombre} ya fue creada!')

        except Exception as e:
            # Se vuelve al estado original a la base de datos y a los objetos. También se escriben los logs.
            self.rollback(nombre_metodo='set_borrar_personaje', msg_error=f'[{type(e)}] | {e}', obj_restaurar=None)


    @log_separador(logger)
    def set_cuenta(self, cuenta:c.Cuenta, **kwargs) -> bool:
        '''
        Persite la información de un objeto de tipo Cuenta en la tabla tbl_cuenta.
        Si la Cuenta fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        # Se valida que sea una Cuenta con un ID válido
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=cuenta, tipo_esperado='cuenta', throw_exc=True)

        try:
            # Se inserta el objeto y se genera los logs pertinentes
            self.execute(query=f"INSERT INTO {tbl.TBL_CUENTA.value} VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         es_consulta=False,
                         fetch_one=False,
                         parametros=
                            (cuenta.get_id_cuenta(), 
                             cuenta.get_usuario(), 
                             cuenta.contraseña,
                             cuenta.get_estado(valor_directo=True), 
                             cuenta.esta_baneado(),
                             cuenta.get_personaje(slot=1, solo_id=True),
                             cuenta.get_personaje(slot=2, solo_id=True),
                             cuenta.get_personaje(slot=3, solo_id=True),
                             cuenta.get_personaje(slot=4, solo_id=True),
                             cuenta.get_personaje(slot=5, solo_id=True),
                             cuenta.personajes_creados(),
                             cuenta.esta_jugando(),
                             cuenta.get_creacion(),
                             cuenta.get_inicio_sesion(),
                             cuenta.get_ultimo_ingreso(),
                             cuenta.get_penalizacion()
                            )
                    )

            # Se agrega la información a cache
            self.agregar_obj_cache(obj=cuenta)

            return True
        except Exception as e:
            self.rollback(nombre_metodo='set_cuenta', msg_error=f'[{type(e)}] | {e}', obj_restaurar=None)
            return False

    
    @log_separador(logger)
    def set_personaje(self, 
                      personaje : p.Personaje, 
                      cuenta:c.Cuenta=None,
                      **kwargs) -> bool:
        '''
        Persiste la información de un Personaje en la base de datos.
        Si el Personaje ya existe en la base de datos entonces retorna Falso.
        Si la Cuenta en tbl_cuenta o en el objeto no tienen un slot disponible entonces el Personaje no se establece y retorna Falso
        Si la información de SLOT del objeto y en la base de datos son distinta retorna una excepción.
        Si los objetos fueron validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        
        Requerimientos:
            + La Cuenta a asociar debe existir en la tbl_cuenta.
        '''
        def personaje_persistido(id_personaje):
            '''Retorna si el Personaje existe en la base de datos en la tabla tbl_personaje.'''
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[personaje_persistido]')
            consulta = self.execute(query=f"SELECT id_personaje FROM {tbl.TBL_PERSONAJE.value} WHERE id_personaje='{id_personaje}'",
                                    es_consulta=True, fetch_one=True) 
            return consulta is not None
        

        def cuenta_persistida(id_cuenta):
            '''Verifica que la Cuenta exista en la Base de Datos en la tabla tbl_cuenta.'''
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[cuenta_persistida]')
            consulta = self.execute(query=f'''SELECT id_cuenta FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta="{id_cuenta}"''', 
                                    es_consulta=True, fetch_one=True)  
            return consulta is not None

        
        def personaje_persistido_en_cuenta(id_cuenta, id_personaje):
            '''Verifica si el Personaje a fue almacenado en la Cuenta (tbl_cuenta)'''
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[personaje_persistido_en_cuenta] Verificando si el mismo existe')
            consulta = self.execute(query=f'''SELECT id_cuenta FROM {tbl.TBL_CUENTA.value} 
                                           WHERE id_cuenta="{id_cuenta}" 
                                            AND (personaje_1 ="{id_personaje}" OR
                                                personaje_2 ="{id_personaje}" OR
                                                personaje_3 ="{id_personaje}" OR
                                                personaje_4 ="{id_personaje}" OR
                                                personaje_5 ="{id_personaje}")''',
                                    es_consulta=True, fetch_one=True) 
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[personaje_persistido_en_cuenta] Resultado: {consulta is not None}')
            return consulta is not None
        

        def actualizar_si_cant_personajes_esta_desactualizado(cuenta:c.Cuenta):
            '''Actualiza el campo cant_personajes de tbl_cuenta si el mismo esta desactualizado.'''
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[actualizar_si_cant_personajes_esta_desactualizado]')
            ID_CUENTA = personaje.get_id_cuenta()
            CANT_PJS_DB : tuple | None = self.execute(query=f"SELECT cant_personajes FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = '{ID_CUENTA}'",
                                                      es_consulta=True, fetch_one=True)
            if CANT_PJS_DB is None:
                raise QueryResponseEmptyError(f'No se pudo obtener la cantidad de personajes asociados en el id {ID_CUENTA}')
            
            CANT_PJS_DB = CANT_PJS_DB[0]
            
            # Se actualiza si los personajes asociados de la cuenta son ditintos en la base de datos y el objeto.
            if CANT_PJS_DB != cuenta.personajes_creados() and not self.upt_tabla(obj=cuenta, 
                                                                                campo={'cant_personajes' : 
                                                                                       cuenta.personajes_creados()}):
                    raise UpdateObjectError('ERROR ::: No se pudo actualizar la cantidad de Personajes!') 


        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)
        
        # Si es un Personaje
        if isinstance(personaje, p.Personaje):
            ID_CUENTA = personaje.get_id_cuenta()
            ID_PERSONAJE = personaje.get_id_personaje()

            # Se verifica que no este en la base de datos
            if personaje_persistido(ID_PERSONAJE):
                raise PreviouslyCreatedObjectError(f'El Personaje ya existe en la base de datos.')
            
            # Se obtiene Cuenta
            cuenta = self.forzar_objeto(obj=ID_CUENTA, tipo='cuenta', throw_exc=True) if cuenta is None else cuenta

            # Se crea una copia FIEL del objeto para utilizarla como Backup en caso de falla y reestablecer los valores
            LIST_BACKUPS = [[personaje, personaje.clonar()], [cuenta, cuenta.clonar()]] 

            try:
                # No existe la Cuenta en la base de datos
                if not cuenta_persistida(ID_CUENTA):
                    raise ObjectNotCreatedError('La cuenta no fue persistida previamente')
                    
                # Se agrega el Personaje a la Cuenta si el mismo no existe. En caso de error retorna False
                if not cuenta.get_slot_personaje_por_id(ID_PERSONAJE) and not cuenta.add_pj(personaje=personaje):
                    raise AddCharacterError(f'No se pudo agregar el personaje {ID_PERSONAJE} a la Cuenta {cuenta.get_id_cuenta()}')
                    
                # Se inserta el objeto y se genera los logs pertinentes
                self.execute(query=f"INSERT INTO {tbl.TBL_PERSONAJE.value} VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            es_consulta=False,
                            fetch_one=False,
                            parametros=( 
                                personaje.get_id_personaje(),
                                personaje.get_id_cuenta(),
                                personaje.get_estado(valor_directo=True),
                                personaje.get_nombre(),
                                personaje.get_raza(valor_directo=True),
                                personaje.get_nivel(),
                                personaje.get_reset(),
                                personaje.get_ubicacion(valor_directo=True),
                                personaje.esta_baneado(),
                                personaje.get_penalizacion(),
                                personaje.get_creacion(),
                                personaje.get_inicio_sesion(),
                                personaje.get_ultimo_ingreso() 
                                )
                )
                            
                # Se verifica que el Personaje no exista en algun slot de alguna cuenta en tbl_cuenta, esto puede pasar si erroneamente se hizo
                # cuenta=Cuenta(...)
                # pj=Personaje(...,cuenta=cuenta, agregar_objeto='id') 
                # set_cuenta(cuenta) 
                # Haciendo que cuenta tenga asignado el ID del Personaje en un slot
                # entonces, al hacer set_personaje(pj, cuenta) se agregaria en otro slot el mismo Personaje y ahora se persistiria en la tabla tbl_personaje
                # En versiones fúturas se eliminará la opción de agregar PJ a una Cuenta así, para evitar estos problemas.
                if not personaje_persistido_en_cuenta(id_cuenta=personaje.get_id_cuenta(), id_personaje=personaje.get_id_personaje()):
                    logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Verificando que el ID del Personaje este asociado en la Cuenta.')
                    # Se agrega la información a la Cuenta en la base de datos
                    if not self.__set_personaje_a_cuenta__(personaje=personaje, 
                                                           cuenta=cuenta,
                                                           verificar_objetos=False
                                                           ): 
                        raise AddCharacterError('No se pudo asociar el Personaje a la Cuenta en la db. Volviendo a estado original...') 
    
                # Si es necesario se actualiza la cantidad de personajes asociados 
                actualizar_si_cant_personajes_esta_desactualizado(cuenta)

                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se estableció el Personaje con éxito!')

                # Se agrega la información a cache
                self.agregar_obj_cache(obj=personaje)

                return True
        
            except Exception as e:
                # Se vuelve al estado original a la base de datos y a los objetos. También se escriben los logs.
                self.rollback(nombre_metodo='set_personaje', msg_error=f'[{type(e)}] | {e}', obj_restaurar=LIST_BACKUPS)
                return False

        return False
    
    @log_separador(logger)
    def set_guild(self, personaje:p.Personaje, **kwargs) -> bool:
        '''
        Método encargado de crear una guild. 
        Si el personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        
        Solo puede crearse una guild si el personaje:
        - Esta Online
        - No tiene otra guild.
        - Tiene mas de 50 reset.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        # Se verifica si esta Online
        if not personaje.esta_online():
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'El personaje no esta Online')
            return False
        
        # Se verifica si esta en una guild
        if self.get_guild_de_personaje(personaje=personaje, recibir='id', verificar_objetos=False) is not None:
            print(f'El personaje {personaje.get_id_personaje()} pertenece a una guild. Debe abandonarla para crear una!')
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'El personaje {personaje.get_id_personaje()} pertenece a una guild. Debe abandonarla para crear una!')
            return False
        
        # Se verifica si tiene el nivel suficente
        if personaje.get_reset() < 50:
            print('No se puede crear una guild si tienes menos de 50 reset!')
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'No se puede crear una guild si tienes menos de 50 reset!')
            return False
        
        try:
            id_guild = str(self.fake.uuid4())
            # Para simplificar todos los jugadores utilizan su nombre como nombre de clan
            nombre_guild = personaje.get_nombre()

            # Se crea la guild
            self.execute(query=f'INSERT INTO {tbl.TBL_GUILD_INFO.value} VALUES (?, ?, ?)', # (id_guild, nombre_guild, id_master)
                         parametros=(id_guild, nombre_guild, personaje.get_id_personaje()),
                         es_consulta=False,
                         fetch_one=False)
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Se creó con éxito la guild {id_guild}')
            
            # Se agrega el personaje como miembro
            self.execute(query=f'INSERT INTO {tbl.TBL_GUILD_MEMBERS.value} VALUES (?, ?)', # (id_guild, id_miembro)
                        parametros=(id_guild, personaje.get_id_personaje()),
                        es_consulta=False,
                        fetch_one=False)
            
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Se agregó el personaje {personaje.get_id_personaje()} a la guild!')
            #self.commit()
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se creo con éxito la guild {nombre_guild}')
            return True
        
        except Exception as e:
            # En caso de fallo se vuelve todo al estado original
            self.rollback(nombre_metodo='set_guild', msg_error=f'{type(e)} | {e}', obj_restaurar=None)
            return False


    @log_separador(logger)
    def set_nivel(self, personaje:p.Personaje, nivel:int, force = False, **kwargs) -> bool:
        '''
        Establece un nivel determinado a un personaje.
        La variable force permite no verificar el nivel a asignar, permitiendo asignar valores irreales.
        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'Se actualiza el objeto del Personaje! ID: {personaje.get_id_personaje()} nivel_actual: {personaje.get_nivel()} nivel objetivo: {nivel} force: {force}')
        backup_lvl = personaje.get_nivel()
        # Modifica el objeto
        if personaje.__set_nivel__(nivel=nivel, force=force):
            if self.upt_tabla(obj=personaje, 
                              campo={'nivel' : abs(nivel)}, 
                              upt_object=False):
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se establecio el nivel con éxito!. Nivel: {personaje.get_nivel()} (Exito: {nivel==personaje.get_nivel()})')
                return True
            else:
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'No se pudo actualizar el objeto!.  nivel_actual: {personaje.get_nivel()} nivel objetivo: {nivel}')
                personaje.nivel = backup_lvl
                return False
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'El objeto no superó el método __set_nivel__().  nivel_actual: {personaje.get_nivel()} nivel objetivo: {nivel}')
        return False
        

    @log_separador(logger=logger)
    def set_ban(self, personaje:p.Personaje, tiempo=None, **kwargs) -> bool:
        '''
        Banea a un personaje.
        Si no se pasa un tiempo de penalización entonces se calcula de forma aleatoria.
        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        backup = personaje.clonar()
        # aplicar_ban modifica el objeto, también gestiona el valor de tiempo
        if personaje.aplicar_ban(tiempo):
            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'Se aplico el ban al objeto')    
            if not self.upt_tabla(obj=personaje, campo={'ban' : 1, 
                                                        'fecha_fin_penalizacion' : personaje.fecha_fin_penalizacion if tiempo is None else tiempo, 
                                                        'estado' : st.BAN.value, 
                                                        'fecha_ultima_desconexion' : personaje.fecha_ultima_desconexion,
                                                        }, upt_object=False):
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'No se pudo actualizar la base de datos.')
                self.restaurar_objetos([personaje, backup])
                return False
            
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se bloqueo el Personaje con éxito')
            return True
        
        logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'El Personaje no superó aplicar_ban()')
        return False

    
    # @requiere_personaje_valido(logger)
    @log_separador(logger=logger)
    def set_unban(self, personaje:p.Personaje|str, force=False, **kwargs) -> bool: 
        '''
        Desbanea a un Personaje si pasó la fecha de penalización. El parámetro force desbloquea el Personaje cumpla o no la condición.
        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''

        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[set_unban] se paso validacion pj es: {personaje}')
        backup = personaje.clonar()

        # eliminar_ban() modifica el objeto.
        if personaje.eliminar_ban(force=force):
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[set_unban] Desbloqueando a: {personaje}')

            if not self.upt_tabla(obj=personaje, 
                        campo={'estado' : st.OFFLINE.value, 
                               'ban' : 0, 
                               'fecha_fin_penalizacion' : None}, 
                        upt_object=False):
                self.restaurar_objetos([personaje, backup]) 
                logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'[set_unban] No se pudo actualizar la base de datos. Objeto Final (restaurado): {personaje}')
                return False            

            else: 
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[set_unban] Se desbloqueo el personaje con éxito!')
                return True            
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[set_unban] No se pudo eliminar el ban!')
        return False


    @log_separador(logger=logger)
    def set_reset(self, 
                  personaje : p.Personaje|str, 
                  reset:int, 
                  force=False,
                  **kwargs) -> bool:
        '''
        Establece una cantidad de reset especificada a un Personaje en la base de datos.
        Si se establece el upt_object=True también se actualiza el objeto.
        El parámetro force permite establecer cualquier valor de reset (entero)
        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        Nota:
            + Si reset es negativo entonces se toma el valor absoluto del mismo.
            + Si reset no es entero entonces se devuelve False.
            + Si el parámetro force es True y el nivel del Personaje no es mayor o igual a 400 al hacer reset el Personaje CONSERVA su nivel.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        backup = personaje.clonar()
        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Actualizando cantidad de reset a: {personaje}')
        if personaje.__set_reset__(reset=reset, force=force):
            campo = {'reset' : personaje.get_reset(), 
                     'nivel' : personaje.get_nivel() 
                    }
            if not self.upt_tabla(obj=personaje, campo=campo, upt_object=False):
                self.restaurar_objetos([personaje, backup])
                logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pudo actualizar la base de datos. Objeto Final (restaurado): {personaje}')
                return False
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se establecio el reset con éxito!')
            return True
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'No se estableció el reset. Posiblemente nivel inecesario o argumento inválido.')
        return False


    @log_separador(logger=logger)    
    def set_ubicacion(self, personaje:p.Personaje, mapa, force=False, **kwargs) -> bool: 
        '''
        Establece la ubicación de un Personaje.
        El parámetro force True asigna el personaje a cualquier mapa sin necesidad de tener el nivel necesario.
        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.   
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        backup = personaje.clonar()
        if not isinstance(mapa, Maps):
            mapa = Maps.obtener_enum_por_valor(mapa)

        if personaje.cambiar_ubicacion(mapa=mapa, force=force):
            logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'Se cambió la ubicacion en el Personaje {personaje.get_id_personaje()}')
            if not self.upt_tabla(obj=personaje, 
                              campo={'ubicacion' : mapa.value}, 
                              upt_object=False):
                logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pudo actualizar la tabla del personaje: {personaje.get_id_personaje()}')
                personaje.copiar_estado_interno_de(backup)
                return False
            
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se cambio la ubicación con éxito')
            return True
        
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'No se cambió la ubicación en el objeto con el método cambiar_ubicacion()')
        return False
        

    def set_iniciar_sesion(self, obj:c.Cuenta|p.Personaje) -> bool: 
        '''
        Inicia sesión de una Cuenta o de una Cuenta y un Personaje.
        Tener en cuenta que si se pasa un Personaje y el parámetro upt_object el mismo inicia la sesión de la Cuenta  en la Base de Datos;
        pero no actualizará ningún objeto Cuenta (ya que no se pasa por parámetro), el objeto Personaje si es actualizado.
        '''
        return self.__set_estado_sesion__(obj, estado_nuevo=st.ONLINE) 


    def set_cerrar_sesion(self, obj:c.Cuenta|p.Personaje) -> bool: 
        '''
        Cierra sesión del objeto pasado por parámetro.
        Si es una Cuenta también se verifica que todos los Personajes queden en Offline.
        El parámetro upt_object en True establece la persistencia de la información en el objeto.
        '''
        return self.__set_estado_sesion__(obj, estado_nuevo=st.OFFLINE)


    def upt_tabla(self, obj : c.Cuenta|p.Personaje, campo : dict, upt_object:bool=False) -> bool:
        '''
        Actualiza la tabla segun los campos correspondientes.
        Si el proceso se realizo correctamente se retorna True, caso contrario, False.
        IMPORTANTE: en los campos no debe pasar el id de la Cuenta o el id del Personaje, los mismos
        son obtenidos del argumento 'obj'

        Parametros
        ----------
        obj : Cuenta | Personaje
            Que se le aplicara los valores correspondidos a la variable campo.

        campo : dict
            Diccionario correspondiente a los campos a modificar y su nuevo valor.

        upt_object : bool
            Si es True establece que los valores actualizados tambien se vean reflejado en el objeto.
            Caso contrario solo se actualiza la tabla pero no se actualiza el objeto.
        '''

        # Se obtiene la tabla correspondiente al tipo de dato pasado por parámetro
        tabla = self.__get_tabla__(obj)

        # ID del objeto
        id = obj.get_id_cuenta() if tabla == 'tbl_cuenta' else obj.get_id_personaje()

        # Se filtra los campos inválidos
        campos_validos = {clave: valor for clave, valor in campo.items() if __validar_campo__(clave)}

        # Se construye la parte SET de la consulta SQL
        campos_valor = ', '.join([f"{clave} = ?" for clave in campos_validos.keys()])

        # Se construye una lista de los valores a actualizar
        valores = list(campos_validos.values())

        # Se agrega el ID de la cuenta al final de los valores
        valores.append(id)

        # Se genera la clausura WHERE
        condicion = 'id_cuenta = ?'if tabla=='tbl_cuenta' else 'id_personaje = ?'

        # Se construye y ejecuta la consulta SQL
        query = f'UPDATE {tabla} SET {campos_valor} WHERE {condicion}'
        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[upt_tabla] query final: {query}')

        backup = obj.clonar()

        try:
            # Se actualiza primero el objeto, en caso que falle no se persiste la información (en la db) y se vuelve al estado original al objeto
            if upt_object:
                logger.enviar_mensaje(nivel='info', nivel_log=2, mensaje=f'Se inicia el proceso de actualización del objeto.')
                # Se actualiza el objeto 
                if not self.__upt_objeto__(obj=obj, campo=campo, original_object=backup): 
                    logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pudo actualizar el objeto.')
                    return False
                
            self.execute(query=query, es_consulta=False, fetch_one=False, parametros=valores)
            return True
        except Exception as e:
            self.rollback(nombre_metodo='upt_tabla', msg_error=f'[{type(e)}] | {e}', obj_restaurar=[[obj, backup]])
            return False

####### Métodos get
    @log_separador(logger)
    def get_id_cuenta_aleatoria(self, online:bool = False) -> str | None:
        '''
        Retorna un ID aleatorio de una cuenta, puede especificarse si debe estar Online o no.
        Por defecto el parametro online es False.
        '''
        if not isinstance(online, bool):
            online = False

        estado_sesion = st.ONLINE.value if online else st.OFFLINE.value

        try:
            QUERY = f'SELECT id_cuenta FROM {tbl.TBL_CUENTA.value} WHERE estado = "{estado_sesion}" ORDER BY RANDOM() LIMIT 1' 
            resultado = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_id_cuenta_aleatoria', mensaje=e, retornar=None)
        
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[get_id_cuenta_aleatoria] el resultado es: {str(resultado)}')
        return resultado[0] if resultado is not None else None
    

    # @validar_id(logger=logger, parametro_a_validar='id_cuenta', puede_ser_objeto=True)
    @log_separador(logger)
    def get_id_personaje_aleatorio(self, id_cuenta=None, online:bool = True) -> str | None:
        '''
        Retorna un ID aleatorio perteneciente a un Personaje. 
        El parametro online permite filtrar por Personajes conectados.
        Si se pasa un ID (o su versión en objeto) perteneciente a una Cuenta devolvera un personaje aleatorio de la misma.
        En caso de no encontrar un personaje retorna None.
        No retorna Personajes con un estado Bloqueado.

        Parametros
        ---------
        id_cuenta : str | Cuenta
            Id de la cuenta que se utilizará para devolver el ID de aleatorio de alguno de sus personajes.
            Por defecto es None
        online : bool
            Especifica si el personaje tiene que estar Online.
            Por defecto es True
        '''
        # Se valida el ID en caso que no sea un ID válido genera una excepción    
        if id_cuenta is not None:
            id_cuenta = id_cuenta.get_id_cuenta() if isinstance(id_cuenta, c.Cuenta) else id_cuenta
            self.validar(obj=id_cuenta, tipo_esperado='id', throw_exc=True) 

        ESTADO = st.ONLINE.value if online else st.OFFLINE.value
        CONDICION = f'estado = "{ESTADO}"' if id_cuenta is None else f'estado = "{ESTADO}" AND id_cuenta = "{id_cuenta}"'

        try:
            QUERY = f'SELECT id_personaje FROM {tbl.TBL_PERSONAJE.value} WHERE {CONDICION} ORDER BY RANDOM()'
            resultado = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_id_personaje_aleatorio', mensaje=e, retornar=None)
        
        return resultado[0] if resultado is not None else None  


    @log_separador(logger)
    def get_guild_de_personaje(self, personaje:p.Personaje, recibir:str='id', **kwargs) -> str | None:
        '''
        Método encargado de retornar la guild pertenecietne al personaje. Si no existe se retorna None.

        El parámetro recibir define si se retorna el id o el nombre de la guild. 
        Sus valores son: 'id' o 'nombre'. Por defecto es 'id'.

        Si el Personaje fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        # En caso que no se defina el tipo de retorno por defecto será 'id'
        if not isinstance(recibir, str) or recibir not in ['nombre', 'id']:
            recibir = 'id'

        try:
            CLAUSURA_SELECT = 'nombre_guild' if recibir == 'nombre' else 'id_guild'
            QUERY = f"SELECT {CLAUSURA_SELECT} FROM {tbl.TBL_GUILD_MEMBERS.value} WHERE id_miembro = '{personaje.get_id_personaje()}'"

            resultado = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
            return resultado[0] if resultado is not None else None

        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_guild_de_personaje', mensaje=e, retornar=None)


    # @validar_id(logger=logger, parametro_a_validar='id_guild', puede_ser_objeto=False)
    @log_separador(logger=logger)
    def get_id_master_guild(self, id_guild:str, **kwargs) -> str|None:
        '''
        Método encargado de retornar el id del miembro master de la guild solicitada.
        Si la id fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificarla nuevamente.
        '''
        # Se valida el ID en caso que no sea un ID válido genera una excepción    
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_guild, tipo_esperado='id', throw_exc=True)

        try:
            QUERY = f"SELECT id_master FROM {tbl.TBL_GUILD_INFO.value} WHERE id_guild = '{id_guild}'"
            resultado = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
            return resultado[0] if resultado is not None else None
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_id_master_guild', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_list_personajes_sin_guild(self, online:bool=True, aleatorio:bool=True, limit=None) -> p.Personaje | list[p.Personaje]:
        '''
        Método encargado de retornar una lista de Personajes sin guild (clan).
        Con el parámetro online se define que el Personaje este jugando.
        Con el parámetro aleatorio se define que sea uno o más Personaje/s aleatorio/s.
        Con el parámetro limit se define la cantidad a retornar. Puede ser None (todos), 1 (retorna el objeto Personaje) o más.
        '''

        if not isinstance(online, bool):
            online = True

        if limit is not None and not isinstance(limit, int):
            limit=1

        if not isinstance(aleatorio, bool):
            aleatorio=True

        ESTADO = st.ONLINE.value if online else st.OFFLINE.value 
        SUBQUERY = f"SELECT id_miembro FROM {tbl.TBL_GUILD_MEMBERS.value}"
        CLAUSURA_RANDOM = "ORDER BY Random()" if aleatorio else ""
        CLAUSURA_LIMIT = ";" if limit is None else f"limit {limit}"
        QUERY = f"SELECT DISTINCT * FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{ESTADO}' and id_personaje not in ({SUBQUERY}) {CLAUSURA_RANDOM} {CLAUSURA_LIMIT}"

        try:
            resultado = self.get_list_personajes_por_consulta_especifica(
                            self.execute(query=QUERY, es_consulta=True, fetch_one=False)
                        )
            return resultado[0] if isinstance(resultado, list) and len(resultado)>0 and limit == 1 else resultado 
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personajes_sin_guild', mensaje=e, retornar=[])


    @log_separador(logger)
    def get_personaje_sin_guild(self, online:bool=True, aleatorio=True) -> p.Personaje | None:
        '''Método encargado de retornar un Personaje sin guild'''
        resultado = self.get_list_personajes_sin_guild(limit=1, online=online, aleatorio=aleatorio)
        return resultado if isinstance(resultado, p.Personaje) else None
    

    @log_separador(logger)
    def get_list_personajes_miembros_guild(self, id_guild, **kwargs) -> list[p.Personaje] | list[None]:
        '''
        Método encargado de retornar los miembros de una guild.
        Si el id fue validado anteriomente puede pasar el parámetro verificar_objetos=False para evitar verificar los objetos.
        '''

        # Se valida el ID en caso que no sea un ID válido genera una excepción    
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_guild, tipo_esperado='id', throw_exc=True)

        try:
            # Se crea una subquery para encontrar los miembros de la guild
            SUBQUERY = f"SELECT id_miembro FROM {tbl.TBL_GUILD_MEMBERS.value} WHERE id_guild = '{id_guild}'"
            QUERY = f"SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE id_personaje in ({SUBQUERY})"
            return self.get_list_personajes_por_consulta_especifica(
                    self.execute(query=QUERY, 
                                 es_consulta=True, 
                                 fetch_one=False)
                )

        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personajes_miembros_guild', mensaje=e, retornar=[])


    def verificar_existencia_guild_por_id(self, id_guild, **kwargs) -> bool:
        '''Retorna si una id_guild existe según un id'''

        # Se valida el ID en caso que no sea un ID válido genera una excepción    
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_guild, tipo_esperado='id', throw_exc=True)

        try:
            QUERY = f"SELECT * FROM {tbl.TBL_GUILD_INFO.value} WHERE id_guild = '{id_guild}'"
            return self.execute(query=QUERY, es_consulta=True, fetch_one=False) is not None

        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='verificar_existencia_guild_por_id', mensaje=e, retornar=False)


    def get_id_guild_aleatoria(self) -> str | None:
        '''Método que retorna la id de una guild de forma aleatoria.'''
        try:
            QUERY = f"SELECT * FROM {tbl.TBL_GUILD_INFO.value} ORDER BY Random() limit 1"
            id_guild = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
            return id_guild[0] if id_guild is not None else None
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_id_guild_aleatoria', mensaje=e, retornar=None)


    @log_separador(logger)    
    def set_personaje_a_guild(self, personaje:p.Personaje, id_guild, **kwargs) -> bool:
        '''Método encargado de agregar un Personaje (no master) a una guild.'''

        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)
            self.validar(obj=id_guild, tipo_esperado='id', throw_exc=True)

        try:
            ID_PJ = personaje.get_id_personaje()
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Intentando agregar el Personaje:{ID_PJ} a la Guild: {id_guild}')

            # Se verifica si la guild existe o si el personaje ya esta en una guild
            if not self.verificar_existencia_guild_por_id(id_guild=id_guild, 
                                                          verificar_objetos=False) \
                or self.get_guild_de_personaje(personaje=personaje, 
                                               recibir='id', 
                                               verificar_objetos=False) is not None:
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[set_personaje_a_guild] La guild no existe o el Personaje se encuentra en una guild.')
                return False
            
            QUERY = f'INSERT INTO {tbl.TBL_GUILD_MEMBERS.value} VALUES (?, ?)'
            self.execute(query=QUERY, es_consulta=False, fetch_one=False, parametros=(id_guild, ID_PJ))
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'[set_personaje_a_guild] Se agregó con éxito el Personaje {ID_PJ} a la id_guild: {id_guild}')
            return True

        except Exception as e:
            self.rollback(nombre_metodo='set_personaje_a_guild', msg_error=f'[{type(e)}] | {e}', obj_restaurar=None)
            return False


    @log_separador(logger)  
    def set_eliminar_personaje_de_guild(self, personaje:p.Personaje, **kwargs) -> bool:
        '''Método encargado de eliminar un personaje de una guild.'''
        if kwargs.get('verificar_objetos', True):
            personaje = self.forzar_objeto(obj=personaje, tipo='personaje', throw_exc=True)

        try:
            # Se obtiene el id de la guild que pertenece
            id_guild = self.execute(query=f"SELECT id_guild FROM {tbl.TBL_GUILD_MEMBERS.value} WHERE id_miembro = '{personaje.get_id_personaje()}'", 
                                    es_consulta=True, fetch_one=True) 
            
            # Se verifica si efectivamente esta en una guild
            if id_guild is None:
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'El personaje {personaje.get_id_personaje()} no esta en una guild!')
                return False
            
            id_guild = id_guild[0]
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'La Id de la guild es: {id_guild}')
            
            # Se verifica si es master de la guild
            if self.get_id_master_guild(id_guild=id_guild, verificar_objetos=False) == personaje.get_id_personaje():
                logger.enviar_mensaje(mensaje=f'El personaje a eliminar es el master de la guild. Eliminando toda la guild...', nivel_log=2, nivel='info')
                # Entonces se elimina toda la guild, incluido sus miembros
                return self.set_eliminar_guild(id_guild=id_guild, verificar_objetos=False)
            else: # solo es un miembro
                QUERY = f"DELETE FROM {tbl.TBL_GUILD_MEMBERS.value} WHERE id_miembro = '{personaje.get_id_personaje()}'"
                self.execute(query=QUERY, es_consulta=False, fetch_one=False)
                logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se elimino el personaje {personaje.get_id_personaje()} de la guild {id_guild} con éxito!')
                return True
            
        except Exception as e:
            self.rollback(nombre_metodo='set_eliminar_personaje_de_guild', msg_error=f'[{type(e)}] | {e}', obj_restaurar=None)
            return False


    @log_separador(logger)
    def set_eliminar_guild(self, id_guild, **kwargs) -> bool:
        '''Método encargado de eliminar una guild.'''
        try:
            if kwargs.get('verificar_objetos', True):
                self.validar(obj=id_guild, tipo_esperado='id', throw_exc=True)

            # Se verifica que exista la guild
            if not self.verificar_existencia_guild_por_id(id_guild=id_guild, verificar_objetos=False):
                logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'La guild {id_guild} no existe!')
                return False
            
            # Se elimina los miembros
            QUERY_DELETE_MIEMBROS = f"DELETE FROM {tbl.TBL_GUILD_MEMBERS.value} WHERE id_guild = '{id_guild}'"
            self.execute(query=QUERY_DELETE_MIEMBROS, es_consulta=False, fetch_one=False)

            # Se elimina la guild
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se inicia proceso de la eliminación de la guild: {id_guild}')
            QUERY_DELETE_GUILD = f"DELETE FROM {tbl.TBL_GUILD_INFO.value} WHERE id_guild = '{id_guild}'"
            self.execute(query=QUERY_DELETE_GUILD, es_consulta=False, fetch_one=False)
            
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se elimino la guild {id_guild} con éxito!')
            return True
        
        except Exception as e:
            self.rollback(nombre_metodo='set_eliminar_personaje_de_guild', msg_error=f'[{type(e)}] | {e}', obj_restaurar=None)
            return False


    @log_separador(logger)
    def get_cantidad_de_guilds_creadas(self) -> int:
        '''Retorna la cantidad de guild que fueron creadas. En caso de error retorna -1.'''
        try:
            return self.execute(query=f"SELECT COUNT(*) FROM {tbl.TBL_GUILD_INFO.value}",
                                     es_consulta=True,
                                     fetch_one=True
                                )[0]
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_cantidad_de_guilds_creadas', mensaje=e, retornar=-1)


    @log_separador(logger)
    def get_id_cuenta_aleatoria_con_mas_de_un_personaje(self, online=True, por_lo_menos:int=2, esta_jugando=True) -> str | None :
        '''
        Retorna un id_cuenta que tiene mas de un personaje asociado a su Cuenta.
        Si no se encuentra una Cuenta con mas de un personaje asociado entonces se retorna None. 
        El parámetro por_lo_menos determina la cantidad de personajes asociados que deberia tener la cuenta. Por defecto es 2.
        El parámetro esta_jugando condiciona que un personaje de la misma este Online. Por defecto es True.
        '''
        if not isinstance(por_lo_menos, int) or por_lo_menos<=1:
            por_lo_menos = 2

        if not isinstance(online, bool):
            online = True

        if not isinstance(esta_jugando, bool):
            esta_jugando = True
            
        try:
            ESTADO = st.ONLINE.value if online else st.OFFLINE.value
            CLAUSURA_WHERE = f"WHERE estado = '{ESTADO}' AND cant_personajes >= {por_lo_menos} AND usando_personaje = {int(esta_jugando)}"
            QUERY = f"SELECT id_cuenta FROM {tbl.TBL_CUENTA.value} {CLAUSURA_WHERE} ORDER BY Random() limit 1"

            resultado = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
            return resultado[0] if resultado is not None else None
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_id_cuenta_aleatoria_con_mas_de_un_personaje', mensaje=e, retornar=None)

        
    @log_separador(logger)
    def get_list_cuenta_con_slot_disponibles(self, 
                                             online:bool=True, 
                                             aleatorio:bool=True, 
                                             limit:int=1, 
                                             con_personaje:bool=True) -> c.Cuenta | list[c.Cuenta] | list[None]:
        '''
        Método que retorna una lista que contiene Cuentas con slot disponibles para agregar Personajes.
        Si no se encuentra retorna una lista vacia.
        Si online es True entonces se retornan Cuentas que esten conectadas.
        Si limit es None retorna todas las cuentas con slot disponibles.
        Si limit es 1 retorna la Cuenta. Por defecto el valor de limit es 1.
        Si aleatorio es verdadero se retorna de forma aleatoria. Por defecto es True.
        Si con_personaje es verdadero la cuenta contiene los objetos Personaje en su slot asociado. Por defecto es True.
        '''
        if not isinstance(online, bool):
            online = True

        if limit is not None and not isinstance(limit, int):
            limit=1

        if not isinstance(aleatorio, bool):
            aleatorio=True

        ESTADO = st.ONLINE.value if online else st.OFFLINE.value
        CLAUSURA_ORDER = f"ORDER BY Random()" if aleatorio else "" 
        CLAUSURA_LIMIT = f"LIMIT {limit}" if limit is not None else ";"

        try:
            QUERY = f"SELECT DISTINCT * FROM {tbl.TBL_CUENTA.value} WHERE estado = '{ESTADO}' AND cant_personajes < 5 {CLAUSURA_ORDER} {CLAUSURA_LIMIT}"
            consulta  = self.execute(query=QUERY, es_consulta=True, fetch_one=False)
            resultado = self.get_list_cuentas_por_consulta_especifica(consulta) \
                if not con_personaje else self.get_list_cuenta_con_personajes_por_consulta_especifica(consulta)
            return resultado[0] if isinstance(resultado, list) and len(resultado)>0 and limit == 1 else resultado
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_cuenta_con_slot_disponibles', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_cuenta_con_slot_disponibles(self, online=True, aleatorio=True, con_personaje=True):
        '''Método que retona una Cuenta con slot disponibles.'''
        resultado= self.get_list_cuenta_con_slot_disponibles(online=online, aleatorio=aleatorio, limit=1, con_personaje=con_personaje)
        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Retornando el resultado...')
        return resultado if isinstance(resultado, c.Cuenta) else None


    @log_separador(logger)
    def get_personaje_que_esta_jugando_en_una_cuenta(self, cuenta:c.Cuenta, **kwargs) -> p.Personaje | None:
        '''Retorna el Personaje con el que esta jugando una Cuenta.'''

        if kwargs.get('verificar_objetos', True):
            self.validar(obj=cuenta, tipo_esperado='cuenta', throw_exc=True)

        # Si la cuenta no esta jugando no hace falta buscar
        if not cuenta.esta_jugando():
            return None
        
        try:
            QUERY = f"SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE id_cuenta='{cuenta.get_id_cuenta()}' AND estado = '{st.ONLINE.value}'"
            consulta = self.execute(query=QUERY, es_consulta=True, fetch_one=False)
            resultado = self.get_list_personajes_por_consulta_especifica(consulta)
            return resultado[0] if isinstance(resultado, list) and len(resultado)>0 else None
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_personaje_que_esta_jugando_en_una_cuenta', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_cantidad_de_cuentas_creadas(self):
        '''Método que retorna la cantidad de cuentas existentes. En caso de error retorna -1'''
        try:
            return self.execute(query=f'SELECT COUNT(*) FROM {tbl.TBL_CUENTA.value}', es_consulta=True, fetch_one=True)[0] 
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_cantidad_de_cuentas_creadas', mensaje=e, retornar=-1)


    @log_separador(logger)
    def get_cantidad_de_personaje_creados(self):
        '''Método que retorna la cantidad de personajes existentes. En caso de error retorna -1'''
        try:
            return self.execute(query=f'SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value}', es_consulta=True, fetch_one=True)[0] 
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_cantidad_de_personaje_creados', mensaje=e, retornar=-1)


    @log_separador(logger)
    def get_cantidad_de(self, tabla:str='personaje'):
        '''
        Método que retorna la cantidad existente de registro en un tabla
        Tabla puede ser: 'cuenta', 'guild' y 'personaje'.
        Si pasa un valor de tabla erroneo retona -1, caso contrario la cantidad de registro que existan.
        '''
        if not isinstance(tabla, str) or tabla not in ('cuenta', 'guild', 'personaje'):
            logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pasó una tabla válida')
            return -1
        
        return self.get_cantidad_de_cuentas_creadas() if tabla == 'cuenta' else \
                (self.get_cantidad_de_personaje_creados() if tabla == 'personaje' else \
                 self.get_cantidad_de_guilds_creadas()
                 )
           

    def get_cantidad_de_conectados(self, tabla:str='personaje'):
        '''
        Método que retorna la cantidad de Cuenta o Personaje que estan Online!
        El párametro tabla puede ser: 'cuenta', 'guild' o 'personaje'.
        En caso de fallo retorna -1.
        '''
        try:
            if not isinstance(tabla, str) or tabla not in ('cuenta', 'guild', 'personaje'):
                logger.enviar_mensaje(nivel='error', nivel_log=3, mensaje=f'No se pasó una tabla válida')
                return -1
        
            tabla = tbl.TBL_CUENTA.value if tabla == 'cuenta' else tbl.TBL_PERSONAJE.value
            resultado = self.execute(query=f"SELECT COUNT(*) FROM {tabla} WHERE estado='{st.ONLINE.value}'",es_consulta=True,fetch_one=True)
            return resultado[0] if resultado is not None else -1
        
        except Exception as e:
            self.no_se_proceso_solicitud(nombre_metodo='get_cantidad_de_conectados', mensaje=f'{type(e)} | {e}', retornar=-1)


    @log_separador(logger)
    def get_id_personajes_online(self, limit=1)-> str | list | None:
        '''
        Retorna una lista con los ID de aquellos personajes que esten conectados.
        La lista contiene los ID de forma aleatoria.
        El parámetro limit establece cuantos id se retornarán.
        Si limit es None se retorna todos los IDs de personajes online en una lista.
        Si limit es 1 (Valor por defecto) se retorna una cadena conteniendo el id del personaje. 
        Si limit es menor a 1 entonces retornará un ID de un Personaje aleatorio Online.
        '''
        try:

            query = f"SELECT DISTINCT id_personaje FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{st.ONLINE.value}' ORDER BY RANDOM()"

            # Se solicita una cantidad especifica
            if isinstance(limit, int) and limit > 1:
                query = f"{query} LIMIT '{limit}'"

            # El parámetro limit es incorrecto (si es None entonces debe traerse todos los registros)
            elif limit is not None:
                limit = 1 # Se establece en 1

            # # Se ejecuta la consulta
            fetch_one = limit == 1
            resultado = self.execute(query=query, es_consulta=True, fetch_one=fetch_one)

            # Se retorna el ID en cadena si existe, si no, None
            if limit == 1:
                return resultado[0] if resultado else None
            
            # Se retorna lista de Id si hay personajes Online
            return [id[0] for id in resultado] if resultado and len(resultado)>0 else None 
        
        except Exception as e:
                return self.no_se_proceso_solicitud(nombre_metodo='get_id_personajes_online', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_list_personajes_online(self, limit=None) -> list | None:
        ''' 
        Retorna una lista contiene todos los (objetos) de Personajes que estan Online.
        El parametro limit establece cuantos id se retornarán.
        Si se especifica un limit 1 entonces se retornará el Personaje en vez de una lista que lo contenga
        Si no se especifica un limit (None) se retornara todos los jugadores online
        '''
        query = f"SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{st.ONLINE.value}' ORDER BY RANDOM()"

        # Se solicita una cantidad especifica
        if isinstance(limit, int) and limit > 1:
            query = f"{query} LIMIT '{limit}'"
        # El parámetro limit es incorrecto (si es None entonces debe traerse todos los registros)
        elif limit is not None:
            limit = 1 # Se establece en 1

        try:
            # Se realiza la consulta
            consulta = self.execute(query=query, es_consulta=True, fetch_one=False)
            
            # Se obtiene la lista con objeto Personajes en su interior
            lista_personajes = self.get_list_personajes_por_consulta_especifica(consulta=consulta)

            if lista_personajes is not None:
                # Se retorna el objeto Personaje si se solicitó uno solo, caso contrario la lista
                return lista_personajes[0] if limit == 1 else lista_personajes

            return lista_personajes
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personajes_online', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_personaje_por_id(self, id_personaje:str, permitir_pj_eliminado=False, **kwargs) -> p.Personaje | None:
        '''
        Retorna un (1) Personaje basado en su ID (si existe).
        En caso de no existir retorna None.
        Si quiere obtener un Personaje con estado DETELE debe pasar el argumento permitir_pj_eliminado como True.
        
        IMPORTANTE
        ----------
        Dado el diseño actual de Cuenta se recomienda no utilizar permitir_pj_eliminado=True.
        '''
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_personaje, tipo_esperado='id', throw_exc=True)
        
        # Se verifica si el objeto ya se cargó anteriormente
        logger.enviar_mensaje(mensaje=f'[get_personaje_por_id] id_personaje:{id_personaje}, permitir_pj_eliminado={permitir_pj_eliminado}', nivel='info', nivel_log=1)

        if self.se_habilito_servidor() and self._servidor.objeto_cargado_previamente(id=id_personaje, buscar_en='personaje'):
            obj_en_cache = self._servidor.get_objeto_en_cache(id_personaje)
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se recupero de la cache el id: {id_personaje}! tipo: {type(obj_en_cache)} corresponse a: {obj_en_cache}')
            return obj_en_cache
        
        try:
            QUERY = f'SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE id_personaje = "{id_personaje}"'
            
            if not permitir_pj_eliminado:
                QUERY = f'{QUERY} AND estado != "DELETE"' 

            consulta = self.execute(query=QUERY, es_consulta=True, fetch_one=True)
            resultado = self.get_list_personajes_por_consulta_especifica(consulta = [consulta])
            resultado = resultado[0] if isinstance(resultado, list) and len(resultado)>0 else None
            logger.enviar_mensaje(mensaje=f'[get_personaje_por_id] Se obtuvo {resultado}', nivel='info', nivel_log=3)
            return resultado
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_personaje_por_id', mensaje=e, retornar=None)
 

    @log_separador(logger)
    def get_cuenta_por_id(self, id_cuenta, con_personaje:bool=False, **kwargs) -> c.Cuenta | None:
        '''
        Retorna una (1) Cuenta basado en su ID.
        Si se pasa el parametro booleano con_personaje como True entonces el objeto Cuenta
         contendrá a sus respectivos Personajes como objetos en vez de IDs en su respectiva propiedad.
        '''
        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_cuenta, tipo_esperado='id', throw_exc=True)

        if self.se_habilito_servidor() and self._servidor.objeto_cargado_previamente(id=id_cuenta, buscar_en='cuenta'):
            logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se obtuvo la Cuenta desde CACHE!')
            return self._servidor.get_objeto_en_cache(id_cuenta)
        
        try:
            # Se realiza la consulta
            consulta = self.execute(query=f'SELECT * FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = "{id_cuenta}"',
                                    es_consulta=True,
                                    fetch_one=False)
            # Se obtiene el resultado
            resultado = self.get_list_cuenta_con_personajes_por_consulta_especifica(consulta=consulta) \
                if con_personaje \
                else self.get_list_cuentas_por_consulta_especifica(consulta=consulta, campos=None) 

            # Se retorna el objeto Cuenta
            return resultado[0] if isinstance(resultado, list) and len(resultado)>0 else None
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_cuenta_por_id', mensaje=e, retornar=None)
        

    @log_separador(logger)
    def get_list_personaje_segun_raza(self, raza:tuple[ch]|ch, aleatorio=True, online:bool=True, limit=1) -> list[p.Personaje] | list[None] | p.Personaje:
        '''
        Retorna una lista de Personajes según una o varias razas especifica.
        Si busca una sola raza debe especificarse solo con su clase Character.
        Por ejemplo: \n
            raza = Character.MUSE_ELF
            Este caso es erroneo ya que PUEDE generar conflictos: \n
                raza = (Character.MUSE_ELF)
        Un conjunto de razas deben especificarse en una tupla.
            raza = (Character.MAGIC_GLADIATOR, Character.DARK_LORD)
        Puede especificarse si debe ser un personaje online o no con el parametro online. Por defecto su valor es True. 
        Puede especificarse cuantos personajes se retornaran con el parametro limit. El minimo es 1, como también su valor por defecto.
         limit 1 retorna un Personaje en vez de una lista, si no existe, retorna una lista vacia.
        Puede especificarse si debe ser de forma aleatorio o no. Por defecto es True

        En caso de no encontrar ningún Personaje se retorna una lista vacia.

        Razas:
            'Dark Knight' sería: Character.DARK_KNIGHT
            'Dark Wizard' sería: Character.DARK_WIZARD
            'Fairy Elf' sería: Character.FAIRY_ELF
            'Blade Knight' sería: Character.BLADE_KNIGHT 
            'Soul Master' sería: Character.SOUL_MASTER
            'Muse Elf' sería: Character.MUSE_ELF
            'Magic Gladiator' sería: Character.MAGIC_GLADIATOR
            'Dark Lord' sería: Character.DARK_LORD
        '''
        if isinstance(raza, ch):
            raza = f'("{raza.value}")' 

        # Se fuerza a comprobar que los elementos de las tuplas sean cadena y no tipo Character
        elif isinstance(raza, tuple):
            raza =  str(tuple(x.value if isinstance(x, ch) else x for x in raza)) 
        else:
            print('''Utilice una tupla para pasar varias razas, si necesita pasar una unica raza debe pasarse como clase Character.
                    Por ejemplo: 
                        raza = Character.DARK_LORD si quiere buscar solo Dark Lord. No utilice una TUPLA para UN UNICO VALOR.
                        raza = (Character.MAGIC_GLADIATOR, Character.DARK_LORD) si quiere buscar Dark Lord y Magic Gladiator.
                  ''')
            return None
                
        if not isinstance(online, bool):
            online = True

        if not isinstance(aleatorio, bool):
            aleatorio = True

        estado = st.ONLINE.value if online else st.OFFLINE.value

        CLAUSURA_SELECT = "SELECT" if not aleatorio else "SELECT DISTINCT"
        CLAUSURA_WHERE = f"WHERE estado = '{estado}' AND raza IN {raza}"
        CLASURA_ORDER_BY = "ORDER BY RANDOM()" if aleatorio else ""
        try: 
            # Se determina si se quiere limitar la cantidad de registros o no
            CLAUSURA_LIMIT = f" LIMIT {limit}" if limit  else ";"
            QUERY = f"{CLAUSURA_SELECT} * FROM {tbl.TBL_PERSONAJE.value} {CLAUSURA_WHERE} {CLASURA_ORDER_BY} {CLAUSURA_LIMIT}"

            # # Se ejecuta la consulta
            consulta = self.execute(query=QUERY, es_consulta=True, fetch_one=False) #.fetchall()

            # Se obtiene una lista de Personajes
            pj = self.get_list_personajes_por_consulta_especifica(consulta=consulta)
            # Se retorna lo solicitado, en caso de no haber personajes se retorna None
            return pj[0] if limit==1 and isinstance(pj, list) else (pj if isinstance(pj, list) and len(pj)>0 else [])
        
        except Exception as e: 
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personaje_segun_raza', mensaje=e, retornar=None) 


    def get_personaje_aleatorio_segun_raza(self, raza:tuple[ch]|ch, online:bool=True) -> p.Personaje | None: 
        '''
        Retorna un Personaje aleatorio según una o varias razas especifica.
        Si busca una sola raza debe especificarse solo con su clase Character.
        Por ejemplo: 
            raza = Character.MUSE_ELF
        Por ejemplo, este caso es erroneo ya que PUEDE generar conflictos: 
            raza = (Character.MUSE_ELF)
        Un conjunto de razas deben especificarse en una tupla.
            raza = (Character.MAGIC_GLADIATOR, Character.DARK_LORD)
        Puede especificarse si debe ser un personaje online o no con el parametro online. Por defecto su valor es True. 

        En caso de no encontrar ningún Personaje se retorna None.

        Razas:
            'Dark Knight' | Character.DARK_KNIGHT
            'Dark Wizard' | Character.DARK_WIZARD
            'Fairy Elf' | Character.FAIRY_ELF
            'Blade Knight' | Character.BLADE_KNIGHT 
            'Soul Master' | Character.SOUL_MASTER
            'Muse Elf' | Character.MUSE_ELF
            'Magic Gladiator' | Character.MAGIC_GLADIATOR
            'Dark Lord' | Character.DARK_LORD

        Parametros
        -----------
        raza : Character, tuple[Character]
            Especifica el tipo de raza a encontrar.
        online : bool
            Especifica si debe estar Online o no.
        '''
        return self.get_list_personaje_segun_raza(raza=raza, aleatorio=True, online=online, limit=1)


    @log_separador(logger)
    def get_list_personajes_mismo_mapa(self, mapa:str|None=None, limit:int=2) -> list[p.Personaje] | list[None] | p.Personaje:
        '''
        Retorna una lista que contiene Personajes que estan en un mismo mapa (y estan ONLINE).
        Se puede especificar la cantidad de personajes a obtener (con un minimo de 1) y también el mapa correspondiente a buscar.
        Si se especifica limit=1 entonces se devuelve el Personaje en vez de una lista de Personajes.
        Si limit es None entonces se devuelve todos los Personajes que se encuenten en un mismo Mapa.
        Si no se especifica ningun mapa se devolverá un mapa random.
        Si no existen la cantidad minima se retorna una lista vacia.
        '''

        if limit is not None and not isinstance(limit, int) or (isinstance(limit, int) and limit<1):
            limit = 1
        
        CLAUSURA_LIMIT = f"LIMIT {limit}" if limit is not None else ";"

        if mapa is not None and isinstance(mapa, Maps):
            mapa = mapa.value 
        elif not isinstance(mapa, str) or mapa not in SET_STR_MAPA: # SET_STR_MAPA es un conjunto ordenado de todos los Mapas
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'El mapa no era un Maps!')
            # se utiliza SET_STR_MAPA para evitar hacer try-except con el método obtener_enum_por_valor de EnumBase 
            mapa = None

        try:
            TABLA = tbl.TBL_PERSONAJE.value
            if mapa: 
                query = f"SELECT DISTINCT * FROM {TABLA} WHERE ban = 0 AND estado = '{st.ONLINE.value}' AND ubicacion = '{mapa}' ORDER BY RANDOM() {CLAUSURA_LIMIT}"
                consulta = self.execute(query=query, es_consulta=True, fetch_one=False) 
            else: # Se busca un mapa Aleatorio
                consulta = self.execute(query=f'''
                            SELECT DISTINCT * FROM {TABLA} WHERE 
                            estado = '{st.ONLINE.value}'
                                AND
                            ubicacion IN (
                                SELECT ubicacion
                                FROM {TABLA}
                                WHERE estado = '{st.ONLINE.value}' AND ban = 0
                                GROUP BY ubicacion 
                                HAVING COUNT(*) >= 2
                                ORDER BY RANDOM()
                                LIMIT 1
                            )
                            ORDER BY RANDOM()
                            {CLAUSURA_LIMIT}''', 
                            es_consulta=True,
                            fetch_one=False
                        )
                
            resultado = self.get_list_personajes_por_consulta_especifica(consulta) #, campos=None)

            return resultado[0] if isinstance(resultado, list) and len(resultado)>0 and limit==1 else resultado
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personajes_mismo_mapa', mensaje=e, retornar=[])


    @log_separador(logger)
    def get_personaje_aleatorio(self, 
                                id_cuenta:str|c.Cuenta=None, 
                                online:bool=False,
                                limit:int=1,
                                uno_por_cuenta:bool=True,
                                **kwargs
                                ) -> p.Personaje | list[p.Personaje] | None:
        '''
        Se retorna un Personaje aleatorio. En caso de que no exista retorna None.
        Si se especifica un id_cuenta entonces se devolvera un personaje aleatorio de la misma.
        El id_cuenta puede ser su ID o puede ser un objeto Cuenta con un id_cuenta valido.
        Si se pasa el parametro online como True se retorna un Personaje que este Online, caso contrario se retorna
         un personaje Offline.
        El parametro limit establece cuantos Personajes se retornarán. 
        Si se pasa limit None entonces se tomará como 1 (no tiene sentido traer todos los PJS).
        El parámetro uno_por_cuenta establece que no se devuelvan varios Personajes de una Cuenta.
        Esto es útil por ejemplo si desea iniciar sesión de Personajes desconectados de forma iterada evitando
        de esta forma iniciar sesión de Personajes que ya tiene otro Personaje en la misma cuenta en estado Online.
        ''' 

        if  isinstance(id_cuenta,(str, c.Cuenta)):
            id_cuenta = id_cuenta.get_id_cuenta() if isinstance(id_cuenta, c.Cuenta) else id_cuenta

            if kwargs.get('verificar_objetos', True):
                self.validar(obj=id_cuenta, tipo_esperado='id', throw_exc=True)
        else: id_cuenta = None

        if not isinstance(online, bool):
            online = False
            
        estado = st.ONLINE.value if online else st.OFFLINE.value

        if not isinstance(limit, int) or limit < 1:
            limit = 1 
        CLAUSURA_LIMIT = f"LIMIT '{limit}'" if limit is not None else ";"

        try:
            # Se agrega la Cuenta especificada
            AGREGADO_CLAUSURA_WHERE = f"AND id_cuenta = '{id_cuenta}'" if id_cuenta is not None else ""
            CLAUSURA_GROUP = f"GROUP BY id_cuenta" if uno_por_cuenta else ""

            QUERY = f"SELECT DISTINCT * FROM {tbl.TBL_PERSONAJE.value} WHERE ban = 0 AND estado = '{estado}' {AGREGADO_CLAUSURA_WHERE} {CLAUSURA_GROUP} ORDER BY RANDOM() {CLAUSURA_LIMIT}"
            resultado = self.get_list_personajes_por_consulta_especifica(consulta=self.execute(query=QUERY, es_consulta=True, fetch_one=False), 
                                                                         campos=None)
            # Se retorna un elemento si limit=1, una lista si hay elemento o caso contrario None
            return resultado[0] if len(resultado)>0 and limit == 1 else (resultado if isinstance(resultado, list) and len(resultado)>0 else None)
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_personaje_aleatorio', mensaje=e, retornar=None)


    def get_personaje_online_aleatorio(self, id_cuenta:c.Cuenta|str=None, **kwargs) -> p.Personaje:
        '''
        Se retorna un Personaje Aleatorio que se encuentre Online.
        Si se proporciona un id_cuenta entonces se retornará un Personaje Online de la misma
        En caso que no exista un Personaje online se retorna None.
        '''
        return self.get_personaje_aleatorio(id_cuenta=id_cuenta, online=True, limit=1, verificar_objetos=kwargs.get('verificar_objetos', True))


    def get_list_personajes_por_consulta_especifica(self, consulta:list, **kwargs) -> list: 
        ''' 
        Retorna una lista de Personajes basados en una consulta.
        La consulta es una respuesta de la base de datos y debe ser una lista.
        Puede que se retorne una lista vacia.
        '''
        return self.__instancia_personaje_completo__(consulta=consulta)

    
    @log_separador(logger)
    def get_list_personajes_de_una_cuenta(self, id_cuenta:c.Cuenta|str, recuperar_eliminados:bool=False, **kwargs) -> list | None:
        ''' 
        Se retorna una lista con todos los personajes de una Cuenta.
        Puede pasarse una Cuenta o su ID.
        Tener en cuenta que puede contener personajes que estan bloqueados.
        Para obtener también los personajes que fueron eliminados de la cuenta debe pasarse el parámetro recuperar_eliminados como True. (aunque no se recomienda dado el diseño.)
        '''
        id_cuenta = id_cuenta.get_id_cuenta() if isinstance(id_cuenta, c.Cuenta) else id_cuenta

        if kwargs.get('verificar_objetos', True):
            self.validar(obj=id_cuenta, tipo_esperado='id', throw_exc=True) 

        try:
            CONDICION = f"estado != 'DELETE' and id_cuenta = '{id_cuenta}'" if not recuperar_eliminados else f"id_cuenta = '{id_cuenta}'"
            QUERY = f"SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE {CONDICION}"
            consulta : list = self.execute(query=QUERY, es_consulta=True, fetch_one=False)
            return self.get_list_personajes_por_consulta_especifica(consulta=consulta, campos=None)
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_personajes_de_una_cuenta', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_list_cuentas_por_consulta_especifica(self, consulta, **kwargs) -> list: 
        ''' 
        Retorna una lista de Cuentas basados en una Consulta.
        La consulta es una respuesta de la base de datos y debe ser una lista.   
        La lista retornada puede estar vacia.
        '''
        return self.__instancia_cuenta_completa__(consulta) 
    

    def get_list_cuenta_con_personajes_por_consulta_especifica(self, consulta)-> list :
        ''' 
        Retorna una lista de Cuentas que almacenan sus Personajes (en vez del id del Personaje) basados en una Consulta.
        Permite retornar todas las cuentas que cumplen algún filtro pero que contienen todas las columnas.
        La lista retornada puede estar vacia.
        '''
        def almacenar_obj_personaje(cta:c.Cuenta):
            '''Se almacena el objeto Personaje si este existe caso contrario se almacena None.'''
            cta.personajes['personaje_1'] = self.get_personaje_por_id(id_personaje=x[5]) if x[5] is not None else None
            cta.personajes['personaje_2'] = self.get_personaje_por_id(id_personaje=x[6]) if x[6] is not None else None
            cta.personajes['personaje_3'] = self.get_personaje_por_id(id_personaje=x[7]) if x[7] is not None else None
            cta.personajes['personaje_4'] = self.get_personaje_por_id(id_personaje=x[8]) if x[8] is not None else None
            cta.personajes['personaje_5'] = self.get_personaje_por_id(id_personaje=x[9]) if x[9] is not None else None

        logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'[get_list_cuenta_con_personajes_por_consulta_especifica] | Consulta: {consulta} | Hay Servidor: {self.se_habilito_servidor()}')

        cuentas = []
        for x in consulta:
            if self.se_habilito_servidor() and self._servidor.objeto_cargado_previamente(id=x[0], buscar_en='cuenta'):
                cta = self._servidor.get_objeto_en_cache(x[0])
                # Se almacena los Personaje en sus slot asociados (si existen)
                almacenar_obj_personaje(cta)
                logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Se restauró el objeto de la cache')
                cuentas.append(cta)
                continue
                
            cta = c.Cuenta(fake_data=False)
            
            cta.id_cuenta = x[0]
            cta.usuario = x[1]
            cta.contraseña = x[2]
            cta.estado = st.obtener_enum_por_valor(x[3])
            cta.ban = x[4]

            # Se almacena los Personaje en sus slot asociados (si existen)
            almacenar_obj_personaje(cta)

            cta._cant_personajes = int(x[10]) if x[10] is not None else cta.__get_cant_personajes_asociados__()
            cta.usando_personaje = bool(x[11]) if x[11] is not None else False
            cta.slot_ultimo_pj_creado = cta.__get_ultimo_personaje_creado__()
            cta.fecha_creacion = datetime.strptime(x[12].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[12], str) else None
            cta.fecha_inicio_sesion = datetime.strptime(x[13].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[13], str) else None
            cta.fecha_ultima_desconexion = datetime.strptime(x[14].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[14], str) else None
            cta.fecha_fin_penalizacion = datetime.strptime(x[15].split('.')[0], "%Y-%m-%d %H:%M:%S") if isinstance(x[15], str) else None
            
            cuentas.append(cta)
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Cuenta procesada SIN-CACHE!')

        logger.enviar_mensaje(nivel='info', nivel_log=3, mensaje=f'Se proceso el método get_list_cuenta_con_personajes_por_consulta_especifica()')
        return cuentas


    @log_separador(logger)
    def get_list_todas_las_cuentas(self, con_cuentas_eliminadas:bool=False) -> list | None:
        '''
        Retorna una lista que contiene todas las Cuentas del juego (que no fueron eliminadas).
        En caso de obtener también las Cuentas eliminadas pase el parámetro "con_cuentas_eliminadas" como True.
        '''
        try:
            QUERY = f"SELECT * FROM {tbl.TBL_CUENTA.value}" if con_cuentas_eliminadas else f"SELECT * FROM {tbl.TBL_CUENTA.value} WHERE estado != '{st.DELETE.value}'"
            consulta = self.execute(query=QUERY, es_consulta=True, fetch_one=False)
            return self.get_list_cuentas_por_consulta_especifica(consulta)
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_todas_las_cuentas', mensaje=e, retornar=None)


    @log_separador(logger)    
    def get_list_cuenta_aleatoria(self, online:bool, limit=1, con_personaje:bool=False, usando_personaje:bool=False) -> c.Cuenta | list[c.Cuenta] | list[None]:
        '''
        Retorna una lista de Cuentas aleatorias.
        Si es especifica una única cuenta (limit = 1) entonces se retorna una Cuenta y no una Lista de Cuentas.
        El parámetro online especifica el estado de sesion de la misma.
        El parámetro con_personaje en True indica que las Cuentas en sus respectivas propiedades sobre personaje tendran el objeto Personaje y no su ID.
        Por defecto es Falso.
        El parámetro usando_personaje permite que si una Cuenta esta Online devuelva una que esta usando algún personaje. Por defecto es False.
        '''
        if not isinstance(con_personaje, bool):
            con_personaje = False

        if not isinstance(online, bool):
            online = False
            
        if not isinstance(usando_personaje, bool):
            usando_personaje = False

        estado = st.ONLINE.value if online else st.OFFLINE.value

        if not isinstance(limit, int) or limit<1:
            limit = 1

        try:
            # Se busca que este usando un Personaje
            if online and usando_personaje: 
                query = f"SELECT DISTINCT c.* FROM {tbl.TBL_CUENTA.value} c INNER JOIN {tbl.TBL_PERSONAJE.value} p on c.id_cuenta = p.id_cuenta WHERE c.estado = '{estado}' and p.estado = '{estado}' ORDER BY Random() LIMIT {limit}"
            else: 
                query = f"SELECT DISTINCT * FROM {tbl.TBL_CUENTA.value} WHERE estado = '{estado}' ORDER BY RANDOM() LIMIT {limit}"

            consulta = self.execute(query=query, es_consulta=True, fetch_one=False)
            if not con_personaje:
                resultado = self.get_list_cuentas_por_consulta_especifica(consulta=consulta) 
            else:
                resultado = self.get_list_cuenta_con_personajes_por_consulta_especifica(consulta=consulta)

            return resultado[0] if limit == 1 else resultado 
        
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_cuenta_aleatoria', mensaje=e, retornar=None)


    @log_separador(logger)
    def get_cuenta_online_aleatoria(self, con_personaje:bool=False, usando_personaje:bool=False) -> c.Cuenta:
        '''
        Retorna una (1) cuenta aleatoria Online.
        Si se pasa el parametro booleano con_personaje como True entonces el objeto Cuenta 
         contendrá a sus respectivos Personajes como objetos en vez de IDs en su respectiva propiedad.
        '''
        return self.get_list_cuenta_aleatoria(online=True, limit=1, con_personaje=con_personaje, usando_personaje=usando_personaje)
    

    @log_separador(logger)
    def get_list_cuenta_online_sin_jugar_aleatoria(self, con_personaje:bool=False, limit:None|int=1) -> list[c.Cuenta] | c.Cuenta | None:
        '''
        Retorna una lista de Cuenta que iniciaron sesión pero que no ingresaron con ningún personaje.
        El parámetro con_personaje True almacena el objeto Personaje en vez de su ID en su respectiva propiedad.
        El parámetro limit determina la cantidad de resultados que se quiere conseguir.

        + Si limit es 1 se retorna una Cuenta en vez de una lista de Cuenta.
        + Si limit es mayór a 1 se retorna una Lista.

        '''
        if not isinstance(limit, int) or limit<1:
            limit = 1

        if not isinstance(con_personaje, bool):
            con_personaje = False

        CLAUSURA_LIMIT = f'LIMIT {limit};' if limit else ';'
        ESTADO = st.ONLINE.value

        try:
            # Consulta que obtiene aquellas cuentas que estan Online pero no inicio sesión ningun personaje
            QUERY = f"SELECT * FROM {tbl.TBL_CUENTA.value} WHERE estado = '{ESTADO}' AND usando_personaje = 0 ORDER BY RANDOM() {CLAUSURA_LIMIT}"

            # Se ejecuta la consulta
            consulta = self.execute(query=QUERY,es_consulta=True, fetch_one=False) 

            # Se obtiene las Cuentas de los resultado
            resultado = self.get_list_cuenta_con_personajes_por_consulta_especifica(consulta=consulta) \
                if con_personaje \
                else self.get_list_cuentas_por_consulta_especifica(consulta=consulta) 

            # Se retorna lo solicitado
            return resultado[0] if isinstance(resultado, list) and limit==1 else resultado
        except Exception as e:
            return self.no_se_proceso_solicitud(nombre_metodo='get_list_cuenta_online_sin_jugar_aleatoria', mensaje=e, retornar=None)
        

    @log_separador(logger)
    def get_list_cuentas_online(self, limit=1, con_personaje:bool=False):
        '''
        Retorna una lista de Cuentas Online.
        Si se pasa el parametro booleano con_personaje como True entonces el objeto Cuenta 
        tendrá el objeto Personaje en su correspondiente slot en vez de su id. Por defecto es False.
        Si se pasa el valor None en el parametro limit se obtendran todas las cuentas online.
        '''
        if limit:
         limit = 1 if not isinstance(limit, int) else limit

        CLAUSURA = f' LIMIT {limit}' if limit else f';'
        QUERY = f"SELECT * FROM {tbl.TBL_CUENTA.value} WHERE estado = '{st.ONLINE.value}'{CLAUSURA}"

        consulta = self.execute(query=QUERY, es_consulta=True, fetch_one=False)

        return self.get_list_cuentas_por_consulta_especifica(consulta) \
            if not con_personaje \
            else self.get_list_cuenta_con_personajes_por_consulta_especifica(consulta)


    def agregar_obj_cache(self,obj:c.Cuenta|p.Personaje):
        '''Método que carga un objeto a Cache (si el mismo no existe)'''
        if not isinstance(obj, (c.Cuenta, p.Personaje)):
            logger.enviar_mensaje(nivel='error', nivel_log=1, mensaje=f'No se cargó el objeto {type(obj)} a Cache!')
            return False

        tipo_obj = 'cuenta' if isinstance(obj, c.Cuenta) else 'personaje'
        id_principal = obj.get_id_cuenta() if tipo_obj == 'cuenta' else obj.get_id_personaje()

        if self._servidor.agregar_objeto_a_cache(obj):
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'Se cargó el objeto {type(obj)} con id: {id_principal} a Cache!')
            return True
        else:
            logger.enviar_mensaje(nivel='info', nivel_log=1, mensaje=f'No se cargó el objeto {type(obj)} con id: {id_principal} a Cache!')
            return False
        

    def verificar_existencia_todas_las_tablas(self) -> bool:
        '''Método que verifica todas las tablas esten creadas.'''
        for tabla in Schema.TABLAS:
            if not self.verificar_existencia_tabla(tabla):
                raise TableNotCreatedError(f'La tabla {tabla} no fue creada!')


    def get_todas_las_cuentas_online(self) -> list:
        '''Método que retorna todas las Cuentas que esten Online.'''
        try:
            return self.get_list_cuentas_por_consulta_especifica(consulta=self.execute(
                query=f"SELECT * FROM {tbl.TBL_CUENTA.value} WHERE estado='{st.ONLINE.value}'",
                es_consulta=True, 
                fetch_one=False))
        except Exception as e:
            self.no_se_proceso_solicitud(nombre_metodo='get_todas_las_cuentas_online', mensaje=f'{type(e)}| error: {e}', retornar=None)

    
    def get_cant_objeto_por_estado_sesion(self, objeto:str, estado:st|str) -> int:
        '''
        Método que retorna la cantidad de objetos basado en un estado.
        Los objetos pueden ser: 
            Formato cadena: "cuenta", "personaje".
        Los estados pueden ser: 
            Formato cadena: "Online", "Ban", "Offline", "DELETE"
            Formato SessionState
        '''
        match objeto.lower():
            case 'cuenta':  tabla = tbl.TBL_CUENTA.value
            case 'personaje': tabla =  tbl.TBL_PERSONAJE.value 
            case _: raise TypeError('ERROR ::: Se esperaba "cuenta" o "personaje" como objeto')
            
        if isinstance(estado, str) and estado not in (st.ONLINE.value, st.OFFLINE.value, st.BAN.value, st.DELETE.value):
            raise ValueError('ERROR ::: Se esperaba como estado los valores: "Online", "Ban", "Offline", "DELETE" ')
        try: 
            estado = estado.value
        except Exception: raise ValueError('ERROR ::: Se esperaba como estado SessionState o cadenas como: "Online", "Ban", "Offline", "DELETE"')

        query = f"SELECT COUNT(*) FROM {tabla} WHERE estado='{estado}'"
        
        resultado = self.execute(query=query, es_consulta=True, fetch_one=True)
        return resultado[0] if resultado is not None else -1
