# Questions for Kochi Homes Realty (house price demo) · answered by Ms Reshma Nair, data owner, 24 Nov 2025

| # | Question (with an example from the file) | Our guess | Answer | Rule it affects |
|---|---|---|---|---|
| Q1 | The Kakkanad sheet has bare numbers like `87.4` in Price. Is that ₹87.4 lakh? | Yes, lakh | Yes: that office always types lakh | Price → rupees |
| Q2 | Dates like `03/04/2025`: is that 3 April or 4 March? | 3 April (day first) | Day first, always | Parse listed_on |
| Q3 | Area `116 sq m`: is that the carpet area in square metres? | Yes | Yes; a few owners give m². Convert to sq ft | Area → sq ft |
| Q4 | Cochin, Ernakulam, EKM, Kochi: one city for your business? | Yes | Yes, all one market | City → Kochi |
| Q5 | KH-0211 and KH-0900 have the same locality, BHK, area, price and date. Same flat listed by both offices? | Yes | Yes; both offices sometimes list the same flat. Keep the first | Near-duplicates |
| Q6 | KH-0037: ₹6.4 Cr for a 5,200 sq ft 4BHK in Panampilly Nagar. Real? | Real | Real: a heritage villa. Keep it | Outlier flagged, kept |
| Q7 | BHK 0 and 25, area 12 sq ft, age −2: typing errors? | Errors | Errors; we can't recover them. Blank them, keep the rows | Impossible → missing |
| Q8 | 30 houses have no area. Can you send the areas? | — | Not before the model is built. Leave them blank | Area left missing + flag |
