from sys import path
from os.path import abspath, join, dirname
import unittest
import datetime
from faker import Faker
from uuid import uuid4
from time import sleep

path.insert(0, abspath(join(dirname(__file__), '../../..'))) 
import project_root
import src.GameObjects.Cuenta as c
import src.GameObjects.Personaje as p
from src.GameObjects.Enums import SessionState as st, Character as ch, Maps as m
from src.utils.ErrorTypes import AddCharacterError

class TestPersonaje(unittest.TestCase):
    '''Clase de prueba para Personaje'''

    def setUp(self) -> None:
        self.fake = Faker()
        self.RAZAS = {ch.BLADE_KNIGHT : ch.BLADE_KNIGHT.value, 
                      ch.DARK_KNIGHT : ch.DARK_KNIGHT.value, 
                      ch.DARK_LORD : ch.DARK_LORD.value, 
                      ch.DARK_WIZARD : ch.DARK_WIZARD.value, 
                      ch.FAIRY_ELF : ch.FAIRY_ELF.value, 
                      ch.MAGIC_GLADIATOR : ch.MAGIC_GLADIATOR.value, 
                      ch.MUSE_ELF : ch.MUSE_ELF.value, 
                      ch.SOUL_MASTER : ch.SOUL_MASTER.value}


    def tearDown(self) -> None:
        del self.fake


    def __verificar_atributos_personaje__(self, pj, cuenta=None, agregar_objeto=None):
        '''
        Método que verifica todos los atributos de un Personaje.
        agregar_objeto:str=obj|id determina que se agrego a la cuenta el Personaje ('obj') ó su id ('id').
        Si es None no se agrego a la cuenta.
        '''

        if not isinstance(pj, p.Personaje):
            raise TypeError('ERROR ::: Debe pasarse un Personaje.')
        
        if cuenta and not isinstance(cuenta, (c.Cuenta)):
            raise TypeError('ERROR ::: Se paso una Cuenta que no es de tipo Cuenta.')

        if agregar_objeto and not isinstance(agregar_objeto, str):
            agregar_objeto = None

        # Se verifica que el id_personaje exista y sea una cadena
        self.assertIsNotNone(pj.id_personaje)
        self.assertIsNotNone(pj.get_id_personaje())
        self.assertEqual(pj.get_id_personaje(), pj.id_personaje)
        self.assertIsInstance(pj.get_id_personaje(), str)

        # Se verifica que el id_cuenta exista y sea una cadena
        self.assertIsNotNone(pj.get_id_cuenta())
        self.assertIsNotNone(pj.id_cuenta)
        self.assertEqual(pj.get_id_cuenta(), pj.id_cuenta)
        self.assertIsInstance(pj.get_id_cuenta(), str)

        # NO ES CUENTA TEST
        if cuenta: 
            slot = cuenta.get_slot_personaje_por_id(pj.get_id_personaje())
            self.assertIsNotNone(slot)
            # Se consigue al personaje (su id o su objeto, según el caso)
            pj_cuenta = cuenta.get_personaje(slot)
            # El id de la cuenta asociado al Personaje debe ser igual al id de la Cuenta pasada
            self.assertEqual(pj.get_id_cuenta(), cuenta.get_id_cuenta())

            # Se agrego el Objeto al slot
            if isinstance(agregar_objeto, str):
                if agregar_objeto == 'obj':
                    self.assertIsInstance(pj_cuenta, p.Personaje)
                # Se agrego el Id del Personaje al slot
                elif agregar_objeto == 'id':
                    self.assertIsInstance(pj_cuenta, str)
                    self.assertEqual(pj_cuenta, pj.get_id_personaje())

        # # Es CUENTA TEST
        # else:
        #     # Su ID de cuenta debe ser CUENTA_TEST
        #     self.assertEqual(pj.get_id_cuenta(), 'CUENTA_TEST') 

        # Se verifica que el reset sea entero y mayor o igual a 0
        self.assertIsNotNone(pj.reset)
        self.assertIsNotNone(pj.get_reset())
        self.assertEqual(pj.reset, pj.get_reset())
        self.assertIsInstance(pj.get_reset(), int)
        self.assertGreaterEqual(pj.get_reset(), 0)

        # Se verifica que el nivel sea entero y cumpla con el intervalo [1,400]
        self.assertIsNotNone(pj.nivel)
        self.assertIsNotNone(pj.get_nivel())
        self.assertEqual(pj.nivel, pj.get_nivel())
        self.assertIsInstance(pj.get_nivel(), int)
        self.assertGreaterEqual(pj.get_nivel(), 1)
        self.assertLessEqual(pj.get_nivel(), 400)

        # Se verifica que la raza exista, sea una cadena y sea algunas de las RAZAS validas
        self.assertIsNotNone(pj.raza)
        self.assertIsNotNone(pj.get_raza())
        self.assertEqual(pj.raza, pj.get_raza())
        self.assertIsInstance(pj.get_raza().value, str)
        self.assertEqual(pj.raza.value, self.RAZAS.get(pj.get_raza()))

        # Se verifica que el nombre exista y sea una cadena.
        self.assertIsNotNone(pj.nombre)
        self.assertIsInstance(pj.nombre, str)

        # Se verifica que ban sea de tipo entero y sea un valor entre 0 y 1
        self.assertIsNotNone(pj.ban)
        self.assertIn(pj.ban, [0, 1])
        self.assertIsInstance(pj.esta_baneado(), bool)
        self.assertTrue(pj.esta_baneado()) if pj.ban == 1 else self.assertFalse(pj.esta_baneado())

        # Se verifica que el estado del personaje sea 'Offline', 'Ban' ó 'Online'
        self.assertIsNotNone(pj.estado)
        self.assertIsNotNone(pj.get_estado())
        self.assertIn(pj.estado, [st.OFFLINE, st.BAN, st.ONLINE])

        # Se verifica que la fecha del fin de penalización exista (y sea de tipo DateTime) si ban es igual a 1 y si no que sea None
        if not pj.esta_baneado():
            self.assertIsNone(pj.get_penalizacion())
        else:
            self.assertIsNotNone(pj.get_penalizacion())
            self.assertIsInstance(pj.get_penalizacion(), datetime.datetime)

        # Se verifica que la fecha de creación del Personaje exista y sea de tipo DateTime
        self.assertIsNotNone(pj.fecha_creacion)
        self.assertIsNotNone(pj.get_creacion())
        self.assertEqual(pj.fecha_creacion, pj.get_creacion())
        self.assertIsInstance(pj.get_creacion(), datetime.datetime)

        # Se verifica que la fecha de inicio de sesión sea None (si no esta Online)
        if cuenta.inicio_sesion_una_vez():
            if pj.inicio_sesion_una_vez():
                if not pj.esta_online():
                    # self.assertIsNotNone(pj.fecha_inicio_sesion, None)
                    # self.assertIsNotNone(pj.get_inicio_sesion(), None)
                    self.assertEqual(pj.fecha_inicio_sesion, pj.get_inicio_sesion())

                # Se verifica que la fecha de último ingreso sea Datetime si existe
                if pj.get_ultimo_ingreso():
                    self.assertEqual(pj.get_ultimo_ingreso(), pj.fecha_ultima_desconexion)
                    self.assertIsInstance(pj.fecha_ultima_desconexion, datetime.datetime)
                
                # Se verifica que la ubicación del Personaje exista y sea una cadena
                self.assertIsNotNone(pj.ubicacion) 
                self.assertEqual(pj.get_ubicacion(), pj.ubicacion)
                self.assertIsInstance(pj.ubicacion.value, str)

                # Se verifica que la fecha de creación siempre es menor que la fecha de último ingreso 
                if pj.get_ultimo_ingreso() is not None: # Puede que sea la primera vez que ingresa y no se haya desconectado nunca.
                    self.assertLess(pj.get_creacion(), pj.fecha_ultima_desconexion)


    # @unittest.SkipTest
    def test_crear_personaje(self):
        '''
        Acción
        ------
        Se instancian 3 Personajes aportando sus valores (fake_data es Falso). 
        El primer Personaje inicializará todos las propiedades.
        El segundo Personaje inicializará algunas propiedades.
        El tercero Personaje creará un Personaje sin proporcionar ningún valor.

        Funcionamiento esperado:
        -------
        Todas las instancias deben ser creadas exitosamente con sus correspondientes valores proporcionados y deben ser de tipo Personaje.
        '''
        NOW = datetime.datetime.now()
        DT_INICIO_SESION = self.fake.date_time_between_dates(datetime.datetime(2024, 1, 2), NOW)
        DT_ULTIMA_SESION = self.fake.date_time_between_dates(datetime.datetime(2024, 1, 2), DT_INICIO_SESION)
        pj_1 = p.Personaje(fake_data=False, cuenta=None, agregar_objeto=None,
                id_personaje = 'ID_PJ_1',
                id_cuenta = 'ID_CUENTA_PJ_1',
                reset = 1000,
                nivel = 400,
                raza = ch.DARK_LORD,
                nombre = 'Matias_Alvarez',
                ban = 0,
                estado = st.ONLINE,
                fecha_fin_penalizacion = None,
                fecha_creacion = datetime.datetime(2024, 1, 2),
                fecha_inicio_sesion = DT_INICIO_SESION,
                fecha_ultima_desconexion = DT_ULTIMA_SESION,
                ubicacion = m.DEVIAS_3
        )

        pj_2 = p.Personaje(fake_data=False, cuenta=None, agregar_objeto=None,
                id_personaje = 'ID_PJ_2',
                id_cuenta = 'ID_CUENTA_PJ_2',
                reset = 1,
                nivel = 1,
                raza = ch.FAIRY_ELF,
                nombre = 'Matias_Alvarez',
                fecha_inicio_sesion=None,
                fecha_ultima_desconexion=None
        )

        pj_3 = p.Personaje(fake_data=False,
                          cuenta=None, 
                          agregar_objeto=None,
                          fecha_inicio_sesion=None, 
                          fecha_ultima_desconexion=None
        )

        # Se verifica Personaje 1
        self.assertIsInstance(pj_1, p.Personaje)
        self.assertEqual(pj_1.id_personaje, 'ID_PJ_1')
        self.assertEqual(pj_1.get_id_personaje(), 'ID_PJ_1')
        self.assertEqual(pj_1.id_cuenta, 'ID_CUENTA_PJ_1')
        self.assertEqual(pj_1.get_id_cuenta(), 'ID_CUENTA_PJ_1')
        self.assertEqual(pj_1.reset, 1000)
        self.assertEqual(pj_1.get_reset(), 1000)
        self.assertEqual(pj_1.nivel, 400)
        self.assertEqual(pj_1.get_nivel(), 400)
        self.assertEqual(pj_1.raza, ch.DARK_LORD)
        self.assertEqual(pj_1.get_raza(), ch.DARK_LORD)
        self.assertEqual(pj_1.nombre, 'Matias_Alvarez')
        self.assertEqual(pj_1.get_nombre(), 'Matias_Alvarez')
        self.assertEqual(pj_1.ban, 0)
        self.assertEqual(pj_1.esta_baneado(), False)
        self.assertEqual(pj_1.estado, st.ONLINE)
        self.assertEqual(pj_1.get_estado(), st.ONLINE)
        self.assertEqual(pj_1.esta_online(), True)
        self.assertEqual(pj_1.fecha_fin_penalizacion, None)
        self.assertEqual(pj_1.get_penalizacion(), None)
        self.assertEqual(pj_1.fecha_creacion, datetime.datetime(2024, 1, 2))
        self.assertEqual(pj_1.get_creacion(), datetime.datetime(2024, 1, 2))
        self.assertEqual(pj_1.fecha_inicio_sesion, DT_INICIO_SESION)
        self.assertEqual(pj_1.get_inicio_sesion(), DT_INICIO_SESION)
        self.assertEqual(pj_1.fecha_ultima_desconexion, DT_ULTIMA_SESION)
        self.assertEqual(pj_1.get_ultimo_ingreso(), DT_ULTIMA_SESION)
        self.assertEqual(pj_1.ubicacion, m.DEVIAS_3)
        self.assertEqual(pj_1.get_ubicacion(), m.DEVIAS_3)

        # Se verifica Personaje 2
        self.assertIsInstance(pj_2, p.Personaje)
        self.assertEqual(pj_2.id_personaje, 'ID_PJ_2')
        self.assertEqual(pj_2.get_id_personaje(), 'ID_PJ_2')
        self.assertEqual(pj_2.id_cuenta, 'ID_CUENTA_PJ_2')
        self.assertEqual(pj_2.get_id_cuenta(), 'ID_CUENTA_PJ_2')
        self.assertEqual(pj_2.reset, 1)
        self.assertEqual(pj_2.get_reset(), 1)
        self.assertEqual(pj_2.nivel, 1)
        self.assertEqual(pj_2.get_nivel(), 1)
        self.assertEqual(pj_2.raza, ch.FAIRY_ELF)
        self.assertEqual(pj_2.get_raza(), ch.FAIRY_ELF)
        self.assertEqual(pj_2.nombre, 'Matias_Alvarez')
        self.assertEqual(pj_2.ban, 0)
        self.assertEqual(pj_2.esta_baneado(), False)
        self.assertEqual(pj_2.estado, st.OFFLINE)
        self.assertEqual(pj_2.get_estado(), st.OFFLINE)
        self.assertEqual(pj_2.esta_online(), False)
        self.assertEqual(pj_2.fecha_fin_penalizacion, None)
        self.assertEqual(pj_2.get_penalizacion(), None)
        # self.assertEqual(pj_2.fecha_creacion, None)
        # self.assertEqual(pj_2.get_creacion(), None)
        self.assertIsNotNone(pj_2.fecha_creacion)
        self.assertIsNotNone(pj_2.get_creacion())
        self.assertEqual(pj_2.fecha_creacion, pj_2.get_creacion())
        self.assertEqual(pj_2.fecha_inicio_sesion, None)
        self.assertEqual(pj_2.get_inicio_sesion(),None)
        self.assertEqual(pj_2.fecha_ultima_desconexion, None)
        self.assertEqual(pj_2.get_ultimo_ingreso(), None)
        self.assertEqual(pj_2.ubicacion, None)

        # Se verifica Personaje 3
        self.assertIsInstance(pj_3, p.Personaje)
        self.assertEqual(pj_3.id_personaje, None)
        self.assertEqual(pj_3.id_cuenta, None)# 'CUENTA_TEST')
        self.assertEqual(pj_3.reset, 0)
        self.assertEqual(pj_3.nivel, 1)
        self.assertEqual(pj_3.raza, None)
        self.assertEqual(pj_3.nombre, None)
        self.assertEqual(pj_3.ban, 0)
        self.assertEqual(pj_3.estado, st.OFFLINE)
        self.assertEqual(pj_3.fecha_fin_penalizacion, None)
        # self.assertEqual(pj_3.fecha_creacion, None)
        self.assertIsNotNone(pj_3.fecha_creacion)
        self.assertIsNotNone(pj_3.get_creacion())
        self.assertEqual(pj_3.fecha_creacion, pj_3.get_creacion())
        self.assertEqual(pj_3.fecha_inicio_sesion, None)
        self.assertEqual(pj_3.fecha_ultima_desconexion, None)
        self.assertEqual(pj_3.ubicacion, None)


    # @unittest.SkipTest
    def test_crear_personaje_data_fake(self):
        '''
        Acción
        ------
        Se crean 100 instancias de Personaje. 
        Se crea una instancia de Personaje con datos aleatorios y datos pasado por parámetro
         
        Parámetros
        ------
        Se pasará fake_data=True y agregar_objeto=None (se agregar)

        Funcionamiento esperado:
        -------
        Creación exitosa de cada instancia con sus correspondiente tipos de datos y posibles valores.
        '''
        for _ in range(0, 100):
            cta = c.Cuenta(id_cuenta=str(uuid4()), fake_data=True) #False)
            pj = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto=None)
            self.assertEqual(cta.get_personaje(1), None)
            self.assertTrue(cta.add_pj(pj))
            self.__verificar_atributos_personaje__(pj=pj, cuenta=cta, agregar_objeto=None)
            del pj, cta

        id_cuenta = str(uuid4())
        id_pj = str(uuid4())
        pj = p.Personaje(fake_data=True, 
                         cuenta=c.Cuenta(id_cuenta=id_cuenta, fake_data=True), #False), 
                         id_personaje=id_pj, nombre='Test_47BK')
        self.assertEqual(pj.get_id_personaje(), id_pj)
        self.assertEqual(pj.get_id_cuenta(), id_cuenta)
        self.assertEqual(pj.get_nombre(), 'Test_47BK')
        self.assertIsInstance(pj.get_reset(), int)
        self.assertIsInstance(pj.get_nivel(), int)
        self.assertIsInstance(pj.get_raza().value, str)
        self.assertIsInstance(pj.ban, int)
        self.assertIsInstance(pj.get_estado().value, str)
        if pj.ban==0:
            self.assertIsNone(pj.get_penalizacion())
            self.assertFalse(pj.esta_baneado())
        else:
            self.assertIsNotNone(pj.get_penalizacion())
            self.assertTrue(pj.esta_baneado())

        self.assertIsInstance(pj.get_ubicacion().value, str)
        self.assertIsInstance(pj.get_creacion(), datetime.datetime)

        # Se verifica las fechas de inicio y desconexión (tener en cuenta que puede no haber iniciado sesión o si es su primera vez jugando no haberse desconectado nunca)
        self.assertIsNotNone(pj.get_inicio_sesion()) if pj.inicio_sesion_una_vez() else self.assertIsNone(pj.get_inicio_sesion())
        self.assertIsInstance(pj.get_ultimo_ingreso(), datetime.datetime) if pj.get_ultimo_ingreso() is not None else self.assertIsNone(pj.get_ultimo_ingreso())


    # @unittest.SkipTest
    def test_crear_personaje_data_fake_para_cuenta_especificada_agregando_a_cuenta_con_slot_disponible(self):
        '''
        Acción
        ------
        Se crean 10 Cuentas. 
        Se crean 20 instancias de Personaje. 

        Cada Cuenta almacenará 2 Personajes.
        Un slot de la cuenta almacena el id del Personaje y el otro slot almacena un objeto Personaje
         
        Parámetros
        ------
        Se pasarán instancias de Cuentas creadas con datos aleatorios.
        Se pasará el parámetro agregar_objeto='obj' (Asigna Personaje en slot)  para 10 Cuentas. (Primer Caso)
        Se pasará el parámetro agregar_objeto='id' (Asigna ID en slot) para 10 Cuentas. (Segundo Caso)

        Funcionamiento esperado:
        -------
        Creación existosa de todos los Personajes (5) siendo estos asociados a la cuenta y almacenados (Objeto Personaje) en un SLOT LIBRE de la misma. (Primer Caso)
        Creación existosa de todos los Personajes (5) siendo estos asociados a la cuenta y almacenados (el ID del Personaje) en un SLOT LIBRE de la misma. (Segundo Caso)
        '''
        for _ in range(0, 10):
            cta = c.Cuenta(fake_data=True)
            ## Primer Caso
            pj_para_caso_1 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='obj', ban=0)
            # Se verifica el atributo del Personaje
            self.__verificar_atributos_personaje__(pj=pj_para_caso_1, cuenta=cta, agregar_objeto='obj')
            # Se verifica que se almacenó correctamente el Personaje en el slot indicado
            self.assertIsNotNone(cta.get_personaje(1))

            # ## Segundo Caso
            pj_para_caso_2 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', ban=0)
            # Se verifica el atributo del Personaje
            self.__verificar_atributos_personaje__(pj=pj_para_caso_2, cuenta=cta, agregar_objeto='id')
            # Se verifica que se almacenó correctamente el Personaje en el slot indicado
            self.assertIsNotNone(cta.get_personaje(2))

            del cta


    # @unittest.SkipTest
    def test_crear_personaje_data_fake_para_cuenta_especificada_agregando_a_cuenta_sin_slot_disponibles(self):
        '''
        Acción
        ------
        Se crean 2 instancia de Personaje.
        La primera Cuenta tendrá UN SOLO slot disponible, se asignará un Personaje a la misma y luego se le asignará otro.
        La segunda Cuenta no tendra slot disponibles.
        
        Parámetros
        ------
        Se pasará el parámetro agregar_objeto como True.

        Funcionamiento esperado:
        -------
        Debe lanzarse una excepción de tipo ValueError cada vez que se detecte que no hay slot disponibles.
        '''
        NOW = datetime.datetime.now()
        DT_CREACION = self.fake.date_time_between_dates(datetime_start=datetime.datetime(2024, 6, 12), datetime_end=NOW)
        DT_ULTIMO_INGRESO = self.fake.date_time_between_dates(datetime_start=DT_CREACION, datetime_end=NOW)

        cta_no_full_slot_pj = c.Cuenta(
            fake_data=False,
            id_cuenta = '7668a7a4-8a9a-41e6-a9b3-134a50d21475',
            usuario = 'MATIAS-ALVAREZ-DE_1',
            contraseña = 'MATIAS-ALVAREZ-DE_1',
            estado = st.OFFLINE,
            ban = 0,
            personajes = {'personaje_1' : 'c716b952-4321-45a0-a07c-b901ade817df',
                        'personaje_2' : '5ac101bb-d220-4359-952d-29b53457ccf1',
                        'personaje_3' : 'bb32e283-7a3b-4965-a754-582d1b0c9ea2',
                        'personaje_4' : '6ba3c338-78c4-48f0-b90d-61f3d5cbfbf6',
                        'personaje_5' : None
            },
            fecha_creacion = DT_CREACION,
            fecha_inicio_sesion = None,
            fecha_ultima_desconexion = DT_ULTIMO_INGRESO,
            usando_personaje = False,
            ultimo_personaje_creado = 4,
        )

        cta_full_slot_pj = c.Cuenta(
            fake_data=False,
            id_cuenta = '6478a7a4-8a9a-41e6-a9b3-134a50d21012',
            usuario = 'MATIAS-ALVAREZ-DE_2',
            contraseña = 'MATIAS-ALVAREZ-DE_2',
            estado = st.OFFLINE,
            personajes = {'personaje_1' : 'c716b952-4321-45a0-a07c-b901ade817df',
                        'personaje_2' : '5ac101bb-d220-4359-952d-29b53457ccf1',
                        'personaje_3' : 'bb32e283-7a3b-4965-a754-582d1b0c9ea2',
                        'personaje_4' : '6ba3c338-78c4-48f0-b90d-61f3d5cbfbf6',
                        'personaje_5' : '72613cb5-14c4-4b14-894a-bada63b550a6'
            },
            fecha_creacion = DT_CREACION,
            fecha_inicio_sesion = None,
            fecha_ultima_desconexion = DT_ULTIMO_INGRESO,
            usando_personaje = False,
            ultimo_personaje_creado = 5
        )

        # Se asigna un Personaje a una Cuenta sin SLOT disponibles
        with self.assertRaises(AddCharacterError):
            p.Personaje(fake_data=True, cuenta=cta_full_slot_pj, agregar_objeto='id')
            
        # Se asigna un Personaje a una Cuenta con un único SLOT disponible
        p.Personaje(fake_data=True, cuenta=cta_no_full_slot_pj, agregar_objeto='id')

        # Se asigna nuevamente un nuevo Personaje a la misma Cuenta que ahora NO CUENTA con SLOTs disponibles
        with self.assertRaises(AddCharacterError):
            p.Personaje(fake_data=True, cuenta=cta_no_full_slot_pj, agregar_objeto='id')
        

    # @unittest.SkipTest
    def test__set_reset__(self):
        '''
        Acción
        ------
        Se crean distintas instancias de Personaje con distintos niveles y se establece distintos reset.
        
        Parámetros
        -----
        En algunos casos se pasará el parámetro force=True para establecer cualquier número de Reset sin tener el nivel necesario.
        
        Funcionamiento esperado:
        -------
        Correcto establecimiento del reset indicado.
        Requerimientos
            + Si el parámetro force es True puede establecerse cualquier reset.
            + Si el parámetro force es True y el nivel del Personaje no es mayor o igual a 400 al hacer reset el Personaje debe conservar su nivel.
            + Si reset es un valor negativo debe aplicarse el valor absoluto.
            + Si reset no es entero debe retornar False.
        '''
        def __verificar_estado__(pj:p.Personaje, reset_correcto, nivel_correcto):
            self.assertEqual(pj.get_reset(), reset_correcto)
            self.assertEqual(pj.get_nivel(), nivel_correcto)

        pj_1 = p.Personaje(fake_data=False, reset=123, nivel=400)
        pj_2 = p.Personaje(fake_data=False, reset=47, nivel=255)
        pj_3 = p.Personaje(fake_data=False, reset=0, nivel=2400)
        pj_4 = p.Personaje(fake_data=False, reset=0, nivel=400)

        # Reset pj_1 con parámetro force=False
        current_reset = pj_1.get_reset() # 123
        new_reset = current_reset + 1 #124
        self.assertTrue(pj_1.__set_reset__(force=False, reset=new_reset))
        __verificar_estado__(pj=pj_1, reset_correcto=new_reset, nivel_correcto=1)

        # Reset pj_2 con parámetro force=True
        current_reset = pj_2.get_reset() # 47
        new_reset = current_reset + 1 # 48
        self.assertTrue(pj_2.__set_reset__(force=True, reset=new_reset))
        # Al no tener el nivel necesario se mantiene su nivel
        __verificar_estado__(pj=pj_2, reset_correcto=new_reset, nivel_correcto=255)


        # Reset pj_3 con parámetro force=False y con nivel establecido fuera del rango natural del juego
        # Al tener el nivel necesario se vuelve a 1 su nivel
        current_reset = pj_3.get_reset() # 0
        new_reset = 47 
        self.assertTrue(pj_3.__set_reset__(force=False, reset=new_reset))
        __verificar_estado__(pj=pj_3, reset_correcto=new_reset, nivel_correcto=1)

        # Se verifica que no se puede resetear a un Personaje si no se pasa un reset entero
        self.assertFalse(pj_4.__set_reset__(force=False, reset=None))
        __verificar_estado__(pj=pj_4, reset_correcto=0, nivel_correcto=400)

        self.assertFalse(pj_4.__set_reset__(force=False, reset='1'))
        __verificar_estado__(pj=pj_4, reset_correcto=0, nivel_correcto=400)

        self.assertFalse(pj_4.__set_reset__(force=False, reset=c.Cuenta(fake_data=False)))
        __verificar_estado__(pj=pj_4, reset_correcto=0, nivel_correcto=400)

        # Se verifica que se puede recetear un Personaje al pasarse un reset negativo (aplicandose el valor absoluto del mismo)
        current_reset = pj_4.get_reset() # 0
        new_reset = -1
        self.assertTrue(pj_4.__set_reset__(force=False, reset=new_reset))
        __verificar_estado__(pj=pj_4, reset_correcto=abs(new_reset), nivel_correcto=1)


    # @unittest.SkipTest
    def test_reset_pj(self):
        '''
        Acción
        ------
        Se crea una instancia de Personaje con nivel 400 y se resetea.
        
        Funcionamiento esperado:
        -------
        Correcto aumento de reset (en uno) y establecimiento de nivel en 1.
        '''
        current_reset = 0
        current_nivel = 400
        pj = p.Personaje(fake_data=False, reset=current_reset, nivel=current_nivel)

        # Se resetea correctamente el Personaje
        self.assertTrue(pj.reset_pj())
        current_nivel = 1
        self.assertEqual(pj.get_reset(), current_reset + 1)
        self.assertEqual(pj.get_nivel(), current_nivel)

        current_reset += 1

        # Se verifica que no se pueda hacer reset ya que el Personaje tiene nivel 1
        self.assertFalse(pj.reset_pj())
        self.assertEqual(pj.get_reset(), current_reset)
        self.assertEqual(pj.get_nivel(), 1)


    # @unittest.SkipTest
    def test__set_nivel__(self):
        '''
        Acción
        ------
        Se crean distintas instancias de Personaje y se estableceran distintos valores de niveles.
        
        Parámetros
        -----
        En algunos casos se pasará el parámetro force=True para establecer cualquier nivel.
        
        Funcionamiento esperado:
        -------
        Correcto establecimiento del nivel indicado.
        Requerimientos
            + Si el parámetro force es True puede establecerse cualquier nivel, caso contrario debe tener el rango [1;400].
            + Si nivel es un valor negativo debe aplicarse el valor absoluto del mismo.
            + Si el nivel no es entero debe retornar False.
        '''
        current_nivel = 1
        new_nivel = current_nivel + 1
        pj_1 = p.Personaje(fake_data=False, reset=123, nivel=current_nivel)

        # Se aumenta un nivel (parámetro force=False)
        self.assertTrue(pj_1.__set_nivel__(new_nivel, force=False))
        self.assertEqual(pj_1.nivel, new_nivel)

        # Se establece nivel 400 (parámetro force=False)
        current_nivel = 2
        new_nivel = 400
        self.assertTrue(pj_1.__set_nivel__(new_nivel, force=False))
        self.assertEqual(pj_1.get_nivel(), new_nivel)

        # Se verifica que no puedo establecer nivel=1000 con parámetro force=False
        current_nivel = 400
        new_nivel = 1000
        self.assertFalse(pj_1.__set_nivel__(new_nivel, force=False))
        self.assertEqual(pj_1.get_nivel(), current_nivel) 

        # Se establece nivel 1000 con parámetro force=True
        current_nivel = 400
        new_nivel = 1000
        self.assertTrue(pj_1.__set_nivel__(new_nivel, force=True))
        self.assertEqual(pj_1.get_nivel(), new_nivel) 

    # @unittest.SkipTest
    def test_up_nivel(self):
        '''
        Acción
        ------
        Se instancia un personaje y se le sube 401 niveles.

        Funcionamiento esperado:
        -------
        Correcto aumento de nivel hasta bloquearse en el nivel 400
        '''
        current_nivel = 1
        pj = p.Personaje(fake_data=False, nivel=current_nivel)
        for _ in range(0, 399):
            self.assertTrue(pj.up_nivel())
            current_nivel += 1
            self.assertEqual(pj.get_nivel(), current_nivel)

        # Se verifica que se tiene nivel 400
        self.assertEqual(pj.get_nivel(), 400)

        # Se intenta subir un nivel mas pero no se permite
        self.assertFalse(pj.up_nivel())
        self.assertEqual(pj.get_nivel(), 400)


    def test_clonar(self):
        '''
        Acción
        ------
        Se crea un Personaje y se crea un clon de la misma.

        Funcionamiento Esperado
        ------
        Correcta creación del clon con el estado interno del Personaje creado.
        Debe ser distintos objetos (distintas referencias).
        '''  
        pj = p.Personaje(fake_data=True)
        pj_clon = pj.clonar()

        self.assertEqual(pj.id_personaje, pj_clon.id_personaje)      
        self.assertEqual(pj.id_cuenta, pj_clon.id_cuenta)      
        self.assertEqual(pj.reset, pj_clon.reset)      
        self.assertEqual(pj.nivel, pj_clon.nivel)      
        self.assertEqual(pj.raza, pj_clon.raza)      
        self.assertEqual(pj.nombre, pj_clon.nombre)      
        self.assertEqual(pj.ban, pj_clon.ban)      
        self.assertEqual(pj.fecha_fin_penalizacion, pj_clon.fecha_fin_penalizacion)      
        self.assertEqual(pj.estado, pj_clon.estado)      
        self.assertEqual(pj.fecha_creacion, pj_clon.fecha_creacion)      
        self.assertEqual(pj.fecha_inicio_sesion, pj_clon.fecha_inicio_sesion)      
        self.assertEqual(pj.fecha_ultima_desconexion, pj_clon.fecha_ultima_desconexion)      
        self.assertEqual(pj.ubicacion , pj_clon.ubicacion)     

        # Se verifica que no tienen la misma referencia
        self.assertNotEqual(pj, pj_clon)
        # Por ende se puede modificar y que los dos tengan distintos valores
        pj_clon.nombre = 'Matias_Alvarez_Data_Engineer'
        self.assertNotEqual(pj.get_nombre(), pj_clon.get_nombre())     


if __name__ == '__main__':
    print(f'[Iniciando TEST para Personaje]')
    print(f'Recuerde: Pueden aparecer leyendas de tipo "ERROR ::: ..." pero pueden ser parte de los casos que se esperan que fallen')
    print(f'Lo importante es que pasen los TEST sin fallas (Ran 9 tests in []s OK)')
    print()
    sleep(1)
    unittest.main()