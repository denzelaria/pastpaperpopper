import sqlite3
import psycopg
from ai_mod import ai_topics
import os
from dotenv import load_dotenv
import boto3
from botocore.config import Config
import json
import time
from worksheet import generate_worksheet

load_dotenv()
r2_account_id = os.getenv("R2_ACCOUNT_ID")
r2_access_key_id = os.getenv("R2_ACCESS_KEY_ID")
r2_secret_access_key = os.getenv("R2_SECRET_ACCESS_KEY")

s3 = boto3.client(
    service_name="s3",
    endpoint_url=f"https://{r2_account_id}.r2.cloudflarestorage.com",
    aws_access_key_id=r2_access_key_id,
    aws_secret_access_key=r2_secret_access_key,
    region_name="auto",
    config=Config(
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
    ),
)

#con = sqlite3.connect(DB_PATH)
con = psycopg.connect(os.getenv("POSTGRE_KEY"))
cur = con.cursor()

selection = input(":")

if selection == "check":
    cur.execute("SELECT COUNT(*) FROM ppq")
    print("total rows ", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM ppq WHERE answer_key IS NULL")
    print("missing answers ", cur.fetchone()[0])
    cur.execute("SELECT * FROM ppq LIMIT 3")
    for row in cur.fetchall():
        print(row)
    con.close()

elif selection == "ai":
    cur.execute("SELECT id, image_key, subject FROM ppq WHERE topics IS NULL LIMIT 30")
    for row_id, image_key, subject in cur.fetchall():
        resp = s3.get_object(Bucket="pastpaperpopper-images", Key=image_key)
        img_bytes = resp["Body"].read()
        try:
            topics = ai_topics(img_bytes, subject)
            cur.execute(
                "UPDATE ppq SET topics = %s, status = 'classified' WHERE id = %s",
                (json.dumps(topics), row_id),
            )
            time.sleep(10)
        except Exception as e:
            print(f"failed id = {row_id}: {e}")
    con.commit()
    con.close()

elif selection == "aicheck":
    cur.execute("SELECT id, subject, paper_number, year, question_number, topics, image_key FROM ppq WHERE topics IS NOT NULL")
    rows = cur.fetchall()
    print(f"\nTotal classified: {len(rows)}")
    con.close()

elif selection == "worksheet":
    subject = input("subject:")
    topics = ["3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7"]
    count = generate_worksheet(subject, topics)
    print(f"{count} qs")
    con.close()

elif selection == "stats":
    cur.execute("SELECT year, topics FROM ppq WHERE topics IS NOT NULL AND subject = 'chemistry'")
    rows = cur.fetchall()
    records = []
    for year, topics_json in rows:
        for topic in json.loads(topics_json):
            records.append({"year": year, "topic": topic})
    import pandas as pd
    import matplotlib.pyplot as plt
    df = pd.DataFrame(records)
    table = pd.crosstab(index=df["year"], columns=df["topic"])
    table.columns = [round(float(col)) for col in table.columns]
    table = table.T.groupby(level=0).sum().T
    table.plot(kind="bar", stacked=True, colormap="tab20", edgecolor="black")
    plt.title("Chemistry past paper topics per year")
    plt.xlabel("Year")
    plt.ylabel("Occurences")
    plt.legend(title="Topic", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.show()
    con.close()

elif selection == "clear":
    cur.execute("DELETE FROM ppq")
    con.commit()
    cur.execute("SELECT COUNT(*) FROM ppq")
    print(cur.fetchone()[0])
    con.close()