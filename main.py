import subprocess
import sys
import os 
import base64
from dotenv import load_dotenv
from google import genai
from PIL import Image
from pydantic import BaseModel

load_dotenv()

syllabus_text = ""
with open("assets/chemsy.txt", "r", encoding="utf-8") as f:
    syllabus_text = f.read()
    
ai_api_key = os.getenv("AI_API_KEY")
img = Image.open("assets/mcq1.png")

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

client = genai.Client(api_key=ai_api_key)

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=[img, syllabus_text + "\n\n" + instruction],
    config={
        "response_mime_type": "application/json",
        "response_schema": TopicResult
    },
)

print(response.text)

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

# client = Groq(
#     api_key=ai_api_key
# )

# response = client.chat.completions.create(
#     messages=[
#         {
#             "role":"user",
#             "content":[
#                 {"type":"image_url","image_url": {"url": image_data_url}},
#                 {"type": "text", "text": syllabus_text+"\n\n"+instruction}
#             ]
#         }
#     ],
#     max_tokens=100,
#     reasoning_effort="none",
#     response_format={"type": "json_object"},
#     model="qwen/qwen3.8-27b"
# )
# # if select == "1":
# #     long_qp("")
# #     long_ms("")
# # elif select == "2":
# #     mcq_qp("")
# #     mcq_ms("")