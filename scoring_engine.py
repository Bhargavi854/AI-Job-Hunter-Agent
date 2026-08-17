import json


# --------------------------------
# Load profile
# --------------------------------

with open("data/profile.json", "r", encoding="utf-8") as file:
    profile = json.load(file)


# --------------------------------
# Load job
# --------------------------------

with open("data/job.json", "r", encoding="utf-8") as file:
    job = json.load(file)


# --------------------------------
# Normalize text
# --------------------------------

def normalize(text):
    return text.lower().strip()


# --------------------------------
# Calculate skill score
# --------------------------------

def calculate_skill_score(profile, job):

    candidate_skills = set(
        normalize(skill)
        for skill in profile["technical_skills"]
    )

    job_text = normalize(job["description"])

    matched_skills = []
    missing_skills = []

    for skill in candidate_skills:

        if skill in job_text:
            matched_skills.append(skill)

    # Important skills we know from the job
    common_skills = [
        "python",
        "sql",
        "java",
        "javascript",
        "html",
        "css",
        "rest api",
        "git",
        "docker",
        "fastapi",
        "django"
    ]

    for skill in common_skills:

        if skill in job_text and skill not in candidate_skills:
            missing_skills.append(skill)

    total_required = len(matched_skills) + len(missing_skills)

    if total_required == 0:
        return 0, matched_skills, missing_skills

    score = (len(matched_skills) / total_required) * 40

    return score, matched_skills, missing_skills


# --------------------------------
# Calculate role score
# --------------------------------

def calculate_role_score(profile, job):

    job_title = normalize(job["title"])

    for role in profile["preferred_roles"]:

        role_words = normalize(role).split()

        if any(word in job_title for word in role_words):
            return 20

    return 5


# --------------------------------
# Calculate experience score
# --------------------------------

def calculate_experience_score(profile, job):

    experience = normalize(job.get("experience", ""))

    if profile["experience_level"].lower() == "fresher":

        if "0-2" in experience or "0 - 2" in experience:
            return 15

        if "fresher" in experience or "entry" in experience:
            return 15

    return 8


# --------------------------------
# Calculate location score
# --------------------------------

def calculate_location_score(profile, job):

    job_location = normalize(job.get("location", ""))

    for location in profile["preferred_locations"]:

        if normalize(location) in job_location:
            return 10

    return 0


# --------------------------------
# Calculate education score
# --------------------------------

def calculate_education_score(profile, job):

    job_text = normalize(job["description"])

    if "b.tech" in job_text or "computer science" in job_text:
        return 10

    return 5


# --------------------------------
# Calculate final score
# --------------------------------

skill_score, matched, missing = calculate_skill_score(
    profile,
    job
)

role_score = calculate_role_score(profile, job)

experience_score = calculate_experience_score(
    profile,
    job
)

location_score = calculate_location_score(
    profile,
    job
)

education_score = calculate_education_score(
    profile,
    job
)

other_score = 5


total_score = (
    skill_score
    + role_score
    + experience_score
    + location_score
    + education_score
    + other_score
)


# --------------------------------
# Decision
# --------------------------------

if total_score >= 80:
    decision = "APPLY"

elif total_score >= 65:
    decision = "REVIEW"

else:
    decision = "SKIP"


# --------------------------------
# Display result
# --------------------------------

print("\n" + "=" * 60)
print("             JOB SCORING ENGINE")
print("=" * 60)

print(f"\nJob: {job['title']}")
print(f"Company: {job['company']}")

print("\nSCORE BREAKDOWN")
print("-" * 40)

print(f"Skills       : {skill_score:.1f}/40")
print(f"Role         : {role_score}/20")
print(f"Experience   : {experience_score}/15")
print(f"Location     : {location_score}/10")
print(f"Education    : {education_score}/10")
print(f"Other        : {other_score}/5")

print("-" * 40)

print(f"TOTAL SCORE  : {total_score:.1f}/100")
print(f"DECISION     : {decision}")

print("\nMATCHING SKILLS:")
for skill in matched:
    print(f"  ✓ {skill}")

print("\nMISSING SKILLS:")
for skill in missing:
    print(f"  ✗ {skill}")

print("=" * 60)