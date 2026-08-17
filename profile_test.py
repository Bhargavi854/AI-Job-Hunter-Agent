import json

from google import genai
from dotenv import load_dotenv

load_dotenv()

# Load profile
with open("data/profile.json", "r", encoding="utf-8") as file:
    profile = json.load(file)

# Create Gemini client
client = genai.Client()

# Give profile to Gemini
prompt = f"""
You are an AI Job Hunter Agent.

Here is the candidate's profile:

{json.dumps(profile, indent=2)}

Analyze this candidate and give me:

1. Their strongest technical skills
2. Their strongest projects
3. Suitable job roles
4. Three skills they should improve for getting software jobs

Keep the answer simple and practical.
"""

interaction = client.interactions.create(
    model="gemini-3.6-flash",
    input=prompt
)

print(interaction.output_text)