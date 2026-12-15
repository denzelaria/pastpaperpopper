import subprocess
import sys
import os 

level = input("Qualification lvl (gcse/alevel/igcse): ")
board = input("Exam board (cie/aqa/edexcel/ocr): ")
subject = input("Subject: ")
inputs_folder = input("Input folder: ")

sessions = {
    "winter(octnov)": "on",
    "summer(mayjune)": "mj",
    "spring(febmarch)": "fm",
}


def parse_filename(filename):
    name = os.path.splitext(filename)[0]
    tokens = name.split()

    first = tokens[0].lower()
    if first in ("ms", "qp"):
        doctype = first
        rest = tokens[1:]
    else:
        doctype = "qp"
        rest = tokens

    if len(rest) < 4:
        return None

    session_raw = " ".join(rest[:-3]).lower()
    year = rest[-3]
    paper = rest[-2].lower()
    version = rest[-1].lower()

    session = sessions.get(session_raw, session_raw)

    return {
        "doctype": doctype,
        "session": session,
        "year": year,
        "paper": paper,
        "version": version,
    }

def long_qp(qp_file, prefix):
    subprocess.run([sys.executable, "long.py", qp_file, prefix])
    
def long_ms(ms_file, prefix):
    subprocess.run([sys.executable, "longms.py", ms_file, prefix])

def mcq_qp(qp_file, prefix):
    subprocess.run([sys.executable, "mcq.py", qp_file, prefix])
    
def mcq_ms(ms_file, prefix):
    subprocess.run([sys.executable, "mcqms.py", ms_file, prefix])
    
for filename in os.listdir(inputs_folder):
    if not filename.lower().endswith(".pdf"):
        continue

    meta = parse_filename(filename)
    if meta is None:
        print(f"unparseable {filename}")
        continue

    prefix = (f"{level}-{board}-{subject}-{meta['paper']}-{meta['year']}-{meta['session']}-{meta['version']}-{meta['doctype']}")
    pdf_path = os.path.join(inputs_folder, filename)

    if meta["doctype"] == "qp":
        if meta["paper"] == "p1":
            mcq_qp(pdf_path, prefix)
        elif meta["paper"] == "p2":
            long_qp(pdf_path, prefix)
    elif meta["doctype"] == "ms":
        if meta["paper"] == "p1":
            mcq_ms(pdf_path, prefix)
        elif meta["paper"] == "p2":
            long_ms(pdf_path, prefix)
    else:
        print(f"unknown")