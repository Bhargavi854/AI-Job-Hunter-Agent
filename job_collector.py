import os
import sqlite3
import requests

from dotenv import load_dotenv


# ---------------------------------------
# Load environment variables
# ---------------------------------------

load_dotenv()


DATABASE_NAME = "jobs.db"

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")


# ---------------------------------------
# Check API credentials
# ---------------------------------------

if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:

    raise ValueError(
        "❌ ADZUNA_APP_ID or ADZUNA_APP_KEY is missing "
        "from your .env file."
    )


# ---------------------------------------
# Save a job
# ---------------------------------------

def save_job(job):

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    cursor = connection.cursor()

    # Check whether this URL already exists
    cursor.execute(
        """
        SELECT id
        FROM jobs
        WHERE url = ?
        """,
        (job["url"],)
    )

    existing_job = cursor.fetchone()


    if existing_job:

        connection.close()

        return False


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
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job["title"],
            job["company"],
            job["location"],
            job["experience"],
            job["description"],
            job["url"],
            "NEW"
        )
    )

    connection.commit()

    connection.close()

    return True


# ---------------------------------------
# Fetch jobs from Adzuna
# ---------------------------------------

def fetch_jobs(
    keyword="Python Developer",
    location="Hyderabad",
    country="in",
    pages=1
):

    all_jobs = []


    for page in range(1, pages + 1):

        url = (
            f"https://api.adzuna.com/v1/api/jobs/"
            f"{country}/search/{page}"
        )


        params = {

            "app_id": ADZUNA_APP_ID,

            "app_key": ADZUNA_APP_KEY,

            "results_per_page": 20,

            "what": keyword,

            "where": location,

            "content-type": "application/json"
        }


        print(
            f"\n🔎 Searching:"
            f" {keyword}"
            f" | {location}"
            f" | page {page}"
        )


        response = requests.get(
            url,
            params=params,
            timeout=30
        )


        response.raise_for_status()


        data = response.json()


        results = data.get(
            "results",
            []
        )


        for item in results:

            company = item.get(
                "company",
                {}
            ).get(
                "display_name",
                "Unknown"
            )


            location_data = item.get(
                "location",
                {}
            )


            location_name = location_data.get(
                "display_name",
                location
            )


            job = {

                "title": item.get(
                    "title",
                    "Unknown"
                ),

                "company": company,

                "location": location_name,

                "experience": "Not specified",

                "description": item.get(
                    "description",
                    ""
                ),

                "url": item.get(
                    "redirect_url",
                    ""
                )
            }


            all_jobs.append(job)


    return all_jobs


# ---------------------------------------
# Collect jobs
# ---------------------------------------

def collect_jobs():

    searches = [

        ("Python Developer", "Hyderabad"),

        ("Python Developer", "Bengaluru"),

        ("AI Engineer", "Hyderabad"),

        ("Software Engineer", "Hyderabad"),

        ("Software Engineer", "Bengaluru"),

        ("Data Analyst", "Hyderabad")

    ]


    total_found = 0

    total_new = 0


    for keyword, location in searches:

        try:

            jobs = fetch_jobs(
                keyword=keyword,
                location=location,
                country="in",
                pages=1
            )


            total_found += len(jobs)


            for job in jobs:

                saved = save_job(job)


                if saved:

                    total_new += 1

                    print(
                        f"✅ NEW: "
                        f"{job['title']} "
                        f"- {job['company']}"
                    )

                else:

                    print(
                        f"⏭️ DUPLICATE: "
                        f"{job['title']}"
                    )


        except requests.RequestException as error:

            print(
                f"❌ API error for "
                f"{keyword} / {location}:"
            )

            print(error)


    print("\n" + "=" * 60)

    print(
        f"Jobs found: {total_found}"
    )

    print(
        f"New jobs saved: {total_new}"
    )

    print(
        f"Duplicates skipped: "
        f"{total_found - total_new}"
    )

    print("=" * 60)


# ---------------------------------------
# Run collector
# ---------------------------------------

if __name__ == "__main__":

    collect_jobs()