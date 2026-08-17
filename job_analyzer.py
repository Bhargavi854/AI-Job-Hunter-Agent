import json
import sqlite3

from google import genai
from dotenv import load_dotenv


load_dotenv()


# ---------------------------------------
# Load candidate profile
# ---------------------------------------

with open(
    "data/profile.json",
    "r",
    encoding="utf-8"
) as file:

    profile = json.load(file)


# ---------------------------------------
# Gemini client
# ---------------------------------------

client = genai.Client(
    http_options={
        "timeout": 120000
    }
)

# ---------------------------------------
# Analyze job
# ---------------------------------------

def analyze_job(job_description):

    prompt = f"""
You are an AI Job Hunter Agent.

Analyze this job against the candidate profile.

CANDIDATE PROFILE:

{json.dumps(profile, indent=2)}


JOB DESCRIPTION:

{job_description}


Return ONLY JSON with these fields:

title
company
location
experience
important_skills
matching_skills
missing_skills
match_score
decision
reasons
improvements


Rules:

- Never invent candidate skills.
- Never invent work experience.
- Treat the candidate as a fresher.
- Match equivalent skills when reasonable.
- Match score must be between 0 and 100.
- Decision must be APPLY, REVIEW, or SKIP.
"""


    schema = {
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
    # Gemini
    # ---------------------------------------

    response = client.interactions.create(
        model="gemini-3.6-flash",
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": schema
        }
    )


    result = json.loads(response.output_text)


    return result


# ---------------------------------------
# Save job
# ---------------------------------------

def save_analyzed_job(result, description):

    connection = sqlite3.connect("jobs.db")

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO jobs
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
        """,
        (
            result["title"],
            result["company"],
            result["location"],
            result["experience"],
            description,
            "LINKEDIN",
            result["match_score"],
            result["decision"],
            "NEW"
        )
    )

    connection.commit()

    connection.close()