# Demo (F1.04): variables, data types and type conversion

name = "Asha"          # str   (text)
age = 21               # int   (whole number)
height_m = 1.62        # float (decimal number)
is_student = True      # bool  (True or False)

print(name, age, height_m, is_student)
print(type(name), type(age), type(height_m), type(is_student))

# input() always gives back text (str)
birth_year = input("Which year were you born? ")
print(type(birth_year))            # <class 'str'>

birth_year = int(birth_year)       # convert text to a whole number
age_now = 2026 - birth_year
print("You are about", age_now, "years old")

# Arithmetic operators
print(7 + 2, 7 - 2, 7 * 2, 7 / 2)  # 9 5 14 3.5
print(7 // 2, 7 % 2, 7 ** 2)       # 3 1 49
