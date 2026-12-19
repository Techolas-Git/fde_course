# Data dictionary: Kochi Homes Realty listings export (house price demo)

**Source:** kochi_housing_raw.xlsx, received 24 Nov 2025 · **Raw:** 2 sheets, 500 rows × 11 columns · **Clean:** 480 rows (data/clean/houses_clean.csv)

| Raw column | Clean name | Meaning | Clean type | Raw example | Allowed / range | Missing? | Unsure? → |
|---|---|---|---|---|---|---|---|
| Listing ID | listing_id | Agency's ID for one listing | text, unique | KH-0211 | KH-0001… | no | — |
| Locality | locality | Area of Kochi | text, 8 values | Edapally | 8 localities | no | — |
| City | city | City | text | EKM | Kochi | no | Q4 |
| BHK | bhk | Bedrooms (+hall, kitchen) | int | 3 | 1–10 | 2 impossible | Q7 |
| Area | area_sqft | Carpet area | number, sq ft | 116 sq m | 200–20,000 | 30 blank | Q3, Q8 |
| Price | price_rupees | Asking price | int, ₹ | 1.53 Cr | ₹5 lakh–₹50 Cr | no | Q1 |
| Listed On | listed_on | Date listed | date | 30.05.2025 | 2024 → today | no | Q2 |
| Age (yrs) | age_yrs | Building age | int | 12 | 0–80 | 2 impossible | Q7 |
| Furnishing | furnishing | Furnished state | text | Semi-furnished | 3 values + Unknown | 28 | — |
| Parking | parking | Has parking | text | Yes | Yes/No/Unknown | 53 | — |
| Agent Phone | agent_phone | Agent's mobile | text | 098470-12345 | +91 XXXXX XXXXX | no | — |
| (sheet name) | source_sheet | Which office sent it | text | Kakkanad office | 2 values | no | — |

**Key:** listing_id (unique after removing 12 exact copies). **Joins:** none yet; a model unit (F3.16 on) may add locality-level data on `locality`.
