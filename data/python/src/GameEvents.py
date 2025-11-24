from sys import path
from os.path import abspath, join, dirname
import math
import datetime
from time import sleep

path.insert(0, abspath(join(dirname(__file__), '..'))) #/..'))) 
import project_root
from src.GameObjects.Cuenta import Cuenta 
from src.GameObjects.Personaje import Personaje 
from src.GameObjects.Driver import Driver 
from src.GameObjects.Enums import MaxMinLevel, Maps, Character, SessionState
from src.utils.Dado import Dado
from src.utils.constants import MAPA_NIVEL, LIST_ITEMS
from src.utils.utils import obtener_nivel_de_mapas_disponibles
from src.response.ResponseTypes import Response, ResponseCuenta, ResponsePersonaje, ResponseGuild


class GameEvents:
    '''
    Clase que se encarga de gestionar los eventos del "servidor".
    Debe llamarse al método generar_evento_aleatorio() para crear un evento aleatorio.

    Cada evento retorna un diccionario con los detalles de cada evento como de su/s
    personaje/s involucrado/s. En caso de error también son especificados en el mismo.
    '''
    _instance = None

    def __init__(self, conexion):
        if not isinstance(conexion, Driver):
            raise TypeError('ERROR ::: Debe pasarse una conexión! (Driver).')
        
        self.VAL_MIN = 1
        self.VAL_MAX = 33
        self.conexion = conexion


    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    

    def generar_evento_aleatorio(self):
        '''Método que genera un evento aleatorio del juego.'''
        evento = Dado.tirar(self.VAL_MIN, self.VAL_MAX)
        return self.generar_evento(evento)
    

    def generar_evento(self, numero_de_evento:int):
        if not isinstance(numero_de_evento, int):
            raise ValueError(f'ERROR ::: Pase un valor entre [{self.VAL_MIN};{self.VAL_MAX}]')
        
        print(f'evento: {numero_de_evento}')

        try: 
            match numero_de_evento:
                case 1:
                    response = self.subir_nivel()
                case 2:
                    response = self.hacer_reset()
                case 3:
                    response = self.pedir_trade()
                case 4:
                    response = self.pedir_party()
                case 5:
                    response = self.cambiar_mapa()
                case 6:
                    response = self.escribir_chat()
                case 7:
                    response = self.escribir_post()
                case 8:
                    response = self.escribir_por_privado()
                case 9:
                    response = self.asesinar_a_jugador()
                case 10:
                    response = self.ingresar_evento_servidor()
                case 11:
                    response = self.iniciar_quest_evolucion()
                case 12:
                    response = self.crear_arma_chaos()
                case 13:
                    response = self.perder_arma_chaos()
                case 14:
                    response = self.utilizar_baul()
                case 15:
                    response = self.obtener_zen()
                case 16:
                    response = self.atacar_otro_pj()
                case 17:
                    response = self.desconexion_involuntaria()
                case 18:
                    response = self.cambiar_jugador()
                case 19:
                    response = self.borrar_personaje()
                case 20:
                    response = self.crear_cuenta()
                case 21:
                    response = self.enviar_duelo()
                case 22:
                    response = self.anunciar_dorados()
                case 23:
                    response = self.anunciar_fin_dorados()
                case 24:
                    response = self.denunciar_jugador()
                case 25:
                    response = self.subir_nivel_objeto()
                case 26:
                    response = self.sin_exito_subir_nivel_objeto()
                case 27:
                    response = self.comprar_npc()
                case 28:
                    response = self.iniciar_evento_admin()
                case 29:
                    response = self.crear_guild()
                case 30:
                    response = self.unirse_guild()
                case 31:
                    response = self.inicio_sesion_cuenta()
                case 32:
                    response = self.inicio_sesion_personaje()
                case 33:
                    response = self.crear_personaje()
                case _:
                    response = Response(tipo_evento='generar_evento_aleatorio', estado='error', motivo='Valor no esperado').to_dict()
        except Exception:
            response = Response(tipo_evento='generar_evento_aleatorio', estado='error', motivo=f'fallo evento {numero_de_evento}').to_dict()
        sleep(0.1)
        return response


    def _iniciar_cuentas_y_personajes_(self):
        lista_pjs_offline : list[Personaje] = self.conexion.get_personaje_aleatorio(limit=5, online=False)

        if len(lista_pjs_offline) == 0:
            for _ in range(0,5):
                cta = Cuenta(fake_data=True, ban=0)
                pj = Personaje(fake_data=True, ban=0)
                cta.add_pj(pj)
                
                self.conexion.set_cuenta(cta)
                self.conexion.set_personaje(personaje=pj, cuenta=cta)

            self._iniciar_cuentas_y_personajes_()

        for pj in lista_pjs_offline:
            # Inicia sesión al Personaje y también a la Cuenta
            self.conexion.set_iniciar_sesion(obj=pj)


    def generar_un_personaje_online(self) -> Personaje:
        # Se crean 5 Cuentas con un Personaje cada una y se inicia sesión
        self._iniciar_cuentas_y_personajes_()
        pj = self.conexion.get_personaje_online_aleatorio(id_cuenta=None)

        if pj is None:
            raise ValueError('ERROR ::: No se pudo generar un Personaje!')
        
        return pj


    def subir_nivel(self) -> dict: # Evento 1
        '''Método encargado de generar el evento de subida de nivel de un Personaje.'''
        # Se consigue un personja Online
        pj = self.conexion.get_personaje_online_aleatorio(id_cuenta=None)

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='up_level')

        # Si hay un PJ Online
        if pj is not None:
            NIVEL = pj.get_nivel()
            # Si tiene menos que el nivel máximo establecido
            if not pj.maximo_nivel(): 
                # Se persiste la información
                if self.conexion.set_nivel(personaje=pj, nivel=NIVEL+1):
                   RESPONSE = RESPONSE.set_estado('success').set_stdout(f'{pj.get_nombre()} subió un nivel!')\
                                .agregar_atributos(nivel_anterior = NIVEL,
                                                    nivel_actual = pj.get_nivel(),
                                                    mapa = pj.get_ubicacion().value,
                                                    personaje = ResponsePersonaje().basado_en(pj).to_dict())
            # Si tiene el nivel máximo establecido
            else:
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('Nivel Máximo').set_stdout(f'{pj.get_nombre()} alcanzó el nivel máximo!')\
                                .agregar_atributos(nivel_anterior = NIVEL,
                                                    nivel_actual = pj.get_nivel(),
                                                    mapa = pj.get_ubicacion(valor_directo=True),
                                                    personaje = ResponsePersonaje().basado_en(pj).to_dict())
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()


    def hacer_reset(self): # Evento 2
        '''Método encargado de generar el evento de intento de reseteo de un Personaje.'''

        # Se consigue un personaje Online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='reset')

        # Si hay un PJ Online
        if pj is not None:

            NIVEL = pj.get_nivel()
            RESET=pj.get_reset()

            # Si tiene el nivel máximo establecido
            if pj.maximo_nivel(): 
                if self.conexion.set_reset(personaje=pj, reset=RESET + 1):
                    RESPONSE = RESPONSE.set_estado('success').set_stdout(f'{pj.get_nombre()} se reseteo exitosamente!')\
                                .agregar_atributos(nivel_anterior = NIVEL,
                                                   nivel_actual = pj.get_nivel(),
                                                   reset_anterior = RESET,
                                                   reset_actual = pj.get_reset(),
                                                   mapa = pj.get_ubicacion(valor_directo=True),
                                                   personaje = ResponsePersonaje().basado_en(pj).to_dict())
            # No tiene el nivel máximo establecido
            else:
                RESPONSE = RESPONSE.set_estado('fail').set_stdout(f'Nivel Insuficiente, le falta {400 - NIVEL} niveles para aplicar al reset.').set_motivo(f'Nivel insuficiente: {pj.get_nivel()}')\
                            .agregar_atributos(nivel_anterior = NIVEL,
                                                nivel_actual = pj.get_nivel(),
                                                reset_anterior = RESET,
                                                reset_actual = pj.get_reset(),
                                                mapa = pj.get_ubicacion(valor_directo=True),
                                                personaje = ResponsePersonaje().basado_en(pj).to_dict())
                
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    
    
    def pedir_trade(self): # Evento 3
        '''
        Método encargado de generar el evento de trade entre dos jugadores.
        Los dos jugadores deben estar en el mismo mapa (y por ende Online).
        El jugador dos puede aceptar o no el trade. 
        Aunque se acepte el trade puede que no se realice ningún intercambio.
        '''
        # Se consigue 2 personaje online que esten en un mismo mapa (aleatorio)
        pjs = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=2)
        
        # 0 = No aceptó el trade | 1 = Acepto el trade
        dado = Dado.tirar(0,1)

        # Se crea el response
        RESPONSE = Response(tipo_evento='trade')

        # Si se obtuvieron dos PJS
        if isinstance(pjs, list) and len(pjs) == 2:
            pide_trade  : Personaje = pjs[0]
            recibe_trade : Personaje  = pjs[1]

            if dado == 0: # El segundo jugador no aceptó el trade
                MOTIVO_OPC = {0 : 'Tiempo para aceptar agotado.', 1 : f'{recibe_trade.get_nombre()} No aceptó.'}
                MOTIVO = MOTIVO_OPC[Dado.tirar(0,1)]

                RESPONSE = RESPONSE.set_estado('fail').set_stdout(f'No se pudo llevar llevar a cabo la solicitud : {MOTIVO}').set_motivo(MOTIVO)\
                            .agregar_atributos(mapa = pide_trade.get_ubicacion(valor_directo=True),
                                               realiza = ResponsePersonaje().basado_en(pide_trade).to_dict(),
                                               decide = ResponsePersonaje().basado_en(recibe_trade).to_dict(),
                                               resultado='Rechazado')

            else: # El segundo jugador aceptó el trade
                # Posibles acciones tras la aceptación
                RESULTADO = {0 : f'El jugador {pide_trade.get_nombre()} cerró el Trade sin hacer intermcabios.',
                             1 : f'El jugador {recibe_trade.get_nombre()} cerró el Trade sin hacer intermcabios.',
                             2 : f'El jugador {pide_trade.get_nombre()} regaló {Dado.tirar(1,99999999)} de ZEN.',
                             3 : f'El jugador {recibe_trade.get_nombre()} regaló {Dado.tirar(1,99999999)} de ZEN.',
                             4 : f'Los jugadores {pide_trade.get_nombre()} y {recibe_trade.get_nombre()}  intercambiaron {Dado.tirar(1,10)} ITEMS.',
                             5 : f'El jugador {pide_trade.get_nombre()} regaló {Dado.tirar(1,10)} ITEMS al jugador 2.',
                             6 : f'El jugador {recibe_trade.get_nombre()} regaló {Dado.tirar(1,10)} ITEMS al jugador 1.'
                }

                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'El jugador {recibe_trade.get_nombre()} acepto el trade')\
                            .agregar_atributos(resultado=RESULTADO[Dado.tirar(0,6)],
                                               mapa=pide_trade.get_ubicacion(valor_directo=True),
                                               realiza = ResponsePersonaje().basado_en(pide_trade).to_dict(),
                                               decide = ResponsePersonaje().basado_en(recibe_trade).to_dict())
                
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió los personajes necesarios').set_stdout('unknown')

        return RESPONSE.to_dict()


    def pedir_party(self): # Evento 4
        '''Método encargado de generar el evento de party entre jugadores en el mismo mapa'''
        # Se consigue 2 personaje online que esten en un mismo mapa (aleatorio)
        pjs = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=2)
        
        # 0 = El jugador 2 no acepto el trade | 1 = El jugador 1 aceptó el trade
        dado = Dado.tirar(0,1)

        # Se crea el response
        RESPONSE = Response(tipo_evento='party')

        if isinstance(pjs, list) and len(pjs) == 2:
            pide_party = pjs[0]
            recibe_party = pjs[1]

            # El jugador 2 no aceptó el party
            if dado == 0:
                MOTIVO_OPC = {0 : 'Tiempo para aceptar agotado.', 
                              1 : f'El jugador {recibe_party.get_nombre()} No aceptó.'
                }
                MOTIVO = MOTIVO_OPC[Dado.tirar(0,1)]

                RESPONSE = RESPONSE.set_estado('fail').set_stdout(f'No se pudo llevar llevar a cabo la solicitud : {MOTIVO}').set_motivo(MOTIVO)\
                            .agregar_atributos(mapa = pide_party.get_ubicacion(valor_directo=True),
                                               realiza = ResponsePersonaje().basado_en(pide_party).to_dict(),
                                               decide = ResponsePersonaje().basado_en(recibe_party).to_dict(),
                                               resultado='Rechazado')
                
            else: # El jugador 2 acepta el party
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'El jugador {recibe_party.get_nombre()} acepto la solicitud de party')\
                            .agregar_atributos(mapa=pide_party.get_ubicacion(valor_directo=True),
                                               realiza = ResponsePersonaje().basado_en(pide_party).to_dict(),
                                               decide = ResponsePersonaje().basado_en(recibe_party).to_dict(),
                                               resultado='Aceptado')


        else: # Por alguna razón no se pudo conseguir un Personaje o los necesarios
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió los personajes necesarios').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def cambiar_mapa(self):# Evento 5
        '''Método que se encarga de crear el evento de un cambio de mapa de un Personaje.'''
        # Se consigue un personaje online
        pj = self.conexion.get_personaje_online_aleatorio()
        
        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='cambio_mapa')


        # Dado que determina el nivel de mapas a acceder
        dado = Dado.tirar(0,4)

        # Si tiene 200 o mas niveles puede viajar a cualquier mapa o si no, dada la lógica seguida debe conseguirse
        # el mismo nivel de posibles movimientos  y valor de dado 
        if isinstance(pj, Personaje):
            mapa_actual = pj.get_ubicacion(valor_directo=True)
            # Si tiene el nivel necesario actualizar los datos
            NIVEL_MAPA : int = obtener_nivel_de_mapas_disponibles(nivel=pj.get_nivel())
            puede_moverse = NIVEL_MAPA == 4 or NIVEL_MAPA == dado 

            # Se obtiene los posibles mapas a viajar según el nivel
            POSIBLES : int = Dado.tirar(0, len(MAPA_NIVEL[dado])-1)
            nuevo_mapa : Maps = MAPA_NIVEL[dado][POSIBLES] \
                                    if POSIBLES>0 else (Maps.LORENCIA 
                                                        if pj.get_raza(valor_directo=False) not in [Character.MUSE_ELF,
                                                                                                    Character.FAIRY_ELF] 
                                                        else Maps.NORIA)
            
            nuevo_mapa = nuevo_mapa.value if isinstance(nuevo_mapa, Maps) else nuevo_mapa
            if puede_moverse:
                if self.conexion.set_ubicacion(personaje=pj, mapa=nuevo_mapa):
                    RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Movido a {nuevo_mapa} se te descontaron 100000 de ZEN')\
                                .agregar_atributos(mapa_original=mapa_actual,
                                                mapa_nuevo=nuevo_mapa,
                                                personaje = ResponsePersonaje().basado_en(pj).to_dict())
                else:
                    RESPONSE = RESPONSE.set_estado('fail').set_stdout(f'[SISTEMA] Hubo un error al intentar mover el personaje.')\
                                .agregar_atributos(mapa_original=mapa_actual,
                                                mapa_esperado=nuevo_mapa,
                                                personaje = ResponsePersonaje().basado_en(pj).to_dict())    
            else: # No puede moverse al mapa 
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('Nivel Insuficiente').set_stdout(f'No tienes el nivel suficiente para viajar a {nuevo_mapa}')\
                            .agregar_atributos(mapa_original=mapa_actual,
                                               mapa_esperado=nuevo_mapa,
                                               personaje = ResponsePersonaje().basado_en(pj).to_dict())   

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    
        
    def escribir_chat(self): # Evento 6
        '''Método encargado de gestionar el evento de escritura en el chat del mapa del personaje.'''
        # Se consigue un personaje online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='chat')

        POSIBLES = {0 : 'Mi nombre es Matias Alvarez',
                    1 : 'Soy Data Engineer',
                    2 : f'www.github.com/matiasalvarezg',
                    3 : f'Vendo [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                    4 : f'Compro [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                    5 : 'Vendo [RING] por [ITEMS]',
                    6 : '[censurado]',
                    7 : 'Cambio [RING] por [ITEMS]',
                    8 : 'Hola!',
                    9 : 'Adios!',
                    10 : 'Exitos!',
                    11 : 'Felicidades',
                    12 : '[insultos-camuflados]'
                    }
        
        dado = Dado.tirar(0,11)
        texto=POSIBLES[dado]

        # escribir en el chat
        if isinstance(pj, Personaje):
            
            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'{pj.get_nombre()} dice: {texto}')\
                        .agregar_atributos(texto=texto,
                                        personaje = ResponsePersonaje().basado_en(pj).to_dict())
 
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def escribir_post(self): # Evento 7
        '''Método encargado de escribir en el chat global'''
        POSIBLES = {0 : 'Mi nombre es Matias Alvarez',
                    1 : 'Soy Data Engineer',
                    2 : 'www.github.com/matiasalvarezg',
                    3  : f'Vendo [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                    4 : f'Compro [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                    5 : 'Vendo [RING] por [ITEMS]',
                    6 : '[censurado]',
                    7 : 'Cambio [RING] por [ITEMS]',
                    8 : 'Hola!',
                    9 : 'Adios!',
                    10 : 'Éxitos!',
                    11 : 'Felicidades'
                    }
        
        # Se consigue un personaje online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='chat_post')

        dado = Dado.tirar(0,11)
        texto=POSIBLES[dado]

        # Si tiene nivel >= 50 escribir un mensaje en /post
        if isinstance(pj,Personaje):
            
            # escribir en el chat
            if pj.get_nivel() >= 50:
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'{pj.get_nombre()} : {texto}') \
                            .agregar_atributos(texto=f'/post {texto}', \
                                            personaje = ResponsePersonaje().basado_en(pj).to_dict())

            # Si no informar que no tiene nivel 
            else:
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('Nivel Insuficiente').set_stdout('No puedes escribir en /post porque se necesita nivel 50 como mínimo.')\
                            .agregar_atributos(texto=texto,
                                               personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def escribir_por_privado(self):  # Evento 8
        '''Método encargado de generar el evento de chat privado entre dos jugadores.'''        
        POSIBLES = {
                0 : 'Mi nombre es Matias Alvarez',
                1 : 'Soy Data Engineer',
                2 : 'www.github.com/matiasalvarezg',
                3  : f'Vendo [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                4 : f'Compro [ITEM] por {Dado.tirar(1,99999999)} de ZEN',
                5 : 'Vendo [RING] por [ITEMS]',
                6 : '[censurado]',
                7 : 'Cambio [RING] por [ITEMS]',
                8 : 'Hola!',
                9 : 'Adios!',
                10 : 'Exitos!',
                11 : 'Felicidades'
                }
        
        dado = Dado.tirar(0,11)
        texto=POSIBLES[dado]
  
        # Se consiguen dos personajes Online
        pjs : list[Personaje|None] = self.conexion.get_list_personajes_online(limit=2)

        # Se crea el response
        RESPONSE = Response(tipo_evento='chat_privado')
      
        if isinstance(pjs, list) and len(pjs) == 2:
            if pjs[0].get_nivel() >= 6:
                RESPONSE = RESPONSE.set_estado('success').set_stdout(texto)\
                            .agregar_atributos(texto=texto,
                                               personaje_1 = ResponsePersonaje().basado_en(pjs[0]).to_dict(),
                                               personaje_2 = ResponsePersonaje().basado_en(pjs[1]).to_dict())
            else:
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('Nivel Insuficiente')\
                                    .set_stdout(f'No puedes enviar un mensaje a {pjs[1].get_nombre()} porque necesitas tener un nivel mayor o igual a 6')\
                                    .agregar_atributos(texto=texto,
                                                    personaje_1 = ResponsePersonaje().basado_en(pjs[0]).to_dict(),
                                                    personaje_2 = ResponsePersonaje().basado_en(pjs[1]).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
        

    def asesinar_a_jugador(self): # Evento 9
        '''Método encargado de gestionar el evento de asesinato entre 2 jugadores.'''
        # Se consigue 2 personaje online que esten en el mismo mapa
        pjs = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=2)

        # Se crea el response
        RESPONSE = Response(tipo_evento='kill')

        if isinstance(pjs, list) and len(pjs) == 2:
            ## Se calcula el reset de cada personaje
            r1 = pjs[0].get_reset() # reset pj 1
            r2 = pjs[1].get_reset() # reset pj 2

            # Se aplica una lógica para determinar quien es el PJ asesino y quien el asesinado
            asesino = pjs[0] if r1 - 15 >= r2 else (pjs[1] if r2-30>=r1 else pjs[Dado.tirar(0,1)]) 
            asesinado = pjs[0] if asesino == pjs[1] else pjs[1]

            # Daño generado
            DAÑO = abs(asesino.get_reset() + asesino.get_nivel() - asesinado.get_reset() + asesinado.get_nivel()) * 10000 + Dado.tirar(1,50)

            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Asesinaste a {asesino.get_nombre()}. Tu PK aumento en 1.')\
                        .agregar_atributos(cantidad_daño=DAÑO,
                                           ubicacion=asesino.get_ubicacion(valor_directo=True),
                                           victimario = ResponsePersonaje().basado_en(pjs[0]).to_dict(),
                                           victima = ResponsePersonaje().basado_en(pjs[1]).to_dict())
        
        else: # Por alguna razón no se pudo conseguir un Personaje o los necesarios
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió los personajes necesarios').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def ingresar_evento_servidor(self): # Evento 10
        '''Método encargado de generar el evento de ingreso a un evento del juego como "Blood Castle", "Chaos Castle", "Devil Square".'''
        # Se consigue un personaje online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='ingreso_evento')

        EVENTOS = ['Blood Castle', 'Chaos Castle', 'Devil Square']
        dado = Dado.tirar(0, len(EVENTOS)-1)

        if pj is not None:
            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Ingresaste a {EVENTOS[dado]}')\
                        .agregar_atributos(evento=EVENTOS[dado],
                                           personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def iniciar_quest_evolucion(self):  # Evento 11
        '''
        Método encargado de generar el evento de quest de evolución para un Personaje como DK, DW o FE.
        Si el Personaje tiene menos de 50 reset no puede iniciar el quest.
        '''
        # Se consigue a alguien online
        pj = self.conexion.get_personaje_aleatorio_segun_raza((Character.DARK_KNIGHT, Character.DARK_WIZARD, Character.FAIRY_ELF))

        # Se crea el response
        RESPONSE = Response(tipo_evento='quest_evolucion')

        if isinstance(pj, Personaje):
            pj_raza = pj.get_raza(valor_directo=False)
            EVOLUCION = Character.BLADE_KNIGHT if pj_raza == Character.DARK_KNIGHT else (Character.SOUL_MASTER if pj_raza == Character.DARK_WIZARD else Character.MUSE_ELF)
            
            if EVOLUCION is None or not isinstance(EVOLUCION, Character):
                return RESPONSE.set_estado('error').set_motivo('No se pudo detectar la evolución del Personaje')\
                               .agregar_atributos(
                                   valor_evolucion=EVOLUCION if EVOLUCION is not None else None,
                                   personaje=ResponsePersonaje().basado_en(pj).to_dict()).to_dict()
            # iniciar quest
            if pj.get_reset() > 50:
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Iniciaste la quest para evolucionar a {EVOLUCION.value}')\
                            .agregar_atributos(personaje = ResponsePersonaje().basado_en(pj).to_dict())
            else:
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('No tienes los reset necesarios para iniciar el quest de evolución.')\
                            .set_stdout(f'No puedes iniciar la quest para evolucionar a {EVOLUCION.value} por tu falta de fuerza.')\
                            .agregar_atributos(personaje = ResponsePersonaje().basado_en(pj).to_dict())
                    
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def crear_arma_chaos(self):  # Evento 12
        '''Método encargado de generar el evento de creación de un arma chaos en la maquina de Chaos.'''

        # Se consigue alguien online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        ARMAS_CHAOS = ['Chaos staff', 'Chaos Bow', 'Chaos Dragon Axe']
        ARMA_SORTEADA = ARMAS_CHAOS[Dado.tirar(0, len(ARMAS_CHAOS)-1)]

        # Se crea el response
        RESPONSE = Response(tipo_evento='maquina_chaos')

        if isinstance(pj, Personaje): 
            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Se creó con éxito {ARMA_SORTEADA}')\
                        .agregar_atributos(
                            probabilidad_exito = Dado.tirar(50,90),
                            objeto = ARMA_SORTEADA,
                            personaje = ResponsePersonaje().basado_en(pj).to_dict())
        
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def perder_arma_chaos(self):  # Evento 13
        '''Método encargado de gestionar el evento de falla de creación de objeto en una maquina de chaos.'''
        # Se consigue alguien online
        pj = self.conexion.get_personaje_online_aleatorio()

        ARMAS_CHAOS = ['Chaos staff', 'Chaos Bow', 'Chaos Dragon Axe']
        ARMA_SORTEADA = ARMAS_CHAOS[Dado.tirar(0, len(ARMAS_CHAOS)-1)]

        # Se crea el response
        RESPONSE = Response(tipo_evento='maquina_chaos')

        if isinstance(pj, Personaje):
                RESPONSE = RESPONSE.set_estado('fail').set_motivo('La creación fallo').set_stdout(f'La creación falló')\
                            .agregar_atributos(
                                probabilidad_exito = Dado.tirar(50,90),
                                objeto = ARMA_SORTEADA,
                                personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def utilizar_baul(self):  # Evento 14
        '''Método encargado de gestionar el evento de utilizar el baúl de un Personaje.'''
        # Se consigue alguien online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='baul')

        OBJ_BAUL = ['ITEMS', 'ZEN', 'EMPTY']
        INTERACCION = ['Almacenaron', 'Recuperaron']

        caso = OBJ_BAUL[Dado.tirar(0, len(OBJ_BAUL)-1)]
        accion = 'Nada'

        if caso == 'ITEMS':
            accion = f'Se {INTERACCION[Dado.tirar(0, len(INTERACCION)-1)]} {Dado.tirar(1,10)} ITEMS'
        elif caso == 'ZEN':
            accion = f'Se {INTERACCION[Dado.tirar(0, len(INTERACCION)-1)]} {Dado.tirar(1,99999999)} DE ZEN'

        if isinstance(pj, Personaje):
            RESPONSE = RESPONSE.set_estado('success').set_stdout('Abriste el baúl')\
                        .agregar_atributos(
                            accion = accion,
                            personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def obtener_zen(self): # Evento 15
        '''Método encargado de gestionar el evento de obtención de zen.'''
        # Se consigue alguien online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()


        CASO = {0 : 'Trade',
                1 : 'NPC',
                2 : 'Suelo',
                3 : 'Asesinato'
            }
        
        # Se crea el response
        RESPONSE = Response(tipo_evento='obtener_zen')

        if isinstance(pj, Personaje):
            accion = CASO[Dado.tirar(0, len(CASO)-1)]
            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Se obtuvo zen de {accion}')\
                        .agregar_atributos(
                            accion = accion,
                            personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()


    def atacar_otro_pj(self):  # Evento 16
        '''Método encargado de gestionar un evento de un único ataque de un personaje a otro.'''
        pjs = self.conexion.get_list_personajes_mismo_mapa(limit=2)

        # Se crea el response
        RESPONSE = Response(tipo_evento='ataque_entre_personajes')

        if isinstance(pjs, list) and len(pjs) == 2:

            atacante = pjs[Dado.tirar(0,1)]
            atacado = pjs[0] if atacante==pjs[1] else pjs[1]

            # El daño estará basado en la diferencia de reset entre ambos
            dif_reset = max(atacante.get_reset() - atacado.get_reset(), 0)

            # Se calcula el daño (ajustado por la diferencia de resets y nivel)
            nivel_atacante = atacante.get_nivel()
            nivel_atacado = atacado.get_nivel()

            # Se ajusta el daño en función de la diferencia de resets y el nivel
            factor_daño = 100 * (dif_reset + 1) + 10 * (nivel_atacante - nivel_atacado)
            DAÑO = Dado.tirar(factor_daño, factor_daño * 10)

            # Se calcula la probabilidad de que el atacado sea asesinado
            probabilidad_asesinato = (dif_reset / 100) + (atacante.get_reset() / 1000) - (atacado.get_reset() / 1000)
            
            # Si la diferencia de reset es mínima se calcula también en base al nivel
            probabilidad_asesinato += 0.05 * (nivel_atacante - nivel_atacado)  if dif_reset < 2 else probabilidad_asesinato

            exito_asesinato = Dado.tirar_float(0, 1) < probabilidad_asesinato
            asesinato = exito_asesinato and dif_reset >= 140 and atacado.get_reset() <= 500

            if asesinato: 
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Asesinaste a {atacado.get_nombre()}. Tu PK aumento en 1..')\
                            .agregar_atributos(cantidad_daño=DAÑO,
                                               ubicacion=atacante.get_ubicacion(valor_directo=True),
                                               victimario = ResponsePersonaje().basado_en(atacante).to_dict(),
                                               victima = ResponsePersonaje().basado_en(atacado).to_dict())
            
            else: 
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Atacaste a {atacado.get_nombre()}. Le hiciste: {DAÑO} puntos de daño!')\
                            .agregar_atributos(cantidad_daño=DAÑO,
                                               ubicacion=atacante.get_ubicacion(valor_directo=True),
                                               victimario = ResponsePersonaje().basado_en(atacante).to_dict(),
                                               victima = ResponsePersonaje().basado_en(atacado).to_dict())
                
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
            

    def desconexion_involuntaria(self):  # Evento 17
        '''Método encargado de generar el evento de desconexión involuntaria, como cierre del juego, lag, etc.'''
        # Se obtiene un Personaje Online
        pj = self.conexion.get_personaje_online_aleatorio()
        
        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='desconexion_involuntaria')

        if isinstance(pj, Personaje):
            # Se obtiene la Cuenta perteneciente al PJ
            cuenta = self.conexion.get_cuenta_por_id(pj.get_id_cuenta(), con_personaje=True)

            OPC_DESCONEXION = {
                        1 : ['Timet Out', 'Game Closed'],  #'Desconexión lado Cliente'
                        2 : ['Timet Out', 'Lag', 'Seguridad'] #'Desconexión lado Servidor' 
                        }
            
            # Se decide que es lo que se va a desconectar
            desconectado = pj if Dado.tirar(0,5) < 3 else cuenta
            tipo_obj = 'Cuenta' if desconectado == cuenta else 'Personaje'

            # Se decide de donde proviene la desconexion y el motivo del mismo
            CASO = Dado.tirar(1,2)
            EVENTO = Dado.tirar(0, len(OPC_DESCONEXION[CASO]) - 1)
            MOTIVO = OPC_DESCONEXION[CASO][EVENTO]

            # Se actualizan los datos
            if self.conexion.set_cerrar_sesion(obj=desconectado):
                tipo_desconexion = 'Servidor' if CASO==2 else 'Cliente'
                stdout = 'Se cerró el juego' if tipo_obj == 'Cuenta' else 'Se desconecto el Personaje. Bienvenido al menu de Personajes!'
                RESPONSE = RESPONSE.set_estado('success').set_stdout(stdout)\
                                   .agregar_atributos(informacion={
                                                        'generado_por' : tipo_desconexion,
                                                        'motivo' : MOTIVO, 
                                                        'objeto_alcanzado' : tipo_obj},
                                                       cuenta=ResponseCuenta().basado_en(cuenta).to_dict()
                                   )
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def cambiar_jugador(self,intentos=10):  # Evento 18
        '''Método encargado de crear el evento de cambio de jugador.'''
        # Se crea el response
        RESPONSE = Response(tipo_evento='cambiar_jugador')
        
        # Se obtiene una Cuenta con Personajes en sus slot y que este jugando con uno
        cuenta = self.conexion.get_cuenta_online_aleatoria(con_personaje=True, usando_personaje=True)
        if cuenta is None:
            return RESPONSE.set_estado('fail').set_motivo('No se consiguió Cuenta').set_stdout('unknown').to_dict()
        
        # La cuenta tiene un solo Personaje y esta Online
        if cuenta.personajes_creados() == 1:
            return self.cambiar_jugador(intentos=intentos-1) # Se vuelve a intentar

        pj_usando_ahora =  None 
        candidato = []
        
        # Se obtiene el PJ Online y los candidatos a iniciar
        for pj in cuenta.get_list_personaje(solo_id=False):
            if pj.esta_online():
                pj_usando_ahora = pj
            elif not pj.esta_baneado(): # Se evitan personajes bloqueados
                candidato.append(pj)

        if pj_usando_ahora is None:
            return RESPONSE.set_estado('error')\
                            .set_motivo('Fallo el método get_cuenta_online_aleatoria() ó Cuenta.get_personaje_online(). Puede que también se este usando Cuenta sin objeto Personaje almacenado.') \
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict()).to_dict()
 
        # Los demás Personaje tienen ban
        if len(candidato) == 0: 
            return  RESPONSE.set_estado('error')\
                            .set_motivo('Los jugadores restante de la Cuenta contienen ban!')\
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict())

        pj_a_cambiar = candidato[Dado.tirar(0, len(candidato)-1)]

        # Se cierra sesión del pj que se esta usando
        if not self.conexion.set_cerrar_sesion(obj=pj_usando_ahora): #pj_usando_ahora.cerrar_sesion():
            return RESPONSE.set_estado('error')\
                            .set_motivo(f'Falló al cerrar la sesión del personaje {pj_usando_ahora.get_id_personaje()}')\
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                # personaje_usado=ResponsePersonaje().basado_en(pj_usando_ahora).to_dict(),
                                                personaje_anterior=ResponsePersonaje().basado_en(pj_usando_ahora).to_dict(),
                                                personaje_a_cambiar=ResponsePersonaje().basado_en(pj_a_cambiar).to_dict()).to_dict()

        # Se inicia sesión el nuevo Personaje
        if not self.conexion.set_iniciar_sesion(obj=pj_a_cambiar): # Falla el inicio de sesión
            return RESPONSE.set_estado('error')\
                            .set_motivo(f'Falló al iniciar sesión del nuevo personaje')\
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                personaje_anterior=ResponsePersonaje().basado_en(pj_usando_ahora).to_dict(),
                                                personaje_a_cambiar=ResponsePersonaje().basado_en(pj_a_cambiar).to_dict()).to_dict()
        # Se inicia correctamente
        return RESPONSE.set_estado('success').set_stdout(f'Ingresaste con {pj_a_cambiar.get_nombre()}')\
            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                personaje_anterior=ResponsePersonaje().basado_en(pj_usando_ahora).to_dict(),
                                personaje_a_cambiar=ResponsePersonaje().basado_en(pj_a_cambiar).to_dict()).to_dict()



    def borrar_personaje(self): # Evento 19
        '''Método encargado de gestionar el evento de eliminación voluntaria de un personaje.'''
        # Se consigue un personaje
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='eliminar_personaje')

        if isinstance(pj, Personaje):
            estado_original = pj.get_estado(valor_directo=True)
            if self.conexion.set_borrar_personaje(pj):
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Su personaje {pj.get_nombre()} fue eliminado con éxito!')\
                                   .agregar_atributos(estado_anterior=estado_original,
                                                      personaje=ResponsePersonaje().basado_en(pj).to_dict())
            else:
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Su personaje {pj.get_nombre()} no pudo ser eliminado, contacte con un administrador.')\
                                   .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict())           
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()


    def crear_cuenta(self): # Evento 20
        '''Método encargado de crear el evento de creación de una Cuenta.'''
        cuenta = Cuenta(fake_data=True, ban=0, fecha_creacion=datetime.datetime.now(), 
                        fecha_inicio_sesion=None, fecha_ultima_desconexion=None)

        RESPONSE = Response(tipo_evento='crear_cuenta')

        if self.conexion.set_cuenta(cuenta):
            RESPONSE = RESPONSE.set_estado('success').set_stdout('La cuenta fue creada con éxito!')\
                                .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict())
        else: RESPONSE = RESPONSE.set_estado('fail').set_motivo('unknown').set_stdout('unknown')

        return RESPONSE.to_dict()        


    def crear_personaje(self): # Evento 33
        '''Método encargado de crear el evento de creación de un Personaje.'''

        def puede_crear_mas_pj() -> bool:
            '''Si la Cuenta tiene personaje y alguno de estos tiene nivel 255 o superior puede crear Dark Lord y Magic Gladiator.'''
            for pj in cuenta.get_list_personaje(solo_id=False):
                if pj.get_nivel() >= 255:
                    return True
            return False

        RESPONSE = Response(tipo_evento='crear_personaje')
        cuenta = self.conexion.get_cuenta_con_slot_disponibles(online=True, aleatorio=True, con_personaje=True)
        
        if cuenta is None:
            return RESPONSE.set_estado('fail').set_motivo('No hay Cuenta con slot disponible').set_stdout('unknown').to_dict()
        
        LIST_RAZA = [Character.DARK_KNIGHT, Character.DARK_WIZARD, Character.FAIRY_ELF]
        
        # Si tiene PJ y alguno tiene nivel 250 o superior puede crear Dark Lord y Magic Gladiator
        if cuenta.personajes_creados() > 0 and puede_crear_mas_pj():
            LIST_RAZA.extend([Character.DARK_LORD, Character.MAGIC_GLADIATOR])

        RAZA_SORT = LIST_RAZA[Dado.tirar(0, len(LIST_RAZA)-1)]

        pj = Personaje(fake_data=True, nivel=MaxMinLevel.MIN_LEVEL.value, reset=0, raza=RAZA_SORT, estado=SessionState.OFFLINE,  
                       fecha_creacion=datetime.datetime.now(), fecha_inicio_sesion=None, fecha_fin_penalizacion=None)
        
        if not cuenta.add_pj(pj):
            return RESPONSE.set_estado('error').set_motivo('Hubo un error al intentar agregar al personaje a la cuenta.')\
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                               personaje=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(), 
                                                                                              basado_en=pj, 
                                                                                              convertir_a_dict=True))\
                            .to_dict()

        if self.conexion.set_personaje(personaje=pj, cuenta=cuenta):
            RESPONSE = RESPONSE.set_estado('success').set_stdout('El personaje fue creado con éxito!')\
                                .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                   personaje=ResponsePersonaje().basado_en(pj).to_dict()
                                                   )
        else:
            return RESPONSE.set_estado('error').set_motivo('Hubo un error al intentar persistir al personaje en la base de datos.')\
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                               personaje=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(), 
                                                                                              basado_en=pj, 
                                                                                              convertir_a_dict=True))\
                            .to_dict()
        
        return RESPONSE.to_dict()    
    
    def enviar_duelo(self): # Evento 21
        '''Método encargado de crear el evento de envío de duelo entre dos jugadores.'''
        # Buscar dos jugadores 
        pjs = self.conexion.get_list_personajes_mismo_mapa(limit=2)

        # 1 = pj2 acepto el duelo | 0 = pj2 no aceptó el duelo
        dado = Dado.tirar(0, 1)

        RESPONSE = Response(tipo_evento='duelo')

        if isinstance(pjs, list) and len(pjs) == 2:
            # El pj2 aceptó el duelo
            if dado == 1:
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'El personaje {pjs[1].get_nombre()} aceptó el duelo! Que comience la batalla!')\
                                   .agregar_atributos(
                                       ubicacion=pjs[0].get_ubicacion(valor_directo=True),
                                       personaje_1=ResponsePersonaje().basado_en(pjs[0]).to_dict(),
                                       personaje_2=ResponsePersonaje().basado_en(pjs[1]).to_dict())
            else:
                MOTIVO = ['No aceptó el duelo', 'Tiempo de espera agotado']
                RESPONSE = RESPONSE.set_estado('fail').set_stdout(f'El personaje {pjs[1].get_nombre()} no aceptó el duelo!')\
                                   .agregar_atributos(
                                       motivo= MOTIVO[Dado.tirar(0,1)],
                                       ubicacion=pjs[0].get_ubicacion(valor_directo=True),
                                       personaje_1=ResponsePersonaje().basado_en(pjs[0]).to_dict(),
                                       personaje_2=ResponsePersonaje().basado_en(pjs[1]).to_dict())

        else: # Por alguna razón no se pudo conseguir una Cuenta
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Cuenta').set_stdout('unknown')

        return RESPONSE.to_dict()


    def anunciar_dorados(self): # Evento 22
        '''Método encargado de crear el evento de anuncio de invasión de dorados.'''

        cant_pjs_online = self.conexion.get_cantidad_de_conectados(tabla='personaje') 
        cant_ctas_online = self.conexion.get_cantidad_de_conectados(tabla='cuenta') 

        RESPONSE = Response(tipo_evento='inicio_invasion_dorados', stdout='¡Los Monstruos Dorados invaden el Continente de MU!')\
                            .agregar_atributos(online_pjs=cant_pjs_online, online_cuentas=cant_ctas_online)
        
        return RESPONSE.to_dict()


    def anunciar_fin_dorados(self): # Evento 23
        '''Método encargado de crear el evento de finalización de invasión de dorados.'''
        cant_pjs_online = self.conexion.get_cantidad_de_conectados(tabla='personaje') 
        cant_ctas_online = self.conexion.get_cantidad_de_conectados(tabla='cuenta') 

        RESPONSE = Response(tipo_evento='fin_invasion_dorados', stdout='¡Los Monstruos Dorados abandonaron el Continente de MU!')\
                            .agregar_atributos(online_pjs=cant_pjs_online, online_cuentas=cant_ctas_online)
        
        return RESPONSE.to_dict()


    def denunciar_jugador(self): # Evento 24
        '''Método encargado de generar el evento de denuncia de un jugador a otro.'''
        pjs = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=2)

        # Se crea el response
        RESPONSE = Response(tipo_evento='denuncia')

        if isinstance(pjs,list):
            if len(pjs) != 2:
                return RESPONSE.set_estado('error').set_motivo('No se obtuvieron dos Personajes').set_stdout('unknown').to_dict()

            denunciante, denunciado = pjs[0], pjs[1]
            
            if not isinstance(denunciado, Personaje) or not isinstance(denunciante, Personaje):
                return RESPONSE.set_estado('error').set_motivo('Los objetos obtenidos no son Personajes').set_stdout('unknown')\
                    .agregar_atributos(obj_1=str(type(pjs[0], obj_2=str(type(pjs[1]))))).to_dict()

            else:
                CASO = ['Discriminación', 'Bug de LVL', 'Trampas', 'Acoso', 'Otro']
                RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Tu denuncia a {denunciado.get_nombre()} fue enviada con éxito!')\
                                    .agregar_atributos(
                                        motivo=CASO[Dado.tirar(0, len(CASO) - 1)],
                                        denunciante=ResponsePersonaje().basado_en(denunciante).to_dict(),
                                        denunciado=ResponsePersonaje().basado_en(denunciado).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió dos Personajes').set_stdout('unknown')

        return RESPONSE.to_dict()


    def subir_nivel_objeto(self): # Evento 25
        '''Método encargado de crear el evento de subida de nivel de un item del juego.'''
        # Se consigue un pj online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='subir_nivel_obj')

        # LIST_ITEMS es una lista que contiene nombre de items, esta definido en src/utils/constants.py
        item = LIST_ITEMS[Dado.tirar(0, len(LIST_ITEMS)-1)]

        # El nivel máximo de un item es +13 y su nivel mínimo es 0
        lvl = Dado.tirar(0,12)

        if isinstance(pj, Personaje):
            RESPONSE = RESPONSE.set_estado('success').set_stdout(f'Se pudo subir el item de nivel!')\
                        .agregar_atributos(objeto={'nombre' : item,
                                                    'nivel_anterior' : lvl,
                                                    'nivel_actual' : lvl+1
                                                },
                                           personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()


    def sin_exito_subir_nivel_objeto(self): # Evento 26
        '''Método encargado de crear el evento de fallo de subida de nivel de un item del juego.'''

        # Se consigue un pj online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='subir_nivel_obj')

        # LIST_ITEMS es una lista que contiene nombre de items, esta definido en src/utils/constants.py
        item = LIST_ITEMS[Dado.tirar(0, len(LIST_ITEMS)-1)]
        lvl = Dado.tirar(0,12)

        if isinstance(pj, Personaje):
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('La probabilidad no estuvo a favor del usuario').set_stdout(f'No se pudo subir el item de nivel!')\
                        .agregar_atributos(objeto={'nombre' : item,
                                                    'nivel_anterior' : lvl},
                                           personaje = ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()


    def comprar_npc(self): # Evento 27
        '''Método encargado de un evento de compra a un NPC del juego.'''
        # Se consigue un pj online
        pj = self.conexion.get_personaje_online_aleatorio()

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='compra_npc')

        if isinstance(pj, Personaje):
            # Se aleatoriza la cantidad de items que se va a comprar 
            num_items_comprado = Dado.tirar(0, 10)

            # Se calcula el zen gastado
            zen_gastado = Dado.tirar(1,99999999) if num_items_comprado > 0 else 0
            estado = 'fail' if num_items_comprado == 0 else 'success'
            obj = []

            if estado == 'success':
                # Opc de compras
                OPC = ('Poción', 'Manzana', 'Chaos', 'Orbes', 'Item', 'Entrada Evento', 'Ring', 'Box', 'Jewel of Life') if num_items_comprado > 0 else []

                # Se simula la compra
                obj = [OPC[Dado.tirar(0, len(OPC)-1)] for _ in range(0, num_items_comprado)]

            stdout = 'Se cerró la compra con el NPC'

            RESPONSE = RESPONSE.set_estado(estado).set_stdout(stdout)\
                        .agregar_atributos(objeto_comprado = obj, 
                                           zen_gastado = zen_gastado,
                                           personaje = ResponsePersonaje().basado_en(pj).to_dict())
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def iniciar_evento_admin(self): # Evento 28
        '''Método encargado de gestionar el inicio de un evento creado por un administrador.'''
        EVENTOS = ['Kundums En Lorencia', 'Búsqueda', 'Duelos 1 vs 1', 
                   'Duelos de Guild', 'Preguntas y Respuestas']

        return Response(tipo_evento='evento_admin').agregar_atributos(admin='Matias_Alvarez', 
                                                                      evento=EVENTOS[Dado.tirar(0, len(EVENTOS)-1)]).to_dict()


    def crear_guild(self): # Evento 29
        '''
        Método encargado de gestionar la creación de una guild.
        Solo puede realizarse si el Personaje tiene más de 50 reset.
        '''
        pj = self.conexion.get_personaje_sin_guild(online=True, aleatorio=True)

        if pj is None:
            pj = self.generar_un_personaje_online()

        # Se crea el response
        RESPONSE = Response(tipo_evento='crear_guild')

        if isinstance(pj, Personaje):
            # Se crea la guild
            if pj.get_reset()>50 and self.conexion.set_guild(personaje=pj):
                # Para simplificar todas las guild tienen el nombre del master (pj)
                RESPONSE.set_estado('success').set_stdout(f'GUILD {pj.get_nombre()} creada con éxito')\
                    .agregar_atributos(guild=ResponseGuild(nombre_guild=pj.get_nombre(), 
                                                           master_guild=ResponsePersonaje().basado_en(pj).to_dict(),
                                                           miembros=[pj.get_id_personaje()]).to_dict())
                
            # El personaje no tiene la fuerza necesaria para ser lider de un clan
            else:
                RESPONSE.set_estado('fail').set_motivo('Reset Insuficiente')\
                    .set_stdout(f'No tienes la fuerza necesaria para ser un líder! Necesitas tener 50 o mas reset para crear una guild!')\
                    .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict())

        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def unirse_guild(self): # Evento 30
        '''
        Método encargado de crear el evento de intento de union a un clan.
        Dependiendo del nivel del personaje que envia la invitación puede ser aceptado o no.
        '''
        # Se crea el response
        RESPONSE = Response(tipo_evento='unirse_a_guild')

        # Se consigue un pj online y sin guild
        pj = self.conexion.get_personaje_sin_guild(online=True, aleatorio=True)

        # Si no existe GUILD entonces el evento no puede suceder.
        if self.conexion.get_cantidad_de_guilds_creadas() <= 0: # Puede retornar -1 si hay un error.
            return RESPONSE.set_estado('fail').set_motivo('No existe ninguna guild')\
                           .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict()).to_dict()
        
        if isinstance(pj, Personaje):
            # Se obtiene una guild aleatoria
            id_guild_aleatoria = self.conexion.get_id_guild_aleatoria()
            # Se obtiene el id del master
            id_master = self.conexion.get_id_master_guild(id_guild=id_guild_aleatoria)

            # Se obtiene el objeto Personaje del master
            master = self.conexion.get_personaje_por_id(id_personaje=id_master)

            # Se obtiene la cantidad de reset del master para calcular la "probabilidad" de aceptación del solicitante
            reset_master = master.get_reset()

            # La probabilidad de aceptación se calcula según la diferencia de reset que haya entre el master y el PJ en cuestión
            # Se le agrega cierto margen de aceptación para simular el "porque si" tan característico del ser humano haciendo que aunque se tenga 
            # una diferencia abismal -por ejemplo 400 reset- el master decida aceptarlo aunque es una probabilidad muy ínfima.
            if pj.get_reset() >= reset_master or Dado.tirar(0, 100) in [2,3,5,47]:
                probabilidad = 100
            else:
                diferencia = reset_master - pj.get_reset()
                probabilidad = 100 * math.exp(-diferencia / 100) # Se intenta "suavizar" la probabilidad según la diferencia de reset
                                                                 # por eso paso en negativo la variable diferencia
            
            # Se obtiene una lista de los miembros del clan
            lista_miembros = self.conexion.get_list_personajes_miembros_guild(id_guild=id_guild_aleatoria)
            # Se genera otra lista que contiene ResponsePersonaje para cada uno de ellos
            lista_response_miembros = [ResponsePersonaje().basado_en(pj).to_dict() for pj in lista_miembros]

            # Se acepta el ingreso
            if probabilidad>=60:
                if not self.conexion.set_personaje_a_guild(personaje=pj, id_guild=id_guild_aleatoria):
                    return RESPONSE.set_estado('error').set_motivo('set_personaje_a_guild() no estableció el personaje')\
                                   .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict(),
                                                      guild=ResponseGuild(nombre_guild=master.get_nombre(), 
                                                                         master_guild=ResponsePersonaje().basado_en(master)).to_dict()
                                                      ).to_dict()
                # Se genera el RESPONSE final
                RESPONSE = RESPONSE.set_estado('success').set_stdout('Tu solicitud fue aceptada! Bienvenido al clan!')\
                                   .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict(),
                                                      guild=ResponseGuild(nombre_guild=master.get_nombre(), 
                                                                          master_guild=ResponsePersonaje().basado_en(master).to_dict(),
                                                                          miembros=lista_response_miembros).to_dict()
                                                      )
            # Se rechaza el ingreso
            else:
                motivo = 'Por falta de resets' if 0 <= probabilidad < 50 else 'Criterio del Master Guild'
                RESPONSE = RESPONSE.set_estado('fail').set_motivo(f'posiblemente: {motivo}').set_stdout('Tu solicitud fue rechazada!')\
                                   .agregar_atributos(personaje=ResponsePersonaje().basado_en(pj).to_dict(),
                                                      guild=ResponseGuild(nombre_guild=master.get_nombre(), 
                                                                          master_guild=ResponsePersonaje().basado_en(master).to_dict(),
                                                                          miembros=lista_response_miembros).to_dict()
                                                      )
        else: # Por alguna razón no se pudo conseguir un Personaje
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Personaje').set_stdout('unknown')

        return RESPONSE.to_dict()   
        

    def acomodar_response_basado_en_obj(self,
                                        tipo_response:ResponseCuenta|ResponsePersonaje,
                                        basado_en:Cuenta|Personaje|None,
                                        convertir_a_dict:bool=False
                                        ):
        '''
        Método encargado de crear un Response en caso que se pueda o retorne None.
        Es útil cuando no se sabe si algún valor de "basado_en" vendrá como None.
        '''

        if basado_en is None:
            return None 
        
        if not isinstance(tipo_response, (ResponseCuenta, ResponsePersonaje)):
            raise TypeError('ERROR ::: Debe proveer un ResponseCuenta o ResponsePersonaje en el parámetro "tipo_response".')
        
        if not isinstance(basado_en, (Personaje, Cuenta)):
            raise TypeError('ERROR ::: Debe proveer una Cuenta o un Personaje en el parámetro "basado_en".')
        
        if (isinstance(basado_en, Cuenta) and isinstance(tipo_response, ResponsePersonaje)) or \
            (isinstance(basado_en, Personaje) and isinstance(tipo_response, ResponseCuenta)):
            raise TypeError(f'ERROR ::: El tipo de response no es del tipo esperado para {type(basado_en)}')
        
        RESPONSE = tipo_response.basado_en(basado_en)

        return RESPONSE.to_dict() if convertir_a_dict else RESPONSE


    def inicio_sesion_cuenta(self,intentos=10): # Evento 31
        '''Método encargado de la gestión del evento de inicio de sesión de una Cuenta.'''
        cuenta = self.conexion.get_list_cuenta_aleatoria(online=False, limit=1, con_personaje=True)

        RESPONSE = Response(tipo_evento='inicio_sesion_cuenta')
        if isinstance(cuenta, Cuenta):
            ESTADO_INI = cuenta.get_estado(valor_directo=True)
            if self.conexion.set_iniciar_sesion(obj=cuenta):
                RESPONSE = RESPONSE.set_estado('success')\
                                   .agregar_atributos(estado_original = ESTADO_INI, 
                                                      cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                      personaje_1=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(),
                                                                                                       basado_en=cuenta.get_personaje(slot=1, solo_id=False),
                                                                                                       convertir_a_dict=True),
                                                      personaje_2=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(),
                                                                                                       basado_en=cuenta.get_personaje(slot=2, solo_id=False),
                                                                                                       convertir_a_dict=True),
                                                      personaje_3=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(),
                                                                                                       basado_en=cuenta.get_personaje(slot=3, solo_id=False),
                                                                                                       convertir_a_dict=True),
                                                      personaje_4=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(),
                                                                                                       basado_en=cuenta.get_personaje(slot=4, solo_id=False),
                                                                                                       convertir_a_dict=True),
                                                      personaje_5=self.acomodar_response_basado_en_obj(tipo_response=ResponsePersonaje(),
                                                                                                       basado_en=cuenta.get_personaje(slot=5, solo_id=False),
                                                                                                       convertir_a_dict=True)
                                                      )
            else: # No se inicio sesión
                if cuenta.esta_baneado():
                    RESPONSE = RESPONSE.set_estado('fail').set_motivo(f'La cuenta esta bloqueada').set_stdout('No puede iniciar sesión ya que la cuenta esta bloqueada')\
                                        .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict())
                else:    
                    RESPONSE = RESPONSE.set_estado('error').set_motivo(f'falló el método get_list_cuenta_aleatoria()')\
                                       .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict()).to_dict()
        else: # Por alguna razón no se pudo conseguir una Cuenta
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Cuenta').set_stdout('unknown')

        return RESPONSE.to_dict()
    

    def inicio_sesion_personaje(self, intentos=10): # Evento 32
        '''Método que genera el evento de inicio de sesión de un Personaje con una Cuenta que esta Online pero sin jugar.'''

        # Se obtiene una cuenta
        cuenta = self.conexion.get_list_cuenta_online_sin_jugar_aleatoria(con_personaje=True, limit=1)
        
        RESPONSE = Response(tipo_evento='inicio_sesion_personaje')

        if isinstance(cuenta, Cuenta):
            if cuenta.get_slot_ultimo_personaje() != -1:
                # Se obtienen los personajes de la cuenta que no tiene BAN
                pjs =  [pj for pj in cuenta.get_list_personaje() if pj is not None and not pj.esta_baneado()]
            
                # Verifica si la cuenta tiene personajes con los que poder jugar
                if len(pjs) == 0:
                    # Caso que no tenga se intenta encontrar otra cuenta Online
                    return self.inicio_sesion_personaje(intentos - 1) if intentos>0 else RESPONSE.set_estado('fail').set_motivo(f'No se encontro cuenta en {intentos} intentos').to_dict()
                
                # Se obtiene un personaje aleatorio 
                pj_sorteado = pjs[Dado.tirar(0, len(pjs)-1)]

                # Se inicia sesion en el mismo
                if self.conexion.set_iniciar_sesion(obj=pj_sorteado):
                    RESPONSE = RESPONSE.set_estado('success')\
                                    .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                       personaje=ResponsePersonaje().basado_en(pj_sorteado).to_dict())

            else:
                return self.inicio_sesion_personaje(intentos - 1) \
                    if intentos>0 else RESPONSE.set_estado('fail').set_motivo('No se encontro cuenta en {intentos} intentos').to_dict()
        else: # Por alguna razón no se pudo conseguir una Cuenta
            RESPONSE = RESPONSE.set_estado('fail').set_motivo('No se consiguió Cuenta').set_stdout('unknown')

        return RESPONSE.to_dict()
    




