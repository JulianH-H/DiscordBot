import json
import os
from typing import Optional, Dict, List

class DataManager:
    """Gestor de datos para personajes"""
    
    def __init__(self, data_file: str = "data/characters.json", 
                 enemy_file: str = "data/enemies.json"):
        self.data_file = data_file
        self.enemy_file = enemy_file
        self.ensure_data_file()
        self.ensure_enemy_file()
    
    def ensure_data_file(self):
        """Asegura que el archivo de datos existe"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump({}, f, indent=2)
    
    def ensure_enemy_file(self):
        """Asegura que el archivo de enemigos existe"""
        os.makedirs(os.path.dirname(self.enemy_file), exist_ok=True)
        if not os.path.exists(self.enemy_file):
            with open(self.enemy_file, 'w', encoding='utf-8') as f:
                json.dump({}, f, indent=2)
    
    def load_data(self) -> Dict:
        """Carga todos los datos"""
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_data(self, data: Dict):
        """Guarda todos los datos"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_enemies(self) -> Dict:
        """Carga todos los enemigos"""
        with open(self.enemy_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_enemies(self, data: Dict):
        """Guarda todos los enemigos"""
        with open(self.enemy_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def create_character(self, user_id: str, name: str, vida: int, ataque: int, 
                        defensa: int, ataque_esp: int, defensa_esp: int, 
                        velocidad: int, tipos: list) -> bool:
        """Crea un nuevo personaje (soporta 1 o 2 tipos)"""
        data = self.load_data()
        
        # Inicializar usuario si no existe
        if user_id not in data:
            data[user_id] = {}
        
        # Verificar si el personaje ya existe
        if name in data[user_id]:
            return False
        
        # Crear personaje
        max_hp = vida * 5
        data[user_id][name] = {
            "stats": {
                "vida_base": vida,
                "ataque": ataque,
                "defensa": defensa,
                "ataque_especial": ataque_esp,
                "defensa_especial": defensa_esp,
                "velocidad": velocidad
            },
            "tipos": tipos,  # Lista de 1 o 2 tipos
            "hp_max": max_hp,
            "hp_actual": max_hp,
            "boosts_used": {
                "normal": 0,  # Contador de boosts normales usados
                "plus": 0     # Contador de boosts plus usados
            }
        }
        
        self.save_data(data)
        return True
    
    def get_character(self, user_id: str, name: str) -> Optional[Dict]:
        """Obtiene un personaje específico"""
        data = self.load_data()
        
        if user_id not in data or name not in data[user_id]:
            return None
        
        return data[user_id][name]
    
    def find_character(self, name: str) -> Optional[tuple]:
        """Busca un personaje por nombre en todos los usuarios y enemigos"""
        # Primero buscar en personajes de usuarios
        data = self.load_data()
        
        for user_id, characters in data.items():
            if name in characters:
                return (user_id, characters[name])
        
        # Si no se encuentra, buscar en enemigos
        enemies = self.load_enemies()
        if name in enemies:
            return ("ENEMY", enemies[name])
        
        return None
    
    def update_character_hp(self, user_id: str, name: str, new_hp: int) -> bool:
        """Actualiza el HP de un personaje o enemigo"""
        # Si es un enemigo
        if user_id == "ENEMY":
            return self.update_enemy_hp(name, new_hp)
        
        # Si es un personaje de usuario
        data = self.load_data()
        
        if user_id not in data or name not in data[user_id]:
            return False
        
        # Asegurar que el HP no sea negativo ni exceda el máximo
        max_hp = data[user_id][name]["hp_max"]
        data[user_id][name]["hp_actual"] = max(0, min(new_hp, max_hp))
        
        self.save_data(data)
        return True
    
    def heal_character(self, user_id: str, name: str) -> bool:
        """Cura completamente a un personaje"""
        data = self.load_data()
        
        if user_id not in data or name not in data[user_id]:
            return False
        
        data[user_id][name]["hp_actual"] = data[user_id][name]["hp_max"]
        
        self.save_data(data)
        return True
    
    def get_user_characters(self, user_id: str) -> Dict:
        """Obtiene todos los personajes de un usuario"""
        data = self.load_data()
        return data.get(user_id, {})
    
    def delete_character(self, user_id: str, name: str) -> bool:
        """Elimina un personaje"""
        data = self.load_data()
        
        if user_id not in data or name not in data[user_id]:
            return False
        
        del data[user_id][name]
        self.save_data(data)
        return True
    
    def create_enemy(self, name: str, vida: int, ataque: int, 
                    defensa: int, ataque_esp: int, defensa_esp: int, 
                    velocidad: int, tipos: list) -> bool:
        """Crea un enemigo (solo admins)"""
        enemies = self.load_enemies()
        
        # Verificar si el enemigo ya existe
        if name in enemies:
            return False
        
        # Crear enemigo
        max_hp = vida * 5
        enemies[name] = {
            "stats": {
                "vida_base": vida,
                "ataque": ataque,
                "defensa": defensa,
                "ataque_especial": ataque_esp,
                "defensa_especial": defensa_esp,
                "velocidad": velocidad
            },
            "tipos": tipos,
            "hp_max": max_hp,
            "hp_actual": max_hp
        }
        
        self.save_enemies(enemies)
        return True
    
    def get_enemy(self, name: str) -> Optional[Dict]:
        """Obtiene un enemigo específico"""
        enemies = self.load_enemies()
        return enemies.get(name)
    
    def find_enemy(self, name: str) -> Optional[tuple]:
        """Busca un enemigo por nombre"""
        enemies = self.load_enemies()
        
        if name in enemies:
            return ("ENEMY", enemies[name])
        
        return None
    
    def update_enemy_hp(self, name: str, new_hp: int) -> bool:
        """Actualiza el HP de un enemigo"""
        enemies = self.load_enemies()
        
        if name not in enemies:
            return False
        
        max_hp = enemies[name]["hp_max"]
        enemies[name]["hp_actual"] = max(0, min(new_hp, max_hp))
        
        self.save_enemies(enemies)
        return True
    
    def heal_enemy(self, name: str) -> bool:
        """Cura completamente a un enemigo"""
        enemies = self.load_enemies()
        
        if name not in enemies:
            return False
        
        enemies[name]["hp_actual"] = enemies[name]["hp_max"]
        self.save_enemies(enemies)
        return True
    
    def delete_enemy(self, name: str) -> bool:
        """Elimina un enemigo"""
        enemies = self.load_enemies()
        
        if name not in enemies:
            return False
        
        del enemies[name]
        self.save_enemies(enemies)
        return True
    
    def list_enemies(self) -> Dict:
        """Lista todos los enemigos"""
        return self.load_enemies()
    
    def apply_stat_boost(self, user_id: str, name: str, stat_name: str, 
                        boost_amount: int, boost_type: str) -> bool:
        """
        Aplica un boost de stats a un personaje
        stat_name: 'vida_base', 'ataque', 'defensa', 'ataque_especial', 'defensa_especial', 'velocidad'
        boost_type: 'normal' o 'plus'
        """
        data = self.load_data()
        
        if user_id not in data or name not in data[user_id]:
            return False
        
        character = data[user_id][name]
        
        # Aplicar el boost
        character['stats'][stat_name] += boost_amount
        
        # Si es vida, actualizar HP máximo
        if stat_name == 'vida_base':
            new_max_hp = character['stats']['vida_base'] * 5
            hp_diff = new_max_hp - character['hp_max']
            character['hp_max'] = new_max_hp
            character['hp_actual'] += hp_diff  # También aumentar HP actual
        
        # Registrar el boost usado
        if boost_type == 'normal':
            character['boosts_used']['normal'] += 1
        elif boost_type == 'plus':
            character['boosts_used']['plus'] += 1
        
        self.save_data(data)
        return True
    
    def get_total_stats(self, user_id: str, name: str) -> int:
        """Obtiene el total de stats de un personaje"""
        character = self.get_character(user_id, name)
        
        if not character:
            return 0
        
        stats = character['stats']
        return sum([
            stats['vida_base'],
            stats['ataque'],
            stats['defensa'],
            stats['ataque_especial'],
            stats['defensa_especial'],
            stats['velocidad']
        ])
