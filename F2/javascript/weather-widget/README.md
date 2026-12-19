# Weather widget (F2.02)

Type a city in India and see the weather right now.

- Open `index.html` in your browser.
- Uses the free Open-Meteo APIs (no API key). Free use is for non-commercial and educational purposes; keep the credit line on the page.
- **No internet in class?** Open `index.html?offline=1`. It reads the two saved sample files (`sample-geocode.json`, `sample-weather.json`) instead. The sample always shows Kochi, and its numbers are examples, not today's weather. (Some browsers block `fetch` from `file://` pages; if so, run `python3 -m http.server 8080` in this folder and open http://localhost:8080/?offline=1.)
