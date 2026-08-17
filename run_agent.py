from job_collector import collect_jobs
from auto_job_analyzer import analyze_new_jobs


def run_agent():

    print("\n" + "=" * 60)
    print("🤖 AI JOB HUNTER AGENT STARTED")
    print("=" * 60)

    # ---------------------------------------
    # Step 1: Find new jobs
    # ---------------------------------------

    print("\n🔎 STEP 1: Finding new jobs...")

    collect_jobs()

    # ---------------------------------------
    # Step 2: Analyze new jobs
    # ---------------------------------------

    print("\n🎯 STEP 2: Filtering and analyzing jobs...")

    analyze_new_jobs(
        limit=10
    )

    # ---------------------------------------
    # Finished
    # ---------------------------------------

    print("\n" + "=" * 60)
    print("✅ AI JOB HUNTER FINISHED")
    print("=" * 60)


if __name__ == "__main__":

    run_agent()