// F2.02 · fetch with async/await. Runs in Node 18+ (fetch is built in) and in the browser console.
// Run with:  node 04-fetch.js
// Uses Open-Meteo (free, no API key). Same idea as the F1.17 Python weather call.

async function getWeather(lat, lon) {
  const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}` +
    `&longitude=${lon}&current=temperature_2m,relative_humidity_2m`;
  try {
    const res = await fetch(url);                 // wait for the response
    if (!res.ok) {                                // status not 200–299
      throw new Error(`HTTP ${res.status}`);
    }
    const data = await res.json();                // wait for the body, turn JSON text into an object
    return data.current;
  } catch (err) {
    console.log("Could not get the weather:", err.message);
    return null;
  }
}

async function main() {
  const now = await getWeather(9.93, 76.26);     // Kochi
  if (now) {
    console.log(`Kochi now: ${now.temperature_2m}°C, humidity ${now.relative_humidity_2m}%`);
  }
}

main();
