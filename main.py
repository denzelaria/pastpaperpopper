import pymupdf

doc = pymupdf.open("assets/chemmcqqp1.pdf")
out = open("output.txt", "wb")

counter = 1
found = True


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

print(str(question_numbers))
print(len(question_numbers))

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
            pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0 - 5, question_number_rect.y0 - 5, 550, 776)) # no neighbour
            pix.save(f"assets/questions/snip_{counter_2}_q{id}.png")
    except Exception as e:
        pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0 - 5, question_number_rect.y0 - 5, 550, 776)) # no neighbour
        pix.save(f"assets/questions/snip_{counter_2}_q{id}.png")
    counter_2 += 1
    id += 1

out_file.close()