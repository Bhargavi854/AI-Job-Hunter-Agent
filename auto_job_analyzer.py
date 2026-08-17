import sqlite3
import time

from job_filter import is_relevant_job
from job_analyzer import analyze_job


DATABASE_NAME = "jobs.db"


# ---------------------------------------
# Analyze one job with retry
# ---------------------------------------

def analyze_job_with_retry(
    description,
    max_retries=3
):

    for attempt in range(
        1,
        max_retries + 1
    ):

        try:

            print(
                f"🤖 Gemini attempt "
                f"{attempt}/{max_retries}"
            )

            result = analyze_job(
                description
            )

            return result

        except Exception as error:

            print(
                f"⚠️ Attempt {attempt} failed:"
            )

            print(error)

            if attempt < max_retries:

                wait_time = attempt * 5

                print(
                    f"⏳ Retrying in "
                    f"{wait_time} seconds..."
                )

                time.sleep(
                    wait_time
                )

            else:

                print(
                    "❌ All retries failed."
                )

    return None


# ---------------------------------------
# Analyze new jobs
# ---------------------------------------

def analyze_new_jobs(
    limit=10
):

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()


    # ---------------------------------------
    # Find unanalyzed jobs
    # ---------------------------------------

    cursor.execute(
        """
        SELECT *
        FROM jobs
        WHERE match_score IS NULL
        OR match_score = 0
        ORDER BY id DESC
        """
    )

    all_new_jobs = cursor.fetchall()


    # ---------------------------------------
    # Apply preference filter
    # ---------------------------------------

    relevant_jobs = []

    for job in all_new_jobs:

        job_dict = dict(job)

        if is_relevant_job(job_dict):

            relevant_jobs.append(job)

        else:

            print(
                f"⏭️ Skipping irrelevant job: "
                f"{job['title']} | "
                f"{job['location']}"
            )


    # ---------------------------------------
    # Limit Gemini analysis
    # ---------------------------------------

    jobs = relevant_jobs[:limit]


    # ---------------------------------------
    # Display filtering results
    # ---------------------------------------

    print(
        f"\n🔎 Found {len(all_new_jobs)} "
        f"unanalyzed jobs."
    )

    print(
        f"🎯 {len(relevant_jobs)} jobs match "
        f"your preferences."
    )

    print(
        f"🤖 Sending {len(jobs)} jobs to Gemini."
    )


    analyzed_count = 0
    failed_count = 0


    # ---------------------------------------
    # Process jobs
    # ---------------------------------------

    for number, job in enumerate(
        jobs,
        start=1
    ):

        print(
            "\n" + "=" * 60
        )

        print(
            f"📋 Job {number}/{len(jobs)}"
        )

        print(
            f"🤖 {job['title']}"
        )

        print(
            f"🏢 {job['company']}"
        )


        # ---------------------------------------
        # Gemini analysis
        # ---------------------------------------

        result = analyze_job_with_retry(
            job["description"]
        )


        # ---------------------------------------
        # Failed
        # ---------------------------------------

        if result is None:

            failed_count += 1

            print(
                "❌ Job skipped after retries."
            )

            continue


        # ---------------------------------------
        # Update database
        # ---------------------------------------

        try:

            cursor.execute(
                """
                UPDATE jobs
                SET
                    title = ?,
                    company = ?,
                    location = ?,
                    experience = ?,
                    match_score = ?,
                    decision = ?
                WHERE id = ?
                """,
                (
                    result["title"],
                    result["company"],
                    result["location"],
                    result["experience"],
                    result["match_score"],
                    result["decision"],
                    job["id"]
                )
            )

            connection.commit()

            analyzed_count += 1


            # ---------------------------------------
            # Display result
            # ---------------------------------------

            print(
                f"✅ Score: "
                f"{result['match_score']}/100"
            )

            print(
                f"🎯 Decision: "
                f"{result['decision']}"
            )

            print(
                "🟢 Matching skills: "
                + ", ".join(
                    result["matching_skills"]
                )
            )

            print(
                "🔴 Missing skills: "
                + ", ".join(
                    result["missing_skills"]
                )
            )


        except Exception as error:

            failed_count += 1

            print(
                "❌ Database update failed:"
            )

            print(error)


    connection.close()


    # ---------------------------------------
    # Final summary
    # ---------------------------------------

    print(
        "\n" + "=" * 60
    )

    print(
        "📊 ANALYSIS COMPLETE"
    )

    print(
        f"Unanalyzed jobs found: "
        f"{len(all_new_jobs)}"
    )

    print(
        f"Relevant jobs: "
        f"{len(relevant_jobs)}"
    )

    print(
        f"Sent to Gemini: "
        f"{len(jobs)}"
    )

    print(
        f"Successfully analyzed: "
        f"{analyzed_count}"
    )

    print(
        f"Failed: "
        f"{failed_count}"
    )

    print("=" * 60)


# ---------------------------------------
# Run
# ---------------------------------------

if __name__ == "__main__":

    analyze_new_jobs(
        limit=10
    )