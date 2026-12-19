"""F1.11 · Exercise 02 (in class): Student class with marks.

Task: Student(name) with
  - add_mark(subject, mark): store the mark in a dictionary
  - average(): the average of all marks, rounded to 1 decimal (0 if no marks)
  - __str__: "Arjun: 3 subjects, average 81.7"

Example:
    s = Student("Arjun")
    s.add_mark("Maths", 78); s.add_mark("Physics", 85); s.add_mark("English", 82)
    print(s)  -> Arjun: 3 subjects, average 81.7

Hints: self.marks = {} in __init__; sum(self.marks.values()) / len(self.marks).
"""


class Student:
    pass   # TODO


if __name__ == "__main__":
    s = Student("Arjun")
    s.add_mark("Maths", 78)
    s.add_mark("Physics", 85)
    s.add_mark("English", 82)
    print(s)
    print(Student("Diya"))
