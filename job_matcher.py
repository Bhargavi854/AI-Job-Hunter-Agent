import json

from google import genai
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# Load candidate profile
# -----------------------------

with open("data/profile.json", "r", encoding="utf-8") as file:
    profile = json.load(file)


# -----------------------------
# Load job
# -----------------------------

with open("data/job.json", "r", encoding="utf-8") as file:
    job = json.load(file)


# -----------------------------
# Create Gemini client
# -----------------------------

client = genai.Client()


# -----------------------------
# Create matching prompt
# -----------------------------

prompt = f"""
You are an AI Job Matching Agent.

Your job is to compare a candidate with a job.

CANDIDATE PROFILE:
{json.dumps(profile, indent=2)}

JOB:
{json.dumps(job, indent=2)}

Analyze the job carefully.

Give the result in exactly this format:

MATCH SCORE: X/100

DECISION: APPLY / REVIEW / SKIP

MATCHING SKILLS:
- skill 1
- skill 2
- skill 3

MISSING SKILLS:
- skill 1
- skill 2

STRENGTHS:
- reason 1
- reason 2

CONCERNS:
- concern 1
- concern 2

FINAL REASON:
Explain in 2-3 sentences whether the candidate should apply.

Important:
- Do not invent skills that are not present in the candidate profile.
- Treat the candidate as a fresher.
- Do not reject the candidate just because they don't have every skill.
- Give a realistic score.
"""


# -----------------------------
# Ask Gemini
# -----------------------------

interaction = client.interactions.create(
    model="gemini-3.6-flash",
    input=prompt
)


# -----------------------------
# Display result
# -----------------------------

print("\n" + "=" * 60)
print("             AI JOB MATCH RESULT")
print("=" * 60)

print(interaction.output_text)

print("=" * 60)