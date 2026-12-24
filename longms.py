import pymupdf
from PIL import Image
import sys
import shutil
import os
from cfupload import upload_cf

pdf_path = sys.argv[1]
prefix = sys.argv[2]

doc = pymupdf.open(pdf_path)
# out = open("output.txt", "wb")
for page in doc:
    page.set_rotation(0)
    
counter = 1
found = True

# out_file = open(f"output1.txt", "wb")
question_numbers = []
while found:
    found = False
    for page_num, page in enumerate(doc):
        for i in page.search_for(str(counter)):
            if round(i[0]) > 72 and round(i[0]) < 85 and round(i[1]) > 50:
                found = True
                question_numbers.append({"number":counter,"page":page_num+1,"rect":i})
                # out_file.write((str(counter) + " : page " + str(page_num+1) + " |" + str(i)).encode("utf8"))
                # out_file.write("\n".encode("utf8"))
                break
        if found:
            break
    counter += 1
    
counter_2 = 0

id = 1
while counter_2 < len(question_numbers):
    question_number = question_numbers[counter_2]
    question_number_rect = question_number["rect"]
    page = doc[question_number["page"]-1]
    
    try:
        if question_numbers[counter_2+1]["page"] == question_number["page"]:
            pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0-5, question_number_rect.y0, 550, question_numbers[counter_2+1]["rect"].y0))
            pix.save(f"assets/output/{prefix}-q{id:02d}.png")
            upload_cf(f"assets/output/{prefix}-q{id:02d}.png")
        else:
            pix_add_list = []
            original_pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0-5, question_number_rect.y0, 550, page.mediabox.y1))
            pix_add_list.append(original_pix)
            if question_numbers[counter_2+1]["page"]-1 != question_number["page"]:
                for i in range(question_number["page"], question_numbers[counter_2+1]["page"]-1):
                    page_i = doc[i]
                    pix_add = page_i.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0-5, 50, 550, page_i.mediabox.y1))
                    pix_add_list.append(pix_add)
            if question_numbers[counter_2+1]["rect"].y0 > 65:
                page_i = doc[question_numbers[counter_2+1]["page"]-1]
                pix_add = page_i.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0-5, 50, 570, question_numbers[counter_2+1]["rect"].y0))
                pix_add_list.append(pix_add)
                        
            total_height = 0
            target_width = 0
            for i, pix in enumerate(pix_add_list): 
                pix.save(f"assets/temp/temp_snip_q{id}_{i}.png")
                img = Image.open(f"assets/temp/temp_snip_q{id}_{i}.png")
                total_height += img.height
                if target_width == 0:
                    target_width = img.width
            
            merged_img = Image.new("RGB", (target_width, total_height))

            last_height = 0
            for i, pix in enumerate(pix_add_list): 
                img = Image.open(f"assets/temp/temp_snip_q{id}_{i}.png")
                merged_img.paste(img, (0, last_height))
                last_height += img.height
                
            merged_img.save(f"assets/output/{prefix}-q{id:02d}.png")
            upload_cf(f"assets/output/{prefix}-q{id:02d}.png")
    except Exception as e:
        try:
            print("LONG MS error:"+str(e))
            pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0-5, question_number_rect.y0, 550, page.mediabox.y1))
            pix.save(f"assets/output/{prefix}-q{id:02d}.png")
            upload_cf(f"assets/output/{prefix}-q{id:02d}.png")
        except:
            print("big error")
            print(f"prefix: {prefix}")
            print(f"  question: q{id}")
            print(f"  cur_page: {question_number['page']}, page_num: {question_number['page']}, "
                f"page_rect: {page.rect}")
            print(f"  cur_y0: {question_number_rect.y0}, cur_x0: {question_number_rect.x0}")
            print(f"  page_y1: {page.mediabox.y1}, page_y0: {page.rect.y0}")
            print(f"  page_width: {page.rect.width}, page_height: {page.rect.height}")
            print(f"  rotation: {page.rotation}")
            print(f"  number of question_numbers: {len(question_numbers)}")
            print(f"  counter_2: {counter_2}")
    
    counter_2 += 1
    id += 1

shutil.rmtree("assets/temp", ignore_errors=True)
os.makedirs("assets/temp", exist_ok=True) 
shutil.rmtree("assets/output", ignore_errors=True)
os.makedirs("assets/output", exist_ok=True) 
# out_file.close()