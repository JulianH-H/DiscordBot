import discord
from discord import app_commands
from discord.ext import commands
from utils.combat import CombatUtils
from utils.data_manager import DataManager

class AdminCommands(commands.Cog):
    """Comandos exclusivos para administradores"""
    
    def __init__(self, bot):
        self.bot = bot
        self.data_manager = DataManager()
    
    @app_commands.command(name="enemy", description="[ADMIN] Crea un enemigo")
    @app_commands.describe(
        nombre="Nombre del enemigo",
        vida="Estadística de Vida (sin límite)",
        ataque="Estadística de Ataque (sin límite)",
        defensa="Estadística de Defensa (sin límite)",
        ataque_especial="Estadística de Ataque Especial (sin límite)",
        defensa_especial="Estadística de Defensa Especial (sin límite)",
        velocidad="Estadística de Velocidad (sin límite)",
        tipo1="Tipo principal del enemigo",
        tipo2="Tipo secundario (opcional)"
    )
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.choices(
        tipo1=[app_commands.Choice(name=t, value=t) for t in CombatUtils.TYPES],
        tipo2=[app_commands.Choice(name=t, value=t) for t in CombatUtils.TYPES]
    )
    async def enemy(
        self, 
        interaction: discord.Interaction,
        nombre: str,
        vida: int,
        ataque: int,
        defensa: int,
        ataque_especial: int,
        defensa_especial: int,
        velocidad: int,
        tipo1: app_commands.Choice[str],
        tipo2: app_commands.Choice[str] = None
    ):
        """Crea un enemigo (sin límites de stats)"""
        
        # Validar que las stats sean positivas
        stats = [vida, ataque, defensa, ataque_especial, defensa_especial, velocidad]
        if any(stat < 1 for stat in stats):
            await interaction.response.send_message(
                "❌ Todas las estadísticas deben ser al menos 1",
                ephemeral=True
            )
            return
        
        # Construir lista de tipos
        tipos = [tipo1.value]
        if tipo2 is not None:
            if tipo2.value == tipo1.value:
                await interaction.response.send_message(
                    "❌ No puedes usar el mismo tipo dos veces",
                    ephemeral=True
                )
                return
            tipos.append(tipo2.value)
        
        # Crear enemigo
        success = self.data_manager.create_enemy(
            nombre, vida, ataque, defensa,
            ataque_especial, defensa_especial, velocidad, tipos
        )
        
        if not success:
            await interaction.response.send_message(
                f"❌ Ya existe un enemigo llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        # Crear embed de confirmación
        tipos_str = CombatUtils.format_types(tipos)
        total_stats = sum(stats)
        
        embed = discord.Embed(
            title=f"👹 Enemigo Creado: {nombre}",
            description=f"Tipo: **{tipos_str}**",
            color=discord.Color.dark_red()
        )
        
        hp_max = vida * 5
        embed.add_field(name="💀 HP", value=f"{hp_max}/{hp_max}", inline=True)
        embed.add_field(name="⚔️ Ataque", value=ataque, inline=True)
        embed.add_field(name="🛡️ Defensa", value=defensa, inline=True)
        embed.add_field(name="✨ Atq. Especial", value=ataque_especial, inline=True)
        embed.add_field(name="🔰 Def. Especial", value=defensa_especial, inline=True)
        embed.add_field(name="⚡ Velocidad", value=velocidad, inline=True)
        embed.add_field(name="📊 Total Stats", value=f"**{total_stats}** puntos", inline=False)
        
        hearts = CombatUtils.get_health_hearts(hp_max, hp_max)
        embed.add_field(name="Vida", value=hearts, inline=False)
        
        embed.set_footer(text=f"Creado por {interaction.user.display_name} | Enemigos son privados")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="enemigos", description="[ADMIN] Lista todos los enemigos")
    @app_commands.checks.has_permissions(administrator=True)
    async def enemigos(self, interaction: discord.Interaction):
        """Lista todos los enemigos creados"""
        
        enemies = self.data_manager.list_enemies()
        
        if not enemies:
            await interaction.response.send_message(
                "❌ No hay enemigos creados. Usa `/enemy` para crear uno.",
                ephemeral=True
            )
            return
        
        embed = discord.Embed(
            title="👹 Lista de Enemigos",
            description=f"Total: {len(enemies)} enemigos",
            color=discord.Color.dark_red()
        )
        
        for name, enemy in enemies.items():
            hp_actual = enemy['hp_actual']
            hp_max = enemy['hp_max']
            hp_percentage = (hp_actual / hp_max) * 100
            
            tipos_str = CombatUtils.format_types(enemy['tipos'])
            total_stats = sum(enemy['stats'].values())
            
            hearts = CombatUtils.get_health_hearts(hp_actual, hp_max)
            
            field_value = (
                f"**Tipo:** {tipos_str}\n"
                f"**HP:** {hp_actual}/{hp_max} ({hp_percentage:.1f}%)\n"
                f"**Total Stats:** {total_stats}\n"
                f"{hearts}"
            )
            
            embed.add_field(name=name, value=field_value, inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="curar_enemigo", description="[ADMIN] Cura completamente a un enemigo")
    @app_commands.describe(nombre="Nombre del enemigo a curar")
    @app_commands.checks.has_permissions(administrator=True)
    async def curar_enemigo(self, interaction: discord.Interaction, nombre: str):
        """Cura completamente a un enemigo"""
        
        success = self.data_manager.heal_enemy(nombre)
        
        if not success:
            await interaction.response.send_message(
                f"❌ No existe un enemigo llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        enemy = self.data_manager.get_enemy(nombre)
        hp_max = enemy['hp_max']
        hearts = CombatUtils.get_health_hearts(hp_max, hp_max)
        
        embed = discord.Embed(
            title=f"✨ {nombre} ha sido curado",
            description=f"HP: {hp_max}/{hp_max}\n{hearts}",
            color=discord.Color.green()
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="eliminar_enemigo", description="[ADMIN] Elimina un enemigo")
    @app_commands.describe(nombre="Nombre del enemigo a eliminar")
    @app_commands.checks.has_permissions(administrator=True)
    async def eliminar_enemigo(self, interaction: discord.Interaction, nombre: str):
        """Elimina un enemigo"""
        
        success = self.data_manager.delete_enemy(nombre)
        
        if not success:
            await interaction.response.send_message(
                f"❌ No existe un enemigo llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        await interaction.response.send_message(
            f"🗑️ El enemigo **{nombre}** ha sido eliminado",
            ephemeral=True
        )
    
    @enemy.error
    @enemigos.error
    @curar_enemigo.error
    @eliminar_enemigo.error
    async def admin_command_error(self, interaction: discord.Interaction, error):
        """Manejo de errores para comandos de admin"""
        if isinstance(error, app_commands.errors.MissingPermissions):
            await interaction.response.send_message(
                "❌ Este comando es solo para administradores del servidor",
                ephemeral=True
            )

async def setup(bot):
    await bot.add_cog(AdminCommands(bot))
