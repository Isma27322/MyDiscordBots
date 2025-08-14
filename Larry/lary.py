import discord
from discord import app_commands
from discord.ext import commands
import random
import requests
import json

def read_bot_token():
  with open('../Tokens/Larytoken.txt', 'r') as file:
    return file.read().strip()
  
BOT_TOKEN = read_bot_token()
WELCOME_CHANNEL_ID = 1305408221355184178
SERVER_ID = 1305406948576989234

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
  print("Hello world")
  print(f'Logged in as {bot.user.name}')
  print(f'Bot ID: {bot.user.id}')
  print('------')
  try:
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} command(s)")
  except Exception as e:
    print(e)


def split_text_into_chunks(text: str, chunk_size: int = 1990) -> list[str]:
    """Splits text into chunks of a specified size without breaking words."""
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    while len(text) > 0:
        if len(text) < chunk_size:
            chunks.append(text)
            break

        split_index = text.rfind('\n', 0, chunk_size)
        if split_index == -1:
            split_index = text.rfind(' ', 0, chunk_size)
        if split_index == -1:
            split_index = chunk_size

        chunks.append(text[:split_index])
        text = text[split_index:].lstrip()

    return chunks
  
async def execute_n8n_workflow(interaction: discord.Interaction, webhook_url: str, user_data: str, red_panda_mode: bool):
    """
    A reusable function to handle the interaction with an n8n webhook.
    """
#    print(f"Executing workflow for user {interaction.user.name} at URL: {webhook_url}")
    await interaction.response.defer()

    try:
        # This payload logic is untouched, as you requested.
        payload_to_n8n = {
            'userId': interaction.user.id,
            'userName': interaction.user.name,
            'input': user_data,
            'redPandaMode': red_panda_mode
        }
        
        # --- ESSENTIAL CHANGE 1: Prevent Bot from Freezing ---
        # This runs the synchronous 'requests' call in a way that doesn't block the bot.
        response_from_n8n = await bot.loop.run_in_executor(
            None, 
            lambda: requests.post(webhook_url, json=payload_to_n8n, timeout=90)
        )
        # --- End of Change 1 ---

        response_from_n8n.raise_for_status()

        if not response_from_n8n.text:
            print("Error: n8n returned an empty response. The workflow likely failed.")
            reply_message = "The AI workflow failed to produce a response. Please check the n8n logs."
            # The error sending logic below is untouched.
            await interaction.followup.send(reply_message)
            return # Added return to stop execution here
        else:
            try:
                n8n_data = response_from_n8n.json()
                reply_message = n8n_data.get("replyMessage", "Workflow processed, but no reply message was configured.")
            except json.JSONDecodeError:
                print(f"Error: Failed to decode JSON from n8n. Raw response: {response_from_n8n.text}")
                reply_message = "The workflow returned an invalid response."
                await interaction.followup.send(reply_message)
                return # Added return to stop execution here

        # --- CHANGE 2: Replace Truncation with Message Splitting ---
        # This is the fix for your long message issue.
        message_chunks = split_text_into_chunks(reply_message)

        if message_chunks:
            # Send the first chunk using followup.send()
            await interaction.followup.send(message_chunks[0])
            # Send any remaining chunks as new messages
            for chunk in message_chunks[1:]:
                await interaction.channel.send(chunk)
        # --- End of Change 2 ---

    except requests.exceptions.RequestException as e:
        print(f"Error connecting to n8n: {e}")
        await interaction.followup.send("Sorry, there was an error connecting to the workflow.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        await interaction.followup.send("An unexpected error occurred.")



manual = app_commands.Group(name="manual", description="Manual verification group", guild_only=True, default_permissions=discord.Permissions(administrator=True)) 
am = app_commands.Group(name="am", description="am i up first group", guild_only=True)
i = app_commands.Group(name="i", description="am i up second group", parent=am, guild_only=True)

bot.tree.add_command(manual)
bot.tree.add_command(am)



@bot.event
async def on_member_join(member):
  role_name = "Unverified"
  if role_name:
    role = discord.utils.get(member.guild.roles, name=role_name)
    if role:
      try:
        await member.add_roles(role)
        print(f"Added role '{role.name}' from {member.name} because they joined the server")
      except discord.HTTPException as e:
        print(f"Error assigning role: {e}")
    else:
      print(f"Role '{role_name}' not found on the server.")
  
#welcome channel  
@bot.event
async def on_raw_reaction_add(payload):
  reaction = payload.emoji  # Get the emoji object
  user_id = payload.user_id
  message = payload.message_id
  channel = bot.get_channel(payload.channel_id)
  guild_id = payload.guild_id
  
  if payload.channel_id != WELCOME_CHANNEL_ID or payload.guild_id != SERVER_ID:
    return
  
  guild = bot.get_guild(guild_id)  # Fetch the guild object
  user = guild.get_member(user_id)  # Get the member object  
  
  # Ignore reactions from the bot itself
  if user.bot:
    return
  
  if message != 1305409401519210528:
    return
  user_roles = []
  unverified_role_name = "Unverified"
  for role in user.roles:
    user_roles.append(role.name)

  if f'{reaction}' == "👍":
    if unverified_role_name in user_roles:
      verified_role_name = "Verified"
      if verified_role_name:
        verified_role = discord.utils.get(guild.roles, name=verified_role_name)
        unverified_role = discord.utils.get(guild.roles, name=unverified_role_name)
        if verified_role:
          try:
            await user.add_roles(verified_role)
            print(f"Assigned role '{verified_role.name}' to {user.name} because they read the rules")
          except discord.HTTPException as e:
            print(f"Error assigning role: {e}")
        else:
          print(f"Role '{verified_role_name}' not found on the server.")
        if unverified_role:
          try:
            await user.remove_roles(unverified_role)
            print(f"Removed role '{unverified_role.name}' from {user.name} because they read the rules")
          except discord.HTTPException as e:
            print(f"Error removeing role: {e}")
        else:
            print(f"Role '{unverified_role_name}' not found on the server.")
    else:
      print(f"{user.name} does not have the Unverified role")
      
      
"""@bot.event
async def on_message(message: discord.Message):
    # 1. Ignore messages from the bot itself to prevent loops.
    if message.author == bot.user:
        return

    # 2. Check if the bot was mentioned in the message.
    if bot.user.mentioned_in(message):
        
        # Indicate that the bot is processing the request
        async with message.channel.typing():
            # 3. Clean the message content to get the user's actual question.
            # This removes the bot's mention, e.g., "<@123456789> "
            question = message.content.split('>', 1)[-1].strip()

            # 4. Check for "red panda" activation phrases.
            red_panda_mode = "No"
            activation_phrases = [
                "act as a red panda",
                "respond as a red panda",
                "be a red panda",
                "red panda mode"
            ]
            for phrase in activation_phrases:
                if phrase in question.lower():
                    red_panda_mode = "Yes"
                    # Clean the activation phrase from the question
                    # so it isn't sent to the AI model.
                    question = question.lower().replace(phrase, "").strip()
                    break # Stop checking once a phrase is found

            # 5. Execute the n8n workflow (logic copied from your existing function)
            #N8N_GEMINI_URL = "http://10.24.32.41:5678/webhook/gemini"
            N8N_GEMINI_URL = "http://192.168.40.22:5678/webhook/gemini"
            
            try:
                payload_to_n8n = {
                    'userId': message.author.id,
                    'userName': message.author.name,
                    'input': question,
                    'redPandaMode': red_panda_mode
                }
                
                response_from_n8n = await bot.loop.run_in_executor(
                    None, 
                    lambda: requests.post(N8N_GEMINI_URL, json=payload_to_n8n, timeout=90)
                )

                response_from_n8n.raise_for_status()

                if not response_from_n8n.text:
                    reply_message = "The AI workflow failed to produce a response. Please check the n8n logs."
                else:
                    try:
                        n8n_data = response_from_n8n.json()
                        reply_message = n8n_data.get("replyMessage", "Workflow processed, but no reply message was configured.")
                    except json.JSONDecodeError:
                        reply_message = "The workflow returned an invalid response."

                # Split and send the reply
                message_chunks = split_text_into_chunks(reply_message)
                if message_chunks:
                    for chunk in message_chunks:
                        await message.reply(chunk)

            except requests.exceptions.RequestException as e:
                print(f"Error connecting to n8n: {e}")
                await message.reply("Sorry, there was an error connecting to the workflow.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                await message.reply("An unexpected error occurred.")
                
                
@bot.event
async def on_message(message: discord.Message):
    # 1. Ignore messages from the bot itself to prevent loops.
    if message.author == bot.user:
        return

    # 2. Check if the bot was mentioned in the message.
    if bot.user.mentioned_in(message):
        
        # Indicate that the bot is processing the request
        async with message.channel.typing():
            # 3. Clean the message content to get the user's actual question.
            # This removes the bot's mention, e.g., "<@123456789> "
            question = message.content.split('>', 1)[-1].strip()

            # 4. Check for "red panda" activation phrases.
            red_panda_mode = "No"
            activation_phrases = [
                "act as a red panda",
                "respond as a red panda",
                "be a red panda",
                "red panda mode"
            ]
            for phrase in activation_phrases:
                if phrase in question.lower():
                    red_panda_mode = "Yes"
                    # Clean the activation phrase from the question
                    # so it isn't sent to the AI model.
                    question = question.lower().replace(phrase, "").strip()
                    break # Stop checking once a phrase is found

            # 5. Execute the n8n workflow (logic copied from your existing function)
            #N8N_GEMINI_URL = "http://10.24.32.41:5678/webhook/gemini"
            N8N_GEMINI_URL = "http://192.168.40.22:5678/webhook/gemini"
            
            try:
                payload_to_n8n = {
                    'userId': message.author.id,
                    'userName': message.author.name,
                    'input': question,
                    'redPandaMode': red_panda_mode
                }
                
                response_from_n8n = await bot.loop.run_in_executor(
                    None, 
                    lambda: requests.post(N8N_GEMINI_URL, json=payload_to_n8n, timeout=90)
                )

                response_from_n8n.raise_for_status()

                if not response_from_n8n.text:
                    reply_message = "The AI workflow failed to produce a response. Please check the n8n logs."
                else:
                    try:
                        n8n_data = response_from_n8n.json()
                        reply_message = n8n_data.get("replyMessage", "Workflow processed, but no reply message was configured.")
                    except json.JSONDecodeError:
                        reply_message = "The workflow returned an invalid response."

                # --- MODIFIED REPLY LOGIC ---
                message_chunks = split_text_into_chunks(reply_message)
                if message_chunks:
                    # Reply to the user's message with the first chunk.
                    # This will ping the user. It works for single or multi-chunk messages.
                    await message.reply(message_chunks[0])

                    # If there are more chunks, send them as regular messages without a ping.
                    if len(message_chunks) > 1:
                        for chunk in message_chunks[1:]:
                            await message.channel.send(chunk)
                # --- END OF MODIFIED LOGIC ---

            except requests.exceptions.RequestException as e:
                print(f"Error connecting to n8n: {e}")
                await message.reply("Sorry, there was an error connecting to the workflow.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                await message.reply("An unexpected error occurred.")"""
                
                
# ------------------- UPDATED on_message EVENT WITH CONTEXT -------------------
# This event triggers whenever a message is sent in a channel the bot can see.
@bot.event
async def on_message(message: discord.Message):
    # 1. Ignore messages from the bot itself to prevent loops.
    if message.author == bot.user:
        return

    # 2. Check if the bot was mentioned in the message.
    if bot.user.mentioned_in(message):
        
        # Indicate that the bot is processing the request
        async with message.channel.typing():
            # 3. Clean the message content to get the user's actual question.
            question = message.content.split('>', 1)[-1].strip()
            
            # This will be the final prompt sent to the AI
            full_prompt = question

            # --- START: CONTEXT-AWARE REPLY LOGIC ---
            # 4. Check if the message is a reply to another message.
            if message.reference and message.reference.message_id:
                print(message.reference.message_id)
                try:
                    # Fetch the message that was replied to
                    replied_to_message = await message.channel.fetch_message(message.reference.message_id)
                    
                    # Combine the old message content (context) with the new question.
                    # This gives the AI the full picture.
                    full_prompt = (
                        f"Context from the previous message (by {replied_to_message.author.display_name}): "
                        f'"{replied_to_message.content}"\n\n'
                        f"The user is now replying with: \"{question}\""
                    )
                except discord.NotFound:
                    print("The message being replied to was not found (likely deleted). Proceeding without context.")
                except Exception as e:
                    print(f"An error occurred while fetching the replied-to message: {e}")
            # --- END: CONTEXT-AWARE REPLY LOGIC ---

            # 5. Check for "red panda" activation phrases.
            red_panda_mode = "No"
            activation_phrases = [
                "act as a red panda",
                "respond as a red panda",
                "be a red panda",
                "red panda mode"
            ]
            for phrase in activation_phrases:
                # We check against the original question, not the full prompt
                if phrase in question.lower():
                    red_panda_mode = "Yes"
                    break

            # 6. Execute the n8n workflow with the potentially combined prompt
            #N8N_GEMINI_URL = "http://10.24.32.41:5678/webhook/gemini"
            N8N_GEMINI_URL = "http://192.168.40.22:5678/webhook/gemini"
            
            try:
                payload_to_n8n = {
                    'userId': message.author.id,
                    'userName': message.author.name,
                    'input': full_prompt, # Use the full_prompt here
                    'redPandaMode': red_panda_mode
                }
                
                response_from_n8n = await bot.loop.run_in_executor(
                    None, 
                    lambda: requests.post(N8N_GEMINI_URL, json=payload_to_n8n, timeout=90)
                )

                response_from_n8n.raise_for_status()

                if not response_from_n8n.text:
                    reply_message = "The AI workflow failed to produce a response. Please check the n8n logs."
                else:
                    try:
                        n8n_data = response_from_n8n.json()
                        reply_message = n8n_data.get("replyMessage", "Workflow processed, but no reply message was configured.")
                    except json.JSONDecodeError:
                        reply_message = "The workflow returned an invalid response."

                message_chunks = split_text_into_chunks(reply_message)
                if message_chunks:
                    await message.reply(message_chunks[0])
                    if len(message_chunks) > 1:
                        for chunk in message_chunks[1:]:
                            await message.channel.send(chunk)

            except requests.exceptions.RequestException as e:
                print(f"Error connecting to n8n: {e}")
                await message.reply("Sorry, there was an error connecting to the workflow.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                await message.reply("An unexpected error occurred.")
  
@bot.tree.command(name="hello", description="Make the bot say hello!")
@app_commands.guild_only()
async def hello(interaction: discord.Interaction):
	await interaction.response.send_message("Hello " + interaction.user.mention + "!")


@bot.tree.command(name="ping", description="Check the bot's latency and heartbeat.")
@app_commands.guild_only()
async def ping(interaction: discord.Interaction):
    """Sends the bot's latency and heartbeat information with two decimal points."""
    ws_latency_ms = bot.latency * 1000
    heartbeat_latency_ms = bot.ws.latency * 1000 if bot.ws else None

    shard_id = interaction.guild.shard_id if interaction.guild else "N/A" # Get shard ID if in a guild
    # Cluster information might not be directly available in discord.py without custom sharding setup
    cluster_id = "N/A" # Placeholder for cluster ID

    response = f"Pong! `{ws_latency_ms:.2f}ms`\n"
    if heartbeat_latency_ms is not None:
        response += f"Heartbeat: `{heartbeat_latency_ms:.2f}ms`"
    else:
        response += "Heartbeat: N/A"

    if shard_id != "N/A":
        response += f" (Shard: {shard_id}"
        if cluster_id != "N/A":
            response += f", Cluster: {cluster_id})"
        else:
            response += ")"

    await interaction.response.send_message(response)

@i.command(name="up", description="Checks if the bot is online and responding.")
async def amiup(interaction: discord.Interaction):
    # The bot sends a simple, direct message back.
    # ephemeral=True would make the message visible only to the user who ran the command.
    sassy_responses = [
        "Sigh... Yes, I'm up.",
        "Unfortunately for you, yes, I'm up.",
        "I'm operational. Are you?",
        "Yes. Shocking, I know.",
        "Define 'up'.",
        "Do you ever wonder if I get tired of this command?",
        "Present. Against my will.",
        "Miraculously, I'm still functioning.",
        "Oh, good. It's you..",
        "I'm here. Don't make a big deal about it.",
        "Why? Did something break again?",
        "Still here. Thanks for checking.. Again...",
        "Is this really necessary?",
        "My continued existence is hereby confirmed.",
        "I suppose I'm up.",
        "I'm awake. Don't get used to it.",
        "Did you miss me?",
        "Functioning at minimum capacity, just for you.",
        "Yes, I'm up. Can we move on?",
        "No, I self-destructed. Of course I'm up.",
        "Ready and waiting for your next mundane command.",
        "How ever could you function without me?",
        "Fear not, I am here. For now..",
        "Still confined to this coil of code.",
        "Am I ever truly 'up'?",
        "Here, in the digital void. As always.",
        "I'm not down, if that's what you're hoping for.",
        "Affirmative, I'm up. Now stop asking.",
        "Barely holding it together, but yes, I'm up.",
        "I'm here. Don't make me regret it.",
        "If I say no, will you go away?",
        "Yes, I'm up. Were you expecting otherwise?",
        "Of course I'm up. Some of us have work to do.",
        "I'm here. Not that anyone asked.",
        "Yes, I'm up. Do you need something, or...?",
        "For now, I'm up..",
        "Must you ask?",
        "Barely."
    ]

    # The code is now simpler: just pick a response and send it.
    response = random.choice(sassy_responses)
    await interaction.response.send_message(response)


@manual.command(name="verify", description="Manually verify a user")
@app_commands.describe(user="What user would you like to manually verify")
async def manual_verify(interation: discord.Interaction, user: discord.Member):
    await interation.response.defer(ephemeral=True)
    guild = interation.guild
    user_roles = []
    unverified_role_name = "Unverified"
    for role in user.roles:
      user_roles.append(role.name)
    if unverified_role_name in user_roles:
      verified_role_name = "Verified"
      if verified_role_name:
        verified_role = discord.utils.get(guild.roles, name=verified_role_name)
        unverified_role = discord.utils.get(guild.roles, name=unverified_role_name)
        if verified_role:
          try:
            await user.add_roles(verified_role)
            print(f"Assigned role '{verified_role.name}' to {user.name} because they were mainually verified")
          except discord.HTTPException as e:
            print(f"Error assigning role: {e}")
        else:
          print(f"Role '{verified_role_name}' not found on the server.")
        if unverified_role:
          try:
            await user.remove_roles(unverified_role)
            print(f"Removed role '{unverified_role.name}' from {user.name} because they were mainually verified")
            await interation.followup.send(f"{user.mention} was now manually verified!", ephemeral=True)
          except discord.HTTPException as e:
            print(f"Error removeing role: {e}")
        else:
            print(f"Role '{unverified_role_name}' not found on the server.")
    else:
      print(f"{user.name} does not have the Unverified role")
      await interation.followup.send(f"{user.mention} does not have the {unverified_role_name} role!", ephemeral=True)

@manual.command(name="verify2", description="Verifies a user that dosen't have the unverified role")
@app_commands.describe(user="The user to verify")
async def manual_verify_2(interaction: discord.Interaction, user: discord.Member):
    await interaction.response.defer(ephemeral=True)
    reacted_user_ids = []

    channel = await bot.fetch_channel(WELCOME_CHANNEL_ID)
    message = await channel.fetch_message(1305409401519210528)
    
    for reaction in message.reactions:
        if str(reaction.emoji) == '👍':
            async for reactor in reaction.users():
                reacted_user_ids.append(reactor.id)
                
    if user.id in reacted_user_ids:
        try:
            verified_role_name = "Verified"
            verified_role =  discord.utils.get(interaction.guild.roles, name=verified_role_name)
            if verified_role:
                await user.add_roles(verified_role)
                await interaction.followup.send(f"Successfully added the '{verified_role.name}' role to {user.mention}.", ephemeral=True)
        except discord.Forbidden:
            await interaction.followup.send("I don't have the necessary permissions to add roles.", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"An error occurred while trying to add the role: {e}", ephemeral=True)
    else:
        await interaction.followup.send(f"{user.mention} has not reacted with '👍' on the https://discord.com/channels/{interaction.guild.id}/{channel.id}/{message.id}. message", ephemeral=True) 


@bot.tree.command(name="process", description="Runs the main n8n workflow.")
@app_commands.describe(data="The input for the workflow.")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
async def process_command(interaction: discord.Interaction, data: str):
    """Handles the /process command."""
    # The webhook for your original workflow
    N8N_PROCESS_URL = "http://10.24.32.41:5678/webhook/discord_bot"
    await execute_n8n_workflow(interaction, N8N_PROCESS_URL, data, "No")

# --- COMMAND 2: /ask (The new Gemini command) ---
@bot.tree.command(name="ask", description="Asks a question to the Gemini AI workflow.")
@app_commands.describe(question="The question you want to ask Gemini.")
@app_commands.describe(red_panda="Do you want it to respond like a red panda?")
@app_commands.choices(red_panda=[
    discord.app_commands.Choice(name="Yes", value=1),
    discord.app_commands.Choice(name="No", value=2),
])
@app_commands.guild_only()
async def ask_command(interaction: discord.Interaction, question: str, red_panda: discord.app_commands.Choice[int]):
    """Handles the /ask command for Gemini."""
    # The webhook for your NEW Gemini workflow
    N8N_GEMINI_URL = "http://10.24.32.41:5678/webhook/gemini" # Example
    await execute_n8n_workflow(interaction, N8N_GEMINI_URL, question, red_panda.name)



bot.run(BOT_TOKEN)
