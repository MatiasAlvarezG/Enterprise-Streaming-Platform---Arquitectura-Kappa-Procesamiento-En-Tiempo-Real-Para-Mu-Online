class Schema:
    '''Clase que contiene método e información de los esquemas de la base de datos del proyecto.'''
    TABLAS = ('tbl_cuenta', 'tbl_guild_members', 'tbl_guild_info', 'tbl_personaje')
    
    def get_schema_cuenta() -> str:
        '''Retorna el Schema de la base de datos para Cuenta.'''
        return """
            CREATE TABLE tbl_cuenta (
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
                fecha_ultima_desconexion TIMESTAMP,
                fecha_fin_penalizacion TIMESTAMP
            );
            """


    def get_cant_col_cuenta()->int:
        '''Retorna la cantidad de columnas que contiene tbl_cuenta.'''
        return 16
    

    def get_schema_personaje() -> str:
        '''Retorna el Schema de la base de datos para Personaje.'''
        return """
        CREATE TABLE tbl_personaje (
            id_personaje           TEXT PRIMARY KEY,
            id_cuenta              TEXT,
            estado                 TEXT,
            nombre                 TEXT  UNIQUE,
            raza                   TEXT,
            nivel                  INTEGER,
            reset                  INTEGER,
            ubicacion              TEXT,
            ban                    INTEGER,
            fecha_fin_penalizacion TIMESTAMP,
            fecha_creacion         TIMESTAMP,
            fecha_inicio_sesion    TIMESTAMP,
            fecha_ultima_desconexion    TIMESTAMP
        );
        """
    
    def get_cant_col_personaje()->int:
        '''Retorna la cantidad de columnas que contiene tbl_personaje.'''
        return 13


    def get_schema_guild_info()->str:
        '''Retorna el Schema de la base de datos para la información de guilds.'''
        return """
        CREATE TABLE tbl_guild_info (
            id_guild               TEXT PRIMARY KEY,
            nombre_guild           TEXT UNIQUE,
            id_master              TEXT UNIQUE
        );
        """
   

    def get_cant_col_guild_info()->int:
        '''Retorna la cantidad de columnas que contiene tbl_guild_info.'''

        return 3


    def get_schema_guild_members()->str:
        '''Retorna el Schema de la base de datos para los miembros de guilds.'''
        return """
        CREATE TABLE tbl_guild_members (
            id_guild           TEXT,
            id_miembro         TEXT
        );
        """
    

    def get_cant_col_guild_members()->int:
        '''Retorna la cantidad de columnas que contiene tbl_guild_members.'''
        return 2


