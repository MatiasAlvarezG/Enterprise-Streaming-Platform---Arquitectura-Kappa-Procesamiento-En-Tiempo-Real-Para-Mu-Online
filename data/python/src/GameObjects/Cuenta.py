from sys import path
from os.path import abspath, join, dirname
import datetime
from typing import Self
from uuid import uuid4

path.insert(0, abspath(join(dirname(__file__), '../..'))) 
import project_root
from src.GameObjects.Base import Base
from src.utils.ErrorTypes import InvalidIdError, AddCharacterError
from src.utils.utils import generar_caracteres_aleatorios, verificar_uuid


class Cuenta(Base):
    '''
    Clase que representa una cuenta de usuario en MuOnline.
    
    Esta clase maneja la información de la cuenta, incluyendo credenciales, personajes asociados,
    estados de sesión y operaciones relacionadas con la gestión de personajes.

    Atributos (se pasan como **kwargs): 
        - id_cuenta (str): Identificador único de la cuenta con formato UUID4. 
        - usuario (str): Nombre de usuario de la cuenta.
        - contraseña (str): Contraseña de la cuenta.
        - estado (SessionState): Estado de la Cuenta. Por defecto es SessionState.OFFLINE. 
        - ban (int): Establece si la Cuenta esta bloqueada si su valor es 1, por defecto es 0. Si ban es 1 entonce estado debe ser SessionState.BAN
        - personajes (dict): Diccionario con los personajes asociados (claves: personaje_1 a personaje_5, valor: ID o instancia Personaje). 
                             Por defecto el diccionario tiene las 5 claves pero como valor None.
                             Puede pasar un slot especifico pasando el argumento personaje_N (N con un valor de 1 a 5) y de tipo str (su id) o Personaje.
        - _cant_personajes (int): Cantidad de personajes asociados a la cuenta. Por defecto es 0.
                                  Se calcula en base a self.personajes.
        - usando_personaje (bool): Indica si la cuenta está actualmente usando un personaje. Por defecto es False.
        - slot_ultimo_pj_creado (int): Slot del último personaje creado (1-5).
                                       Se calcula en base a la instancia Personaje (a través de su fecha de creación) o 
                                       si solo esta asociado el ID se devuelve el mayor slot como el último registrado.
        - fecha_creacion (datetime): Fecha de creación de la cuenta.
        - fecha_inicio_sesion (datetime): Fecha del último inicio de sesión.
        - fecha_ultima_desconexion (datetime): Fecha de la última desconexión.
        - fecha_fin_penalización (datetime): Fecha que establece el fin del bloqueo de la Cuenta.

    Args:
        - fake_data (bool): Si es True, genera datos aleatorios para la cuenta. 
            - Si se pasan valores para ciertos atributos estos se mantienen aunque fake_data sea True.
        - (otros) **kwargs: Argumentos adicionales para inicializar los atributos de la cuenta.
            - fechas_en_cero (bool): Si es True entonces no genera fechas de sesión (si de creación).

    Recomendaciones:   
    (1) Usar fake_data = True.
    De esta forma el sistema se encarga de forma exitosa toda la coherencia necesaria.
    Caso contrario, debe ser muy coherente con todos los datos, incluído el pasaje de fechas. Tener en cuenta que al crear un 
    Personaje este utiliza las fechas de Cuenta para crear las propias y sigan un patrón lógico. 
    También debe ser coherente en el caso de usando_personaje.
    La coherencia es fundamental para el proyecto ya que dará valores erróneos o casos bordes improbables impidiendo que algunos métodos 
    no se puedan llevar a cabo de forma exitosa.

    (2) Almacenar objeto Personaje en vez de su ID.
    Esto genera mayor coherencia (por ejemplo en el uso de __get_ultimo_personaje_creado__() que devuelve el ultimo slot usado si es string en
      vez de utilizar las fechas)
    Este detalle es útil cuando se interactúa con la base de datos, si solo trabaja con el objeto de forma de test no hace falta.

    (3) Estado de sesión
    Inicie siempre la cuenta como Offline, aun así el proyecto esta realizado para soportar carga de Cuentas y Personajes 
     con cualquier estado (On, Off, Ban y DELETE)

    Aleatoriedad:   
    Se sigue el siguiente patrón:
    - El usuario es generado como un nombre de usuario aleatorio y 5 caracteres aleatorios. Siempre estará en minúscula.
    - Las fechas se generan como sigue:
      - fecha_creacion entre el 2 de enero de 2024 y la fecha actual.
      - fecha_inicio_sesion entre la fecha de creación y la fecha actual.
      - fecha_ultima_desconexion entre la fecha de creación y fecha_inicio_sesion si no es None;
        de lo contrario, se usa la fecha actual.
    '''    

    def __init__(self, fake_data=False, **kwargs):
        # Se las obtienen variables relacionadas a fecha, estado de sesión y ban. También métodos generales.
        super().__init__(kwargs)

        self.id_cuenta = kwargs.get('id_cuenta')

        # Variables relacionadas a credenciales de la Cuenta
        self.usuario = kwargs.get('usuario')
        self.contraseña = kwargs.get('contraseña')

        # Variables relacionadas a Personajes asociados a la Cuenta
        self.personajes = kwargs.get('personajes', 
                                        {
                                          'personaje_1' : kwargs.get('personaje_1'), 
                                          'personaje_2' : kwargs.get('personaje_2'), 
                                          'personaje_3' : kwargs.get('personaje_3'), 
                                          'personaje_4' : kwargs.get('personaje_4'), 
                                          'personaje_5' : kwargs.get('personaje_5')
                                        }
                        )
        self._cant_personajes = self.__get_cant_personajes_asociados__()
        self.usando_personaje = kwargs.get('usando_personaje', False)
        self.slot_ultimo_pj_creado = self.__get_ultimo_personaje_creado__()

        # Datos Random
        if fake_data:
            self.__crear_cuenta_aleatoria__(kwargs)
        else:
            self.fecha_creacion = datetime.datetime.now() if self.get_creacion() is None else self.fecha_creacion


    def __get_ultimo_personaje_creado__(self):
        '''
        Retorna la posición (1 a 5) del último personaje creado si se contiene personajes que sean objetos Personaje.
        Si se almacena solo los Ids de Personajes entonces se devuelve el último slot donde este almacenado.
        En caso de no encontrar retorna -1.
        '''
        import src.GameObjects.Personaje as p

        # Se filtran aquellos Personajes que son ID
        personajes_filtrados = {k: v for k, v in self.personajes.items() if v is not None and isinstance(v, p.Personaje)}
        if len(personajes_filtrados.keys()) > 0 :
            # Se obtiene una lista de tuplas [('personaje_{N}', objeto),...] ordenadas de menor a mayór
            ordenado_por_fecha_asc = sorted(personajes_filtrados.items(), 
                                            key=lambda datos: datos[1].fecha_creacion)
            # Se retorna el slot
            return int(ordenado_por_fecha_asc[-1][0][-1])
        else:
            return int(self.__find_not_free_slot__(reverse=True))
         

    def __get_cant_personajes_asociados__(self) -> int:
        '''Retorna la cantidad de personajes asociados a la Cuenta.'''
        import src.GameObjects.Personaje as p # Se llama de esta forma para evitar errores de dependencias circulares
        cant = 0
        for personaje in self.personajes.values():
            if personaje is not None and (isinstance(personaje, str) or isinstance(personaje, p.Personaje)):
                cant += 1
        return cant


    def print_estados(self):
        return self._print_estados()
    

    def __crear_cuenta_aleatoria__(self, kwargs:dict) -> None:
        '''
        Método que genera datos aleatorios para la Cuenta.
        Los slot de Personaje siguen siendo None.
        El parámetro kwargs son los valores pasados al momento de instanciar la Cuenta.
        Es de utilidad para permitir saber si se pasaron valores o se dio un valor por defecto.
        Recuerde que si quiere evitar la creación de fechas debe pasar el parámetro fechas_en_cero=True
        '''
        if self.get_id_cuenta() is None:
            self.id_cuenta = str(uuid4())

        if self.get_usuario() is None:    
            self.usuario = f'{self.fake.user_name()}{generar_caracteres_aleatorios(5)}'.lower()

        if self.contraseña is None:
            self.contraseña = self.fake.password()

        if kwargs.get('ban') is None and self.fake.boolean(chance_of_getting_true=10):  # Se tiene 10% de probabilidad de estar bloqueada
            self.aplicar_ban()

        # Se crea la fecha de creación de la Cuenta
        if kwargs.get('fecha_creacion') is None or self.get_creacion() is None:
            self.fecha_creacion = self.fake.date_time_between(
                start_date=datetime.datetime(2024,1,2),
                end_date=datetime.datetime.now()
            )

        # Se crea la fecha de inicio de sesión 
        if kwargs.get('fecha_inicio_sesion') is None and not kwargs.get('fechas_en_cero'): 
            self.fecha_inicio_sesion = self.fake.date_time_between(
                start_date=self.get_creacion(),
                end_date=datetime.datetime.now()
            )

            self.fecha_ultima_desconexion = self.fake.date_time_between(
                start_date=self.get_inicio_sesion(),
                end_date=min(
                    self.get_inicio_sesion(),
                    datetime.datetime.now()
                )
            )  

            ## Se solucionan posibles incoherencias
            # Si inició sesión hace más de un dia entonces debe cerrarse la sesión (no tiene sentido que tenga un año jugando)
            if datetime.datetime.now() - self.get_ultimo_ingreso():
                # Verificar si pasaron más de 24 horas desde el inicio
                tiempo_transcurrido = datetime.datetime.now() - self.get_inicio_sesion()
                debe_desconectarse = tiempo_transcurrido > datetime.timedelta(hours=24)

                # Desconectar si pasaron >24h 
                if debe_desconectarse: 
                    self.fecha_ultima_desconexion = self.fake.date_time_between(
                        start_date=self.get_inicio_sesion(),
                        end_date=min(
                            self.get_inicio_sesion() + datetime.timedelta(hours=24), 
                            datetime.datetime.now()
                        )
                    )


    def __validar_personaje__(self, personaje) -> bool:
        '''Valida si un personaje es válido'''
        import src.GameObjects.Personaje as p
        return (isinstance(personaje, str) and verificar_uuid(personaje, throw_exc=False)) or isinstance(personaje, p.Personaje)


    def add_pj(self, personaje, slot=None, **kwargs) -> bool:
        '''
        Agrega un Personaje a la Cuenta en un slot disponible si el parámetro slot es None.
        Puede pasar el parámetro mostrar_msg_al_fallar=True para obtener un mensaje.
        '''

        try: 
            ## Si bien no es correcto agregar un personaje si la Cuenta esta bloqueada
            ## Para el uso del proyecto puede ser útil (por la generación de eventos, por ejemplo, desbloquear Cuenta)
            # if self.esta_baneado():
            #     return False
            
            if not self.__validar_personaje__(personaje):
                raise InvalidIdError(f'ERROR ::: No es válido el Personaje o su ID.')
        
            if self._cant_personajes>5:
                raise AddCharacterError(f'ERROR ::: No puede agregar más Personajes a la Cuenta.')
            
            # Si no se pasó un slot específico
            if not slot:
                # Se obtiene el primer slot disponible
                slot_disponible = self.__get_primer_slot_disponible__()
            
            else: # Se pasa un slot específico
                # Se verifica la posición
                if not isinstance(slot, int) or (slot <= 0 or slot > 5):
                    raise ValueError('ERROR ::: El slot especificado es inválido!')
                
                if self.get_personaje(slot) is None:
                    # El slot está disponible
                    slot_disponible = slot

                else: 
                    raise AddCharacterError('ERROR ::: Existe un Personaje asociado al slot!')

                
            if slot_disponible>0:
                # Si no se paso una cuenta al crear el Personaje entonces debe asegurarse la coherencia de fechas
                if not isinstance(personaje, str) and not personaje._se_paso_cuenta_al_crear_pj:
                    personaje.__generar_fechas_aleatorias_coherentes_a_cuenta_asociada__(cuenta=self)
                self.personajes[f'personaje_{slot_disponible}'] = personaje
                self._cant_personajes += 1

                if not isinstance(personaje, str):
                    # Si se pasó un Objeto Personaje se verifica que ahora contenga el mismo ID de Cuenta.
                    if personaje.id_cuenta != self.id_cuenta:
                        personaje.id_cuenta = self.id_cuenta
                        self.slot_ultimo_pj_creado = self.__get_ultimo_personaje_creado__()

                    # Se verifica la coherencia de estados de sesión en la Cuenta y el Personaje
                    if personaje.esta_online():
                        # No puede haber un Personaje Online si la Cuenta esta Offline ó si esta jugando con otro Personaje
                        if self.esta_jugando():
                            personaje.cerrar_sesion()
                            print('INFO ::: Se cerró sesión del PERSONAJE para mantener la coherencia del estado de sesión de la cuenta!')
                        else:
                            # Se inicia sesión a la Cuenta si estaba desconectada
                            if not self.esta_online():
                                self.iniciar_sesion()
                            self.usando_personaje = True 

                else:
                    # Se actualiza slot_ultimo_pj_creado
                    self.slot_ultimo_pj_creado = slot_disponible
                return True
            return False

        except Exception as e:
            if kwargs.get('mostrar_msg_al_fallar', False) is True:
                print(e)
            return False
        

    def delete_pj(self, id_pj, slot=None, esta_online=False, **kwargs) -> bool:
        '''
        Elimina a un Personaje basado en su ID
        Puede pasar el parámetro mostrar_msg_al_fallar=True para obtener un mensaje.
        '''
        try:
            if id_pj is None:
                raise ValueError('ERROR ::: Debe pasar el ID del personaje')
            
            if slot is None or (isinstance(slot, int) and not 0<slot<6):
                slot = self.get_slot_personaje_por_id(id_pj)

            if slot is not None:
                self.usando_personaje = False if esta_online else self.usando_personaje
                self.personajes[f'personaje_{slot}'] = None
                self._cant_personajes = self._cant_personajes - 1 if self._cant_personajes>0 else 0
                self.slot_ultimo_pj_creado = self.__get_ultimo_personaje_creado__()
                return True
            
            return False
        except Exception as e:
            if kwargs.get('mostrar_msg_al_fallar', False) is True:
                print(e)
            return False

    def __find_free_slot__(self, reverse:bool=False) -> int:
        '''
        Busca si existe un slot DISPONIBLE. Si reverse es True empieza desde el último slot.
        Los slot disponibles son del 1 al 5.
        En caso de no encontrar un slot libre retorna -1.
        '''
        for i in range(1, 6) if not reverse else range(5, 0, -1):
            pj = self.personajes[f'personaje_{i}'] 
            if pj is None:
                return int(i)
        return -1
    

    def __find_not_free_slot__(self, reverse:bool=False) -> int:
        '''
        Busca un slot NO DISPONIBLE. Si reverse es True empieza desde el último slot.
        En caso de no haber un slot libre retorna -1.
        '''
        for i in range(1, 6) if not reverse else range(5, 0, -1):
            pj = self.personajes[f'personaje_{i}']
            if pj is not None:
                return int(i)
        return -1
    
    
    def __get_primer_slot_disponible__(self) -> int:
        '''
        Retorna el primer slot disponible. En caso de no encontrar retorna -1.
        '''
        return self.__find_free_slot__(reverse=False)
    

    def __get_slot_disponible_de_ultimo_a_inicial__(self) -> int:
        '''Retorna el primer slot disponible desde el último slot (5) al primero. En caso de no encontrar retorna -1.'''
        return self.__find_free_slot__(reverse=True)
    

    def __get_slot_mayor_no_disponible__(self) -> int:
        '''Retorna el primer slot mayor no disponible, es decir prueba desde el slot 5 al slot 1. En caso de no encontrar retorna -1.'''
        return self.__find_not_free_slot__(reverse=True)


    def get_slot_ultimo_personaje(self) -> int:
        '''
        Retorna el índice del último personaje creado en la cuenta.

        Returns:
        - int: Índice del último personaje creado (de 0 a 5), o -1 si no hay ninguno.
        '''
        return self.slot_ultimo_pj_creado if self.slot_ultimo_pj_creado >0 else -1
    

    def esta_usando_un_personaje(self):
        '''
        Retorna True si la cuenta está Online y usando un Personaje en ese momento.

        Return:
        - bool: True si está online y usando un personaje; False en caso contrario.
        '''      
        return self.esta_online() and self.usando_personaje
        
    
    def get_list_personaje(self, solo_id=False) -> list:
        '''
        Retorna una lista que contiene los personajes asociados a la cuenta.
        No retorna el slot al cual pertenece.

        Returns:
        - list: Lista de los personajes de la cuenta.
        '''
        return [pj if not solo_id or isinstance(pj, str) else pj.get_id_personaje() for pj in self.personajes.values() if pj is not None]


    def get_personaje_online(self):
        '''
        Si la Cuenta esta jugando con un Personaje lo retorna (solo funciona con objeto Personaje, no con id)
        '''
        if not self.esta_usando_un_personaje: return None
        for pj in self.get_list_personaje():
            if isinstance(pj, str): continue
            if pj.esta_online():
                return pj
        return None


    def copiar_estado_interno_a(self, cta2) -> None:
        '''
        Se copia el estado interno del objeto al pasado por parámetro.
        La idea es utilizarlo en casos de backup
        '''
        if not isinstance(cta2, Cuenta):
            raise TypeError('ERROR ::: cta2 no es de tipo Cuenta')
        cta2.id_cuenta = self.id_cuenta
        cta2.usuario = self.usuario
        cta2.contraseña = self.contraseña
        cta2.estado = self.estado
        cta2.personajes  =  self.personajes
        cta2.fecha_creacion = self.fecha_creacion
        cta2.fecha_inicio_sesion = self.fecha_inicio_sesion
        cta2.fecha_ultima_desconexion = self.fecha_ultima_desconexion
        cta2.usando_personaje = self.usando_personaje
        cta2.slot_ultimo_pj_creado = self.slot_ultimo_pj_creado


    def copiar_estado_interno_de(self, obj) -> None:
        '''Se copia el estado interno del objeto pasado por parámetro.'''
        if not isinstance(obj, Cuenta):
            raise TypeError('ERROR ::: El parámetro obj no es de tipo Cuenta')
        
        self.id_cuenta = obj.id_cuenta
        self.usuario = obj.usuario
        self.contraseña = obj.contraseña
        self.estado = obj.estado
        self.personajes  =  obj.personajes
        self._cant_personajes = obj._cant_personajes
        self.usando_personaje = obj.usando_personaje
        self.fecha_creacion = obj.fecha_creacion
        self.fecha_inicio_sesion = obj.fecha_inicio_sesion
        self.fecha_ultima_desconexion = obj.fecha_ultima_desconexion
        self.usando_personaje = obj.usando_personaje
        self.slot_ultimo_pj_creado = obj.slot_ultimo_pj_creado


    def clonar(self) -> Self:
        '''Retorna un objeto idéntico. Solo para uso de backup, debe eliminarse luego de su uso.'''
        cta = Cuenta(fake_data=False)
        cta.copiar_estado_interno_de(self)
        return cta


    def __str__(self) -> str:
        return f'''id: {self.get_id_cuenta()}\nuser: {self.get_usuario()}\npw: {self.contraseña}\nestado:{self.get_estado()}\nban:{self.ban}\npj1: {self.get_personaje(1)}\npj2: {self.get_personaje(2)}\npj3: {self.get_personaje(3)}\npj4: {self.get_personaje(4)}\npj5: { self.get_personaje(5)}\ncant_personajes: {self._cant_personajes}\nusando_personaje: {self.usando_personaje}\ncreacion: {self.get_creacion()}\nfecha_sesion_actual {self.get_inicio_sesion()}\nfecha_ultima_desconexion: {self.get_ultimo_ingreso()}\nfecha_fin_penalizacion: {self.get_penalizacion()}'''
    

    def get_slot_personaje_por_id(self, id):#:Personaje|str):
        '''
        Retorna el slot (índice) donde se encuentra un personaje dado su ID.

        Parámetros:
        - id (str): ID del personaje a buscar.

        Returns:
        - int or None: Índice del personaje si se encuentra, o None si no está presente.
        '''
        import src.GameObjects.Personaje as p

        try:
            if isinstance(id, p.Personaje):
                id = id.get_id_personaje() if isinstance(id, p.Personaje) else None

            elif not isinstance(id, str):
                raise InvalidIdError('ERROR ::: Debe pasarse un ID de un Personaje.')
            
            for slot in range(5, 0, -1):
                pj = self.personajes[f'personaje_{slot}']
                if isinstance(pj, p.Personaje):
                    pj = pj.get_id_personaje()

                if pj == id:
                    return slot

            return None
        except Exception as e:
            print(e)
            return None
        

    def esta_jugando(self):
        '''Retorna verdadero si la Cuenta esta Online y esta usando un Personaje de la misma.'''
        return self.esta_online() and self.esta_usando_un_personaje()
    

    def get_personaje(self, slot, solo_id=False):
        '''
        Retorna un Personaje especificado por su slot. 
        El parámetro solo_id (True|False) especifica si se quiere retornar el objeto (si esta almacenado) o solo su ID.
        '''
        if not isinstance(slot, int) or not (0 < slot < 6):
            return None
        
        pj = self.personajes.get(f'personaje_{slot}')
        return pj if not solo_id or pj is None or isinstance(pj, str) else pj.id_personaje 
    
    
    def get_id_cuenta(self):
        '''Retorna el id de la Cuenta.'''
        return self.id_cuenta
    

    def personajes_creados(self) -> int:
        '''Retorna la cantidad de Personajes asociados a la Cuenta.'''
        return self._cant_personajes


    def get_usuario(self) -> str| None:
        '''Retorna el nombre de usuario de la Cuenta.'''
        return self.usuario


