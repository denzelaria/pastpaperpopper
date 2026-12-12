import pymupdf

doc = pymupdf.open("assets/chemmcqqp1.pdf")
out = open("output.txt", "wb")

for page in doc:
    for i in page.search_for("1"):
        out.write(str(i).encode("utf8"))
        out.write("\n".encode("utf8"))

out.close()

counter = 1
id = 0
found = True

out_file = open(f"output1.txt", "wb")
while found:
    found = False
    possibilities = []
    for page in doc:
        for i in page.search_for(str(counter)):
            if round(i[0]) > 48 and round(i[0]) < 52:
                found = True
                out_file.write((str(counter) + " : " + str(i)).encode("utf8"))
                out_file.write("\n".encode("utf8"))
                pix = page.get_pixmap(clip=i)
                pix.save(f"assets/snip_{counter}_{id}.png")
                id += 1
                break
        if found:
            break
    counter += 1
out_file.close()