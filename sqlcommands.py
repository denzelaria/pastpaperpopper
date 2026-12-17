import sqlite3
con = sqlite3.connect("questions.db")
cur = con.cursor()

selection = input(":")

if selection == "1":
    cur.execute("SELECT COUNT(*) FROM ppq")
    print("total rows ", cur.fetchone()[0])

    cur.execute("SELECT COUNT(*) FROM ppq WHERE answer_key IS NULL")
    print("missing answers ", cur.fetchone()[0])

    cur.execute("SELECT * FROM ppq LIMIT 3")
    for row in cur.fetchall():
        print(row)

    con.close()

elif selection == "2":
    cur.execute("DELETE FROM ppq")
    con.commit()

    cur.execute("SELECT COUNT(*) FROM ppq")
    print(cur.fetchone()[0])   # should print 0

    con.close()