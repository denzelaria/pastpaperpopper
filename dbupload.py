import boto3
import os
from botocore.config import Config
from dotenv import load_dotenv
import sqlite3
import psycopg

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

qp_keys = []
ms_keys = []

paginator = s3.get_paginator("list_objects_v2")
for page in paginator.paginate(Bucket="pastpaperpopper-images"):
    for obj in page.get("Contents", []):
        key = obj["Key"]
        if not key.endswith(".png"):
            continue

        parts = key.split("/")
        if len(parts) != 9:
            continue

        doctype = parts[7]

        if doctype == "qp":
            qp_keys.append(key)
        elif doctype == "ms":
            ms_keys.append(key)

for key in qp_keys:
    parts = key.split("/")
    level      = parts[0]
    board      = parts[1]
    subject    = parts[2]
    paper_num  = int(parts[3].lstrip("p"))
    year       = int(parts[4])
    session    = parts[5]
    version    = parts[6]
    q_num      = int(parts[8].lstrip("q").replace(".png", ""))

    cur.execute("""
        SELECT 1 FROM ppq
        WHERE level = %s AND board = %s AND subject = %s
          AND paper_number = %s AND year = %s AND session = %s
          AND version = %s AND question_number = %s
    """, (level, board, subject, paper_num, year, session, version, q_num))

    if cur.fetchone() is None:
        cur.execute("""
            INSERT INTO ppq (level, board, subject, paper_number, year,
                             session, version, question_number, image_key)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (level, board, subject, paper_num, year, session, version, q_num, key))

for key in ms_keys:
    parts = key.split("/")
    level      = parts[0]
    board      = parts[1]
    subject    = parts[2]
    paper_num  = int(parts[3].lstrip("p"))
    year       = int(parts[4])
    session    = parts[5]
    version    = parts[6]
    q_num      = int(parts[8].lstrip("q").replace(".png", ""))

    cur.execute("""
        UPDATE ppq
        SET answer_key = %s
        WHERE level = %s AND board = %s AND subject = %s
          AND paper_number = %s AND year = %s AND session = %s
          AND version = %s AND question_number = %s
    """, (key, level, board, subject, paper_num, year, session, version, q_num))

con.commit()
con.close()