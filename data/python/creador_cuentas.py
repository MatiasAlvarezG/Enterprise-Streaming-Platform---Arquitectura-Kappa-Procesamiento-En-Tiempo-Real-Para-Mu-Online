import argparse
from time import time
from sqlite3 import IntegrityError

import project_root
from src.GameObjects.Cuenta import Cuenta 
from src.GameObjects.Driver import Driver
from src.GameObjects.Enums import Maps
from src.GameObjects.Personaje import Personaje
from src.utils.Dado import Dado  
from src.utils.ErrorTypes import DataBaseError, CreateAccountError, CreateCharacterError
from src.ServerManager.ServerManager import ServerManager


def parse_args():
    '''Método para parsear los argumentos al script.'''
    parser = argparse.ArgumentParser(
        usage='%(prog)s [--create CANT_CUENTAS]',
        description="""
        Script para crear Cuentas con Personajes para el proyecto Eventos MuOnline[Python+Kafka+Spark+MongoDB] de Matías Alvarez (github:matiasalvarezg).\n
        También se crearán de 0 a 5 Personajes de forma aleatoria para cada Cuenta.\n
        Importante:\n
            \t+ Todas las Cuentas estarán en estado Offline o Ban (nunca Online).\n
            \t+ Los datos basados en fechas son creados de forma coherente, por ejemplo, un Pj nunca tendrá un inicio de sesión anterior al de una Cuenta.\n
        Debe utilizar este Script si:\n
            \n+ No se creo con anterioridad la base de datos o la eliminó.\n
            \n+ Quiere agregar más Cuentas y Personajes.
        """
    )

    parser.add_argument('--create', required=False, type=int, default=500, help='Cantidad de Cuentas a Crear')

    return parser.parse_args()


def main():
    '''
    Todas las Cuentas creadas tendrán:
      - Un estado Offline ó Ban 
      - De cero a cinco Personajes (Offline ó Ban)
      - Datos aleatorios coherentes para la Cuenta y sus Personajes asociados.
      - No se crea ni se agregan miembros a una guild.

    Todas las Cuentas y Personajes serán persistidos en la base de datos.
    Tener en cuenta que el Proyecto ya provee una base de datos para evitar gastar tiempo en la creación.
    '''
    LANZAR_EXIT_1 = False
    try:
        server = ServerManager()
        conexion = Driver(ruta=None, gestor_servidor=server)

        if not conexion.hay_conexion:
            raise ConnectionError('ERROR ::: No se pudo crear una conexión con la base de datos.')

        # Por si las dudas se crean las tablas si las misma no existen, en caso que existan no hace nada.
        conexion.set_crear_tablas_iniciales(mostrar_msg=False) # mostrar_msg evita que se muestre si la tabla se creo o ya fue creada
        
        print('INFO ::: Iniciando Creacion de cuentas...')
        print(f'Cuentas a crear: {CANT_CUENTAS}')


        # Se verifica si existen tablas o si hay algún problema al intentar obtener valores
        cantidad_cuentas = conexion.get_cantidad_de('cuenta')
        if cantidad_cuentas  == -1:
            raise DataBaseError('ERROR ::: Hubo un error al intentar obtener la cantidad de Cuentas existentes.')
        
        DB_VACIA = cantidad_cuentas == 0

        if DB_VACIA:
            # En caso que no se haya generado la base de datos se genera el Primer PJ
            PRIMERA_CUENTA = Cuenta(fake_data=True, usuario='matiasalvarezg', contraseña='data_engineer', ban=0)
            PRIMER_PJ = Personaje(fake_data=True, nombre='RAYMAN', 
                                reset=655, nivel=400, 
                                ubicacion=Maps.DEVIAS_3, ban=0)
            PRIMERA_CUENTA.add_pj(personaje=PRIMER_PJ)
            conexion.set_cuenta(cuenta=PRIMERA_CUENTA)
            conexion.set_personaje(personaje=PRIMER_PJ, cuenta=PRIMERA_CUENTA)
            DB_VACIA = False


        inicio_ejecucion = time()
        for c in range(0, CANT_CUENTAS):
            cuenta = Cuenta(fake_data=True) 
            print(f'INFO ::: (1) Cuenta creada: ID: {cuenta.get_id_cuenta()}')
            try:
                if conexion.set_cuenta(cuenta=cuenta):
                    print(f'INFO ::: (2) Cuenta Persistida!')
                else: 
                    raise CreateAccountError(f'ERROR ::: La cuenta no pudo ser persistida en la base de datos. El id es: {cuenta.get_id_cuenta()} por: {e}')
            except IntegrityError as e:
                continue

            # Se crean de 0 a 5 personajes
            CANT_PERSONAJES = Dado.tirar(0, 5) 

            if CANT_PERSONAJES > 0:
                print(f'INFO ::: (3) Se crearán {CANT_PERSONAJES} Personajes.')

            for p in range(0, CANT_PERSONAJES):
                personaje = Personaje(fake_data=True) 
                try:
                    if cuenta.add_pj(personaje) and conexion.set_personaje(personaje=personaje, 
                                                                        cuenta=cuenta):
                        print(f'INFO ::: Se almacenó con éxito en la base de datos el Personaje: {personaje.get_id_personaje()} en la Cuenta {cuenta.get_id_cuenta()}!')

                except IntegrityError as e:
                    continue

                except Exception as e:
                    raise CreateCharacterError(f'ERROR ::: No se pudo crear y/o persistir el Personaje {personaje.get_id_personaje()} en la Cuenta {cuenta.get_id_cuenta()} por: {e}')
                
                del personaje

            print(f'INFO ::: Cuenta CREADA: {cuenta.get_id_cuenta()} tiene asociado personajes: {CANT_PERSONAJES}')
            print()
            del cuenta

        print('[INFO] ::: Se crearon correctamente todas las cuentas!')

    except Exception as e:
        print(f'ERROR ::: {type(e)} | {str(e)}')
        LANZAR_EXIT_1 = True

    conexion.desconectar()
    final_ejecucion = time()
    tiempo_ejecucion = final_ejecucion - inicio_ejecucion

    print(f'INFO ::: Tiempo Total : {tiempo_ejecucion}')

    exit(0) if not LANZAR_EXIT_1 else exit(1)


if __name__ == '__main__':
    args = parse_args()
    CANT_CUENTAS = abs(args.create)
    main()



    


