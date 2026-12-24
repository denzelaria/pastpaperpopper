import subprocess
import sys
import os 
import base64
from dotenv import load_dotenv
from google import genai
from PIL import Image
from pydantic import BaseModel
import io
import json
from groq import Groq

load_dotenv()

syllabus_text_chem = ""
with open("assets/chemsy.txt", "r", encoding="utf-8") as f:
    syllabus_text_chem= f.read()
syllabus_text_phy = ""
with open("assets/phsy.txt", "r", encoding="utf-8") as f:
    syllabus_text_phy = f.read()
class TopicResult(BaseModel):
    topics: list[str]

instruction = (
    "Based on syllabus topics above, look at the question in the image. "
    "Determine which topic number(s) it belongs to. "
    'Return a raw JSON object with a single key "topics" whose value is a list of strings. '
    'Example: {"topics": ["1.1", "8.1"]}. '
    "Do not wrap the JSON in markdown code fences. Do not add any text before or after the JSON. "
    "Output only the raw JSON object."
)

ai_api_key = os.getenv("AI_API_KEY")
ai_groq_api_key = os.getenv("AI_GROQ_API_KEY")

client = genai.Client(api_key=ai_api_key)
groq_client = Groq(
    api_key=ai_groq_api_key
)

def ai_topics(img_bytes, subject):
    syllabus_text = ""
    if subject == "chemistry":
        syllabus_text = syllabus_text_chem
    elif subject == "physics":
        syllabus_text = syllabus_text_phy
    # resp = s3.get_object(Bucket="pastpaperpopper-images", Key=image_key)
    # img_bytes = resp["Body"].read()
    img = Image.open(io.BytesIO(img_bytes))
    try:
        response = client.models.generate_content(
            model="gemini-4-hydrogen",
            contents=[img, syllabus_text + "\n\n" + instruction],
            config={
                "response_mime_type": "application/json",
                "response_schema": TopicResult
            },
        )
        return json.loads(response.text)["topics"]
    except:    
        b64 = base64.b64encode(img_bytes).decode("utf-8")
        response = groq_client.chat.completions.create(
            messages=[
                {
                    "role":"user",
                    "content":[
                        {"type":"image_url","image_url": {"url": f"data:image/png;base64,{b64}"}},
                        {"type": "text", "text": syllabus_text+"\n\n"+instruction}
                    ]
                }
            ],
            model="qwen/qwen3.8-27b",
            max_tokens=100,
            reasoning_effort="none",
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)["topics"]

# image_path = "assets/questions/snip_0_q1.png" 

# with open(image_path, "rb") as f:
#     image_bytes = f.read()

# b64 = base64.b64encode(image_bytes).decode("utf-8")

# ext = os.path.splitext(image_path)[1].lower()
# if ext == ".jpg" or ext == ".jpeg":
#     mime = "jpeg"
# else:
#     mime = "png"

# image_data_url = f"data:image/{mime};base64,{b64}"

# # select = input(":")

# def long_qp(qp_file):
#     subprocess.run([sys.executable, "long.py"])
    
# def long_ms(ms_file):
#     subprocess.run([sys.executable, "longms.py"])

# def mcq_qp(qp_file):
#     subprocess.run([sys.executable, "mcq.py"])
    
# def mcq_ms(ms_file):
#     subprocess.run([sys.executable, "mcqms.py"])

# # if select == "1":
# #     long_qp("")
# #     long_ms("")
# # elif select == "2":
# #     mcq_qp("")
# #     mcq_ms("")