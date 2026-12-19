# F1.06 · Exercise 06: Invert a dictionary  (In class)
#
# Task: Turn airport code -> city into city -> airport code, then look up
#   the code for a city the user types. Print 'Unknown city' if it is not there.
#
# Example
#   Input:
#     Kozhikode
#   Output:
#     {'Kochi': 'COK', 'Thiruvananthapuram': 'TRV', 'Kozhikode': 'CCJ', 'Kannur': 'CNN'}
#     CCJ
#
# Hints:
#   - Make an empty dictionary, then loop over codes.items().
#   - Use .get(city, "Unknown city") for the lookup.
#
# Run it:  python3 ex06_invert_dict.py

codes = {"COK": "Kochi", "TRV": "Thiruvananthapuram", "CCJ": "Kozhikode", "CNN": "Kannur"}

# Write your code below this line
