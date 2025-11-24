######################################################################################################
# Script básico para interactuar desde la consola con la base de datos                               #
# No es para gestionar el proyecto, simplemente una forma rápida y fácil para ver registros          #
# desde la terminal.                                                                                 #
# USO: python interactuar_db.py <QUERY> <realizar_commit:bool>                                       #
#                                                                                                    #
# Por ejemplo:                                                                                       #
# (A) interactuar_db.py "SELECT * FROM tbl_cuenta" "False" (En este caso puede ignorar "False")      #
# (B) python interactuar_db.py "DELETE FROM tbl_personaje WHERE id_personaje='<algún_id>'" "True"    #
#                                                                                                    #
# El caso (A) devuelve una LISTA con el resultado.                                                   #
# El caso (B) Elimina registros (genera commit) y no devuelve ninguna lista.                         #
# IMPORTANTE CASO B: Si no pasa el valor "True" entonces no habrá commit.                            #
######################################################################################################

import sqlite3
from sys import argv
from os.path import abspath, dirname, join

if __name__ == '__main__':
    ruta  = abspath(dirname(__file__))
    ruta_db = join(ruta, 'proyecto_matias_alvarez.db')

    db = sqlite3.connect(ruta_db)
    cursor = db.cursor()

    if len(argv) < 2:
        raise ValueError(f'Debe proveer por lo menos un argumento. Actual: {len(argv)} donde el primer argumento hace referencia a la QUERY y el segundo si debe hacer commit.')

    try:
        query = argv[1]
        hacer_commit = argv[2] if len(argv) >= 3 else False
        if not hacer_commit:
            consulta  = cursor.execute(query).fetchall() 
            print(f'resultado:\n{consulta}')
        else:
            cursor.execute(query)
            db.commit()
    except Exception as e:
        print(f'error ::: {e}')

    finally:
        db.close()


# Matías Alvarez (Data Engineer) | github: matiasalvarezg
