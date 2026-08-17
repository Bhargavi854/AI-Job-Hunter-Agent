import json


# ---------------------------------------
# Load profile
# ---------------------------------------

with open(
    "data/profile.json",
    "r",
    encoding="utf-8"
) as file:

    profile = json.load(file)


preferences = profile["job_preferences"]


# ---------------------------------------
# Check whether job is relevant
# ---------------------------------------

def is_relevant_job(job):

    title = job.get(
        "title",
        ""
    ).lower()

    location = job.get(
        "location",
        ""
    ).lower()


    # ---------------------------------------
    # Check role
    # ---------------------------------------

    role_match = any(
        role.lower() in title
        for role in preferences["target_roles"]
    )


    # ---------------------------------------
    # Check location
    # ---------------------------------------

    location_match = any(
        preferred.lower() in location
        for preferred in preferences[
            "preferred_locations"
        ]
    )


    # ---------------------------------------
    # Return result
    # ---------------------------------------

    return role_match and location_match

if __name__ == "__main__":

    import json


# ---------------------------------------
# Load candidate profile
# ---------------------------------------

with open(
    "data/profile.json",
    "r",
    encoding="utf-8"
) as file:

    profile = json.load(file)


preferences = profile["job_preferences"]


# ---------------------------------------
# Check job relevance
# ---------------------------------------

def is_relevant_job(job):

    title = job.get(
        "title",
        ""
    ).lower()

    location = job.get(
        "location",
        ""
    ).lower()


    # ---------------------------------------
    # Role match
    # ---------------------------------------

    role_match = any(
        role.lower() in title
        for role in preferences["target_roles"]
    )


    # ---------------------------------------
    # Location match
    # ---------------------------------------

    location_match = any(
        preferred.lower() in location
        for preferred in preferences[
            "preferred_locations"
        ]
    )


    # ---------------------------------------
    # Final result
    # ---------------------------------------

    return (
        role_match
        and
        location_match
    )