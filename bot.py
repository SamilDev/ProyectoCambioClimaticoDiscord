import discord
import random
import os
from discord.ext import commands
from dotenv import load_dotenv
from discord import app_commands
from discord.ext import tasks

# Cargar el token desde el archivo .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="$", intents=intents) # Usamos $ como prefijo para comandos de texto

# IDs para restringir comandos a un servidor y canal específico

CHANNEL_ID = 1308888678713790525  # Reemplaza con el ID de tu canal 
GUILD_ID = 1308888678713790525  # Reemplaza con el ID de tu servidor

# Sincronizar comandos solo en un servidor específico
@bot.event
async def on_ready():
    guild = discord.Object(id=GUILD_ID)
    await bot.tree.sync(guild=guild)  # Comandos se registran solo en este servidor
    print(f"Bot listo: {bot.user}")


# Lista de tips sobre cambio climático
climate_tips = [
    "🚲 Usa la bicicleta o camina para trayectos cortos en vez del coche.",
    "💡 Apaga las luces que no estés usando para ahorrar energía.",
    "♻️ Recicla papel, plástico y vidrio para reducir residuos.",
    "🌱 Planta un árbol: absorbe CO₂ y mejora la calidad del aire.",
    "🍃 Reduce el consumo de carne para disminuir tu huella de carbono.",
    "🛁 Toma duchas más cortas para ahorrar agua.",
    "🛍️ Evita productos de un solo uso como bolsas y botellas plásticas.",
    "🌞 Usa energía solar siempre que sea posible.",
    "🍽️ Aprovecha las sobras de comida para reducir desperdicio.",
    "🚗 Comparte transporte con amigos o familiares para reducir emisiones.",
    "💧 Repara grifos que gotean para ahorrar agua.",
    "🌾 Compra productos locales para reducir la huella de transporte.",
    "📱 Apaga dispositivos electrónicos cuando no los uses.",
    "🍀 Planta flores que atraigan polinizadores como abejas y mariposas.",
    "📦 Reutiliza cajas y envases antes de tirarlos.",
    "🔥 Reduce el uso de calefacción y aire acondicionado innecesario.",
    "🖨️ Imprime solo lo necesario y usa papel reciclado.",
    "🚿 Instala cabezales de ducha ahorradores de agua.",
    "🎋 Participa en limpieza de playas, ríos o parques locales.",
    "🥕 Compra alimentos de temporada para minimizar transporte y conservantes.",
    "♻️ Separa correctamente los residuos para facilitar el reciclaje.",
    "🚯 No tires basura en la calle ni en espacios naturales.",
    "🌳 Apoya proyectos de reforestación y conservación.",
    "🌍 Educa a otros sobre hábitos sostenibles y cuidado del planeta.",
    "💚 Usa productos de limpieza ecológicos y biodegradables."
]


# Preguntas y respuestas para el quiz
quiz_questions = [
    {"question": "🌍 ¿Cuál es el gas más relacionado con el cambio climático? (responde en minúsculas)", "answer": "co2"},
    {"question": "♻️ ¿Qué símbolo se usa para indicar reciclaje? (palabra)", "answer": "reciclar"},
    {"question": "💡 ¿Es mejor usar bombillas LED o incandescentes? (responde 'led' o 'incandescente')", "answer": "led"},
    {"question": "🌊 ¿Qué porcentaje del agua del planeta es potable? (responde número en %)", "answer": "1"},
    {"question": "🚗 ¿Qué transporte produce menos CO₂ por persona? (bicicleta, coche, avión)", "answer": "bicicleta"},
    {"question": "🌱 ¿Qué proceso realizan las plantas para producir oxígeno?", "answer": "fotosíntesis"},
    {"question": "🔥 ¿Qué efecto produce la quema de combustibles fósiles? (calentamiento global, lluvia ácida, ambos)", "answer": "ambos"},
    {"question": "♻️ ¿Qué materiales se pueden reciclar normalmente? (papel, vidrio, plástico)", "answer": "papel, vidrio, plástico"},
    {"question": "🌿 ¿Qué tipo de energía proviene del sol?", "answer": "solar"},
    {"question": "💧 ¿Qué porcentaje de agua del planeta está disponible para consumo humano? (responde número en %)", "answer": "1"},
    {"question": "🌳 ¿Qué acción ayuda a reducir el CO₂ en el ambiente?", "answer": "plantar árboles"},
    {"question": "🛁 ¿Es mejor bañarse o ducharse para ahorrar agua?", "answer": "ducharse"},
    {"question": "🚯 ¿Qué se debe hacer con la basura para proteger el medio ambiente?", "answer": "tirarla en su lugar"},
    {"question": "🌾 ¿Comprar productos locales ayuda a reducir qué? (huella de carbono, deforestación, consumo de agua)", "answer": "huella de carbono"},
    {"question": "🍃 ¿Reducir el consumo de carne contribuye a disminuir qué gas? (co2, oxígeno, nitrógeno)", "answer": "co2"},
    {"question": "🌍 ¿Cuál es el principal causante del efecto invernadero? (responde en minúsculas)", "answer": "co2"},
    {"question": "🚌 ¿Qué transporte colectivo es más eficiente en emisiones de CO₂?", "answer": "autobús"},
    {"question": "♻️ ¿Qué significa la palabra 'reciclar'?", "answer": "reutilizar"}
]

shop_items = {
    "🌱 Árbol virtual": 50,      # nombre: precio en puntos
    "💎 Gemas extra": 100,
    "🔥 Booster de racha": 75,
    "🎁 Caja sorpresa": 150
}


# Diccionario para almacenar los puntos
# Diccionario que guarda los puntos de cada usuario
user_points = {}  # user_id -> puntos
user_streaks = {} # racha de victorias/respuestas consecutivas


# Archivo para guardar puntos (opcional)
import json
POINTS_FILE = "puntos.json"

def save_points():
    with open(POINTS_FILE, "w") as f:
        json.dump(user_points, f)

# Cargar puntos existentes al iniciar el bot
if os.path.exists(POINTS_FILE):
    with open(POINTS_FILE, "r") as f:
        user_points = json.load(f)


@bot.event
async def on_ready():
    await bot.tree.sync()  # Sincroniza los slash commands
    print(f"Hemos iniciado sesión como {bot.user}")
    send_random_info.start() # Inicia la tarea de enviar tips periódicamente


@tasks.loop(minutes=1)
async def send_random_info():
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        await channel.send(random.choice(climate_tips))
# ---------------------
# Slash Commands
# ---------------------

@bot.tree.command(name="hello", description="Saludar al bot")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message("Hi!")


@bot.tree.command(name="bye", description="Despedirse del bot")
async def bye(interaction: discord.Interaction):
    await interaction.response.send_message("\U0001f642")


@bot.tree.command(name="tip", description="Recibir un consejo sobre cambio climático")
async def tip(interaction: discord.Interaction):
    await interaction.response.send_message(random.choice(climate_tips))


@bot.tree.command(name="co2", description="Datos sobre emisiones de CO₂")
async def co2(interaction: discord.Interaction):
    await interaction.response.send_message(
        "🌍 Cada año emitimos más de **36 mil millones de toneladas de CO₂** "
        "a la atmósfera."
    )


@bot.tree.command(name="quiz", description="Jugar un quiz y ganar puntos")
async def quiz(interaction: discord.Interaction):
    question = random.choice(quiz_questions)
    await interaction.response.send_message(question["question"])

    def check(m):
        return m.author.id == interaction.user.id and m.channel == interaction.channel

    try:
        msg = await bot.wait_for("message", check=check, timeout=15.0)
    except:
        await interaction.followup.send("⏳ ¡Tiempo agotado!")
        return

    user_id = str(interaction.user.id)

    # Inicializar la racha si no existe
    if "user_streaks" not in globals():
        global user_streaks
        user_streaks = {}

    if msg.content.lower() == question["answer"]:
        # Aumentar la racha
        user_streaks[user_id] = user_streaks.get(user_id, 0) + 1
        
        # Calcular puntos: 10 base + 5 extra si hay racha
        puntos_ganados = 10
        if user_streaks[user_id] > 1:
            puntos_ganados += 5

        # Sumar puntos al usuario
        user_points[user_id] = user_points.get(user_id, 0) + puntos_ganados
        save_points()

        await interaction.followup.send(f"✅ ¡Correcto! Ganaste {puntos_ganados} puntos. Ahora tienes {user_points[user_id]} puntos. (Racha: {user_streaks[user_id]})")
    else:
        # Rompe la racha si falla
        user_streaks[user_id] = 0
        await interaction.followup.send(f"❌ Incorrecto. La respuesta correcta era **{question['answer']}**.")




@bot.tree.command(name="puntos", description="Ver tus puntos acumulados")
async def puntos(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    puntos = user_points.get(user_id, 0)
    await interaction.response.send_message(f"🏆 {interaction.user.display_name}, tienes {puntos} puntos.")


# ---------------------
# Comando menú (opcional)
# ---------------------
@bot.tree.command(name="menu", description="Mostrar todos los comandos disponibles")
async def menu(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📜 Menú de Comandos",
        description="Aquí están todos los comandos que puedes usar con slash:",
        color=discord.Color.green()
    )
    
    # Comandos básicos
    embed.add_field(name="/hello", value="Saludar al bot", inline=False)
    embed.add_field(name="/bye", value="Despedirse del bot", inline=False)
    
    # Tips y datos
    embed.add_field(name="/tip", value="Recibir un consejo sobre cambio climático", inline=False)
    embed.add_field(name="/co2", value="Datos sobre emisiones de CO₂", inline=False)
    
    # Quiz y puntos
    embed.add_field(name="/quiz", value="Jugar un quiz y ganar puntos", inline=False)
    embed.add_field(name="/puntos", value="Ver tus puntos acumulados", inline=False)
    
    # Economía
    embed.add_field(name="/daily", value="Reclamar tu recompensa diaria de puntos", inline=False)
    embed.add_field(name="/buy <objeto>", value="Comprar un objeto con tus puntos. Usa `/buy <nombre del objeto>`", inline=False)

    
    # Administración
    embed.add_field(name="/clear <cantidad>", value="Borrar mensajes del chat (requiere permisos)", inline=False)
    embed.add_field(name="/shop", value="Ver todos los objetos disponibles para comprar", inline=False)

    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="clear", description="Borra mensajes del chat")
@app_commands.describe(cantidad="Número de mensajes a borrar")
async def clear(interaction: discord.Interaction, cantidad: int):
    # Verificar permisos
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para borrar mensajes.", ephemeral=True)
        return

    # Borrar mensajes
    deleted = await interaction.channel.purge(limit=cantidad)
    await interaction.response.send_message(f"🧹 Se borraron {len(deleted)} mensajes.", ephemeral=True)

from datetime import datetime, timedelta

user_last_daily = {}  # Guarda el último día que reclamó el daily

@bot.tree.command(name="daily", description="Reclama tu recompensa diaria")
async def daily(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    today = datetime.now().date()

    last = user_last_daily.get(user_id)
    if last == today:
        await interaction.response.send_message("⏳ Ya reclamaste tu daily hoy. Vuelve mañana.", ephemeral=True)
        return

    user_last_daily[user_id] = today
    user_points[user_id] = user_points.get(user_id, 0) + 20  # +20 puntos diarios
    save_points()
    await interaction.response.send_message(f"🎉 ¡Has recibido 20 puntos diarios! Ahora tienes {user_points[user_id]} puntos.")

@bot.tree.command(name="buy", description="Comprar un objeto con tus puntos")
@app_commands.describe(item="El objeto que quieres comprar")
async def buy(interaction: discord.Interaction, item: str):
    user_id = str(interaction.user.id)
    puntos = user_points.get(user_id, 0)

    # Verificar si el objeto existe primero
    if item not in shop_items:
        await interaction.response.send_message(
            f"❌ El objeto '{item}' no existe. Usa `/menu` para ver los objetos disponibles.",
            ephemeral=True
        )
        return

    precio = shop_items[item]

    # Verificar si tiene suficientes puntos
    if puntos < precio:
        await interaction.response.send_message(
            f"❌ No tienes suficientes puntos para comprar {item}. Te faltan {precio - puntos} puntos.",
            ephemeral=True
        )
        return

    # Restar puntos y confirmar compra
    user_points[user_id] -= precio
    save_points()

    await interaction.response.send_message(
        f"✅ ¡Has comprado {item} por {precio} puntos! Te quedan {user_points[user_id]} puntos."
    )

@bot.tree.command(name="shop", description="Ver todos los objetos disponibles para comprar")
async def shop(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛒 Tienda del Bot",
        description="Aquí puedes ver los objetos que puedes comprar con tus puntos:",
        color=discord.Color.blue()
    )

    for item, price in shop_items.items():
        embed.add_field(name=item, value=f"Precio: {price} puntos", inline=False)

    embed.set_footer(text="Usa /buy <nombre del objeto> para comprarlo")
    await interaction.response.send_message(embed=embed)



bot.run(TOKEN)
