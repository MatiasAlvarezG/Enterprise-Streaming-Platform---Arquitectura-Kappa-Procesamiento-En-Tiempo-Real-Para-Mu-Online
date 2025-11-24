from sys import path
from os.path import abspath, join, dirname
import datetime
from uuid import uuid4
from typing import Self

path.insert(0, abspath(join(dirname(__file__), '../..'))) 
import project_root

from src.GameObjects.Base import Base
from src.GameObjects.Cuenta import Cuenta
from src.GameObjects.Enums import MaxMinLevel as n, SessionState as st, Character as ch, Maps

from src.utils.constants import RAZAS, MAPA_NIVEL, SET_STR_MAPA, OBTENER_SINONIMO_RAZA
from src.utils.Dado import Dado
from src.utils.ErrorTypes import AddCharacterError
from src.utils.utils import obtener_nivel_de_mapas_disponibles

class Personaje(Base):
    '''
    Clase que representa un personaje de MuOnline.
    
    Esta clase maneja toda la información y comportamiento de un personaje del juego,
    incluyendo sus atributos, ubicación, estado de sesión y relación con la cuenta asociada.

    Atributos:
        id_personaje (str): Identificador único del personaje.
        id_cuenta (str): ID de la cuenta asociada al personaje.
        reset (int): Cantidad de resets realizados por el personaje.
        nivel (int): Nivel actual del personaje (1-400).
        raza (Character): Raza del personaje (Dark Knight, Elf, etc.).
        nombre (str): Nombre del personaje.
        ubicacion (Maps): Mapa actual donde se encuentra el personaje.
        _data_aleatoria (bool): Indica si se generaron datos aleatorios para el personaje.
        _se_paso_cuenta_al_crear_pj (bool): Indica si se pasó una cuenta al crear el personaje.
        fecha_creacion (datetime): Fecha de creación del personaje.
        fecha_inicio_sesion (datetime): Fecha del último inicio de sesión.
        fecha_ultima_desconexion (datetime): Fecha de la última desconexión.
        ban (bool): Estado de ban del personaje.
        fecha_fin_penalizacion (datetime): Fecha de fin de penalización si está baneado.
        estado (SessionState): Estado actual de sesión (Online/Offline).

    Args:
        fake_data (bool): Si es True, genera datos aleatorios para el personaje.
        cuenta (Cuenta): Cuenta asociada al personaje (para coherencia de fechas). 
        agregar_objeto (str): Si es 'obj' agrega el personaje a la cuenta como objeto,
                              si es otro valor agrega solo el ID. 
                              En caso de error se lanza la excepción AddCharacterError.
        **kwargs: Argumentos adicionales para inicializar atributos.
    '''
    def __init__(self, 
                fake_data=True, 
                cuenta=None, # Necesaria para la coherencia de fechas y para agregar el Personaje
                agregar_objeto:str|None=None, # Puede ser 'id' (agrega el id a la instancia Cuenta en el slot disponible) o 
                                              # 'obj' (agrega la instancia self a Cuenta en el slot disponible)
                **kwargs) -> None:

        # Se instancia las variables generales de estado y fechas
        super().__init__(kwargs)

        # Variables de identificación
        self.id_personaje = kwargs.get('id_personaje')
        self.id_cuenta = kwargs.get('id_cuenta') if cuenta is None else (cuenta.get_id_cuenta() if isinstance(cuenta, Cuenta) else None)

        # Variables del Personaje
        self.reset = kwargs.get('reset', 0)
        self.nivel = kwargs.get('nivel', n.MIN_LEVEL.value)
        self.raza = kwargs.get('raza')
        self.nombre = kwargs.get('nombre')
        self.ubicacion = kwargs.get('ubicacion')

        # Variable para saber que se crearon (todos o algunos) datos falsos
        self._data_aleatoria = False
        # Variable para saber que se paso una Cuenta asociada
        self._se_paso_cuenta_al_crear_pj = False

        if fake_data:
            self.__crear_personaje_aleatorio__(cuenta=cuenta, kwargs=kwargs)
        else: self.fecha_creacion = datetime.datetime.now() if self.get_creacion() is None else self.fecha_creacion

        if agregar_objeto and isinstance(cuenta, Cuenta):
            add = self if agregar_objeto.lower() == 'obj' else self.get_id_personaje()
            if not cuenta.add_pj(personaje=add):
                raise AddCharacterError('ERROR ::: No se pudo agregar el objeto a la Cuenta') 
    

    def __crear_personaje_aleatorio__(self, cuenta:Cuenta, kwargs:dict) -> None:
        '''
        Se crean datos aleatorios para el Personaje. 
        Todo argumento pasado al momento de la creación se mantienen, el resto es aleatorizado.

        Genera datos aleatorios para el personaje, manteniendo los valores pasados en kwargs.

        Args:
            cuenta (Cuenta): Cuenta asociada para coherencia de datos.
            kwargs (dict): Argumentos adicionales que pueden sobrescribir valores aleatorios.

        Notas:
            - Genera ID único si no se proporcionó uno.
            - Asigna reset y nivel aleatorios dentro de rangos válidos.
            - Genera nombre con posible sufijo de raza.
            - Asigna ubicación según nivel y raza (en caso de tener nivel inicial).
            - Genera fechas coherentes con la cuenta asociada.
        '''
        # Id Personaje
        if self.get_id_personaje() is None:
            self.id_personaje = str(uuid4()) 
        
        # Cantidad de Reset del personaje
        if kwargs.get('reset') is None:
            self.reset =  Dado.tirar(0, 655)

        # Nivel del personaje
        if kwargs.get('nivel') is None:
            self.nivel = Dado.tirar(1, n.MAX_LEVEL.value) 

        # Raza del personaje
        if self.raza is None:
            # RAZAS es un diccionario que contiene 8 claves auto incrementales desde 0 con un diccionario como valor con dos claves: 'raza' y 'sinonimo'
            #  el primer contiene el tipo Character de una raza y el segundo su sinónimo
            # Por ejemplo RAZAS[0] equivale a {'raza': Character.DARK_KNIGHT, 'sinonimo': 'DK'}. Esta definido en src/utils/constants.py
            pj = RAZAS[Dado.tirar(0, 3)] if self.get_reset() <= 10 \
                    else (
                            RAZAS[Dado.tirar(0, len(RAZAS)-1)] if self.get_reset() <= 50 # Si tiene hasta 50 reset puede seguir teniendo un PJ sin evolución
                            else RAZAS[Dado.tirar(3,7)]  # Si tiene más de 50 reset entonces va a tener un PJ evolucionado
                        )
            self.raza = pj['raza']

        # Nombre del personaje
        if self.nombre is None:
            dado = Dado.tirar(0,6)
            username = self.fake.user_name()

            # Para simular que algunas personas usan el sinónimo de raza en mayúscula o minúscula al final de su nombre, incluso sin sinónimo. 
            # Ej: 'MatiasBK', 'Matiasbk', 'Matias' 
            sufijo = OBTENER_SINONIMO_RAZA[self.get_raza()].lower() if dado < 2 else (OBTENER_SINONIMO_RAZA[self.get_raza()].upper() if dado < 5 else '')
            self.nombre=f'{username}{sufijo}'

        # Se genera una ubicación aleatoria según el nivel del Personaje
        if self.ubicacion is None:
        # Se crean grupos de posibles movimientos según el nivel del personaje
            try: 
                POSIBLES_MOVIMIENTOS = obtener_nivel_de_mapas_disponibles(self.get_nivel())
            except TypeError | IndexError:
                POSIBLES_MOVIMIENTOS = 0

            if POSIBLES_MOVIMIENTOS == 0:
                # Todos los personajes iniciales empiezan en lorencia a excepción de FE y su evolución.
                self.ubicacion =  Maps.NORIA if self.raza in [ch.FAIRY_ELF, ch.MUSE_ELF] else Maps.LORENCIA
            else:
                # Caso contrario puede estar en cualquier mapa dependiendo de su nivel
                ubicacion_sorteada = Dado.tirar(0, len(MAPA_NIVEL[POSIBLES_MOVIMIENTOS]) - 1)
                self.ubicacion = MAPA_NIVEL[POSIBLES_MOVIMIENTOS][ubicacion_sorteada]

        # Las fechas deben ser coherentes con la Cuenta, por eso es necesaria la misma
        # En caso de no pasarse, cuando se agrega una Cuenta se crean las fechas de Personaje
        if isinstance(cuenta, Cuenta):
            self.__generar_fechas_aleatorias_coherentes_a_cuenta_asociada__(cuenta=cuenta)
            self._se_paso_cuenta_al_crear_pj = True

        # Flag para saber que fue utilizado la aleatoriedad
        self._data_aleatoria = True


    def __generar_fechas_aleatorias_coherentes_a_cuenta_asociada__(self, cuenta:Cuenta) -> None:
        '''
        Se generan fechas coherentes para el personaje basado en el estado y fechas de la cuenta asociada.

        El método asegura que:
        - Los personajes no existen antes que sus cuentas.
        - Las sesiones ocurran en ventanas temporales válidas.
        - Los baneos se apliquen consistentemente (en término de fechas).
        - Los datos reflejan la realidad del juego en todo momento.
            
        Para facilitar se provee las siguientes abreviaciones:
        - FC : Fecha Creación.
        - FIS : Fecha inicio sesión.
        - FUD : Fecha última desconexión.
        - FFP : Fecha fin penalización.
        '''

        # Se genera la fecha de creación del personaje
        if self.get_creacion() is None:
            self.fecha_creacion = self.fake.date_time_between(start_date=cuenta.get_creacion(), 
                                                            end_date=cuenta.get_penalizacion() if cuenta.esta_baneado() else datetime.datetime.now())
        
        # Se determina la fecha máxima según el estado de la Cuenta (BAN o no BAN)
        calcular_maxima_fecha_basada_en_cuenta = cuenta.get_ultimo_ingreso() 
        
        if calcular_maxima_fecha_basada_en_cuenta is not None:

            # Se genera la fecha de inicio de sesión (FIS) si corresponde
            if self.get_inicio_sesion() is None and not (self.get_nivel() == 1 and self.get_reset() == 0): 
                
                if cuenta.get_inicio_sesion() is not None:
                    calcular_inicio_fis = max(
                        self.get_creacion(), 
                        cuenta.get_inicio_sesion() 
                    )
                    
                    self.fecha_inicio_sesion = self.fake.date_time_between(
                        start_date=calcular_inicio_fis,
                        end_date=calcular_maxima_fecha_basada_en_cuenta
                    )
                    
                    # Generar la fecha de desconexión solo si no está conectado
                    if self.get_ultimo_ingreso() is None:
                        maxima_duracion_sesion = datetime.timedelta(hours=16)
                        potencial_salida = self.get_inicio_sesion() + maxima_duracion_sesion
                        
                        fin_fud = min(
                            potencial_salida,
                            cuenta.get_ultimo_ingreso() if cuenta.get_ultimo_ingreso() else datetime.datetime.now(),
                            calcular_maxima_fecha_basada_en_cuenta
                        )
                        
                        if fin_fud < self.get_inicio_sesion():
                            potencial_salida, fin_fud = fin_fud, potencial_salida
                            self.fecha_inicio_sesion = self.fake.date_time_between(
                                start_date=self.get_inicio_sesion(),
                                end_date=fin_fud
                                )                    

                        self.fecha_ultima_desconexion = self.fake.date_time_between(
                            start_date=self.get_inicio_sesion(),
                            end_date=fin_fud
                            )                    
                
        # Se gestiona la fecha de vencimiento del baneo si el personaje está baneado
        if self.esta_baneado() and self.get_penalizacion() is None :
            # Si nunca inicio sesión
            if (self.get_inicio_sesion() is not None and self.get_ultimo_ingreso() is not None):
                self.fecha_fin_penalizacion = self.fake.date_time_between(
                        start_date=self.get_creacion(),
                        end_date=datetime.datetime.now()
                    )             
            else: 
                calcular_inicio_ffp = self.get_ultimo_ingreso() if self.get_ultimo_ingreso() else self.get_creacion()
                calcular_fin_ffp = cuenta.get_penalizacion() if cuenta.esta_baneado() else calcular_inicio_ffp + datetime.timedelta(days=30)
                
                self.fecha_fin_penalizacion = self.fake.date_time_between(
                    start_date=calcular_inicio_ffp,
                    end_date=calcular_fin_ffp
                )
                
                # Nos aseguramos de que el inicio de sesión (si existe) sea anterior al vencimiento del baneo
                if self.get_inicio_sesion() and self.get_inicio_sesion() > self.get_penalizacion():
                    self.fecha_inicio_sesion = self.fake.date_time_between(
                        start_date=self.get_creacion(),
                        end_date=self.get_penalizacion()
                    )


    def __str__(self) -> str:
        return f'''id_pj: {self.get_id_personaje()} id_cuenta: {self.get_id_cuenta()}\nnombre: {self.get_nombre()}\nraza: {self.get_raza()}\nnivel: {self.get_nivel()}\nreset: {self.get_reset()}\nestado: {self.get_estado()}\nubicacion: {self.get_ubicacion()}\nban: {self.ban}\nfin_ban: {self.get_penalizacion()}\ncreacion: {self.get_creacion()}\nfecha_sesion_actual: {self.get_inicio_sesion()}\nfecha_ultima_desconexion: {self.get_ultimo_ingreso()}\n'''

    
    def str(self, one_line=True) -> str:
        '''Retorna una string en una sola linea'''
        if not isinstance(one_line, bool):
            one_line=True
        
        msg_one_line = f'''id_pj: {self.get_id_personaje()} id_cuenta: {self.get_id_cuenta()} nombre: {self.get_nombre()} raza: {self.get_raza()} nivel: {self.get_nivel()} reset: {self.get_reset()} estado: {self.get_estado()} ubicacion: {self.get_ubicacion()} ban: {self.ban} fin_ban: {self.get_penalizacion()} creacion: {self.get_creacion()} fecha_sesion_actual: {self.get_inicio_sesion()} fecha_ultima_desconexion: {self.get_ultimo_ingreso()}'''
        
        return self.__str__() if not one_line else msg_one_line


    def copiar_estado_interno_a(self, obj) -> None:
        '''
        Método para copiar los valores de una instancia de Personaje en otra variable de tipo Personaje.
        La idea es utilizarlo en casos de backup.
        '''
        if not isinstance(obj, Personaje):
            raise TypeError('ERROR ::: El parámetro obj no es de tipo Personaje')
        
        obj.id_personaje=self.id_personaje
        obj.id_cuenta=self.id_cuenta
        obj.reset=self.reset
        obj.nivel=self.nivel
        obj.raza=self.raza
        obj.nombre=self.nombre
        obj.ban=self.ban
        obj.fecha_fin_penalizacion=self.fecha_fin_penalizacion
        obj.estado=self.estado
        obj.fecha_creacion=self.fecha_creacion
        obj.fecha_inicio_sesion=self.fecha_inicio_sesion
        obj.fecha_ultima_desconexion=self.fecha_ultima_desconexion
        obj.ubicacion=self.ubicacion
    

    def copiar_estado_interno_de(self, obj) -> None:
        '''
        Se copia el estado interno del objeto pasado por parámetro.
        '''
        if not isinstance(obj, Personaje):
            raise TypeError('ERROR ::: El parámetro obj no es de tipo Personaje')
        
        self.id_personaje=obj.id_personaje
        self.id_cuenta=obj.id_cuenta
        self.reset=obj.reset
        self.nivel=obj.nivel
        self.raza=obj.raza
        self.nombre=obj.nombre
        self.ban=obj.ban
        self.fecha_fin_penalizacion=obj.fecha_fin_penalizacion
        self.estado=obj.estado
        self.fecha_creacion=obj.fecha_creacion
        self.fecha_inicio_sesion=obj.fecha_inicio_sesion
        self.fecha_ultima_desconexion=obj.fecha_ultima_desconexion
        self.ubicacion=obj.ubicacion


    def clonar(self) -> Self:
        '''Retorna un objeto idéntico. Solo para uso de backup, debe eliminarse luego de su uso.'''
        pj = Personaje(fake_data=False)
        pj.copiar_estado_interno_de(self)
        return pj
    

    def __set_reset__(self, force=False, reset=1) -> bool:
        '''
        Establece un reset indicado al Personaje.
        El parámetro force indica que no se debe tener el nivel necesario (400) para realizar el reset.
        También permite mantener el nivel si el mismo no es 400
        '''
        if not isinstance(reset, int):
            return False
        
        reset = abs(reset)
        # Mayor o igual a 400 para los casos donde se estableció niveles con el parámetro force=True
        nivel_necesario = self.nivel >= n.MAX_LEVEL.value
        
        if not force and not nivel_necesario:
            return False
        
        self.reset = reset
        self.nivel = self.get_nivel() if force else 1

        return self.get_reset() == reset 


    def __set_nivel__(self, nivel:int, force=False) -> bool:
        '''
        Establece un nivel al Personaje.
        El parámetro force indica que puede aplicarse cualquier nivel.
        Si se pasa un nivel negativo se utilizará el valor absoluto del mismo.
        Si no se pasa un nivel entonces se retorna False.
        '''
        if not isinstance(nivel, int):
            return False
        
        if not isinstance(force, bool):
            force = False
        
        nivel = abs(nivel)

        if not force and (not nivel <= n.MAX_LEVEL.value or nivel == 0):
            return False

        self.nivel = nivel

        return self.nivel == nivel
    

    def reset_pj(self, force=False) -> bool:
        '''Hace un reset al Personaje aumentando en 1 su cantidad.'''
        return self.__set_reset__(force=force)  

    
    def up_nivel(self) -> bool:
        '''Aumenta en un nivel al Personaje (si no tiene nivel máximo).'''
        return self.__set_nivel__(nivel=self.nivel+1)
    

    def get_id_cuenta(self) -> str:
        '''Retorna el id de la Cuenta asociada al Personaje.'''
        return self.id_cuenta
    

    def get_id_personaje(self) -> str:
        '''Retorna el Id del Personaje.'''
        return self.id_personaje
        

    def get_reset(self) -> int:
        '''Retorna la cantidad de reset que tiene el Personaje.'''
        return self.reset
    

    def get_ubicacion(self, valor_directo=False):
        '''
        Retorna la ubicación del Personaje. 
        El argumento valor_directo True establece que debe devolverse la cadena y no el Enum.
        '''
        return self.ubicacion.value if isinstance(self.ubicacion, Maps) and valor_directo else self.ubicacion
    

    def get_nivel(self) -> int:
        '''Retorna el nivel del Personaje.'''
        return self.nivel
    

    def get_raza(self, valor_directo=False):
        '''
        Retorna la raza del Personaje.
        El argumento valor_directo True establece que debe devolverse la cadena y no el Enum.
        '''
        return self.raza.value if isinstance(self.raza, ch) and valor_directo else self.raza
    

    def get_nombre(self):
        '''Retorna el nombre del Personaje.'''
        return self.nombre
    

    def maximo_nivel(self) -> bool:
        '''Retorna verdadero si el Personaje alcanzó el máximo nivel.'''
        return self.get_nivel() == n.MAX_LEVEL.value
    

    def __verificar_cambio_de_ubicacion__(self, mapa:Maps, force:bool=False) -> bool:
        '''Retorna True si el Personaje puede cambiar de mapa, en caso contrario False.'''
        if not isinstance(mapa, Maps):
            print('ERROR ::: Se esperaba un mapa! Se obtuvo: {type(mapa)} | valor: {mapa}')
            return False

        # Se verifica si el mapa existe en el conjunto de mapas ordenado
        if mapa.value not in SET_STR_MAPA:
            print(f'ERROR ::: Debe pasar una ubicación válida: {mapa} no existe')
            return False

        if force:
            return True
        
        POSIBLES_MOVIMIENTOS = obtener_nivel_de_mapas_disponibles(self.get_nivel())
        try:
            # Si puede cambiar de mapa (MAPA_NIVEL esta definido en src/utils/constants.py)
            return MAPA_NIVEL[POSIBLES_MOVIMIENTOS].index(mapa)>=0
        except Exception as e:
            return False

    def __set_ubicacion__(self, mapa, force=False) -> bool:
        if self.__verificar_cambio_de_ubicacion__(mapa, force):
            self.ubicacion = mapa
        return self.ubicacion == mapa
    

    def cambiar_ubicacion(self, mapa:Maps, force=False) -> bool:
        '''
        Gestiona la ubicación del Personaje.
        El parámetro force genera el cambio independientemente de que se 
        cumpla o no el nivel  mínimo necesario.
        '''
        return self.__set_ubicacion__(mapa=mapa, force=force)


