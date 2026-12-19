# F1.12: try / except / else / finally. Which blocks run?
# Run: python3 try_except_flow.py


def split_bill(total, people):
    try:
        share = total / people
    except ZeroDivisionError:
        print("  except: nobody to split with")
        return None
    else:
        print(f"  else:   each person pays ₹{share:.2f}")
        return share
    finally:
        print("  finally: always runs")


print("split_bill(900, 3)")
split_bill(900, 3)
print("split_bill(900, 0)")
split_bill(900, 0)
