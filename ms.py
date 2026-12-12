import pymupdf

doc = pymupdf.open("assets/chemmcqms1.pdf")
out = open("output.txt", "wb")


for page in doc:
    for i in page.search_for("1"):
        out.write(str(i).encode("utf8"))
        out.write("\n".encode("utf8"))

out.close()


counter = 1
found = True

out_file = open(f"output1.txt", "wb")
question_numbers = []
while found:
    found = False
    for page_num, page in enumerate(doc):
        for i in page.search_for(str(counter)):
            if round(i[0]) > 74 and round(i[0]) < 80 and round(i[1]) > 50:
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
    pix = page.get_pixmap(clip=pymupdf.Rect(question_number_rect.x0, question_number_rect.y0, 200, question_number_rect.y1))
    pix.save(f"assets/answers/snip_{counter_2}_q{id}.png")
    counter_2 += 1
    id += 1

out_file.close()