import discord
from discord import app_commands
from discord.ext import commands
from utils.combat import CombatUtils
from utils.data_manager import DataManager

class CombatCommands(commands.Cog):
    """Comandos de combate"""
    
    def __init__(self, bot):
        self.bot = bot
        self.data_manager = DataManager()
    
    @app_commands.command(name="atacar", description="Ataca a otro personaje")
    @app_commands.describe(
        usuario="Nombre de tu personaje",
        potencia="Potencia del ataque (1-250)",
        tipo_ataque="Tipo del ataque",
        categoria="Categoría del ataque (Físico o Especial)",
        rival="Nombre del personaje rival"
    )
    @app_commands.choices(
        tipo_ataque=[app_commands.Choice(name=t, value=t) for t in CombatUtils.TYPES],
        categoria=[
            app_commands.Choice(name="Físico", value="fisico"),
            app_commands.Choice(name="Especial", value="especial")
        ]
    )
    async def atacar(
        self,
        interaction: discord.Interaction,
        usuario: str,
        potencia: int,
        tipo_ataque: app_commands.Choice[str],
        categoria: app_commands.Choice[str],
        rival: str
    ):
        """Realiza un ataque de un personaje a otro"""
        
        # Validar potencia
        if potencia < 1 or potencia > 250:
            await interaction.response.send_message(
                "❌ La potencia debe estar entre 1 y 250",
                ephemeral=True
            )
            return
        
        # Verificar que el atacante pertenece al usuario
        user_id = str(interaction.user.id)
        attacker = self.data_manager.get_character(user_id, usuario)
        
        if not attacker:
            await interaction.response.send_message(
                f"❌ No tienes un personaje llamado **{usuario}**",
                ephemeral=True
            )
            return
        
        # Verificar que el atacante tiene HP
        if attacker['hp_actual'] <= 0:
            await interaction.response.send_message(
                f"❌ **{usuario}** está debilitado y no puede atacar",
                ephemeral=True
            )
            return
        
        # Buscar al defensor
        defender_result = self.data_manager.find_character(rival)
        
        if not defender_result:
            await interaction.response.send_message(
                f"❌ No se encontró el personaje **{rival}**",
                ephemeral=True
            )
            return
        
        defender_user_id, defender_char = defender_result
        
        # Verificar que el defensor tiene HP
        if defender_char['hp_actual'] <= 0:
            await interaction.response.send_message(
                f"❌ **{rival}** ya está debilitado",
                ephemeral=True
            )
            return
        
        # Determinar stats según la categoría
        categoria_val = categoria.value
        tipo_ataque_val = tipo_ataque.value
        
        if categoria_val == "fisico":
            attacker_stat = attacker['stats']['ataque']
            defender_stat = defender_char['stats']['defensa']
            stat_name = "Ataque"
            def_name = "Defensa"
        else:  # especial
            attacker_stat = attacker['stats']['ataque_especial']
            defender_stat = defender_char['stats']['defensa_especial']
            stat_name = "Ataque Especial"
            def_name = "Defensa Especial"
        
        # Calcular daño
        damage = CombatUtils.calculate_damage(
            attacker_stat,
            defender_stat,
            potencia,
            tipo_ataque_val,
            defender_char['tipos']  # Ahora es una lista
        )
        
        # Aplicar daño
        new_hp = max(0, defender_char['hp_actual'] - damage)
        self.data_manager.update_character_hp(defender_user_id, rival, new_hp)
        
        # Obtener efectividad
        effectiveness = CombatUtils.get_effectiveness(tipo_ataque_val, defender_char['tipos'])
        effectiveness_msg = CombatUtils.get_effectiveness_message(effectiveness)
        
        # Formatear tipos
        attacker_types_str = CombatUtils.format_types(attacker['tipos'])
        defender_types_str = CombatUtils.format_types(defender_char['tipos'])
        
        # Crear embed de resultado
        embed = discord.Embed(
            title="⚔️ Ataque Realizado",
            color=discord.Color.red() if effectiveness >= 1 else discord.Color.orange()
        )
        
        embed.add_field(
            name="Usuario",
            value=f"**{usuario}** ({attacker_types_str})\n{stat_name}: {attacker_stat}",
            inline=True
        )
        
        embed.add_field(
            name="Rival",
            value=f"**{rival}** ({defender_types_str})\n{def_name}: {defender_stat}",
            inline=True
        )
        
        embed.add_field(name="\u200b", value="\u200b", inline=True)
        
        embed.add_field(
            name="Ataque",
            value=f"Tipo: **{tipo_ataque_val}**\nCategoría: **{categoria.name}**\nPotencia: **{potencia}**",
            inline=True
        )
        
        embed.add_field(
            name="Daño",
            value=f"**{damage} HP**\n{effectiveness_msg}",
            inline=True
        )
        
        embed.add_field(name="\u200b", value="\u200b", inline=True)
        
        # HP del defensor
        hp_max = defender_char['hp_max']
        hp_percentage = (new_hp / hp_max) * 100
        hearts = CombatUtils.get_health_hearts(new_hp, hp_max)
        
        hp_info = f"{new_hp}/{hp_max} ({hp_percentage:.1f}%)\n{hearts}"
        
        if new_hp <= 0:
            hp_info += "\n💀 **¡Debilitado!**"
        
        embed.add_field(
            name=f"HP de {rival}",
            value=hp_info,
            inline=False
        )
        
        embed.set_footer(text=f"Atacante: {interaction.user.display_name}")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="tipos", description="Muestra la tabla de efectividades de tipos")
    async def tipos(self, interaction: discord.Interaction):
        """Muestra información sobre los tipos y sus efectividades"""
        
        embed = discord.Embed(
            title="📊 Tabla de Tipos",
            description="Efectividades de tipos en combate",
            color=discord.Color.blue()
        )
        
        # Información general
        info = (
            "**Efectividades:**\n"
            "🔥 **2x** = Súper eficaz\n"
            "🔽 **0.5x** = No muy eficaz\n"
            "❌ **0x** = No afecta\n\n"
            "Los tipos disponibles son:\n"
        )
        
        # Listar tipos en columnas
        types_list = ", ".join(CombatUtils.TYPES)
        info += f"```{types_list}```"
        
        embed.add_field(
            name="Información",
            value=info,
            inline=False
        )
        
        # Algunos ejemplos importantes
        examples = (
            "**Ejemplos de efectividades:**\n"
            "• Fuego → Planta = **2x** 🔥\n"
            "• Agua → Fuego = **2x** 🔥\n"
            "• Planta → Agua = **2x** 🔥\n"
            "• Normal → Fantasma = **0x** ❌\n"
            "• Eléctrico → Tierra = **0x** ❌\n"
            "• Fuego → Agua = **0.5x** 🔽\n"
        )
        
        embed.add_field(
            name="Ejemplos",
            value=examples,
            inline=False
        )
        
        embed.set_footer(text="Usa estos tipos estratégicamente en combate")
        
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(CombatCommands(bot))
