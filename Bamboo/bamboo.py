import discord
from discord import app_commands
from discord.ext import commands
import random
import requests
#from bamboochat import AI_bot


def read_bot_token():
  with open('../Tokens/BambooToken.txt', 'r') as file:
    return file.read().strip()

def remove_pipe_and_after(string):
  if "|" not in string:
    return string
  else:
    return string[:string.index("|")]


BOT_TOKEN = read_bot_token()
N8N_WEBHOOK_URL = "http://10.24.32.41:5678/webhook-test/bamboo-chat-discord"


bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())


@bot.event
async def on_ready():
  print("Hello world")
  try:
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} command(s)")
#    await bot.change_presence(activity=discord.CustomActivity("Hanging out with bambeno 🩷"))
  except Exception as e:
    print(e)



@bot.event
async def on_message(message):
    """Handles incoming messages."""
    # 1. Ignore messages sent by the bot itself
    if message.author == bot.user:
        return

    # 2. Check if the bot was mentioned (pinged) in the message
    if bot.user.mentioned_in(message):
        # Let the user know the bot is "thinking" by showing a typing indicator
        async with message.channel.typing():
            try:
                # 3. Prepare data for the n8n webhook
                # Remove the bot's mention from the message to get the clean prompt
                clean_content = message.content.replace(f'<@{bot.user.id}>', '').strip()

                payload = {
                    "message": clean_content,
                    "channelId": str(message.channel.id),
                    "userId": str(message.author.id),
		    "userName": str(message.author.name)
                }

                # 4. Call the n8n webhook
                response = requests.post(N8N_WEBHOOK_URL, json=payload, timeout=120)
                response.raise_for_status()  # Raise an exception for bad status codes

                # 5. Process the response from n8n
                n8n_response = response.json()
                ai_reply = n8n_response.get('reply', 'Sorry, something went wrong and I could not get a response.')

                # 6. Send the AI's response as a reply to the original message
                await message.reply(ai_reply)

            except requests.exceptions.RequestException as e:
                print(f"Error calling n8n webhook: {e}")
                await message.reply("Sorry, I had trouble connecting to my brain. Please try again later.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                await message.reply("An unexpected error occurred.")

@bot.tree.command(name="say", description="Have me say something in a channel!")
@app_commands.describe(thing_to_say="what should I say?")
@app_commands.describe(channel="where should I send the message?")
@app_commands.guild_only()
async def say(interaction: discord.Interaction, thing_to_say: str, channel: discord.TextChannel):
  await interaction.response.send_message("The message is sent", ephemeral=True)
  await channel.send(thing_to_say)

@bot.tree.command(name="redpandafact", description="Get a fun and insteresting fact about red pandas!!!")
@app_commands.guild_only()
async def redpandafact(interation: discord.Interaction):
  redpandafacts = []
  with open('redpandafacts.txt', 'r') as redpandafactslist:
    for fact in redpandafactslist:
      redpandafacts.append(fact.strip().strip('.'))
  index = random.randint(0, len(redpandafacts) - 1)
  await interation.response.send_message(redpandafacts[index])




@bot.tree.command(name="secret_command", description="This command is only for a specific user.")
@app_commands.default_permissions()  # By default, no one has permission
async def secret_command(interaction: discord.Interaction):
    if interaction.user.id == ALLOWED_USER_ID:
        await interaction.response.send_message("You have access to this secret command!", ephemeral=True)
    else:
        # This message should ideally not be seen as the command is hidden
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)

bot.run(BOT_TOKEN)
