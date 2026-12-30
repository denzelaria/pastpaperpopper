import sqlite3
import psycopg
DB_PATH = "questions.db"

#con = sqlite3.connect(DB_PATH)
con = psycopg.connect(os.getenv("POSTGRE_KEY"))
cur = con.cursor()

cur.execute("""
    CREATE TABLE ppq (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        level TEXT,                    
        board TEXT,                    
        subject TEXT,
        paper_number INTEGER,
        year INTEGER,
        session TEXT,
        version TEXT,
        question_number TEXT,
        topics TEXT,
        status TEXT DEFAULT 'inserted',
        image_key TEXT,
        answer_key TEXT
    );
""")

con.commit()
con.close()