import json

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

client = genai.Client()


# ---------------------------------------
# Generate structured application package
# ---------------------------------------

def generate_application_package(job_description):

    prompt = f"""
You are an AI Job Application Assistant.

Create a personalized application package using ONLY
the candidate profile and the job description.

CANDIDATE PROFILE:

{json.dumps(profile, indent=2)}

JOB DESCRIPTION:

{job_description}

IMPORTANT RULES:

- Never invent work experience.
- Never invent companies.
- Never claim a skill that is not present in the profile.
- The candidate is a fresher.
- You may recommend learning a missing skill,
  but do not claim the candidate already knows it.
- Keep answers natural and suitable for a fresher.

Return the following sections:

1. why_fit
2. resume_improvements
3. application_questions
4. cover_letter
5. interview_preparation
"""


    schema = {
        "type": "object",

        "properties": {

            "why_fit": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            },

            "resume_improvements": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            },

            "application_questions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {

                        "question": {
                            "type": "string"
                        },

                        "answer": {
                            "type": "string"
                        }
                    },

                    "required": [
                        "question",
                        "answer"
                    ]
                }
            },

            "cover_letter": {
                "type": "string"
            },

            "interview_preparation": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            }
        },

        "required": [
            "why_fit",
            "resume_improvements",
            "application_questions",
            "cover_letter",
            "interview_preparation"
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


    return json.loads(response.output_text)


# ---------------------------------------
# Test
# ---------------------------------------

if __name__ == "__main__":

    job = """
    Junior Python Developer

    Company: ABC Technologies

    Location: Hyderabad

    Experience: 0-2 years

    Requirements:
    Python
    SQL
    REST APIs
    Git
    FastAPI

    Freshers are welcome.
    """

    result = generate_application_package(job)

    print(json.dumps(result, indent=4))