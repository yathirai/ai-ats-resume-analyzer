import os
import json
import time
from flask import Flask, render_template, request, jsonify
from pypdf import PdfReader
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize Gemini Client
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


def extract_text_from_pdf(pdf_file):
    """Extracts plain text from an uploaded PDF file."""
    reader = PdfReader(pdf_file)
    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)
    return "\n".join(text).strip()


def get_available_models():
    """Dynamically fetches valid Gemini models for auto-fallback."""
    preferred = [
        "gemini-3.8-flash",
        "gemini-3-flash-preview",
        "gemini-3.0-flash",
        "gemini-2.5-pro",
        "gemini-2.0-flash",
    ]
    try:
        available = [
            m.name.replace("models/", "")
            for m in client.models.list()
            if "generateContent" in getattr(m, "supported_actions", [])
        ]
        # Prioritize preferred models, then include any other available flash/pro models
        ordered = [m for m in preferred if m in available]
        others = [
            m for m in available
            if m not in ordered and ("flash" in m or "pro" in m) and "embedding" not in m
        ]
        combined = ordered + others
        return combined if combined else preferred
    except Exception:
        return preferred


def analyze_resume_with_ai(resume_text, job_description):
    """Uses Gemini API with JSON schema & auto-fallback to score the resume."""
    prompt = f"""
    You are an expert Technical Recruiter and Applicant Tracking System (ATS).
    Analyze the following Resume against the provided Job Description (JD).

    Return ONLY a valid JSON object with the exact following keys:
    {{
        "ats_score": <integer from 0 to 100>,
        "match_summary": "<2-3 sentence overall evaluation of candidate fit>",
        "matched_skills": ["<skill1>", "<skill2>", ...],
        "missing_keywords": ["<missing_keyword_1>", "<missing_keyword_2>", ...],
        "improvement_tips": [
            "<actionable tip 1 to improve resume for this JD>",
            "<actionable tip 2>",
            "<actionable tip 3>"
        ]
    }}

    --- RESUME TEXT ---
    {resume_text[:12000]}

    --- JOB DESCRIPTION ---
    {job_description[:6000]}
    """

    models = get_available_models()
    last_error = None

    for model_name in models:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2,
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = str(e)
                if "503" in last_error or "429" in last_error:
                    time.sleep(1.5)
                    continue
                # If 404 or unsupported model, immediately try the next model in the list
                break

    raise RuntimeError(f"AI service temporarily unavailable: {last_error}")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    if not client:
        return jsonify({"error": "GEMINI_API_KEY is missing in environment variables."}), 500

    if "resume" not in request.files:
        return jsonify({"error": "Please upload a PDF resume."}), 400

    resume_file = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if resume_file.filename == "" or not resume_file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    if not job_description:
        return jsonify({"error": "Please paste the target Job Description."}), 400

    try:
        resume_text = extract_text_from_pdf(resume_file)
        if not resume_text:
            return jsonify({"error": "Could not extract text from this PDF. Ensure it is not a scanned image."}), 400

        result = analyze_resume_with_ai(resume_text, job_description)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)