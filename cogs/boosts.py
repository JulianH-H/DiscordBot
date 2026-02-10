import discord
from discord import app_commands
from discord.ext import commands
from utils.combat import CombatUtils
from utils.data_manager import DataManager
import json
import os

class BoostCommands(commands.Cog):
    """Comandos para mejorar stats usando roles de Discord"""
    
    def __init__(self, bot):
        self.bot = bot
        self.data_manager = DataManager()
        self.load_boost_roles()
    
    def load_boost_roles(self):
        """Carga los IDs de roles de boost desde el archivo de configuración"""
        try:
            with open('data/boost_roles.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.boost_normal_role_id = int(config.get('boost_normal_role_id', 0))
                self.boost_plus_role_id = int(config.get('boost_plus_role_id', 0))
        except:
            self.boost_normal_role_id = 0
            self.boost_plus_role_id = 0
    
    def has_boost_role(self, member: discord.Member, boost_type: str) -> bool:
        """Verifica si el usuario tiene el rol de boost correspondiente"""
        if boost_type == 'normal':
            role_id = self.boost_normal_role_id
        elif boost_type == 'plus':
            role_id = self.boost_plus_role_id
        else:
            return False
        
        if role_id == 0:
            return False
        
        return any(role.id == role_id for role in member.roles)
    
    async def remove_boost_role(self, member: discord.Member, boost_type: str):
        """Remueve el rol de boost después de usarlo"""
        if boost_type == 'normal':
            role_id = self.boost_normal_role_id
        elif boost_type == 'plus':
            role_id = self.boost_plus_role_id
        else:
            return
        
        if role_id == 0:
            return
        
        role = member.guild.get_role(role_id)
        if role and role in member.roles:
            await member.remove_roles(role)
    
    @app_commands.command(name="mejorar", description="Mejora un stat de tu personaje usando Mejora (hasta 500 pts)")
    @app_commands.describe(
        personaje="Nombre de tu personaje",
        stat="Stat a mejorar",
        cantidad="Cantidad de puntos a añadir (máximo 20)"
    )
    @app_commands.choices(stat=[
        app_commands.Choice(name="Vida", value="vida_base"),
        app_commands.Choice(name="Ataque", value="ataque"),
        app_commands.Choice(name="Defensa", value="defensa"),
        app_commands.Choice(name="Ataque Especial", value="ataque_especial"),
        app_commands.Choice(name="Defensa Especial", value="defensa_especial"),
        app_commands.Choice(name="Velocidad", value="velocidad")
    ])
    async def mejorar(
        self,
        interaction: discord.Interaction,
        personaje: str,
        stat: app_commands.Choice[str],
        cantidad: int
    ):
        """Mejora un stat usando el objeto Mejora (límite 500 pts totales)"""
        
        # Verificar que tiene el rol de boost normal
        if not self.has_boost_role(interaction.user, 'normal'):
            await interaction.response.send_message(
                "❌ No tienes el objeto **Mejora**.\n"
                "Compra uno en la tienda de Nekotina o NotSoBot para mejorar tus personajes.",
                ephemeral=True
            )
            return
        
        # Validar cantidad
        if cantidad < 1 or cantidad > 20:
            await interaction.response.send_message(
                "❌ La cantidad debe estar entre 1 y 20 puntos",
                ephemeral=True
            )
            return
        
        # Verificar que el personaje existe y pertenece al usuario
        user_id = str(interaction.user.id)
        character = self.data_manager.get_character(user_id, personaje)
        
        if not character:
            await interaction.response.send_message(
                f"❌ No tienes un personaje llamado **{personaje}**",
                ephemeral=True
            )
            return
        
        # Obtener total actual de stats
        current_total = self.data_manager.get_total_stats(user_id, personaje)
        
        # Validar que no exceda el límite
        valid, message = CombatUtils.validate_total_stats(current_total, cantidad, 'normal')
        
        if not valid:
            await interaction.response.send_message(message, ephemeral=True)
            return
        
        # Aplicar el boost
        stat_name = stat.value
        stat_display = stat.name
        
        old_value = character['stats'][stat_name]
        self.data_manager.apply_stat_boost(user_id, personaje, stat_name, cantidad, 'normal')
        new_value = old_value + cantidad
        new_total = current_total + cantidad
        
        # Remover el rol de boost
        await self.remove_boost_role(interaction.user, 'normal')
        
        # Crear embed de confirmación
        embed = discord.Embed(
            title=f"✨ ¡Mejora Aplicada!",
            description=f"**{personaje}** ha mejorado su {stat_display}",
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name=f"📈 {stat_display}",
            value=f"{old_value} → **{new_value}** (+{cantidad})",
            inline=True
        )
        
        embed.add_field(
            name="📊 Total Stats",
            value=f"{current_total} → **{new_total}** / 500",
            inline=True
        )
        
        remaining = 500 - new_total
        embed.add_field(
            name="💎 Mejoras Restantes",
            value=f"{remaining} puntos hasta el límite",
            inline=False
        )
        
        if new_total >= 500:
            embed.add_field(
                name="🌟 ¡Límite Alcanzado!",
                value="Ahora puedes usar **Mejora+** para llegar a 550 puntos",
                inline=False
            )
        
        embed.set_footer(text="El objeto Mejora ha sido consumido")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="mejorar_plus", description="Mejora un stat usando Mejora+ (de 500 a 550 pts)")
    @app_commands.describe(
        personaje="Nombre de tu personaje",
        stat="Stat a mejorar",
        cantidad="Cantidad de puntos a añadir (máximo 10)"
    )
    @app_commands.choices(stat=[
        app_commands.Choice(name="Vida", value="vida_base"),
        app_commands.Choice(name="Ataque", value="ataque"),
        app_commands.Choice(name="Defensa", value="defensa"),
        app_commands.Choice(name="Ataque Especial", value="ataque_especial"),
        app_commands.Choice(name="Defensa Especial", value="defensa_especial"),
        app_commands.Choice(name="Velocidad", value="velocidad")
    ])
    async def mejorar_plus(
        self,
        interaction: discord.Interaction,
        personaje: str,
        stat: app_commands.Choice[str],
        cantidad: int
    ):
        """Mejora un stat usando el objeto Mejora+ (límite 550 pts totales)"""
        
        # Verificar que tiene el rol de boost plus
        if not self.has_boost_role(interaction.user, 'plus'):
            await interaction.response.send_message(
                "❌ No tienes el objeto **Mejora+**.\n"
                "Compra uno en la tienda de Nekotina o NotSoBot para mejorar tus personajes más allá de 500 pts.",
                ephemeral=True
            )
            return
        
        # Validar cantidad
        if cantidad < 1 or cantidad > 10:
            await interaction.response.send_message(
                "❌ La cantidad debe estar entre 1 y 10 puntos",
                ephemeral=True
            )
            return
        
        # Verificar que el personaje existe y pertenece al usuario
        user_id = str(interaction.user.id)
        character = self.data_manager.get_character(user_id, personaje)
        
        if not character:
            await interaction.response.send_message(
                f"❌ No tienes un personaje llamado **{personaje}**",
                ephemeral=True
            )
            return
        
        # Obtener total actual de stats
        current_total = self.data_manager.get_total_stats(user_id, personaje)
        
        # Validar que no exceda el límite
        valid, message = CombatUtils.validate_total_stats(current_total, cantidad, 'plus')
        
        if not valid:
            await interaction.response.send_message(message, ephemeral=True)
            return
        
        # Aplicar el boost
        stat_name = stat.value
        stat_display = stat.name
        
        old_value = character['stats'][stat_name]
        self.data_manager.apply_stat_boost(user_id, personaje, stat_name, cantidad, 'plus')
        new_value = old_value + cantidad
        new_total = current_total + cantidad
        
        # Remover el rol de boost
        await self.remove_boost_role(interaction.user, 'plus')
        
        # Crear embed de confirmación
        embed = discord.Embed(
            title=f"🌟 ¡Mejora+ Aplicada!",
            description=f"**{personaje}** ha mejorado su {stat_display}",
            color=discord.Color.purple()
        )
        
        embed.add_field(
            name=f"📈 {stat_display}",
            value=f"{old_value} → **{new_value}** (+{cantidad})",
            inline=True
        )
        
        embed.add_field(
            name="📊 Total Stats",
            value=f"{current_total} → **{new_total}** / 550",
            inline=True
        )
        
        remaining = 550 - new_total
        
        if new_total >= 550:
            embed.add_field(
                name="🏆 ¡LÍMITE MÁXIMO!",
                value="Tu personaje ha alcanzado el máximo poder (550 pts)",
                inline=False
            )
        else:
            embed.add_field(
                name="💎 Mejoras+ Restantes",
                value=f"{remaining} puntos hasta el límite máximo",
                inline=False
            )
        
        embed.set_footer(text="El objeto Mejora+ ha sido consumido")
        
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(BoostCommands(bot))
