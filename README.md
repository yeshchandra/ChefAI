# ChefAI - Full-Stack AI Recipe Generator

Enter the ingredients you have and get a recipe suggested by AI.

## Live Demo
https://chefai-oiz6.onrender.com

This app uses free hosting. It may take about a minute to wake up, and saved data resets after a restart, redeploy or sleep. Please don't use a real password.

## Features
- Sign up and log in (passwords are stored as hashes)
- Recipe generation from your ingredients
- Diet, cuisine and cooking time preferences
- Save, view and delete recipes

## Tech Stack
| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, Jinja templates |
| Backend | Python, Flask |
| Database | SQLite |
| AI | Google Gemini API (pre-trained model) |
| Response format check | Pydantic |
| Deployment | GitHub, Render, Gunicorn |

## How It Works
Form → Flask → Gemini API → Format check → Recipe shown → Saved to SQLite (on request)

## Run Locally (Windows, Python 3.10+)
```
git clone https://github.com/yeshchandra/ChefAI.git
cd ChefAI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```
Open http://127.0.0.1:5000

For AI recipes, create an API key at https://aistudio.google.com/apikey, add it to `.env` as `GEMINI_API_KEY`, and restart the app. Without a key, the app runs in demo mode with one fixed sample recipe.

If the model is slow or unavailable, change `GEMINI_MODEL` in `.env` (for example, `gemini-3.5-flash-lite`). Never upload your `.env` file.

## Limitations
AI suggestions can be wrong. Always check ingredients, allergies and cooking safety.

## Team
Yesh Chandra, Suyash Dwivedi, Yash Jaiswal, Yashika Patel

*College major project, B.Tech CSE, SIRT Bhopal. Built with AI assistance.*
