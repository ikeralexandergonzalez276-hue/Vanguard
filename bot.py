import os
import datetime
import discord
from discord.ext import commands
from discord import app_commands

# PEGA TU TOKEN NUEVO AQUÍ ADENTRO DE LAS COMILLAS:
TOKEN = os.getenv("DISCORD_TOKEN")

os.makedirs("transcripciones", exist_ok=True)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

class VanguardBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(PanelMenuView())
        self.add_view(TicketControlView())
        await self.tree.sync()

bot = VanguardBot()

class TicketModal(discord.ui.Modal):
    def __init__(self, categoria: str):
        super().__init__(title=f"Vanguard | {categoria}")
        self.categoria = categoria

        self.nick = discord.ui.TextInput(
            label="Nick en el juego / Nick no jogo",
            placeholder="Ej: IkerPro99",
            required=True,
            max_length=30
        )
        self.idioma = discord.ui.TextInput(
            label="Idioma (Español / Português)",
            placeholder="ES o PT",
            required=True,
            max_length=15
        )
        self.detalles = discord.ui.TextInput(
            label="Detalles / Detalhes",
            style=discord.TextStyle.paragraph,
            placeholder="Explica tu solicitud o problema...",
            required=True,
            max_length=500
        )

        self.add_item(self.nick)
        self.add_item(self.idioma)
        self.add_item(self.detalles)

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        user = interaction.user

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        cat_channel = discord.utils.get(guild.categories, name="📩 TICKETS")
        if not cat_channel:
            cat_channel = await guild.create_category("📩 TICKETS")

        canal_nombre = f"{self.categoria.lower()}-{user.name}"
        channel = await guild.create_text_channel(
            name=canal_nombre,
            category=cat_channel,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title=f"🛡️ Vanguard Core | {self.categoria}",
            description=f"Bienvenido {user.mention}. El Staff te atenderá pronto.\nBem-vindo {user.mention}. A Staff irá atendê-lo em breve.",
            color=discord.Color.from_rgb(56, 189, 248)
        )
        embed.add_field(name="🎮 Nick", value=self.nick.value, inline=True)
        embed.add_field(name="🌎 Idioma", value=self.idioma.value.upper(), inline=True)
        embed.add_field(name="📝 Detalles / Detalhes", value=self.detalles.value, inline=False)
        embed.set_footer(text=f"ID Usuario: {user.id}")

        await channel.send(content=f"{user.mention}", embed=embed, view=TicketControlView())
        await interaction.response.send_message(f"✅ Ticket creado en {channel.mention}", ephemeral=True)

class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔒 Cerrar y Guardar / Fechar", style=discord.ButtonStyle.red, custom_id="vanguard_close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("⏳ Guardando transcripción...", ephemeral=True)
        
        channel = interaction.channel
        fecha = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        nombre_archivo = f"transcripciones/{channel.name}_{fecha}.txt"

        mensajes = []
        async for msg in channel.history(limit=500, oldest_first=True):
            hora = msg.created_at.strftime("%H:%M")
            contenido = msg.content if msg.content else "[Embed / Archivo adjunto]"
            mensajes.append(f"[{hora}] {msg.author.name}: {contenido}")

        with open(nombre_archivo, "w", encoding="utf-8") as f:
            f.write(f"=== VANGUARD CORE | TRANSCRIPCIÓN ===\n")
            f.write(f"Canal: {channel.name} | Cerrado por: {interaction.user.name} | Fecha: {fecha}\n")
            f.write("=" * 50 + "\n\n")
            f.write("\n".join(mensajes))

        await channel.delete()

class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Reclutamiento / Recrutamento", description="Postúlate para entrar a la Guild", emoji="⚔️", value="Reclutamiento"),
            discord.SelectOption(label="Soporte General / Suporte", description="Dudas, rangos o ayuda técnica", emoji="🛠️", value="Soporte"),
            discord.SelectOption(label="Reportes / Denúncias", description="Reportar un problema o jugador", emoji="🚨", value="Reporte")
        ]
        super().__init__(placeholder="Selecciona una opción / Escolha uma opção...", min_values=1, max_values=1, options=options, custom_id="vanguard_select_menu")

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(TicketModal(categoria=self.values[0]))

class PanelMenuView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

@bot.tree.command(name="panel", description="Despliega el centro de control de Vanguard")
@app_commands.checks.has_permissions(administrator=True)
async def panel(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⚔️ VANGUARD CORE | Centro de Atención",
        description=(
            "🇪🇸 **Español:** Selecciona una categoría en el menú de abajo para abrir un canal privado con el Staff.\n\n"
            "🇧🇷 **Português:** Selecione uma categoria no menu abaixo para abrir um canal privado com a Staff."
        ),
        color=discord.Color.from_rgb(43, 45, 49)
    )
    embed.set_footer(text="Vanguard Core System • ES / PT")
    await interaction.channel.send(embed=embed, view=PanelMenuView())
    await interaction.response.send_message("✅ Panel desplegado correctamente.", ephemeral=True)

@bot.event
async def on_ready():
    print(f"🔥 VANGUARD CORE ONLINE: Conectado como {bot.user}")

bot.run(TOKEN)
