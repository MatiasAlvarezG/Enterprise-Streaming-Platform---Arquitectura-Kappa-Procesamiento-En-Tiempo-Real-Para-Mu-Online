from sys import path
from os.path import abspath, join, dirname
import unittest

path.insert(0, abspath(join(dirname(__file__), '../../..'))) 
import project_root
from src.GameObjects.Cuenta import Cuenta
from src.GameObjects.Personaje import Personaje
from src.ServerManager.ServerManager import ServerManager 


class TestServerManager(unittest.TestCase):


    def verificar_agregado_exitoso_a_cache_para_cuenta(self, cuenta):
        '''Se verifica que se agrego una Cuenta al cache de forma exitosa.'''
        # Se verifica que realmente haya sido agregado a la estructura
        self.assertIn(cuenta.get_id_cuenta(), self.server_manager._cuentas)
        # Se verifica que no fue agregado a la estructura de almacenamiento para Personajes
        self.assertNotIn(cuenta.get_id_cuenta(), self.server_manager._personajes)


    def verificar_agregado_exitoso_a_cache_para_personaje(self, personaje):
        '''Se verifica que se agregó un Personaje al cache de forma exitosa.'''
        # Se verifica que realmente haya sido agregado a la estructura
        self.assertIn(personaje.get_id_personaje(), self.server_manager._personajes)
        # Se verifica que no fue agregado a la estructura de almacenamiento para Cuentas
        self.assertNotIn(personaje.get_id_personaje(), self.server_manager._cuentas)


    def setUp(self):
        self.server_manager = ServerManager()


    # @unittest.SkipTest
    def test_agregar_objeto_a_cache_cuenta(self):
        '''
        Test para probar el método agregar_objeto_a_cache
        
        Acción
        ------
        Caso I
            Se agregan 15 cuentas al caché.

        Caso II
            Se crea una Cuenta y se agrega dos veces.

        Funcionamiento Esperado
        ------
        Se espera que la cuenta se agregue correctamente y el método retorne True.
        En caso que una Cuenta ya existe no es nuevamente agregada y el método retorna False.
        '''
        def testear_caso(cuenta):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''

            # Se agrega correctamente la cuenta
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(cuenta))
            self.verificar_agregado_exitoso_a_cache_para_cuenta(cuenta)


        # Caso I - Se crean 15 Cuentas
        for i in range(1, 16):
            cuenta = Cuenta(fake_data=True, ban=0)
            testear_caso(cuenta)
            self.assertEqual(len(self.server_manager._cuentas), i)

        # Caso II - Se crea otra Cuenta y se agrega dos veces
        cuenta = Cuenta(fake_data=True, ban=0)

        # Se agrega por primera vez
        testear_caso(cuenta)
        # Se verifica que aumentó en 1 la cantidad
        self.assertEqual(len(self.server_manager._cuentas), 16)

        # Se agrega por segunda vez
        self.assertFalse(self.server_manager.agregar_objeto_a_cache(cuenta))
        # Se verifica que aún sigue existiendo
        self.assertIn(cuenta.get_id_cuenta(), self.server_manager._cuentas)
        # Se verifica que no aumentó la cantidad
        self.assertEqual(len(self.server_manager._cuentas), 16)
        

    # @unittest.SkipTest
    def test_agregar_objeto_a_cache_personaje(self):
        '''
        Test para probar el método agregar_objeto_a_cache

        Acción
        ------
        Caso I
            Se agregan 15 personajes al caché.

        Caso II
            Se crea un personaje y se agrega dos veces.

        Funcionamiento Esperado
        ------
        Se espera que el personaje se agregue correctamente y el método retorna True.
        En caso que un personaje ya existe no es nuevamente agregada y el método retorna False.
        '''
        def testear_caso(personaje):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''
            # Se agrega correctamente el personaje
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(personaje))
            self.verificar_agregado_exitoso_a_cache_para_personaje(personaje)

        # Caso I - Se crean 15 Cuentas
        for i in range(1, 16):
            cuenta = Cuenta(fake_data=True, ban=0)
            personaje = Personaje(fake_data=True)
            cuenta.add_pj(personaje)

            testear_caso(personaje)
            self.assertEqual(len(self.server_manager._personajes), i)

        # Caso II - Se crea otra Cuenta y Personaje y este se agrega dos veces
        cuenta = Cuenta(fake_data=True, ban=0)
        personaje = Personaje(fake_data=True)
        cuenta.add_pj(personaje)

        # Se agrega por primera vez
        testear_caso(personaje)
        # Se verifica que aumentó en 1 la cantidad
        self.assertEqual(len(self.server_manager._personajes), 16)

        # Se agrega por segunda vez
        self.assertFalse(self.server_manager.agregar_objeto_a_cache(personaje))
        # Se verifica que aún sigue existiendo
        self.assertIn(personaje.get_id_personaje(), self.server_manager._personajes)
        # Se verifica que no aumentó la cantidad
        self.assertEqual(len(self.server_manager._personajes), 16)


    # @unittest.SkipTest
    def test_eliminar_objeto_en_cache_cuenta(self):
        '''
        Test para probar el método eliminar_objeto_en_cache
        
        Acción
        ------
        Se agregan 15 Cuentas y se eliminan.

        Funcionamiento Esperado
        ------
        Se espera que las cuenta se eliminen correctamente y el método retorne True.
        '''
        def testear_caso_add(cuenta, cant_esperada=None):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''
            # Se agrega correctamente el cuenta
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(cuenta))
            self.verificar_agregado_exitoso_a_cache_para_cuenta(cuenta)
            
            if cant_esperada is not None:
                # Se verifica cuantas cuentas hay
                self.assertEqual(len(self.server_manager._cuentas), cant_esperada)

        def testear_caso_delete(cuenta:Cuenta, cant_esperada, caso_exitoso=True):
            if caso_exitoso:
                self.assertTrue(self.server_manager.eliminar_objeto_en_cache(cuenta))
                # Se verifica que si se intenta obtenr la cuenta la misma no existe
                self.assertIsNone(self.server_manager._cuentas.get(cuenta.get_id_cuenta()))
            else: 
                self.assertFalse(self.server_manager.eliminar_objeto_en_cache(cuenta))

            # Se verifica cuantas cuentas hay
            self.assertEqual(len(self.server_manager._cuentas), cant_esperada)


        # Caso I - Se crean 15 Cuentas
        for i in range(1, 16):
            cuenta = Cuenta(fake_data=True, ban=0)
            testear_caso_add(cuenta=cuenta, cant_esperada=1)
            testear_caso_delete(cuenta, cant_esperada=0, caso_exitoso=True)

        # Caso II - Se crea otra Cuenta y Personaje y este se agrega dos veces
        cuenta = Cuenta(fake_data=True, ban=0)
        # Se agrega por primera vez
        testear_caso_add(cuenta)

        # Se verifica que aumentó en 1 la cantidad
        self.assertEqual(len(self.server_manager._cuentas), 1)

        # Se verifica que existe
        self.assertIn(cuenta.get_id_cuenta(), self.server_manager._cuentas)

        # Se elimina 
        testear_caso_delete(cuenta, 0, caso_exitoso=True)

        # Se intenta volver a eliminar
        # caso_exitoso es False ya que no se puede eliminar algo que no existe
        testear_caso_delete(cuenta, 0, caso_exitoso=False) 
    

    # @unittest.SkipTest
    def test_eliminar_objeto_en_cache_personaje(self):
        '''
        Test para probar el método eliminar_objeto_en_cache
        
        Acción
        ------
        Se agregan 15 personajes y se eliminan.

        Funcionamiento Esperado
        ------
        Se espera que el personaje se elimine correctamente y el método retorne True.
        En caso que se intenta eliminar un personaje que no existe se retorna False.
        '''
        def testear_caso_add(personaje, cant_esperada=None):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''
            # Se agrega correctamente el personaje
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(personaje))
            self.verificar_agregado_exitoso_a_cache_para_personaje(personaje)
            
            if cant_esperada is not None:
                # Se verifica cuantos personajes hay
                self.assertEqual(len(self.server_manager._personajes), cant_esperada)

        def testear_caso_delete(personaje:Personaje, cant_esperada, caso_exitoso=True):
            if caso_exitoso:
                self.assertTrue(self.server_manager.eliminar_objeto_en_cache(personaje))
                # Se verifica que si se intenta obtener el personaje el mismo no existe
                self.assertIsNone(self.server_manager._personajes.get(personaje.get_id_personaje()))
            else: 
                self.assertFalse(self.server_manager.eliminar_objeto_en_cache(personaje))

            # Se verifica cuantos personajes hay
            self.assertEqual(len(self.server_manager._personajes), cant_esperada)



        # Caso I - Se crean 15 Cuentas
        for i in range(1, 16):
            personaje = Personaje(fake_data=True, ban=0)
            testear_caso_add(personaje=personaje, cant_esperada=1)
            testear_caso_delete(personaje, cant_esperada=0, caso_exitoso=True)

        # Caso II - Se crea otra Cuenta y Personaje y este se agrega dos veces
        personaje = Personaje(fake_data=True, ban=0)
        # Se agrega por primera vez
        testear_caso_add(personaje)

        # Se verifica que aumentó en 1 la cantidad
        self.assertEqual(len(self.server_manager._personajes), 1)

        # Se verifica que existe
        self.assertIn(personaje.get_id_personaje(), self.server_manager._personajes)

        # Se elimina 
        testear_caso_delete(personaje, 0, caso_exitoso=True)

        # Se intenta volver a eliminar
        # caso_exitoso es False ya que no se puede eliminar algo que no existe
        testear_caso_delete(personaje, 0, caso_exitoso=False) 
        
 
    # @unittest.SkipTest
    def test_get_objeto_en_cache_cuenta(self):
        '''
        Test para probar el método get_objeto_en_cache
        
        Acción
        ------
        Se cargan 10 Cuentas al cache y se obtienen.

        Funcionamiento Esperado
        ------
        Se espera que el método retorna la Cuenta que se había agregado previamente.
        '''
        def testear_caso(cuenta:Cuenta):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''
            # Se agrega correctamente el cuenta
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(cuenta))
            self.verificar_agregado_exitoso_a_cache_para_cuenta(cuenta)

            # Se obtiene la Cuenta
            cta = self.server_manager.get_objeto_en_cache(cuenta.get_id_cuenta())
            # Se verifica que es una Cuenta
            self.assertIsInstance(cta, Cuenta)

            # Se verifica la referencia del objeto
            self.assertTrue(cta==cuenta)

            # Se modifica el nombre
            cta.usuario = 'MATIAS_ALVAREZ_DE'
            # y por ende al ser la misma referencia debe tener el nuevo valor ambos
            self.assertEqual(cuenta.get_usuario(), cta.get_usuario())

        for _ in range(0, 10):
            cuenta = Cuenta(fake_data=True)
            testear_caso(cuenta)

        # Se intenta obtener una Cuenta que no existe en el cache
        self.assertIsNone(self.server_manager.get_objeto_en_cache(Cuenta(fake_data=True).get_id_cuenta()))


    # @unittest.SkipTest
    def test_get_objeto_en_cache_personaje(self):
        '''
        Test para probar el método get_objeto_en_cache
        
        Acción
        ------
        Se crean 10 personajes y se obtienen del cache a través de su id.

        Funcionamiento Esperado
        ------
        Se espera que el método retorna el personaje que se había agregado previamente.
        '''
        def testear_caso(personaje:Personaje):
            '''Se agrega el objeto a cache y se verifica el correcto funcionamiento.'''
            # Se agrega correctamente el personaje
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(personaje))
            self.verificar_agregado_exitoso_a_cache_para_personaje(personaje)

            # Se obtiene la Personaje
            pj = self.server_manager.get_objeto_en_cache(personaje.get_id_personaje())
            # Se verifica que es una Personaje
            self.assertIsInstance(pj, Personaje)

            # Se verifica la referencia del objeto
            self.assertTrue(pj==personaje)

            # Se modifica el nombre
            pj.nombre = 'MATIAS_ALVAREZ_DE'
            # y por ende al ser la misma referencia debe tener el nuevo valor ambos
            self.assertEqual(personaje.get_nombre(), pj.get_nombre())

        for _ in range(0, 10):
            personaje = Personaje(fake_data=True)
            testear_caso(personaje)

        # Se intenta obtener un Personaje que no existe en el cache
        self.assertIsNone(self.server_manager.get_objeto_en_cache(Personaje(fake_data=True).get_id_personaje()))


    # @unittest.SkipTest
    def test_objeto_cargado_previamente_cuenta(self):
        '''
        Test para probar el método objeto_cargado_previamente
        
        Acción
        ------
        Se verifica si una cuenta se encuentra en el caché.

        Funcionamiento Esperado
        ------
        Se espera que el método retorne True si la cuenta está cargada, y False si no lo está.
        '''
        # Se  crea una Cuenta
        cuenta = Cuenta(fake_data=True)
        
        # No debe estar en la cache ya que no se cargó
        self.assertFalse(self.server_manager.objeto_cargado_previamente(cuenta.get_id_cuenta(), buscar_en='cuenta'))

        # Se carga ahora al Cache
        self.assertTrue(self.server_manager.agregar_objeto_a_cache(cuenta))

        # Se verifica que ahora si existe
        self.assertTrue(self.server_manager.objeto_cargado_previamente(cuenta.get_id_cuenta(), buscar_en='cuenta'))


    # @unittest.SkipTest
    def test_objeto_cargado_previamente_personaje(self):
        '''
        Test para probar el método objeto_cargado_previamente
        
        Acción
        ------
        Se verifica si un Personaje esta en el caché.

        Funcionamiento Esperado
        ------
        Se espera que el método retorne True si el personaje está cargado, y False si no lo está.
        '''
        # Se crea un Personaje
        personaje = Personaje(fake_data=True)
        
        # No debe estar en la caché ya que no se cargó
        self.assertFalse(self.server_manager.objeto_cargado_previamente(personaje.get_id_personaje(), buscar_en='personaje'))

        # Se carga ahora al caché
        self.assertTrue(self.server_manager.agregar_objeto_a_cache(personaje))

        # Se verifica que ahora sí existe
        self.assertTrue(self.server_manager.objeto_cargado_previamente(personaje.get_id_personaje(), buscar_en='personaje'))


    # @unittest.SkipTest
    def test_get_nombre_db(self):
        '''
        Test para probar el método get_nombre_db
        
        Acción
        ------
        Se obtiene el nombre de la base de datos que está utilizando el servidor.

        Funcionamiento Esperado
        ------
        Se espera que el nombre de la base de datos sea 'proyecto_matias_alvarez.db'.
        '''
        self.server_manager._nombre_DB = 'proyecto_matias_alvarez.db'
        self.assertEqual(self.server_manager.get_nombre_db(), 'proyecto_matias_alvarez.db')

        self.server_manager._nombre_DB = 'proyecto_matias_alvarez_data_engineer.db'
        self.assertEqual(self.server_manager.get_nombre_db(), 'proyecto_matias_alvarez_data_engineer.db')

    # @unittest.SkipTest
    def test_cant_cuentas_cargadas(self):
        '''
        Test para probar el método cant_cuentas_cargadas
        
        Acción
        ------
        Se crean 10 Cuentas y se obtiene la cantidad de cuentas cargadas en el servidor.

        Funcionamiento Esperado
        ------
        Se espera que el número de cuentas cargadas incremente en uno tras cada inserción.
        '''
        for i in range(0, 10):
            self.assertEqual(self.server_manager.cant_cuentas_cargadas(), i)
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(Cuenta(fake_data=True)))
            self.assertEqual(self.server_manager.cant_cuentas_cargadas(), i+1)


    # @unittest.SkipTest
    def test_cant_personajes_cargados(self):
        '''
        Test para probar el método cant_personajes_cargados
        
        Acción
        ------
        Se crean 10 Personajes y se obtiene la cantidad de personajes cargados en el servidor.

        Funcionamiento Esperado
        ------
        Se espera que el número de personajes cargados incremente en uno tras cada insercion.
        '''
        for i in range(0, 10):
            self.assertEqual(self.server_manager.cant_personajes_cargados(), i)
            self.assertTrue(self.server_manager.agregar_objeto_a_cache(Personaje(fake_data=True)))
            self.assertEqual(self.server_manager.cant_personajes_cargados(), i+1)

if __name__ == '__main__':
    unittest.main()



