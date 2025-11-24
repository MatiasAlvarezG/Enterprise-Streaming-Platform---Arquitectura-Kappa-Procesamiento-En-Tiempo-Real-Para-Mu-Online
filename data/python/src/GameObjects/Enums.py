from enum import Enum

class EnumBase(Enum):
    @classmethod
    def obtener_enum_por_valor(cls, valor):
        '''
        Método que retorna el Enum basado en el valor. 
        Útil para convertir desde la base de datos a objeto.
        '''
        for item in cls:
            if item.value == valor:
                return item
        raise ValueError(f'ERROR ::: No se encontró el Enum para el valor: {valor}')
    

class SessionState(EnumBase):
    '''Determina los tipos de estado de sesión para una Cuenta o Personaje.'''
    OFFLINE = 'Offline'
    ONLINE = 'Online'
    BAN = 'Ban'
    DELETE = 'DELETE'


class MaxMinLevel(Enum):
    '''Determina los niveles máximo y minimo'''
    MAX_LEVEL = 400
    MIN_LEVEL = 1


class Character(EnumBase):
    '''Determina los tipos de personajes del juego.'''
    DARK_KNIGHT = 'Dark Knight'
    BLADE_KNIGHT = 'Blade Knight' # Evolución de DK
    DARK_WIZARD = 'Dark Wizard'
    SOUL_MASTER = 'Soul Master' # Evolución de DW
    FAIRY_ELF = 'Fairy Elf'
    MUSE_ELF = 'Muse Elf' # Evolución de FE
    MAGIC_GLADIATOR = 'Magic Gladiator'
    DARK_LORD = 'Dark Lord'


class Maps(EnumBase):
    '''Mapas del juego.'''
    ARENA = 'Arena'
    LORENCIA = 'Lorencia'
    NORIA = 'Noria'
    DEVIAS_1 = 'Devias_1'
    DEVIAS_2 = 'Devias_2'
    DEVIAS_3 = 'Devias_3'
    DUNGEON_1 = 'Dungeon_1'
    DUNGEON_2 = 'Dungeon_2' 
    DUNGEON_3 = 'Dungeon_3' 
    ATLANS_1 = 'Atlans_1'
    ATLANS_2 = 'Atlans_2'
    ATLANS_3 = 'Atlans_3'
    LOST_TOWER_1 = 'Lost_Tower_1'
    LOST_TOWER_2 = 'Lost_Tower_2'
    LOST_TOWER_3 = 'Lost_Tower_3'
    LOST_TOWER_4 = 'Lost_Tower_4'
    LOST_TOWER_5 = 'Lost_Tower_5'
    LOST_TOWER_6 = 'Lost_Tower_6'
    LOST_TOWER_7 = 'Lost_Tower_7'
    CRYWOLF = 'Crywolf'
    TARKAN_1 = 'Tarkan_1'
    TARKAN_2 = 'Tarkan_2'
    ICARUS = 'Icarus'
    VALLEY_OF_LOREN = 'Valley_of_Loren'


class TABLES(EnumBase):
    '''Tablas de la base de datos.'''
    TBL_CUENTA = 'tbl_cuenta'
    TBL_PERSONAJE = 'tbl_personaje'
    TBL_GUILD_INFO = 'tbl_guild_info'
    TBL_GUILD_MEMBERS = 'tbl_guild_members'
