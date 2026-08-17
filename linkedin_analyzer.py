import json
import sqlite3
from google import genai
from google.genai import types
from dotenv import load_dotenv


load_dotenv()


# ---------------------------------------
# Load candidate profile
# ---------------------------------------

with open("data/profile.json", "r", encoding="utf-8") as file:
    profile = json.load(file)


# ---------------------------------------
# Create Gemini client
# ---------------------------------------

client = genai.Client()


# ---------------------------------------
# Get LinkedIn job description
# ---------------------------------------

print("\n" + "=" * 60)
print("        🤖 AI LINKEDIN JOB ANALYZER")
print("=" * 60)

print("\nPaste the LinkedIn job description below.")
print("When finished, type END on a new line.\n")


lines = []

while True:

    line = input()

    if line.strip().upper() == "END":
        break

    lines.append(line)


job_description = "\n".join(lines)


# ---------------------------------------
# Check empty input
# ---------------------------------------

if not job_description.strip():

    print("\n❌ No job description was provided.")
    print("Please run the program again and paste a job description.")

    exit()


# ---------------------------------------
# JSON schema
# ---------------------------------------

job_schema = {
    "type": "object",
    "properties": {
        "title": {
            "type": "string"
        },
        "company": {
            "type": "string"
        },
        "location": {
            "type": "string"
        },
        "experience": {
            "type": "string"
        },
        "important_skills": {
            "type": "array",
            "items": {
                "type": "string"
            }
        },
        "matching_skills": {
            "type": "array",
            "items": {
                "type": "string"
            }
        },
        "missing_skills": {
            "type": "array",
            "items": {
                "type": "string"
            }
        },
        "match_score": {
            "type": "integer"
        },
        "decision": {
            "type": "string",
            "enum": [
                "APPLY",
                "REVIEW",
                "SKIP"
            ]
        },
        "reasons": {
            "type": "array",
            "items": {
                "type": "string"
            }
        },
        "improvements": {
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    },
    "required": [
        "title",
        "company",
        "location",
        "experience",
        "important_skills",
        "matching_skills",
        "missing_skills",
        "match_score",
        "decision",
        "reasons",
        "improvements"
    ]
}


# ---------------------------------------
# Prompt
# ---------------------------------------

prompt = f"""
You are an AI Job Hunter Agent.

Analyze the LinkedIn job against the candidate profile.

CANDIDATE PROFILE:

{json.dumps(profile, indent=2)}


LINKEDIN JOB:

{job_description}


Rules:

- Never invent candidate skills.
- Never invent work experience.
- Treat the candidate as a fresher.
- Match equivalent skills when reasonable.
- Missing one or two skills should not automatically mean SKIP.
- Give a realistic match score from 0 to 100.
- Return ONLY the requested structured data.
"""


# ---------------------------------------
# Gemini analysis
# ---------------------------------------

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=job_schema
    )
)


# ---------------------------------------
# Convert response to Python dictionary
# ---------------------------------------

result = json.loads(response.text)




# ---------------------------------------
# Save analyzed job to database
# ---------------------------------------

connection = sqlite3.connect("jobs.db")

cursor = connection.cursor()

cursor.execute("""
    INSERT OR IGNORE INTO jobs
    (
        title,
        company,
        location,
        experience,
        description,
        url,
        match_score,
        decision,
        status
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    result["title"],
    result["company"],
    result["location"],
    result["experience"],
    job_description,
    "LINKEDIN_MANUAL",
    result["match_score"],
    result["decision"],
    "NEW"
))

connection.commit()

connection.close()


print("\n✅ Job saved to database!")
# ---------------------------------------
# Display result
# ---------------------------------------

print("\n" + "=" * 60)
print("             STRUCTURED RESULT")
print("=" * 60)

print(json.dumps(result, indent=4))

print("=" * 60)