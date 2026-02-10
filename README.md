# 🤖 Discord Combat Bot

Bot de Discord con sistema de combate por turnos inspirado en Pokémon.

## 📋 Características

- ✨ Crear personajes con estadísticas personalizadas
- 🔥🔥 **Sistema de doble tipo** (efectividad hasta ×4)
- ⚔️ Sistema de combate con tipos y efectividades
- 💚 Visualización de vida con emojis de corazones
- 📊 Tabla de efectividades completa (18 tipos)
- 🔧 Gestión de personajes (crear, eliminar, curar)
- 💎 **Sistema de mejoras** con roles de Discord (hasta 550 pts)
- 👹 **Enemigos de administrador** sin límites
- 📖 **Tutorial interactivo** para nuevos jugadores

## 🚀 Instalación

### 1. Requisitos Previos
- Python 3.8 o superior
- Una cuenta de Discord
- Token de bot de Discord

### 2. Obtener el Token del Bot

1. Ve a [Discord Developer Portal](https://discord.com/developers/applications)
2. Clic en "New Application"
3. Dale un nombre a tu aplicación
4. Ve a la sección "Bot" en el menú lateral
5. Clic en "Add Bot"
6. En "TOKEN", clic en "Reset Token" y copia el token generado
7. **IMPORTANTE**: Activa estos permisos:
   - `MESSAGE CONTENT INTENT`
   - `SERVER MEMBERS INTENT`
8. Ve a "OAuth2" > "URL Generator"
9. Selecciona los scopes: `bot` y `applications.commands`
10. Selecciona los permisos: `Send Messages`, `Embed Links`, `Use Slash Commands`
11. Copia la URL generada y úsala para invitar el bot a tu servidor

### 3. Configuración

1. Abre el archivo `config.json`
2. Reemplaza `TU_TOKEN_AQUI` con el token que copiaste:
```json
{
  "token": "TU_TOKEN_REAL_AQUI",
  "prefix": "/"
}
```

3. **[OPCIONAL]** Configura los roles de boost en `data/boost_roles.json`:
```json
{
  "boost_normal_role_id": "ID_DEL_ROL_MEJORA",
  "boost_plus_role_id": "ID_DEL_ROL_MEJORA_PLUS"
}
```
- Para obtener el ID de un rol: Activa Modo Desarrollador en Discord > Click derecho en el rol > Copiar ID
- Estos roles se dan automáticamente cuando los usuarios compran objetos en tiendas como Nekotina o NotSoBot

### 4. Instalación de Dependencias

```bash
pip install -r requirements.txt
```

### 5. Ejecutar el Bot

```bash
python main.py
```

Si todo está correcto, verás:
```
✅ Cog cargado: cogs.characters
✅ Cog cargado: cogs.combat
✅ X comandos sincronizados con Discord
==================================================
🤖 Bot conectado como: TuBot#1234
📊 ID: 123456789
🌐 Servidores: 1
==================================================
```

## 📖 Comandos Disponibles

### 👤 Gestión de Personajes

#### `/crear`
Crea un nuevo personaje con estadísticas personalizadas.

**Parámetros:**
- `nombre`: Nombre del personaje
- `vida`: Stat de Vida (1-255) - *Se multiplica x5 para HP total*
- `ataque`: Stat de Ataque (1-255)
- `defensa`: Stat de Defensa (1-255)
- `ataque_especial`: Stat de Ataque Especial (1-255)
- `defensa_especial`: Stat de Defensa Especial (1-255)
- `velocidad`: Stat de Velocidad (1-255)
- `tipo1`: Tipo principal del personaje
- `tipo2`: Tipo secundario (opcional)

**Límites:**
- **Usuarios:** 30-300 puntos totales
- **Administradores:** 30-700 puntos totales

**Ejemplo:**
```
/crear nombre:Charizard vida:78 ataque:84 defensa:78 ataque_especial:109 
       defensa_especial:85 velocidad:50 tipo1:Fuego tipo2:Volador
```

#### `/stats`
Muestra las estadísticas de un personaje.

**Parámetros:**
- `nombre`: Nombre del personaje a consultar

**Ejemplo:**
```
/stats nombre:Charizard
```

#### `/lista`
Muestra todos tus personajes creados con su estado actual.

#### `/curar`
Restaura completamente el HP de un personaje.

**Parámetros:**
- `nombre`: Nombre del personaje a curar

**Ejemplo:**
```
/curar nombre:Charizard
```

#### `/eliminar`
Elimina permanentemente un personaje tuyo.

**Parámetros:**
- `nombre`: Nombre del personaje a eliminar

**Ejemplo:**
```
/eliminar nombre:Charizard
```

#### `/tutorial`
Muestra un tutorial interactivo completo sobre cómo crear y mejorar personajes.

**Ejemplo:**
```
/tutorial
```

---

### 💎 Sistema de Mejoras

#### `/mejorar`
Mejora un stat de tu personaje usando el objeto **Mejora** (de 300 a 500 pts).

**Requisitos:**
- Tener el rol "Mejora" (obtenido al comprar en tienda)
- Tu personaje debe tener menos de 500 pts totales

**Parámetros:**
- `personaje`: Nombre de tu personaje
- `stat`: Stat a mejorar (Vida, Ataque, Defensa, etc.)
- `cantidad`: Puntos a añadir (1-20)

**Ejemplo:**
```
/mejorar personaje:Charizard stat:Ataque cantidad:20
```

#### `/mejorar_plus`
Mejora un stat usando el objeto **Mejora+** (de 500 a 550 pts).

**Requisitos:**
- Tener el rol "Mejora+" (obtenido al comprar en tienda)
- Tu personaje debe tener 500+ pts totales

**Parámetros:**
- `personaje`: Nombre de tu personaje
- `stat`: Stat a mejorar
- `cantidad`: Puntos a añadir (1-10)

**Ejemplo:**
```
/mejorar_plus personaje:Charizard stat:Ataque cantidad:10
```

---

### ⚔️ Sistema de Combate

#### `/atacar`
Realiza un ataque de tu personaje a otro.

**Parámetros:**
- `usuario`: Nombre de tu personaje atacante
- `potencia`: Potencia del ataque (1-250)
- `tipo_ataque`: Tipo del movimiento (afecta efectividad)
- `categoria`: Físico (usa Ataque/Defensa) o Especial (usa Atq.Esp/Def.Esp)
- `rival`: Nombre del personaje a atacar

**Ejemplo:**
```
/atacar usuario:Charizard potencia:90 tipo_ataque:Fuego categoria:Especial rival:Blastoise
```

#### `/tipos`
Muestra información sobre la tabla de tipos y efectividades.

**Ejemplo:**
```
/tipos
```

---

### 👹 Comandos de Administrador

#### `/enemy`
**[SOLO ADMINS]** Crea un enemigo sin límites de stats.

**Parámetros:**
- `nombre`: Nombre del enemigo
- `vida`, `ataque`, `defensa`, etc.: Stats sin límites
- `tipo1`: Tipo principal
- `tipo2`: Tipo secundario (opcional)

**Ejemplo:**
```
/enemy nombre:BossFinal vida:200 ataque:180 defensa:150 
       ataque_especial:200 defensa_especial:150 velocidad:120 tipo1:Dragón tipo2:Siniestro
```

#### `/enemigos`
**[SOLO ADMINS]** Lista todos los enemigos creados.

#### `/curar_enemigo`
**[SOLO ADMINS]** Cura completamente a un enemigo.

**Parámetros:**
- `nombre`: Nombre del enemigo

#### `/eliminar_enemigo`
**[SOLO ADMINS]** Elimina un enemigo.

**Parámetros:**
- `nombre`: Nombre del enemigo

## 🎮 Sistema de Combate

### Fórmula de Daño

```
Daño = 0.01 × Efectividad × 90 × (((0.2×100+1) × Ataque × Potencia / (25 × Defensa)) + 2)
```

Donde:
- **Efectividad**: Basada en la tabla de tipos (0x, 0.25x, 0.5x, 1x, 2x, 4x)
- **Ataque**: Stat de Ataque (físico) o Ataque Especial (especial)
- **Defensa**: Stat de Defensa (físico) o Defensa Especial (especial)
- **Potencia**: Valor entre 1-250 elegido por el usuario

### Sistema de HP

- **HP Total**: `Stat Vida × 5`
- **Visualización**: 10 corazones que cambian según el porcentaje
  - ❤️ Corazón rojo: HP disponible
  - 💔 Corazón roto: Transición
  - 🖤 Corazón vacío: HP perdido

**Ejemplos:**
- 100% HP: ❤️❤️❤️❤️❤️❤️❤️❤️❤️❤️
- 90% HP: ❤️❤️❤️❤️❤️❤️❤️❤️❤️💔
- 50% HP: ❤️❤️❤️❤️❤️💔🖤🖤🖤🖤
- 10% HP: ❤️💔🖤🖤🖤🖤🖤🖤🖤🖤
- 0% HP: 🖤🖤🖤🖤🖤🖤🖤🖤🖤🖤 💀

### Sistema de Tipos

#### Tipos Disponibles
Normal, Fuego, Agua, Planta, Eléctrico, Hielo, Lucha, Veneno, Tierra, Volador, Psíquico, Bicho, Roca, Fantasma, Dragón, Siniestro, Acero, Hada

#### Doble Tipo
Los personajes pueden tener 1 o 2 tipos. Cuando tienen 2 tipos, **las efectividades se multiplican**:

**Ejemplos:**
- Fuego → Planta/Acero (2× × 2×) = **×4 de daño** 🔥💥
- Agua → Fuego/Roca (2× × 2×) = **×4 de daño**
- Roca → Fuego/Volador (2× × 2×) = **×4 de daño**
- Eléctrico → Agua/Volador (2× × 2×) = **×4 de daño**
- Normal → Roca/Fantasma (0.5× × 0×) = **×0 (no afecta)**

#### Efectividades

- **×4** 🔥💥 SÚPER SÚPER EFICAZ (doble tipo favorable)
- **×2** 🔥 Súper eficaz
- **×1** - Neutral
- **×0.5** 🔽 No muy eficaz
- **×0.25** 🔻 Muy poco eficaz (doble tipo resistente)
- **×0** ❌ No afecta

---

## 💎 Sistema de Mejoras

Los personajes pueden mejorar sus stats más allá de los límites iniciales usando objetos de tienda.

### Progresión de Stats

1. **Creación Base** (30-300 pts)
   - Usuarios normales: 30-300 puntos totales
   - Administradores: 30-700 puntos totales

2. **Con Mejora** (300-500 pts)
   - Compra el objeto "Mejora" en Nekotina/NotSoBot
   - Al usar el objeto, recibes automáticamente el rol en Discord
   - Usa `/mejorar` para añadir hasta +20 pts a cualquier stat
   - Puedes usar múltiples objetos hasta llegar a 500 pts

3. **Con Mejora+** (500-550 pts) 
   - Requiere tener 500+ pts totales primero
   - Compra el objeto "Mejora+" en la tienda
   - Usa `/mejorar_plus` para añadir hasta +10 pts
   - **Límite máximo: 550 puntos totales**

### Cómo Funciona

#### Sistema Automático con Roles
1. Compras "Mejora" o "Mejora+" en la tienda de Discord (Nekotina/NotSoBot)
2. Al usar el objeto, la tienda te da automáticamente un rol temporal
3. Usas el comando `/mejorar` o `/mejorar_plus`
4. El bot detecta tu rol, aplica la mejora y **consume el rol**
5. ¡Listo! Tu personaje ahora es más fuerte

#### Configuración de Roles
Los administradores deben configurar los IDs de roles en `data/boost_roles.json`:
```json
{
  "boost_normal_role_id": "123456789012345678",
  "boost_plus_role_id": "987654321098765432"
}
```

### Límites y Restricciones

- **Mejora**: Solo funciona hasta 500 pts totales
- **Mejora+**: Solo funciona de 500 a 550 pts totales
- Los roles se consumen automáticamente al usarlos
- Cada uso de Mejora puede dar hasta +20 pts
- Cada uso de Mejora+ puede dar hasta +10 pts
- El límite absoluto es **550 puntos totales**

## 📁 Estructura del Proyecto

```
discord-combat-bot/
├── main.py                      # Archivo principal del bot
├── config.json                  # Configuración (TOKEN)
├── requirements.txt             # Dependencias de Python
├── README.md                    # Este archivo
├── start.bat                    # Script de inicio (Windows)
├── start.sh                     # Script de inicio (Linux/Mac)
├── cogs/                        # Módulos de comandos
│   ├── characters.py           # Comandos de personajes
│   ├── combat.py               # Comandos de combate
│   ├── admin.py                # Comandos de administrador
│   └── boosts.py               # Sistema de mejoras
├── utils/                       # Utilidades
│   ├── __init__.py
│   ├── combat.py               # Lógica de combate
│   └── data_manager.py         # Gestión de datos
└── data/                        # Datos del bot
    ├── type_effectiveness.json # Tabla de efectividades
    ├── boost_roles.json        # IDs de roles de mejora
    ├── characters.json         # Base de datos de personajes (auto)
    └── enemies.json            # Base de datos de enemigos (auto)
```

## 🛠️ Solución de Problemas

### El bot no se conecta
- Verifica que el token en `config.json` sea correcto
- Asegúrate de que el bot tenga los intents activados en el Developer Portal

### Los comandos no aparecen
- Espera unos minutos después de invitar el bot (Discord tarda en sincronizar)
- Verifica que el bot tenga el permiso "Use Application Commands"

### Error al crear personaje
- Verifica que las estadísticas estén entre 1 y 255
- Asegúrate de no tener un personaje con el mismo nombre

## 🤝 Soporte

Si tienes problemas:
1. Verifica que Python esté actualizado (3.8+)
2. Reinstala las dependencias: `pip install -r requirements.txt --upgrade`
3. Revisa los logs en la consola para ver errores específicos

## 📝 Notas

- Los personajes se guardan en `data/characters.json`
- Cada usuario puede tener múltiples personajes
- Los personajes persisten entre reinicios del bot
- El sistema soporta hasta ~100 usuarios sin problemas de rendimiento

---

¡Disfruta del bot! 🎮⚔️
