// F2.02 build: weather widget.
// 1. Find the city's latitude and longitude (geocoding API).
// 2. Ask the forecast API for the current weather there.
// 3. Show it on the page.
// Offline backup: open index.html?offline=1 to read the saved sample files instead of the internet.

const OFFLINE = new URLSearchParams(location.search).has("offline");
const GEO_URL = OFFLINE ? "sample-geocode.json?" : "https://geocoding-api.open-meteo.com/v1/search?";
const WEATHER_URL = OFFLINE ? "sample-weather.json?" : "https://api.open-meteo.com/v1/forecast?";

const form = document.querySelector("#search");
const statusEl = document.querySelector("#status");
const resultEl = document.querySelector("#result");

function showStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.classList.toggle("error", isError);
}

async function findCity(name) {
  // countryCode=IN: without it, "Kochi" finds Kochi in Japan first!
  const res = await fetch(GEO_URL + new URLSearchParams({ name, count: 1, countryCode: "IN" }));
  if (!res.ok) throw new Error(`Geocoding failed (HTTP ${res.status})`);
  const data = await res.json();
  if (!data.results || data.results.length === 0) {
    throw new Error(`No city called "${name}" found in India`);
  }
  return data.results[0];
}

async function getCurrentWeather(lat, lon) {
  const params = new URLSearchParams({
    latitude: lat,
    longitude: lon,
    current: "temperature_2m,relative_humidity_2m,wind_speed_10m",
  });
  const res = await fetch(WEATHER_URL + params);
  if (!res.ok) throw new Error(`Weather failed (HTTP ${res.status})`);
  const data = await res.json();
  return data.current;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = document.querySelector("#city").value.trim();
  resultEl.hidden = true;
  showStatus("Loading…");
  try {
    const place = await findCity(name);
    const now = await getCurrentWeather(place.latitude, place.longitude);
    document.querySelector("#place").textContent = `${place.name}, ${place.admin1}`;
    document.querySelector("#temp").textContent = Math.round(now.temperature_2m);
    document.querySelector("#humidity").textContent = now.relative_humidity_2m;
    document.querySelector("#wind").textContent = now.wind_speed_10m;
    resultEl.hidden = false;
    showStatus(`Updated ${now.time.replace("T", " ")} (GMT)`);
  } catch (err) {
    showStatus(err.message, true);
  }
});
