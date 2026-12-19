"""200 course-made FAQ sentences: 40 intents x 5 ways of asking. Used by the M6.01 embeddings lab.
Run: python3 tools/faq_data.py   -> writes data/faq_200.tsv (intent <TAB> sentence)
"""
import os

FAQ = {
    "cl_days": ["How many casual leave days do I get in a year?", "What is my yearly casual leave entitlement?",
                "Number of casual leaves allowed per year?", "How much CL can I take annually?", "Tell me the casual leave quota."],
    "sl_certificate": ["Do I need a medical certificate for sick leave?", "When is a doctor's note required for sick leave?",
                       "Is a medical certificate needed if I am sick for three days?", "Sick leave proof: what documents are needed?",
                       "Must I submit a doctor certificate for sick days?"],
    "el_carry": ["Can I carry forward unused earned leave?", "What happens to earned leave I don't use?",
                 "Is there a limit on carrying over EL to next year?", "How many earned leave days roll over?",
                 "Do unused earned leaves lapse at year end?"],
    "maternity": ["How long is maternity leave?", "How many weeks of paid maternity leave do women get?",
                  "What is the maternity leave duration?", "Maternity benefit: number of weeks off?",
                  "How much time off after giving birth?"],
    "paternity": ["How many days of paternity leave are there?", "Do fathers get leave when a baby is born?",
                  "What is the paternity leave policy?", "Leave for new dads: how long?", "Paternity leave duration please."],
    "probation_leave": ["Can I take leave during probation?", "What leave do new joiners on probation get?",
                        "Is earned leave available in the probation period?", "Leave rules for probationers?",
                        "How does leave work before confirmation?"],
    "apply_leave": ["How do I apply for leave?", "Where do I submit a leave request?", "What is the process to request time off?",
                    "Steps to apply for a day off?", "Which portal is used for leave applications?"],
    "manager_no_reply": ["What if my manager doesn't approve my leave in time?", "My leave request is pending for days, what now?",
                         "Who approves leave if the manager is unavailable?", "Leave not approved within two days: next step?",
                         "Escalation when the manager ignores a leave request?"],
    "comp_off": ["Do I get a day off for working on a weekend?", "How does compensatory off work?",
                 "Comp-off rules for working on a holiday?", "When does a comp-off expire?", "Can I encash my comp-off?"],
    "public_holidays": ["How many public holidays does the company follow?", "Where can I find the holiday list?",
                        "Is a holiday during my leave counted as leave?", "Number of paid holidays per year?",
                        "When is the yearly holiday calendar published?"],
    "wfh_days": ["How many days a week can I work from home?", "Is work from home allowed?", "What is the WFH limit per week?",
                 "Can I work remotely two days a week?", "Rules for working from home?"],
    "core_hours": ["What are the core working hours?", "When must I be online during the day?", "Core hours for remote staff?",
                   "Between what times should I be reachable?", "What time window is mandatory for availability?"],
    "internet_allowance": ["Is there an internet allowance for WFH?", "Does the company pay for my home broadband?",
                           "How much is the monthly internet reimbursement?", "Can I claim my WiFi bill?",
                           "Internet allowance amount for remote work?"],
    "claim_deadline": ["How soon must I submit an expense claim?", "What is the deadline for reimbursement claims?",
                       "Can I submit a bill after 30 days?", "Time limit to claim travel expenses?",
                       "Late expense claim: is it allowed?"],
    "daily_allowance": ["What is the daily allowance for a metro city?", "How much DA do I get when travelling to Bengaluru?",
                        "Daily allowance rates by city?", "Per day allowance for business travel?", "What DA applies for a trip to Kochi?"],
    "hotel_limit": ["What is the hotel limit per night?", "How much can I spend on a hotel in Mumbai?",
                    "Maximum hotel room rate allowed on travel?", "Hotel cap for tier 2 cities?", "Accommodation limit during business trips?"],
    "km_rate": ["What is the per km rate for using my own car?", "How much is paid per kilometre for a two-wheeler?",
                "Mileage reimbursement rate?", "Rate for local travel in my own vehicle?", "Fuel claim per km for bike trips?"],
    "client_meal": ["Can I claim a lunch with a client?", "What is the limit for business meals?",
                    "Client dinner reimbursement policy?", "How much can I spend per person on a client meal?",
                    "Are team meals with customers covered?"],
    "lost_receipt": ["What if I lost my receipt?", "Can I claim without a bill?", "Self-declaration for missing receipts?",
                     "No receipt for a taxi ride, can I still claim?", "Limit for expenses without a receipt?"],
    "travel_advance": ["Can I get a travel advance?", "How much advance can I take for a long trip?",
                       "Advance payment before business travel?", "When should I settle a travel advance?",
                       "Is a cash advance available for travel?"],
    "grievance": ["How do I raise a grievance?", "Whom do I complain to about unfair treatment?",
                  "What is the grievance process?", "How long does the grievance committee take to reply?",
                  "Where can I report a workplace problem?"],
    "posh": ["Where do I report sexual harassment?", "Who handles POSH complaints?", "What is the Internal Committee for?",
             "How to file a harassment complaint at work?", "Is there a committee for sexual harassment cases?"],
    "gifts": ["Can I accept a gift from a client?", "What is the gift policy?", "Is there a limit on client gifts?",
              "Must I declare gifts from vendors?", "Gift worth 3000 rupees from a client: allowed?"],
    "laptop_lost": ["What should I do if I lose my laptop?", "Lost company laptop: whom to inform?",
                    "How quickly must I report a stolen laptop?", "My work laptop was stolen, what now?",
                    "Reporting a missing office laptop?"],
    "sabbatical": ["Can I take a sabbatical?", "Is long unpaid leave possible?", "Sabbatical rules after five years?",
                   "Can I take six months off for study?", "Who approves a sabbatical?"],
    # travel guide intents
    "airport_city": ["How far is Kochi airport from the city?", "Distance from Cochin airport to Ernakulam?",
                     "How long does it take to reach the city from the airport?", "Airport to MG Road: how far?",
                     "Is the airport close to Fort Kochi?"],
    "metro_hours": ["What time does the Kochi Metro start?", "Metro timings in Kochi?", "When does the last metro leave?",
                    "Is the metro running on Sundays?", "First and last train of Kochi Metro?"],
    "water_metro": ["How do I take the water metro?", "Where are the water metro terminals?", "Water metro ticket price?",
                    "Can I use the water metro to reach the islands?", "Is the water metro good for tourists?"],
    "ferry_monsoon": ["Do ferries run during the monsoon?", "Are boats cancelled in heavy rain?",
                      "Ferry services in June: reliable?", "What happens to ferries when it rains a lot?",
                      "Monsoon effect on boat travel in Kochi?"],
    "fort_kochi": ["What is there to see in Fort Kochi?", "Is Fort Kochi worth visiting?", "Top sights in Fort Kochi?",
                   "How much time do I need for Fort Kochi?", "Best things to do in Fort Kochi?"],
    "fishing_nets": ["Where can I see the Chinese fishing nets?", "Best time to watch the Chinese nets?",
                     "Are the Chinese fishing nets still used?", "Can tourists try the Chinese fishing nets?",
                     "Chinese nets location in Kochi?"],
    "auto_fare": ["How much does an autorickshaw cost?", "Should I ask for the meter in an auto?", "Auto fare from the station to the hotel?",
                  "Are autos metered in Kochi?", "How to avoid being overcharged by autos?"],
    "veg_food": ["Where can I find vegetarian food?", "Is Kerala food good for vegetarians?", "Pure veg restaurants near Ernakulam?",
                 "What veg dishes should I try in Kochi?", "Do restaurants serve sadya every day?"],
    "seafood": ["Where can I eat fresh seafood?", "Best fish curry in Kochi?", "Can I pick my own fish and have it cooked?",
                "Seafood restaurants in Fort Kochi?", "Is Kerala fish curry very spicy?"],
    "houseboat": ["How do I book a houseboat?", "Houseboat prices in Alappuzha?", "Is an overnight houseboat worth it?",
                  "Day cruise or overnight houseboat?", "How far is Alappuzha from Kochi for a houseboat trip?"],
    "kathakali": ["Where can I watch Kathakali?", "Kathakali show timings in Kochi?", "Is there a Kathakali performance every evening?",
                  "How long is a Kathakali show?", "Can I watch the Kathakali make-up being done?"],
    "safety_night": ["Is Kochi safe at night?", "Can I walk around Fort Kochi after dark?", "Safety tips for women travellers in Kochi?",
                     "Are the streets safe late in the evening?", "Is it okay to take an auto at night?"],
    "best_season": ["What is the best time to visit Kochi?", "Which months are good for a Kerala trip?",
                    "Is December a good time to visit Kochi?", "When is the weather nicest in Kochi?", "Should I avoid the monsoon season?"],
    "shopping_spices": ["Where can I buy spices in Kochi?", "Best place to shop for spices?", "Is Mattancherry good for spice shopping?",
                        "Can I buy cardamom and pepper as gifts?", "Spice market location?"],
    "sim_card": ["How do I get a local SIM card?", "Can foreigners buy a SIM in Kochi?", "Which documents are needed for a SIM?",
                 "Where to buy a prepaid SIM at the airport?", "Is mobile data cheap in India?"],
}


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "faq_200.tsv")
    n = 0
    with open(out, "w") as f:
        for intent, qs in FAQ.items():
            assert len(qs) == 5, intent
            for q in qs:
                f.write(f"{intent}\t{q}\n")
                n += 1
    print(f"wrote {n} sentences, {len(FAQ)} intents -> data/faq_200.tsv")


if __name__ == "__main__":
    main()
