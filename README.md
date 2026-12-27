# AgroSmart AI – advanced starter

## Features
- Responsive agriculture dashboard.
- Live geocoding and weather forecast via Open-Meteo (no API key).
- Soil-input-based crop suitability ranking (transparent starter heuristic).
- Gemini AI farming assistant and plant-image screening (requires your own API key).
- Soil interpretation, fertilizer/irrigation prompts, yield/profit calculator UI.
- English/Tamil interface selector.

## Run on Windows without VS Code
1. Install Python 3.10+ from https://www.python.org/downloads/ and enable Add Python to PATH.
2. Extract this ZIP. Open the extracted folder in File Explorer.
3. Click the address bar, type `cmd`, press Enter.
4. Run:
   `py -m venv .venv`
   `.venv\\Scripts\\activate`
   `pip install -r requirements.txt`
   `copy .env.example .env`
   `notepad .env`
5. Optional: create a Gemini API key in Google AI Studio and paste it in `.env`. Keep it private.
6. Run `uvicorn main:app --reload`
7. Open Chrome: `http://127.0.0.1:8000`

Weather works without Gemini. AI chat and leaf image screening require the key.

## Limitations
Crop ranking is a starter heuristic, not a validated ML model. A location cannot reveal exact NPK values. Image AI is preliminary visual screening, not a confirmed diagnosis. Market price is user-entered; no live mandi feed is connected. Yield/profit are scenarios, not guarantees. For production add regional datasets, validated models, database, authentication, security and testing.
