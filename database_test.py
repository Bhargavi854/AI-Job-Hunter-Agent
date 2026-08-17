import sqlite3


connection = sqlite3.connect("jobs.db")

cursor = connection.cursor()


job = (
    "Junior Python Developer",
    "Tech Solutions",
    "Hyderabad",
    "0-2 years",
    "Looking for a Python developer with SQL and REST API knowledge.",
    "https://example.com/job/123"
)


cursor.execute("""
    INSERT OR IGNORE INTO jobs
    (title, company, location, experience, description, url)
    VALUES (?, ?, ?, ?, ?, ?)
""", job)


connection.commit()


print("Job inserted successfully!")


cursor.execute("SELECT * FROM jobs")

jobs = cursor.fetchall()


print("\nJobs in database:")

for job in jobs:
    print(job)


connection.close()