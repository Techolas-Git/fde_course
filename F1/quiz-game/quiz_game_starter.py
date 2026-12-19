# F1 practice mini-project: Quiz game (starter)
# Fill in every TODO. Run with:  python quiz_game_starter.py

questions = [
    "What does CPU stand for? ",
    "Which HTTP status code means 'Not Found'? ",
    "Which Python function reads text typed by the user? ",
    "What does DNS turn a domain name into? ",
    "Which keyword defines a function in Python? ",
]
answers = ["central processing unit", "404", "input", "ip address", "def"]

score = 0

print("=== Welcome to the F1 Quiz! ===")
name = input("Your name: ")

# TODO 1: loop over the question numbers with for and range(len(questions))
#     TODO 2: ask the question with input() and store the reply in ans
#     TODO 3: clean the reply: remove spaces at the ends and make it lowercase
#     TODO 4: if the reply matches answers[i], add 1 to score and print "Correct!"
#             else print the right answer

# TODO 5: print the final score like:  Asha, you scored 4/5
# TODO 6 (stretch): give a grade with if/elif/else
