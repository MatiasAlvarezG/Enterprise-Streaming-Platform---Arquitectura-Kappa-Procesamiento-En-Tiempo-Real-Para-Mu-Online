from sys import path
from os.path import abspath, join, dirname

path.insert(0, abspath(join(dirname(__file__), '../..'))) 
import project_root
from src.GameObjects.Enums import Character as ch, Maps as m

########################################################################################################### 
## Constantes para Razas/Clases de Mu Online
########################################################################################################### 

# Razas
RAZAS = {   0 : {'raza': ch.DARK_KNIGHT, 'sinonimo': 'DK'},
            1 : {'raza': ch.DARK_WIZARD, 'sinonimo': 'DW'},
            2 : {'raza': ch.FAIRY_ELF, 'sinonimo': 'FE'},
            3 : {'raza': ch.BLADE_KNIGHT, 'sinonimo': 'BK'}, 
            4 : {'raza': ch.SOUL_MASTER, 'sinonimo': 'SM'},
            5 : {'raza': ch.MUSE_ELF, 'sinonimo': 'ME'}, 
            6 : {'raza': ch.MAGIC_GLADIATOR, 'sinonimo': 'MG'},
            7 : {'raza': ch.DARK_LORD, 'sinonimo': 'DL'}
        }

# Sinónimos
OBTENER_SINONIMO_RAZA = {   
        ch.DARK_KNIGHT : 'DK',
        ch.DARK_WIZARD : 'DW',
        ch.FAIRY_ELF : 'FE',
        ch.BLADE_KNIGHT : 'BK', 
        ch.SOUL_MASTER : 'SM',
        ch.MUSE_ELF : 'ME', 
        ch.MAGIC_GLADIATOR : 'MG',
        ch.DARK_LORD : 'DL'
}

########################################################################################################### 
## Constantes para Mapas de Mu Online
########################################################################################################### 

# Mapas habilitados según nivel de un Personaje.
MAPA_NIVEL = \
   {
        # 0 : nivel 1 a 49 Mapas iniciales (Lorencia ó Noria, según corresponda) 
        #     no puede teletrasportarse a ningún lugar.
    0 : [m.LORENCIA, m.NORIA], 

        # 1 : nivel 50 hasta 59
    1 : [m.DEVIAS_1, m.DEVIAS_2, m.DUNGEON_1, m.LORENCIA, m.NORIA], 
    
        # 2 : nivel 60 hasta 99
    2 : [m.ATLANS_1, m.ATLANS_2, m.DEVIAS_3, m.DUNGEON_2, m.DUNGEON_3, m.LOST_TOWER_1, m.LOST_TOWER_2],
    
        # 3 : nivel 100 hasta 199
    3 : [m.ATLANS_3, m.CRYWOLF, m.ICARUS, m.LOST_TOWER_3, m.LOST_TOWER_4, m.LOST_TOWER_5, m.LOST_TOWER_6,
        m.TARKAN_1, m.TARKAN_2, m.VALLEY_OF_LOREN], 

        # 4 : nivel 200 hasta 400
    4 : [m.ARENA, m.ATLANS_1, m.ATLANS_2, m.ATLANS_3, m.CRYWOLF, m.DEVIAS_1, m.DEVIAS_2, m.DEVIAS_3, m.DUNGEON_1,  
            m.DUNGEON_2, m.DUNGEON_3, m.ICARUS, m.LORENCIA, m.LOST_TOWER_1, m.LOST_TOWER_2, m.LOST_TOWER_3, 
            m.LOST_TOWER_4, m.LOST_TOWER_5, m.LOST_TOWER_6, m.LOST_TOWER_7, m.NORIA, m.TARKAN_1, m.TARKAN_2, m.VALLEY_OF_LOREN] 
    }

# Lista que contiene a todos los mapas del juego
LIST_MAPS = MAPA_NIVEL[4]

# Conjunto ordenado que contiene los mapas del juego en formato cadena
SET_STR_MAPA = {'Arena', 'Atlans_1', 'Atlans_2', 'Atlans_3', 'Crywolf', 'Devias_1', 'Devias_2', 'Devias_3',
            'Dungeon_1', 'Dungeon_2', 'Dungeon_3', 'Icarus', 'Lorencia', 'Lost_Tower_1', 'Lost_Tower_2', 'Lost_Tower_3',
            'Lost_Tower_4', 'Lost_Tower_5', 'Lost_Tower_6', 'Lost_Tower_7', 'Noria', 'Tarkan_1', 'Tarkan_2', 'Valley_of_Loren'}


########################################################################################################### 
## Constantes para Items del juegos
########################################################################################################### 

# Lista de ITEMS del juego
LIST_ITEMS =  ['Agony Staff','Angel Wing','Arbalest','Armor of Guards','Arrows','Axe','Barracks',
        'Battle Axe', 'Battle Bow', 'Battle Boots', 'Black Dragon', 'Blood Bone', 'Bone Blade',
        'Bone Helmet','Bow','Bronze Armor','Bronze Shield','Bronze Sword','Cobra Staff','Crown','Crossbow',
        'Crystal Sword', 'Dark Knight', 'Demon Slayer', 'Demon Wings', 'Dragon Slayer', 'Dragon Spear', 'Elf Bows',
        'Emerald', 'Excellent Armor', 'Excellent Bow', 'Excellent Staff', 'Excellent Sword', 'Fairy Wings', 'Fang Staff', 'Feather', 'Fire Blade',
        'Frost Staff', 'Giant Axe', 'Great Axe', 'Great Sword', 'Guardian Armor', 'Guardian Boots', 'Guardian Shield', 'Hammer',
        'Heavenly Sword', 'Horn', 'Hurricane', 'Katana', 'Knight Blade', 'Knight Boots', 'Knight Helmet', 'Leather Armor', 'Legendary Sword',
        'Light Plate', 'Lightning Staff', 'Lord Scepter', 'Lucifer\'s Staff', 'Mace', 'Mage Staff', 'Magic Staff', 'Magic Sword', 'Maiden Armor',
        'Master Scepter', 'Morning Star', 'Mummy Hand', 'Phoenix Soul Star', 'Plate Armor', 'Plume', 'Poison Staff', 'Porcupine Bow', 'Rune Bastard Sword',
        'Rune Blade', 'Rune Mace', 'Rune Staff', 'Rune Sword', 'Rune Wizard', 'Sacred Staff', 'Scepter', 'Shadow Staff', 'Short Bow',
        'Short Sword', 'Silver Bow', 'Silver Helmet', 'Silver Shield', 'Spear', 'Staff of Resurrection', 'Steel Armor', 'Storm Crow', 'Sword of Destruction', 'Sword of Salamander',
        'Thunder Staff', 'Titan Axe', 'Titan Helm', 'Tiger Bow', 'Tiger Helm', 'Tiger Leather Armor', 'Tower Shield', 'Twilight Staff', 'Vine Armor',
        'Violent Wind Staff', 'War Hammer', 'Wedge', 'Wind Armor', 'Wizardry Armor', 'Zen Staff'
]

