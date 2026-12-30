# FreshStart AI – Job API + AI

## APIs
- Adzuna job search API (India country code `in`)
- OpenAI Responses API for career preparation suggestions

## Setup (Windows)
1. Extract this ZIP and open the `FreshStart_AI_API_Starter` folder in VS Code.
2. Terminal:
   `python -m venv venv`
3. Activate with:
   `venv\\Scripts\\activate.bat`
   If PowerShell blocks scripts, use Command Prompt terminal or skip activation and run `python -m pip ...` consistently.
4. Install:
   `python -m pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and add your API credentials.
6. Run `python app.py` and open http://127.0.0.1:5000

## API credentials
Register for Adzuna developer credentials at https://developer.adzuna.com/ and use the app ID and key.
Create an OpenAI API key from https://platform.openai.com/api-keys. API usage is separate from ChatGPT and may incur charges; check account billing and usage before making requests.

Never share API keys or upload `.env` to GitHub. `.gitignore` excludes `.env`.

If keys are absent, the app still runs with clearly labelled demo listings. AI guidance requires an OpenAI key.

## Notes
Adzuna results are not guaranteed to be fresher-only. Search with terms like fresher, graduate or entry level, then check each original listing. Salary, experience and eligibility can be missing or incomplete. The AI gives preparation suggestions, not verified hiring decisions.
