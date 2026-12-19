"""F1.11 · Exercise 04 (homework): Library with Book objects.

Task:
  - Book(title, author, year) with __str__ -> "Aadujeevitham by Benyamin (2008)"
  - Library() holding a list of Book objects:
      add(book), count(), find_by_author(name) -> list of books (match ignoring upper/lower case)

Example:
    lib = Library()
    lib.add(Book("Aadujeevitham", "Benyamin", 2008))
    lib.add(Book("Randamoozham", "M. T. Vasudevan Nair", 1984))
    lib.add(Book("Manjaveyil Maranangal", "Benyamin", 2012))
    for b in lib.find_by_author("benyamin"): print(b)
      -> Aadujeevitham by Benyamin (2008)
      -> Manjaveyil Maranangal by Benyamin (2012)

Hints: compare book.author.lower() with name.lower().
"""


class Book:
    pass   # TODO


class Library:
    pass   # TODO


if __name__ == "__main__":
    lib = Library()
    lib.add(Book("Aadujeevitham", "Benyamin", 2008))
    lib.add(Book("Randamoozham", "M. T. Vasudevan Nair", 1984))
    lib.add(Book("Manjaveyil Maranangal", "Benyamin", 2012))
    print(lib.count(), "books")
    for b in lib.find_by_author("benyamin"):
        print(b)
    print(lib.find_by_author("Arundhati Roy"))
