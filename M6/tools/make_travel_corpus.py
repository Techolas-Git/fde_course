"""Make the course travel corpus for Kochi (M6.11-M6.15): the worked example for the city travel guide.

COURSE PRACTICE DATA. The places are real, but every timing, fee and fare below is MADE UP for practice and
dated 2026-11-15. Never give these numbers to a real traveller: your own city guide must use your approved sources
(the state tourism site, Wikivoyage, the founder's notes) with their licences and dates.

Each document has numbered sections (## 1. ...) so the M6.06 chunkers work unchanged, and a manifest with the
metadata the guide filters on: category, area, season, source, source_url, licence, last_updated.

  python3 tools/make_travel_corpus.py     -> data/travel_kochi/*.md + manifest.json
"""
import json, os

OUT = "data/travel_kochi"
NOTE = "Course practice data: places are real, timings and prices are made up for practice (2026-11-15)."

DOCS = {
"sights_fort_kochi.md": ("Fort Kochi sights", "sights", "Fort Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Chinese fishing nets
The cantilevered fishing nets stand along the Fort Kochi beach road, near Vasco da Gama Square. Fishermen work them early in the morning (6 to 9 am) and again around sunset; sunset is the busiest time for photos. Free to see. Some fishermen let visitors try hauling a net for a tip of Rs 50 to Rs 100.

## 2. St Francis Church
One of the oldest European-built churches in India; Vasco da Gama was first buried here. Open 9 am to 5 pm, closed to visitors on Sunday mornings during services (open after 2:30 pm on Sundays). Entry is free. Shoulders and knees should be covered.

## 3. Santa Cruz Cathedral Basilica
A white Gothic-style basilica 400 m from St Francis Church. Open 9 am to 1 pm and 3 pm to 5:30 pm. Free entry; photography inside is allowed without flash. Shoulders and knees should be covered.

## 4. Fort Kochi beach
A narrow beach for walking, not swimming: currents are strong and there are no lifeguards. Best at sunset. During the monsoon (June to September) the walkway can be closed after high waves.

## 5. Indo-Portuguese Museum
Church art and silver from Portuguese-era Kochi, inside the Bishop's House compound. Open 10 am to 5 pm, closed on Mondays and public holidays. Entry Rs 40 for adults, Rs 20 for children aged 5 to 12, free under 5.
"""),
"sights_mattancherry.md": ("Mattancherry sights", "sights", "Mattancherry", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Mattancherry Palace (Dutch Palace)
Famous for its Kerala murals from the Ramayana. Open 9:30 am to 1 pm and 2 pm to 4:30 pm, closed on Fridays. Entry Rs 30 for Indian adults, free for children under 15, Rs 500 for foreign visitors. Photography inside is not allowed. About 3 km from Fort Kochi beach, Rs 70 to 100 by auto.

## 2. Paradesi Synagogue
Built in 1568, with hand-painted Chinese floor tiles. Open 10 am to 1 pm and 3 pm to 5 pm, closed on Fridays, Saturdays and Jewish holidays. Entry Rs 10. No photography inside. Shoulders and knees must be covered, and shoes are left outside.

## 3. Jew Town and the spice market
The lane from the synagogue to the palace is full of antique shops and spice warehouses. Shops open about 10 am to 7 pm; many open on Saturday when the synagogue is closed. Bargaining is expected in antique shops, not in fixed-price spice stores.

## 4. Kerala Folklore Museum (Thevara)
Three floors of masks, costumes and wood carving, about 8 km from Fort Kochi. Open 9:30 am to 7 pm every day. Entry Rs 200 for adults, Rs 100 for children. A short folk performance runs at 6 pm on most days.
"""),
"sights_ernakulam.md": ("Ernakulam and Tripunithura sights", "sights", "Ernakulam", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Hill Palace Museum, Tripunithura
The former royal palace of Kochi, with a deer park and big lawns that children like. Open 9 am to 12:30 pm and 2 pm to 4:30 pm, closed on Mondays. Entry Rs 30 for adults, Rs 10 for children aged 5 to 12. About 15 km from Ernakulam South station; the Kochi Metro to SN Junction, then a 10-minute auto.

## 2. Marine Drive
A seafront walkway in Ernakulam facing the backwaters, busiest after 5 pm. Sunset boat rides of about one hour leave from the Marine Drive jetty from 4 pm; Rs 150 to 200 per person on shared boats.

## 3. Bolgatty Palace and island
A Dutch-built palace on Bolgatty island, now a heritage hotel. Visitors can walk the grounds for Rs 100. Reach it by the Bolgatty Water Metro stop.
"""),
"day_trips.md": ("Beaches and day trips", "sights", "Day trips", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Cherai beach
A long sandy beach on Vypin island, about 30 km from Fort Kochi (1 to 1.5 hours by road, or the Fort Kochi - Vypin ro-ro ferry and a bus). Swimming is allowed only between the lifeguard flags, 8 am to 6 pm. From June to September red flags are usually up and swimming is banned.

## 2. Kumbalangi village
A backwater village 15 km south of Fort Kochi, known for crab farming and Chinese nets on the lagoon. Half-day village tours with canoe rides run 8 am to 1 pm; Rs 900 per adult and Rs 450 per child, lunch included.

## 3. Athirappilly waterfalls
A large waterfall about 70 km north-east of Kochi, 2 to 2.5 hours by road. The viewpoint is open 8 am to 5 pm; entry Rs 50 for adults, Rs 20 for children. After very heavy rain the forest department can close the path down to the base of the falls.
"""),
"transport_water.md": ("Ferries and Water Metro", "transport", "All Kochi", "all", "Ferry and Water Metro timetable (course-made sample)", """
## 1. Kochi Water Metro: High Court - Fort Kochi
Air-conditioned electric boats from the High Court jetty in Ernakulam to Fort Kochi. Boats run every 20 minutes from 7 am; the last boat from Fort Kochi leaves at 8 pm. The trip takes about 25 minutes. Fare Rs 50 one way; children under 5 travel free.

## 2. Kochi Water Metro: Vyttila - Kakkanad
Boats every 15 minutes at peak hours (8 to 10 am and 5 to 7 pm) and every 30 minutes otherwise, 7 am to 7 pm. About 25 minutes; fare Rs 30.

## 3. Ernakulam - Fort Kochi state ferry
The old government ferry from the Main Boat Jetty in Ernakulam. Every 30 to 40 minutes from 6 am to 9:30 pm; about 30 minutes. Fare Rs 6. Crowded at office hours.

## 4. Fort Kochi - Vypin ro-ro ferry
A roll-on roll-off ferry that carries cars, bikes and people across the harbour mouth. Every 20 minutes, 6 am to 10 pm. Rs 5 per person, Rs 40 per car. In very rough monsoon weather it can stop for a few hours.
"""),
"transport_road.md": ("Getting around by road and metro", "transport", "All Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Autorickshaws
Autos are everywhere. Meter fare is Rs 30 for the first 1.5 km and Rs 15 per km after that; ask the driver to use the meter, or agree the fare before you start. Fort Kochi to Mattancherry is about Rs 70 to 100.

## 2. Kochi Metro rail
One line from Aluva to Tripunithura, through Ernakulam. Trains every 7 to 10 minutes from 6 am to 10:30 pm. Fares Rs 10 to Rs 60 by distance. It does not go to Fort Kochi: take the Water Metro or a ferry from Ernakulam.

## 3. Airport to Fort Kochi
Cochin International Airport is about 45 km from Fort Kochi: 1.5 hours by taxi outside rush hour (Rs 1,200 to 1,500 for a prepaid taxi). Or the airport bus to Ernakulam, then the Water Metro.

## 4. Distances from Fort Kochi
| Place | Distance | Time by road |
|---|---|---|
| Mattancherry | 3 km | 15 minutes |
| Ernakulam (Marine Drive) | 12 km | 45 minutes |
| Hill Palace, Tripunithura | 20 km | 1 hour |
| Cherai beach | 30 km | 1 to 1.5 hours |
| Athirappilly waterfalls | 75 km | 2.5 hours |
"""),
"food.md": ("Where and what to eat", "food", "Fort Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Kerala meals
A full Kerala meal (rice, sambar, avial, thoran, pickle, payasam on some days) on a banana leaf costs Rs 120 to 200 in the small restaurants between Jew Town and Fort Kochi. Lunch is served about 12 to 3 pm.

## 2. Seafood
Seafood grills on the Fort Kochi beach road let you pick fish from the morning catch near the Chinese nets and have it cooked; agree the price per kg before cooking (Rs 600 to 1,200 per kg for prawns or seer fish). Karimeen pollichathu (pearl spot fish in banana leaf) is the local favourite: Rs 350 to 500 a plate.

## 3. Breakfast and snacks
Appam with stew, puttu and kadala curry, and idiyappam are the usual breakfasts, Rs 60 to 120. Tea shops sell banana fritters (pazham pori) for about Rs 15.

## 4. Vegetarian and family-friendly food
Most Kerala meal places are vegetarian or have a vegetarian thali. For children, mild options are appam with vegetable stew or ghee roast dosa. Ask for "less spicy" (kurachu erivu) when ordering.
"""),
"stay.md": ("Where to stay", "stay", "All Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Fort Kochi homestays
Most families stay in Fort Kochi homestays: Rs 1,500 to 3,500 a night for a double room with breakfast. Walking distance to the nets, churches and cafes; quiet at night.

## 2. Ernakulam hotels
Better for early trains, shopping and the airport: Rs 2,500 to 6,000 a night near MG Road and Marine Drive. Fort Kochi is 45 minutes away by road or 25 minutes by Water Metro.

## 3. Booking tips
Book 2 to 3 weeks ahead for December and January, the busiest months. Many homestays give a 10 to 20% discount from June to September.
"""),
"practical.md": ("Practical information", "practical", "All Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Dress codes
Churches and the synagogue ask visitors to cover shoulders and knees; carry a light scarf. Temples may restrict entry to Hindus and ask men to remove shirts; check at the gate.

## 2. Money and payments
UPI is accepted almost everywhere, including most autos and small shops. Keep some cash for ferries, tips and street food. ATMs are on Princess Street in Fort Kochi and all over Ernakulam.

## 3. Phone signal
Signal is good in the city but weak on some backwater canals and on the road to Athirappilly. Download maps for offline use before day trips.

## 4. Emergencies
Dial 112 for police, fire or ambulance anywhere in India. The nearest large hospital to Fort Kochi is in Ernakulam, about 45 minutes by road.

## 5. Travelling with children and elderly parents
Most sights involve uneven paths and steps; Mattancherry Palace has steep wooden stairs. Hill Palace and Marine Drive are the easiest for wheelchairs and prams. Carry water and plan indoor stops between 12 and 3 pm.
"""),
"monsoon.md": ("Monsoon and seasons", "practical", "All Kochi", "monsoon", "Monsoon advisory (course-made sample)", """
## 1. When is the monsoon
The south-west monsoon brings heavy rain from June to September, with lighter rain in October and November. October to March is the most popular season; April and May are hot and humid.

## 2. What closes or changes in the monsoon
Cherai beach usually has red flags (no swimming). The Fort Kochi beach walkway can close after high waves. The ro-ro ferry can stop for a few hours in rough weather. Athirappilly's path to the base of the falls can close after very heavy rain, but the viewpoint usually stays open and the falls are at their biggest.

## 3. What still works well in the monsoon
Museums, the palace, the synagogue, Kathakali shows, the Water Metro and Kerala meals all carry on. Ayurvedic massage is traditionally taken in the monsoon.
"""),
"culture.md": ("Shows and culture", "culture", "Fort Kochi", "all", "City notes (course-written, Wikivoyage-style)", """
## 1. Kathakali shows
Daily shows at the Kerala Kathakali Centre in Fort Kochi start at 6 pm; the make-up session, which many visitors enjoy as much as the show, starts at 5 pm. Tickets Rs 400 for adults, Rs 200 for children. The show lasts about 1 hour 15 minutes. Book a day ahead in December and January.

## 2. Kalaripayattu demonstrations
Kerala's martial art, shown at 5 pm and 7 pm in Fort Kochi; 45 minutes; Rs 350 per person.

## 3. Kochi-Muziris Biennale
A big contemporary art festival held in Fort Kochi and Mattancherry roughly every two years, from December to April. Check the dates for the year you travel.
"""),
"kaayal_team_notes.md": ("Kaayal Trails team notes", "tips", "All Kochi", "all", "Kaayal Trails team notes (the founder's shared doc)", """
## 1. What families ask us most
Is the ferry running at 4 pm? (yes: the Water Metro runs every 20 minutes until the last boat at 8 pm). How far is the fort from the hotel? Entry fee for kids? Where can grandparents sit and rest? Where is a clean toilet near the nets? (the public toilet behind Vasco da Gama Square, Rs 5).

## 2. Mistakes travellers make
Going to Mattancherry Palace on a Friday (closed). Going to the synagogue on a Saturday (closed). Planning to swim at Fort Kochi beach (not safe). Taking the metro to Fort Kochi (it doesn't go there). Arriving for Kathakali at 6 pm and missing the make-up session at 5 pm.

## 3. A day plan we often suggest
Morning: Chinese nets at 7 am, then St Francis Church and Santa Cruz Basilica. Late morning: Mattancherry Palace (not Friday) and the synagogue (not Friday or Saturday). Lunch: a Kerala meal in Jew Town. Afternoon rest, then Kathakali make-up at 5 pm and the show at 6 pm.

## 4. Rough costs for a family of four for one day in Fort Kochi
Autos about Rs 400, entry fees about Rs 200, Kerala meals about Rs 700, Kathakali Rs 1,200 for two adults and two children, snacks Rs 200: about Rs 2,700 in all, without the hotel.
"""),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {}
    for name, (title, cat, area, season, source, body) in DOCS.items():
        open(os.path.join(OUT, name), "w").write(f"# {title} ({NOTE})\n{body.strip()}\n")
        slug = name.replace(".md", "").replace("_", "-")
        manifest[name] = {"title": title, "category": cat, "area": area, "season": season, "source": source,
                          "source_url": f"https://example.in/kochi/{slug}",
                          "licence": "course-made practice data" if "Kaayal" not in source else
                                     "owned by Kaayal Trails, used with permission",
                          "last_updated": "2026-11-15", "status": "current", "type": "guide",
                          "access": ["all"], "language": "en"}
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    words = sum(len(open(os.path.join(OUT, n)).read().split()) for n in DOCS)
    print(f"wrote {len(DOCS)} documents ({words} words) and manifest.json to {OUT}/")


if __name__ == "__main__":
    main()
