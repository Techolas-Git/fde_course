# Exercise C2 · label the OAuth 2.0 authorization code flow

The app is "Kochi Metro Rewards". Meera clicks **Sign in with Google**.
Put the 8 steps below in order (1–8) and label each arrow with who sends what to whom.
Roles: **User** (Meera's browser) · **Client app** (Kochi Metro Rewards backend) · **Authorization server** (Google accounts) · **Resource server / API** (Google's userinfo API)

- ( ) Google shows its own login page and asks Meera to approve "email, profile"
- ( ) The app's backend sends the code + its client secret to Google's token endpoint
- ( ) Meera clicks "Sign in with Google" on the app
- ( ) Google redirects the browser back to the app's redirect URI with `?code=...&state=...`
- ( ) The app redirects Meera's browser to Google with client_id, redirect_uri, scope, state
- ( ) Google replies with an access token and an ID token
- ( ) The app checks `state` matches what it sent
- ( ) The app reads the ID token (who she is) and/or calls the API with the access token

Then answer: (a) At which step could the app see Meera's Google password? (b) What does the ID token add that plain OAuth 2.0 does not have?
