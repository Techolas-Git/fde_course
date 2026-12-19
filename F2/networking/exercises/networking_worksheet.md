# Networking exercises (F2.12)

Run these in WSL/Ubuntu or the Mac terminal. Install the tools first if needed:
`sudo apt install dnsutils curl` (Ubuntu/WSL). Mac already has `dig` and `curl`.

## K1. Find the A record and TTL of 3 sites
```bash
dig keralatourism.org A
dig techolas.com A
dig github.com A
```
Fill in: site | IP address(es) | TTL (seconds). Run one again a minute later: what happened to the TTL?

## K2. Read the headers from `curl -v`
```bash
curl -v https://www.google.com/ -o /dev/null
```
Name 5 headers you see (request lines start with `>`, response lines with `<`) and say what each one is for.

## K3. Open a site's certificate
In Chrome: click the icon left of the address bar → "Connection is secure" → "Certificate is valid".
Or in the terminal:
```bash
echo | openssl s_client -connect keralatourism.org:443 -servername keralatourism.org 2>/dev/null | openssl x509 -noout -issuer -dates
```
Write down: who issued it, and the expiry date.

## K4. URL to page, one line per step
Explain, one line each, what happens between typing `https://recipes.example.in` and seeing the page.

## K5. Why can't the internet reach your laptop's backend?
Start the to-do backend (`uvicorn app.main:app --reload`). Which port is it on? Why can't a friend open
`http://<your-laptop>:8000` from their phone on mobile data? Give 2 reasons.
