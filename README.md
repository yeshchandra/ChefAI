# ChefAI - AI Recipe Generator
## Run (Windows)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    python app.py
Open http://127.0.0.1:5000  (needs Python 3.10 or newer)

## Real AI recipes
Create a free API key at https://aistudio.google.com/apikey and put it in `.env` as GEMINI_API_KEY.
Restart the app. Without a key the app runs in DEMO mode (one fixed sample recipe).
If the model is not available for your key, change GEMINI_MODEL in `.env`
(for example gemini-3.5-flash or gemini-flash-latest).
Never share or upload your `.env` file.
