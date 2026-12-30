import sqlite3
import psycopg
import os
import json
import boto3
from botocore.config import Config
from dotenv import load_dotenv
from reportlab.platypus import SimpleDocTemplate, Image, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from PIL import Image as PILImage
import io

load_dotenv()
left = ParagraphStyle(
    "left",
    fontName="Helvetica",
    fontSize=12,
    leading=14,
    leftIndent=0,
    rightIndent=0,
    firstLineIndent=0,
    alignment=0,
)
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

def generate_worksheet(subject, topics, db_path="questions.db"):
    #con = sqlite3.connect(DB_PATH)
    con = psycopg.connect(os.getenv("POSTGRE_KEY"))
    cur = con.cursor()
    conditions = " OR ".join(["topics LIKE %s"] * len(topics))
    params = [f'%"{t}"%' for t in topics]
    cur.execute(
        f"SELECT id, subject, paper_number, year, question_number, topics, "
        f"image_key, answer_key FROM ppq WHERE subject = %s AND ({conditions})",
        [subject] + params,
    )
    rows = cur.fetchall()

    doc = SimpleDocTemplate(
        "worksheet.pdf",
        pagesize=A4,
        leftMargin=10,
        rightMargin=10,
        topMargin=10,
        bottomMargin=10,
    )
    doc1 = SimpleDocTemplate(
        "worksheetms.pdf",
        pagesize=A4,
        leftMargin=10,
        rightMargin=10,
        topMargin=10,
        bottomMargin=10,
    )
    elements = []
    elements_ans = []
    counter = 1
    for row_id, row_subject, paper_number, year, question_number, topics_json, image_key, answer_key in rows:
        resp = s3.get_object(Bucket="pastpaperpopper-images", Key=image_key)
        img_bytes = resp["Body"].read()
        pil_img = PILImage.open(io.BytesIO(img_bytes))
        w, h = pil_img.size
        ratio = (7 * inch) / w
        img = Image(io.BytesIO(img_bytes), width=w * ratio, height=h * ratio)
        elements.append(Paragraph(str(counter) + ".", left))
        elements.append(img)
        elements.append(Spacer(1, 0.3 * inch))
        if answer_key:
            resp = s3.get_object(Bucket="pastpaperpopper-images", Key=answer_key)
            img_bytes = resp["Body"].read()
            pil_img = PILImage.open(io.BytesIO(img_bytes))
            w, h = pil_img.size
            ratio = (7 * inch) / w
            img = Image(io.BytesIO(img_bytes), width=w * ratio, height=h * ratio)
            elements_ans.append(Paragraph(str(counter) + ".", left))
            elements_ans.append(img)
            elements_ans.append(Spacer(1, 0.3 * inch))
        else:
            elements_ans.append(Paragraph(str(counter) + ".", left))
            elements_ans.append(Paragraph("No answer found", left))
            elements_ans.append(Spacer(1, 0.3 * inch))

        print(f"{counter}: {row_id}, {paper_number} {year} {question_number}, {topics_json}")
        counter += 1
    doc.build(elements)
    doc1.build(elements_ans)
    con.close()
    return len(rows)