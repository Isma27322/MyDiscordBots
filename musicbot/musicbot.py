import discord
from discord.ext import commands
from discord import app_commands
import youtube_dl
import asyncio

# Bot command prefix is no longer strictly needed for slash commands
# BOT_PREFIX = '!'

def read_bot_token():
  with open('../Tokens/MusicBotToken.txt', 'r') as file:
    return file.read().strip()


BOT_TOKEN = read_bot_token()

# Enable intents (required for certain events)
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix=None, intents=intents)  # Prefix is not mandatory for slash commands
tree = app_commands.CommandTree(bot)

# Configure youtube_dl options
ydl_opts = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0'
}

ffmpeg_options = {
    'options': '-vn'
}

ytdl = youtube_dl.YoutubeDL(ydl_opts)

voice_clients = {}

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}')
    # Synchronize the application commands with Discord
    await tree.sync()  # Globally, or specify a guild ID for guild-specific commands
    print("Slash commands synced!")

@tree.command(name="join", description="Joins the voice channel of the user.")
@app_commands.guild_only()
async def join(interaction: discord.Interaction):
    if interaction.user.voice is None:
        await interaction.response.send_message("You are not connected to a voice channel.", ephemeral=True)
        return

    voice_channel = interaction.user.voice.channel
    if interaction.guild.id in voice_clients:
        await voice_clients[interaction.guild.id].move_to(voice_channel)
    else:
        voice_clients[interaction.guild.id] = await voice_channel.connect()
    await interaction.response.send_message(f"Joined **{voice_channel.name}**.", ephemeral=True)

@tree.command(name="leave", description="Leaves the current voice channel.")
@app_commands.guild_only()
async def leave(interaction: discord.Interaction):
    if interaction.guild.id in voice_clients:
        await voice_clients[interaction.guild.id].disconnect()
        del voice_clients[interaction.guild.id]
        await interaction.response.send_message("Left the voice channel.", ephemeral=True)
    else:
        await interaction.response.send_message("I am not currently in a voice channel.", ephemeral=True)

@tree.command(name="play", description="Plays music from a YouTube URL.")
@app_commands.guild_only()
async def play(interaction: discord.Interaction, url: str):
    if interaction.user.voice is None:
        await interaction.response.send_message("You are not connected to a voice channel.", ephemeral=True)
        return

    voice_channel = interaction.user.voice.channel
    if interaction.guild.id not in voice_clients:
        voice_clients[interaction.guild.id] = await voice_channel.connect()

    vc = voice_clients[interaction.guild.id]

    await interaction.response.defer()  # Acknowledge the interaction as it might take some time

    try:
        loop = asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=False))
    except Exception as e:
        await interaction.followup.send(f"Could not find or play the URL: `{url}`\nError: `{e}`")
        return

    if 'entries' in data:
        # take first item from a playlist
        data = data['entries'][0]

    filename = data['url']
    player = discord.FFmpegPCMAudio(filename, **ffmpeg_options)

    if vc.is_playing():
        vc.stop()
    vc.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
    await interaction.followup.send(f"Now playing: **{data['title']}**")

bot.run(BOT_TOKEN)
