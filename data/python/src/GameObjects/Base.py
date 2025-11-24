from os.path import abspath, join, dirname
from sys import path
from abc import abstractmethod, ABC
import datetime
from faker import Faker

path.insert(0, abspath(join(dirname(__file__), '../..'))) 
import project_root
from src.GameObjects.Enums import SessionState as st

class Base(ABC):
    '''Se abstrae variables y métodos comunes para Personaje y Cuenta.'''
    
    def __init__(self, dict_datos:dict):
        super().__init__()

        if not isinstance(dict_datos, dict):
            dict_datos = dict()

        # Variable encargada de crear datos aleatorios
        self.fake = Faker()

        # Variables relacionados al estado de los objetos
        self.ban = dict_datos.get('ban', 0) 
        self.estado = dict_datos.get('estado', st.OFFLINE) if self.ban == 0 else st.BAN

        # Variables relacionados a fechas de los Objetos
        self.fecha_creacion = dict_datos.get('fecha_creacion', None)
        self.fecha_inicio_sesion = dict_datos.get('fecha_inicio_sesion', None)
        self.fecha_ultima_desconexion =  dict_datos.get('fecha_ultima_desconexion', None) 

        # Se gestiona en cada clase la fecha de penalización si no es pasada desde un inicio (con fake_data=True)
        self.fecha_fin_penalizacion =  dict_datos.get('fecha_fin_penalizacion', None)


    def inicio_sesion_una_vez(self):
        '''Retorna inicio sesión alguna vez.'''
        return self.get_inicio_sesion() or self.get_ultimo_ingreso()
    

    def esta_online(self) -> bool:
        '''Retorna si el objeto esta Online.'''
        return self.estado == st.ONLINE


    def get_estado(self , valor_directo=False) -> st | None:
        '''
        Retorna el estado de sesión del objeto.
        El parámetro valor_directo como verdadero retorna el valor del Enum.
        '''
        return self.estado.value if isinstance(self.estado, st) and valor_directo else self.estado
    

    def esta_baneado(self) -> bool:
        '''Retorna si el objeto esta bloqueado.'''
        return self.ban == 1
    

    def get_penalizacion(self, to_str:bool=False) -> datetime.datetime | str | None:
        '''
        Retorna la fecha de penalización del objeto.
        El parámetro to_str retorna en formato cadena en vez de DateTime.
        '''
        if self.fecha_fin_penalizacion is None:
            return None
        return self.fecha_fin_penalizacion if not to_str else self.fecha_fin_penalizacion.strftime("%Y-%m-%d %H:%M:%S")

 
    def get_creacion(self, to_str:bool=False) -> datetime.datetime | str | None:
        '''
        Retorna la fecha de creación del objeto.
        El parámetro to_str retorna en formato cadena en vez de DateTime.
        '''
        if self.fecha_creacion is None:
            return None
        return self.fecha_creacion if not to_str else self.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S")


    def get_inicio_sesion(self, to_str:bool=False) -> datetime.datetime | None:
        '''
        Retorna la fecha de inicio de sesión del objeto
        El parámetro to_str retorna en formato cadena en vez de DateTime.
        '''
        if self.fecha_inicio_sesion is None:
            return None
        return self.fecha_inicio_sesion if not to_str else self.fecha_inicio_sesion.strftime("%Y-%m-%d %H:%M:%S")


    def get_ultimo_ingreso(self, to_str:bool=False) -> datetime.datetime | None:
        '''
        Retorna la fecha de último ingreso del objeto.
        El parámetro to_str retorna en formato cadena en vez de DateTime.
        '''
        if self.fecha_ultima_desconexion is None:
            return None
        return self.fecha_ultima_desconexion if not to_str else self.fecha_ultima_desconexion.strftime("%Y-%m-%d %H:%M:%S")
    

    def __cambiar_estado_sesion__(self, estado:str, force_desban=False, **kwargs) -> bool:
        '''
        Cambia el estado de sesión.
        Si no se pasa un estado devuelve el contrario al actual (a excepción de un estado BAN).
        Si se pasa la variable force_desban=True entonces se desbloquea el Personaje sin verificar si ya cumplió la fecha de penalización.
        '''
        # No se pasó un estado de sesión
        if estado is None:
            # Si el objeto no tiene BAN se toma el contrario al actual
            if not self.esta_baneado():
                estado = st.OFFLINE if self.esta_online() else st.ONLINE
            else:
                return False

        # Se verifica que sea un estado válido (en caso que se haya pasado un estado)
        if estado not in [st.OFFLINE, st.ONLINE, st.BAN]:
            return False
        
        hora_actual = datetime.datetime.now().replace(microsecond=0)

        # Se quiere bloquear el objeto
        if estado == st.BAN: 
            # Se verifica que no tenga BAN
            if not self.esta_baneado():
                penalizacion = kwargs.get('fecha_fin_penalizacion')
                penalizacion.strftime('%Y-%m-%d %H:%M:%S') if isinstance(penalizacion, datetime.datetime) else penalizacion
                self.fecha_fin_penalizacion = self.fake.date_time_between_dates(
                                                datetime_start=datetime.datetime.now(),
                                                datetime_end=datetime.timedelta(days=365)
                                            ) if penalizacion is None else penalizacion
                self.ban = 1

                # Se establece la hora de último ingreso
                if self.esta_online():
                    self.fecha_ultima_desconexion = hora_actual

                self.estado = st.BAN
                return True
            
            return False
        
        # Se quiere cambiar el estado pero tiene BAN
        if self.esta_baneado():
            # Se verifica si se superó la fecha de bloqueo
            if isinstance(self.fecha_fin_penalizacion, datetime.datetime): # Se paso un Datetime
                ya_paso_la_fecha_de_bloqueo = self.fecha_fin_penalizacion <= datetime.datetime.now()
            else: # Se paso un string, se debe convertir a Datetime
                ya_paso_la_fecha_de_bloqueo = datetime.datetime.strptime(self.fecha_fin_penalizacion, '%Y-%m-%d %H:%M:%S') <= datetime.datetime.now()

            if force_desban or ya_paso_la_fecha_de_bloqueo:
                self.ban = 0
                self.fecha_fin_penalizacion = None
            else:
                return False

        self.estado = estado

        # Se establece el horario de entrada o salida del cambio según el estado
        if estado == st.OFFLINE:
            self.fecha_ultima_desconexion = hora_actual
        elif estado == st.ONLINE:
            self.fecha_inicio_sesion = hora_actual

        return True
    

    def iniciar_sesion(self) -> bool:
        '''Se intenta iniciar sesión al objeto si esta Offline.'''
        return self.__cambiar_estado_sesion__(st.ONLINE)


    def cerrar_sesion(self) -> bool:
        '''Se cierra sesión al objeto si esta Online.'''
        return self.__cambiar_estado_sesion__(st.OFFLINE)
    

    def aplicar_ban(self, fecha_fin_penalizacion=None) -> bool:
        '''Se aplica un bloqueo al objeto. Si no se provee una fecha de penalización se genera.'''
        return self.__cambiar_estado_sesion__(st.BAN, fecha_fin_penalizacion=fecha_fin_penalizacion)
    

    def eliminar_ban(self, force=False) -> bool:
        '''Se elimina un bloqueo.'''
        return self.__cambiar_estado_sesion__(st.OFFLINE, force_desban=force)


    def _print_estados(self):
        '''
        FC: Fecha Creación, FIS: Fecha Inicio Sesión, FUD: Fecha Última desconexión y FFP: Fecha Fin Penalización.
        Método utilizado para debug y en los tester.  
        '''
        return f'ESTADO: {self.estado.value} | FC: {self.get_creacion()} | FIS {self.get_inicio_sesion()} | FUD: {self.get_ultimo_ingreso()} | FFP: {self.get_penalizacion()}'
    

    @abstractmethod
    def copiar_estado_interno_a(self, obj):
        pass
    

    @abstractmethod
    def copiar_estado_interno_de(self, obj):
        pass

    @abstractmethod
    def clonar(self):
        pass

