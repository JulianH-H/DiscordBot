import discord
from discord import app_commands
from discord.ext import commands
from utils.combat import CombatUtils
from utils.data_manager import DataManager

class CharacterCommands(commands.Cog):
    """Comandos para gestión de personajes"""
    
    def __init__(self, bot):
        self.bot = bot
        self.data_manager = DataManager()
    
    @app_commands.command(name="crear", description="Crea un nuevo personaje")
    @app_commands.describe(
        nombre="Nombre del personaje",
        vida="Estadística de Vida (1-255)",
        ataque="Estadística de Ataque (1-255)",
        defensa="Estadística de Defensa (1-255)",
        ataque_especial="Estadística de Ataque Especial (1-255)",
        defensa_especial="Estadística de Defensa Especial (1-255)",
        velocidad="Estadística de Velocidad (1-255)",
        tipo1="Tipo principal del personaje",
        tipo2="Tipo secundario (opcional)"
    )
    @app_commands.choices(
        tipo1=[app_commands.Choice(name=t, value=t) for t in CombatUtils.TYPES],
        tipo2=[app_commands.Choice(name=t, value=t) for t in CombatUtils.TYPES]
    )
    async def crear(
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
        """Crea un nuevo personaje con las estadísticas especificadas"""
        
        # Verificar si es admin (pueden usar hasta 700 puntos)
        is_admin = interaction.user.guild_permissions.administrator
        
        # Validar estadísticas
        valid, message = CombatUtils.validate_stats(
            vida, ataque, defensa, ataque_especial, defensa_especial, velocidad, is_admin
        )
        
        if not valid:
            await interaction.response.send_message(
                f"❌ {message}",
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
        
        # Crear personaje
        user_id = str(interaction.user.id)
        
        success = self.data_manager.create_character(
            user_id, nombre, vida, ataque, defensa,
            ataque_especial, defensa_especial, velocidad, tipos
        )
        
        if not success:
            await interaction.response.send_message(
                f"❌ Ya tienes un personaje llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        # Calcular total de stats
        total_stats = vida + ataque + defensa + ataque_especial + defensa_especial + velocidad
        tipos_str = CombatUtils.format_types(tipos)
        
        # Crear embed de confirmación
        embed = discord.Embed(
            title=f"✅ Personaje Creado: {nombre}",
            description=f"Tipo: **{tipos_str}**",
            color=discord.Color.green()
        )
        
        hp_max = vida * 5
        embed.add_field(name="💚 HP", value=f"{hp_max}/{hp_max}", inline=True)
        embed.add_field(name="⚔️ Ataque", value=ataque, inline=True)
        embed.add_field(name="🛡️ Defensa", value=defensa, inline=True)
        embed.add_field(name="✨ Atq. Especial", value=ataque_especial, inline=True)
        embed.add_field(name="🔰 Def. Especial", value=defensa_especial, inline=True)
        embed.add_field(name="⚡ Velocidad", value=velocidad, inline=True)
        
        # Mostrar total de stats y límite
        if is_admin:
            stats_info = f"**{total_stats}** / 700 puntos (Admin)"
        else:
            stats_info = f"**{total_stats}** / 300 puntos\n_Usa objetos de tienda para mejorar hasta 550_"
        
        embed.add_field(name="📊 Total Stats", value=stats_info, inline=False)
        
        hearts = CombatUtils.get_health_hearts(hp_max, hp_max)
        embed.add_field(name="Vida", value=hearts, inline=False)
        
        embed.set_footer(text=f"Creado por {interaction.user.display_name}")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="stats", description="Muestra las estadísticas de un personaje")
    @app_commands.describe(nombre="Nombre del personaje")
    async def stats(self, interaction: discord.Interaction, nombre: str):
        """Muestra las estadísticas de un personaje"""
        
        # Buscar el personaje
        result = self.data_manager.find_character(nombre)
        
        if not result:
            await interaction.response.send_message(
                f"❌ No se encontró el personaje **{nombre}**",
                ephemeral=True
            )
            return
        
        user_id, character = result
        is_enemy = (user_id == "ENEMY")
        
        # Formatear tipos
        tipos_str = CombatUtils.format_types(character['tipos'])
        
        # Crear embed
        title_prefix = "👹" if is_enemy else "📊"
        embed = discord.Embed(
            title=f"{title_prefix} Stats de {nombre}",
            description=f"Tipo: **{tipos_str}**",
            color=discord.Color.dark_red() if is_enemy else discord.Color.blue()
        )
        
        hp_actual = character['hp_actual']
        hp_max = character['hp_max']
        hp_percentage = (hp_actual / hp_max) * 100
        
        hearts = CombatUtils.get_health_hearts(hp_actual, hp_max)
        
        embed.add_field(
            name="💚 HP", 
            value=f"{hp_actual}/{hp_max} ({hp_percentage:.1f}%)",
            inline=False
        )
        embed.add_field(name="Vida", value=hearts, inline=False)
        
        stats = character['stats']
        total_stats = sum(stats.values())
        
        embed.add_field(name="⚔️ Ataque", value=stats['ataque'], inline=True)
        embed.add_field(name="🛡️ Defensa", value=stats['defensa'], inline=True)
        embed.add_field(name="✨ Atq. Especial", value=stats['ataque_especial'], inline=True)
        embed.add_field(name="🔰 Def. Especial", value=stats['defensa_especial'], inline=True)
        embed.add_field(name="⚡ Velocidad", value=stats['velocidad'], inline=True)
        embed.add_field(name="\u200b", value="\u200b", inline=True)
        
        # Mostrar total de stats
        if not is_enemy:
            if total_stats >= 550:
                stats_display = f"**{total_stats}** / 550 ⭐ _MÁXIMO_"
            elif total_stats >= 500:
                stats_display = f"**{total_stats}** / 550 (Usa Mejora+ para mejorar)"
            elif total_stats >= 300:
                stats_display = f"**{total_stats}** / 500 (Usa Mejora para mejorar)"
            else:
                stats_display = f"**{total_stats}** / 300"
        else:
            stats_display = f"**{total_stats}**"
        
        embed.add_field(name="📊 Total Stats", value=stats_display, inline=False)
        
        # Mostrar info de boosts usados (solo para personajes de usuarios)
        if not is_enemy and 'boosts_used' in character:
            boosts = character['boosts_used']
            if boosts['normal'] > 0 or boosts['plus'] > 0:
                boost_info = []
                if boosts['normal'] > 0:
                    boost_info.append(f"Mejoras: {boosts['normal']}")
                if boosts['plus'] > 0:
                    boost_info.append(f"Mejoras+: {boosts['plus']}")
                embed.add_field(
                    name="💎 Objetos Usados",
                    value=" | ".join(boost_info),
                    inline=False
                )
        
        # Obtener el usuario dueño
        if not is_enemy:
            try:
                owner = await self.bot.fetch_user(int(user_id))
                embed.set_footer(text=f"Dueño: {owner.display_name}")
            except:
                pass
        else:
            embed.set_footer(text="Enemigo del servidor")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="lista", description="Muestra tus personajes")
    async def lista(self, interaction: discord.Interaction):
        """Muestra todos los personajes del usuario"""
        
        user_id = str(interaction.user.id)
        characters = self.data_manager.get_user_characters(user_id)
        
        if not characters:
            await interaction.response.send_message(
                "❌ No tienes ningún personaje creado. Usa `/crear` para crear uno.",
                ephemeral=True
            )
            return
        
        # Crear embed
        embed = discord.Embed(
            title=f"📋 Personajes de {interaction.user.display_name}",
            color=discord.Color.purple()
        )
        
        for name, char in characters.items():
            hp_actual = char['hp_actual']
            hp_max = char['hp_max']
            hp_percentage = (hp_actual / hp_max) * 100
            
            tipos_str = CombatUtils.format_types(char['tipos'])
            total_stats = sum(char['stats'].values())
            
            hearts = CombatUtils.get_health_hearts(hp_actual, hp_max)
            
            field_value = (
                f"**Tipo:** {tipos_str}\n"
                f"**HP:** {hp_actual}/{hp_max} ({hp_percentage:.1f}%)\n"
                f"**Total Stats:** {total_stats}\n"
                f"{hearts}"
            )
            
            embed.add_field(name=name, value=field_value, inline=False)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="curar", description="Cura completamente a un personaje")
    @app_commands.describe(nombre="Nombre del personaje a curar")
    async def curar(self, interaction: discord.Interaction, nombre: str):
        """Cura completamente a un personaje"""
        
        user_id = str(interaction.user.id)
        
        # Verificar que el personaje existe y pertenece al usuario
        character = self.data_manager.get_character(user_id, nombre)
        
        if not character:
            await interaction.response.send_message(
                f"❌ No tienes un personaje llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        # Curar el personaje
        self.data_manager.heal_character(user_id, nombre)
        
        hp_max = character['hp_max']
        hearts = CombatUtils.get_health_hearts(hp_max, hp_max)
        
        embed = discord.Embed(
            title=f"✨ {nombre} ha sido curado",
            description=f"HP: {hp_max}/{hp_max}\n{hearts}",
            color=discord.Color.green()
        )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="eliminar", description="Elimina un personaje")
    @app_commands.describe(nombre="Nombre del personaje a eliminar")
    async def eliminar(self, interaction: discord.Interaction, nombre: str):
        """Elimina un personaje del usuario"""
        
        user_id = str(interaction.user.id)
        
        success = self.data_manager.delete_character(user_id, nombre)
        
        if not success:
            await interaction.response.send_message(
                f"❌ No tienes un personaje llamado **{nombre}**",
                ephemeral=True
            )
            return
        
        await interaction.response.send_message(
            f"🗑️ El personaje **{nombre}** ha sido eliminado",
            ephemeral=True
        )
    
    @app_commands.command(name="tutorial", description="Tutorial de creación de personajes")
    async def tutorial(self, interaction: discord.Interaction):
        """Muestra un tutorial interactivo sobre cómo crear personajes"""
        
        # Página 1: Introducción
        embed1 = discord.Embed(
            title="📖 Tutorial de Creación de Personajes",
            description="Aprende a crear y mejorar tus personajes paso a paso",
            color=discord.Color.blue()
        )
        
        embed1.add_field(
            name="🎮 Comando Básico",
            value=(
                "```/crear nombre:MiPersonaje vida:50 ataque:50 defensa:50 "
                "ataque_especial:50 defensa_especial:50 velocidad:50 tipo1:Fuego```"
            ),
            inline=False
        )
        
        embed1.add_field(
            name="📊 Límites de Stats",
            value=(
                "**Usuarios normales:** 30-300 puntos totales\n"
                "**Administradores:** 30-700 puntos totales\n"
                "Cada stat individual: 1-255\n\n"
                "_💡 Distribuye sabiamente tus puntos entre las 6 stats_"
            ),
            inline=False
        )
        
        embed1.add_field(
            name="🔄 Siguiente Paso",
            value="Aprende sobre tipos →",
            inline=False
        )
        
        # Página 2: Tipos
        embed2 = discord.Embed(
            title="📖 Tutorial - Tipos de Personajes",
            description="Los tipos determinan las fortalezas y debilidades en combate",
            color=discord.Color.green()
        )
        
        embed2.add_field(
            name="🔹 Un Tipo",
            value=(
                "```/crear nombre:Charizard ... tipo1:Fuego```\n"
                "Efectividad normal (×0, ×0.5, ×1, ×2)"
            ),
            inline=False
        )
        
        embed2.add_field(
            name="🔹🔹 Doble Tipo",
            value=(
                "```/crear nombre:Charizard ... tipo1:Fuego tipo2:Volador```\n"
                "¡Las efectividades se **multiplican**!\n"
                "Ejemplo: Roca vs Fuego/Volador = **×4 de daño** 🔥💥"
            ),
            inline=False
        )
        
        embed2.add_field(
            name="📋 Ver Tabla de Tipos",
            value="Usa `/tipos` para ver todas las efectividades",
            inline=False
        )
        
        # Página 3: Mejoras
        embed3 = discord.Embed(
            title="📖 Tutorial - Sistema de Mejoras",
            description="Fortalece a tus personajes con objetos de tienda",
            color=discord.Color.gold()
        )
        
        embed3.add_field(
            name="✨ Mejora (300 → 500 pts)",
            value=(
                "1️⃣ Compra **Mejora** en la tienda de Nekotina/NotSoBot\n"
                "2️⃣ Recibes el rol automáticamente al usar el objeto\n"
                "3️⃣ Usa `/mejorar personaje:MiPersonaje stat:Ataque cantidad:20`\n"
                "4️⃣ El rol se consume y tu stat sube\n\n"
                "📌 **Límite:** 500 puntos totales\n"
                "📌 **Boost:** Hasta +20 puntos por uso"
            ),
            inline=False
        )
        
        embed3.add_field(
            name="🌟 Mejora+ (500 → 550 pts)",
            value=(
                "1️⃣ **Requisito:** Tu personaje debe tener 500+ pts totales\n"
                "2️⃣ Compra **Mejora+** en la tienda\n"
                "3️⃣ Usa `/mejorar_plus personaje:MiPersonaje stat:Ataque cantidad:10`\n\n"
                "📌 **Límite:** 550 puntos totales (MÁXIMO)\n"
                "📌 **Boost:** Hasta +10 puntos por uso"
            ),
            inline=False
        )
        
        # Página 4: Combate
        embed4 = discord.Embed(
            title="📖 Tutorial - Sistema de Combate",
            description="Pon a prueba a tus personajes en batalla",
            color=discord.Color.red()
        )
        
        embed4.add_field(
            name="⚔️ Atacar",
            value=(
                "```/atacar usuario:MiPersonaje potencia:90 tipo_ataque:Fuego "
                "categoria:Especial rival:Blastoise```\n\n"
                "**Potencia:** 1-250 (determina el daño base)\n"
                "**Categoría:**\n"
                "• Físico = Usa Ataque vs Defensa\n"
                "• Especial = Usa Atq.Esp vs Def.Esp\n"
                "**Tipo:** Afecta la efectividad según los tipos del rival"
            ),
            inline=False
        )
        
        embed4.add_field(
            name="🎯 Efectividades",
            value=(
                "×0 = No afecta ❌\n"
                "×0.25 = Muy poco eficaz 🔻\n"
                "×0.5 = No muy eficaz 🔽\n"
                "×1 = Normal\n"
                "×2 = Súper eficaz 🔥\n"
                "×4 = ¡SÚPER SÚPER EFICAZ! 🔥🔥"
            ),
            inline=False
        )
        
        # Página 5: Otros Comandos
        embed5 = discord.Embed(
            title="📖 Tutorial - Comandos Útiles",
            description="Gestiona tus personajes fácilmente",
            color=discord.Color.purple()
        )
        
        embed5.add_field(
            name="📊 Ver Estadísticas",
            value=(
                "`/stats nombre:MiPersonaje` - Ver stats de cualquier personaje\n"
                "`/lista` - Ver todos tus personajes\n"
                "`/tipos` - Ver tabla de efectividades"
            ),
            inline=False
        )
        
        embed5.add_field(
            name="💚 Curación",
            value=(
                "`/curar nombre:MiPersonaje` - Restaura HP al máximo\n"
                "_Solo puedes curar tus propios personajes_"
            ),
            inline=False
        )
        
        embed5.add_field(
            name="🗑️ Eliminar",
            value=(
                "`/eliminar nombre:MiPersonaje` - Borra un personaje\n"
                "⚠️ **Esta acción es permanente**"
            ),
            inline=False
        )
        
        embed5.add_field(
            name="🎓 ¿Listo para empezar?",
            value="Usa `/crear` para crear tu primer personaje. ¡Buena suerte! 🍀",
            inline=False
        )
        
        # Enviar el primer embed
        await interaction.response.send_message(
            embed=embed1,
            ephemeral=True
        )
        
        # Enviar los demás embeds
        await interaction.followup.send(embed=embed2, ephemeral=True)
        await interaction.followup.send(embed=embed3, ephemeral=True)
        await interaction.followup.send(embed=embed4, ephemeral=True)
        await interaction.followup.send(embed=embed5, ephemeral=True)

async def setup(bot):
    await bot.add_cog(CharacterCommands(bot))
