import discord
from discord.ext import commands
import json
import os
import asyncio

class CombatBot(commands.Bot):
    """Bot principal de combate"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        
        super().__init__(
            command_prefix="!",  # Prefix para comandos de texto (no usado con slash commands)
            intents=intents,
            help_command=None
        )
    
    async def setup_hook(self):
        """Se ejecuta cuando el bot está listo para cargar extensiones"""
        # Cargar todos los cogs
        cogs = ['cogs.characters', 'cogs.combat', 'cogs.admin', 'cogs.boosts']
        
        for cog in cogs:
            try:
                await self.load_extension(cog)
                print(f"✅ Cog cargado: {cog}")
            except Exception as e:
                print(f"❌ Error al cargar {cog}: {e}")
        
        # Sincronizar comandos con Discord
        try:
            synced = await self.tree.sync()
            print(f"✅ {len(synced)} comandos sincronizados con Discord")
        except Exception as e:
            print(f"❌ Error al sincronizar comandos: {e}")
    
    async def on_ready(self):
        """Se ejecuta cuando el bot está conectado y listo"""
        print(f"\n{'='*50}")
        print(f"🤖 Bot conectado como: {self.user}")
        print(f"📊 ID: {self.user.id}")
        print(f"🌐 Servidores: {len(self.guilds)}")
        print(f"{'='*50}\n")
        
        # Establecer estado del bot
        await self.change_presence(
            activity=discord.Game(name="Sistema de Combate | /crear")
        )
    
    async def on_command_error(self, ctx, error):
        """Manejo de errores global"""
        if isinstance(error, commands.CommandNotFound):
            return
        
        print(f"Error: {error}")

def load_config():
    """Carga la configuración desde config.json"""
    config_path = "config.json"
    
    if not os.path.exists(config_path):
        print("❌ Error: No se encontró el archivo config.json")
        print("📝 Crea un archivo config.json con tu token de Discord")
        print('   Formato: {"token": "TU_TOKEN_AQUI"}')
        exit(1)
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    if config.get('token') == 'TU_TOKEN_AQUI':
        print("❌ Error: Debes configurar tu token en config.json")
        print("📝 Reemplaza 'TU_TOKEN_AQUI' con tu token real de Discord")
        print("🔗 Obtén tu token en: https://discord.com/developers/applications")
        exit(1)
    
    return config

def main():
    """Función principal"""
    print("\n🚀 Iniciando Discord Combat Bot...")
    
    # Cargar configuración
    config = load_config()
    token = config['token']
    
    # Crear y ejecutar bot
    bot = CombatBot()
    
    try:
        bot.run(token)
    except discord.LoginFailure:
        print("\n❌ Error de autenticación: Token inválido")
        print("🔑 Verifica que el token en config.json sea correcto")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")

if __name__ == "__main__":
    main()
