import datetime 

class Response:
    '''
    Response genérico.
    Su estado interno es:
    - evento_timestamp : timestamp de generación del evento.
    - tipo_evento : nombre del evento.
    - estado : Estado del evento. Puede ser: 'fail' o 'success'.
    - motivo : Explica el motivo del estado de response.
    - stdin : Muestra si hubo una entrada del usuario para generar el evento. 
    - stdout : Muestra la salida que se mostraría en pantalla al procesarse el evento.

    Se puede agregar cualquier otro atributo con el método: agregar_atributos(**kwargs)
    '''

    def __init__(self, **kwargs):
        self.evento_timestamp = kwargs.get('evento_timestamp', datetime.datetime.now().timestamp())
        self.tipo_evento = kwargs.get('tipo_evento') 
        self.estado = kwargs.get('estado') 
        self.motivo = kwargs.get('motivo') 
        self.stdout = kwargs.get('stdout')    


    def to_dict(self):
        '''Retorna el estado interno en un diccionario.'''
        return self.__dict__
    

    def agregar_atributos(self, **kwargs):
        '''Permite agregar atributos al response.'''

        for nombre_atributo,valor in kwargs.items():
            setattr(self, nombre_atributo, valor)

        return self
    

    def set_timestamp(self, valor):
        self.timestamp = valor
        return self


    def set_tipo_evento(self, valor):
        self.tipo_evento = valor
        return self


    def set_estado(self, valor):
        if not isinstance(valor, str ) or valor.lower() not in ['error', 'fail', 'success']:
            valor = 'unknown'

        self.estado = valor
        return self


    def set_motivo(self, valor):
        self.motivo = valor
        return self


    def set_stdin(self, valor):
        self.stdin = valor
        return self


    def set_stdout(self, valor):
        self.stdout = valor
        return self
    

class ResponseCuenta(Response):
    '''Response para Cuenta'''

    def __init__(self, **kwargs):

        self.id_cuenta = kwargs.get('id_cuenta')
        self.usuario = kwargs.get('usuario')
        self.contraseña = kwargs.get('contraseña')
        self.estado = kwargs.get('estado')
        self.ban =kwargs.get('ban')
        self.personaje_1 = kwargs.get('personaje_1')
        self.personaje_2 = kwargs.get('personaje_2')
        self.personaje_3 = kwargs.get('personaje_3')
        self.personaje_4 = kwargs.get('personaje_4')
        self.personaje_5 = kwargs.get('personaje_5')
        self.cant_personajes = kwargs.get('cant_personajes')
        self.usando_personaje = kwargs.get('usando_personaje')
        self.fecha_creacion = kwargs.get('fecha_creacion') 
        self.fecha_inicio_sesion = kwargs.get('fecha_inicio_sesion')
        self.fecha_ultima_desconexion = kwargs.get('fecha_ultima_desconexion')
        self.fecha_fin_penalizacion = kwargs.get('fecha_fin_penalizacion')     


    def basado_en(self, cuenta):
        '''Método para generar un self para Cuenta.'''

        if cuenta is not None and not isinstance(cuenta, str):
            self.id_cuenta =cuenta.get_id_cuenta()
            self.usuario =cuenta.get_usuario()
            self.contraseña = cuenta.contraseña
            self.estado = cuenta.get_estado(valor_directo=True)
            self.ban = cuenta.esta_baneado()
            self.personaje_1 = cuenta.get_personaje(slot=1, solo_id=True)
            self.personaje_2 = cuenta.get_personaje(slot=2, solo_id=True)
            self.personaje_3 = cuenta.get_personaje(slot=3, solo_id=True)
            self.personaje_4 = cuenta.get_personaje(slot=4, solo_id=True)
            self.personaje_5 = cuenta.get_personaje(slot=5, solo_id=True)
            self.cant_personajes = cuenta.personajes_creados()
            self.usando_personaje = cuenta.esta_jugando()
            self.fecha_creacion = cuenta.get_creacion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(cuenta.get_creacion(), datetime.datetime) else cuenta.get_creacion()
            self.fecha_inicio_sesion =cuenta.get_inicio_sesion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(cuenta.get_inicio_sesion(), datetime.datetime) else cuenta.get_inicio_sesion()
            self.fecha_ultima_desconexion = cuenta.get_ultimo_ingreso().strftime("%Y-%m-%d %H:%M:%S") if isinstance(cuenta.get_ultimo_ingreso(), datetime.datetime) else  cuenta.get_ultimo_ingreso()
            self.fecha_fin_penalizacion = cuenta.get_penalizacion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(cuenta.get_penalizacion(), datetime.datetime) else cuenta.get_penalizacion()

            return self
        
        return None
    
    
    def agregar_atributos(self, nombre_atributo, valor):
        return self
        

class ResponsePersonaje(Response):
    '''Response para Personaje.'''

    def __init__(self, **kwargs):
        '''las fechas deben ser pasadas como string'''
        self.id_personaje =  kwargs.get('id_personaje')
        self.id_cuenta = kwargs.get('id_cuenta')
        self.estado = kwargs.get('estado')
        self.nombre = kwargs.get('nombre')
        self.raza = kwargs.get('raza')
        self.nivel = kwargs.get('nivel')
        self.reset = kwargs.get('reset')
        self.ubicacion = kwargs.get('ubicacion')
        self.ban = kwargs.get('ban')
        self.fecha_fin_penalizacion = kwargs.get('fecha_fin_penalizacion')
        self.fecha_creacion = kwargs.get('fecha_creacion')
        self.fecha_inicio_sesion = kwargs.get('fecha_inicio_sesion')
        self.fecha_ultima_desconexion = kwargs.get('fecha_ultima_desconexion')


    def basado_en(self, pj):
        '''Método para generar un response basado en un Personaje (objeto).'''
        if pj is not None and not isinstance(pj, str):
            self.id_personaje = pj.get_id_personaje()
            self.id_cuenta = pj.get_id_cuenta()
            self.estado = pj.get_estado(valor_directo=True)
            self.nombre = pj.get_nombre()
            self.raza = pj.get_raza(valor_directo=True)
            self.nivel = pj.get_nivel()
            self.reset = pj.get_reset()
            self.ubicacion = pj.get_ubicacion(valor_directo=True)
            self.ban = pj.esta_baneado()
            self.fecha_fin_penalizacion = pj.get_penalizacion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(pj.get_penalizacion(), datetime.datetime) else pj.get_penalizacion()
            self.fecha_creacion = pj.get_creacion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(pj.get_creacion(), datetime.datetime) else pj.get_creacion()
            self.fecha_inicio_sesion = pj.get_inicio_sesion().strftime("%Y-%m-%d %H:%M:%S") if isinstance(pj.get_inicio_sesion(), datetime.datetime) else pj.get_inicio_sesion()
            self.fecha_ultima_desconexion = pj.get_ultimo_ingreso().strftime("%Y-%m-%d %H:%M:%S") if isinstance(pj.get_ultimo_ingreso(), datetime.datetime) else  pj.get_ultimo_ingreso()

            return self
        
        return None


    def agregar_atributos(self, nombre_atributo, valor):
        return self
    

class ResponseGuild(Response):
    '''
    Response para un clan.

    Su estado interno es:
    - nombre_guild : Nombre del clan. Es un string.
    - master_guild : Personaje master. Objeto Personaje o un dict.
    - miembros : Lista de miembros del clan. Posiblemente se repita el objeto del master.
    '''
    def __init__(self, **kwargs):
        self.nombre_guild = kwargs.get('nombre_guild')
        self.master_guild : ResponsePersonaje | dict = kwargs.get('master_guild')
        self.miembros = kwargs.get('miembros')

            


