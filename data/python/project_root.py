######################################################################################################################
# Este modulo configura el entorno de ejecución agregando la raíz del proyecto a sys.path,                           #
# permitiendo importaciones consistentes desde cualquier script.                                                     #
# De esta forma se logra importar módulos del proyecto desde cualquier ubicación,                                    #
#  asegurando rutas de importación consistentes al agregar dinámicamente la raíz del proyecto a sys.path.            #
# Facilita una estructura de proyecto modular y evita errores comunes por importaciones duplicadas o mal resueltas.  #
######################################################################################################################

from sys import path
from os.path import dirname, abspath

# Se obtiene el path absoluto de la carpeta raíz del proyecto
ROOT_PATH = dirname(abspath(__file__))

if ROOT_PATH not in path: # Si no esta agregado
    path.insert(0, ROOT_PATH) # Se agrega al inicio