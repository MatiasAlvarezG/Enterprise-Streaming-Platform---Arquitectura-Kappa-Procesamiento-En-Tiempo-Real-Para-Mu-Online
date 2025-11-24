from sys import path
from os.path import abspath, join, dirname
import unittest
from datetime import datetime, timedelta
from time import sleep

path.insert(0, abspath(join(dirname(__file__), '../../..'))) 
import project_root
import src.GameObjects.Cuenta as c
import src.GameObjects.Personaje as p
import src.GameObjects.Driver as d
from src.GameObjects.Enums import SessionState as st, Maps, Character as ch, TABLES as tbl
from src.utils.constants import MAPA_NIVEL, LIST_MAPS
from src.utils.utils import __validar_campo__, obtener_nivel_de_mapas_disponibles
from src.utils.decoradores import priorizar_test
from src.utils.ErrorTypes import *
from src.ServerManager.ServerManager import ServerManager

def nombre_de_test(nombre:str):
    MSG = f'''\n=================================================================================\n{nombre}\n=================================================================================\n'''
    print(MSG)

class TestDriver(unittest.TestCase):
    '''
    Test de verificación para los métodos de la clase Driver.

    Objetivo:
    ---------
    Este test comprueba que todos los métodos de la clase Driver funcionan correctamente,
    incluyendo la creación, actualización y consulta de datos.

    Instrucciones para ejecución:
    ----------------------------
    1. Recomiendo que se ejecute DOS VECES seguidas:
    - La primera ejecución prueba el comportamiento inicial.
    - La segunda confirma que todo sigue funcionando con datos existentes.
    
    2. Ejecuciones adicionales:
    - Funcionará, pero cada vez será más lento porque acumula datos de prueba.
    - Puedes limpiar la base de datos si quieres/necesitas generar muchas pruebas.

    Notas técnicas importantes:
    --------------------------
    El test utiliza una instancia ServerManager(*) como lo haría en producción, lo que implica:

    Para no técnicos:
    - Los datos se mantienen consistentes entre pruebas.
    - Los cambios se reflejan inmediatamente en todo el sistema.
    - El sistema optimiza el uso de memoria automáticamente.

    Para desarrolladores:
    - Patrón Singleton: Los objetos persisten entre llamadas.
    - Acceso O(1): Los objetos se recuperan en tiempo constante.
    - Coherencia en Cache con cambios: Los cambios usando la cadena de identificacion principal (ID) 
                                       actualiza el objeto referenciado a ese ID.
    - Consitencia Fuerte: Todos los objetos reflejan siempre el estado actual de la BD.

    (*) ServerManager:
    Sistema de caché que:
    - Mantiene los objetos usados recientemente en memoria rápida.
    - Libera los objetos menos usado usando una estrategia LRU (Least Recently Used).
    - Garantiza consistencia entre memoria y base de datos.
    El mismo esta definido en src/ServerManager.py.

    Otras notas:
    -----------
    Si desea evitar ciertos test descomente el decorador @unittest.SkipTest.
    No debe comentar ningún decorador priorizar_test (@priorizar_test(numero)) ya que generará que no se ejecute el script.
    El orden establecido permite que se creen las partes necesarias de antemano. 
    Si bien unittest permite "organizar test" de forma alfabetica esta no siempre funciona del todo bien. 
    Los test en si pueden funcionar en cualquier orden (siempre y cuando se haya creado las tablas -test 1-)
    pero muchos de los test resaltan el buen funcionamiento cuando se tienen varios casos de pruebas (muchas Cuentas y Personajes creadas 
    en la generación de datos en cada uno de los test que se van ejecutando previamente).
    
    '''
    def setUp(self):
        ruta = join(abspath(dirname(__file__)), 'db_test/test_integracion_db_y_objetos_matias_alvarez.db')
        
        # Testear sin ServerManager
        # self.conexion = d.Driver(ruta=ruta, gestor_servidor=None)

        # Testear Con ServerManager
        self.conexion = d.Driver(ruta=ruta, gestor_servidor=ServerManager())


    def tearDown(self) -> None:
        self.conexion.desconectar()
        del self.conexion 


    @classmethod
    def suite(cls):
        ''' Crea una suite de pruebas ordenada por prioridad. '''
        tests = []

        for name in dir(cls):
            method = getattr(cls, name)
            if callable(method) and name.startswith('test_'):
                # Se añade el método a la lista con su orden (o un valor por defecto)
                order = getattr(method, 'order', 999)
                tests.append((order, method))

        # Se ordena por el orden que se les asignó
        tests.sort(key=lambda x: x[0])

        # Se crea la suite de pruebas
        suite = unittest.TestSuite()

        for _, method in tests:
            suite.addTest(cls(method.__name__))
        return suite


    ###############################################################################################
    # Métodos Auxiliares                                                                          #
    ###############################################################################################
    def _cantidad_por_estado_de_sesion_(self, tabla, estado, comparador:str='=='):
        '''
        Se retorna la cantidad de registros que existe en una tabla segun un estado de sesión. 
        Puede determinarse si se quiere que sea igual ('==') a un estado o distinto ('!=') a ese estado.
        '''
        if not isinstance(tabla, tbl):
            tabla = tbl.obtener_enum_por_valor(tabla)
        tabla = tabla.value

        if not isinstance(estado, st):
            estado = st.obtener_enum_por_valor(estado)
        estado = estado.value

        if comparador not in ['==', '!=']:
            raise ValueError('ERROR ::: Se espera una condición de igualdad o diferenciación de búsqueda!')

        return self.conexion.cursor.execute(f"SELECT COUNT(*) FROM {tabla} WHERE estado {comparador} '{estado}'").fetchone()[0]


    def cantidad_de_cuentas_persistidas(self):
        # Se obtiene la cantidad de cuentas de la base de datos (que no fueron eliminadas)
        # return self.conexion.cursor.execute(f"SELECT COUNT(*) FROM tbl_cuenta WHERE estado != '{st.DELETE.value}'").fetchone()[0]
        return self._cantidad_por_estado_de_sesion_(tabla=tbl.TBL_CUENTA, estado=st.DELETE, comparador='!=')
    

    def crear_cuentas_si_es_necesario(self, cantidad_cuentas=None,
                                      MINIMA_CANTIDAD_NECESARIA=3, CREAR=5,
                                      ESTADO=st.OFFLINE, SOLO_CUENTA_ONLINE=False) -> int:
        '''
        Se crean Cuentas con dos Personajes si hay menos que el minimo especificado en MINIMA_CANTIDAD_NECESARIA.
        En caso que se pase un estado = Online solo el primer Personaje estará Online.
        SOLO_CUENTA_ONLINE se utiliza cuando se quiere tener solo la Cuenta Online pero todos sus PJS Offline.
        Retorna la nueva cantidad de cuentas persistidas en la DB.
        '''
        if cantidad_cuentas is None:
            cantidad_cuentas = self.cantidad_de_cuentas_persistidas()

        if MINIMA_CANTIDAD_NECESARIA is None:
            MINIMA_CANTIDAD_NECESARIA = 3

        if CREAR is None:
            CREAR = 5

        if not isinstance(ESTADO, st):
            ESTADO = st.OFFLINE

        if not isinstance(SOLO_CUENTA_ONLINE, bool):
            SOLO_CUENTA_ONLINE = False

        if SOLO_CUENTA_ONLINE:
            ESTADO = st.OFFLINE

        # Si hay pocas Cuentas
        if cantidad_cuentas < MINIMA_CANTIDAD_NECESARIA: 
            # Se crean Cuentas con dos personajes cada una
            for _ in range(0, CREAR):
                cta = c.Cuenta(fake_data=True, estado=ESTADO if not SOLO_CUENTA_ONLINE else st.ONLINE)
                pj_1 = p.Personaje(fake_data=True, estado=ESTADO, ban=0)
                pj_2 = p.Personaje(fake_data=True, estado=st.OFFLINE, ban=0)
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))
            cantidad_cuentas += 5

        # Se retorna la nueva Cantidad
        return cantidad_cuentas


    def verificar_estado_cuenta_db(self, cuenta:c.Cuenta, CONSULTA_DB:tuple=None, se_esperan_pjs_eliminados=False):
        '''Verifica el estado interno de una Cuenta contra la version de la misma en la base de datos.'''
        if not isinstance(cuenta, c.Cuenta):
            raise TypeError('ERROR ::: No se puede testear el estado de la Cuenta porque la cuenta no es de tipo Cuenta!')
        
        ID_CUENTA = cuenta.get_id_cuenta()

        if CONSULTA_DB is None:
            if not se_esperan_pjs_eliminados:
                CLAUSURA_WHERE = f"WHERE id_cuenta = '{ID_CUENTA}' AND estado != '{st.DELETE.value}'"
            else: 
                CLAUSURA_WHERE = f"WHERE id_cuenta = '{ID_CUENTA}'"
            
            CONSULTA_DB = self.conexion.cursor.execute(f"SELECT * FROM {tbl.TBL_CUENTA.value} {CLAUSURA_WHERE}").fetchone()

        # Se normalizan los valores de las propiedades dle objeto para comprobarse con la de la base de datos
        ESTADO_OBJ = cuenta.get_estado(valor_directo=True)
        CREACION_OBJ = cuenta.get_creacion(to_str=True) 
        ULTIMA_DESCONEXION_OBJ = cuenta.get_ultimo_ingreso(to_str=True) 
        INICIO_SESION_OBJ = cuenta.get_inicio_sesion(to_str=True) 
        PENALIZACION_OBJ = cuenta.get_penalizacion(to_str=True) 

        # Se verifica los valores entre el objeto y la información de la base de datos
        # print(cuenta.get_id_cuenta())
        self.assertEqual(cuenta.get_id_cuenta(), CONSULTA_DB[0])
        self.assertEqual(cuenta.get_usuario(), CONSULTA_DB[1])
        self.assertEqual(cuenta.contraseña, CONSULTA_DB[2])
        self.assertEqual(ESTADO_OBJ, CONSULTA_DB[3])
        self.assertEqual(cuenta.ban, CONSULTA_DB[4])
        self.assertEqual(cuenta.get_personaje(slot=1, solo_id=True), CONSULTA_DB[5])
        self.assertEqual(cuenta.get_personaje(slot=2, solo_id=True), CONSULTA_DB[6])
        self.assertEqual(cuenta.get_personaje(slot=3, solo_id=True), CONSULTA_DB[7])
        self.assertEqual(cuenta.get_personaje(slot=4, solo_id=True), CONSULTA_DB[8])
        self.assertEqual(cuenta.get_personaje(slot=5, solo_id=True), CONSULTA_DB[9])
        self.assertEqual(cuenta.personajes_creados(), CONSULTA_DB[10])
        self.assertEqual(cuenta.usando_personaje, CONSULTA_DB[11])
        self.assertEqual(CREACION_OBJ, CONSULTA_DB[12].split('.')[0]) if CONSULTA_DB[12] is not None else None
        self.assertEqual(INICIO_SESION_OBJ, CONSULTA_DB[13].split('.')[0]) if CONSULTA_DB[13] is not None else None
        self.assertEqual(ULTIMA_DESCONEXION_OBJ, CONSULTA_DB[14].split('.')[0]) if CONSULTA_DB[14] is not None else None
        self.assertEqual(PENALIZACION_OBJ, CONSULTA_DB[15].split('.')[0]) if CONSULTA_DB[15] is not None else None


    def verificar_estado_personaje_en_db(self, pj:p.Personaje, CONSULTA_DB:tuple=None):
        '''Verifica el estado interno de un Personaje contra la version del mismo en la base de datos.'''

        self.assertIsInstance(pj, p.Personaje)

        if CONSULTA_DB is None:
            CONSULTA_DB = self.conexion.cursor.execute(f'''
                                                    SELECT id_personaje, id_cuenta, estado, nombre, raza, nivel,
                                                            reset, ubicacion, ban, fecha_fin_penalizacion,
                                                            fecha_creacion, fecha_inicio_sesion, fecha_ultima_desconexion
                                                    FROM tbl_personaje 
                                                    WHERE id_personaje="{pj.get_id_personaje()}"''').fetchone()
        
        ESTADO_OBJ = pj.get_estado(valor_directo=True) 
        RAZA_OBJ = pj.get_raza(valor_directo=True)
        UBICACION_OBJ = pj.get_ubicacion(valor_directo=True) 
        CREACION_OBJ = pj.get_creacion(to_str=True) 
        ULTIMA_DESCONEXION_OBJ = pj.get_ultimo_ingreso(to_str=True) 
        INICIO_SESION_OBJ = pj.get_inicio_sesion(to_str=True)
        PENALIZACION_OBJ = pj.get_penalizacion(to_str=True) 

        self.assertEqual(pj.get_id_personaje(), CONSULTA_DB[0])
        self.assertEqual(pj.get_id_cuenta(), CONSULTA_DB[1])
        self.assertEqual(ESTADO_OBJ, CONSULTA_DB[2])
        self.assertEqual(pj.get_nombre(), CONSULTA_DB[3])
        self.assertEqual(RAZA_OBJ, CONSULTA_DB[4])
        self.assertEqual(pj.get_nivel(), CONSULTA_DB[5])
        self.assertEqual(pj.get_reset(), CONSULTA_DB[6])
        self.assertEqual(UBICACION_OBJ, CONSULTA_DB[7])
        self.assertEqual(pj.ban, CONSULTA_DB[8])
        self.assertEqual(PENALIZACION_OBJ, CONSULTA_DB[9].split('.')[0]) if CONSULTA_DB[9] is not None else None
        self.assertEqual(CREACION_OBJ, CONSULTA_DB[10].split('.')[0]) if CONSULTA_DB[10] is not None else None
        self.assertEqual(INICIO_SESION_OBJ, CONSULTA_DB[11].split('.')[0]) if CONSULTA_DB[11] is not None else None
        self.assertEqual(ULTIMA_DESCONEXION_OBJ, CONSULTA_DB[12].split('.')[0]) if CONSULTA_DB[12] is not None else None


    def verificar_estado_sesion_personaje(self, PJ:p.Personaje, estado:st):
        self.assertIsInstance(PJ, p.Personaje)
        self.assertEqual(PJ.get_estado(), estado)


    def verificar_que_los_slot_contiene_objeto_personaje(self, cta:c.Cuenta):
        '''Método que asegura que todos los slot de una Cuenta contiene objeto Personaje y en la cantidad especificada.'''
        # Se verfica que en los slot asociados a la Cuenta sean objeto Personaje
        cant_pj_on = cta.personajes_creados()
        for slot in range(1,6):
            # Se obtiene el Personaje del slot especificado
            PJ = cta.get_personaje(slot=slot, solo_id=False)
            slot += 1
            # Si hay PJ
            if PJ is not None:
                cant_pj_on -= 1
                # Debe ser un objeto Personaje
                self.assertIsInstance(PJ, p.Personaje)
            # Se comprueba que no haya más Personaje de los pensados
            if slot == 5 and cant_pj_on != 0:
                self.assertTrue(True, msg=f'ERROR ::: Hay mas pjs de los detectado! [ID: {cta.get_id_cuenta()}]')

    ###############################################################################################
    # TESTS                                                                                       #
    ###############################################################################################

    # NOTA: 
    # 1)
    # Se utiliza el decorador priorizar_test(prioridad) para ordenar el orden de los test. 
    # El mismo esta definido en /src/utils/decoradores.py
    # 2)
    # Si desea saltar algun test puede descomentar el decorador @unittest.SkipTest


    # @unittest.SkipTest
    @priorizar_test(1)
    def test_1_set_crear_tablas_iniciales(self):
        '''
        Acción
        ------
        Se crean las tablas iniciales tbl_cuenta y tbl_personaje en la base de datos de prueba.

        Funcionamiento esperado:
        -------
        Correcta creación de las tablas y de los tipos de datos esperados.
        Si alguna de las tablas ya existen no debe haber ningúna nueva creación o cambio en la misma.

        DDL de tbl_cuenta : 
            id_cuenta            TEXT PRIMARY KEY,
            usuario              TEXT UNIQUE,
            contraseña           TEXT,
            estado               TEXT DEFAULT 'Offline',
            ban                  INTEGER DEFAULT 0,
            personaje_1          TEXT UNIQUE,
            personaje_2          TEXT UNIQUE,
            personaje_3          TEXT UNIQUE,
            personaje_4          TEXT UNIQUE,
            personaje_5          TEXT UNIQUE,
            cant_personajes      INTEGER DEFAULT 0,
            usando_personaje     INTEGER DEFAULT 0,
            fecha_creacion       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_inicio_sesion  TIMESTAMP,
            fecha_ultimo_ingreso TIMESTAMP,
            fecha_fin_penalizacion TIMESTAMP

        DDL de tbl_personaje : 
            id_personaje           TEXT PRIMARY KEY,
            id_cuenta              TEXT,
            estado                 TEXT,
            nombre                 TEXT UNIQUE,
            raza                   TEXT,
            nivel                  INTEGER,
            reset                  INTEGER,
            ubicacion              TEXT,
            ban                    INTEGER,
            fecha_fin_penalizacion TIMESTAMP,
            fecha_creacion         TIMESTAMP,
            fecha_inicio_sesion    TIMESTAMP,
            fecha_ultimo_ingreso    TIMESTAMP

        DDL de tbl_guild_info : 
            id_guild               TEXT PRIMARY KEY,
            nombre_guild           TEXT UNIQUE,
            id_master              TEXT UNIQUE

        DDL de tbl_guild_members :
            id_guild           TEXT PRIMARY KEY,
            id_miembro         TEXT
        '''
        nombre_de_test('TEST set_crear_tablas_iniciales')
        #   Se crean las tablas iniciales
        self.conexion.set_crear_tablas_iniciales()
        #   No se crean las tablas iniciales porque ya fueron creadas
        self.conexion.set_crear_tablas_iniciales()


    # @unittest.SkipTest
    @priorizar_test(2)
    def test_2_verificar_existencia_tabla(self):
        '''
        Acción
        ------
        Comprueba si una tabla existe en la base de datos.

        Funcionamiento esperado:
        -------
        Correcto valor booleano sobre la existencia de la tabla pasada en la base de datos.
        '''
        nombre_de_test('Test: verificar_existencia_tabla')
        self.assertTrue(self.conexion.verificar_existencia_tabla('tbl_cuenta'))
        self.assertTrue(self.conexion.verificar_existencia_tabla('tbl_personaje'))
        self.assertTrue(self.conexion.verificar_existencia_tabla(tbl.TBL_CUENTA))
        self.assertTrue(self.conexion.verificar_existencia_tabla(tbl.TBL_PERSONAJE))
        self.assertFalse(self.conexion.verificar_existencia_tabla('matias_alvarez'))
        self.assertFalse(self.conexion.verificar_existencia_tabla('matias_alvarez_DE'))


    # @unittest.SkipTest
    @priorizar_test(3)
    def test_3_set_cuenta(self):
        '''
        Acción
        ------
        Persistir una Cuenta en la base de datos.

        Funcionamiento esperado:
        -------
        Almacenamiento correcto de la Cuenta en la tabla 'tbl_cuenta'.
        Requerimientos:
            + No se almacenarán aquellas Cuentas que su ID no siga el patrón UUID4.
            + Aquellas Cuentas que tengan en sus slot de personajes objetos de tipo Personaje solo debe almacenarse el ID (personaje) del mismo.

        Nota
        -----
        Cuando se intenta persistir una Cuenta con otro tipo de dato debe lanzar una excepción de tipo ValueEror.
        Cuando se intenta persistir una Cuenta con un ID inválido debe lanzar una excepción de tipo InvalidObjectError.
        '''
        nombre_de_test('Test: set_cuenta')
        # Caso I - Se crean 10 Cuentas (sin Personajes)
        for _ in range(0, 10):
            cta : c.Cuenta = c.Cuenta(fake_data=True)
            self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        
            resultado = self.conexion.cursor.execute(f"SELECT * FROM tbl_cuenta WHERE id_cuenta = '{cta.get_id_cuenta()}'").fetchone()
            self.assertIsNotNone(resultado)
            id_cuenta = resultado[0]
            self.assertEqual(cta.get_id_cuenta(), id_cuenta)

        #Caso II - Se llama al método sin pasar una Cuenta
        with self.assertRaises(TypeError): #(TypeError):
            self.conexion.set_cuenta(cuenta=None)
            self.conexion.set_cuenta(cuenta=1)
            self.conexion.set_cuenta(cuenta='1')
            self.conexion.set_cuenta(cuenta=1.24)
            self.conexion.set_cuenta(cuenta=('08116e2e-c393-4c40-9c77-52b702e3fccc', 'matias_alvarez', 'data_engineer', 
                                    'Offline', None, None, None, None, None, 
                                    '2024-01-01 04:20:00', None, '2024-01-01 23:59:59'))

        # Caso III - Cuenta con ID invalido
        cta_1 = c.Cuenta(id_cuenta='CUENTA_TEST')
        cta_2 = c.Cuenta(id_cuenta='Este_ID_No_es_UUID4')
        with self.assertRaises(InvalidIdError): 
            self.conexion.set_cuenta(cuenta=cta_1)
            self.conexion.set_cuenta(cuenta=cta_2)

        # Caso IV - Se agrega una Cuenta con Personajes asociados
        # Cuenta que tiene ID de Personajes en 2 slots y un objeto Personaje en el tercer slot
        cta_3 = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)
        p.Personaje(fake_data=True, cuenta=cta_3, agregar_objeto='id')
        p.Personaje(fake_data=True, cuenta=cta_3, agregar_objeto='id')
        p.Personaje(fake_data=True, cuenta=cta_3, agregar_objeto='obj')
        self.assertIsInstance(cta_3.get_personaje(1), str)
        self.assertIsInstance(cta_3.get_personaje(2), str)
        self.assertIsInstance(cta_3.get_personaje(3), p.Personaje)

        self.conexion.set_cuenta(cuenta=cta_3)
        resultado = self.conexion.cursor.execute(f"SELECT personaje_1, personaje_2, personaje_3 FROM tbl_cuenta WHERE id_cuenta = '{cta_3.get_id_cuenta()}'").fetchone()
        self.assertEqual(resultado[0], cta_3.get_personaje(1))
        self.assertEqual(resultado[1], cta_3.get_personaje(2))
        # Se verifica que en la base de datos se almacene el ID del Personaje
        self.assertEqual(resultado[2], cta_3.get_personaje(3).get_id_personaje())

        # Se elimina de la base de datos la cta_3 ya que no se agregaron los Personajes (tbl_personaje), generando incoherencia para futuros tests
        self.conexion.cursor.execute(f"DELETE FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = '{cta_3.get_id_cuenta()}'")
        self.conexion.commit()


    # @unittest.SkipTest
    @priorizar_test(4)
    def test_4_set_personaje(self):
        '''
        Acción
        ------
        Persistir un Personaje en la base de datos.

        Funcionamiento esperado:
        -------
        Almacenamiento correcto del Personaje en la tabla 'tbl_personaje'
        Requerimientos:
            + No se almacenarán aquellos Personajes con Cuentas que no estan persistidas en la base de datos.
            + No se almacenarán aquellos Personajes que no no siga el patrón UUID4.

        Nota
        -----
        Cuando se intenta persistir un Personaje con otro tipo de dato debe lanzar una excepción de tipo ValueEror.
        Cuando se intenta persistir un Personaje con un ID inválido debe lanzar una excepción de tipo InvalidObjectError.
        '''
        nombre_de_test('Test: set_personaje')
        # Se crea una Cuenta con valores aleatorios y se persiste en la base de datos
        cta = c.Cuenta(fake_data=True, ban=0)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))

        # Se crea un Personaje que esta asociada la cuenta cta (id_cuenta de Personaje y Cuenta es el mismo) 
        pj_1 = p.Personaje(fake_data=True, ban=0, cuenta=cta, agregar_objeto=None)

        ## NOTA
        # El OBJETO Cuenta no contiene el Personaje ya que no se asignó con el parámetro agregar_objeto
        # Si se va a seguir trabajando con el objeto Cuenta lo correcto es utilizar alguno de las dos opciones.
        self.assertIsNone(cta.get_personaje(1)) # El objeto Cuenta no contiene en el slot 1 el Personaje creado

        # Caso contrario puede utilizarse el método add_pj de la clase Cuenta para asignar el Personaje al objeto.
        self.assertTrue(cta.add_pj(personaje=pj_1, slot=1)) # Si se quisiera asociar el ID se pasaría pj_1.get_id_personaje()
        self.assertIsNotNone(cta.get_personaje(1))
        self.assertIsInstance(cta.get_personaje(1), p.Personaje)
        self.assertEqual(cta.get_personaje(slot=1, solo_id=True), pj_1.get_id_personaje())

        # Se persiste la información en la base de datos.
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))

        self.assertIsNotNone(cta.get_personaje(1))
        self.assertIsNone(cta.get_personaje(2))
        self.assertIsNone(cta.get_personaje(3))
        self.assertIsNone(cta.get_personaje(4))
        self.assertIsNone(cta.get_personaje(5))

        # Caso II se prueban los casos en los que el método debe fallar

        cta = c.Cuenta(fake_data=False, id_cuenta='a494e7f5-eacc-4f0a-a9bd-259066cac74e')
            
        ## Versión despreciada, ahora en caso de error simplemente retorna False e informa en log
        # with self.assertRaises(ObjectNotCreatedError): 
        #     # Personaje asociado a una Cuenta que no esta persistida en la base de datos
        #     self.conexion.set_personaje(personaje=p.Personaje(fake_data=True,
        #                                 agregar_objeto='id', 
        #                                 cuenta=cta),
        #                cuenta=cta)
            
        self.assertFalse(self.conexion.set_personaje(
            personaje=p.Personaje(fake_data=True,
                                    agregar_objeto='id', 
                                    cuenta=cta),
            cuenta=cta))

        # Cuenta sin ID
        cta = c.Cuenta(fake_data=False)
        self.assertFalse(self.conexion.set_personaje(personaje=p.Personaje(fake_data=True,
                                                            agregar_objeto='id', 
                                                            cuenta=cta),
                                                     cuenta=cta))
            
        # Personaje asociado a un id inválido
        with self.assertRaises(InvalidIdError): 
            cta = c.Cuenta(id_cuenta='Matias_Alvarez_data_engineer')
            self.conexion.set_personaje(personaje=p.Personaje(fake_data=True, cuenta=cta))

        # Personaje con id de personaje que no es UUID4
        with self.assertRaises(AddCharacterError): 
            pj = p.Personaje(id_personaje='Matias_Alvarez_DE', 
                                cuenta=cta, agregar_objeto='id')
            self.conexion.set_personaje(personaje=pj, cuenta=cta)

        # Caso III
        cta_2 = c.Cuenta(fake_data=True, ban=0)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_2))

        # Se intenta almacenar 10 Personajes a la misma Cuenta
        # Debe almacenar solo 5 como máximo
        for num in range(0,10):
            pj = p.Personaje(fake_data=True) 

            if num >= 5:
                # Se intenta agregar el pj en cuenta sin slot disponibles
                self.assertFalse(cta_2.add_pj(personaje=pj))
                self.assertEqual(pj.get_id_cuenta(), None)

            else:
                self.assertTrue(cta_2.add_pj(personaje=pj))
                self.assertTrue(self.conexion.set_personaje(personaje=pj, cuenta=cta_2))
                self.assertIsNotNone(cta_2.get_personaje(slot=num+1))
    

    # @unittest.SkipTest
    @priorizar_test(5)
    def test_5_set_nivel(self):
        '''
        Acción
        ------
        Establece un nivel especificado a un Personaje en cuestión en la base de datos.

        Funcionamiento esperado:
        -------
        Persistencia correcta del nuevo nivel asignado al Personaje en cuestión.
        Requerimientos:
            + El Personaje no podrá superar el nivel 400 y ser inferior o igual al nivel 0.
            +  Si el parámetro force es Verdadero entonces puede aplicarse un nivel en el rango [0;2147483647]
            +  Si se intenta poner un nivel negativo el mismo debe aplicarse el valor absoluto.
            + Pasar un objeto que no sea un Personaje genera un InvalidObjectError
        '''
        def consultar_nivel_en_db(id_personaje):
            return self.conexion.cursor.execute(f'SELECT nivel FROM tbl_personaje WHERE id_personaje="{id_personaje}"').fetchone()[0]
        
        nombre_de_test('Test: set_nivel')
        cta = c.Cuenta(fake_data=True)

        # Se crea un PJ, 
        pj = p.Personaje(fake_data=True, nivel=1, ban=0, estado=st.ONLINE, fecha_fin_penalizacion=None, id_cuenta=cta.get_id_cuenta())
        
        # Se agrega el Personaje (tener en cuenta que como se agrega el ID del Personaje al
        #  slot se agrega el id_cuenta de la cuanta asociada al momento de crear el Personaje)
        self.assertTrue(cta.add_pj(pj.get_id_personaje()))

        # Se persiste la Cuenta en la base de datos
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        # Se persiste el Personaje en la base de datos 
        self.assertTrue(self.conexion.set_personaje(personaje=pj, cuenta=cta))

        nivel_actual = pj.get_nivel() 
        new_lvl = nivel_actual + 1 # 2

        # Se aumenta un nivel al Personaje de forma legal
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=False)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(new_lvl, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje haya sido actualizado correctamente
        self.assertEqual(pj.get_nivel(), new_lvl)

        nivel_actual = pj.get_nivel() # 2

        # Se intenta setear un nivel fuera de rango (>400) con el parámetro force en Falso
        self.assertFalse(self.conexion.set_nivel(personaje=pj, nivel=401, force=False)) 
        # Se verifica que NO SE actualizo en la base de datos
        self.assertEqual(nivel_actual, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje siga teniendo el MISMO nivel
        self.assertEqual(pj.get_nivel(), nivel_actual)

        # Se intenta setear un nivel fuera de rango (<= 0) con el parámetro force en Falso
        # (A) -FORCE=FALSE- nivel: 0
        self.assertFalse(self.conexion.set_nivel(personaje=pj, nivel=0, force=False)) 
        # Se verifica que NO SE actualizo en la base de datos
        self.assertEqual(nivel_actual, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje siga teniendo el MISMO nivel
        self.assertEqual(pj.get_nivel(), nivel_actual)

        # (B) -FORCE=FALSE- nivel: -10
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=-10, force=False)) 
        self.assertEqual(pj.get_nivel(), consultar_nivel_en_db(pj.get_id_personaje()))
        self.assertEqual(pj.get_nivel(), 10)

        # Se fuerza al Personaje a cualquier nivel
        # (A) -FORCE=TRUE- nivel: 1000 , nivel esperado: 1000
        new_lvl = 1000
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=True)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(new_lvl, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje haya sido actualizado correctamente
        self.assertEqual(pj.get_nivel(), new_lvl)
        nivel_actual = pj.get_nivel()

        # (B) -FORCE=TRUE- nivel: -1000 , nivel esperado: 1000
        new_lvl = -1000
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=True)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(pj.get_nivel(), consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje haya sido actualizado correctamente
        self.assertEqual(pj.get_nivel(), abs(new_lvl))

        # (C) -FORCE=TRUE- nivel: 0, nivel esperado: 0
        new_lvl = 0
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=True)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(new_lvl, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje haya sido actualizado correctamente
        self.assertEqual(pj.get_nivel(), new_lvl)

        # (D) -FORCE=TRUE- nivel 4747, nivel esperado: 4747
        nivel_actual = pj.get_nivel() # 0
        new_lvl = 4747
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=True)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(new_lvl, consultar_nivel_en_db(pj.get_id_personaje()))
        self.assertEqual(pj.get_nivel(), new_lvl) # se verifica que tiene el nivel nuevo

        nivel_actual = pj.get_nivel() # 4747
        new_lvl = 47
        self.assertTrue(self.conexion.set_nivel(personaje=pj, nivel=new_lvl, force=False)) 
        # Se verifica que se actualizo correctamente en la base de datos
        self.assertEqual(new_lvl, consultar_nivel_en_db(pj.get_id_personaje()))
        # Se verifica que el objeto Personaje no haya sido actualizado
        self.assertNotEqual(pj.get_nivel(), nivel_actual)
        self.assertEqual(pj.get_nivel(), new_lvl)

        # Se intentar setear un nivel a una cuenta
        # ObjectNotFoundError se debe a que al intentar obtener el Personaje del ServerManager no logra encontrarlo.
        with self.assertRaises(ObjectNotFoundError):
            self.conexion.set_nivel(personaje=cta, nivel=10, force=False) 


    # @unittest.SkipTest
    @priorizar_test(6)
    def test_6_set_ban(self):
        '''
        Acción
        ------
        Establece el bloqueo de un Personaje en la base de datos.

        Funcionamiento esperado:
        -------
        Cambio de estado de sesión del Personaje a 'Ban'.
        Cambio del valor del campo ban a 1
        Asignación de una fecha de penalización.
        Si el Personaje estaba Online debe cambiarse su fecha de última sesión al tiempo en que se bloqueo su Personaje.

        Si no se pasa el parámetro tiempo entonces este debe calcularse de forma aleatoria.
        '''
        # Verifica el estado del Personaje de acuerdo a lo indicado
        def verificar_estado_ban(pj:p.Personaje, fecha_penalizacion:datetime):
            self.assertEqual(pj.get_estado(), st.BAN)
            self.assertEqual(pj.esta_baneado(), 1)
            if isinstance(pj.get_penalizacion(), datetime):
                self.assertEqual(pj.get_penalizacion().strftime("%Y-%m-%d %H:%M:%S"), fecha_penalizacion)
            else:
                self.assertEqual(pj.get_penalizacion(), fecha_penalizacion)

            # Se verifica que la base de datos se haya actualizado correctamente
            consulta = self.conexion.cursor.execute(f'SELECT estado, ban, fecha_fin_penalizacion, fecha_ultima_desconexion FROM tbl_personaje WHERE id_personaje="{pj.id_personaje}"').fetchone()
            ESTADO, BAN, FECHA_P = consulta[0], consulta[1], consulta[2]

            if FECHA_P is not None:
                FECHA_P = FECHA_P.split('.')[0]

            self.assertEqual('Ban', ESTADO)
            self.assertEqual(1, BAN) 
            self.assertEqual(fecha_penalizacion, FECHA_P)  

        nombre_de_test('Test: set_ban')

        FECHA_PEN = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Se crean las Cuentas
        cta_1 = c.Cuenta(fake_data=True, ban=0)
        cta_2 = c.Cuenta(fake_data=True, ban=0)
        cta_3 = c.Cuenta(fake_data=True, ban=0)
        cta_4 = c.Cuenta(fake_data=True, ban=0)


        # Se crean los Personajes y se asigna el PJ al slot 1 de cada cuenta
        pj_1 = p.Personaje(fake_data=True, cuenta=cta_1, agregar_objeto='id', ban=0)
        pj_2 = p.Personaje(fake_data=True, cuenta=cta_2, agregar_objeto='id', ban=0)
        pj_3 = p.Personaje(fake_data=True, cuenta=cta_3, agregar_objeto='id', ban=0)
        # El pj de la cuenta 4 contendrá BAN
        pj_4 = p.Personaje(fake_data=True, cuenta=cta_4, agregar_objeto='id', ban=1, estado=st.BAN, fecha_fin_penalizacion=FECHA_PEN)

        # Se persisten las cuentas
        self.conexion.set_cuenta(cuenta=cta_1)
        self.conexion.set_cuenta(cuenta=cta_2)
        self.conexion.set_cuenta(cuenta=cta_3)
        self.conexion.set_cuenta(cuenta=cta_4)

        # Se persisten los Personajes en la base de datos
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta_1)) 
        self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta_2)) 
        self.assertTrue(self.conexion.set_personaje(personaje=pj_3, cuenta=cta_3)) 
        self.assertTrue(self.conexion.set_personaje(personaje=pj_4, cuenta=cta_4)) 

        # Se aplica los ban 
        self.assertTrue(self.conexion.set_ban(personaje=pj_1, tiempo=FECHA_PEN))  
        self.assertTrue(self.conexion.set_ban(personaje=pj_2, tiempo=FECHA_PEN)) 

        # Al no pasarse tiempo de penalización se calcula desde la fecha actual hasta un año
        self.assertTrue(self.conexion.set_ban(personaje=pj_3, tiempo=None))  

        # Ya contiene BAN, retorna False
        self.assertFalse(self.conexion.set_ban(personaje=pj_4, tiempo=FECHA_PEN)) 

        # Se verifica Personaje 1 en la base de datos 
        verificar_estado_ban(pj=pj_1, fecha_penalizacion=FECHA_PEN)

        # Se verifica Personaje 2 en la base de datos 
        verificar_estado_ban(pj=pj_2, fecha_penalizacion=FECHA_PEN)

        # Se verifica que Personaje 3 en la base de datos 
        FECHA_PEN_PJ3 = pj_3.get_penalizacion().strftime("%Y-%m-%d %H:%M:%S")
        verificar_estado_ban(pj=pj_3, fecha_penalizacion=FECHA_PEN_PJ3)

        #Se verifica Personaje 4 en la base de datos y en el objeto
        verificar_estado_ban(pj=pj_4, fecha_penalizacion=FECHA_PEN)

        # Casos en los que no se puede aplicar ban
        # No se pasa un Personaje
        with self.assertRaises(ObjectNotFoundError): 
            self.conexion.set_ban(personaje=None, tiempo=FECHA_PEN)  
            self.conexion.set_ban(personaje=c.Cuenta(), tiempo=FECHA_PEN)  

        #id_cuenta erroneo
        with self.assertRaises(InvalidIdError):
            self.conexion.set_ban(personaje=p.Personaje(id_cuenta='CUENTA_TEST'), tiempo=FECHA_PEN)  


    # @unittest.SkipTest
    @priorizar_test(7)
    def test_7_set_unban(self):
        '''
        Acción
        ------
        Establece el desbloqueo de un Personaje en la base de datos.

        Funcionamiento esperado:
        -------
        Cambio de estado de sesión del Personaje a 'Offline'.
        Cambio de valor del cambio ban a 0.
        Asignación de la fecha de penalización a None.

        Requerimiento
            + Debe poder desbanear un Personaje con su ID de Personaje y utilizando su objeto Personaje.
            + En caso que se utilice una instancia ServerManager al utilizar un ID de un Personaje en vez de un objeto Personaje
               para desbloquear el mismo el objeto real es modificado sin ser necesario pasar su referencia.
              En caso que no se utilice un ServerManager la base de datos será actualizada pero el objeto no, esto se debe a que
               el objeto debe volver a crearse (usando los valores de la base de datos) y al modificarse se modifica otro objeto
               en vez del objeto original.

               Por ejemplo: 
               cta = c.Cuenta(fake_data=True); pj = p.Personaje(...)
               <...> # ...agregaciones y cargas a las db necesarias...
               id = pj.get_id_personaje() # Se obtiene el id
               # Se desbloquea usando el ID en vez del objeto
               Driver.set_unban(id) # Si no hay servidor (Driver.se_habilito_servidor() is False)
                                    # al realizar pj.esta_baneado() retornará True pero si consulto en DB será False.

                                    # Si hay servidor (Driver.se_habilito_servidor() is True)
                                    # al realizar pj.esta_baneado() retornará False en objeto y db.
        Nota
        -----
        Tener en cuenta que utilizar el ID del Personaje es un poco mas lento que utilizar el objeto del Personaje en cuestion, dada la naturaleza del método upt_table().
        
        '''
        def verificar_desban(pj : p.Personaje):
            self.assertEqual(pj.get_estado(), st.OFFLINE)
            self.assertEqual(pj.get_penalizacion(), None)
            self.assertEqual(pj.esta_baneado(), False)

        def verificar_estado_base_de_datos(pj : p.Personaje|str):
            id = pj.id_personaje if isinstance(pj, p.Personaje) else pj
            consulta = self.conexion.cursor.execute(f'SELECT estado, ban, fecha_fin_penalizacion, fecha_ultima_desconexion FROM tbl_personaje WHERE id_personaje="{id}"').fetchone()
            ESTADO, BAN, FECHA_P = consulta[0], consulta[1], consulta[2]
            self.assertEqual('Offline', ESTADO)
            self.assertEqual(0, BAN) 
            self.assertEqual(None, FECHA_P)  

        nombre_de_test('Test: set_unban')

        cta = c.Cuenta(fake_data=True, ban=0)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))

        FECHA_BAN = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pj_1 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', estado=st.BAN, ban=1, fecha_fin_penalizacion=FECHA_BAN)
        pj_2 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', estado=st.BAN, ban=1, fecha_fin_penalizacion=FECHA_BAN)
        pj_3 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='obj',estado=st.BAN, ban=1, fecha_fin_penalizacion=FECHA_BAN)

        
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_3, cuenta=cta))

        # Se desbloquea un Personaje usando el objeto Personaje
        self.assertTrue(self.conexion.set_unban(personaje=pj_1, force=False))
        verificar_desban(pj_1)
        verificar_estado_base_de_datos(pj_1)
        
        # Se desbloquea un Personaje usando su ID de Personaje
        id_pj2 = pj_2.get_id_personaje()
        self.assertTrue(self.conexion.set_unban(personaje=id_pj2, force=False))

        # El objeto es modificado si se paso un ServerManager
        if self.conexion.se_habilito_servidor():
            # Aunque se haya pasado un ID se modifica el objeto. 
            # Esto es gracias al ServerManager que recupera el objeto original y lo modifica
            verificar_desban(pj_2)
        else: # Caso contrario el objeto no es conseguido ya que se vuelve a obtener el objeto con otra referencia
            pass
        verificar_estado_base_de_datos(pj_2)

        # Se desbloque el PJ 3 de manera forzada
        self.assertTrue(self.conexion.set_unban(personaje=pj_3, force=True))
        verificar_desban(pj_3)
        verificar_estado_base_de_datos(pj_3)


    # @unittest.SkipTest
    @priorizar_test(8)
    def test_8_set_reset(self):
        '''        
        Acción
        ------
        Establece una cantidad de reset establecida a un Personaje en la base de datos.

        Funcionamiento esperado:
        -------
        Persistencia exitosa del nuevo valor establecido en el Personaje en cuestión.

        Requerimientos:
            + Si reset es negativo entonces se toma el valor absoluto del mismo.
            + Si reset no es entero entonces se devuelve False.
            + Si el parámetro force es True y el nivel del Personaje no es mayor o igual a 400 al hacer reset el Personaje CONSERVA su nivel.
        '''
        def __verificar_estado_pj__(pj:p.Personaje, nivel_esperado, reset_esperado):
            self.assertEqual(pj.get_nivel(), nivel_esperado)
            self.assertEqual(pj.get_reset(), reset_esperado)


        def __verificar_estado_db__(pj:p.Personaje, nivel_esperado, reset_esperado):
            consulta = self.conexion.cursor.execute(f'SELECT nivel, reset FROM tbl_personaje WHERE id_personaje="{pj.get_id_personaje()}"').fetchone()
            NIVEL, RESET = consulta[0], consulta[1]
            self.assertEqual(nivel_esperado, NIVEL)
            self.assertEqual(reset_esperado, RESET)


        nombre_de_test('Test: set_reset')

        cta = c.Cuenta(fake_data=True, ban=0)
        pj = p.Personaje(fake_data=True, cuenta=cta, 
                         agregar_objeto='obj', reset=1, nivel=400, estado=st.OFFLINE, ban=0)

        # Se persite la información en la DB
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj, cuenta=cta))

        # Se asignan las expectativas para el Personaje 
        current_reset = pj.get_reset() # 1
        new_reset = current_reset + 1 # 2

        obj_expected_nivel = 1
        obj_expected_reset = new_reset # 2
        db_expected_reset = new_reset # 2
        db_expected_nivel = 1

        # Se resetea el Jugador 1 con force=False
        self.assertTrue(self.conexion.set_reset(personaje=pj, reset=new_reset, force=False))
        __verificar_estado_pj__(pj=pj, nivel_esperado=obj_expected_nivel, reset_esperado=obj_expected_reset)
        __verificar_estado_db__(pj=pj, nivel_esperado=db_expected_nivel, reset_esperado=db_expected_reset)

        # Se verifica con force=False que no se pueda resetear de nuevo el jugador ya que tiene nivel 1 
        current_reset = pj.reset # 2

        obj_expected_nivel = 1
        obj_expected_reset = new_reset # 2
        db_expected_reset = new_reset # 2
        db_expected_nivel = 1

        self.assertFalse(self.conexion.set_reset(personaje=pj, reset=new_reset, force=False))
        __verificar_estado_pj__(pj=pj, nivel_esperado=obj_expected_nivel, reset_esperado=obj_expected_reset)
        __verificar_estado_db__(pj=pj, nivel_esperado=db_expected_nivel, reset_esperado=db_expected_reset)

        # Se resetea el PJ usando force=True 
        current_reset = pj.get_reset() # 2
        current_nivel = pj.get_nivel() # 1
        new_reset = 47 

        obj_expected_nivel = current_nivel # 1
        obj_expected_reset = new_reset # 47
        db_expected_reset = new_reset # 47
        db_expected_nivel = current_nivel # 1

        self.assertTrue(self.conexion.set_reset(personaje=pj, reset=new_reset, force=True))
        __verificar_estado_pj__(pj=pj, nivel_esperado=obj_expected_nivel, reset_esperado=obj_expected_reset)
        __verificar_estado_db__(pj=pj, nivel_esperado=db_expected_nivel, reset_esperado=db_expected_reset)

        # Se verifica que al usar force=True y nivel < 400 se mantenga el nivel del PJ
        pj.nivel = 47
        new_reset = 24

        obj_expected_nivel = 47
        obj_expected_reset = new_reset # 24
        db_expected_reset = new_reset # 24
        db_expected_nivel = 47

        self.assertTrue(self.conexion.set_reset(personaje=pj, reset=new_reset, force=True))
        __verificar_estado_pj__(pj=pj, nivel_esperado=obj_expected_nivel, reset_esperado=obj_expected_reset)
        __verificar_estado_db__(pj=pj, nivel_esperado=db_expected_nivel, reset_esperado=db_expected_reset)

        # Se verifica que se aplica valor absoluto a los reset negativos
        pj.nivel = 400
        pj.reset = 47
        new_reset = -48

        obj_expected_nivel = 1
        obj_expected_reset = abs(new_reset) # 48
        db_expected_reset = abs(new_reset) # 48
        db_expected_nivel = 1

        self.assertTrue(self.conexion.set_reset(personaje=pj, reset=new_reset, force=False))
        __verificar_estado_pj__(pj=pj, nivel_esperado=obj_expected_nivel, reset_esperado=obj_expected_reset)
        __verificar_estado_db__(pj=pj, nivel_esperado=db_expected_nivel, reset_esperado=db_expected_reset)

        # Se verifica que se puede hacer reset al pasar el ID del Personaje
        current_reset = pj.get_reset() # 48
        current_nivel = pj.get_nivel() # 1
        new_reset = 4747

        # Se utiliza el id_personaje
        id_pj = pj.get_id_personaje()
        self.assertTrue(self.conexion.set_reset(personaje=id_pj, reset=new_reset, force=True))
        ## Se verifica el estado
        # Si hay instancia ServerManager se actualiza el objeto y DB, caso contrario, solo DB
        __verificar_estado_pj__(pj=pj, nivel_esperado=1, reset_esperado=new_reset) \
            if self.conexion.se_habilito_servidor() \
            else __verificar_estado_pj__(pj=pj, nivel_esperado=1, reset_esperado=48)

        # Se verifica DB    
        __verificar_estado_db__(pj=pj, nivel_esperado=1, reset_esperado=new_reset)


        # Se verifica que no se puede pasar un reset que no sea entero
        self.assertFalse(self.conexion.set_reset(personaje=pj, reset='47', force=True)) 
        self.assertFalse(self.conexion.set_reset(personaje=pj, reset=None, force=True)) 

        # Se verifica que no se puede hacer reset si el parámetro personaje no es de tipo Personaje o un ID 
        # ObjectNotFoundError es lanzado ya que no se encuentra el objeto en ServerManager
        with self.assertRaises(ObjectNotFoundError):
            self.assertFalse(self.conexion.set_reset(personaje=c.Cuenta(fake_data=False), reset=123, force=True)) 


    # @unittest.SkipTest
    @priorizar_test(9)
    def test_9_set_ubicacion(self):
        '''
        Acción
        ------
        Establece/actualiza la ubicación (mapa) de un Personaje en la base de datos

        Funcionamiento esperado:
        -------
        Persistencia exitosa del nuevo valor establecido en el Personaje en cuestión.

        Requerimientos:
            + Si el parámetro force=True puede moverse a cualquier mapa.
            + Si el parámetro force=False entonces debe cumplir con el nivel necesario para moverse al mapa propuesto.
        
        Nota:
            + A excepción de aquellos jugadores que tienen un nivel mayor o igual a 200 los demas jugadores no pueden viajar a los mapas
               con un nivel inferior, es decir, aquellos jugadores que tienen un nivel 70 no pueden viajar a Lorencia o a Noria, esto es para simplificar
               el desarrollo del método.
        '''

        def __verificar_estado_pj__(pj:p.Personaje, mapa_esperado):
            self.assertEqual(pj.get_ubicacion(), mapa_esperado)

        def __verificar_estado_db__(pj, mapa_esperado):
            MAPA_DB = self.conexion.cursor.execute(f'SELECT ubicacion FROM tbl_personaje WHERE id_personaje="{pj.id_personaje}"').fetchone()[0]
            self.assertEqual(mapa_esperado.value, MAPA_DB)

        nombre_de_test('Test: set_ubicacion')
        cta = c.Cuenta(fake_data=True, ban=0)

        pj_1 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', ban=0, estado=st.OFFLINE, ubicacion=Maps.LORENCIA)
        pj_2 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', ban=0, estado=st.OFFLINE, ubicacion=Maps.LORENCIA)
        pj_3 = p.Personaje(fake_data=True, cuenta=cta, agregar_objeto='id', ban=0, estado=st.OFFLINE, ubicacion=Maps.LORENCIA)
        
        # Se persite en la base de datos
        self.conexion.set_cuenta(cuenta=cta)
        self.conexion.set_personaje(personaje=pj_1, cuenta=cta)
        self.conexion.set_personaje(personaje=pj_2, cuenta=cta)
        self.conexion.set_personaje(personaje=pj_3, cuenta=cta)

        # Se verifica que se puede cambiar por nombre de mapa
        # Se mueve el Personaje a todos los mapas del juego. 
        for mapa in LIST_MAPS: # LIST_MAPS es una lista que contiene todos los mapas del juego. Esta definido en src/utils/constants.py
            self.assertTrue(self.conexion.set_ubicacion(personaje=pj_1, mapa=mapa, force=True)) 
            __verificar_estado_db__(pj=pj_1, mapa_esperado=mapa)
            __verificar_estado_pj__(pj=pj_1, mapa_esperado=mapa)

        # Se verifica que se pueda utilizar el ID del Personaje y moverse a todos los mapas del juego (force=True)
            id_pj2 = pj_2.get_id_personaje()
            self.assertTrue(self.conexion.set_ubicacion(personaje=id_pj2, mapa=mapa, force=True)) 

            ## El objeto es modificado si Driver tiene una instancia ServerManager como _servidor, caso contrario no se modifica
            __verificar_estado_pj__(pj=pj_2, mapa_esperado=mapa) \
                if self.conexion.se_habilito_servidor() \
                else __verificar_estado_pj__(pj=pj_2, mapa_esperado=pj_2.get_ubicacion())
            
            # La DB siempre se modifica sin importar si se inicializó ServerManager
            __verificar_estado_db__(pj=pj_2, mapa_esperado=mapa)


        # Se verifica que SE puede viajar a los mapas SI se tiene el nivel acorde (force=False)
            try:
                if MAPA_NIVEL[obtener_nivel_de_mapas_disponibles(pj_3.get_nivel())].index(mapa):
                    self.assertTrue(self.conexion.set_ubicacion(personaje=pj_3, mapa=mapa, force=False))
                    __verificar_estado_db__(pj=pj_3, mapa_esperado=mapa)
                    __verificar_estado_pj__(pj=pj_3, mapa_esperado=mapa)
            # Se verifica que NO puede viajar a los mapas si NO se tiene el nivel acorde (force=False)
            except:
                self.assertFalse(self.conexion.set_ubicacion(personaje=pj_3, force=False, mapa=mapa)) 
                __verificar_estado_db__(pj=pj_3, mapa_esperado=pj_3.get_ubicacion())
                __verificar_estado_pj__(pj=pj_3, mapa_esperado=pj_3.get_ubicacion())

        # Se verifica que no se puede viajar a Mapas inexistentes
        with self.assertRaises(ValueError):
            self.assertFalse(self.conexion.set_ubicacion(personaje=pj_1, mapa='Matias_Alvarez_DE', force=True)) 
            self.assertFalse(self.conexion.set_ubicacion(personaje=pj_1, mapa='Matias_Alvarez_DE', force=False)) 
            self.assertFalse(self.conexion.set_ubicacion(personaje=pj_1, mapa='Matias_Alvarez_DE', force=True)) 
            self.assertFalse(self.conexion.set_ubicacion(personaje=pj_1, mapa='Matias_Alvarez_DE', force=False)) 

        # No se pasa un Personaje ni un ID de Personaje
        with self.assertRaises(ObjectNotFoundError): 
            self.assertFalse(self.conexion.set_ubicacion(personaje=c.Cuenta(fake_data=False), mapa='Valley_of_Loren', force=True)) 
            self.assertFalse(self.conexion.set_ubicacion(personaje=47, mapa=Maps.LORENCIA, force=True)) 
            self.assertFalse(self.conexion.set_ubicacion(personaje='MatiasAlvarez', mapa='Lorencia', force=True)) 


    # @unittest.SkipTest
    @priorizar_test(10)
    def test_10_set_iniciar_sesion(self):
        '''
        Acción
        ------
        Inicia sesión de un Personaje en la base de datos.

        Funcionamiento esperado:
        -------
        Cambio de estado de sesión de un Personaje o Cuenta a 'Online'.
        El estado fecha_inicio_sesion debe cambiarse a la fecha en la que se inicio sesión.
        Requerimientos
            + Si se inicia sesión de forma forzada a un Personaje cuando una Cuenta esta Offline las dos deben cambiar su estado a Online.
                Si se utiliza un ID en vez de un objeto dependiendo si ServerManager esta instanciado en Driver._server: 
                    (SI) Base de datos y objeto tienen el mismo estado siempre.
                    (NO) Solo cambia el estado de la Cuenta en LA BASE DE DATOS Y NO EN EL OBJETO!
        '''

        def __verificar_estado_db__(obj, estado, fecha_inicio_sesion:datetime):
            if isinstance(obj, p.Personaje):
                tabla = tbl.TBL_PERSONAJE.value  
                TIPO_ID = 'id_personaje'
                ID = obj.get_id_personaje()
            elif isinstance(obj, c.Cuenta):
                tabla = tbl.TBL_CUENTA.value
                TIPO_ID = 'id_cuenta'
                ID = obj.get_id_cuenta()
            else:
                raise TypeError('ERROR ::: Se esperaba un Personaje ó una Cuenta!')
            
            consulta = self.conexion.cursor.execute(f"SELECT estado, fecha_inicio_sesion FROM {tabla} WHERE {TIPO_ID}='{ID}'").fetchone()
            ESTADO_DB, INICIO_SESION_DB = consulta[0], consulta[1]
            self.assertTrue(estado, ESTADO_DB)

            # Se verifica la fecha de inicio de sesion
            if fecha_inicio_sesion:
                FECHA_OBJ = fecha_inicio_sesion.strftime('%Y-%m-%d %H:%M:%S')
                DIFERENCIA = datetime.strptime(INICIO_SESION_DB, "%Y-%m-%d %H:%M:%S") - fecha_inicio_sesion
                DIFERENCIA_BOOL = DIFERENCIA <= abs(timedelta(seconds=5))
                # Hay casos donde puede haber una diferencia mínima, generalmente de un segundo
                # Como máximo se encontro en alguna ocasión una diferencia de 3 segundos
                if not (FECHA_OBJ == INICIO_SESION_DB or DIFERENCIA_BOOL):
                    raise ValueError(f'ERROR ::: Fechas disintas: AssertionError: {FECHA_OBJ} != {INICIO_SESION_DB}')

        nombre_de_test('Test: set_iniciar_sesion')

        ### Se instancia una Cuenta y un Personaje
        cta_1 = c.Cuenta(fake_data=True, ban=0, estado=st.OFFLINE, fecha_inicio_sesion=None)
        pj_1 = p.Personaje(fake_data=True, cuenta=cta_1, agregar_objeto='id', ban=0, estado=st.OFFLINE, fecha_inicio_sesion=None)

        # Se persisten en la BD
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_1))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1))

        # Se verifica que estan Offline
        self.assertTrue(cta_1.get_estado(), st.OFFLINE)
        self.assertTrue(pj_1.get_estado(), st.OFFLINE)

        # # Se inicia sesión a la Cuenta
        self.assertTrue(self.conexion.set_iniciar_sesion(cta_1)) 

        # Se verifica que el objeto de la Cuenta inicio sesión
        self.assertTrue(cta_1.get_estado(), st.ONLINE)

        # Se verifica la fecha de inicio de sesión en el objeto no sea None
        self.assertIsNotNone(cta_1.get_inicio_sesion())

        # Se almacena la fecha de inicio de sesión de la Cuenta
        fecha_inicio_sesion_cta = cta_1.get_inicio_sesion().replace(microsecond=0)
        self.assertIsInstance(fecha_inicio_sesion_cta, datetime)

        # Se verifica que el estado de la Cuenta en la BD sea Online
        __verificar_estado_db__(obj=cta_1, estado=st.ONLINE, fecha_inicio_sesion=fecha_inicio_sesion_cta)
        
        # Se inicia sesión al Personaje
        self.assertTrue(self.conexion.set_iniciar_sesion(pj_1))        

        # Se verifica que el objeto Personaje ahora esta Online
        self.assertEqual(pj_1.get_estado(), st.ONLINE)

        # Se almacena la fecha de inicio de sesion del Personaje
        self.assertIsNotNone(pj_1.get_inicio_sesion())
        fecha_inicio_sesion_pj = pj_1.get_inicio_sesion()
        self.assertIsInstance(fecha_inicio_sesion_pj, datetime)

        # Se verifica que estado del Personaje sea Online en la BD
        __verificar_estado_db__(obj=pj_1, estado=st.ONLINE, fecha_inicio_sesion=fecha_inicio_sesion_pj)

        # Se verifica que la cuenta sigue Online
        self.assertEqual(cta_1.get_estado(), st.ONLINE)

        # Se verifica que la cuenta sigue Online en la DB
        __verificar_estado_db__(obj=cta_1, estado=st.ONLINE, fecha_inicio_sesion=fecha_inicio_sesion_cta)

        ### Se instancia otra Cuenta y otro Personaje
        # Se inicia sesión usando el Personaje, se espera que en la BD también inicie sesión la Cuenta si esta Offline
        cta_2 = c.Cuenta(fake_data=True, ban=0, estado=st.OFFLINE, fecha_inicio_sesion=None)
        pj_2 = p.Personaje(fake_data=True, cuenta=cta_2, agregar_objeto='id', ban=0, estado=st.OFFLINE, fecha_inicio_sesion=None)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_2)); self.assertTrue(self.conexion.set_personaje(personaje=pj_2))

        # Se verifica que estan Offline
        self.assertEqual(cta_2.get_estado(), st.OFFLINE)
        self.assertFalse(cta_2.esta_online())
        self.assertEqual(pj_2.get_estado(), st.OFFLINE)
        self.assertFalse(pj_2.esta_online())

        # Se inicia sesión al Personaje (y por ende a la Cuenta)
        self.assertTrue(self.conexion.set_iniciar_sesion(pj_2)) 

        # Se verifica el estado de los objetos Cuenta y Personaje 
        if self.conexion.se_habilito_servidor(): # Si hay una instancia ServerManager en Driver._server
            self.assertEqual(cta_2.get_estado(), st.ONLINE) # Se actualiza correctamente la cuenta
        else: 
            self.assertEqual(cta_2.get_estado(), st.OFFLINE) # Queda OFFLINE el OBJETO ya que no puede obtenerse globalmente
            # Para mantener la misma información se actualiza los datos de cta_2
            # Lo mas seguro seria utilizar Driver.get_cuenta_por_id(cta_2.get_id_cuenta()) pero dado que son 2 cambios 
            # se lo realizo directamente
            cta_2.estado = st.ONLINE
            cta_2.fecha_inicio_sesion = pj_2.get_inicio_sesion()

        # Indistintamente del ServerManager el personaje si se actualiza (ya que se utilizo el objeto)
        self.assertEqual(pj_2.get_estado(), st.ONLINE)

        # Se verifica la fecha de inicio de sesión de los objetos no sea None
        self.assertIsNotNone(cta_2.get_inicio_sesion())
        self.assertIsNotNone(pj_2.get_inicio_sesion())

        # Se almacena la fecha de inicio de sesión de los objs
        fecha_inicio_sesion_cta = cta_2.get_inicio_sesion().replace(microsecond=0)
        self.assertIsInstance(fecha_inicio_sesion_cta, datetime)
        fecha_inicio_sesion_pj = pj_2.get_inicio_sesion()
        self.assertIsInstance(fecha_inicio_sesion_pj, datetime)

        # Se verifica el estado Online en la DB
        __verificar_estado_db__(obj=cta_2, estado=st.ONLINE, fecha_inicio_sesion=fecha_inicio_sesion_cta)
        __verificar_estado_db__(obj=pj_2, estado=st.ONLINE, fecha_inicio_sesion=fecha_inicio_sesion_pj)


    # @unittest.SkipTest
    @priorizar_test(11)
    def test_11_set_cerrar_sesion(self):
        '''
        Acción
        ------
        Cierra sesión de un Personaje en la base de datos.
        Es el caso inverso de set_iniciar_sesion(objeto).

        Funcionamiento esperado:
        -------
        Cambio de estado de sesión de un Personaje a Offline.
             + Si se cierra sesión de forma forzada a una Cuenta si había algún Personaje Online este pasara a estar Offline
                 Si no se instancio un ServerManager los metodos en que se utilizó un ID o cuando se intenta cerrar sesión 
                 de una Cuenta en un Personaje el objeto de la Cuenta no vera cambio de estado.
                 En caso contrario los objetos siempre serán coherente con la última version que exista.
        '''
        def __verificar_estado_db__(obj, estado, fecha_ultima_desconexion:datetime):
            if isinstance(obj, p.Personaje):
                tabla = tbl.TBL_PERSONAJE.value  
                TIPO_ID = 'id_personaje'
                ID = obj.get_id_personaje()
            elif isinstance(obj, c.Cuenta):
                tabla = tbl.TBL_CUENTA.value
                TIPO_ID = 'id_cuenta'
                ID = obj.get_id_cuenta()
            else:
                raise TypeError('ERROR ::: Se esperaba un Personaje ó una Cuenta!')
            
            consulta = self.conexion.cursor.execute(f"SELECT estado, fecha_ultima_desconexion FROM {tabla} WHERE {TIPO_ID}='{ID}'").fetchone()
            ESTADO_DB, ULTIMA_SESION_DB = consulta[0], consulta[1]
            self.assertEqual(estado.value, ESTADO_DB)

            # Se verifica la fecha de inicio de sesion
            if fecha_ultima_desconexion:
                FECHA_OBJ = fecha_ultima_desconexion.strftime('%Y-%m-%d %H:%M:%S')
                DIFERENCIA = datetime.strptime(ULTIMA_SESION_DB, "%Y-%m-%d %H:%M:%S") - fecha_ultima_desconexion
                DIFERENCIA_BOOL = DIFERENCIA <= abs(timedelta(seconds=5))
                # Hay casos donde puede haber una diferencia mínima, generalmente de un segundo
                # Como máximo se encontro en alguna ocasión una diferencia de 3 segundos
                if not (FECHA_OBJ == ULTIMA_SESION_DB or DIFERENCIA_BOOL):
                    raise ValueError(f'ERROR ::: Fechas disintas: AssertionError: {FECHA_OBJ} != {ULTIMA_SESION_DB}')

        nombre_de_test('Test: set_cerrar_sesion')

        ### Se instancia una Cuenta y un Personaje
        # CASO : Se cierra sesión a la Cuenta y por ende también al Personaje
        cta_1 = c.Cuenta(fake_data=True, ban=0, estado=st.ONLINE, fecha_ultima_desconexion=None, fecha_inicio_sesion=datetime.now())
        pj_1 = p.Personaje(fake_data=True, cuenta=cta_1, agregar_objeto='id', 
                           ban=0, estado=st.ONLINE, fecha_ultima_desconexion=None, 
                           fecha_inicio_sesion=datetime.now())

        # Se persisten en la BD
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_1))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta_1))

        # Se verifica que estan Online
        self.assertTrue(cta_1.get_estado(), st.ONLINE)
        self.assertTrue(pj_1.get_estado(), st.ONLINE)

        # # Se cierra sesión a la Cuenta
        self.assertTrue(self.conexion.set_cerrar_sesion(cta_1)) 

        # Se verifica que el objeto de la Cuenta cerro sesión
        self.assertTrue(cta_1.get_estado(), st.OFFLINE)

        # Se verifica que la fecha de cierre de sesión no sea None
        self.assertIsNotNone(cta_1.get_ultimo_ingreso())
        self.assertIsInstance(cta_1.get_ultimo_ingreso(), datetime)

        # Se almacena la fecha de cierre de sesión de la Cuenta
        fecha_ultima_desconexion_cta = cta_1.get_ultimo_ingreso()

        # Se verifica que el estado de la Cuenta en la BD sea Offline
        __verificar_estado_db__(obj=cta_1, estado=st.OFFLINE,
                                 fecha_ultima_desconexion=fecha_ultima_desconexion_cta)

        # Se verifica que el OBJETO de Personaje esta OFFLINE 
        self.assertFalse(pj_1.esta_online())
        
        # Se verifica que el Personaje EN LA BASE DE DATOS se encuentra OFFLINE 
        __verificar_estado_db__(obj=pj_1, estado=st.OFFLINE, fecha_ultima_desconexion=None) # Se pasa None porque no se tiene la fecha exacta del cierre de sesión
        
        ### Se instancia otra Cuenta y otro Personaje
        # CASO : Se cierra sesión al Personaje y NO a la Cuenta
        cta_2 = c.Cuenta(fake_data=True, ban=0, estado=st.ONLINE, fecha_ultima_desconexion=None, fecha_inicio_sesion=datetime.now())
        pj_2 = p.Personaje(fake_data=True, cuenta=cta_2, agregar_objeto='id', ban=0, estado=st.ONLINE, fecha_ultima_desconexion=None, fecha_inicio_sesion=datetime.now())
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_2)); self.assertTrue(self.conexion.set_personaje(personaje=pj_2))

        # Se verifica que los objetos tienen estado de sesión Online
        self.assertEqual(cta_2.get_estado(), st.ONLINE)
        self.assertEqual(pj_2.get_estado(), st.ONLINE)

        # Se cierra sesión al Personaje 
        self.assertTrue(self.conexion.set_cerrar_sesion(pj_2)) 

        # Se verifica el estado de los objetos Cuenta y Personaje 
        self.assertEqual(cta_2.get_estado(), st.ONLINE)
        self.assertEqual(pj_2.get_estado(), st.OFFLINE)

        # Se verifica la fecha de inicio de sesión de Cuenta no sea None (sigue Online)
        self.assertIsNotNone(cta_2.get_inicio_sesion())

        # Se verifica el estado de cada uno en la DB
        __verificar_estado_db__(obj=cta_2, estado=st.ONLINE, fecha_ultima_desconexion=None)
        __verificar_estado_db__(obj=pj_2, estado=st.OFFLINE, fecha_ultima_desconexion=None)


    # @unittest.SkipTest
    @priorizar_test(12)
    def test_12_set_borrar_personaje(self):
        '''
        Acción
        ------
        (CASO I)
            Se elimina un Personaje de la Cuenta asociada.

        (CASO II)
            Se intenta eliminar un Personaje eliminado de una Cuenta.

        Funcionamiento esperado:
        -------
        Cambio de estado del Personaje a 'DELETE'.
        Se libera el slot de la cuenta asociada al Personaje (objeto y db).
        La Cuenta en la base de datos y en el objeto debe descontar en uno su cant_personajes.
        Intentar eliminar un Personaje eliminado retorna False.
        '''

        def verificar_pj_eliminado(pj, cuenta, slot_en_cuenta, cantidad_esperada_pjs, estaba_online=False, fecha_del_momento=None):
            '''Verifica los campos de la tabla relacionada a Cuenta y Personaje con los estados válidos tras la eliminación de un Personaje.'''

            # Querys
            consulta_pj = f'SELECT estado, fecha_ultima_desconexion FROM {tbl.TBL_PERSONAJE.value} WHERE id_personaje = "{pj.get_id_personaje()}"'
            consulta_cuenta = f'SELECT cant_personajes, personaje_{slot_en_cuenta}, usando_personaje FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = "{cuenta.get_id_cuenta()}"'
            
            # Resultado de las querys
            resultado_pj = self.conexion.cursor.execute(consulta_pj).fetchone()
            resultado_cta = self.conexion.cursor.execute(consulta_cuenta).fetchone()
            
            ESTADO_PJ, ULT_DESC_PJ = resultado_pj[0], resultado_pj[1]
            CANT_PJ_CUENTA, VALOR_SLOT_CUENTA, ESTA_USANDO_PJ = resultado_cta[0], resultado_cta[1], resultado_cta[2]

            # Se verifica el estado DELETE en tbl_personaje al id del Personaje asociado
            self.assertEqual(st.DELETE.value, ESTADO_PJ)

            # Se verifica que el slot en tbl_cuenta del id_cuenta asociado al Personaje quede en None
            self.assertIsNone(VALOR_SLOT_CUENTA)

            # Se verifica que se actualizó correctamente la cantidad de Personaje asociados a la Cuenta
            self.assertEqual(CANT_PJ_CUENTA, cantidad_esperada_pjs)

            # Si el Personaje estaba Online
            if estaba_online:
                # Se debe haber actualizado la fecha de desconexión
                self.assertEqual(fecha_del_momento, ULT_DESC_PJ)
                # La cuenta debe tener su estado "usando_personaje" en False
                self.assertFalse(ESTA_USANDO_PJ)

        nombre_de_test('Test: set_borrar_personaje')

        # CASO I
        ## Se crea la Cuenta y el Personaje
        cta = c.Cuenta(fake_data=True, ban=0, estado=st.ONLINE)
        # (A) Estado Online
        pj_1 = p.Personaje(fake_data=True, ban=0, estado=st.ONLINE)
        # (B) Estado Offline
        pj_2 = p.Personaje(fake_data=True, ban=0, estado=st.OFFLINE)
        # (C) Estado BAN
        pj_3 = p.Personaje(fake_data=True, ban=1, estado=st.BAN)
        pj_4 = p.Personaje(fake_data=True, ban=1, estado=st.BAN, agregar_objeto='obj')

        # Se almacena los pjs en la Cuenta
        self.assertTrue(cta.add_pj(pj_1)); self.assertTrue(cta.add_pj(pj_2)); self.assertTrue(cta.add_pj(pj_3)); self.assertTrue(cta.add_pj(pj_4))
        
        self.assertEqual(cta._cant_personajes, 4)

        # Se persiste en la base de datos
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_3, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_4, cuenta=cta))

        # Se elimina el Personaje 1
        DESCONEXION_PJ1 = pj_1.get_ultimo_ingreso()
        
        # Se verifica que la eliminación es exitosa
        self.assertTrue(self.conexion.set_borrar_personaje(personaje=pj_1, cuenta=cta))
        
        # Se verifica que se cambiaron los estados de forma coherente en la base de datos en las tablas tbl_cuenta y tbl_personaje
        verificar_pj_eliminado(pj=pj_1, cuenta=cta, slot_en_cuenta=1, cantidad_esperada_pjs=3, estaba_online=True, fecha_del_momento=pj_1.get_ultimo_ingreso())

        # Se Verifica que la fecha de desconexión son distintas (ya que el personaje inicialmente estaba Online)
        self.assertNotEqual(DESCONEXION_PJ1, pj_1.get_ultimo_ingreso())

        # Se elimina el Personaje 2
        self.assertTrue(self.conexion.set_borrar_personaje(personaje=pj_2, cuenta=cta))
        verificar_pj_eliminado(pj=pj_2, cuenta=cta, slot_en_cuenta=2, cantidad_esperada_pjs=2, estaba_online=False, fecha_del_momento=pj_2.get_ultimo_ingreso())
        
        # Se elimina el Personaje 3
        self.assertTrue(self.conexion.set_borrar_personaje(personaje=pj_3, cuenta=cta))
        verificar_pj_eliminado(pj=pj_3, cuenta=cta, slot_en_cuenta=3, cantidad_esperada_pjs=1, estaba_online=False, fecha_del_momento=pj_3.get_ultimo_ingreso())
        
        # Se elimina el Personaje 4
        self.assertTrue(self.conexion.set_borrar_personaje(personaje=pj_4, cuenta=cta))
        verificar_pj_eliminado(pj=pj_4, cuenta=cta, slot_en_cuenta=4, cantidad_esperada_pjs=0, estaba_online=False, fecha_del_momento=pj_4.get_ultimo_ingreso())
        
        # Caso II - Se intenta eliminar los Personaje eliminados
        self.assertFalse(self.conexion.set_borrar_personaje(personaje=pj_1, cuenta=cta))
        self.assertFalse(self.conexion.set_borrar_personaje(personaje=pj_2, cuenta=cta))
        self.assertFalse(self.conexion.set_borrar_personaje(personaje=pj_3, cuenta=cta))
        self.assertFalse(self.conexion.set_borrar_personaje(personaje=pj_4, cuenta=cta))


    # @unittest.SkipTest
    @priorizar_test(13)
    def test_13___get_tabla__(self):
        '''
        Acción
        ------
        Obtencion correcta del tipo de tabla según el tipo de objeto recibido.

        Funcionamiento esperado:
        -------
        Debe retornar 'tbl_cuenta' si se paso como parámetro un objeto de tipo Cuenta.
        Debe retornar 'tbl_personaje' si se paso como parámetro un objeto de tipo Personaje.
        Caso contrario debe lanzar una excepción de tipo TypeError
        '''
        nombre_de_test('Test: __get_tabla__')
        cuenta = c.Cuenta(fake_data=False)
        personaje = p.Personaje(fake_data=False)

        self.assertEqual(self.conexion.__get_tabla__(cuenta), 'tbl_cuenta')
        self.assertEqual(self.conexion.__get_tabla__(personaje), 'tbl_personaje')
        self.assertEqual(tbl.TBL_CUENTA.value, 'tbl_cuenta')
        self.assertEqual(tbl.TBL_PERSONAJE.value, 'tbl_personaje')

        with self.assertRaises(TypeError):
            self.conexion.__get_tabla__(None)
            self.conexion.__get_tabla__(123)
            self.conexion.__get_tabla__('Matias_Alvarez')
            self.conexion.__get_tabla__('tbl_cuenta')
            self.conexion.__get_tabla__(tbl.TBL_CUENTA.value)
            self.conexion.__get_tabla__(tbl.TBL_CUENTA)
            self.conexion.__get_tabla__(d.Driver())


    # @unittest.SkipTest
    @priorizar_test(14)
    def test_14_upt_tabla(self):
        '''
        Acción
        ------
        Actualiza una tabla en los campos establecidos con los nuevos valores. Retorna True en caso de éxito, caso contrario, False.

        Funcionamiento esperado:
        -------
        Correcta actualizacion de los datos.
        Si se especifica la actualización dle objeto (upt_object=True) el mismo debe ser actualizado con el valor modificado.
        Si existe algun fallo debe restaurarse el objeto si upt_object es True.

        Requerimiento:
            + No puede actualizar valores con caracteres extraños (inyección SQL).
            + Los objetos actualizados (upt_objetct = True) contienen sus correspondientes valores válidos, por ejemplo, al actualizar estado, se almacena una clase SessionState.

        NOTA:
        Si bien no tiene "sentido" en SqLite verificar ante un itento de inyeccion SQL (dada la naturaleza del mismo) es una buena práctica.

        IMPORTANTE:
        En el parámetro "campos" no se debe pasar el id de la Cuenta o el id del Personaje, los mismos son obtenidos del argumento "obj".
        '''
        nombre_de_test('Test: upt_tabla')
        cta = c.Cuenta(fake_data=True, ban=0, estado=st.OFFLINE)
        pj = p.Personaje(fake_data=True, ban=0, cuenta=cta, agregar_objeto='id')

        QUERY_ESTADO_CUENTA = f'SELECT estado FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = "{cta.get_id_cuenta()}"'
        QUERY_PJ_ASOC_CUENTA = f'SELECT * FROM {tbl.TBL_PERSONAJE.value} WHERE id_personaje = "{pj.get_id_personaje()}"'

        # Se persiste la Cuenta
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        # Se Persiste el Personaje 
        self.assertTrue(self.conexion.set_personaje(personaje=pj, cuenta=cta))

        ## Caso I - Se cambia el estado de la Cuenta a Online
        # Se cambia el estado de sesión a Online en la base de datos y el objeto Cuenta
        self.assertTrue(self.conexion.upt_tabla(obj=cta, campo={'estado' : st.ONLINE.value}, upt_object=True))

        # Se verifica en el Objeto Cuenta (debe almacenar la clase SessionState)
        self.assertEqual(cta.get_estado(), st.ONLINE)

        # Se verifica en la Base de Datos
        ESTADO_CUENTA_DB = self.conexion.cursor.execute(QUERY_ESTADO_CUENTA).fetchone()[0]
        self.assertEqual(ESTADO_CUENTA_DB, st.ONLINE.value)

        ## Caso II - Se cambia el estado de la Cuenta a Offline
        # Se cambia el estado de sesión a Online en la base de datos pero el objeto Cuenta no se actualiza
        self.assertTrue(self.conexion.upt_tabla(obj=cta, campo={'estado' : st.OFFLINE.value}, upt_object=False))

        # Se verifica en el Objeto Cuenta (debe permanecer Online ya que no se actualiza el objeto)
        self.assertEqual(cta.get_estado(), st.ONLINE)

        # Se verifica en la Base de Datos
        ESTADO_CUENTA_DB = self.conexion.cursor.execute(QUERY_ESTADO_CUENTA).fetchone()[0]
        self.assertEqual(ESTADO_CUENTA_DB, st.OFFLINE.value)

        ## Se verifica inyección SQL
        # Se intenta cambiar la contraseña y obtener la información total sobre tbl_cuenta
        self.assertFalse(self.conexion.upt_tabla(obj=cta, campo={'contraseña' : 'PWD_TEST_INY_MATIAS_DE; SELECT * FROM tbl_cuenta;'}, upt_object=False))
        self.assertFalse(self.conexion.upt_tabla(obj=cta, campo={'contraseña' : f'PWD_TEST_INY_MATIAS_DE; DELETE FROM tbl_personaje WHERE id_personaje="{pj.get_id_personaje()}";'}, upt_object=False))
        
        PJ_ASOCIADO_A_CUENTA = self.conexion.cursor.execute(QUERY_PJ_ASOC_CUENTA).fetchone()[0]
        self.assertIsNotNone(PJ_ASOCIADO_A_CUENTA)

        # Se pasa un campo inexistente
        self.assertFalse(self.conexion.upt_tabla(obj=cta, campo={'ESTE_CAMPO_NO_EXISTE' : 'Matias_Alvarez_DE'}, upt_object=True))


    # @unittest.SkipTest
    @priorizar_test(15)
    def test_15_get_id_cuenta_aleatoria(self):
        '''
        Acción
        ------
        Buscar algunos ID aleatorio de una cuenta en la base de datos.

        Parámetros
        ------
        Se alternará el parametro online entre True y False para obtener ID aleatorios de Cuenta que se encuentran en el estado deseado.

        Funcionamiento esperado:
        -------
        Obtener los distintos ID de forma aleatoria con su correspondiente estado de sesión.
        '''
        nombre_de_test('Test: get_id_cuenta_aleatoria')

        # Se obtiene la cantidad de cuentas que existen en la tbl_cuenta (sin contar Cuentas bloqueadas)
        cantidad_cuentas =  self.conexion.cursor.execute(f"SELECT COUNT(*) FROM tbl_cuenta WHERE estado NOT IN ('Ban', 'DELETE')").fetchone()[0]

        # Si no existen Cuentas persistidas o son menor a cinco
        if cantidad_cuentas < 5:
            # Se instancian 10 cuentas, donde la mitad tiene estado de sesión Online y la otra Offline
            for _ in range(0, 5):
                cta_online = c.Cuenta(estado=st.ONLINE, ban=0, fake_data=True)
                cta_offline = c.Cuenta(fake_data=True, ban=0, estado=st.OFFLINE)

                # Se persisten las cuentas
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta_online))
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta_offline))
            cantidad_cuentas +=  5

        # Se obtiene el ID de todas las cuentas segun su estado de sesión
        online = {id[0] for id in self.conexion.cursor.execute('SELECT id_cuenta FROM tbl_cuenta WHERE estado="Online" ORDER BY id_cuenta ASC').fetchall()}
        offline = {id[0] for id in self.conexion.cursor.execute('SELECT id_cuenta FROM tbl_cuenta WHERE estado="Offline" ORDER BY id_cuenta ASC' ).fetchall()}

        self.assertEqual(len(online)+len(offline), cantidad_cuentas)
        
        # Se verifica el método get_id_cuenta_aleatoria
        for _ in range(0, cantidad_cuentas):
            # Se obtiene un ID aleatorio
            id_online = self.conexion.get_id_cuenta_aleatoria(online=True)
            id_offline = self.conexion.get_id_cuenta_aleatoria(online=False)

            # Se verifica que existe
            self.assertTrue(id_online in online)
            self.assertTrue(id_offline in offline)


    # @unittest.SkipTest
    @priorizar_test(16)
    def test_16_get_id_personaje_aleatorio(self):
        '''
        Acción
        ------
        Buscar algunos ID Aleatorios de Personajes en la base de datos.

        Parámetros
        -----
        (CASO I)  Se alternará el valor del argumento online en True y False.
        (CASO II) En otros casos se utilizará el parámetro id_cuenta para obtener un Personaje aleatorio de la Cuenta.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta Personajes aleatorios que cumplan con los parámetros requeridos.

        Requerimientos:
            + id_cuenta puede ser ID de la Cuenta o puede ser un objeto Cuenta.
            + En caso que la Cuenta no tenga Personaje debe retornar None.
            + En caso que no haya usuarios Online y se filtre por el mismo debe retornarse None.

        Nota
        -----
        Al utilizar el parámetro online=True es como utilizar el método get_id_personajes_online()
        '''
        nombre_de_test('Test: get_id_personaje_aleatorio')
        # Se obtiene la cantidad de Personajes que existen en la tbl_personaje (a excepción de bloqueados y eliminados)
        cantidad_personaje =  self.conexion.cursor.execute("SELECT COUNT(*) FROM tbl_personaje WHERE estado NOT IN ('Ban', 'DELETE')").fetchone()[0]

        # Si no existen Personajes o son menor a cinco
        if cantidad_personaje<5:
            # Se instancian 10 Personajes, donde la mitad tiene estado de sesión Online y la otra Offline
            for _ in range(0, 5):
                cta_online = c.Cuenta(estado=st.ONLINE, fake_data=True, ban=0)
                cta_offline = c.Cuenta(fake_data=True, estado=st.OFFLINE, ban=0)

                pj_online = p.Personaje(estado=st.ONLINE, fake_data=True, ban=0,
                                        cuenta=cta_online,
                                        agregar_objeto='obj')
                
                pj_offline = p.Personaje(fake_data=True, 
                                         cuenta=cta_offline,
                                         agregar_objeto='obj', ban=0, estado=st.OFFLINE)

                # Se persisten los Personajes y las Cuentas
                self.assertTrue(self.conexion.set_personaje(pj_online, cuenta=cta_online))
                self.assertTrue(self.conexion.set_personaje(pj_offline, cuenta=cta_offline))
            cantidad_personaje += 10 

        # Se obtiene el ID de todas las cuentas segun su estado de sesión
        online = {id[0] for id in self.conexion.cursor.execute("SELECT id_personaje FROM tbl_personaje WHERE estado='Online' ORDER BY id_personaje ASC").fetchall()}
        offline = {id[0] for id in self.conexion.cursor.execute("SELECT id_personaje FROM tbl_personaje WHERE estado='Offline' ORDER BY id_personaje ASC" ).fetchall()}

        self.assertEqual(len(online)+len(offline), cantidad_personaje)

        # Se verifica el método get_id_cuenta_aleatoria
        # CASO I
        for _ in range(0, cantidad_personaje):
                # Se obtiene un ID aleatorio
                id_online = self.conexion.get_id_personaje_aleatorio(online=True)
                id_offline = self.conexion.get_id_personaje_aleatorio(online=False)

                # Se verifica que existe en la base de datos
                self.assertTrue(id_online in online)
                self.assertTrue(id_offline in offline)

        # CASO II Se verifica la obtencion de Personaje aleatorio a través del párametro id_cuenta
        cta_online = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_online))

        estado = st.ONLINE
        id_pjs_cuenta_online = []
        # Se crea una Cuenta que se encuentra Online y que tendrá 5 Personajes, donde estará utilizando el primero
        # Se almacena en sus slot el objeto Personaje correspondiente para poder trabajar de forma más fácil
        for num in range(1, 6):
            pj = p.Personaje(fake_data=True, 
                              estado=estado,
                              cuenta=cta_online,
                              agregar_objeto='obj', ban=0)
            self.assertTrue(self.conexion.set_personaje(personaje=pj, 
                                                        cuenta=cta_online)
            )
            id_pjs_cuenta_online.append(pj.get_id_personaje())
            estado = st.OFFLINE # Para que los otros 4 Personajes esten Offline
             

        todos_los_id_a_encontrar = id_pjs_cuenta_online[1:].copy() # Se elimina el primero ya que ese se encuentra Online
        i = 1
        # Obtencion de todos los Personaje Offline de la cuenta cta_online
        while len(todos_los_id_a_encontrar)>0:
            id_pj_offline = self.conexion.get_id_personaje_aleatorio(id_cuenta=cta_online, online=False)
            if id_pj_offline not in todos_los_id_a_encontrar: 
                if id_pj_offline in id_pjs_cuenta_online:
                    continue
                else:
                    raise ValueError(f"ERROR ::: El ID encontrado ({id_pj_offline}) no pertenece a la cuenta")
                
            self.assertTrue(id_pj_offline in id_pjs_cuenta_online)
            todos_los_id_a_encontrar.remove(id_pj_offline)
            i += 1

        # Obtención del Personaje Online de la cuenta cta_online
        self.assertEqual(cta_online.get_personaje(slot=1, solo_id=True), #personaje_1.id_personaje, 
                         self.conexion.get_id_personaje_aleatorio(id_cuenta=cta_online.get_id_cuenta(), 
                                                                  online=True))
        
        # CASO III Cuenta sin PJ
        cta_sin_pj = c.Cuenta(fake_data=True)
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_sin_pj))
        self.assertIsNone(self.conexion.get_id_personaje_aleatorio(id_cuenta=cta_sin_pj.get_id_cuenta()))

        # Caso IV Cuenta con PJS todos Offline y buscando jugar online
        # Se cierra la sesión del Personaje 1
        self.assertTrue(self.conexion.set_cerrar_sesion(obj=cta_online.get_personaje(slot=1)))
        # Se verifica que la cuenta online no tiene ningun jugador online
        self.assertIsNone(self.conexion.get_id_personaje_aleatorio(id_cuenta=cta_online, online=True))


    # @unittest.SkipTest
    @priorizar_test(17)
    def test_17_get_id_personajes_online(self):
        '''
        Acción
        ------
        Obtener IDs de Personajes que se encuentran Online en la base de datos.

        Parámetros
        ------
        Se probaran con distintos valores del parámetro limit.

        Funcionamiento esperado
        -------
        Obtener de forma correcta la cantidad especificada de IDs de Personajes que se encuentran de forma Online.
        Requerimientos:
            + Si limit es 1 entonces debe retornar solo el ID del Personaje Online.
            + Si limit es None se retorna todos los IDs de Personajes Online en una lista.
            + Si limit no es None ni entero o es entero con un valor menor o igual a 1 entonces tomará el valor de 1 (y retornará un ID).

        Nota
        -------
        El/Los ID/s retornados son de forma aleatoria.
        '''
        nombre_de_test('Test: get_id_personajes_online')

        cta_1 = c.Cuenta(fake_data=True, estado=st.ONLINE)
        cta_2 = c.Cuenta(fake_data=True, estado=st.ONLINE)

        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_1))
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_2))

        estado = st.ONLINE
        for num in range(1, 6):
            # El primero siempre estará Online, el resto Offine
            estado = st.ONLINE if num == 1 else st.OFFLINE

            # Cuenta 1
            pj_cta_1 = p.Personaje(fake_data=True, 
                              estado=estado,
                              cuenta=cta_1, 
                              agregar_objeto='obj')
            self.assertTrue(self.conexion.set_personaje(personaje=pj_cta_1, 
                                                        cuenta=cta_1))
            
            # Cuenta 2
            pj_cta_2 = p.Personaje(fake_data=True, 
                              estado=estado,
                              cuenta=cta_2, 
                              agregar_objeto='obj')
            
            self.assertTrue(self.conexion.set_personaje(personaje=pj_cta_2, 
                                                        cuenta=cta_2))
            

        cant_pj_online = self.conexion.cursor.execute("SELECT COUNT(*) FROM tbl_personaje WHERE estado='Online'").fetchone()[0]

        # Se trae un único Personaje Online
        PJ_ONLINE = self.conexion.get_id_personajes_online(limit=1)

        self.assertIsInstance(PJ_ONLINE, str)
        self.assertIsNotNone(self.conexion.cursor.execute(f'SELECT * FROM tbl_personaje WHERE id_personaje="{PJ_ONLINE}"').fetchone())
        self.assertEqual(self.conexion.cursor.execute(f'SELECT estado FROM tbl_personaje WHERE id_personaje = "{PJ_ONLINE}"').fetchone()[0], st.ONLINE.value)

        # Se trae varios (3) PJS Online
        PJS_ONLINE_3 = self.conexion.get_id_personajes_online(limit=3)

        self.assertIsInstance(PJS_ONLINE_3, list)
        # Se verifica que todos los IDs sean de Personajes con estado Online
        # total_pjs = 3 if cant_pj_online>=3 else 2 # Ya que se crearon 2 Cuentas con un PJ Online cada una
        for id in PJS_ONLINE_3:
            estado_pj_bd = self.conexion.cursor.execute(f'SELECT estado FROM tbl_personaje WHERE id_personaje = "{id}"').fetchone()[0]
            self.assertEqual(estado_pj_bd, st.ONLINE.value)

        # Se traen todos los Personajes Online
        PJS_ALL_ONLINE = self.conexion.get_id_personajes_online(limit=None)
        self.assertIsInstance(PJS_ALL_ONLINE, list)
        self.assertEqual(len(PJS_ALL_ONLINE), cant_pj_online)

        for id in PJS_ALL_ONLINE:
            estado_pj_bd = self.conexion.cursor.execute(f'SELECT estado FROM tbl_personaje WHERE id_personaje = "{id}"').fetchone()[0]
            self.assertEqual(estado_pj_bd, st.ONLINE.value)

        # Se verifica que cualquier valor de limit distinto de 1 se cambia por 1
        caso_1 = self.conexion.get_id_personajes_online(limit='4')
        caso_2 = self.conexion.get_id_personajes_online(limit=0)
        caso_3 = self.conexion.get_id_personajes_online(limit=-7)

        self.assertIsInstance(caso_1, str)
        self.assertIsInstance(caso_2, str)
        self.assertIsInstance(caso_3, str)

        for id in [caso_1, caso_2, caso_3]:
            estado_pj = self.conexion.cursor.execute(f'SELECT estado FROM tbl_personaje WHERE id_personaje = "{id}"').fetchone()[0]
            self.assertEqual(estado_pj, st.ONLINE.value)


    # @unittest.SkipTest
    @priorizar_test(18)
    def test_18_get_list_personajes_online(self):
        '''
        Acción
        ------
        Obtener Personajes que se encuentran Online en la base de datos.

        Parámetros
        ------
        Se probarán distintos valores de limit.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta la cantidad especificada de Personajes que se encuentran de forma Online.
        Requerimientos:
            + Si limit es 1 entonces debe retornarse solo un Personaje Online Aleatorio.
            + Si limit es None entonces debe retornarse una lista de Personajes Online.
            + Si limit no es entero ni None o es entero con un valor menor o igual a 1 entonces tomará el valor de 1.

        Nota
        -----
            + Los Personajes obtenidos se obtienen de forma aleatoria.
            + El método retorna una lista que contiene elementos que son de tipo Personaje (si limit>1).
        '''
        nombre_de_test('Test: get_list_personajes_online')

        cant_pj_online = self.conexion.cursor.execute(f'SELECT COUNT(id_personaje) FROM tbl_personaje WHERE estado="{st.ONLINE.value}"').fetchone()[0]

        if cant_pj_online < 5:
            for _ in range(0, 10):
                cta = c.Cuenta(fake_data=True, ban=0, estado=st.ONLINE)
                pj = p.Personaje(fake_data=True, ban=0, estado=st.ONLINE)
                self.assertTrue(cta.add_pj(pj))
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(pj))
            cant_pj_online += 10

        # CASO I Se obtiene un único Personaje. limit=1
        caso_1 = self.conexion.get_list_personajes_online(limit=1)        
        self.verificar_estado_personaje_en_db(caso_1)

        # CASO II, Se obtiene 3 Personajes. limit=3
        caso_2 = self.conexion.get_list_personajes_online(limit=3)    
        self.assertIsInstance(caso_2, list)

        # Debe traer especificamente 3 Personajes
        if cant_pj_online>=3:
            self.assertGreaterEqual(cant_pj_online, len(caso_2))
        else:
            self.assertEqual(cant_pj_online. len(caso_2))
            self.assertEqual(cant_pj_online, 3)

        # Se verifica los estados de los Personajes
        for pj in caso_2:
            self.verificar_estado_personaje_en_db(pj)

        # Caso III. Se obtiene una lista con todos los Personaje Online. limit=None
        caso_3 = self.conexion.get_list_personajes_online(limit=None)
        self.assertIsInstance(caso_3, list)
        self.assertEqual(cant_pj_online, len(caso_3))

        for pj in caso_3:
            self.verificar_estado_personaje_en_db(pj)

        # Caso IV. Se verifica que cualquier valor de limit que no sea None ó entero positivo debe tratarse como 1
        self.assertIsInstance(self.conexion.get_list_personajes_online(limit=-10), p.Personaje)
        self.assertIsInstance(self.conexion.get_list_personajes_online(limit=p.Personaje(fake_data=False)), p.Personaje)
        self.assertIsInstance(self.conexion.get_list_personajes_online(limit='MatiasAlvarez_DE'), p.Personaje)    


    # @unittest.SkipTest
    @priorizar_test(19)
    def test_19_get_personaje_por_id(self):
        '''
        Acción
        ------
        Obtener un objeto Personaje basado en su ID con la información de la base de datos.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta un objeto Personaje con los correspondientes valores del mismo en la base de datos.
        '''
        nombre_de_test('Test: get_personaje_por_id')

        id_aleatorio = self.conexion.get_id_personaje_aleatorio(online=False)

        if id_aleatorio is not None:
            self.assertIsInstance(id_aleatorio, str)
        else: # No existe Personaje en la tabla Personaje
            for _ in range(0,5):
                cta = c.Cuenta(fake_data=True, ban=0)
                pj = p.Personaje(fake_data=True, ban=0, cuenta=cta, agregar_objeto='id')
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj, cuenta=cta))

        for _ in range(0,5):
            id_aleatorio = self.conexion.get_id_personaje_aleatorio(online=False) #pj.get_id_personaje()
            pj = self.conexion.get_personaje_por_id(id_personaje=id_aleatorio, permitir_pj_eliminado=False)
            self.verificar_estado_personaje_en_db(pj=pj)


    # @unittest.SkipTest
    @priorizar_test(20)
    def test_20_get_list_personajes_de_una_cuenta(self):
        '''
        Acción
        ------
        Obtiene una lista de los Personajes de una Cuenta basado en el id de la misma.

        Parámetros
        ------
        Se pasaran distintos valores de id_cuenta (Id, Cuenta y None)
        Se utilizarán distintos valores de recuperar_eliminados (True y False) para obtener Personajes Eliminados

        Funcionamiento esperado:
        Correcta obtención de todos los Personajes de una Cuenta.
        Si el parámetro eliminates es Verdadero entonces también debe existir todos los Personajes eliminados de la misma.
        Si no se pasa una Cuenta o un ID de una Cuenta valido entonces retornará None.
        -------
        '''
        def verificar_lista(lista):
            '''Verifica que la lista pasada sea una Lista y que contiene elementos.'''
            # Es una Lista
            self.assertIsInstance(lista, list)
            # Tiene eementos
            self.assertFalse(len(lista)==0)

        nombre_de_test('Test: get_list_personajes_de_una_cuenta')

        # Se crea las Cuentas
        cta_1 = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)
        cta_2 = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)

        # La primera Cuenta contiene tres Personajes no eliminados, uno ONLINE, otro OFFLINE y otro BAN
        pj_1 = p.Personaje(fake_data=True, estado=st.OFFLINE, ban=0)
        pj_2 = p.Personaje(fake_data=True, estado=st.BAN, fecha_fin_penalizacion=datetime.now())
        pj_3 = p.Personaje(fake_data=True, estado=st.ONLINE, ban=0)
        self.assertTrue(cta_1.add_pj(pj_1))
        self.assertTrue(cta_1.add_pj(pj_2))
        self.assertTrue(cta_1.add_pj(pj_3))
        
        # La segunda Cuenta contiene tres personajes donde dos estan eliminado y otro OFFLINE
        pj_eliminado_1 = p.Personaje(fake_data=True, estado=st.DELETE)
        pj_eliminado_2 = p.Personaje(fake_data=True, estado=st.DELETE)

        pj_4 = p.Personaje(fake_data=True, estado=st.OFFLINE, ban=0)
        self.assertTrue(cta_2.add_pj(pj_eliminado_1)); self.assertTrue(cta_2.add_pj(pj_eliminado_2)); self.assertTrue(cta_2.add_pj(pj_4))

        # Una tercera Cuenta que no contendrá PERSONAJES.
        cta_3 = c.Cuenta(fake_data=True)

        # Se persisten las Cuentas
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_1))
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_2))
        self.assertTrue(self.conexion.set_cuenta(cuenta=cta_3))

        # Se persisten los Personajes
        # Cuenta I
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta_1))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta_1))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_3, cuenta=cta_1))

        # Cuenta II
        self.assertTrue(self.conexion.set_personaje(personaje=pj_eliminado_1, cuenta=cta_2))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_eliminado_2, cuenta=cta_2))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_4, cuenta=cta_2))

        #### CASO I : Pasando id_cuenta como Objeto y como ID  
        
        ### Cuenta I - Se pasa id_cuenta como OBJETO
        ## Obtengo lista de Personaje 
        # desde el objeto Cuenta
        OBJ_PJS_C_1 = cta_1.get_list_personaje()
        # Desde la DB (se pasa objeto Cuenta en vez de su ID)
        DB_PJS_C_1 = self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=cta_1, recuperar_eliminados=False)
        
        # Verifico que sea una lista con elementos (ya que las cuentas tienen personajes)
        verificar_lista(OBJ_PJS_C_1)
        verificar_lista(DB_PJS_C_1)

        # Ordeno la lista por ID
        ID_OBJ_PJS_1 = sorted(cta_1.get_list_personaje(solo_id=True))
        ID_DB_PJS_1 = sorted([x.get_id_personaje() for x in DB_PJS_C_1 if x is not None])

        # Verifico que sean iguales
        self.assertEqual(ID_OBJ_PJS_1, ID_DB_PJS_1)

        ## Cuenta II Caso A (sin Personajes eliminados)
        # Dado que en mi CASO cree en la cuenta dos PJ con estado DELETE, debo filtrarlo.
        OBJ_PJS_C_2_ACTUAL = [pj for pj in cta_2.get_list_personaje(solo_id=False) if pj.get_estado() != st.DELETE]
        # id_cuenta como ID
        DB_PJS_C_2 = self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=cta_2.get_id_cuenta(), recuperar_eliminados=False)

        # Verifico que sea una lista con elementos (ya que las cuentas tienen personajes)
        verificar_lista(OBJ_PJS_C_2_ACTUAL)
        verificar_lista(DB_PJS_C_2)

        # Oredeno las listas
        ID_OBJ_PJS_2 = sorted([pj.get_id_personaje() for pj in OBJ_PJS_C_2_ACTUAL])
        ID_DB_PJS_2 = sorted([x.get_id_personaje() for x in DB_PJS_C_2 if x is not None])

        self.assertEqual(ID_OBJ_PJS_2, ID_DB_PJS_2)

        # Cuenta II Caso B (Se obtiene jugadores Eliminados)
        OBJ_PJS_C_2_ALL = cta_2.get_list_personaje()
        DB_PJS_C_2 = self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=cta_2, recuperar_eliminados=True)

        # Verifico que sea una lista con elementos (ya que las cuentas tienen personajes)
        verificar_lista(OBJ_PJS_C_2_ALL)
        verificar_lista(DB_PJS_C_2)

        # Oredeno las listas
        ID_OBJ_PJS_2 = sorted(cta_2.get_list_personaje(solo_id=True))
        ID_DB_PJS_2 = sorted([x.get_id_personaje() for x in OBJ_PJS_C_2_ALL if x is not None])

        self.assertEqual(ID_OBJ_PJS_2, ID_DB_PJS_2)

        ### Cuenta III (No hay personajes a obtener)
        OBJ_PJS_C_3 = cta_3.get_list_personaje()
        # No se recupera PJ eliminados asociado a cuenta 3
        DB_PJS_C_3_sin_eliminados = self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=cta_3, recuperar_eliminados=False)
        # Se recupera PJ eliminados asociado a cuenta 3
        DB_PJS_C_3_con_eliminados = self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=cta_3, recuperar_eliminados=True)

        # Todos los resultados deben dar una lista vacia
        self.assertEqual(OBJ_PJS_C_3, DB_PJS_C_3_sin_eliminados)
        self.assertEqual(DB_PJS_C_3_con_eliminados, DB_PJS_C_3_sin_eliminados)
        self.assertListEqual(OBJ_PJS_C_3, [])

        ## CASO II : Casos erroneos
        self.assertEqual(self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=p.Personaje(fake_data=False), recuperar_eliminados=False), [])
        self.assertEqual(self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=41511, recuperar_eliminados=True), [])
        self.assertEqual(self.conexion.get_list_personajes_de_una_cuenta(id_cuenta=object(), recuperar_eliminados=False), [])

        ## Dado que no se recomienda (por ahora) el uso de traer personajes eliminados se vuelve al estado original
        ## Esto sucede ya que realmente cuenta no fue inicialmente pensado para traer personajes eliminados.
        ## En la base de datos se almacenan los datos eliminados ya que es de utilidad y buena práctica.
        ## Pero al traer personajes eliminados estos se almacenan en los slot de cuenta en vez de una variable distinta
        ## y puede generar problemas.
        # Query para Personajes
        QUERY_DEL_PJ = f"DELETE FROM {tbl.TBL_PERSONAJE.value} WHERE id_cuenta = '{cta_2.get_id_cuenta()}'"
        # Query para Cuenta
        QUERY_DEL_CTA = f"DELETE FROM {tbl.TBL_CUENTA.value} WHERE id_cuenta = '{cta_2.get_id_cuenta()}'"

        self.conexion.cursor.execute(QUERY_DEL_PJ)
        self.conexion.cursor.execute(QUERY_DEL_CTA)
        self.conexion.commit()

    # @unittest.SkipTest
    @priorizar_test(21)
    def test_21___instancia_personaje_completo__(self):
        '''
        Acción
        ------
        Crea una lista que contiene una o mas instancia de Personaje CON TODOS sus propiedades basada en una consulta especifica.

        Funcionamiento esperado:
        -------
        Obtención exitosa de una lista que contiene una o mas instancias de Personajes.
        Si la consulta no es una lista o tupla o no contiene TODOS los campos (propiedades) necesarios para un Personaje debe lanzar la excepción ValueError.

        Nota
        -----
        Es el método padre que se encarga de retornar las instancias de Personajes a cualquier consulta de la base de datos.
        '''
        nombre_de_test('Test: __instancia_personaje_completo__')

        cta = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)
        pj_1 = p.Personaje(fake_data=True, ban=0, estado=st.ONLINE)
        pj_2 = p.Personaje(fake_data=True, ban=0, estado=st.OFFLINE)
        pj_3 = p.Personaje(fake_data=True, ban=0, estado=st.OFFLINE)
        
        self.assertTrue(cta.add_pj(personaje=pj_1, slot=1))
        self.assertTrue(cta.add_pj(personaje=pj_2, slot=2))
        self.assertTrue(cta.add_pj(personaje=pj_3, slot=3))

        self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))
        self.assertTrue(self.conexion.set_personaje(personaje=pj_3, cuenta=cta))

        ## CASO I - Se obtiene una consulta con un único Personaje
        # Se obtiene un solo Personaje Online (Se utiliza fetchall para obtenerlo como lista)
        CONSULTA_DB = self.conexion.cursor.execute(f"SELECT * FROM tbl_personaje WHERE estado = 'Online' ORDER BY RANDOM() limit 1").fetchall()

        LIST_OBJ_PJ = self.conexion.__instancia_personaje_completo__(consulta=CONSULTA_DB)
        self.assertIsInstance(LIST_OBJ_PJ, list)
        self.assertEqual(len(LIST_OBJ_PJ), 1)

        PJ = LIST_OBJ_PJ[0]
        self.assertIsInstance(PJ, p.Personaje)

        # Se verifica todos los campos
        self.verificar_estado_personaje_en_db(pj=PJ, CONSULTA_DB=CONSULTA_DB[0])
        
        ## CASO II - Se obtiene una consulta con dos Personajes
        CONSULTA_DB = self.conexion.cursor.execute(f"SELECT * FROM tbl_personaje WHERE estado = 'Offline' ORDER BY RANDOM() limit 2").fetchall()

        LIST_OBJ_PJ = self.conexion.__instancia_personaje_completo__(consulta=CONSULTA_DB)
        self.assertIsInstance(LIST_OBJ_PJ, list)
        self.assertEqual(len(LIST_OBJ_PJ), 2)

        PJ_1 = LIST_OBJ_PJ[0]
        PJ_2 = LIST_OBJ_PJ[1]

        self.assertIsInstance(PJ_1, p.Personaje)
        self.assertIsInstance(PJ_2, p.Personaje)

        # Se verifica todos los campos
        self.verificar_estado_personaje_en_db(PJ_1, CONSULTA_DB[0])        
        self.verificar_estado_personaje_en_db(PJ_2, CONSULTA_DB[1])

        ## CASO III - Casos erroneos
        # Se obtiene un Personaje pero almacenado en una tupla
        CONSULTA_DB = self.conexion.cursor.execute(f"SELECT * FROM tbl_personaje WHERE estado = 'Online' ORDER BY RANDOM() limit 1").fetchone()

        with self.assertRaises(TypeError): #(ValueError):
            # Se pasa una tupla en vez de lista
            self.conexion.__instancia_personaje_completo__(consulta=CONSULTA_DB)
            # Se pasa una lista de un Personaje pero que le falta los campo id_cuenta y id_personaje
            self.conexion.__instancia_personaje_completo__(consulta=list(( 
                                                                     'Offline', 'Matias_Alvarez_DE', 'Magic Gladiator', 47, 47, 'Arena', 0, None, 
                                                                     '2024-10-11 22:50:41', '2025-02-13 11:48:21', '2025-02-15 09:31:17')
                                                                     ))
            # Se pasa valores vacios y lista vacias 
            self.conexion.__instancia_personaje_completo__(consulta=None)
            self.conexion.__instancia_personaje_completo__(consulta=[])
            self.conexion.__instancia_personaje_completo__(consulta=[None])
            

    # @unittest.SkipTest
    @priorizar_test(22)
    def test_22__instancia_cuenta_completa__(self):
        '''
        Acción
        ------
        Retorna una lista que contiene una o mas Cuentas con TODAS las propiedades la misma

        Funcionamiento esperado:
        -------
        Correcto retorna de una lista de Cuentas
        '''
        def comprobar_lista(CANT_ESPERADA:int):
            self.assertIsInstance(LIST_CTA, list)
            self.assertEqual(len(LIST_CTA), CANT_ESPERADA)
        # Se crean 5 Cuentas con 2 Personajes c/u si hay menos de 3 
        # cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
        #                                                       MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.OFFLINE)

        nombre_de_test('Test: __instancia_cuenta_completa__')

        # Caso I - Se retorna una Cuenta
        cuenta_aleatoria = self.conexion.cursor.execute(f'SELECT * FROM {tbl.TBL_CUENTA.value} ORDER BY RANDOM() LIMIT 1').fetchall()

        # Se obtiene una lista con una Cuenta en su interior
        LIST_CTA = self.conexion.__instancia_cuenta_completa__(consulta=cuenta_aleatoria)

        # Se verifica que se recibio una lista con un elemento
        comprobar_lista(CANT_ESPERADA=1)

        # Se verifica que el elemento de la lista es una Cuenta
        self.verificar_estado_cuenta_db(cuenta=LIST_CTA[0])

        # Caso II - Se retorna 3 Cuentas
        CONSULTA_DB = self.conexion.cursor.execute(f'SELECT * FROM {tbl.TBL_CUENTA.value} LIMIT 3')
        cuenta_aleatoria = CONSULTA_DB.fetchall()

        # Se obtiene una lista con 3 Cuentas en su interior
        LIST_CTA = self.conexion.__instancia_cuenta_completa__(consulta=cuenta_aleatoria)
        # Se verifica que se recibio una lista con un elemento
        comprobar_lista(CANT_ESPERADA=3)

        # Se verifica que el elemento de la lista es una Cuenta
        self.verificar_estado_cuenta_db(cuenta=LIST_CTA[0])
        self.verificar_estado_cuenta_db(cuenta=LIST_CTA[1])
        self.verificar_estado_cuenta_db(cuenta=LIST_CTA[2])

        # Caso III - Casos erroneos
        with self.assertRaises(ValueError):
            # Se pasa una tupla en vez de lista
            self.conexion.__instancia_cuenta_completa__(consulta=CONSULTA_DB)
            # Se pasa una lista de una Cuenta pero que le falta los campo id_cuenta y usuario
            self.conexion.__instancia_cuenta_completa__(consulta=list(('Matias_Alvarez_DE', 
                                                                       'Online', 0, '92632df7-a3bb-47f0-873b-607244af7fae', '2edc5660-3e84-4532-b998-7c1d0cf12dad', 
                                                                       '412c1bc9-37c3-4ece-98d9-8d6a0f132c09', None, None, 3, 0, '2024-02-16 19:25:25', '2024-08-24 20:19:20', '2024-08-25 07:37:51', None)))
            # Se pasa valores vacios y lista vacias 
            self.conexion.__instancia_cuenta_completa__(consulta=None)
            self.conexion.__instancia_cuenta_completa__(consulta=[])
            self.conexion.__instancia_cuenta_completa__(consulta=[None])

    
    # @unittest.SkipTest
    @priorizar_test(23)
    def test_23_get_cuenta_por_id(self):
        '''
        Acción
        ------
        Obtener un objeto Cuenta basado en su ID con la información de la base de datos.

        Parámetros
        ------
        Algunos casos se utilizará el parámetro con_personaje=True.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta un objeto Cuenta con los correspondientes valores del mismo de la base de datos.
        Requerimientos:
            + En los casos que se utiliza con_personaje=True debe retornarse una Cuenta que contiene en su correspondiente slot el objeto Personaje de ese slot;
                caso contrario cada slot contendrá su correspondiente ID de Personaje asociado a ese slot. 
        '''
        nombre_de_test('Test: get_cuenta_por_id')

        # Se obtiene la cantidad de cuentas de la base de datos
        cantidad_cuentas = self.conexion.cursor.execute(f"SELECT COUNT(*) FROM tbl_cuenta WHERE estado != '{st.DELETE.value}'").fetchone()[0]
        
        # Si hay pocas Cuentas
        if cantidad_cuentas < 3: 
            # Se crean 5 Cuentas con dos personajes cada una
            for _ in range(0, 5):
                cta = c.Cuenta(fake_data=True, estado=st.OFFLINE)
                pj_1 = p.Personaje(fake_data=True, estado=st.OFFLINE, ban=0)
                pj_2 = p.Personaje(fake_data=True, estado=st.OFFLINE, ban=0)
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))
            cantidad_cuentas += 5

        for _ in range(0, cantidad_cuentas):
            id_aleatorio = self.conexion.get_id_cuenta_aleatoria(online=False)
            # Caso I : Se verifica obtener una Cuenta aleatoria y que sus slot de Personaje sean ID correspondiente al mismo
            cta_caso_1 = self.conexion.get_cuenta_por_id(id_cuenta=id_aleatorio, con_personaje=False)
            
            # Caso II : Se verifica obtener una Cuenta aleatoria y que sus slot de Personajes sean los objectos asociados al mismo
            cta_caso_2 = self.conexion.get_cuenta_por_id(id_cuenta=id_aleatorio, con_personaje=True)

            # Se verifica el Caso 1
            self.verificar_estado_cuenta_db(cuenta=cta_caso_1)

            # # Se verifica el Caso 2
            self.verificar_estado_cuenta_db(cuenta=cta_caso_2)


    # @unittest.SkipTest
    @priorizar_test(24)
    def test_24_get_personaje_aleatorio(self):
        '''
        Acción
        ------
        Obtener un objeto Personaje aleatorio de la base de datos.
        
        Parámetros
        ------
        Se utilizará disintos valores de id_cuenta (None, Id y objeto Cuenta).
        Se utilizará disintos valores de online (True y False).
        Se utilizará disintos valores de limit.

        Funcionamiento esperado:
        -------
        Correcta obtención de objeto de tipo Personaje con los requerimientos pedidos.
        Al utilizar un id_cuenta (str y objeto Cuenta) se retornará un Personaje aleatorio de la misma o None si no existe.
        Al no utilizar un id_cuenta retornará un Personaje aleatorio.
        El parámetro Online especifica si la busqueda aleatoria debe filtar por el estado de sesión.
        Si limit es igual a 1 entonces se devolverá un Personaje en vez de una lista de Personajes.
        Si limit es menor o igual a 0 no no es una instancia de entero entonces limit tendrá el valor 1.
        '''
        nombre_de_test('Test: get_personaje_aleatorio')

        # Se crean 5 Cuentas con 2 Personajes c/u si hay menos de 3 
        # El estado Online es para la Cuenta y el primer Personaje
        cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
                                                              MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.ONLINE)

        ## Caso I - Se obtiene un Personaje Aleatorio sin pasar una Cuenta
        # Caso IA - Estado = Offline
        PJ_OFF = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=False, limit=1)
        # Se verifica que es un Personaje y su estado de sesión
        self.verificar_estado_sesion_personaje(PJ_OFF, estado=st.OFFLINE)

        # Caso IB - Estado = Online
        while True: # En caso que no haya un PJ Online debe crearse
            PJ_ON = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=True, limit=1)

            if PJ_ON is None:
                cta = c.Cuenta(fake_data=True, ban=0, estado=st.ONLINE)
                pj_ = p.Personaje(fake_data=True, ban=0, estado=st.ONLINE, cuenta=cta, agregar_objeto='id')
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
                self.assertTrue(self.conexion.set_personaje(personaje=pj_, cuenta=cta))

            self.verificar_estado_sesion_personaje(PJ_ON, estado=st.ONLINE)
            break

        # Caso II - Se obtiene un Personaje Aleatorio de una Cuenta
        
        # Caso IIA - Estado = Offline, Cuenta CON PERSONAJE
        ID_CUENTA = PJ_OFF.get_id_cuenta() # Se utiliza la Cuenta ya que se sabe que contiene al menos un PJ

        CTA_CON_PJS = self.conexion.get_cuenta_por_id(ID_CUENTA) # Se obtiene la Cuenta
        LIST_IDS_PJS = CTA_CON_PJS.get_list_personaje(solo_id=True) # Se obtiene los IDs de los PJS asociados

        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=CTA_CON_PJS, online=False, limit=1)  # Se obtiene un PJ aleatorio de la Cuenta

        # Se verifica el PJ
        self.verificar_estado_sesion_personaje(PJ, estado=st.OFFLINE)
        # Se verifica que el ID este adentro de la lista de PJs asociados a la Cuenta
        self.assertTrue(PJ.get_id_personaje() in LIST_IDS_PJS)

        # Caso IIB - Estado = Online, Cuenta CON PERSONAJE
        ID_CUENTA = PJ_ON.get_id_cuenta() # Se utiliza la Cuenta ya que se sabe que contiene al menos un PJ (ONLINE)

        CTA_CON_PJS = self.conexion.get_cuenta_por_id(ID_CUENTA) # Se obtiene la Cuenta
        LIST_IDS_PJS = CTA_CON_PJS.get_list_personaje(solo_id=True) # Se obtiene los IDs de los PJS asociados

        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=CTA_CON_PJS, online=True, limit=1)  # Se obtiene un PJ aleatorio de la Cuenta

        # Se verifica el PJ
        self.verificar_estado_sesion_personaje(PJ, estado=st.ONLINE)
        # Se verifica que el ID este adentro de la lista de PJs asociados a la Cuenta
        self.assertTrue(PJ.get_id_personaje() in LIST_IDS_PJS)

        # Caso IIC - Estado = Online, Cuenta SIN PERSONAJE
        CONSULTA_DB_CTA_SIN_PJS = self.conexion.cursor.execute(f"SELECT * FROM {tbl.TBL_CUENTA.value} WHERE estado = '{st.ONLINE.value}' AND cant_personajes = 0 ORDER BY RANDOM() LIMIT 1").fetchall()
        CTA_SIN_PJS = self.conexion.__instancia_cuenta_completa__(CONSULTA_DB_CTA_SIN_PJS)[0]
        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=CTA_SIN_PJS, online=True, limit=1)  # Se obtiene un PJ aleatorio de la Cuenta
        self.assertIsNone(PJ)

        # Caso III - Se obtienen varios (3) Personajes Aleatorios

        PJS_OFF = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=False, limit=3)
        self.assertIsInstance(PJS_OFF, list)
        self.assertEqual(len(PJS_OFF), 3)
        self.verificar_estado_sesion_personaje(PJS_OFF[0], estado=st.OFFLINE)
        self.verificar_estado_sesion_personaje(PJS_OFF[1], estado=st.OFFLINE)
        self.verificar_estado_sesion_personaje(PJS_OFF[2], estado=st.OFFLINE)

        # CASO IV - Pasajes erroneos
        # No se pasa id_cuenta Válido (se espera un PJ aleatorio)
        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=object(), online=False, limit=1)
        self.verificar_estado_sesion_personaje(PJ, estado=st.OFFLINE)

        # No se pasa un estado valido (se espera un PJ aleatorio OFFLINE)
        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=None, limit=1)
        self.verificar_estado_sesion_personaje(PJ, estado=st.OFFLINE)

        # limit invalido (se espera un limit 1)
        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=False, limit='MATIAS_ALVAREZ_DATA_ENGINEERING')
        self.verificar_estado_sesion_personaje(PJ, estado=st.OFFLINE)
        PJ = self.conexion.get_personaje_aleatorio(id_cuenta=None, online=False, limit=None)
        self.verificar_estado_sesion_personaje(PJ, estado=st.OFFLINE)


    # @unittest.SkipTest
    @priorizar_test(25)
    def test_25_get_list_personaje_segun_raza(self):
        '''
        Acción
        ------
        Obtener uno o varios objetos Personajes según una o varias Razas especificadas.
        
        Parámetros
        ------
        Se utilizarán distintos valores de limit para determinar la cantidad de resultados.
        Se pasará el parámetro online con los valores True o False
        Se pasará el parámetro raza con tipos de datos de Character o tupla de Character.
        Se pasara el parámetro aleatorio con los valores True o False.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta la cantidad especificada de Personajes según la o las razas especificadas.

        Nota:
        Si se desea buscar una sola raza entonces debe pasarse la raza del tipo Character a buscar.
        Si bien se intenta obtener varios registros puede darse algun caso que alguna raza no tenga la cantidad especificada.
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
        def testear_caso(obj:list[p.Personaje|None]|p.Personaje, estado:st, raza_esperada:ch|None=None, cantidad_esperada:int=None):
            if isinstance(obj, list):
                CANT_ELEM = len(obj)

                # Puede que la cantidad de Personajes en ese mapa no sea la esperada (por ejemplo limit=2)
                # ya que puede que no se hayan creado (puede pasar cuando se aleatoriza los mapas y hay pocos Personajes creados por la cantidad de test)
                if CANT_ELEM < cantidad_esperada:
                    # Se verifica la cantidad que hay en la base de datos
                    CANT_ELEM_DB = self.conexion.cursor.execute(f"SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{estado.value}' AND raza = '{raza_esperada.value}'").fetchone()[0]
                    # y si el método retorno una lista con esa cantidad
                    self.assertEqual(CANT_ELEM, CANT_ELEM_DB)

                else: # Caso contrario se verifica si trajo exactamente la cantidad pedida
                    self.assertEqual(CANT_ELEM, cantidad_esperada)
            else:
                obj = [obj]

            for PJ in obj:
                # Se verifica la coherencia con la base de datos
                self.verificar_estado_personaje_en_db(PJ)
                # Si se paso una raza como objetivo
                if raza_esperada is not None:
                    # Se verifica que sea la obtenida
                    self.assertEqual(PJ.get_raza(), raza_esperada)
                # Se verifica el estado de sesión
                self.assertEqual(PJ.get_estado(), estado)

        nombre_de_test('Test: get_list_personaje_segun_raza')

        # Se obtiene la cantidad de DK que hay Online y Offline
        cantidad_de_dk_off = self.conexion.cursor.execute(f'SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value} WHERE estado = "{st.OFFLINE.value}" and raza = "{ch.DARK_KNIGHT.value}"').fetchone()[0]
        cantidad_de_dk_on = self.conexion.cursor.execute(f'SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value} WHERE estado = "{st.ONLINE.value}" and raza = "{ch.DARK_KNIGHT.value}"').fetchone()[0]

        # Si no hay la cantidad mínima se crea
        if cantidad_de_dk_off < 2 or cantidad_de_dk_on < 2:
            for _ in range(0, 3):
                cta = c.Cuenta(fake_data=True, estado=st.ONLINE)
                self.assertTrue(self.conexion.set_cuenta(cuenta=cta))

                if cantidad_de_dk_on < 2:
                    pj_on  = p.Personaje(fake_data=True, estado=st.ONLINE, raza=ch.DARK_KNIGHT, cuenta=cta, agregar_objeto='id')
                    self.assertTrue(self.conexion.set_personaje(pj_on, cuenta=cta))
                    cantidad_de_dk_on += 1 

                if cantidad_de_dk_off < 2:
                    pj_off = p.Personaje(fake_data=True, estado=st.OFFLINE, raza=ch.DARK_KNIGHT, cuenta=cta, agregar_objeto='id')
                    self.assertTrue(self.conexion.set_personaje(pj_off, cuenta=cta))
                    cantidad_de_dk_off += 1 
                    
        # CASO I - limit 1 
        # Offline
        PJ = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=False, aleatorio=True, limit=1)
        testear_caso(PJ, estado=st.OFFLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=None)

        # Online
        PJ = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=True, aleatorio=True, limit=1)
        testear_caso(PJ, estado=st.ONLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=None)

        # Caso II - LIMIT 2
        # Offline
        LIST_PJS = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=False, aleatorio=True, limit=2)
        testear_caso(LIST_PJS, estado=st.OFFLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=2)

        # Online
        LIST_PJS = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=True, aleatorio=True, limit=2)
        testear_caso(LIST_PJS, estado=st.ONLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=2)

        # Caso III Limit None
        LIST_PJS = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=True, aleatorio=True, limit=None)
        testear_caso(LIST_PJS, estado=st.ONLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=cantidad_de_dk_on)

        LIST_PJS = self.conexion.get_list_personaje_segun_raza(raza=ch.DARK_KNIGHT, online=False, aleatorio=True, limit=None)
        testear_caso(LIST_PJS, estado=st.OFFLINE, raza_esperada=ch.DARK_KNIGHT, cantidad_esperada=cantidad_de_dk_off)

    
    # @unittest.SkipTest
    @priorizar_test(26)
    def test_26_get_list_personajes_mismo_mapa(self):
        '''
        Acción
        ------
        Obtener uno o varios objetos Personajes que se encuentran en un mismo mapa.

        Parámetros
        -------
        Se utilizará distintos valores de limit para obtener distintas cantidades de Personajes.
        Se utilizara distintos valores de mapas para encontrar Personajes en un mapa especificado.

        Funcionamiento esperado:
        -------
        Obtener de forma correcta todos los Personajes (Online) que se encuentren en un mismo mapa.
        Si no se especifica un mapa se devolverá un mapa random.
        Si limit es igual a 1 entonces se devolverá un Personaje en vez de una lista que contiene Personajes.
        Si limit es None se devolverá todos los Personajes que se encuentren en el mismo mapa.
        '''
        def testear_casos(objeto:list[p.Personaje], mapa_esperado=None, elementos_esperado=None):

            if isinstance(objeto, list):
                self.assertEqual(len(objeto), elementos_esperado)
            else:
                objeto = [objeto]

            if isinstance(mapa_esperado, Maps):
                mapa_esperado = mapa_esperado.value
            elif mapa_esperado is not None:
                Maps.obtener_enum_por_valor(mapa_esperado) #En caso que no exista el Mapa lanzará ValueError

            # aunque no se haya pasado el parámetro mapa_eserado se verifica que todos los PJS tengan el mismo mapa
            MAPA_DEL_PJ_INICIAL = None

            for pj in objeto:
                # Se almacena la información del mapa del primer PJ
                if MAPA_DEL_PJ_INICIAL is not None:
                    if MAPA_DEL_PJ_INICIAL != pj.get_ubicacion().value:
                        raise ValueError(f'ERROR ::: Se esperaba el Mapa: {MAPA_DEL_PJ_INICIAL} pero se obtuvo: {pj.get_ubicacion()}. El ID es: {pj.get_id_personaje()}')
                else:
                    MAPA_DEL_PJ_INICIAL = pj.get_ubicacion().value

                # Se verifica el estado del objeto con la información de la base de datos
                self.verificar_estado_personaje_en_db(pj=pj)

                # Si se paso un Mapa se verifica que el personaje se encuentre en el
                if mapa_esperado is not None:
                    self.assertEqual(pj.get_ubicacion().value, mapa_esperado)

                self.assertTrue(pj.esta_online())
               
        nombre_de_test('Test: get_list_personajes_mismo_mapa')

        for i in range(1, 13):
            MAPA_ASIGNADO = Maps.LORENCIA if i % 2 == 0 else Maps.ARENA
            cta = c.Cuenta(fake_data=True, estado=st.ONLINE, ban=0)

            pj_1 = p.Personaje(fake_data=True, estado=st.ONLINE, ubicacion=MAPA_ASIGNADO, nivel=400, 
                            cuenta=cta, agregar_objeto='id')
            
            pj_2 = p.Personaje(fake_data=True, estado=st.OFFLINE, ubicacion=MAPA_ASIGNADO, nivel=400, 
                               cuenta=cta, agregar_objeto='id')

            self.assertTrue(self.conexion.set_cuenta(cuenta=cta))
            self.assertTrue(self.conexion.set_personaje(personaje=pj_1, cuenta=cta))
            self.assertTrue(self.conexion.set_personaje(personaje=pj_2, cuenta=cta))

        # Cantidad de PJ en mapas a probar
        cant_pj_en_lorencia = self.conexion.cursor.execute(f"SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{st.ONLINE.value}' AND ubicacion = '{Maps.LORENCIA.value}'").fetchone()[0]
        cant_pj_en_arena = self.conexion.cursor.execute(f"SELECT COUNT(*) FROM {tbl.TBL_PERSONAJE.value} WHERE estado = '{st.ONLINE.value}' AND ubicacion = '{Maps.ARENA.value}'").fetchone()[0]

        # # # Caso I - Limit 1 
        PJ = self.conexion.get_list_personajes_mismo_mapa(mapa=Maps.LORENCIA, limit=1)
        testear_casos(PJ, mapa_esperado=Maps.LORENCIA, elementos_esperado=None)

        PJ = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=1)
        testear_casos(PJ, mapa_esperado=None, elementos_esperado=None)

        # Caso II - Limit 2  
        LIST_PJ = self.conexion.get_list_personajes_mismo_mapa(mapa=Maps.ARENA, limit=2)
        LIST_PJ_RND = self.conexion.get_list_personajes_mismo_mapa(mapa=None, limit=2)
        testear_casos(LIST_PJ, mapa_esperado=Maps.ARENA, elementos_esperado=2)
        testear_casos(LIST_PJ_RND, mapa_esperado=None, elementos_esperado=2)
        
        # # Caso III - Limit 3
        LIST_PJ = self.conexion.get_list_personajes_mismo_mapa(mapa=Maps.LORENCIA, limit=3)
        testear_casos(LIST_PJ, mapa_esperado=Maps.LORENCIA,elementos_esperado=3)
        
        # Caso IV - Limit None 
        LIST_ALL_PJ = self.conexion.get_list_personajes_mismo_mapa(mapa=Maps.LORENCIA, limit=None)
        testear_casos(LIST_ALL_PJ, mapa_esperado=Maps.LORENCIA,elementos_esperado=cant_pj_en_lorencia)


    # @unittest.SkipTest
    @priorizar_test(27)
    def test_27_get_list_todas_las_cuentas(self):
        '''
        Acción
        ------
        Retorna una lista que contiene todas las cuentas creadas.

        Funcionamiento esperado:
        -------
        '''
        def testear_casos(cuentas_obtenidas:list, cuentas_totales:int):
            self.assertIsInstance(cuentas_obtenidas, list)
            self.assertIsInstance(cuentas_obtenidas[0], c.Cuenta)
            self.assertEqual(len(cuentas_obtenidas), cuentas_totales)

        nombre_de_test('Test: get_list_todas_las_cuentas')

        cuentas_obtenidas = self.conexion.get_list_todas_las_cuentas()
        cuentas_en_db = self.cantidad_de_cuentas_persistidas()

        # Si no existieran Cuentas persistidas
        if cuentas_en_db == 0:
            testear_casos(cuentas_obtenidas, cuentas_en_db)

            # Se crean 5 Cuentas con 2 Personajes c/u si hay menos de 3 
            # El estado Online es para la Cuenta y el primer Personaje
            cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
                                                                MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.ONLINE)
            
            testear_casos(cuentas_obtenidas=cantidad_cuentas, cuentas_totales=5)
        else:
            testear_casos(cuentas_obtenidas=cuentas_obtenidas, cuentas_totales=cuentas_en_db)
        

    # @unittest.SkipTest
    @priorizar_test(28)
    def test_28_get_list_cuenta_aleatoria(self):
        '''
        Acción
        ------
        Retorna una lista de cuentas aleatorias.

        Casos
          I : Con estado Offline y Online y solo ID de Personajes (con_personaje = False). Limit 1
          II : Con estado Offline y Online y con Personajes (con_personaje = True). Limit 1
          III : 3 Cuentas (Online y Offline)

        Funcionamiento esperado:
        -------
        Correcto retorno con las especificaciones pedidas.
        Si limit es uno se retorna la Cuenta, si es superior entonces retorna una lista con Cuentas en su interior.
        El parámetro con_personaje True debe devolver en los slot de las Cuentas un objeto PERSONAJE, caso contrario solo su id de personaje.
        '''
        def verificar_objeto_personaje_en_cuenta(CTA_OFF:c.Cuenta, CTA_ON:c.Cuenta):
            '''
            Se verifica que en los slot de personajes de la Cuentas pasadas contengan objeto Personaje.
            Verifica que también haya la cantidad de personajes asociados a la Cuenta.
            '''
            cant_pj_off = CTA_OFF.personajes_creados()
            cant_pj_on = CTA_ON.personajes_creados()

            for cant_pj, cta in [(cant_pj_off, CTA_OFF), (cant_pj_on, CTA_ON)]:
                slot = 1
                while slot<6:
                    # Se obtiene el Personaje del slot especificado
                    PJ = cta.get_personaje(slot=slot, solo_id=False)
                    slot += 1
                    # Si hay PJ
                    if PJ is not None:
                        cant_pj -= 1
                        # Debe ser un objeto Personaje
                        self.assertIsInstance(PJ, p.Personaje)
                    # Se comprueba que no haya más Personaje de los pensados
                    if slot == 6 and cant_pj != 0:
                        self.assert_(True, msg='ERROR ::: Hay mas pjs de los detectado!')


        def testear_casos(CTA_OFF:c.Cuenta, CTA_ON:c.Cuenta, con_personaje=False):
            # Se verifica el estado de sesion de la Cuenta
            self.assertFalse(CTA_OFF.esta_online())
            self.assertTrue(CTA_ON.esta_online())

            # Se verifica que el estado interno de la Cuenta sea el mismo que el de la base de datos
            self.verificar_estado_cuenta_db(CTA_OFF)
            self.verificar_estado_cuenta_db(CTA_ON)

            if con_personaje:
                # Se verfica que en los slot asociados a la Cuenta sean objeto Personaje
                verificar_objeto_personaje_en_cuenta(CTA_OFF, CTA_ON)


        nombre_de_test('Test: get_list_cuenta_aleatoria')

        # Se crean 5 Cuentas con 2 Personajes c/u si hay menos de 3 
        # El estado Online es para la Cuenta y el primer Personaje
        cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
                                                            MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.ONLINE)

        # Caso I (solo ID de Personaje en los slot)
        CTA_OFF = self.conexion.get_list_cuenta_aleatoria(online=False, limit=1, con_personaje=False)
        CTA_ON = self.conexion.get_list_cuenta_aleatoria(online=True, limit=1, con_personaje=False)
        testear_casos(CTA_OFF, CTA_ON, con_personaje=False)

        # Caso II (objeto Personaje en los slot)
        CTA_OFF = self.conexion.get_list_cuenta_aleatoria(online=False, limit=1, con_personaje=True)
        CTA_ON = self.conexion.get_list_cuenta_aleatoria(online=True, limit=1, con_personaje=True)

        # Se intenta con varios intentos conseguir Cuentas con Personaje
        for caso in range(0,8):
            if CTA_OFF is None or CTA_OFF.personajes_creados() == 0:
                CTA_OFF = self.conexion.get_list_cuenta_aleatoria(online=False, limit=1, con_personaje=True)

            if CTA_ON is None or CTA_ON.personajes_creados() == 0:
                CTA_ON = self.conexion.get_list_cuenta_aleatoria(online=True, limit=1, con_personaje=True)

            if CTA_OFF.personajes_creados() > 0 and CTA_ON.personajes_creados() > 0:
                break

        if not (CTA_OFF.personajes_creados() > 0 and CTA_ON.personajes_creados() > 0):
            # Se crean Cuentas Online con dos Personaje y uno de ellos Online
            nueva_cantidad = self.crear_cuentas_si_es_necesario(MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.ONLINE)
            # Se crean Cuentas Offline con dos Personaje Offline
            self.crear_cuentas_si_es_necesario(cantidad_cuentas=nueva_cantidad, MINIMA_CANTIDAD_NECESARIA=nueva_cantidad+3, CREAR=5, ESTADO=st.OFFLINE)
            
            if CTA_OFF is None:
                CTA_OFF = self.conexion.get_list_cuenta_aleatoria(online=False, limit=1, con_personaje=True)

            if CTA_ON is None:
                CTA_ON = self.conexion.get_list_cuenta_aleatoria(online=True, limit=1, con_personaje=True)

        testear_casos(CTA_OFF, CTA_ON, con_personaje=True)

        # Caso III
        LIST_CTA_OFF = self.conexion.get_list_cuenta_aleatoria(online=False, limit=3, con_personaje=True)
        LIST_CTA_ON = self.conexion.get_list_cuenta_aleatoria(online=True, limit=3, con_personaje=True)
        self.assertIsInstance(LIST_CTA_OFF, list)
        self.assertIsInstance(LIST_CTA_ON, list)
        self.assertEqual(len(LIST_CTA_OFF), 3)
        self.assertEqual(len(LIST_CTA_ON), 3)

        for CTA_OFF, CTA_ON in zip(LIST_CTA_OFF, LIST_CTA_ON):
            testear_casos(CTA_OFF, CTA_ON, con_personaje=True)


    # @unittest.SkipTest
    @priorizar_test(29)
    def test_29_get_list_cuenta_online_sin_jugar_aleatoria(self):
        '''
        Acción
        ------
        Obtención de cuentas online que no esten usando ningún Personaje.
        CASOS:
            I) Se obtiene una única Cuenta ONLINE que no esta jugando y en sus slot asociados contiene ID de Personaje (limit=1, con_personaje=False)
            II) Se obtiene una única Cuenta ONLINE que no esta jugando y en sus slot asociados contiene OBJETO Personaje (limit=1, con_personaje=True)
            III) Se obtienen 6 Cuentas ONLINE que no esta jugando donde 3 contendrá OBJETO Personaje en su slots y 3 contrendrá solo su ID.

        Funcionamiento esperado:
        -------
        Correcto retorno de una o varias Cuentas con estado ONLINE y que no este usando ningún personaje.
        Obtener una Cuenta si limit es 1 ó menor.
        Obtener una lista de Cuentas si limit es mayor a 1.
        Obtener la Cuenta con objet personaje o con el id del personaje, según se solicite.
        '''
        def testear_casos(CTA_ON:c.Cuenta, con_personaje:bool=False):
            self.assertTrue(CTA_ON.esta_online())
            self.assertFalse(CTA_ON.esta_jugando())
            self.verificar_estado_cuenta_db(CTA_ON, CONSULTA_DB=None, se_esperan_pjs_eliminados=False)

            if con_personaje:
                # Se verifica que todos los slot son de tipo Personaje
                self.verificar_que_los_slot_contiene_objeto_personaje(CTA_ON)

        nombre_de_test('Test: get_list_cuenta_online_sin_jugar_aleatoria')

        # Se crean 5 Cuentas con 2 Personajes c/u si hay menos de 3 
        # El estado Online es para la Cuenta únicamente
        cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
                                                            MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.OFFLINE, SOLO_CUENTA_ONLINE=True)
        
        # Caso I
        CTA_ON_SIN_PJ = self.conexion.get_list_cuenta_online_sin_jugar_aleatoria(con_personaje=False, limit=1)
        testear_casos(CTA_ON_SIN_PJ, con_personaje=False)

        # Caso II
        CTA_ON_CON_PJ = self.conexion.get_list_cuenta_online_sin_jugar_aleatoria(con_personaje=True, limit=1)
        testear_casos(CTA_ON_CON_PJ, con_personaje=True)

        # Caso III
        LIST_CTA_ON_SIN_PJ = self.conexion.get_list_cuenta_online_sin_jugar_aleatoria(con_personaje=False, limit=3)
        LIST_CTA_ON_CON_PJ = self.conexion.get_list_cuenta_online_sin_jugar_aleatoria(con_personaje=True, limit=3)
        self.assertIsInstance(LIST_CTA_ON_CON_PJ, list)
        self.assertIsInstance(LIST_CTA_ON_SIN_PJ, list)
        self.assertEqual(len(LIST_CTA_ON_CON_PJ), 3)
        self.assertEqual(len(LIST_CTA_ON_SIN_PJ), 3)

        for CTA_SIN_PJ, CTA_CON_PJ in zip(LIST_CTA_ON_SIN_PJ,LIST_CTA_ON_CON_PJ):
            testear_casos(CTA_SIN_PJ, con_personaje=False)
            testear_casos(CTA_CON_PJ, con_personaje=True)

        
    # @unittest.SkipTest
    @priorizar_test(30)
    def test_30_get_list_cuentas_online(self):
        '''
        Acción
        ------
        Se obtiene una LISTA con uno o mas Cuentas que se encuentras Online.

        Funcionamiento esperado:
        -------
        Obtener una lista con una o más Cuentas.
        Algunas Cuentas debe contener en los slot asociados a Personaje si se especifico con con_personaje=True.
        Si limit es 0 entonces debe obtenr todas las Cuentas Online.
        '''

        def testear_casos(lista_de_cuentas:list, cant_cuentas_esperadas:int, con_personaje:bool=False):
            self.assertIsInstance(lista_de_cuentas, list)
            self.assertEqual(len(lista_de_cuentas), cant_cuentas_esperadas)

            for CTA_ON in lista_de_cuentas:
                self.assertTrue(CTA_ON.esta_online())
                self.verificar_estado_cuenta_db(CTA_ON)

                if con_personaje:
                    # Se verifica que todos los slot son de tipo Personaje
                    self.verificar_que_los_slot_contiene_objeto_personaje(CTA_ON)

        nombre_de_test('Test: get_list_cuentas_online')

        cantidad_cuentas = self.crear_cuentas_si_es_necesario(cantidad_cuentas=self.cantidad_de_cuentas_persistidas(), 
                                                            MINIMA_CANTIDAD_NECESARIA=3, CREAR=5, ESTADO=st.OFFLINE, SOLO_CUENTA_ONLINE=True)
        
        # Caso I - Una lista con una única Cuenta donde sus slot contienen el id de personaje
        LIST_CTA_SIN_PJ = self.conexion.get_list_cuentas_online(limit=1, con_personaje=False)
        testear_casos(lista_de_cuentas=LIST_CTA_SIN_PJ, cant_cuentas_esperadas=1, con_personaje=False)
        
        # Caso II - Una lista con una única Cuenta donde sus slot contienen Objeto Personaje
        LIST_CTA_CON_PJ = self.conexion.get_list_cuentas_online(limit=1, con_personaje=True)
        testear_casos(lista_de_cuentas=LIST_CTA_CON_PJ, cant_cuentas_esperadas=1, con_personaje=True)

        # Casi III - Una lista con 3 Cuentas
        LIST_CTA_ON_SIN_PJ = self.conexion.get_list_cuentas_online(limit=3, con_personaje=False)
        LIST_CTA_ON_CON_PJ = self.conexion.get_list_cuentas_online(limit=3, con_personaje=True)

        testear_casos(lista_de_cuentas=LIST_CTA_ON_SIN_PJ, cant_cuentas_esperadas=3, con_personaje=False)
        testear_casos(lista_de_cuentas=LIST_CTA_ON_CON_PJ, cant_cuentas_esperadas=3, con_personaje=True)

        # Caso IV - Todas las Cuentas Online
        cantidad_cuentas_online = self._cantidad_por_estado_de_sesion_(tabla=tbl.TBL_CUENTA, estado=st.ONLINE, comparador='==')
        LIST_CTA_ON_SIN_PJ = self.conexion.get_list_cuentas_online(limit=None, con_personaje=False)
        LIST_CTA_ON_CON_PJ = self.conexion.get_list_cuentas_online(limit=None, con_personaje=True)

        testear_casos(lista_de_cuentas=LIST_CTA_ON_SIN_PJ, cant_cuentas_esperadas=cantidad_cuentas_online, con_personaje=False)
        testear_casos(lista_de_cuentas=LIST_CTA_ON_CON_PJ, cant_cuentas_esperadas=cantidad_cuentas_online, con_personaje=True)


if __name__ == '__main__':
    print(f'[Iniciando TEST para Driver]')
    print(f'Recuerde: Pueden aparecer leyendas de tipo "ERROR ::: ..." pero pueden ser parte de los casos que se esperan que fallen')
    print(f'Lo importante es que pasen los TEST sin fallas, si aparece FAIL o ERROR se encontrará con que el método no esta funcionando según lo planeado')
    print()
    sleep(1)
    unittest.TextTestRunner().run(TestDriver.suite())