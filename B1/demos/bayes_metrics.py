"""B1.01 demo 1: Bayes and the metrics interviewers ask about.

Scenario: a clinic in Thrissur screens 10,000 patients for a condition that 1 in 100 people have.
The test catches 95% of real cases (sensitivity) and wrongly flags 5% of healthy people.
Question an interviewer loves: "The test says positive. How likely is it that the patient is ill?"
"""

# ---- Part 1: Bayes, counted out as people (easier than the formula) ----
people = 10_000
prevalence = 0.01          # 1 in 100 actually ill
sensitivity = 0.95         # P(test + | ill)
false_pos_rate = 0.05      # P(test + | healthy)

ill = people * prevalence
healthy = people - ill
true_pos = ill * sensitivity
false_pos = healthy * false_pos_rate

p_ill_given_pos = true_pos / (true_pos + false_pos)
print("PART 1 · Bayes with counts")
print(f"ill: {ill:.0f}, healthy: {healthy:.0f}")
print(f"positive and ill (TP): {true_pos:.0f}")
print(f"positive but healthy (FP): {false_pos:.0f}")
print(f"P(ill | positive) = {true_pos:.0f} / ({true_pos:.0f} + {false_pos:.0f}) = {p_ill_given_pos:.3f}")

# ---- Part 2: precision, recall, F1 from a confusion matrix ----
# A co-operative bank's fraud model looked at 1,000 UPI payments; 20 were really fraud.
TP, FN = 15, 5      # fraud caught, fraud missed
FP, TN = 30, 950    # honest payments flagged, honest payments passed

accuracy = (TP + TN) / (TP + TN + FP + FN)
precision = TP / (TP + FP)
recall = TP / (TP + FN)
f1 = 2 * precision * recall / (precision + recall)
print()
print("PART 2 · Fraud model on 1,000 payments")
print(f"accuracy : {accuracy:.3f}")
print(f"precision: {precision:.3f}  (of the payments we flagged, how many were fraud)")
print(f"recall   : {recall:.3f}  (of the real fraud, how much we caught)")
print(f"F1       : {f1:.3f}")

# ---- Part 3: the 'always say no' model looks great on accuracy ----
lazy_acc = (0 + 980) / 1000
print()
print("PART 3 · A model that always says 'not fraud'")
print(f"accuracy: {lazy_acc:.3f}, recall: 0.000  -> accuracy hides the problem")
