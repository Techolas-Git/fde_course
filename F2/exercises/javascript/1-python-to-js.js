// JS exercise 1: rewrite these three F1 Python functions in JavaScript.
//
// def grade(marks):
//     if marks >= 80: return "A"
//     elif marks >= 60: return "B"
//     elif marks >= 40: return "C"
//     else: return "Fail"
//
// def fizzbuzz(n):            # print 1..n, Fizz for multiples of 3, Buzz for 5, FizzBuzz for both
//
// def count_vowels(text):     # count a, e, i, o, u (upper or lower case)
//
// Write grade, fizzbuzz and countVowels below, then run:  node 1-python-to-js.js

console.log(grade(85), grade(61), grade(40), grade(12));
fizzbuzz(15);
console.log(countVowels("Thiruvananthapuram"));
