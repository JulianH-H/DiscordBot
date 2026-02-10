# 🚀 Guía de Inicio Rápido - Nuevas Características

## ✨ Novedades Principales

### 1. 🔥🔥 Doble Tipo
Ahora puedes crear personajes con **dos tipos** para estrategias más complejas.

```
/crear nombre:Charizard ... tipo1:Fuego tipo2:Volador
```

**Ventaja:** Las efectividades se multiplican
- Roca vs Fuego/Volador = 2× × 2× = **×4 de daño** 💥

### 2. 💎 Sistema de Mejoras con Roles

#### Mejora (300 → 500 pts)
1. Compra "Mejora" en tienda → Recibes rol automático
2. `/mejorar personaje:MiPersonaje stat:Ataque cantidad:20`
3. El rol se consume, tu stat sube

#### Mejora+ (500 → 550 pts)
1. Tu personaje debe tener 500+ pts totales
2. Compra "Mejora+" → Recibes rol automático
3. `/mejorar_plus personaje:MiPersonaje stat:Ataque cantidad:10`

### 3. 👹 Enemigos de Admin
Los administradores pueden crear enemigos poderosos sin límites:

```
/enemy nombre:BossFinal vida:200 ataque:180 ... tipo1:Dragón tipo2:Siniestro
```

- Sin límites de stats
- Privados (solo admins los ven en lista)
- Todos pueden atacarlos

### 4. 📖 Tutorial Interactivo
```
/tutorial
```
Guía paso a paso para nuevos jugadores.

---

## 🎯 Flujo de Juego Típico

### Para Usuarios Nuevos

1. **Crear personaje base**
   ```
   /crear nombre:MiPersonaje vida:50 ataque:50 defensa:50 
          ataque_especial:50 defensa_especial:50 velocidad:50 tipo1:Fuego
   ```
   Total: 300 pts

2. **Participar en combates**
   ```
   /atacar usuario:MiPersonaje potencia:90 tipo_ataque:Fuego 
           categoria:Especial rival:EnemigoDébil
   ```

3. **Ganar dinero/completar misiones** (tu sistema externo)

4. **Comprar "Mejora"** en tienda → Rol automático

5. **Mejorar personaje**
   ```
   /mejorar personaje:MiPersonaje stat:Ataque cantidad:20
   ```
   
6. **Repetir hasta 500 pts**

7. **Comprar "Mejora+"** cuando tengas 500+ pts

8. **Alcanzar el máximo**
   ```
   /mejorar_plus personaje:MiPersonaje stat:Ataque cantidad:10
   ```
   Límite: 550 pts totales

### Para Administradores

1. **Crear enemigos para eventos**
   ```
   /enemy nombre:DragónAnciano vida:150 ataque:140 defensa:120 
          ataque_especial:160 defensa_especial:140 velocidad:100 
          tipo1:Dragón tipo2:Acero
   ```

2. **Gestionar enemigos**
   ```
   /enemigos              # Ver todos
   /curar_enemigo nombre:DragónAnciano
   /eliminar_enemigo nombre:DragónAnciano
   ```

3. **Crear personajes poderosos** (hasta 700 pts)
   ```
   /crear nombre:GuardiánLegendario vida:100 ataque:120 ... 
          tipo1:Psíquico tipo2:Hada
   ```

---

## 🔧 Configuración de Roles de Mejora

### Paso 1: Obtener IDs de Roles

1. Activa **Modo Desarrollador** en Discord:
   - Configuración de Usuario → Avanzado → Modo Desarrollador

2. Click derecho en el rol → **Copiar ID**

### Paso 2: Configurar el Bot

Edita `data/boost_roles.json`:

```json
{
  "boost_normal_role_id": "1234567890123456789",
  "boost_plus_role_id": "9876543210987654321"
}
```

### Paso 3: Configurar Tienda

En Nekotina o NotSoBot:
- Crea item "Mejora" → Al comprar, da rol con ID xxx
- Crea item "Mejora+" → Al comprar, da rol con ID yyy

**¡Importante!** El bot elimina el rol automáticamente al usarlo.

---

## ⚔️ Estrategias de Combate

### Efectividad ×4 (Doble Tipo)

**Ataques devastadores:**
- Roca → Fuego/Volador (×4)
- Eléctrico → Agua/Volador (×4)
- Hielo → Planta/Volador (×4)
- Hielo → Planta/Tierra (×4)

**Defensas sólidas:**
- Acero/Hada resiste muchos tipos
- Fantasma/Siniestro tiene buena cobertura
- Agua/Tierra solo débil a Planta (×4)

### Distribución de Stats Recomendada

**Tanque (300 pts base):**
```
Vida: 80, Defensa: 70, Def.Esp: 70, Ataque: 40, Atq.Esp: 20, Velocidad: 20
```

**Atacante Físico:**
```
Vida: 40, Ataque: 80, Defensa: 50, Def.Esp: 40, Atq.Esp: 20, Velocidad: 70
```

**Atacante Especial:**
```
Vida: 40, Ataque: 20, Defensa: 40, Atq.Esp: 80, Def.Esp: 50, Velocidad: 70
```

**Balanceado:**
```
Vida: 50, Ataque: 50, Defensa: 50, Atq.Esp: 50, Def.Esp: 50, Velocidad: 50
```

---

## 📊 Comandos Más Usados

```bash
# Básicos
/tutorial                        # Ver guía completa
/crear nombre:X ...              # Crear personaje
/lista                           # Ver tus personajes
/stats nombre:X                  # Ver stats de cualquiera

# Combate
/atacar usuario:X ... rival:Y    # Atacar
/tipos                           # Ver efectividades

# Mejoras (requiere roles)
/mejorar personaje:X stat:Ataque cantidad:20
/mejorar_plus personaje:X stat:Ataque cantidad:10

# Administrador
/enemy nombre:X ...              # Crear enemigo
/enemigos                        # Ver enemigos
```

---

## ❓ Preguntas Frecuentes

**P: ¿Puedo cambiar el tipo de mi personaje después de crearlo?**
R: No, tendrías que eliminarlo y crearlo de nuevo.

**P: ¿Los objetos de mejora se acumulan?**
R: Sí, cada objeto te da un rol que se consume al usarlo. Puedes comprar múltiples.

**P: ¿Puedo atacar personajes de otros usuarios?**
R: Sí, cualquiera puede atacar a cualquiera (y a enemigos).

**P: ¿Qué pasa si mi personaje llega a 0 HP?**
R: Queda debilitado y no puede atacar hasta que uses `/curar`.

**P: ¿Los admins pueden crear personajes de usuarios?**
R: No, cada quien crea sus propios personajes. Los admins solo tienen más puntos disponibles (700 vs 300).

**P: ¿Los enemigos reaparecen?**
R: No, los admins deben curarlos con `/curar_enemigo` o crear nuevos.

**P: ¿Puedo tener personajes con los mismos nombres que otros usuarios?**
R: Sí, cada usuario tiene su propio espacio de nombres.

---

¡Buena suerte en tus batallas! 🎮⚔️
