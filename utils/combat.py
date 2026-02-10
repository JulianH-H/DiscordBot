import json
import os
import math

class CombatUtils:
    """Utilidades para el sistema de combate"""
    
    TYPES = [
        "Normal", "Fuego", "Agua", "Planta", "Eléctrico", "Hielo",
        "Lucha", "Veneno", "Tierra", "Volador", "Psíquico", "Bicho",
        "Roca", "Fantasma", "Dragón", "Siniestro", "Acero", "Hada"
    ]
    
    @staticmethod
    def load_type_effectiveness():
        """Carga la tabla de efectividades de tipos"""
        file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'type_effectiveness.json')
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def get_effectiveness(attack_type: str, defender_types: list) -> float:
        """
        Obtiene la efectividad de un ataque basado en tipos
        Soporta defensor con uno o dos tipos
        """
        effectiveness_table = CombatUtils.load_type_effectiveness()
        
        if attack_type not in effectiveness_table:
            return 1.0
        
        # Si el defensor tiene un solo tipo
        if len(defender_types) == 1:
            return effectiveness_table[attack_type].get(defender_types[0], 1.0)
        
        # Si el defensor tiene dos tipos, multiplicar las efectividades
        eff1 = effectiveness_table[attack_type].get(defender_types[0], 1.0)
        eff2 = effectiveness_table[attack_type].get(defender_types[1], 1.0)
        
        return eff1 * eff2
    
    @staticmethod
    def calculate_damage(attacker_stat: int, defender_stat: int, power: int, 
                        attack_type: str, defender_types: list) -> int:
        """
        Calcula el daño usando la fórmula de Pokémon modificada
        Daño = 0.01 * Efectividad * 90 * (((0.2*100+1) * Ataque * Potencia / (25 * Defensa)) + 2)
        Soporta defensor con uno o dos tipos
        """
        effectiveness = CombatUtils.get_effectiveness(attack_type, defender_types)
        
        # Fórmula del daño
        base_modifier = 0.2 * 100 + 1  # = 21
        numerator = base_modifier * attacker_stat * power
        denominator = 25 * defender_stat
        
        damage = 0.01 * effectiveness * 90 * ((numerator / denominator) + 2)
        
        return max(1, int(damage))  # Mínimo 1 de daño
    
    @staticmethod
    def get_health_hearts(current_hp: int, max_hp: int) -> str:
        """
        Genera la representación de corazones basada en el HP actual
        10 corazones rojos que cambian según el porcentaje
        """
        percentage = (current_hp / max_hp) * 100
        total_hearts = 10
        
        # Calcular cuántos corazones completos mostrar
        full_hearts = int((percentage / 100) * total_hearts)
        
        # Si hay HP pero no suficiente para un corazón completo, mostrar al menos un corazón roto
        if current_hp > 0 and full_hearts == 0:
            return "❤️" * 0 + "💔" * 1 + "🖤" * 9
        
        # Corazones rojos completos
        hearts = "❤️" * full_hearts
        
        # Si no está a 100% o 0%, agregar un corazón roto
        if full_hearts < total_hearts and current_hp > 0:
            hearts += "💔" * 1
            remaining = total_hearts - full_hearts - 1
        else:
            remaining = total_hearts - full_hearts
        
        # Corazones negros (vacíos)
        hearts += "🖤" * remaining
        
        return hearts
    
    @staticmethod
    def validate_stats(vida: int, ataque: int, defensa: int, 
                      ataque_esp: int, defensa_esp: int, velocidad: int, 
                      is_admin: bool = False) -> tuple:
        """Valida que las estadísticas estén en un rango válido"""
        stats = [vida, ataque, defensa, ataque_esp, defensa_esp, velocidad]
        
        for stat in stats:
            if stat < 1 or stat > 255:
                return False, "Las estadísticas deben estar entre 1 y 255"
        
        # Validar total de stats
        total = sum(stats)
        
        if is_admin:
            # Admins pueden usar hasta 700 puntos
            if total < 30 or total > 700:
                return False, "El total de stats debe estar entre 30 y 700 puntos (Admin)"
        else:
            # Usuarios normales: 30-300 puntos
            if total < 30 or total > 300:
                return False, f"El total de stats debe estar entre 30 y 300 puntos (Total actual: {total})"
        
        return True, "OK"
    
    @staticmethod
    def validate_total_stats(current_total: int, boost_amount: int, boost_type: str) -> tuple:
        """
        Valida si se puede aplicar un boost de stats
        boost_type puede ser: 'normal' (hasta 500) o 'plus' (hasta 550)
        """
        new_total = current_total + boost_amount
        
        if boost_type == 'normal':
            # Boost normal: de 300 a 500
            if current_total >= 500:
                return False, "❌ Ya alcanzaste el límite de 500 puntos. Usa **Mejora+** para llegar a 550."
            if new_total > 500:
                return False, f"❌ Este boost te llevaría a {new_total} puntos. El límite con Mejora normal es 500."
            return True, "OK"
        
        elif boost_type == 'plus':
            # Boost plus: de 500 a 550
            if current_total < 500:
                return False, "❌ Debes tener al menos 500 puntos totales para usar **Mejora+**. Usa Mejora normal primero."
            if current_total >= 550:
                return False, "❌ Ya alcanzaste el límite máximo de 550 puntos totales."
            if new_total > 550:
                return False, f"❌ Este boost te llevaría a {new_total} puntos. El límite máximo es 550."
            return True, "OK"
        
        return False, "❌ Tipo de boost inválido"
    
    @staticmethod
    def validate_type(tipo: str) -> bool:
        """Valida que el tipo sea válido"""
        return tipo in CombatUtils.TYPES
    
    @staticmethod
    def format_types(types: list) -> str:
        """Formatea una lista de tipos para mostrar"""
        if len(types) == 1:
            return types[0]
        return f"{types[0]}/{types[1]}"
    
    @staticmethod
    def get_effectiveness_message(effectiveness: float) -> str:
        """Retorna el mensaje de efectividad basado en el multiplicador"""
        if effectiveness == 0:
            return "❌ ¡No afecta!"
        elif effectiveness <= 0.25:
            return "🔻 ¡Muy poco eficaz! (×0.25)"
        elif effectiveness < 1:
            return f"🔽 No es muy eficaz... (×{effectiveness})"
        elif effectiveness > 4:
            return f"🔥💥 ¡DEVASTADOR! (×{effectiveness})"
        elif effectiveness == 4:
            return "🔥🔥 ¡SÚPER SÚPER EFICAZ! (×4)"
        elif effectiveness > 1:
            return f"🔥 ¡Es súper eficaz! (×{effectiveness})"
        else:
            return ""
