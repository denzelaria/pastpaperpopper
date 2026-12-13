import pymupdf
from PIL import Image

doc = pymupdf.open("assets/chemlongqp1.pdf")
out = open("output.txt", "wb")

counter = 1
found = True

# find questionn number
# snip that question

# after loop
# for each question
# check if theres a next question
# snip the in between of the question and the next question
# by
# if there are pages between, snip entire page
# if there is space before the next question, snip

# if theres next question and next question.page != question.page
#    if next question.page - 1 != question.page
#        for i in range(question.page + 1, next_question.page):
#               snip page i 
#    if next question y0 is not top
#        snip top to next question y0
#    merge the snips into one image and then merge with the original question image

out_file = open(f"output1.txt", "wb")
question_numbers = []
while found:
    found = False
    for page_num, page in enumerate(doc):
        for i in page.search_for(str(counter)):
            if round(i[0]) > 48 and round(i[0]) < 52:
                found = True
                question_numbers.append({"number":counter,"page":page_num+1,"rect":i})
                out_file.write((str(counter) + " : page " + str(page_num+1) + " |" + str(i)).encode("utf8"))
                out_file.write("\n".encode("utf8"))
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
            pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0 - 5, question_number_rect.y0 - 5, 550, question_numbers[counter_2+1]["rect"].y0-5))
            pix.save(f"assets/questions/snip_{counter_2}_q{id}.png")
        else:
            pix_add_list = []
            original_pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0 - 5, question_number_rect.y0 - 5, 550, 776)) # no neighbour
            pix_add_list.append(original_pix)
            if question_numbers[counter_2+1]["page"]-1 != question_number["page"]:
                for i in range(question_number["page"], question_numbers[counter_2+1]["page"]-1):
                    page_i = doc[i]
                    pix_add = page_i.get_pixmap(clip=pymupdf.Rect(30, 40, 550, 700))
                    pix_add_list.append(pix_add)
            if question_numbers[counter_2+1]["rect"].y0 > 60:
                page_i = doc[question_numbers[counter_2+1]["page"]-1]
                pix_add = page_i.get_pixmap(clip=pymupdf.Rect(30, 40, 550, question_numbers[counter_2+1]["rect"].y0))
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
                
            merged_img.save(f"assets/questions/snip_{counter_2}_q{id}_merged.png")
    except Exception as e:
        print(e)
        pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0 - 5, question_number_rect.y0 - 5, 550, 776)) # no neighbour
        pix.save(f"assets/questions/snip_{counter_2}_q{id}.png")
    counter_2 += 1
    id += 1

# if theres next question and next question.page != question.page
#    if next question.page - 1 != question.page
#        for i in range(question.page + 1, next_question.page):
#               snip page i 
#    if next question y0 is not top
#        snip top to next question y0
#    merge the snips into one image and then merge with the original question image

out_file.close()