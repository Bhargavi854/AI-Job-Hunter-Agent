import sqlite3


connection = sqlite3.connect("jobs.db")

cursor = connection.cursor()

cursor.execute("""
    SELECT
        id,
        title,
        company,
        location,
        match_score,
        decision,
        status
    FROM jobs
    ORDER BY match_score DESC
""")


jobs = cursor.fetchall()


print("\n" + "=" * 80)
print("                    SAVED JOBS")
print("=" * 80)

for job in jobs:

    print(
        f"\nID: {job[0]}"
        f"\nRole: {job[1]}"
        f"\nCompany: {job[2]}"
        f"\nLocation: {job[3]}"
        f"\nMatch Score: {job[4]}"
        f"\nDecision: {job[5]}"
        f"\nStatus: {job[6]}"
    )

    print("-" * 80)


connection.close()