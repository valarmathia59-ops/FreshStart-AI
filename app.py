import os, json
from pathlib import Path
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
app = Flask(__name__)
DATA = Path(__file__).parent / "data" / "jobs.json"

def sample_jobs():
    return json.loads(DATA.read_text(encoding="utf-8"))

def search_adzuna(query="", location=""):
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        return None

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
    params = {
        "app_id": app_id, "app_key": app_key,
        "results_per_page": 20,
        "what": query or "fresher",
        "where": location or "India",
        "content-type": "application/json"
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    results = []
    for item in data.get("results", []):
        company = item.get("company") or {}
        loc = item.get("location") or {}
        category = item.get("category") or {}
        low, high = item.get("salary_min"), item.get("salary_max")
        salary = "Not disclosed"
        if low and high:
            salary = f"{low:,.0f} - {high:,.0f} (as listed)"
        elif low:
            salary = f"From {low:,.0f} (as listed)"
        elif high:
            salary = f"Up to {high:,.0f} (as listed)"
        results.append({
            "source": "Adzuna",
            "company": company.get("display_name", "Company not listed"),
            "role": item.get("title", "Title not provided"),
            "location": loc.get("display_name", "Not listed"),
            "salary": salary,
            "job_type": item.get("contract_type") or "Not specified",
            "experience": "Check original listing",
            "skills": category.get("label") or "See job description",
            "description": item.get("description", ""),
            "apply_link": item.get("redirect_url", ""),
            "eligibility": "Not verified. Check employer's original listing."
        })
    return results

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/jobs")
def jobs_page():
    return render_template("jobs.html")

@app.route("/api/jobs")
def jobs_api():
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    try:
        jobs = search_adzuna(q, location)
        if jobs is not None:
            return jsonify({"jobs": jobs, "mode": "live",
                "message": "Adzuna results. Verify eligibility on the original listing."})
        return jsonify({"jobs": sample_jobs(), "mode": "sample",
            "message": "Demo listings: add Adzuna keys to .env for API search."})
    except requests.RequestException:
        return jsonify({"jobs": sample_jobs(), "mode": "sample",
            "message": "Job API unavailable. Showing demo listings."})

@app.route("/api/ai-advice", methods=["POST"])
def ai_advice():
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return jsonify({"error": "OPENAI_API_KEY is missing from .env"}), 400
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "").strip()[:120]
    skills = (data.get("skills") or "").strip()[:1000]
    description = (data.get("description") or "").strip()[:4000]
    if not role:
        return jsonify({"error": "Enter a target job role."}), 400
    try:
        client = OpenAI(api_key=key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions=("You are a careful career-learning assistant for students. "
                "Do not invent job vacancies, salary, company rules, eligibility or hiring guarantees. "
                "Separate confirmed information from suggestions. Use simple English."),
            input=f"""Target role: {role}
Student skills: {skills or 'Not provided'}
Job description: {description or 'Not provided'}

Give:
1. Relevant skills already listed
2. Skills to learn next (label as suggestions)
3. Three preparation steps
4. Details to verify on the employer's official careers page."""
        )
        return jsonify({"advice": response.output_text})
    except Exception:
        app.logger.exception("OpenAI API call failed")
        return jsonify({"error": "AI request failed. Check API key, model access, usage/billing and internet."}), 502

if __name__ == "__main__":
    app.run(debug=True)
