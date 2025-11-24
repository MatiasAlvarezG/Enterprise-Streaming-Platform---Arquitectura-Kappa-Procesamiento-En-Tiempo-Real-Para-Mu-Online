from sys import path
from time import sleep
from os.path import abspath, join, dirname
import unittest
import datetime
from faker import Faker
from uuid import uuid4
path.insert(0, abspath(join(dirname(__file__), '../../..'))) 
import project_root
from src.GameObjects.Cuenta import *
from src.GameObjects.Personaje import *
from src.GameObjects.Enums import SessionState as st
from src.utils.ErrorTypes import InvalidIdError

class TestCuenta(unittest.TestCase):
    '''Clase de pruebas para la clase Cuenta.'''

    def setUp(self):
        self.fake = Faker()


    def tearDown(self):
        del self.fake


    # @unittest.SkipTest
    def test_crear_cuenta(self):
        '''
        Prueba unitaria para verificar la creación básica de una cuenta.

        Accion:
        -------
        Se crearán 3 Cuentas.
        La primera cuenta inicializará todos las propiedades.
        La segunda cuenta inicializará algunas propiedades.
        La tercera cuenta creará una cuenta sin proporcionar ningun valor.

        Funcionamiento esperado:
        -------
        Creación existosa para cada una de las cuentas con sus correspondientes valores asociados o por defecto.
        '''
        NOW = datetime.datetime.now()
        DT_CREACION = self.fake.date_time_between_dates(datetime_start=datetime.datetime(2024, 6, 12), datetime_end=NOW)
        DT_ULTIMO_INGRESO = self.fake.date_time_between_dates(datetime_start=DT_CREACION, datetime_end=NOW)

        # Cuenta 1 
        cta_1 = Cuenta(
            fake_data=False,
            id_cuenta = 'TEST_ID',
            usuario = 'user1',
            contraseña = 'passw1',
            estado = st.OFFLINE,
            personajes={'personaje_1' : 'TEST_ID_PJ_1',
                        'personaje_2' : 'TEST_ID_PJ_2',
                        'personaje_3' : None,
                        'personaje_4' : None,
                        'personaje_5' : None
            },
            fecha_creacion = DT_CREACION,
            fecha_inicio_sesion = None,
            fecha_ultima_desconexion = DT_ULTIMO_INGRESO,
            usando_personaje = False,
            ban=0
            #slot_ultimo_pj_creado = 2
        )

        # Cuenta 2
        cta_2 =Cuenta(fake_data=False,
            id_cuenta = 'TEST_ID_2',
            usuario = 'user2',
            contraseña = 'passw2', ban=0) 
            # fecha_creacion = DT_CREACION,
            # fecha_inicio_sesion = None,
            # fecha_ultima_desconexion = DT_ULTIMO_INGRESO,)
        
        # Cuenta 3
        cta_3 = Cuenta(fake_data=False, ban=0)

        # Se verifica Cuenta 1
        self.assertEqual(cta_1.get_id_cuenta(), 'TEST_ID')
        self.assertEqual(cta_1.get_usuario(), 'user1')
        self.assertEqual(cta_1.contraseña, 'passw1')
        self.assertEqual(cta_1.get_estado(), st.OFFLINE)
        self.assertEqual(cta_1.get_personaje(1), 'TEST_ID_PJ_1')
        self.assertEqual(cta_1.get_personaje(2), 'TEST_ID_PJ_2')
        self.assertEqual(cta_1.get_personaje(3), None)
        self.assertEqual(cta_1.get_personaje(4), None)
        self.assertEqual(cta_1.get_personaje(5), None)
        self.assertEqual(cta_1.get_creacion(), DT_CREACION)
        self.assertEqual(cta_1.get_inicio_sesion(), None)
        self.assertEqual(cta_1.get_ultimo_ingreso(), DT_ULTIMO_INGRESO)
        self.assertEqual(cta_1.esta_usando_un_personaje(), False)
        self.assertEqual(cta_1.slot_ultimo_pj_creado, 2)
        self.assertEqual(cta_1._cant_personajes, 2)        
        self.assertEqual(len(cta_1.get_list_personaje()), 2)

        # Se verifica Cuenta 2
        self.assertEqual(cta_2.get_id_cuenta(), 'TEST_ID_2')
        self.assertEqual(cta_2.get_usuario(), 'user2')
        self.assertEqual(cta_2.contraseña, 'passw2')
        self.assertEqual(cta_2.get_estado(), st.OFFLINE)
        self.assertEqual(cta_2.get_personaje(1), None)
        self.assertEqual(cta_2.get_personaje(2), None)
        self.assertEqual(cta_2.get_personaje(3), None)
        self.assertEqual(cta_2.get_personaje(4), None)
        self.assertEqual(cta_2.get_personaje(5), None)
        self.assertIsNotNone(cta_2.get_creacion())
        self.assertIsInstance(cta_2.get_creacion(), datetime.datetime)
        self.assertEqual(cta_2.get_inicio_sesion(), None) if not cta_2.inicio_sesion_una_vez() else self.assertIsInstance(cta_2.get_inicio_sesion(), datetime.datetime)
        self.assertEqual(cta_2.get_ultimo_ingreso(), None) if not cta_2.get_ultimo_ingreso() else self.assertIsInstance(cta_2.get_ultimo_ingreso(), datetime.datetime)
        self.assertEqual(cta_2.esta_usando_un_personaje(), False)
        self.assertEqual(cta_2.slot_ultimo_pj_creado, -1)
        self.assertEqual(cta_2._cant_personajes, 0)        
        self.assertEqual(len(cta_2.get_list_personaje()), 0)

        # Se verifica Cuenta 3
        self.assertEqual(cta_3.get_id_cuenta(), None)# 'CUENTA_TEST')
        self.assertEqual(cta_3.get_usuario(), None)
        self.assertEqual(cta_3.contraseña, None)
        self.assertEqual(cta_3.get_estado(), st.OFFLINE)
        self.assertEqual(cta_3.get_personaje(1), None)
        self.assertEqual(cta_3.get_personaje(2), None)
        self.assertEqual(cta_3.get_personaje(3), None)
        self.assertEqual(cta_3.get_personaje(4), None)
        self.assertEqual(cta_3.get_personaje(5), None)
        self.assertIsNotNone(cta_3.get_creacion())
        self.assertEqual(cta_3.get_inicio_sesion(), None) if not cta_3.inicio_sesion_una_vez() else self.assertIsInstance(cta_3.get_inicio_sesion(), datetime.datetime)
        self.assertEqual(cta_3.get_ultimo_ingreso(), None) if not cta_3.get_ultimo_ingreso() else self.assertIsInstance(cta_3.get_ultimo_ingreso(), datetime.datetime)
        self.assertEqual(cta_3.esta_usando_un_personaje(), False)
        self.assertEqual(cta_3.slot_ultimo_pj_creado, -1)
        self.assertEqual(cta_3._cant_personajes, 0)        
        self.assertEqual(len(cta_3.get_list_personaje()), 0)

    
    # @unittest.SkipTest
    def test_crear_cuenta_datos_fake(self):
        '''
        Prueba unitaria para verificar la creación de una cuenta con datos falsos.

        Acción
        ------
        Se crean 100 instancias de Cuenta proporcionando el parametro fake_data como True

        Funcionamiento esperado:
        ------ 
        Creación exitosa de cada una de las Cuentas con sus correspondientes valores aleatorios y sin asignar ningún Personaje y fecha de inicio de sesión.
        '''
        for _ in range(0, 100):
            cta = Cuenta(fake_data=True, ban=0)
            # Se verifica que se obtiene una Cuenta
            self.assertIsInstance(cta, Cuenta)
            
            # Se verifica que se cree exitosamente el id de la cuenta y la misma sea una cadena
            self.assertIsNotNone(cta.id_cuenta)
            self.assertIsNotNone(cta.get_id_cuenta())
            self.assertEqual(cta.id_cuenta, cta.get_id_cuenta())
            self.assertIsInstance(cta.id_cuenta, str)

            # Se verifica que se cree exitosamente un usuario, la misma sea una cadena y se encuentre en minúscula
            self.assertIsNotNone(cta.usuario)
            self.assertIsInstance(cta.usuario, str)
            self.assertEqual(cta.usuario, cta.usuario.lower())

            # Se verifica que se cree exitosamente una contraseña y la misma sea una cadena
            self.assertIsNotNone(cta.contraseña)
            self.assertIsInstance(cta.contraseña, str)

            # Se verifica que se cree exitosamente un estado de sesión Offline
            self.assertIsNotNone(cta.estado)
            self.assertIsNotNone(cta.get_estado())
            self.assertEqual(cta.estado, st.OFFLINE)
            self.assertEqual(cta.estado, cta.get_estado())

            # Toda cuenta recién creada NUNCA creará Personajes.
            self.assertIsNone(cta.get_personaje(1))
            self.assertIsNone(cta.get_personaje(2))
            self.assertIsNone(cta.get_personaje(3))
            self.assertIsNone(cta.get_personaje(4))
            self.assertIsNone(cta.get_personaje(5))

            # Se verifica que la fecha de creacion de cuenta se cree exitosamente y la misma sea de tipo DateTime
            self.assertIsNotNone(cta.fecha_creacion)
            self.assertIsNotNone(cta.get_creacion())
            self.assertEqual(cta.fecha_creacion, cta.get_creacion())
            self.assertIsInstance(cta.fecha_creacion, datetime.datetime)

            # Se verifica que la fecha de inicio de sesión ACTUAL de la cuenta sea None (toda Cuenta recién creada no puede estar Online)
            self.assertIsNone(cta.fecha_inicio_sesion) if not cta.inicio_sesion_una_vez() else self.assertIsInstance(cta.get_inicio_sesion(), datetime.datetime)

            # Se verifica que la fecha de creación de cuenta se cree exitosamente y la misma sea de tipo DateTime
            self.assertIsNone(cta.fecha_ultima_desconexion) if not cta.get_ultimo_ingreso() else self.assertIsInstance(cta.get_ultimo_ingreso(), datetime.datetime)
            self.assertEqual(cta.fecha_ultima_desconexion, cta.get_ultimo_ingreso())

            # Se verifica que no se este usando ningún Personaje (ya que no tiene ninguno)
            self.assertIsNotNone(cta.usando_personaje)
            self.assertIsInstance(cta.usando_personaje, bool)
            self.assertEqual(cta.usando_personaje, False)

            # Se verifica que no haya ningún Personaje creado
            self.assertIsInstance(cta.slot_ultimo_pj_creado, int)
            self.assertEqual(cta.slot_ultimo_pj_creado, -1)
            self.assertEqual(len(cta.get_list_personaje()), 0)


    
    # @unittest.SkipTest
    # NOTA: DEBE SOLUCIONARSE LA COHERENCIA DE FECHAS.
    def test_verificar_fechas_ingreso_y_ultima_sesion_fake_data(self):
        '''
        Prueba unitaria para verificar que todas las cuenta creada con el parámetro fake_data=True creen una fecha de creación de cuenta menor que la del ultimo ingreso.

        Accion
        ------
        Se crearán 6 Cuentas con valores aleatorios.

        Funcionamiento esperado:
        ------
        
        '''
        cta_1 = Cuenta(fake_data=True)
        cta_2 = Cuenta(fake_data=True)
        cta_3 = Cuenta(fake_data=True)
        cta_4 = Cuenta(fake_data=True)
        cta_5 = Cuenta(fake_data=True)
        cta_6 = Cuenta(fake_data=True)

        if cta_1.get_ultimo_ingreso() is not None:
            self.assertLess(cta_1.get_creacion(), cta_1.get_ultimo_ingreso())
        if cta_2.get_ultimo_ingreso() is not None:
            self.assertLess(cta_2.get_creacion(), cta_2.get_ultimo_ingreso())
        if cta_3.get_ultimo_ingreso() is not None:
            self.assertLess(cta_3.get_creacion(), cta_3.get_ultimo_ingreso())
        if cta_4.get_ultimo_ingreso() is not None:
            self.assertLess(cta_4.get_creacion(), cta_4.get_ultimo_ingreso())
        if cta_5.get_ultimo_ingreso() is not None:
            self.assertLess(cta_5.get_creacion(), cta_5.get_ultimo_ingreso())
        if cta_6.get_ultimo_ingreso() is not None:
            self.assertLess(cta_6.get_creacion(), cta_6.get_ultimo_ingreso())


    # @unittest.SkipTest
    def test_obtener_slot_ultimo_pj_creado(self):
        '''
        Prueba unitaria para verificar la obtención del último personaje creado.

        Accion
        ------
        Se crean 6 cuentas con distintas cantidades de personajes (de 0 a 5)

        Funcionamiento esperado:
        ------
        Retorno correcto del último Personaje creado en la Cuenta.
        En caso de no poseer algún personaje retorna -1.

        Nota
        ------
        Si la Cuenta solo posee los ID de los Personajes almacenados entonces retorna como último slot el último personaje asignado.
        Si la Cuenta solo psee el objeto Personaje en cada slot entonces retorna según la fecha de creación.
        '''
        # Cuentas con ID de Personajes almacenados.
    
        cta_1 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1')
        cta_2 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = None)
        cta_3 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2', personaje_3 = 'TEST_ID_PJ_3')
        cta_4 = Cuenta(fake_data=True, id_cuenta=str(uuid4), 
                       personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2', personaje_3 = 'TEST_ID_PJ_3', personaje_4 = 'TEST_ID_PJ_4', personaje_5 = 'TEST_ID_PJ_5')
        cta_5 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2')
        cta_6 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2', personaje_3 = 'TEST_ID_PJ_3', personaje_4 = 'TEST_ID_PJ_4')

        self.assertEqual(cta_1.slot_ultimo_pj_creado, 1)
        self.assertEqual(cta_2.slot_ultimo_pj_creado, -1)
        self.assertEqual(cta_3.slot_ultimo_pj_creado, 3)
        self.assertEqual(cta_4.slot_ultimo_pj_creado, 5)
        self.assertEqual(cta_5.slot_ultimo_pj_creado, 2)
        self.assertEqual(cta_6.slot_ultimo_pj_creado, 4)

        # Cuentas con Personajes (objeto) almacenado en cada slot.
        cta_7 = Cuenta(fake_data=True, id_cuenta=str(uuid4))
        cta_7.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))

        cta_8 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = None)

        cta_9 = Cuenta(fake_data=True, id_cuenta=str(uuid4)) 
        cta_9.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_9.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_9.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))

        cta_10 = Cuenta(fake_data=True, id_cuenta=str(uuid4))

        cta_10.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_10.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()+datetime.timedelta(days=7)))
        cta_10.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_10.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_10.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))

        cta_11 = Cuenta(fake_data=True, id_cuenta=str(uuid4))
        cta_11.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()+datetime.timedelta(days=7)))
        cta_11.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))

        cta_12 = Cuenta(fake_data=True, id_cuenta=str(uuid4))
        cta_12.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_12.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_12.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()))
        cta_12.add_pj(Personaje(fake_data=True, fecha_creacion=datetime.datetime.now()+datetime.timedelta(days=7)))

        self.assertEqual(cta_7.slot_ultimo_pj_creado, 1)
        self.assertEqual(cta_8.slot_ultimo_pj_creado, -1)
        self.assertEqual(cta_9.slot_ultimo_pj_creado, 3)
        self.assertEqual(cta_10.slot_ultimo_pj_creado, 2)
        self.assertEqual(cta_11.slot_ultimo_pj_creado, 1)
        self.assertEqual(cta_12.slot_ultimo_pj_creado, 4)


    # @unittest.SkipTest
    def test_esta_usando_personaje(self):
        '''
        Prueba unitaria para verificar si la cuenta está usando un personaje.

        Accion
        ------
        Se crearán 5 Cuentas con distinta cantidad de Personajes y estados de sesión.

        Funcionamiento esperado:
        ------
        Retorna Verdadero cuando la cuenta esta ONLINE y esta utilizando algún Personaje.
        Retorna Falso cuando la cuenta este OFFLINE ó este Online pero no este utilizando algún Personaje.
        '''
        # Dado que es un TEST no importa que varias cuentas tengan un mismo personaje asociado.
        ID_TEST_1 = str(uuid4)
        ID_TEST_2 = str(uuid4)
        cta_1 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = ID_TEST_1, estado=st.ONLINE, usando_personaje = True)
        cta_2 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = ID_TEST_1, estado=st.ONLINE, usando_personaje = False)
        cta_3 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = ID_TEST_1, personaje_3 = ID_TEST_2, estado=st.ONLINE, usando_personaje = False)
        cta_4 = Cuenta(fake_data=True, id_cuenta=str(uuid4), estado=st.ONLINE)

        # Tener en cuenta que usando_personaje nunca sería True si el estado de la sesion es Offline.
        cta_5 = Cuenta(fake_data=True, id_cuenta=str(uuid4), personaje_1 = ID_TEST_1, estado = st.OFFLINE, usando_personaje = True)
        
        self.assertTrue(cta_1.esta_usando_un_personaje())
        self.assertFalse(cta_2.esta_usando_un_personaje())
        self.assertFalse(cta_3.esta_usando_un_personaje())
        self.assertFalse(cta_4.esta_usando_un_personaje())
        self.assertFalse(cta_5.esta_usando_un_personaje())


    # @unittest.SkipTest
    def test_get_slot_personaje_por_id(self):
        '''
        Prueba unitaria para verificar si la cuenta retorna correctamente el slot de un personaje.

        Acción
        ------
        Se crearán cinco Cuentas con 0 o más Personajes.

        Funcionamiento Esperado
        ------
        Se debe retornar correctamente el slot de donde se encuentra cada Personaje o None si no encuentra el ID del Personaje asociado a la Cuenta.
        '''

        cta_1 = Cuenta(fake_data=False, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1')
        cta_2 = Cuenta(fake_data=False, id_cuenta=str(uuid4), personaje_1 = None)
        cta_3 = Cuenta(fake_data=False, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2', personaje_3 = 'TEST_ID_PJ_3')
        cta_4 = Cuenta(fake_data=False, id_cuenta=str(uuid4), personaje_1 = 'TEST_ID_PJ_1', personaje_2 = 'TEST_ID_PJ_2', personaje_3 = 'TEST_ID_PJ_3', personaje_4 = 'TEST_ID_PJ_4', personaje_5 = 'TEST_ID_PJ_5')
        cta_5 = Cuenta(fake_data=True, ban=0)
         #, personaje_1 = Personaje(fake_data=True), personaje_2 = Personaje(fake_data=True), personaje_3 = Personaje(fake_data=True), personaje_4 = Personaje(fake_data=True), personaje_5 = Personaje(fake_data=True))

        # Se verifica Cuenta 1
        self.assertEqual(cta_1.get_slot_personaje_por_id('TEST_ID_PJ_1'), 1)
        self.assertNotEqual(cta_1.get_slot_personaje_por_id('TEST_ID_PJ_1'), 2)

        # Se verifica Cuenta 2
        self.assertEqual(cta_2.get_slot_personaje_por_id('TEST_ID_PJ_1'), None)
        
        # Se verifica Cuenta 3
        self.assertEqual(cta_3.get_slot_personaje_por_id('TEST_ID_PJ_1'), 1)
        self.assertEqual(cta_3.get_slot_personaje_por_id('TEST_ID_PJ_2'), 2)
        self.assertEqual(cta_3.get_slot_personaje_por_id('TEST_ID_PJ_3'), 3)
        self.assertEqual(cta_3.get_slot_personaje_por_id(None), None)

        # Se verifica Cuenta 4
        self.assertEqual(cta_4.get_slot_personaje_por_id('TEST_ID_PJ_4'), 4)
        self.assertEqual(cta_4.get_slot_personaje_por_id('TEST_ID_PJ_5'), 5)

        # Se verifica pasando un Personaje como parámetro
        pj_1 = Personaje(fake_data=True, cuenta=cta_5, agregar_objeto='obj')
        pj_2 = Personaje(fake_data=True, cuenta=cta_5, agregar_objeto='obj')
        pj_3 = Personaje(fake_data=True, cuenta=cta_5, agregar_objeto='obj')
        pj_4 = Personaje(fake_data=True, cuenta=cta_5, agregar_objeto='obj')
        pj_5 = Personaje(fake_data=True, cuenta=cta_5, agregar_objeto='obj')

        self.assertIsInstance(cta_5.get_personaje(1), Personaje)
        self.assertIsInstance(cta_5.get_personaje(2), Personaje)
        self.assertIsInstance(cta_5.get_personaje(3), Personaje)
        self.assertIsInstance(cta_5.get_personaje(4), Personaje)
        self.assertIsInstance(cta_5.get_personaje(5), Personaje)

        self.assertEqual(cta_5.get_slot_personaje_por_id(pj_1), 1)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_1), 2)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_1), 3)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_1), 4)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_1), 5)

        self.assertEqual(cta_5.get_slot_personaje_por_id(pj_2), 2)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_2), 3)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_2), 4)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_2), 5)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_2), 1)

        self.assertEqual(cta_5.get_slot_personaje_por_id(pj_3), 3)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_3), 4)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_3), 5)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_3), 1)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_3), 2)

        self.assertEqual(cta_5.get_slot_personaje_por_id(pj_4), 4)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_4), 1)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_4), 2)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_4), 3)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_4), 5)

        self.assertEqual(cta_5.get_slot_personaje_por_id(pj_5), 5)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_5), 4)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_5), 3)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_5), 2)
        self.assertNotEqual(cta_5.get_slot_personaje_por_id(pj_5), 1)


    # @unittest.SkipTest
    def test_online(self):
        '''
        Acción
        ------
        Se verifica el estado de sesión de una Cuenta.

        Funcionamiento Esperado
        ------
        Retorna True si la cuenta tiene un estado de sesion 'Online', caso contrario debe retornar False.
        '''
        # Se instancia una Cuenta con datos aleaotio y estado de sesión Offline
        cta_1 = Cuenta(fake_data=True, ban=0)

        # Se instancia una Cuenta con estado de sesion Online
        cta_2 = Cuenta(fake_data=False, id_cuenta=str(uuid4), estado=st.ONLINE)

        # Se instancia una Cuenta con datos aleatorios y estado de sesión Online
        cta_3 = Cuenta(fake_data=True, ban=0)
        cta_3.estado = st.ONLINE

        self.assertFalse(cta_1.esta_online())
        # Se cambia el estado de sesion a Online
        cta_1.iniciar_sesion()
        self.assertTrue(cta_1.esta_online())

        self.assertTrue(cta_2.esta_online())
        cta_2.cerrar_sesion()
        self.assertFalse(cta_2.esta_online())

        self.assertTrue(cta_3.esta_online())
        cta_3.cerrar_sesion()
        self.assertFalse(cta_3.esta_online())
        

    # @unittest.SkipTest
    def test_add_pj(self):
        '''
        Acción
        ------
        CASO I:
        Se instancia cuatro Cuenta  y se agregan 5 Personajes.
        La primera Cuenta contendrá datos aleatorios y se agregará el ID del Personaje en cada slot.
        La segunda Cuenta NO contendrá datos aleatorios y se agregará el ID del Personaje en cada slot.
        La tercera Cuenta contedrá datos aleatorio y se agregará el Objeto Personaje en cada slot.
        La cuarta Cuenta NO contedrá datos aleatorio y se agregará el Objeto Personaje en cada slot.

        CASO II:
        Se instancia dos Cuentas y se agregan Personajes a un slot especificado.

        CASO III:
        Se instancia una Cuenta y se agregan tipos de datos incorrectos

        La Cuenta y/o Personaje no tienen bloqueado el acceso.

        Funcionamiento Esperado
        ------
        (CASO I)   Debe agregarse correctamente cada Personaje hasta llegar al máximo de 5. 
                   Debe retornar True en caso de éxito, caso contrario debe retornar False.
        (CASO II)  Debe agregar correctamente los Personaje si el slot esta libre o el slot es un número entre 1 y 5.
                   Debe retornar True en caso de éxito, caso contrario debe retornar False.
        (CASO III) Debe retornar False en todos los casos.
        '''
        # CASO I
        cta_1 = Cuenta(fake_data=True, ban=0)
        cta_2 = Cuenta(fake_data=False, id_cuenta=str(uuid4))
        cta_3 = Cuenta(fake_data=True, ban=0)
        cta_4 = Cuenta(fake_data=False, id_cuenta=str(uuid4), 
                       fecha_creacion=datetime.datetime(2024,4,7, 14, 30, 45, 123456),
                       fecha_inicio_sesion=datetime.datetime(2024,5,7, 14, 30, 45, 123456),
                       fecha_ultima_desconexion=datetime.datetime(2024,5,8, 14, 30, 45, 123456),
                       fecha_fin_penalizacion=None)

        # CASO II
        cta_5 = Cuenta(fake_data=True, ban=0)
        cta_6 = Cuenta(fake_data=False, ban=0, id_cuenta=str(uuid4), 
                       fecha_creacion=datetime.datetime(2024,4,7, 16, 20, 0, 0),
                       fecha_inicio_sesion=datetime.datetime(2024,5,7, 14, 30, 45, 123456),
                       fecha_ultima_desconexion=datetime.datetime(2024,5,7, 15, 30, 45, 123456),
                       fecha_fin_penalizacion=None)

        # CASO III
        cta_7 = Cuenta(fake_data=True, ban=0)

        # Se asigna los Personaje para el CASO I
        for cant in range(0, 10):
            pj = Personaje(fake_data=True, ban=0)

            # Se agregaron 5 Personajes en cada Cuenta, no se pueden agregar más
            if cant > 4:
                self.assertFalse(cta_1.add_pj(pj.get_id_personaje()))
                self.assertIsNone(cta_1.get_slot_personaje_por_id(pj.get_id_personaje()))
                self.assertFalse(cta_1.get_personaje(slot=5) == pj.get_id_personaje()) # Cuenta 1 se asignó el ID

                self.assertFalse(cta_2.add_pj(pj.get_id_personaje()))
                self.assertIsNone(cta_2.get_slot_personaje_por_id(pj.get_id_personaje()))
                self.assertFalse(cta_2.get_personaje(slot=5) == pj.get_id_personaje())  # Cuenta 2 se asignó el ID

                self.assertFalse(cta_3.add_pj(pj))
                self.assertIsNone(cta_3.get_slot_personaje_por_id(pj))
                self.assertFalse(cta_3.get_personaje(slot=5,solo_id=True) == pj.get_id_personaje()) # Cuenta 3 se asignó el OBJ Personaje

                self.assertFalse(cta_4.add_pj(pj))
                self.assertIsNone(cta_4.get_slot_personaje_por_id(pj))
                self.assertFalse(cta_4.get_personaje(slot=5,solo_id=True) == pj.get_id_personaje()) # Cuenta 4 se asignó el OBJ Personaje
            # Hay slot para agregar.
            else:
                self.assertTrue(cta_1.add_pj(pj.get_id_personaje()))
                self.assertEqual(cta_1.get_slot_personaje_por_id(pj.get_id_personaje()), cant+1)
                self.assertTrue(cta_1.get_id_cuenta(), pj.get_id_cuenta())

                self.assertTrue(cta_2.add_pj(pj.get_id_personaje()))
                self.assertEqual(cta_2.get_slot_personaje_por_id(pj.get_id_personaje()), cant+1)
                self.assertTrue(cta_2.get_id_cuenta(), pj.get_id_cuenta())

                self.assertTrue(cta_3.add_pj(pj))
                self.assertEqual(cta_3.get_slot_personaje_por_id(pj), cant+1)
                self.assertTrue(cta_3.get_id_cuenta(), pj.get_id_cuenta())

                self.assertTrue(cta_4.add_pj(pj))
                self.assertEqual(cta_4.get_slot_personaje_por_id(pj), cant+1)
                self.assertTrue(cta_4.get_id_cuenta(), pj.get_id_cuenta())

        # Se asigna los Personajes para el caso II
        ## CASO II A
        self.assertTrue(cta_5.add_pj(personaje=Personaje(fake_data=True, ban=0), slot=4))
        self.assertIsNotNone(cta_5.get_personaje(4))
        self.assertIsInstance(cta_5.get_personaje(4), Personaje)
        self.assertIsNone(cta_5.get_personaje(1))
        self.assertIsNone(cta_5.get_personaje(2))
        self.assertIsNone(cta_5.get_personaje(3))
        self.assertIsNone(cta_5.get_personaje(5))

        self.assertTrue(cta_5.add_pj(personaje=Personaje(fake_data=True, ban=0).id_personaje, slot=2))
        self.assertIsNotNone(cta_5.get_personaje(4))
        self.assertIsNotNone(cta_5.get_personaje(2))
        self.assertIsInstance(cta_5.get_personaje(2), str)
        self.assertIsNone(cta_5.get_personaje(1))
        self.assertIsNone(cta_5.get_personaje(3))
        self.assertIsNone(cta_5.get_personaje(5))

        # CASO II B
        for slot in range(5, 0, -1):
            self.assertTrue(cta_6.add_pj(personaje=Personaje(fake_data=True), slot=slot))
            self.assertIsNotNone(cta_6.get_personaje(slot))
        
        # Se asignan personajes en slot no permitidos
        pj = Personaje(fake_data=True)
        self.assertFalse(cta_6.add_pj(personaje=pj, slot=10))
        self.assertFalse(cta_6.add_pj(personaje=pj, slot=False))
        self.assertFalse(cta_6.add_pj(personaje=pj, slot='1'))

            
        # Se asignan objetos distintos a Cadenas y Personajes (Caso III)
        self.assertFalse(cta_7.add_pj(personaje=1))
        self.assertIsNone(cta_7.get_personaje(1))

        self.assertFalse(cta_7.add_pj(personaje=Cuenta(fake_data=True)))
        self.assertIsNone(cta_7.get_personaje(1))

        self.assertFalse(cta_7.add_pj(personaje=4.1))
        self.assertIsNone(cta_7.get_personaje(1))

        ## Versión anterior que lanzaba excepción
        # with self.assertRaises(InvalidIdError):
        #     cta_7.add_pj(personaje='MatiasAlvarez_DE')
        # self.assertIsNone(cta_7.get_personaje(1))

        self.assertFalse(cta_7.add_pj(personaje='MatiasAlvarez_DE'))
        self.assertIsNone(cta_7.get_personaje(1))

    # @unittest.SkipTest
    def test_delete_pj(self):
        '''
        Acción
        ------
        CASO I:
        Se instancia cuatro Cuentas, se agregan 5 Personajes y se eliminan cada uno de ellos.
        La primera Cuenta contendrá datos aleatorios y se agregará el ID del Personaje en cada slot.
        La segunda Cuenta NO contendrá datos aleatorios y se agregará el ID del Personaje en cada slot.
        La tercera Cuenta contedrá datos aleatorio y se agregará el Objeto Personaje en cada slot.
        La cuarta Cuenta NO contedrá datos aleatorio y se agregará el Objeto Personaje en cada slot.

        CASO II:
        Se instancia dos Cuentas mas, y se asignará un Personaje a cada una.
        En una de ellas se eliminará un Personaje que no existe.
        En la otra se elimina un personaje que esta en un tercer slot.

        Funcionamiento Esperado
        ------
        Correcta eliminación de cada Personaje (Id o Personaje) en cada slot
        '''
        cta_1 = Cuenta(fake_data=True, ban=0)
        cta_2 = Cuenta(fake_data=False, id_cuenta=str(uuid4), 
                       fecha_creacion=datetime.datetime(2024,4,7, 14, 30, 45, 123456),
                       fecha_inicio_sesion=datetime.datetime(2024,5,7, 14, 30, 45, 123456),
                       fecha_ultima_desconexion=datetime.datetime(2024,5,8, 14, 30, 45, 123456),
                       fecha_fin_penalizacion=None)
        cta_3 = Cuenta(fake_data=True, ban=0)
        cta_4 = Cuenta(fake_data=False, id_cuenta=str(uuid4), 
                       fecha_creacion=datetime.datetime(2024,4,7, 14, 30, 45, 123456),
                       fecha_inicio_sesion=datetime.datetime(2024,5,7, 14, 30, 45, 123456),
                       fecha_ultima_desconexion=datetime.datetime(2024,5,8, 14, 30, 45, 123456),
                       fecha_fin_penalizacion=None)

        pjs = []
        for _ in range(0, 5):
            pj = Personaje(fake_data=True, ban=0)
            if cta_1.add_pj(pj) and \
                cta_2.add_pj(pj) and \
                cta_3.add_pj(pj) and \
                cta_4.add_pj(pj):
                pjs.append(pj)
            else:
                raise ValueError('ERROR ::: NO SE PUDO CREAR TODOS LOS PERSONAJES NECESARIOS')
            
        for slot_pj in range(len(pjs)):

            pj : Personaje = pjs[slot_pj]
            id = pj.get_id_personaje()
            SLOT = slot_pj+1

            # Se verifica que se elimina el Personaje 
            self.assertTrue(cta_1.delete_pj(id))
            # Se verifica que el slot quedó vacioonaje))
            self.assertIsNone(cta_1.get_slot_personaje_por_id(id))
            # Se verifica que se elimino el Personaje buscando por su ID
            self.assertIsNone(cta_1.get_personaje(SLOT))

            # Se verifica que se elimina el Personaje 
            self.assertTrue(cta_2.delete_pj(id))
            # Se verifica que el slot quedó vacioonaje))
            self.assertIsNone(cta_2.get_personaje(SLOT))
            # Se verifica que se elimino el Personaje buscando por su ID
            self.assertIsNone(cta_2.get_slot_personaje_por_id(id))

            # Se verifica que se elimina el Personaje 
            self.assertTrue(cta_3.delete_pj(pj))
            # Se verifica que el slot quedó vacio
            self.assertIsNone(cta_3.get_personaje(SLOT))
            # Se verifica que se elimino el Personaje buscando por su ID
            self.assertIsNone(cta_3.get_slot_personaje_por_id(pj))

            # Se verifica que se elimina el Personaje 
            self.assertTrue(cta_4.delete_pj(pj))
            # Se verifica que el slot quedó vacio
            self.assertIsNone(cta_4.get_personaje(SLOT))
            # Se verifica que se elimino el Personaje buscando por su ID
            self.assertIsNone(cta_4.get_slot_personaje_por_id(pj))

        # Se elimina un Personaje que no existe en una Cuenta con Personaje
        cta_5 = Cuenta(fake_data=True)

        # Personaje a agregar
        pj_1 = Personaje(fake_data=True)
        cta_5.add_pj(pj_1)

        # Personaje a buscar
        pj_2 = Personaje(fake_data=True)

        self.assertIsNone(cta_5.get_slot_personaje_por_id(pj_2))

        # El Personaje no puede ser eliminado ya que no existe
        self.assertFalse(cta_5.delete_pj(pj_2.get_id_personaje()))
        self.assertFalse(cta_5.delete_pj(pj_2))

        # Se elimina un Personaje que existe en un slot distinto al primero 
        cta_6 = Cuenta(fake_data=True)
        pj_3 = Personaje(fake_data=True)
        
        # Se agrega el Personaje en el slot 3
        self.assertTrue(cta_6.add_pj(personaje=pj_3.id_personaje, slot=3))
        self.assertEqual(cta_6.get_personaje(slot=3, solo_id=True), pj_3.id_personaje)

        # Se elimina el Personaje en el slot 3
        self.assertTrue(cta_6.delete_pj(pj_3))
        # Se verifica que se elimino correctamente
        self.assertIsNone(cta_3.get_personaje(3))
        self.assertIsNone(cta_6.get_slot_personaje_por_id(pj_3.get_id_personaje()))
        
    # @unittest.SkipTest
    def test_clonar(self):
        '''
        Acción
        ------
        Se crea una Cuenta y se crea un clon de la misma.

        Funcionamiento Esperado
        ------
        Correcta creación del clon con el estado interno de la Cuenta creada.
        Debe ser distintos objetos (distintas referencias).
        '''  
        cta = Cuenta(fake_data=True)
        cta_clon = cta.clonar()

        self.assertEqual(cta.id_cuenta, cta_clon.id_cuenta)      
        self.assertEqual(cta.usuario, cta_clon.usuario)      
        self.assertEqual(cta.contraseña, cta_clon.contraseña)      
        self.assertEqual(cta.estado, cta_clon.estado)      
        self.assertEqual(cta.personajes, cta_clon.personajes)      
        self.assertEqual(cta._cant_personajes, cta_clon._cant_personajes)      
        self.assertEqual(cta.usando_personaje, cta_clon.usando_personaje)      
        self.assertEqual(cta.fecha_creacion, cta_clon.fecha_creacion)      
        self.assertEqual(cta.fecha_inicio_sesion, cta_clon.fecha_inicio_sesion)      
        self.assertEqual(cta.fecha_ultima_desconexion, cta_clon.fecha_ultima_desconexion)      
        self.assertEqual(cta.usando_personaje, cta_clon.usando_personaje)      
        self.assertEqual(cta.slot_ultimo_pj_creado, cta_clon.slot_ultimo_pj_creado)      
      
        # Se verifica que no tienen la misma referencia
        self.assertNotEqual(cta, cta_clon)
        # Por ende se puede modificar y que los dos tengan distintos valores
        cta_clon.usuario = 'Matias_Alvarez_Data_Engineer'
        self.assertNotEqual(cta.usuario, cta_clon.usuario)     

if __name__ == '__main__':
    print(f'[Iniciando TEST para Cuenta]')
    print(f'Recuerde: Pueden aparecer leyendas de tipo "ERROR ::: ..." pero pueden ser parte de los casos que se esperan que fallen')
    print(f'Lo importante es que pasen los TEST sin fallas (Ran 10 tests in []s OK)')
    print()
    sleep(1)
    unittest.main()

        