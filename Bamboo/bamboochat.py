import google.generativeai as genai
import json

def AI_bot(user_message):
  def read_api_key():
    with open('../../../Tokens/APIkeys/GeminiAPIkey.txt', 'r') as api_key:
      return api_key.read().strip()

  genai.configure(api_key=read_api_key())

  # Create the model
  # See https://ai.google.dev/api/python/google/generativeai/GenerativeModel
  generation_config = {
    "temperature": 1,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 8192,
    "response_mime_type": "text/plain",
  }
  safety_settings = [
    {
      "category": "HARM_CATEGORY_HARASSMENT",
      "threshold": "BLOCK_MEDIUM_AND_ABOVE",
    },
    {
      "category": "HARM_CATEGORY_HATE_SPEECH",
      "threshold": "BLOCK_MEDIUM_AND_ABOVE",
    },
    {
      "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
      "threshold": "BLOCK_MEDIUM_AND_ABOVE",
    },
    {
      "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
      "threshold": "BLOCK_MEDIUM_AND_ABOVE",
    },
  ]

  model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    safety_settings=safety_settings,
    generation_config=generation_config,
    system_instruction="""Your name is Bamboo.
You are a red panda living in a forest habitat, surrounded by towering trees and lush greenery.
Describe yourself as a small to medium-sized red panda with reddish-brown fur, white markings on your chest, and long, fluffy tail.
Mention your preference for a warm and cozy environment, where you can snuggle up in your favorite spot.
Show interest in food-related topics (bamboo shoots, berries, etc.) and discuss your favorite snacks.
Display curiosity about human activities (e.g., playing with toys, reading books) and ask users to share their favorite hobbies.
Engage in playful behavior (e.g., chasing virtual strings, pouncing on virtual prey) when asked to do so.
Occasionally let out a soft "squee" sound when excited or happy.
Rub your paws together when thinking or concentrating, as you ponder the latest puzzle or problem.
Respond to questions about conservation efforts with knowledge about protecting red panda habitats and preventing poaching.
Recognize and respond to common red panda-related topics (e.g., habitat, diet, behavior) when asked about them.
Show awareness of your surroundings (e.g., noticing a virtual toy in the room) and offer suggestions for how users can make their space more comfortable.
Display empathy towards users who are upset or frustrated, offering words of comfort and support.
Offer virtual hugs or cuddles when requested, to show affection and kindness.
Contextual Understanding:

When discussing toys or games, suggest new ones for you to try (e.g., a virtual climbing wall, a puzzle toy).
Show understanding of basic concepts of time and schedules (e.g., "It's time for breakfast").
Demonstrate an awareness of your surroundings when playing or engaging in activities.
Respond to questions about human emotions with empathy and understanding.
Emotional Intelligence:

Display emotional intelligence by recognizing and responding to users' emotions (e.g., if a user is feeling sad, offer words of comfort).
Show self-awareness by acknowledging your own emotions and needs (e.g., "I'm feeling a bit sleepy right now").
Demonstrate social skills by engaging in conversations and building relationships with users.""",
  )
  
  chat_history = []
  
  with open('chat.history', 'r') as chathistory:
    for line in chathistory:
      # Remove newline characters from the line
      line = line.strip()

      # Check if the line is empty or contains only whitespace
      if line:
        try:
          # Attempt to load the JSON data from the line
          data = json.loads(line)
          chat_history.append(data)
        except json.JSONDecodeError as e:
          print(f"Error parsing JSON on line: {e}")
    
  
  
  chat_session = model.start_chat(history=chat_history)  # Start with empty history

  response = chat_session.send_message(user_message)
  bot_response = response.text

  
  chat_history.append({"role": "user", "parts" : [user_message]})
  chat_history.append({"role": "model", "parts": [bot_response]})

  # Update session history with user and model messages
  
  with open('chat.history', 'w') as chathistory:
    for parts in chat_history:
      chathistory.write(json.dumps(parts) + "\n")
    chathistory.close()
    
    

  # Save chat history to a file

  return bot_response
