"""Interview Prep Set 5: recursion (starter: fill in each function). Run: python3 set5_recursion.py
Every recursive function needs (1) a base case that stops, and (2) a recursive case that moves toward it."""


def factorial(n):                       # 1
    pass  # your code here




def sum_digits(n):                      # 2
    pass  # your code here




def power(x, n):                        # 3
    pass  # your code here




def reverse(s):                         # 4
    pass  # your code here




def is_palindrome(s):                   # 5
    pass  # your code here




def fib(n):                             # 6
    pass  # your code here




def list_sum(nums):                     # 7
    pass  # your code here




def count_char(s, ch):                  # 8
    pass  # your code here




def to_binary(n):                       # 9
    pass  # your code here




def flatten(items):                     # 10
    pass  # your code here




if __name__ == "__main__":
    print("1 factorial(5) =", factorial(5), "| factorial(0) =", factorial(0))
    print("2 sum_digits(682031) =", sum_digits(682031))
    print("3 power(2, 10) =", power(2, 10), "| power(7, 0) =", power(7, 0))
    print("4 reverse('Kochi') =", reverse("Kochi"))
    print("5 is_palindrome('Malayalam') =", is_palindrome("Malayalam"), "| is_palindrome('Kerala') =", is_palindrome("Kerala"))
    print("6 fib(0..10) =", [fib(i) for i in range(11)])
    print("7 list_sum([120, 260, 300]) =", list_sum([120, 260, 300]))
    print("8 count_char('Thiruvananthapuram', 'a') =", count_char("Thiruvananthapuram", "a"))
    print("9 to_binary(10) =", to_binary(10), "| to_binary(255) =", to_binary(255))
    print("10 flatten([1, [2, [3, 4]], 5, [[6]]]) =", flatten([1, [2, [3, 4]], 5, [[6]]]))
