# F1.07 · Write, append and read a text file
# Run from inside files_csv: python3 file_basics.py

with open("notes.txt", "w") as f:          # "w" makes a new file, or wipes an old one
    f.write("Unit F1.07: files\n")
    f.write("w = write (wipes the file first)\n")

with open("notes.txt", "a") as f:          # "a" adds to the end
    f.write("a = append (adds to the end)\n")

with open("notes.txt", "r") as f:          # "r" reads (the default)
    text = f.read()
print(text)

with open("notes.txt") as f:               # read one line at a time
    for number, line in enumerate(f, start=1):
        print(number, line.strip())        # strip() removes the newline at the end
