import sqlite3


DATABASE_NAME = "jobs.db"


def create_database():

    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT,
            location TEXT,
            experience TEXT,
            description TEXT,
            url TEXT,
            match_score REAL,
            decision TEXT,
            status TEXT DEFAULT 'NEW'
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_database()

    print("Job database created successfully!")