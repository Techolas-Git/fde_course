# Code review checklist

Use this for every pull request you review, in this course and at work. From F2 you will use the same list to review code written by AI tools.

1. **Does it run?** Pull the branch and run it.
2. **Do the tests pass,** and is there a test for the new feature?
3. **Does it do what the PR description says,** and nothing unrelated?
4. **Are names clear,** and is any part hard to follow?
5. **Are errors handled** (bad input, missing file)?
6. **Is anything committed that shouldn't be** (`.venv/`, secrets, big data files)?
7. **Is the README updated** if how to run the code changed?
8. **Are the comments useful and kind:** what's wrong, why it matters, and a suggestion?

## A useful comment has three parts

> **What:** `amount` is read with `float(input(...))` and crashes on "eighty".
> **Why:** one typo throws away everything the user typed.
> **Suggestion:** reuse the `ask_amount()` loop from F1.12, which keeps asking until the input is a number.

"Looks good" and "this is wrong" are not reviews. Say what you checked, or what to change and why.
